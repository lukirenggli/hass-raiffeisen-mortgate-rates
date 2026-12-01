"""Limited diagnostics; no credentials or complete raw payload."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from .const import CONF_BANKCODE, CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL

async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict:
    coordinator = entry.runtime_data
    return {"bankcode": entry.data[CONF_BANKCODE],
        "update_interval_minutes": entry.options.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL),
        "last_update_success": coordinator.last_update_success,
        "last_successful_update": coordinator.last_success.isoformat() if coordinator.last_success else None,
        "variants": [{"key": r.key, "group": r.group, "duration_in_months": r.duration_months,
                      "rate": r.rate} for r in (coordinator.data or {}).values()]}
