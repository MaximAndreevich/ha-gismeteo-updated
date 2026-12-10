# pylint: disable=protected-access,redefined-outer-name
"""Tests for Gismeteo integration."""

from unittest.mock import Mock

from homeassistant.const import UnitOfPressure, UnitOfSpeed, UnitOfTemperature
from homeassistant.core import HomeAssistant

from custom_components.gismeteo import GismeteoDataUpdateCoordinator
from custom_components.gismeteo.const import ATTRIBUTION
from custom_components.gismeteo.weather import GismeteoWeather
from tests.const import TEST_UNIQUE_ID


async def test_entity_initialization(hass: HomeAssistant):
    """Test entity initialization."""
    mock_api = Mock()
    mock_api.condition = Mock(return_value="asd")
    mock_api.attributes = {}

    coordinator = GismeteoDataUpdateCoordinator(hass, TEST_UNIQUE_ID, mock_api)
    entity = GismeteoWeather(coordinator, "Test")

    assert entity.unique_id == TEST_UNIQUE_ID
    assert entity.attribution == ATTRIBUTION
    assert entity.condition == "asd"
    assert entity.native_temperature_unit == UnitOfTemperature.CELSIUS
    assert entity.native_pressure_unit == UnitOfPressure.MMHG
    assert entity.native_wind_speed_unit == UnitOfSpeed.METERS_PER_SECOND


async def test_extra_weather_attributes(hass: HomeAssistant):
    """Expose additional measurements on the weather entity."""
    mock_api = Mock()
    mock_api.attributes = {}
    for key in (
        "precipitation_amount",
        "rain_amount",
        "snow_amount",
        "is_storm",
        "geomagnetic_field",
        "water_temperature",
        "pollen_birch",
        "pollen_grass",
        "pollen_ragweed",
        "road_condition",
        "wind_bearing_label",
    ):
        getattr(mock_api, key).return_value = None
    mock_api.is_storm.return_value = True
    mock_api.geomagnetic_field.return_value = 3
    coordinator = GismeteoDataUpdateCoordinator(hass, TEST_UNIQUE_ID, mock_api)
    entity = GismeteoWeather(coordinator, "Test")

    assert entity.extra_state_attributes == {"is_storm": True}
