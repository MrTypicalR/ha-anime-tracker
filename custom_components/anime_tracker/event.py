"""Event entity that fires when an episode of something you watch has aired."""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import EVENT_NEW_EPISODE
from .coordinator import MyAnimeListConfigEntry, MyAnimeListCoordinator, MyAnimeListData
from .entity import MyAnimeListEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyAnimeListConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the new-episode event of a MyAnimeList account."""
    async_add_entities([MyAnimeListNewEpisode(entry.runtime_data)])


class MyAnimeListNewEpisode(MyAnimeListEntity, EventEntity):
    """Fires once per new episode of an anime on the Watching list that you have not seen yet."""

    _attr_event_types = [EVENT_NEW_EPISODE]

    def __init__(self, coordinator: MyAnimeListCoordinator) -> None:
        """Set up the event; what is already known at start does not fire."""
        super().__init__(coordinator, "new_episode")
        self._handled: MyAnimeListData | None = coordinator.data

    @callback
    def _handle_coordinator_update(self) -> None:
        data = self.coordinator.data
        # The same data comes back when an update fails; fire only for data not seen before.
        if data is not None and data is not self._handled:
            self._handled = data
            for new in data.new_episodes:
                entry = new.entry
                self._trigger_event(
                    EVENT_NEW_EPISODE,
                    {
                        "anime_id": entry.id,
                        "title": entry.display_title(self.coordinator.prefer_english),
                        "episode": new.episode,
                        "url": entry.url,
                        "picture": entry.picture,
                    },
                )
                self.async_write_ha_state()
        super()._handle_coordinator_update()
