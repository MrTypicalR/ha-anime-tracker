"""Sensors of the Anime Tracker integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.util import dt as dt_util

from .const import DOMAIN, SEASON_LIMIT, SEASON_TASTE_LIMIT, UPCOMING_LIMIT, UPCOMING_WINDOW
from .coordinator import MyAnimeListConfigEntry, MyAnimeListCoordinator
from .entity import MyAnimeListEntity
from .models import (
    SEASON_URL,
    Airing,
    AnimeEntry,
    MangaEntry,
    card_item,
    catch_up,
    manga_card_item,
    manga_status_counts,
    new_season_item,
    reading_sorted,
    season_items,
    days_watched,
    episodes_watched,
    mean_score,
    status_counts,
    taste_of,
    upcoming_airings,
    upcoming_item,
    watching_sorted,
    year_summary,
)

PARALLEL_UPDATES = 0
# The next broadcast is looked for this far ahead (premieres are often announced months early).
NEXT_HORIZON = timedelta(days=400)


@dataclass(frozen=True, kw_only=True)
class MyAnimeListSensorDescription(SensorEntityDescription):
    """How a sensor gets its value and attributes from the coordinator."""

    value_fn: Callable[[MyAnimeListCoordinator], StateType | datetime]
    attrs_fn: Callable[[MyAnimeListCoordinator], dict[str, Any]] | None = None
    feature: str | None = None  # "manga", "season" or "new_seasons": only when that part is switched on


def _entries(coordinator: MyAnimeListCoordinator) -> list[AnimeEntry]:
    return list(coordinator.data.entries.values())


def _count(status: str) -> Callable[[MyAnimeListCoordinator], int]:
    return lambda coordinator: status_counts(_entries(coordinator))[status]


def _watching_item(entry: AnimeEntry, coordinator: MyAnimeListCoordinator, today: date) -> dict[str, Any]:
    item = card_item(entry, coordinator.prefer_english)
    item["catch_up"] = catch_up(entry, coordinator.history.get("periods") or (), today)
    return item


def _watching_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    data = coordinator.data
    today = dt_util.now().date()
    return {
        "items": [_watching_item(entry, coordinator, today) for entry in watching_sorted(data.entries.values())],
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


def _manga(coordinator: MyAnimeListCoordinator) -> list[MangaEntry] | None:
    manga = coordinator.data.manga
    return None if manga is None else list(manga.values())


def _manga_count(status: str) -> Callable[[MyAnimeListCoordinator], int | None]:
    def value(coordinator: MyAnimeListCoordinator) -> int | None:
        manga = _manga(coordinator)
        return None if manga is None else manga_status_counts(manga)[status]

    return value


def _reading_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    manga = _manga(coordinator) or []
    return {
        "items": [manga_card_item(entry, coordinator.prefer_english) for entry in reading_sorted(manga)],
        "config_entry_id": coordinator.config_entry.entry_id,
    }


def _season_value(coordinator: MyAnimeListCoordinator) -> str | None:
    season = coordinator.data.season
    return None if season is None else f"{season.season} {season.year}"


def _season_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    season = coordinator.data.season
    if season is None:
        return {"items": []}
    taste = taste_of(coordinator.data.entries.values())
    return {
        "season": season.season,
        "year": season.year,
        "url": SEASON_URL.format(season.year, season.season),
        "items": season_items(
            season.entries,
            coordinator.data.entries,
            season.year,
            season.season,
            coordinator.prefer_english,
            SEASON_LIMIT,
            taste,
            SEASON_TASTE_LIMIT,
        ),
        "taste": taste.as_dict() if taste is not None else None,
        "config_entry_id": coordinator.config_entry.entry_id,
    }


def _new_seasons_value(coordinator: MyAnimeListCoordinator) -> int | None:
    found = coordinator.data.new_seasons
    return None if found is None else len(found)


def _new_seasons_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    found = coordinator.data.new_seasons or ()
    return {
        "items": [new_season_item(item, coordinator.prefer_english) for item in found],
        "config_entry_id": coordinator.config_entry.entry_id,
    }


def _year(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    """This year so far; exact when the integration was there from the first days of the year."""
    year = dt_util.now().year
    snapshot = coordinator.history.get("year")
    if not (isinstance(snapshot, dict) and str(snapshot.get("since") or "").startswith(f"{year}-")):
        snapshot = None
    return year_summary(year, snapshot, _entries(coordinator), _manga(coordinator), coordinator.prefer_english)


def _year_attrs(coordinator: MyAnimeListCoordinator) -> dict[str, Any]:
    attrs = _year(coordinator)
    attrs.pop("episodes", None)
    previous = coordinator.history.get("year_result")
    attrs["previous"] = previous if isinstance(previous, dict) and previous.get("year") == attrs["year"] - 1 else None
    attrs["config_entry_id"] = coordinator.config_entry.entry_id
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
    MyAnimeListSensorDescription(
        key="reading",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda coordinator: None if (manga := _manga(coordinator)) is None else len(reading_sorted(manga)),
        attrs_fn=_reading_attrs,
        feature="manga",
    ),
    MyAnimeListSensorDescription(
        key="manga_completed",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_manga_count("completed"),
        feature="manga",
    ),
    MyAnimeListSensorDescription(
        key="plan_to_read",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_manga_count("plan_to_read"),
        feature="manga",
    ),
    MyAnimeListSensorDescription(
        key="season",
        value_fn=_season_value,
        attrs_fn=_season_attrs,
        feature="season",
    ),
    MyAnimeListSensorDescription(
        key="new_seasons",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_new_seasons_value,
        attrs_fn=_new_seasons_attrs,
        feature="new_seasons",
    ),
    MyAnimeListSensorDescription(
        key="year",
        value_fn=lambda coordinator: _year(coordinator)["episodes"],
        attrs_fn=_year_attrs,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MyAnimeListConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of a MyAnimeList account; those of a part that is switched off are removed."""
    coordinator = entry.runtime_data
    features = {
        "manga": coordinator.manga_enabled,
        "season": coordinator.season_enabled,
        "new_seasons": coordinator.new_seasons_enabled,
    }
    registry = er.async_get(hass)
    wanted: list[MyAnimeListSensorDescription] = []
    for description in SENSORS:
        if description.feature is None or features[description.feature]:
            wanted.append(description)
            continue
        unique_id = f"{coordinator.data.user.id}_{description.key}"
        if entity_id := registry.async_get_entity_id("sensor", DOMAIN, unique_id):
            registry.async_remove(entity_id)
    async_add_entities(MyAnimeListSensor(coordinator, description) for description in wanted)


class MyAnimeListSensor(MyAnimeListEntity, SensorEntity):
    """A sensor of a MyAnimeList account."""

    entity_description: MyAnimeListSensorDescription
    # The lists for the card change often and are large; keep them out of the database.
    _unrecorded_attributes = frozenset(
        {
            "items",
            "upcoming",
            "user",
            "profile_url",
            "config_entry_id",
            "url",
            "picture",
            "season",
            "year",
            "exact",
            "since",
            "minutes",
            "anime",
            "completed",
            "chapters",
            "manga_completed",
            "most_watched",
            "top_rated",
            "previous",
            "taste",
        }
    )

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
