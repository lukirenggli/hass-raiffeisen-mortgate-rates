"""One refresh button per group, all using the same coordinator."""
from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import GROUP_NAMES
from .coordinator import RaiffeisenCoordinator
from .entity import group_device

PARALLEL_UPDATES = 1

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([RaiffeisenRefreshButton(entry.runtime_data, group) for group in GROUP_NAMES])

class RaiffeisenRefreshButton(CoordinatorEntity[RaiffeisenCoordinator], ButtonEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "refresh"
    _attr_icon = "mdi:refresh"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: RaiffeisenCoordinator, group: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.bankcode}_{group.lower()}_refresh"
        self._attr_device_info = group_device(coordinator.bankcode, group)

    @property
    def available(self) -> bool:
        return True  # Recovery remains available when an API update failed.

    async def async_press(self) -> None:
        await self.coordinator.async_request_refresh()
