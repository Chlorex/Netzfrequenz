"""Coordinate polling for all entities."""

import logging
from datetime import timedelta

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import InvalidData, Measurement, fetch_measurement
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, NAME

_LOGGER = logging.getLogger(__name__)


class NetzfrequenzCoordinator(DataUpdateCoordinator[Measurement]):
    """Fetch the feed once per configured interval."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.interval = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        self.session = async_get_clientsession(hass)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=NAME,
            update_interval=timedelta(seconds=self.interval),
        )

    async def _async_update_data(self) -> Measurement:
        try:
            return await fetch_measurement(
                self.session, dt_util.utcnow(), self.interval
            )
        except (aiohttp.ClientError, TimeoutError, InvalidData) as err:
            raise UpdateFailed(f"Unable to update grid frequency: {err}") from err
