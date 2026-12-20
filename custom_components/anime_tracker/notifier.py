"""Push notifications, sent straight to the phones chosen in the options, and what they keep.

- A new episode, with a Watched button that marks the next episode as watched.
- The first episode of something on Plan to watch, with a Watched button and a link to watch it.
- A new season of an anime you watched, with a Plan to watch button.
- On Sunday evening, an overview of what you watched and read that week; on 31 December, of the year.

A small store keeps what was sent before (new seasons), where the week and the year started, and
the episodes per anime of the last weeks. That is kept also when the messages are off: the card
shows your pace and your year from it.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, timedelta
import logging
from typing import Any

from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util, slugify

from .const import (
    CONF_NOTIFY,
    CONF_NOTIFY_DEVICES,
    CONF_NOTIFY_PATH,
    CONF_NOTIFY_PREMIERE,
    CONF_NOTIFY_SEASON,
    CONF_WEEKLY,
    DOMAIN,
    EVENT_NOTIFICATION_ACTION,
    NEW_SEASONS_SINGLE_PUSHES,
    WEEKLY_HOUR,
    WEEKLY_WEEKDAY,
    YEAR_OVERVIEW_DAY,
)
from .coordinator import MyAnimeListCoordinator, MyAnimeListData, NewEpisode
from .models import (
    PLAN_TO_WATCH,
    AnimeEntry,
    NewSeason,
    add_pace_period,
    new_season_text,
    new_seasons_text,
    next_to_watch,
    pace_period,
    parse_day,
    parse_plan_action,
    parse_watched_action,
    plan_action,
    premiere_text,
    watched_action,
    watched_button_update,
    week_message,
    week_snapshot,
    week_summary,
    year_message,
    year_summary,
)

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
# Ids of new seasons already sent; the oldest are forgotten beyond this many.
MAX_REMEMBERED = 1000


def storage_key(entry_id: str) -> str:
    """The file name of the store of one account."""
    return f"{DOMAIN}.{entry_id}"


def account_store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    """The store of one account. One per account, so a reload right after a change reads what is not on disk yet."""
    stores: dict[str, Store[dict[str, Any]]] = hass.data.setdefault(f"{DOMAIN}_stores", {})
    if entry_id not in stores:
        stores[entry_id] = Store(hass, STORAGE_VERSION, storage_key(entry_id))
    return stores[entry_id]


def notify_services(hass: HomeAssistant, device_ids: Iterable[str]) -> list[str]:
    """The notify services (mobile_app_...) of the chosen phones."""
    registry = dr.async_get(hass)
    services: list[str] = []
    for device_id in device_ids:
        device = registry.async_get(device_id)
        if device is None:
            continue
        # Since Home Assistant 2026.12 a device has one config entry; older versions only know the set.
        entry_ids = [device.config_entry_id] if getattr(device, "config_entry_id", None) else device.config_entries
        for entry_id in entry_ids:
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry is None or entry.domain != "mobile_app":
                continue
            service = f"mobile_app_{slugify(str(entry.data.get('device_name') or device.name or ''))}"
            if not hass.services.has_service("notify", service):
                _LOGGER.warning("The phone %s has no notify service %s", device.name, service)
            elif service not in services:
                services.append(service)
    return services


class Notifier:
    """Sends the push messages that are switched on, and handles the buttons in them."""

    def __init__(self, hass: HomeAssistant, coordinator: MyAnimeListCoordinator) -> None:
        """Read the options; nothing is sent for a message that is off."""
        self.hass = hass
        self.coordinator = coordinator
        options = coordinator.config_entry.options
        self.device_ids: list[str] = list(options.get(CONF_NOTIFY_DEVICES) or [])
        self.open_path = str(options.get(CONF_NOTIFY_PATH) or "").strip()
        has_phones = bool(self.device_ids)
        self.notify_episodes = has_phones and bool(options.get(CONF_NOTIFY, False))
        self.notify_seasons = has_phones and bool(options.get(CONF_NOTIFY_SEASON, False))
        self.notify_premieres = has_phones and bool(options.get(CONF_NOTIFY_PREMIERE, False))
        self.weekly = has_phones and bool(options.get(CONF_WEEKLY, False))
        self._handled: MyAnimeListData | None = coordinator.data
        self._store = account_store(hass, coordinator.config_entry.entry_id)
        self._stored: dict[str, Any] = {}

    @property
    def enabled(self) -> bool:
        """Whether the new-episode message is on (kept for older callers)."""
        return self.notify_episodes

    async def async_setup(self) -> list[CALLBACK_TYPE]:
        """Load what was sent before and start listening; returns what stops it again.

        The buttons are always handled, also those of messages sent before the options changed.
        """
        # A copy: the store hands out the data it is about to write.
        self._stored = dict(await self._store.async_load() or {})
        # The sensors read the pace and the year from the same dict.
        self.coordinator.history = self._stored
        stop = [self.hass.bus.async_listen(EVENT_NOTIFICATION_ACTION, self._async_action)]
        if self.notify_episodes or self.notify_seasons or self.notify_premieres:
            stop.append(self.coordinator.async_add_listener(self._async_updated))
        if self.notify_seasons:
            self._check_new_seasons(self.coordinator.data)
        if not self._stored.get("week"):
            self._save_week_start()
        self._check_year()
        stop.append(async_track_time_change(self.hass, self._async_evening, hour=WEEKLY_HOUR, minute=0, second=0))
        stop.append(async_track_time_change(self.hass, self._async_midnight, hour=0, minute=0, second=30))
        self.coordinator.async_update_listeners()
        return stop

    # ---- Buttons ----

    @callback
    def _async_action(self, event: Event) -> None:
        action = event.data.get("action")
        entry_id = self.coordinator.config_entry.entry_id
        if (watched := parse_watched_action(action)) is not None and watched[0] == entry_id:
            self.coordinator.config_entry.async_create_task(
                self.hass, self.async_mark_watched(watched[1], watched[2]), "anime_tracker_watched_button"
            )
        elif (planned := parse_plan_action(action)) is not None and planned[0] == entry_id:
            self.coordinator.config_entry.async_create_task(
                self.hass, self.async_plan(planned[1]), "anime_tracker_plan_button"
            )

    async def async_mark_watched(self, anime_id: int, episode: int) -> None:
        """Mark the episode of a pressed Watched button, unless that was done already."""
        coordinator = self.coordinator
        title = str(anime_id)
        try:
            async with coordinator.update_lock:
                entry = await coordinator.async_get_entry(anime_id)
                title = entry.display_title(coordinator.prefer_english)
                fields = watched_button_update(entry, episode, dt_util.now().date().isoformat())
                if fields is None:
                    _LOGGER.debug(
                        "Watched button for %s episode %s ignored: %s episodes are marked already",
                        title,
                        episode,
                        entry.episodes_watched,
                    )
                    return
                await coordinator.async_update_list_status(anime_id, fields, allow_fallback=True)
        except HomeAssistantError as err:
            _LOGGER.warning("Could not mark episode %s of %s as watched: %s", episode, title, err)
            await self._async_send_all(
                {
                    "title": "Not saved",
                    "message": f"{title}: episode {episode} could not be marked as watched. Try again from the dashboard.",
                    "data": {"tag": f"anime_{anime_id}_{episode}_failed", "group": "anime"},
                }
            )

    async def async_plan(self, anime_id: int) -> None:
        """Put the anime of a pressed Plan to watch button on Plan to watch, unless it is on your list already."""
        coordinator = self.coordinator
        title = self._new_season_title(anime_id)
        try:
            async with coordinator.update_lock:
                data = coordinator.data
                if data is not None and anime_id in data.entries:
                    _LOGGER.debug("Plan to watch button for %s ignored: it is on your list already", title)
                    return
                await coordinator.async_update_list_status(anime_id, {"status": PLAN_TO_WATCH})
        except HomeAssistantError as err:
            _LOGGER.warning("Could not put %s on Plan to watch: %s", title, err)
            await self._async_send_all(
                {
                    "title": "Not saved",
                    "message": f"{title} could not be put on Plan to watch. Try again from the dashboard.",
                    "data": {"tag": f"anime_plan_{anime_id}_failed", "group": "anime"},
                }
            )

    def _new_season_title(self, anime_id: int) -> str:
        data = self.coordinator.data
        for item in (data.new_seasons if data is not None else None) or ():
            if item.anime.id == anime_id:
                return item.anime.display_title(self.coordinator.prefer_english)
        return str(anime_id)

    # ---- New episodes and new seasons ----

    @callback
    def _async_updated(self) -> None:
        data = self.coordinator.data
        # The same data comes back when an update fails; send only for data not seen before.
        if data is None or data is self._handled:
            return
        self._handled = data
        if self.notify_episodes and data.new_episodes:
            self.coordinator.config_entry.async_create_task(
                self.hass, self.async_send(data.new_episodes), "anime_tracker_notify"
            )
        if self.notify_premieres and data.premieres:
            self.coordinator.config_entry.async_create_task(
                self.hass, self.async_send_premieres(data.premieres), "anime_tracker_premiere"
            )
        if self.notify_seasons:
            self._check_new_seasons(data)

    def message(self, new: NewEpisode) -> dict[str, Any]:
        """The push message for one new episode. English, like the other pushes."""
        entry = new.entry
        title = entry.display_title(self.coordinator.prefer_english)
        data = self._data(f"anime_{entry.id}_{new.episode}", entry.picture)
        # The button marks the first episode not watched yet; when you are behind, that is not the new one.
        episode = next_to_watch(entry)
        if episode is not None and episode <= new.episode:
            data["actions"] = [
                {
                    "action": watched_action(self.coordinator.config_entry.entry_id, entry.id, episode),
                    "title": f"Watched ep {episode}",
                }
            ]
        return {"title": "New episode", "message": f"{title}: episode {new.episode} is out.", "data": data}

    async def async_send(self, new_episodes: Iterable[NewEpisode]) -> None:
        """Send the new-episode messages to every chosen phone."""
        for new in new_episodes:
            await self._async_send_all(self.message(new))

    def premiere_message(self, entry: AnimeEntry) -> dict[str, Any]:
        """The push message when the first episode of something on Plan to watch is out."""
        data = self._data(f"anime_{entry.id}_premiere", entry.picture)
        actions: list[dict[str, str]] = [
            {"action": watched_action(self.coordinator.config_entry.entry_id, entry.id, 1), "title": "Watched ep 1"}
        ]
        if entry.streaming:
            site, url = entry.streaming[0]
            # Opens the link; the Home Assistant app handles a button with the action URI itself.
            actions.append({"action": "URI", "title": f"Open {site}", "uri": url})
        data["actions"] = actions
        return {
            "title": "First episode",
            "message": premiere_text(entry, self.coordinator.prefer_english),
            "data": data,
        }

    async def async_send_premieres(self, entries: Iterable[AnimeEntry]) -> None:
        """Send a message for each anime on Plan to watch that has just started."""
        for entry in entries:
            await self._async_send_all(self.premiere_message(entry))

    @callback
    def _check_new_seasons(self, data: MyAnimeListData | None) -> None:
        """Send a message for new seasons not sent before. The very first time, one message lists them all."""
        found = data.new_seasons if data is not None else None
        if found is None:
            return
        sent: list[int] = list(self._stored.get("new_seasons") or [])
        known = set(sent)
        first = "new_seasons" not in self._stored
        # One you have just taken off your list is not news: remember it, without a message.
        skip = known | self.coordinator.removed
        fresh = [item for item in found if item.mine is None and item.anime.id not in skip]
        new_ids = [item.anime.id for item in found if item.anime.id not in known]
        if not new_ids and not first:
            return
        self._stored["new_seasons"] = (sent + new_ids)[-MAX_REMEMBERED:]
        self._save()
        if fresh:
            self.coordinator.config_entry.async_create_task(
                self.hass, self._async_send_new_seasons(fresh, combined=first), "anime_tracker_new_seasons"
            )

    def new_season_message(self, item: NewSeason) -> dict[str, Any]:
        """The push message for one new season, with a Plan to watch button."""
        data = self._data(f"anime_season_{item.anime.id}", item.anime.picture)
        data["actions"] = [
            {"action": plan_action(self.coordinator.config_entry.entry_id, item.anime.id), "title": "Plan to watch"}
        ]
        return {
            "title": "New season",
            "message": new_season_text(item, self.coordinator.prefer_english, dt_util.now().date()),
            "data": data,
        }

    async def _async_send_new_seasons(self, items: list[NewSeason], combined: bool) -> None:
        if len(items) == 1 or (not combined and len(items) <= NEW_SEASONS_SINGLE_PUSHES):
            for item in items:
                await self._async_send_all(self.new_season_message(item))
            return
        await self._async_send_all(
            {
                "title": "New seasons",
                "message": new_seasons_text(items, self.coordinator.prefer_english),
                "data": self._data("anime_new_seasons", None),
            }
        )

    # ---- The weekly and yearly overviews ----

    def _save(self) -> None:
        self._store.async_delay_save(lambda: self._stored, 1)

    def _save_week_start(self) -> None:
        data = self.coordinator.data
        if data is None:
            return
        manga = data.manga.values() if data.manga is not None else None
        self._stored["week"] = week_snapshot(data.entries.values(), manga, dt_util.now().date())
        self._save()

    @callback
    def _async_evening(self, now: datetime) -> None:
        local = dt_util.as_local(now)
        if local.weekday() == WEEKLY_WEEKDAY:
            self.coordinator.config_entry.async_create_task(self.hass, self.async_send_weekly(), "anime_tracker_weekly")
        if (local.month, local.day) == YEAR_OVERVIEW_DAY and self.weekly:
            self.coordinator.config_entry.async_create_task(self.hass, self.async_send_year(), "anime_tracker_year")

    @callback
    def _async_midnight(self, _now: datetime) -> None:
        self._check_year()

    async def async_send_weekly(self) -> None:
        """End the week: keep its episodes per anime (for your pace), send the overview when it is on, start anew.

        Nothing is sent for a week without anything watched or read.
        """
        data = self.coordinator.data
        if data is None:
            return
        today = dt_util.now().date()
        start = self._stored.get("week")
        if isinstance(start, dict):
            try:
                since = date.fromisoformat(str(start.get("since")))
            except ValueError:
                since = today - timedelta(days=7)
            self._stored["periods"] = add_pace_period(
                self._stored.get("periods") or (), pace_period(start, data.entries.values(), today)
            )
            if self.weekly:
                manga = data.manga.values() if data.manga is not None else None
                summary = week_summary(start, data.entries.values(), manga, self.coordinator.prefer_english)
                message = week_message(summary, since, today)
                if message is not None:
                    await self._async_send_all({**message, "data": self._data("anime_week", None)})
        self._save_week_start()
        self.coordinator.async_update_listeners()

    def year_snapshot(self, year: int) -> dict[str, Any] | None:
        """Where the year started, when that was kept for this year."""
        snapshot = self._stored.get("year")
        if not isinstance(snapshot, dict):
            return None
        since = parse_day(str(snapshot.get("since") or ""))
        return snapshot if since is not None and since.year == year else None

    def _check_year(self) -> None:
        """Start a new year; the overview of the year that ended is kept for the card first."""
        data = self.coordinator.data
        if data is None:
            return
        today = dt_util.now().date()
        snapshot = self._stored.get("year")
        since = parse_day(str(snapshot.get("since") or "")) if isinstance(snapshot, dict) else None
        if since is not None and since.year >= today.year:
            return
        manga = list(data.manga.values()) if data.manga is not None else None
        if since is not None and isinstance(snapshot, dict):
            self._stored["year_result"] = year_summary(
                since.year, snapshot, data.entries.values(), manga, self.coordinator.prefer_english
            )
        self._stored["year"] = week_snapshot(data.entries.values(), manga, today)
        self._save()
        self.coordinator.async_update_listeners()

    async def async_send_year(self) -> None:
        """Send the overview of this year (nothing when nothing was watched, read or completed)."""
        data = self.coordinator.data
        if data is None:
            return
        year = dt_util.now().year
        manga = data.manga.values() if data.manga is not None else None
        summary = year_summary(
            year, self.year_snapshot(year), data.entries.values(), manga, self.coordinator.prefer_english
        )
        message = year_message(summary)
        if message is not None:
            await self._async_send_all({**message, "data": self._data(f"anime_year_{year}", None)})

    # ---- Sending ----

    def _data(self, tag: str, image: str | None) -> dict[str, Any]:
        data: dict[str, Any] = {"tag": tag, "group": "anime"}
        if image:
            data["image"] = image
        if self.open_path:
            data["url"] = self.open_path
        return data

    async def _async_send_all(self, message: dict[str, Any]) -> None:
        for service in notify_services(self.hass, self.device_ids):
            try:
                await self.hass.services.async_call("notify", service, message, blocking=True)
            except HomeAssistantError as err:
                _LOGGER.warning("Could not send the message with notify.%s: %s", service, err)


# The name of version 0.5.
EpisodeNotifier = Notifier
