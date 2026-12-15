"""Actions of the Anime Tracker integration: mark episodes as watched and change list status."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.util import dt as dt_util

from .const import (
    ATTR_ANIME_ID,
    ATTR_CONFIG_ENTRY_ID,
    ATTR_COUNT,
    ATTR_EPISODES,
    ATTR_IS_REWATCHING,
    ATTR_SCORE,
    ATTR_STATUS,
    DOMAIN,
    SERVICE_ADD_EPISODE,
    SERVICE_SET_LIST_STATUS,
)
from .coordinator import MyAnimeListCoordinator
from .models import COMPLETED, LIST_STATUSES, WATCHING, AnimeEntry, progress_update

_BASE = {
    vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
    vol.Required(ATTR_ANIME_ID): vol.All(vol.Coerce(int), vol.Range(min=1)),
}
ADD_EPISODE_SCHEMA = vol.Schema(
    {**_BASE, vol.Optional(ATTR_COUNT, default=1): vol.All(vol.Coerce(int), vol.Range(min=-100, max=100))}
)
SET_LIST_STATUS_SCHEMA = vol.Schema(
    {
        **_BASE,
        vol.Optional(ATTR_STATUS): vol.In(LIST_STATUSES),
        vol.Optional(ATTR_EPISODES): vol.All(vol.Coerce(int), vol.Range(min=0, max=100000)),
        vol.Optional(ATTR_SCORE): vol.All(vol.Coerce(int), vol.Range(min=0, max=10)),
        vol.Optional(ATTR_IS_REWATCHING): cv.boolean,
    }
)


def _coordinator(hass: HomeAssistant, entry_id: str | None) -> MyAnimeListCoordinator:
    """The coordinator of the given entry, or of the only loaded entry."""
    if entry_id:
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry is None or entry.domain != DOMAIN:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="entry_not_found")
        if entry.state is not ConfigEntryState.LOADED:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="entry_not_loaded")
        return entry.runtime_data
    loaded = [entry for entry in hass.config_entries.async_entries(DOMAIN) if entry.state is ConfigEntryState.LOADED]
    if not loaded:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="entry_not_loaded")
    if len(loaded) > 1:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="entry_ambiguous")
    return loaded[0].runtime_data


def _response(entry: AnimeEntry) -> dict[str, Any]:
    return {
        "anime_id": entry.id,
        "title": entry.title,
        "status": entry.list_status,
        "episodes": entry.episodes_watched,
        "total": entry.total_episodes,
        "score": entry.score,
        "is_rewatching": entry.is_rewatching,
    }


async def _async_add_episode(call: ServiceCall) -> ServiceResponse:
    """Mark the next episode(s) as watched, or take them back with a negative count."""
    count: int = call.data[ATTR_COUNT]
    if count == 0:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="count_zero")
    coordinator = _coordinator(call.hass, call.data.get(ATTR_CONFIG_ENTRY_ID))
    anime_id: int = call.data[ATTR_ANIME_ID]
    async with coordinator.update_lock:
        entry = await coordinator.async_get_entry(anime_id)
        fields = progress_update(entry, count, dt_util.now().date().isoformat())
        entry = await coordinator.async_update_list_status(anime_id, fields, allow_fallback=True)
    return _response(entry) if call.return_response else None


async def _async_set_list_status(call: ServiceCall) -> ServiceResponse:
    """Set status, episode count, score or rewatching of an anime."""
    data = call.data
    if not any(key in data for key in (ATTR_STATUS, ATTR_EPISODES, ATTR_SCORE, ATTR_IS_REWATCHING)):
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="nothing_to_change")
    coordinator = _coordinator(call.hass, data.get(ATTR_CONFIG_ENTRY_ID))
    anime_id: int = data[ATTR_ANIME_ID]
    today = dt_util.now().date().isoformat()
    async with coordinator.update_lock:
        entry = await coordinator.async_get_entry(anime_id)
        fields: dict[str, Any] = {}
        if ATTR_STATUS in data:
            fields["status"] = data[ATTR_STATUS]
        if ATTR_EPISODES in data:
            episodes: int = data[ATTR_EPISODES]
            fields["num_watched_episodes"] = min(episodes, entry.num_episodes) if entry.num_episodes else episodes
        if ATTR_SCORE in data:
            fields["score"] = data[ATTR_SCORE]
        if ATTR_IS_REWATCHING in data:
            fields["is_rewatching"] = data[ATTR_IS_REWATCHING]
        status = fields.get("status")
        if status == COMPLETED:
            if "num_watched_episodes" not in fields and entry.num_episodes:
                fields["num_watched_episodes"] = entry.num_episodes
            if not entry.finish_date:
                fields["finish_date"] = today
        if status in (WATCHING, COMPLETED) and not entry.start_date:
            fields["start_date"] = today
        entry = await coordinator.async_update_list_status(anime_id, fields)
    return _response(entry) if call.return_response else None


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register the actions."""
    hass.services.async_register(
        DOMAIN,
        SERVICE_ADD_EPISODE,
        _async_add_episode,
        schema=ADD_EPISODE_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_LIST_STATUS,
        _async_set_list_status,
        schema=SET_LIST_STATUS_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
