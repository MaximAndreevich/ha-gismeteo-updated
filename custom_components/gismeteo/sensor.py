#  Copyright (c) 2019-2024, Andrey "Limych" Khrolenok <andrey@khrolenok.ru>
#  Creative Commons BY-NC-SA 4.0 International Public License
#  (see LICENSE.md or https://creativecommons.org/licenses/by-nc-sa/4.0/)
"""
The Gismeteo component.

For more details about this platform, please refer to the documentation at
https://github.com/Limych/ha-gismeteo/
"""

import logging
from datetime import date, datetime
from decimal import Decimal

from homeassistant.components.sensor import (
    PLATFORM_SCHEMA,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.components.weather import ATTR_FORECAST_CONDITION
from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType

from . import GismeteoDataUpdateCoordinator, deslugify
from .const import (
    ATTRIBUTION,
    COORDINATOR,
    DOMAIN,
    DOMAIN_YAML,
    FORECAST_SENSOR_DESCRIPTIONS,
    SENSOR_DESCRIPTIONS,
    ForecastMode,
)
from .entity import GismeteoEntity

_LOGGER = logging.getLogger(__name__)

PLATFORM_SCHEMA = PLATFORM_SCHEMA.extend({})
CURRENT_SENSOR_KEYS = frozenset({"temperature", "humidity", "wind_speed", "pressure"})
OPTIONAL_SENSOR_KEYS = frozenset(
    {
        "precipitation_amount",
        "rain_amount",
        "snow_amount",
        "geomagnetic_field",
        "water_temperature",
        "pollen_birch",
        "pollen_grass",
        "pollen_ragweed",
        "road_condition",
    }
)


def _gen_entities(
    location_name: str,
    coordinator: GismeteoDataUpdateCoordinator,
) -> list[SensorEntity]:
    """Generate entities."""
    entities: list[SensorEntity] = [
        GismeteoPeriodSensor(coordinator, location_name, key, start, days)
        for key, start, days in (
            ("today", 0, 1),
            ("tomorrow", 1, 1),
            ("three_days", 0, 3),
            ("week", 0, 7),
        )
    ]
    entities.extend(
        GismeteoSensor(coordinator, desc, location_name)
        for desc in SENSOR_DESCRIPTIONS
        if desc.key in CURRENT_SENSOR_KEYS | OPTIONAL_SENSOR_KEYS
    )

    return entities


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add Gismeteo sensor entities."""
    entities = []
    legacy_ids = set()
    if config_entry.source == SOURCE_IMPORT:
        # Setup from configuration.yaml
        for uid, location_config in hass.data[DOMAIN_YAML].items():
            config = location_config or {}
            location_name = config.get(CONF_NAME, deslugify(uid))
            coordinator = hass.data[DOMAIN][uid][COORDINATOR]
            legacy_ids.update(_legacy_sensor_ids(coordinator.unique_id))

            entities.extend(_gen_entities(location_name, coordinator))

    else:
        # Setup from config entry
        config = config_entry.data.copy()
        config.update(config_entry.options)

        location_name = config[CONF_NAME]
        coordinator = hass.data[DOMAIN][config_entry.entry_id][COORDINATOR]
        legacy_ids.update(_legacy_sensor_ids(coordinator.unique_id))

        entities.extend(_gen_entities(location_name, coordinator))

    registry = er.async_get(hass)
    for entry in er.async_entries_for_config_entry(registry, config_entry.entry_id):
        if entry.domain == "sensor" and entry.unique_id in legacy_ids:
            registry.async_remove(entry.entity_id)

    async_add_entities(entities)


def _legacy_sensor_ids(unique_id: str | None) -> set[str]:
    """Identify the old individual forecast and nonessential current sensors."""
    forecast_ids = {
        f"{unique_id}-{day}-{description.key}".lower()
        for day in range(7)
        for description in FORECAST_SENSOR_DESCRIPTIONS
    }
    current_ids = {
        f"{unique_id}-{description.key}".lower()
        for description in SENSOR_DESCRIPTIONS
        if description.key not in CURRENT_SENSOR_KEYS | OPTIONAL_SENSOR_KEYS
    }
    return forecast_ids | current_ids


class GismeteoSensor(GismeteoEntity, SensorEntity):
    """Implementation of an Gismeteo sensor."""

    _attr_attribution = ATTRIBUTION
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: GismeteoDataUpdateCoordinator,
        description: SensorEntityDescription,
        location_name: str,
        day: int | None = None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, location_name)

        self.entity_description = description
        if day is None and description.key in CURRENT_SENSOR_KEYS:
            self._attr_entity_registry_enabled_default = True

        self._attr_unique_id = (
            f"{coordinator.unique_id}-{description.key}"
            if day is None
            else f"{coordinator.unique_id}-{day}-{description.key}"
        ).lower()
        self._attr_translation_placeholders = {
            "location_name": location_name,
            "type": description.key,
            "day": day,
        }
        self._attr_extra_state_attributes = self._gismeteo.attributes

        self._day = day

    @property
    def native_value(self) -> StateType | date | datetime | Decimal:
        """Return the value reported by the sensor."""
        try:
            if self._day is None:
                res = getattr(self._gismeteo, self.entity_description.key)()
            else:
                forecast = self._gismeteo.forecast_data(self._day, ForecastMode.DAILY)
                if not forecast:
                    return None
                if self.entity_description.key == ATTR_FORECAST_CONDITION:
                    res = getattr(self._gismeteo, self.entity_description.key)(
                        forecast, ForecastMode.DAILY
                    )
                else:
                    res = getattr(self._gismeteo, self.entity_description.key)(forecast)

        except KeyError:  # pragma: no cover
            _LOGGER.warning(
                "Condition is currently not available: %s", self.entity_description.key
            )
            return None
        return res


class GismeteoPeriodSensor(GismeteoEntity, SensorEntity):
    """A forecast period backed by the shared daily forecast."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION
    _attr_icon = "mdi:weather-partly-cloudy"

    def __init__(
        self,
        coordinator: GismeteoDataUpdateCoordinator,
        location_name: str,
        period: str,
        start: int,
        days: int,
    ) -> None:
        """Initialize a period sensor."""
        super().__init__(coordinator, location_name)
        self._attr_unique_id = f"{coordinator.unique_id}-period-{period}".lower()
        self._attr_translation_key = f"forecast_period_{period}"
        self._start = start
        self._days = days

    def _forecast(self) -> dict[int, dict]:
        """Select the requested calendar days from the cached forecast."""
        forecasts = {
            item["datetime"]: item
            for item in self._gismeteo.forecast(ForecastMode.DAILY)
        }
        result = {}
        for offset in range(self._start, self._start + self._days):
            raw = self._gismeteo.forecast_data(offset, ForecastMode.DAILY)
            forecast = forecasts.get(raw.get("datetime"))
            if forecast:
                item = {
                    key: value.isoformat() if isinstance(value, datetime) else value
                    for key, value in forecast.items()
                }
                for key in (
                    "cloud_coverage",
                    "rain_amount",
                    "snow_amount",
                    "is_storm",
                    "geomagnetic_field",
                    "pollen_birch",
                    "pollen_grass",
                    "pollen_ragweed",
                ):
                    value = getattr(self._gismeteo, key)(raw)
                    if value is not None:
                        item[key] = value
                result[offset] = item
        return result

    @property
    def native_value(self) -> str | int | None:
        """Return the condition for a day or number of days in the period."""
        forecast = self._forecast()
        if not forecast:
            return None
        if self._days == 1:
            return next(iter(forecast.values())).get(ATTR_FORECAST_CONDITION)
        return len(forecast)

    @property
    def extra_state_attributes(self) -> dict:
        """Return daily values or the list of forecasts for the period."""
        forecast = self._forecast()
        if self._days == 1:
            return next(iter(forecast.values()), {})
        return {
            "forecast": list(forecast.values()),
            **{f"day_{offset + 1}": item for offset, item in forecast.items()},
        }
