"""Climate platform for Arctic Spa."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import ArcticSpaApiError
from .coordinator import ArcticSpaCoordinator
from .entity import ArcticSpaEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Arctic Spa climate entities."""
    async_add_entities([ArcticSpaClimate(entry.runtime_data, entry.entry_id)])


class ArcticSpaClimate(ArcticSpaEntity, ClimateEntity):
    """Climate entity for spa temperature monitoring and control."""

    _attr_hvac_mode = HVACMode.HEAT
    _attr_hvac_modes = [HVACMode.HEAT]
    _attr_icon = "mdi:hot-tub"
    _attr_max_temp = 104
    _attr_min_temp = 59
    _attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE
    _attr_temperature_unit = UnitOfTemperature.FAHRENHEIT
    _attr_target_temperature_step = 1

    def __init__(self, coordinator: ArcticSpaCoordinator, entry_id: str) -> None:
        """Initialize the climate entity."""
        super().__init__(coordinator, entry_id, "temperature_control", "Temperature Control")

    @property
    def current_temperature(self) -> float | None:
        """Return the current water temperature."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get("temperatureF")

    @property
    def target_temperature(self) -> float | None:
        """Return the target water temperature."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get("setpointF")

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the target water temperature."""
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            raise ValueError("Temperature is required")

        try:
            await self.coordinator.client.async_set_temperature(int(temperature))
            await self.coordinator.async_request_refresh()
        except ArcticSpaApiError as err:
            _LOGGER.error("Failed to set temperature: %s", err)
