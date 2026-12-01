"""One shared polling subscription for all sensors."""
from datetime import timedelta
import logging
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util
from .api import ApiError, RaiffeisenClient
from .const import CONF_BANKCODE, CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL, DOMAIN
from .models import ApiDataError, MortgageRate

_LOGGER = logging.getLogger(__name__)

class RaiffeisenCoordinator(DataUpdateCoordinator[dict[str, MortgageRate]]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry,
            update_interval=timedelta(minutes=entry.options.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)))
        self.bankcode = entry.data[CONF_BANKCODE]
        self.client = RaiffeisenClient(async_get_clientsession(hass), self.bankcode)
        self.last_success = None

    async def _async_update_data(self) -> dict[str, MortgageRate]:
        try:
            data = await self.client.async_get_rates()
        except (ApiError, ApiDataError) as err:
            raise UpdateFailed(str(err)) from err
        self.last_success = dt_util.utcnow()
        return data
