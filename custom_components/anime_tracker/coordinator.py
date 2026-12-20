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
from .const import (
    CONF_ENGLISH_TITLES,
    CONF_MANGA,
    CONF_NEW_SEASONS,
    CONF_SCAN_INTERVAL,
    CONF_SEASON,
    CONF_STREAMING_FIRST,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_STREAMING_FIRST,
    DOMAIN,
    NEW_SEASONS_AHEAD,
    NEW_SEASONS_REFRESH,
    SCHEDULE_REFRESH,
    SEASON_REFRESH,
)
from .models import (
    COMPLETED,
    PLAN_TO_WATCH,
    US_ONLY_SITES,
    AnimeEntry,
    MangaEntry,
    NewSeason,
    Schedule,
    UpcomingAnime,
    UserInfo,
    apply_list_status,
    apply_manga_list_status,
    apply_schedules,
    find_new_seasons,
    has_started,
    season_of,
    seasons_ahead,
    wants_anilist,
)

_LOGGER = logging.getLogger(__name__)

# Fields that only make sense when an anime is marked as completed.
_COMPLETION_FIELDS = frozenset({"status", "finish_date", "is_rewatching", "num_times_rewatched"})
_MANGA_COMPLETION_FIELDS = frozenset({"status", "finish_date", "is_rereading", "num_times_reread"})


def _is_not_found(err: MyAnimeListError) -> bool:
    return isinstance(err, MyAnimeListRequestError) and err.status == HTTPStatus.NOT_FOUND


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
    manga: dict[int, MangaEntry] | None = None
    season: SeasonAnime | None = None
    # None when new seasons are switched off.
    new_seasons: tuple[NewSeason, ...] | None = None
    # Anime on Plan to watch whose first episode has just come out.
    premieres: tuple[AnimeEntry, ...] = ()


@dataclass(frozen=True, slots=True)
class SeasonAnime:
    """The most popular anime of a season, as MyAnimeList lists them."""

    year: int
    season: str
    entries: tuple[AnimeEntry, ...]
    fetched_at: datetime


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
        seasons_client: AniListClient | None = None,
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
        self._seasons_client = seasons_client
        self._upcoming: tuple[UpcomingAnime, ...] = ()
        self._upcoming_key: tuple[int, str] | None = None
        self._upcoming_fetched: datetime | None = None
        self._schedules: dict[int, Schedule] = {}
        self._schedule_ids: frozenset[int] = frozenset()
        self._schedules_fetched: datetime | None = None
        self._anilist_failing = False
        self._last_aired: dict[int, int] = {}
        self._started: dict[int, bool] = {}
        # Anime taken off the list from here; a new season among them is no news.
        self.removed: set[int] = set()
        # What the weekly and yearly overviews keep (see notifier.py); the sensors read the pace and the year from it.
        self.history: dict[str, Any] = {}
        self._unsub_tick: CALLBACK_TYPE | None = None
        self._failing: set[str] = set()

    @property
    def manga_enabled(self) -> bool:
        """Whether the manga list is fetched."""
        return bool(self.config_entry.options.get(CONF_MANGA, True))

    @property
    def season_enabled(self) -> bool:
        """Whether the anime of this season are fetched."""
        return bool(self.config_entry.options.get(CONF_SEASON, True))

    @property
    def new_seasons_enabled(self) -> bool:
        """Whether new seasons of anime you watched are looked up on AniList."""
        return bool(self.config_entry.options.get(CONF_NEW_SEASONS, True)) and self._seasons_client is not None

    @property
    def streaming_first(self) -> str:
        """The streaming service whose link comes first."""
        return str(self.config_entry.options.get(CONF_STREAMING_FIRST, DEFAULT_STREAMING_FIRST) or "").strip()

    @property
    def streaming_last(self) -> frozenset[str]:
        """Streaming services that go last: those only in the United States, unless Home Assistant is there."""
        country = self.hass.config.country
        return US_ONLY_SITES if country and country != "US" else frozenset()

    def _apply_schedules(self, entries: list[AnimeEntry], now: datetime) -> None:
        apply_schedules(
            entries,
            self._schedules,
            now,
            streaming_first=self.streaming_first,
            streaming_last=self.streaming_last,
        )

    def _new_seasons(self, entries: dict[int, AnimeEntry]) -> tuple[NewSeason, ...] | None:
        # None until AniList answered once, so an outage at start-up does not look like "no new seasons".
        if not self.new_seasons_enabled or self._upcoming_fetched is None:
            return None
        return tuple(find_new_seasons(self._upcoming, entries))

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
        manga = await self._async_fetch_manga() if self.manga_enabled else None
        season = await self._async_fetch_season(now) if self.season_enabled else None
        await self._async_refresh_schedules(entries, now)
        if self.new_seasons_enabled:
            await self._async_fetch_upcoming(now)
        self._apply_schedules(entries, now)
        new_episodes = self._detect_new_episodes(entries)
        premieres = self._detect_premieres(entries)
        self._schedule_tick(entries, now)
        by_id = {entry.id: entry for entry in entries}
        return MyAnimeListData(
            user=user,
            entries=by_id,
            updated_at=now,
            new_episodes=new_episodes,
            premieres=premieres,
            manga=manga,
            season=season,
            new_seasons=self._new_seasons(by_id),
        )

    def _report(self, part: str, err: Exception | None) -> None:
        """Log once when fetching a part starts failing, and once when it works again."""
        if err is not None and part not in self._failing:
            _LOGGER.warning("Could not fetch the %s from MyAnimeList; showing what was known: %s", part, err)
            self._failing.add(part)
        elif err is None and part in self._failing:
            _LOGGER.info("Fetching the %s from MyAnimeList works again", part)
            self._failing.discard(part)

    async def _async_fetch_manga(self) -> dict[int, MangaEntry] | None:
        """The manga list; when it cannot be fetched, the last known one (the anime list still updates)."""
        try:
            manga = await self.client.async_get_manga_list()
        except MyAnimeListAuthError as err:
            raise ConfigEntryAuthFailed(translation_domain=DOMAIN, translation_key="auth_failed") from err
        except MyAnimeListError as err:
            self._report("manga list", err)
            return self.data.manga if self.data is not None else None
        self._report("manga list", None)
        return {entry.id: entry for entry in manga}

    async def _async_fetch_season(self, now: datetime) -> SeasonAnime | None:
        """The anime of this season, fetched again twice a day and when a new season starts."""
        year, season = season_of(dt_util.as_local(now).date())
        known = self.data.season if self.data is not None else None
        if (
            known is not None
            and (known.year, known.season) == (year, season)
            and now - known.fetched_at < SEASON_REFRESH
        ):
            return known
        try:
            entries = await self.client.async_get_season(year, season)
        except MyAnimeListAuthError as err:
            raise ConfigEntryAuthFailed(translation_domain=DOMAIN, translation_key="auth_failed") from err
        except MyAnimeListError as err:
            self._report("anime of this season", err)
            return known
        self._report("anime of this season", None)
        return SeasonAnime(year, season, tuple(entries), now)

    async def _async_fetch_upcoming(self, now: datetime) -> None:
        """The anime of this season and the next ones, from AniList, twice a day."""
        if self._seasons_client is None:
            return
        year, season = season_of(dt_util.as_local(now).date())
        if (
            self._upcoming_key == (year, season)
            and self._upcoming_fetched is not None
            and now - self._upcoming_fetched < NEW_SEASONS_REFRESH
        ):
            return
        found: list[UpcomingAnime] = []
        try:
            for ahead_year, ahead_season in seasons_ahead(year, season, NEW_SEASONS_AHEAD):
                found.extend(await self._seasons_client.async_get_season_anime(ahead_year, ahead_season))
        except AniListError as err:
            if "new seasons" not in self._failing:
                _LOGGER.warning("Could not fetch the coming seasons from AniList; showing what was known: %s", err)
                self._failing.add("new seasons")
            return
        if "new seasons" in self._failing:
            _LOGGER.info("Fetching the coming seasons from AniList works again")
            self._failing.discard("new seasons")
        self._upcoming, self._upcoming_key, self._upcoming_fetched = tuple(found), (year, season), now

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

    def _detect_premieres(self, entries: Iterable[AnimeEntry]) -> tuple[AnimeEntry, ...]:
        """Anime on Plan to watch whose first episode came out since the last check."""
        found: list[AnimeEntry] = []
        started_now: dict[int, bool] = {}
        for entry in entries:
            if entry.list_status != PLAN_TO_WATCH or not entry.on_list:
                continue
            started = has_started(entry)
            if started is None:
                continue
            if started and self._started.get(entry.id) is False:
                found.append(entry)
            started_now[entry.id] = started
        self._started = started_now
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
        self._apply_schedules(entries, now)
        new_episodes = self._detect_new_episodes(entries)
        premieres = self._detect_premieres(entries)
        self._schedule_tick(entries, now)
        self.async_set_updated_data(replace(self.data, new_episodes=new_episodes, premieres=premieres))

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
            self.async_set_updated_data(
                replace(self.data, new_episodes=(), premieres=(), new_seasons=self._new_seasons(self.data.entries))
            )
            return entry
        # A new anime on the list: fetch the list again so it shows up everywhere.
        await self.async_refresh()
        if self.data is not None and (entry := self.data.entries.get(anime_id)) is not None:
            return entry
        entry = await self.async_get_entry(anime_id)
        apply_list_status(entry, result)
        return entry

    async def async_remove_anime(self, anime_id: int) -> None:
        """Take an anime off the list on MyAnimeList, and off the list shown here right away."""
        try:
            await self.client.async_delete_list_status(anime_id)
        except MyAnimeListError as err:
            # Still shown here but not on MyAnimeList any more: it was removed there, so only catch up.
            if not (_is_not_found(err) and self.data is not None and anime_id in self.data.entries):
                raise self._service_error(err, anime_id, "anime_not_on_list") from err
        self.removed.add(anime_id)
        if self.data is None or anime_id not in self.data.entries:
            return
        entries = {key: entry for key, entry in self.data.entries.items() if key != anime_id}
        self.async_set_updated_data(
            replace(self.data, entries=entries, new_episodes=(), premieres=(), new_seasons=self._new_seasons(entries))
        )

    async def async_get_manga(self, manga_id: int) -> MangaEntry:
        """A manga from the list, or else fetched from MyAnimeList."""
        if self.data is not None and self.data.manga and (entry := self.data.manga.get(manga_id)) is not None:
            return entry
        try:
            return await self.client.async_get_manga(manga_id)
        except MyAnimeListError as err:
            raise self._service_error(err, manga_id, "manga_not_found") from err

    async def async_update_manga_list_status(
        self, manga_id: int, fields: dict[str, Any], *, allow_fallback: bool = False
    ) -> MangaEntry:
        """Send a manga list-status change to MyAnimeList and show the result right away."""
        try:
            try:
                result = await self.client.async_update_manga_list_status(manga_id, fields)
            except MyAnimeListRequestError as err:
                if not (
                    allow_fallback and err.status == HTTPStatus.BAD_REQUEST and fields.get("status") == COMPLETED
                ):
                    raise
                _LOGGER.info(
                    "MyAnimeList did not accept 'completed' for manga %s (%s); only the chapter count is saved",
                    manga_id,
                    err,
                )
                fallback = {key: value for key, value in fields.items() if key not in _MANGA_COMPLETION_FIELDS}
                result = await self.client.async_update_manga_list_status(manga_id, fallback)
        except MyAnimeListError as err:
            raise self._service_error(err, manga_id, "manga_not_found") from err

        manga = self.data.manga if self.data is not None else None
        if manga is not None and (entry := manga.get(manga_id)) is not None:
            apply_manga_list_status(entry, result)
            self.async_set_updated_data(replace(self.data, new_episodes=(), premieres=()))
            return entry
        entry = await self.async_get_manga(manga_id)
        apply_manga_list_status(entry, result)
        if self.data is not None and self.manga_enabled:
            self.async_set_updated_data(
                replace(self.data, new_episodes=(), premieres=(), manga={**(manga or {}), manga_id: entry})
            )
        return entry

    async def async_remove_manga(self, manga_id: int) -> None:
        """Take a manga off the list on MyAnimeList, and off the list shown here right away."""
        try:
            await self.client.async_delete_manga_list_status(manga_id)
        except MyAnimeListError as err:
            if not (_is_not_found(err) and self.data is not None and manga_id in (self.data.manga or {})):
                raise self._service_error(err, manga_id, "manga_not_on_list") from err
        if self.data is None or manga_id not in (self.data.manga or {}):
            return
        manga = {key: entry for key, entry in (self.data.manga or {}).items() if key != manga_id}
        self.async_set_updated_data(replace(self.data, new_episodes=(), premieres=(), manga=manga))

    async def async_search_anime(self, query: str) -> list[AnimeEntry]:
        """Anime whose title matches; those on your list as they are on your list here."""
        try:
            found = await self.client.async_search_anime(query)
        except MyAnimeListError as err:
            raise self._service_error(err) from err
        mine = self.data.entries if self.data is not None else {}
        return [mine.get(entry.id, entry) for entry in found]

    async def async_search_manga(self, query: str) -> list[MangaEntry]:
        """Manga whose title matches; those on your list as they are on your list here."""
        try:
            found = await self.client.async_search_manga(query)
        except MyAnimeListError as err:
            raise self._service_error(err) from err
        mine = (self.data.manga if self.data is not None else None) or {}
        return [mine.get(entry.id, entry) for entry in found]

    async def async_get_suggestions(self) -> list[AnimeEntry]:
        """Anime MyAnimeList suggests for you that are not on your list."""
        try:
            found = await self.client.async_get_suggestions()
        except MyAnimeListError as err:
            raise self._service_error(err) from err
        mine = self.data.entries if self.data is not None else {}
        return [entry for entry in found if not entry.on_list and entry.id not in mine]

    def _service_error(
        self, err: MyAnimeListError, item_id: int | None = None, not_found: str = "anime_not_found"
    ) -> HomeAssistantError:
        if isinstance(err, MyAnimeListAuthError):
            self.config_entry.async_start_reauth(self.hass)
            return HomeAssistantError(translation_domain=DOMAIN, translation_key="auth_failed")
        if item_id is not None and _is_not_found(err):
            return ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key=not_found,
                translation_placeholders={"id": str(item_id)},
            )
        return HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="request_failed",
            translation_placeholders={"error": str(err)},
        )
