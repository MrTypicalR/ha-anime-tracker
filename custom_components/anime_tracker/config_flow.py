"""Config flow for Anime Tracker: log in to MyAnimeList with OAuth 2, and options."""

from __future__ import annotations

from collections.abc import Mapping
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntry, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    DeviceSelector,
    DeviceSelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .api import MyAnimeListAuthError, MyAnimeListClient, MyAnimeListError
from .const import (
    CONF_ENGLISH_TITLES,
    CONF_MANGA,
    CONF_NEW_SEASONS,
    CONF_NOTIFY,
    CONF_NOTIFY_DEVICES,
    CONF_NOTIFY_PATH,
    CONF_NOTIFY_PREMIERE,
    CONF_NOTIFY_SEASON,
    CONF_SCAN_INTERVAL,
    CONF_SEASON,
    CONF_STREAMING_FIRST,
    CONF_USE_ANILIST,
    CONF_WEEKLY,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_STREAMING_FIRST,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    STREAMING_CHOICES,
)


class MyAnimeListFlowHandler(config_entry_oauth2_flow.AbstractOAuth2FlowHandler, domain=DOMAIN):
    """Log in to MyAnimeList; one entry per MyAnimeList account."""

    DOMAIN = DOMAIN
    VERSION = 1

    @property
    def logger(self) -> logging.Logger:
        """Logger of the flow."""
        return logging.getLogger(__name__)

    async def async_oauth_create_entry(self, data: dict[str, Any]) -> ConfigFlowResult:
        """Check the login by fetching the user, then create or update the entry."""
        access_token = str(data["token"]["access_token"])

        async def token() -> str:
            return access_token

        client = MyAnimeListClient(async_get_clientsession(self.hass), token)
        try:
            user = await client.async_get_user()
        except MyAnimeListAuthError:
            return self.async_abort(reason="oauth_unauthorized")
        except MyAnimeListError as err:
            self.logger.warning("Could not fetch the MyAnimeList user after logging in: %s", err)
            return self.async_abort(reason="cannot_connect")
        if not user.id:
            return self.async_abort(reason="cannot_connect")

        await self.async_set_unique_id(str(user.id))
        if self.source == SOURCE_REAUTH:
            self._abort_if_unique_id_mismatch(reason="wrong_account")
            return self.async_update_reload_and_abort(self._get_reauth_entry(), data_updates=data)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=user.name or "Anime Tracker", data=data)

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """The login stopped working."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Ask before sending the user to MyAnimeList again."""
        if user_input is None:
            return self.async_show_form(step_id="reauth_confirm")
        return await self.async_step_user()

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """The options of an entry."""
        return MyAnimeListOptionsFlow()


class MyAnimeListOptionsFlow(OptionsFlow):
    """Update interval, title language, AniList schedules and streaming, manga, seasons and the messages."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show and save the options."""
        if user_input is not None:
            user_input[CONF_SCAN_INTERVAL] = int(user_input[CONF_SCAN_INTERVAL])
            user_input[CONF_NOTIFY_DEVICES] = list(user_input.get(CONF_NOTIFY_DEVICES) or [])
            user_input[CONF_NOTIFY_PATH] = str(user_input.get(CONF_NOTIFY_PATH) or "").strip()
            user_input[CONF_STREAMING_FIRST] = str(user_input.get(CONF_STREAMING_FIRST) or "").strip()
            return self.async_create_entry(data=user_input)
        schema = vol.Schema(
            {
                vol.Required(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): NumberSelector(
                    NumberSelectorConfig(
                        min=MIN_SCAN_INTERVAL,
                        max=MAX_SCAN_INTERVAL,
                        step=1,
                        mode=NumberSelectorMode.BOX,
                        unit_of_measurement="min",
                    )
                ),
                vol.Required(CONF_ENGLISH_TITLES, default=False): BooleanSelector(),
                vol.Required(CONF_USE_ANILIST, default=True): BooleanSelector(),
                vol.Optional(CONF_STREAMING_FIRST, default=DEFAULT_STREAMING_FIRST): SelectSelector(
                    SelectSelectorConfig(
                        options=list(STREAMING_CHOICES), custom_value=True, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
                vol.Required(CONF_MANGA, default=True): BooleanSelector(),
                vol.Required(CONF_SEASON, default=True): BooleanSelector(),
                vol.Required(CONF_NEW_SEASONS, default=True): BooleanSelector(),
                vol.Required(CONF_NOTIFY, default=False): BooleanSelector(),
                vol.Required(CONF_NOTIFY_SEASON, default=False): BooleanSelector(),
                vol.Required(CONF_NOTIFY_PREMIERE, default=False): BooleanSelector(),
                vol.Required(CONF_WEEKLY, default=False): BooleanSelector(),
                vol.Optional(CONF_NOTIFY_DEVICES): DeviceSelector(
                    DeviceSelectorConfig(integration="mobile_app", multiple=True)
                ),
                vol.Optional(CONF_NOTIFY_PATH): TextSelector(),
            }
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(schema, self.config_entry.options),
        )
