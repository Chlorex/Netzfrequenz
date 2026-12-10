"""UI setup and options for Netzfrequenz."""

import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from .api import InvalidData, fetch_measurement
from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    NAME,
    PROVIDER_INFO_URL,
)


def interval_schema(default: int) -> vol.Schema:
    """Require an integer interval in seconds."""
    return vol.Schema(
        {
            vol.Required(CONF_SCAN_INTERVAL, default=default): vol.All(
                int,
                vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
            )
        }
    )


class NetzfrequenzConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Create a single entry for the fixed public feed."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors = {}
        if user_input is not None:
            try:
                user_input = interval_schema(DEFAULT_SCAN_INTERVAL)(user_input)
            except vol.Invalid:
                errors[CONF_SCAN_INTERVAL] = "invalid_interval"
            else:
                try:
                    await fetch_measurement(
                        async_get_clientsession(self.hass),
                        dt_util.utcnow(),
                        user_input[CONF_SCAN_INTERVAL],
                    )
                except (aiohttp.ClientError, TimeoutError):
                    errors["base"] = "cannot_connect"
                except InvalidData:
                    errors["base"] = "invalid_data"
                else:
                    return self.async_create_entry(
                        title=NAME, data={}, options=user_input
                    )
        return self.async_show_form(
            step_id="user",
            data_schema=interval_schema(DEFAULT_SCAN_INTERVAL),
            errors=errors,
            description_placeholders={"provider_info_url": PROVIDER_INFO_URL},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return NetzfrequenzOptionsFlow()


class NetzfrequenzOptionsFlow(config_entries.OptionsFlow):
    """Edit polling options."""

    async def async_step_init(self, user_input=None):
        errors = {}
        current = self.config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        if user_input is not None:
            try:
                validated = interval_schema(current)(user_input)
            except vol.Invalid:
                errors[CONF_SCAN_INTERVAL] = "invalid_interval"
            else:
                return self.async_create_entry(title="", data=validated)
        return self.async_show_form(
            step_id="init",
            data_schema=interval_schema(current),
            errors=errors,
            description_placeholders={"provider_info_url": PROVIDER_INFO_URL},
        )
