"""Calendar with the broadcasts of what you watch, and premieres of what you plan to watch."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import MyAnimeListConfigEntry, MyAnimeListCoordinator
from .entity import MyAnimeListEntity
from .models import Airing, AnimeEntry, upcoming_airings

PARALLEL_UPDATES = 0
NEXT_HORIZON = timedelta(days=400)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyAnimeListConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the broadcast calendar of a MyAnimeList account."""
    async_add_entities([MyAnimeListCalendar(entry.runtime_data)])


class MyAnimeListCalendar(MyAnimeListEntity, CalendarEntity):
    """Broadcasts, as far ahead as they are known."""

    def __init__(self, coordinator: MyAnimeListCoordinator) -> None:
        """Set up the calendar."""
        super().__init__(coordinator, "broadcasts")

    @property
    def event(self) -> CalendarEvent | None:
        """The broadcast that is on now, or else the next one."""
        now = dt_util.utcnow()
        found = upcoming_airings(self.coordinator.data.entries.values(), now, now + NEXT_HORIZON)
        return self._event(*found[0]) if found else None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Broadcasts between start_date and end_date."""
        found = upcoming_airings(list(self.coordinator.data.entries.values()), start_date, end_date)
        return [self._event(entry, airing) for entry, airing in found]

    def _event(self, entry: AnimeEntry, airing: Airing) -> CalendarEvent:
        title = entry.display_title(self.coordinator.prefer_english)
        summary = f"{title} #{airing.episode}" if airing.episode is not None else title
        lines = [entry.url, *(f"{site}: {url}" for site, url in entry.streaming)]
        uid_part = airing.episode if airing.episode is not None else int(airing.airing_at.timestamp())
        return CalendarEvent(
            start=airing.airing_at,
            end=airing.airing_at + timedelta(minutes=entry.minutes),
            summary=summary,
            description="\n".join(lines),
            location=entry.streaming[0][0] if entry.streaming else None,
            uid=f"anime-tracker-{entry.id}-{uid_part}",
        )
