"""Grid frequency and optional measurement timestamp sensors."""

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfFrequency
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, NAME


async def async_setup_entry(hass, entry, async_add_entities):
    """Create sensors from the shared coordinator."""
    async_add_entities(
        [FrequencySensor(entry.runtime_data), TimestampSensor(entry.runtime_data)]
    )


class NetzfrequenzSensor(CoordinatorEntity, SensorEntity):
    """Base sensor with stable identity."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_{key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, DOMAIN)},
            "name": NAME,
            "manufacturer": "netzfrequenzmessung.de",
            "entry_type": "service",
            "configuration_url": "https://netzfrequenzmessung.de",
        }


class FrequencySensor(NetzfrequenzSensor):
    """Frequency in Hz with long-term statistics support."""

    _attr_translation_key = "frequency"
    _attr_device_class = SensorDeviceClass.FREQUENCY
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfFrequency.HERTZ
    _attr_suggested_display_precision = 3

    def __init__(self, coordinator):
        super().__init__(coordinator, "frequency")

    @property
    def native_value(self):
        return self.coordinator.data.frequency


class TimestampSensor(NetzfrequenzSensor):
    """Provider timestamp, disabled by default to limit recorder writes."""

    _attr_translation_key = "measurement_time"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator):
        super().__init__(coordinator, "measurement_time")

    @property
    def native_value(self):
        return self.coordinator.data.timestamp
