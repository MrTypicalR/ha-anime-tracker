"""Actions of the Anime Tracker integration: mark episodes and chapters as done, change list status, take anime and
manga off the list, read the list, search MyAnimeList and get its suggestions."""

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
    ATTR_CHAPTERS,
    ATTR_CONFIG_ENTRY_ID,
    ATTR_COUNT,
    ATTR_EPISODES,
    ATTR_IS_REREADING,
    ATTR_IS_REWATCHING,
    ATTR_MANGA_ID,
    ATTR_MEDIA,
    ATTR_QUERY,
    ATTR_SCORE,
    ATTR_STATUS,
    ATTR_VOLUMES,
    DOMAIN,
    MEDIA_ANIME,
    MEDIA_MANGA,
    SERVICE_ADD_CHAPTER,
    SERVICE_ADD_EPISODE,
    SERVICE_GET_LIST,
    SERVICE_GET_SUGGESTIONS,
    SERVICE_REMOVE_ANIME,
    SERVICE_REMOVE_MANGA,
    SERVICE_SEARCH,
    SERVICE_SET_LIST_STATUS,
    SERVICE_SET_MANGA_LIST_STATUS,
)
from .coordinator import MyAnimeListCoordinator
from .models import (
    COMPLETED,
    LIST_STATUSES,
    MANGA_STATUSES,
    READING,
    WATCHING,
    AnimeEntry,
    MangaEntry,
    by_status,
    chapter_update,
    list_item,
    manga_list_item,
    manga_search_item,
    progress_update,
    search_item,
    taste_of,
)

_BASE = {
    vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
    vol.Required(ATTR_ANIME_ID): vol.All(vol.Coerce(int), vol.Range(min=1)),
}
REMOVE_ANIME_SCHEMA = vol.Schema(_BASE)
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

_MANGA_BASE = {
    vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
    vol.Required(ATTR_MANGA_ID): vol.All(vol.Coerce(int), vol.Range(min=1)),
}
REMOVE_MANGA_SCHEMA = vol.Schema(_MANGA_BASE)
ADD_CHAPTER_SCHEMA = vol.Schema(
    {**_MANGA_BASE, vol.Optional(ATTR_COUNT, default=1): vol.All(vol.Coerce(int), vol.Range(min=-500, max=500))}
)
SET_MANGA_LIST_STATUS_SCHEMA = vol.Schema(
    {
        **_MANGA_BASE,
        vol.Optional(ATTR_STATUS): vol.In(MANGA_STATUSES),
        vol.Optional(ATTR_CHAPTERS): vol.All(vol.Coerce(int), vol.Range(min=0, max=100000)),
        vol.Optional(ATTR_VOLUMES): vol.All(vol.Coerce(int), vol.Range(min=0, max=10000)),
        vol.Optional(ATTR_SCORE): vol.All(vol.Coerce(int), vol.Range(min=0, max=10)),
        vol.Optional(ATTR_IS_REREADING): cv.boolean,
    }
)


GET_LIST_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(ATTR_MEDIA, default=MEDIA_ANIME): vol.In((MEDIA_ANIME, MEDIA_MANGA)),
        vol.Required(ATTR_STATUS): vol.In(tuple(dict.fromkeys((*LIST_STATUSES, *MANGA_STATUSES)))),
    }
)


SEARCH_SCHEMA = vol.Schema(
    {
        vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string,
        vol.Optional(ATTR_MEDIA, default=MEDIA_ANIME): vol.In((MEDIA_ANIME, MEDIA_MANGA)),
        # MyAnimeList needs at least three characters.
        vol.Required(ATTR_QUERY): vol.All(cv.string, vol.Strip, vol.Length(min=3, max=100)),
    }
)
GET_SUGGESTIONS_SCHEMA = vol.Schema({vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string})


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


def _manga_response(entry: MangaEntry) -> dict[str, Any]:
    return {
        "manga_id": entry.id,
        "title": entry.title,
        "status": entry.list_status,
        "chapters": entry.chapters_read,
        "total_chapters": entry.num_chapters or None,
        "volumes": entry.volumes_read,
        "total_volumes": entry.num_volumes or None,
        "score": entry.score,
        "is_rereading": entry.is_rereading,
    }


async def _async_add_chapter(call: ServiceCall) -> ServiceResponse:
    """Mark the next chapter(s) of a manga as read, or take them back with a negative count."""
    count: int = call.data[ATTR_COUNT]
    if count == 0:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="count_zero")
    coordinator = _coordinator(call.hass, call.data.get(ATTR_CONFIG_ENTRY_ID))
    manga_id: int = call.data[ATTR_MANGA_ID]
    async with coordinator.update_lock:
        entry = await coordinator.async_get_manga(manga_id)
        fields = chapter_update(entry, count, dt_util.now().date().isoformat())
        entry = await coordinator.async_update_manga_list_status(manga_id, fields, allow_fallback=True)
    return _manga_response(entry) if call.return_response else None


async def _async_set_manga_list_status(call: ServiceCall) -> ServiceResponse:
    """Set status, chapters, volumes, score or rereading of a manga."""
    data = call.data
    if not any(key in data for key in (ATTR_STATUS, ATTR_CHAPTERS, ATTR_VOLUMES, ATTR_SCORE, ATTR_IS_REREADING)):
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="nothing_to_change_manga")
    coordinator = _coordinator(call.hass, data.get(ATTR_CONFIG_ENTRY_ID))
    manga_id: int = data[ATTR_MANGA_ID]
    today = dt_util.now().date().isoformat()
    async with coordinator.update_lock:
        entry = await coordinator.async_get_manga(manga_id)
        fields: dict[str, Any] = {}
        if ATTR_STATUS in data:
            fields["status"] = data[ATTR_STATUS]
        if ATTR_CHAPTERS in data:
            chapters: int = data[ATTR_CHAPTERS]
            fields["num_chapters_read"] = min(chapters, entry.num_chapters) if entry.num_chapters else chapters
        if ATTR_VOLUMES in data:
            volumes: int = data[ATTR_VOLUMES]
            fields["num_volumes_read"] = min(volumes, entry.num_volumes) if entry.num_volumes else volumes
        if ATTR_SCORE in data:
            fields["score"] = data[ATTR_SCORE]
        if ATTR_IS_REREADING in data:
            fields["is_rereading"] = data[ATTR_IS_REREADING]
        status = fields.get("status")
        if status == COMPLETED:
            if "num_chapters_read" not in fields and entry.num_chapters:
                fields["num_chapters_read"] = entry.num_chapters
            if "num_volumes_read" not in fields and entry.num_volumes:
                fields["num_volumes_read"] = entry.num_volumes
            if not entry.finish_date:
                fields["finish_date"] = today
        if status in (READING, COMPLETED) and not entry.start_date:
            fields["start_date"] = today
        entry = await coordinator.async_update_manga_list_status(manga_id, fields)
    return _manga_response(entry) if call.return_response else None


async def _async_remove_anime(call: ServiceCall) -> None:
    """Take an anime off the list, with its progress, score and dates."""
    coordinator = _coordinator(call.hass, call.data.get(ATTR_CONFIG_ENTRY_ID))
    async with coordinator.update_lock:
        await coordinator.async_remove_anime(call.data[ATTR_ANIME_ID])


async def _async_remove_manga(call: ServiceCall) -> None:
    """Take a manga off the list, with its progress, score and dates."""
    coordinator = _coordinator(call.hass, call.data.get(ATTR_CONFIG_ENTRY_ID))
    async with coordinator.update_lock:
        await coordinator.async_remove_manga(call.data[ATTR_MANGA_ID])


async def _async_get_list(call: ServiceCall) -> ServiceResponse:
    """The anime or manga under one status of the list, the most recently updated first, with the count per status.

    Anime also get how well they fit your taste; the taste itself is in the response too.
    """
    data = call.data
    coordinator = _coordinator(call.hass, data.get(ATTR_CONFIG_ENTRY_ID))
    status: str = data[ATTR_STATUS]
    english = coordinator.prefer_english
    if data[ATTR_MEDIA] == MEDIA_MANGA:
        if status not in MANGA_STATUSES:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="status_not_for_manga",
                translation_placeholders={"status": status},
            )
        if not coordinator.manga_enabled:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="manga_off")
        taste = None
        # Empty while the manga list could not be fetched; the next update fills it in.
        manga = coordinator.data.manga if coordinator.data is not None else None
        books = list((manga or {}).values())
        items = [manga_list_item(entry, english) for entry in by_status(books, status)]
        counts = {key: len(by_status(books, key)) for key in MANGA_STATUSES}
    else:
        if status not in LIST_STATUSES:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="status_not_for_anime",
                translation_placeholders={"status": status},
            )
        shows = list(coordinator.data.entries.values()) if coordinator.data is not None else []
        taste = taste_of(shows)
        items = [list_item(entry, english, taste) for entry in by_status(shows, status)]
        counts = {key: len(by_status(shows, key)) for key in LIST_STATUSES}
    return {
        "media": data[ATTR_MEDIA],
        "status": status,
        "counts": counts,
        "taste": taste.as_dict() if taste is not None else None,
        "items": items,
    }


async def _async_search(call: ServiceCall) -> ServiceResponse:
    """Anime or manga on MyAnimeList whose title matches, with your list status when they are on your list."""
    data = call.data
    coordinator = _coordinator(call.hass, data.get(ATTR_CONFIG_ENTRY_ID))
    query: str = data[ATTR_QUERY]
    english = coordinator.prefer_english
    if data[ATTR_MEDIA] == MEDIA_MANGA:
        if not coordinator.manga_enabled:
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="manga_off")
        items = [manga_search_item(entry, english) for entry in await coordinator.async_search_manga(query)]
    else:
        items = [search_item(entry, english) for entry in await coordinator.async_search_anime(query)]
    return {"media": data[ATTR_MEDIA], "query": query, "items": items}


async def _async_get_suggestions(call: ServiceCall) -> ServiceResponse:
    """Anime MyAnimeList suggests for you, based on your list; only those not on your list."""
    coordinator = _coordinator(call.hass, call.data.get(ATTR_CONFIG_ENTRY_ID))
    english = coordinator.prefer_english
    return {"items": [search_item(entry, english) for entry in await coordinator.async_get_suggestions()]}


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
    hass.services.async_register(
        DOMAIN,
        SERVICE_ADD_CHAPTER,
        _async_add_chapter,
        schema=ADD_CHAPTER_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_MANGA_LIST_STATUS,
        _async_set_manga_list_status,
        schema=SET_MANGA_LIST_STATUS_SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    hass.services.async_register(DOMAIN, SERVICE_REMOVE_ANIME, _async_remove_anime, schema=REMOVE_ANIME_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_REMOVE_MANGA, _async_remove_manga, schema=REMOVE_MANGA_SCHEMA)
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_LIST,
        _async_get_list,
        schema=GET_LIST_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SEARCH,
        _async_search,
        schema=SEARCH_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_GET_SUGGESTIONS,
        _async_get_suggestions,
        schema=GET_SUGGESTIONS_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
