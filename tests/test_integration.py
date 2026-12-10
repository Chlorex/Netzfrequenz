"""Exercise UI setup, coordinator updates, options and unloading."""

from datetime import timedelta
from unittest.mock import AsyncMock, patch

import aiohttp
import pytest
from homeassistant import config_entries
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.netzfrequenz.api import InvalidData, Measurement
from custom_components.netzfrequenz.const import DOMAIN, PROVIDER_INFO_URL


@pytest.fixture
def measurement():
    return Measurement(50.009, dt_util.utcnow())


async def test_user_setup(hass, measurement):
    with (
        patch(
            "custom_components.netzfrequenz.config_flow.fetch_measurement",
            return_value=measurement,
        ),
        patch(
            "custom_components.netzfrequenz.coordinator.fetch_measurement",
            return_value=measurement,
        ),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert result["type"] is FlowResultType.FORM
        assert result["description_placeholders"]["provider_info_url"] == PROVIDER_INFO_URL
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {"scan_interval": 3}
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        assert result["options"] == {"scan_interval": 3}
        await hass.async_block_till_done()
        duplicate = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert duplicate["type"] is FlowResultType.ABORT
        assert duplicate["reason"] == "single_instance_allowed"


@pytest.mark.parametrize(
    ("error", "key"),
    [
        (aiohttp.ClientError(), "cannot_connect"),
        (TimeoutError(), "cannot_connect"),
        (InvalidData("stale"), "invalid_data"),
    ],
)
async def test_setup_errors(hass, error, key):
    with patch(
        "custom_components.netzfrequenz.config_flow.fetch_measurement",
        side_effect=error,
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_USER},
            data={"scan_interval": 3},
        )
        assert result["errors"] == {"base": key}


async def setup_entry(hass, measurement):
    entry = MockConfigEntry(
        domain=DOMAIN, unique_id=DOMAIN, data={}, options={"scan_interval": 3}
    )
    entry.add_to_hass(hass)
    with patch(
        "custom_components.netzfrequenz.coordinator.fetch_measurement",
        return_value=measurement,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


@pytest.mark.parametrize(
    "error", [InvalidData("stale"), aiohttp.ClientError(), TimeoutError()]
)
async def test_sensor_recovery_and_unload(hass, measurement, error):
    entry = await setup_entry(hass, measurement)
    states = hass.states.async_all("sensor")
    assert len(states) == 1
    entity_id = states[0].entity_id
    assert states[0].state == "50.009"
    assert states[0].attributes["unit_of_measurement"] == "Hz"
    assert states[0].attributes["state_class"] == "measurement"
    coordinator = entry.runtime_data
    with patch(
        "custom_components.netzfrequenz.coordinator.fetch_measurement",
        side_effect=error,
    ):
        await coordinator.async_refresh()
        await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == STATE_UNAVAILABLE
    with patch(
        "custom_components.netzfrequenz.coordinator.fetch_measurement",
        return_value=measurement,
    ):
        await coordinator.async_refresh()
        await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == "50.009"
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert not coordinator._listeners
    assert coordinator._unsub_refresh is None


async def test_options_reload(hass, measurement):
    entry = await setup_entry(hass, measurement)
    with patch(
        "custom_components.netzfrequenz.coordinator.fetch_measurement",
        return_value=measurement,
    ):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        assert result["description_placeholders"]["provider_info_url"] == PROVIDER_INFO_URL
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], user_input={"scan_interval": 60}
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        await hass.async_block_till_done()
    assert entry.options["scan_interval"] == 60
    assert entry.runtime_data.update_interval == timedelta(seconds=60)


@pytest.mark.parametrize("interval", [0, -1, 3601, "invalid", 1.5])
async def test_invalid_interval(hass, interval):
    with patch(
        "custom_components.netzfrequenz.config_flow.fetch_measurement",
        new_callable=AsyncMock,
    ) as fetch:
        result = await hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_USER},
            data={"scan_interval": interval},
        )
        assert result["errors"] == {"scan_interval": "invalid_interval"}
        fetch.assert_not_called()
