"""Data coordinator for the Anime Tracker integration."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from http import HTTPStatus
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError, ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import (
    AniListClient,
    AniListError,
    MyAnimeListAuthError,
    MyAnimeListClient,
    MyAnimeListError,
    MyAnimeListRequestError,
)
from .const import CONF_ENGLISH_TITLES, CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN, SCHEDULE_REFRESH
from .models import COMPLETED, AnimeEntry, Schedule, UserInfo, apply_list_status, apply_schedules, wants_anilist

_LOGGER = logging.getLogger(__name__)

# Fields that only make sense when an anime is marked as completed.
_COMPLETION_FIELDS = frozenset({"status", "finish_date", "is_rewatching", "num_times_rewatched"})


@dataclass(frozen=True, slots=True)
class NewEpisode:
    """An episode of something on the Watching list that has just aired."""

    entry: AnimeEntry
    episode: int


@dataclass(slots=True)
class MyAnimeListData:
    """Everything the entities show."""

    user: UserInfo
    entries: dict[int, AnimeEntry]
    updated_at: datetime
    new_episodes: tuple[NewEpisode, ...] = ()


type MyAnimeListConfigEntry = ConfigEntry[MyAnimeListCoordinator]


class MyAnimeListCoordinator(DataUpdateCoordinator[MyAnimeListData]):
    """Fetches the list from MyAnimeList and the schedules from AniList."""

    config_entry: MyAnimeListConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: MyAnimeListConfigEntry,
        client: MyAnimeListClient,
        anilist: AniListClient | None,
    ) -> None:
        """Set up the coordinator with the interval from the options."""
        minutes = int(entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=minutes),
        )
        self.client = client
        self.update_lock = asyncio.Lock()
        self._anilist = anilist
        self._schedules: dict[int, Schedule] = {}
        self._schedule_ids: frozenset[int] = frozenset()
        self._schedules_fetched: datetime | None = None
        self._anilist_failing = False
        self._last_aired: dict[int, int] = {}
        self._unsub_tick: CALLBACK_TYPE | None = None

    @property
    def prefer_english(self) -> bool:
        """Whether English titles are shown where known."""
        return bool(self.config_entry.options.get(CONF_ENGLISH_TITLES, False))

    async def _async_update_data(self) -> MyAnimeListData:
        try:
            user = await self.client.async_get_user()
            entries = await self.client.async_get_list()
        except MyAnimeListAuthError as err:
            raise ConfigEntryAuthFailed(translation_domain=DOMAIN, translation_key="auth_failed") from err
        except MyAnimeListError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                translation_placeholders={"error": str(err)},
            ) from err
        now = dt_util.utcnow()
        await self._async_refresh_schedules(entries, now)
        apply_schedules(entries, self._schedules, now)
        new_episodes = self._detect_new_episodes(entries)
        self._schedule_tick(entries, now)
        return MyAnimeListData(
            user=user,
            entries={entry.id: entry for entry in entries},
            updated_at=now,
            new_episodes=new_episodes,
        )

    async def _async_refresh_schedules(self, entries: list[AnimeEntry], now: datetime) -> None:
        """Fetch AniList schedules when they are old or an anime has been added."""
        if self._anilist is None:
            self._schedules = {}
            return
        ids = frozenset(entry.id for entry in entries if wants_anilist(entry))
        if not ids:
            self._schedules, self._schedule_ids = {}, ids
            return
        if (
            self._schedules_fetched is not None
            and now - self._schedules_fetched < SCHEDULE_REFRESH
            and ids <= self._schedule_ids
        ):
            return
        try:
            schedules = await self._anilist.async_get_schedules(ids)
        except AniListError as err:
            if not self._anilist_failing:
                _LOGGER.warning(
                    "Could not fetch broadcast schedules from AniList; using what is known and the weekly "
                    "slots from MyAnimeList for now: %s",
                    err,
                )
                self._anilist_failing = True
            return
        if self._anilist_failing:
            _LOGGER.info("Fetching broadcast schedules from AniList works again")
            self._anilist_failing = False
        self._schedules, self._schedule_ids, self._schedules_fetched = schedules, ids, now

    def _detect_new_episodes(self, entries: Iterable[AnimeEntry]) -> tuple[NewEpisode, ...]:
        """Episodes on the Watching list that aired since the last check and are not watched yet."""
        found: list[NewEpisode] = []
        aired_now: dict[int, int] = {}
        for entry in entries:
            if not entry.in_watching or entry.aired_episodes is None:
                continue
            previous = self._last_aired.get(entry.id)
            if previous is not None and previous < entry.aired_episodes and entry.episodes_watched < entry.aired_episodes:
                found.append(NewEpisode(entry, entry.aired_episodes))
            aired_now[entry.id] = entry.aired_episodes
        self._last_aired = aired_now
        return tuple(found)

    def _schedule_tick(self, entries: Iterable[AnimeEntry], now: datetime) -> None:
        """Recalculate (without asking MyAnimeList) when the next broadcast starts or ends."""
        self.cancel_tick()
        moments: list[datetime] = []
        for entry in entries:
            if not entry.schedule:
                continue
            airing = entry.schedule[0]
            end = airing.airing_at + timedelta(minutes=entry.minutes)
            moments.extend(moment for moment in (airing.airing_at, end) if moment > now)
        if moments:
            self._unsub_tick = async_track_point_in_utc_time(
                self.hass, self._async_tick, min(moments) + timedelta(seconds=1)
            )

    @callback
    def cancel_tick(self) -> None:
        """Stop the pending recalculation."""
        if self._unsub_tick is not None:
            self._unsub_tick()
            self._unsub_tick = None

    @callback
    def _async_tick(self, _now: datetime) -> None:
        self._unsub_tick = None
        if self.data is None:
            return
        now = dt_util.utcnow()
        entries = list(self.data.entries.values())
        apply_schedules(entries, self._schedules, now)
        new_episodes = self._detect_new_episodes(entries)
        self._schedule_tick(entries, now)
        self.async_set_updated_data(replace(self.data, new_episodes=new_episodes))

    async def async_shutdown(self) -> None:
        """Stop the recalculation timer too."""
        self.cancel_tick()
        await super().async_shutdown()

    async def async_get_entry(self, anime_id: int) -> AnimeEntry:
        """An anime from the list, or else fetched from MyAnimeList."""
        if self.data is not None and (entry := self.data.entries.get(anime_id)) is not None:
            return entry
        try:
            return await self.client.async_get_anime(anime_id)
        except MyAnimeListError as err:
            raise self._service_error(err, anime_id) from err

    async def async_update_list_status(
        self, anime_id: int, fields: dict[str, Any], *, allow_fallback: bool = False
    ) -> AnimeEntry:
        """Send a list-status change to MyAnimeList and show the result right away.

        With allow_fallback, a refused "completed" is retried with only the episode count,
        because MyAnimeList may refuse to complete an anime it still lists as airing.
        """
        try:
            try:
                result = await self.client.async_update_list_status(anime_id, fields)
            except MyAnimeListRequestError as err:
                if not (
                    allow_fallback and err.status == HTTPStatus.BAD_REQUEST and fields.get("status") == COMPLETED
                ):
                    raise
                _LOGGER.info(
                    "MyAnimeList did not accept 'completed' for anime %s (%s); only the episode count is saved",
                    anime_id,
                    err,
                )
                fallback = {key: value for key, value in fields.items() if key not in _COMPLETION_FIELDS}
                result = await self.client.async_update_list_status(anime_id, fallback)
        except MyAnimeListError as err:
            raise self._service_error(err, anime_id) from err

        if self.data is not None and (entry := self.data.entries.get(anime_id)) is not None:
            apply_list_status(entry, result)
            self.async_set_updated_data(replace(self.data, new_episodes=()))
            return entry
        # A new anime on the list: fetch the list again so it shows up everywhere.
        await self.async_refresh()
        if self.data is not None and (entry := self.data.entries.get(anime_id)) is not None:
            return entry
        entry = await self.async_get_entry(anime_id)
        apply_list_status(entry, result)
        return entry

    def _service_error(self, err: MyAnimeListError, anime_id: int) -> HomeAssistantError:
        if isinstance(err, MyAnimeListAuthError):
            self.config_entry.async_start_reauth(self.hass)
            return HomeAssistantError(translation_domain=DOMAIN, translation_key="auth_failed")
        if isinstance(err, MyAnimeListRequestError) and err.status == HTTPStatus.NOT_FOUND:
            return ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="anime_not_found",
                translation_placeholders={"anime_id": str(anime_id)},
            )
        return HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="request_failed",
            translation_placeholders={"error": str(err)},
        )
