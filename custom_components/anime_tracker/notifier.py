"""Push notifications for new episodes, sent straight to the phones chosen in the options."""

from __future__ import annotations

from collections.abc import Iterable
import logging
from typing import Any

from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.util import slugify

from .const import CONF_NOTIFY, CONF_NOTIFY_DEVICES, CONF_NOTIFY_PATH
from .coordinator import MyAnimeListCoordinator, MyAnimeListData, NewEpisode

_LOGGER = logging.getLogger(__name__)


def notify_services(hass: HomeAssistant, device_ids: Iterable[str]) -> list[str]:
    """The notify services (mobile_app_...) of the chosen phones."""
    registry = dr.async_get(hass)
    services: list[str] = []
    for device_id in device_ids:
        device = registry.async_get(device_id)
        if device is None:
            continue
        for entry_id in device.config_entries:
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry is None or entry.domain != "mobile_app":
                continue
            service = f"mobile_app_{slugify(str(entry.data.get('device_name') or device.name or ''))}"
            if not hass.services.has_service("notify", service):
                _LOGGER.warning("The phone %s has no notify service %s", device.name, service)
            elif service not in services:
                services.append(service)
    return services


class EpisodeNotifier:
    """Sends a push message for every new episode the coordinator finds."""

    def __init__(self, hass: HomeAssistant, coordinator: MyAnimeListCoordinator) -> None:
        """Read the options; nothing is sent when notifications are off."""
        self.hass = hass
        self.coordinator = coordinator
        options = coordinator.config_entry.options
        self.enabled = bool(options.get(CONF_NOTIFY, False))
        self.device_ids: list[str] = list(options.get(CONF_NOTIFY_DEVICES) or [])
        self.open_path = str(options.get(CONF_NOTIFY_PATH) or "").strip()
        self._handled: MyAnimeListData | None = coordinator.data

    @callback
    def async_start(self) -> CALLBACK_TYPE | None:
        """Listen to the coordinator; None when notifications are off."""
        if not self.enabled or not self.device_ids:
            return None
        return self.coordinator.async_add_listener(self._async_updated)

    @callback
    def _async_updated(self) -> None:
        data = self.coordinator.data
        # The same data comes back when an update fails; send only for data not seen before.
        if data is None or data is self._handled:
            return
        self._handled = data
        if data.new_episodes:
            self.coordinator.config_entry.async_create_task(
                self.hass, self.async_send(data.new_episodes), "anime_tracker_notify"
            )

    def message(self, new: NewEpisode) -> dict[str, Any]:
        """The push message for one new episode. English, like the other pushes."""
        entry = new.entry
        title = entry.display_title(self.coordinator.prefer_english)
        data: dict[str, Any] = {"tag": f"anime_{entry.id}_{new.episode}", "group": "anime"}
        if entry.picture:
            data["image"] = entry.picture
        if self.open_path:
            data["url"] = self.open_path
        return {"title": "New episode", "message": f"{title}: episode {new.episode} is out.", "data": data}

    async def async_send(self, new_episodes: Iterable[NewEpisode]) -> None:
        """Send the messages to every chosen phone."""
        services = notify_services(self.hass, self.device_ids)
        for new in new_episodes:
            message = self.message(new)
            for service in services:
                try:
                    await self.hass.services.async_call("notify", service, message, blocking=True)
                except HomeAssistantError as err:
                    _LOGGER.warning("Could not send the new-episode message with notify.%s: %s", service, err)
