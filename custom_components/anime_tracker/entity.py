"""Base entity for the Anime Tracker integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import MyAnimeListCoordinator


class MyAnimeListEntity(CoordinatorEntity[MyAnimeListCoordinator]):
    """An entity of one MyAnimeList account, named through the translations."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: MyAnimeListCoordinator, key: str) -> None:
        """Set the unique ID, the name key and the device of the account."""
        super().__init__(coordinator)
        user = coordinator.data.user
        self._attr_unique_id = f"{user.id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, str(user.id))},
            name="Anime Tracker",
            model="MyAnimeList account",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=user.profile_url,
        )
