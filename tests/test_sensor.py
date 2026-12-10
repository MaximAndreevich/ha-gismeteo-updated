# pylint: disable=protected-access,redefined-outer-name
"""Tests for Gismeteo integration."""

from datetime import UTC, datetime
from unittest.mock import Mock, patch

from homeassistant.components.sensor import SensorDeviceClass, SensorEntityDescription
from homeassistant.components.weather import ATTR_FORECAST_TEMP
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant

from custom_components.gismeteo import GismeteoDataUpdateCoordinator
from custom_components.gismeteo.const import ATTRIBUTION
from custom_components.gismeteo.sensor import (
    OPTIONAL_SENSOR_KEYS,
    GismeteoPeriodSensor,
    GismeteoSensor,
    _gen_entities,
)
from tests.const import TEST_UNIQUE_ID


@patch("custom_components.gismeteo.GismeteoDataUpdateCoordinator")
async def test__gen_entities(mock_coordinator):
    """Test _gen_entities function."""
    res = _gen_entities("Test location", mock_coordinator)
    assert len(res) == 8 + len(OPTIONAL_SENSOR_KEYS)
    assert all(
        entity.entity_registry_enabled_default
        == (entity.entity_description.key not in OPTIONAL_SENSOR_KEYS)
        for entity in res
        if isinstance(entity, GismeteoSensor)
    )
    assert {
        entity.entity_description.key
        for entity in res
        if isinstance(entity, GismeteoSensor)
    } == {"temperature", "humidity", "wind_speed", "pressure"} | OPTIONAL_SENSOR_KEYS


async def test_period_sensors(hass: HomeAssistant):
    """Period sensors select calendar days without filling gaps with other days."""
    api = Mock()
    api.attributes = {}
    first = datetime(2026, 12, 10, tzinfo=UTC)
    third = datetime(2026, 12, 12, tzinfo=UTC)
    seventh = datetime(2026, 12, 16, tzinfo=UTC)
    api.forecast.return_value = [
        {"datetime": first, "condition": "sunny", "native_temperature": 10},
        {"datetime": third, "condition": "rainy", "native_temperature": 5},
        {"datetime": seventh, "condition": "cloudy", "native_temperature": 3},
    ]
    api.forecast_data.side_effect = lambda day, _mode: {
        0: {"datetime": first},
        2: {"datetime": third},
        6: {"datetime": seventh},
    }.get(day, {})
    coordinator = GismeteoDataUpdateCoordinator(hass, TEST_UNIQUE_ID, api)
    today = GismeteoPeriodSensor(coordinator, "Test", "today", 0, 1)
    tomorrow = GismeteoPeriodSensor(coordinator, "Test", "tomorrow", 1, 1)
    three_days = GismeteoPeriodSensor(coordinator, "Test", "three_days", 0, 3)
    week = GismeteoPeriodSensor(coordinator, "Test", "week", 0, 7)

    assert today.native_value == "sunny"
    assert today.extra_state_attributes["native_temperature"] == 10
    assert today.extra_state_attributes["datetime"] == first.isoformat()
    assert tomorrow.native_value is None
    assert tomorrow.extra_state_attributes == {}
    assert three_days.native_value == 2
    assert len(three_days.extra_state_attributes["forecast"]) == 2
    for sensor in (three_days, week):
        attributes = sensor.extra_state_attributes
        assert attributes["day_1"] == attributes["forecast"][0]
        assert "day_2" not in attributes
        assert attributes["day_3"] == attributes["forecast"][1]
        assert attributes["day_3"]["datetime"] == third.isoformat()
    assert "day_7" not in three_days.extra_state_attributes
    assert week.extra_state_attributes["day_7"]["datetime"] == seventh.isoformat()

    api.forecast_data.side_effect = None
    api.forecast_data.return_value = {}
    assert week.native_value is None
    assert week.extra_state_attributes == {"forecast": []}


async def test_entity_initialization(hass: HomeAssistant):
    """Test entity initialization."""
    mock_api = Mock()
    mock_api.temperature = Mock(return_value=123)
    mock_api.attributes = {}

    coordinator = GismeteoDataUpdateCoordinator(hass, TEST_UNIQUE_ID, mock_api)
    sensor = GismeteoSensor(
        coordinator,
        SensorEntityDescription(
            key=ATTR_FORECAST_TEMP,
            translation_key="temperature",
            device_class=SensorDeviceClass.TEMPERATURE,
            native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        ),
        "Test",
    )

    assert sensor.unique_id == f"{TEST_UNIQUE_ID}-temperature"
    assert sensor.should_poll is False
    assert sensor.available is True
    assert sensor.native_value == 123
    assert sensor.native_unit_of_measurement == UnitOfTemperature.CELSIUS
    assert sensor.icon is None
    assert sensor.device_class == SensorDeviceClass.TEMPERATURE
    assert sensor.attribution == ATTRIBUTION


async def test_missing_daily_forecast_is_unknown(hass: HomeAssistant):
    """Do not substitute current weather for a missing daily forecast."""
    mock_api = Mock()
    mock_api.attributes = {}
    mock_api.forecast_data.return_value = {}
    coordinator = GismeteoDataUpdateCoordinator(hass, TEST_UNIQUE_ID, mock_api)
    sensor = GismeteoSensor(
        coordinator, SensorEntityDescription(key=ATTR_FORECAST_TEMP), "Test", 1
    )

    assert sensor.native_value is None
    mock_api.temperature.assert_not_called()
