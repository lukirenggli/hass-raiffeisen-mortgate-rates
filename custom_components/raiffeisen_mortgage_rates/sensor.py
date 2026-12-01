"""Numeric rate sensors; new API variants are added dynamically."""
from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .coordinator import RaiffeisenCoordinator
from .entity import group_device
from .models import MortgageRate

PARALLEL_UPDATES = 0

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    known = set()
    @callback
    def add_new_variants() -> None:
        new = []
        for key, rate in (coordinator.data or {}).items():
            if key not in known:
                known.add(key)
                new.append(RaiffeisenRateSensor(coordinator, rate))
        if new:
            async_add_entities(new)
    add_new_variants()
    entry.async_on_unload(coordinator.async_add_listener(add_new_variants))

class RaiffeisenRateSensor(CoordinatorEntity[RaiffeisenCoordinator], SensorEntity):
    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:percent"

    def __init__(self, coordinator: RaiffeisenCoordinator, rate: MortgageRate) -> None:
        super().__init__(coordinator)
        self.key = rate.key
        self._attr_unique_id = f"{coordinator.bankcode}_{rate.key}"
        self._attr_device_info = group_device(coordinator.bankcode, rate.group)
        months = rate.duration_months
        if months is None:
            self._attr_translation_key = "rate_open"
        elif months % 12 == 0:
            self._attr_translation_key = "rate_years"
            self._attr_translation_placeholders = {"years": str(months // 12)}
        else:
            self._attr_translation_key = "rate_months"
            self._attr_translation_placeholders = {"months": str(months)}

    @property
    def available(self) -> bool:
        record = (self.coordinator.data or {}).get(self.key)
        return super().available and record is not None and record.rate is not None

    @property
    def native_value(self) -> float | None:
        record = (self.coordinator.data or {}).get(self.key)
        return record.rate if record else None

    @property
    def extra_state_attributes(self) -> dict:
        record = (self.coordinator.data or {}).get(self.key)
        return {**(record.attributes if record else {}), "bankcode": self.coordinator.bankcode,
            "last_successful_update": self.coordinator.last_success.isoformat() if self.coordinator.last_success else None}
