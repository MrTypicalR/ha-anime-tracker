"""Application credentials for MyAnimeList: OAuth 2 with PKCE, plain method."""

from __future__ import annotations

import secrets
from typing import Any

from homeassistant.components.application_credentials import AuthorizationServer, ClientCredential
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow

from .const import APICONFIG_URL, MY_REDIRECT_URL, OAUTH2_AUTHORIZE, OAUTH2_TOKEN


class MyAnimeListImplementation(config_entry_oauth2_flow.LocalOAuth2Implementation):
    """OAuth 2 for MyAnimeList.

    MyAnimeList requires PKCE but only supports the plain method, so the code challenge is
    the code verifier itself. Home Assistant's own PKCE class uses S256, which MyAnimeList
    refuses. A new implementation object is made for every login flow, so every flow gets
    its own verifier.
    """

    def __init__(self, hass: HomeAssistant, auth_domain: str, credential: ClientCredential) -> None:
        """Set up the implementation for one set of application credentials."""
        super().__init__(
            hass,
            auth_domain,
            client_id=credential.client_id,
            client_secret=credential.client_secret,
            authorize_url=OAUTH2_AUTHORIZE,
            token_url=OAUTH2_TOKEN,
        )
        self._title = credential.name or credential.client_id
        self._code_verifier = secrets.token_urlsafe(96)  # 128 characters, the maximum allowed

    @property
    def name(self) -> str:
        """Name of the credentials, as shown when choosing between them."""
        return self._title

    @property
    def extra_authorize_data(self) -> dict[str, Any]:
        """PKCE challenge for the authorize request."""
        return {"code_challenge": self._code_verifier, "code_challenge_method": "plain"}

    @property
    def extra_token_resolve_data(self) -> dict[str, Any]:
        """PKCE verifier for the token request."""
        return {"code_verifier": self._code_verifier}


async def async_get_authorization_server(hass: HomeAssistant) -> AuthorizationServer:
    """The MyAnimeList OAuth 2 endpoints."""
    return AuthorizationServer(authorize_url=OAUTH2_AUTHORIZE, token_url=OAUTH2_TOKEN)


async def async_get_auth_implementation(
    hass: HomeAssistant, auth_domain: str, credential: ClientCredential
) -> config_entry_oauth2_flow.AbstractOAuth2Implementation:
    """The implementation with PKCE (plain) that MyAnimeList needs."""
    return MyAnimeListImplementation(hass, auth_domain, credential)


async def async_get_description_placeholders(hass: HomeAssistant) -> dict[str, str]:
    """Links shown in the dialog where the Client ID and secret are entered."""
    return {"apiconfig_url": APICONFIG_URL, "redirect_url": MY_REDIRECT_URL}
