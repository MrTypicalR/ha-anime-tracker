"""Diagnostics for the Anime Tracker integration. Holds no login data and no titles."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .coordinator import MyAnimeListConfigEntry
from .models import SOURCE_ANILIST, SOURCE_BROADCAST, manga_status_counts, status_counts

TO_REDACT = {"token", "access_token", "refresh_token", "auth_implementation"}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: MyAnimeListConfigEntry) -> dict[str, Any]:
    """Counts and settings that help to find problems."""
    coordinator = entry.runtime_data
    data = coordinator.data
    entries = list(data.entries.values())
    watching = [item for item in entries if item.in_watching]
    return {
        "options": dict(entry.options),
        "data": async_redact_data(dict(entry.data), TO_REDACT),
        "last_update_success": coordinator.last_update_success,
        "fetched_at": data.updated_at.isoformat(),
        "statistics_keys": sorted(data.user.statistics),
        "status_counts": status_counts(entries),
        "watching": {
            "anilist_schedule": sum(1 for item in watching if item.schedule_source == SOURCE_ANILIST),
            "broadcast_slot": sum(1 for item in watching if item.schedule_source == SOURCE_BROADCAST),
            "no_schedule": sum(1 for item in watching if item.schedule_source is None),
            "with_streaming_links": sum(1 for item in watching if item.streaming),
        },
        "manga_status_counts": manga_status_counts(data.manga.values()) if data.manga is not None else None,
        "season": (
            {"season": f"{data.season.season} {data.season.year}", "anime": len(data.season.entries)}
            if data.season is not None
            else None
        ),
    }
