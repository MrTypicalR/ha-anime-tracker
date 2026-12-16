"""The Anime Tracker integration: your MyAnimeList anime list, broadcasts and progress in Home Assistant."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow, config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .api import AniListClient, MyAnimeListClient
from .const import CARD_FILENAME, CONF_NEW_SEASONS, CONF_USE_ANILIST, DOMAIN, FRONTEND_URL_BASE
from .coordinator import MyAnimeListConfigEntry, MyAnimeListCoordinator
from .notifier import Notifier, account_store
from .services import async_setup_services

PLATFORMS: list[Platform] = [Platform.CALENDAR, Platform.EVENT, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard card and register the actions."""
    integration = await async_get_integration(hass, DOMAIN)
    if hass.http is not None:
        await hass.http.async_register_static_paths(
            [StaticPathConfig(FRONTEND_URL_BASE, str(Path(__file__).parent / "frontend"), cache_headers=False)]
        )
    if "frontend" in hass.config.components:
        add_extra_js_url(hass, f"{FRONTEND_URL_BASE}/{CARD_FILENAME}?v={integration.version}")
    async_setup_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: MyAnimeListConfigEntry) -> bool:
    """Set up a MyAnimeList account."""
    implementation = await config_entry_oauth2_flow.async_get_config_entry_implementation(hass, entry)
    oauth_session = config_entry_oauth2_flow.OAuth2Session(hass, entry, implementation)

    async def access_token() -> str:
        await oauth_session.async_ensure_token_valid()
        return str(oauth_session.token["access_token"])

    session = async_get_clientsession(hass)
    anilist = AniListClient(session) if entry.options.get(CONF_USE_ANILIST, True) else None
    # New seasons ask AniList for whole seasons only, so they work without the AniList schedules too.
    seasons_client = (anilist or AniListClient(session)) if entry.options.get(CONF_NEW_SEASONS, True) else None
    coordinator = MyAnimeListCoordinator(
        hass, entry, MyAnimeListClient(session, access_token), anilist, seasons_client
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(coordinator.cancel_tick)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    notifier = Notifier(hass, coordinator)
    for stop in await notifier.async_setup():
        entry.async_on_unload(stop)

    # Token refreshes update the entry too; reload only when the options change.
    options = dict(entry.options)

    async def _async_entry_updated(hass: HomeAssistant, updated: MyAnimeListConfigEntry) -> None:
        if dict(updated.options) != options:
            await hass.config_entries.async_reload(updated.entry_id)

    entry.async_on_unload(entry.add_update_listener(_async_entry_updated))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MyAnimeListConfigEntry) -> bool:
    """Unload a MyAnimeList account."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: MyAnimeListConfigEntry) -> None:
    """Remove what the messages kept (new seasons sent, start of the week)."""
    await account_store(hass, entry.entry_id).async_remove()
    hass.data.get(f"{DOMAIN}_stores", {}).pop(entry.entry_id, None)
