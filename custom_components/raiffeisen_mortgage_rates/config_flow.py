"""UI setup; one entry per bank code with configurable polling."""
from typing import Any
import probatio as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from .api import ApiAccessError, ApiError, RaiffeisenClient
from .const import (CONF_BANKCODE, CONF_UPDATE_INTERVAL, DEFAULT_BANKCODE,
    DEFAULT_UPDATE_INTERVAL, DOMAIN, MIN_UPDATE_INTERVAL, MAX_UPDATE_INTERVAL)
from .models import ApiDataError

INTERVAL = vol.All(vol.Coerce(int), vol.Range(min=MIN_UPDATE_INTERVAL, max=MAX_UPDATE_INTERVAL))

def interval_schema(default: int) -> vol.Schema:
    return vol.Schema({vol.Required(CONF_UPDATE_INTERVAL, default=default): INTERVAL})

class RaiffeisenConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1
    MINOR_VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            bankcode = user_input[CONF_BANKCODE].strip()
            try:
                client = RaiffeisenClient(async_get_clientsession(self.hass), bankcode)
            except ValueError:
                errors[CONF_BANKCODE] = "invalid_bankcode"
            else:
                await self.async_set_unique_id(bankcode)
                self._abort_if_unique_id_configured()
                try:
                    rates = await client.async_get_rates()
                except ApiAccessError:
                    errors["base"] = "access_denied"
                except ApiError:
                    errors["base"] = "cannot_connect"
                except ApiDataError:
                    errors["base"] = "invalid_data"
                else:
                    if not any(r.rate is not None for r in rates.values()):
                        errors["base"] = "no_rates"
                    else:
                        return self.async_create_entry(title=f"Raiffeisen Hypothekarzinsen ({bankcode})",
                            data={CONF_BANKCODE: bankcode},
                            options={CONF_UPDATE_INTERVAL: user_input[CONF_UPDATE_INTERVAL]})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_BANKCODE, default=DEFAULT_BANKCODE): str,
            vol.Required(CONF_UPDATE_INTERVAL, default=DEFAULT_UPDATE_INTERVAL): INTERVAL,
        }), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return RaiffeisenOptionsFlow()

class RaiffeisenOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="init", data_schema=interval_schema(
            self.config_entry.options.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)))
