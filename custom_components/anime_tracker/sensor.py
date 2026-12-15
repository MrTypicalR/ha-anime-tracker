"""Sensors of the Anime Tracker integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.util import dt as dt_util

from .const import UPCOMING_LIMIT, UPCOMING_WINDOW
from .coordinator import MyAnimeListConfigEntry, MyAnimeListCoordinator
from .entity import MyAnimeListEntity
from .models import (
    Airing,
    AnimeEntry,
    card_item,
    days_watched,
    episodes_watched,
    mean_score,
    status_counts,
    upcoming_airings,
    upcoming_item,
    watching_sorted,
)

PARALLEL_UPDATES = 0
# The next broadcast is looked for this far ahead (premieres are often announced months early).
NEXT_HORIZON = timedelta(days=400)


@dataclass(frozen=True, kw_only=True)
class MyAnimeListSensorDescription(SensorEntityDescription):
    """How a sensor gets its value and attributes from the coordinator."""

    value_fn: Callable[[MyAnimeListCoordinator], StateType | datetime]
    attrs_fn: Callable[[MyAnimeListCoordinator], dict[str, Any]] | None = None


def _entries(coordinator: MyAnimeListCoordinator) -> list[AnimeEntry]:
    return list(coordinator.data.entries.values())


def _count(status: str) -> Callable[[MyAnimeListCoordinator], int]:
    return lambda coordinator: status_counts(_entries(coordinator))[status]


def _watching_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    data = coordinator.data
    return {
        "items": [card_item(entry, coordinator.prefer_english) for entry in watching_sorted(data.entries.values())],
        "user": data.user.name,
        "profile_url": data.user.profile_url,
        "config_entry_id": coordinator.config_entry.entry_id,
    }


def _behind(coordinator: MyAnimeListCoordinator) -> int:
    return sum(entry.behind or 0 for entry in watching_sorted(coordinator.data.entries.values()))


def _behind_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    return {
        "items": [
            {"id": entry.id, "title": entry.display_title(coordinator.prefer_english), "behind": entry.behind}
            for entry in watching_sorted(coordinator.data.entries.values())
            if entry.behind
        ]
    }


def _upcoming(coordinator: MyAnimeListCoordinator) -> list[tuple[AnimeEntry, Airing]]:
    now = dt_util.utcnow()
    return upcoming_airings(coordinator.data.entries.values(), now, now + NEXT_HORIZON)


def _next_value(coordinator: MyAnimeListCoordinator) -> datetime | None:
    upcoming = _upcoming(coordinator)
    return upcoming[0][1].airing_at if upcoming else None


def _next_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    upcoming = _upcoming(coordinator)
    window_end = dt_util.utcnow() + UPCOMING_WINDOW
    attrs: dict[str, Any] = {
        "upcoming": [
            upcoming_item(entry, airing, coordinator.prefer_english)
            for entry, airing in upcoming
            if airing.airing_at <= window_end
        ][:UPCOMING_LIMIT]
    }
    if upcoming:
        entry, airing = upcoming[0]
        attrs.update(
            {
                "anime_id": entry.id,
                "title": entry.display_title(coordinator.prefer_english),
                "episode": airing.episode,
                "url": entry.url,
                "picture": entry.picture,
            }
        )
    return attrs


SENSORS: tuple[MyAnimeListSensorDescription, ...] = (
    MyAnimeListSensorDescription(
        key="watching",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda coordinator: len(watching_sorted(coordinator.data.entries.values())),
        attrs_fn=_watching_attrs,
    ),
    MyAnimeListSensorDescription(
        key="episodes_behind",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_behind,
        attrs_fn=_behind_attrs,
    ),
    MyAnimeListSensorDescription(
        key="next_episode",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=_next_value,
        attrs_fn=_next_attrs,
    ),
    MyAnimeListSensorDescription(
        key="completed",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_count("completed"),
    ),
    MyAnimeListSensorDescription(
        key="plan_to_watch",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_count("plan_to_watch"),
    ),
    MyAnimeListSensorDescription(
        key="on_hold",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_count("on_hold"),
    ),
    MyAnimeListSensorDescription(
        key="dropped",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_count("dropped"),
    ),
    MyAnimeListSensorDescription(
        key="total_entries",
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_count("total"),
    ),
    MyAnimeListSensorDescription(
        key="days_watched",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.DAYS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda coordinator: days_watched(coordinator.data.user, _entries(coordinator)),
    ),
    MyAnimeListSensorDescription(
        key="episodes_watched",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda coordinator: episodes_watched(coordinator.data.user, _entries(coordinator)),
    ),
    MyAnimeListSensorDescription(
        key="mean_score",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=lambda coordinator: mean_score(coordinator.data.user, _entries(coordinator)),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyAnimeListConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of a MyAnimeList account."""
    coordinator = entry.runtime_data
    async_add_entities(MyAnimeListSensor(coordinator, description) for description in SENSORS)


class MyAnimeListSensor(MyAnimeListEntity, SensorEntity):
    """A sensor of a MyAnimeList account."""

    entity_description: MyAnimeListSensorDescription
    # The lists for the card change often and are large; keep them out of the database.
    _unrecorded_attributes = frozenset({"items", "upcoming", "user", "profile_url", "config_entry_id", "url", "picture"})

    def __init__(self, coordinator: MyAnimeListCoordinator, description: MyAnimeListSensorDescription) -> None:
        """Set up the sensor from its description."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType | datetime:
        """The value, worked out from the coordinator's data."""
        return self.entity_description.value_fn(self.coordinator)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Lists and details for the card and for automations."""
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator)
