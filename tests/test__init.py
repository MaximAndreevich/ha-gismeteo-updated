"""Tests for GisMeteo integration."""

# pylint: disable=redefined-outer-name
from unittest.mock import patch

from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.components.weather import DOMAIN as WEATHER_DOMAIN
from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry, load_fixture

from custom_components.gismeteo import deslugify
from custom_components.gismeteo.api import ApiError, GismeteoApiClient
from custom_components.gismeteo.const import DOMAIN, DOMAIN_YAML

from .const import (
    TEST_CONFIG,
    TEST_CONFIG_OPTIONS,
    TEST_CONFIG_YAML,
    TEST_NAME,
    TEST_UNIQUE_ID,
)


async def test_deslugify():
    """Test deslugify string."""
    assert deslugify("") == ""
    assert deslugify("qwe") == "Qwe"
    assert deslugify("asd_zxc__qwe") == "Asd zxc  qwe"


async def async_init_integration(
    hass: HomeAssistant,
    config_entry: ConfigEntry | None = None,
) -> MockConfigEntry:
    """Set up the Gismeteo integration in Home Assistant."""
    if config_entry is None:
        config_entry = MockConfigEntry(
            domain=DOMAIN,
            title=TEST_NAME,
            unique_id=TEST_UNIQUE_ID,
            data=TEST_CONFIG,
            options=TEST_CONFIG_OPTIONS,
        )

    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    return config_entry


async def test_async_setup(hass: HomeAssistant):
    """Test a successful setup component."""
    await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()


async def test_async_setup_yaml(hass: HomeAssistant):
    """Test a successful setup component from YAML."""
    with patch.object(hass.config_entries.flow, "async_init") as init:
        await async_setup_component(hass, DOMAIN, {DOMAIN: TEST_CONFIG_YAML})
        await hass.async_block_till_done()

        assert hass.data[DOMAIN_YAML] == TEST_CONFIG_YAML
        assert init.call_count == 1


async def test_async_setup_entry(hass: HomeAssistant, gismeteo_api):
    """Test a successful setup entry."""
    await async_init_integration(hass)

    state = hass.states.get(f"{WEATHER_DOMAIN}.home")
    assert state is not None
    assert state.state == "snowy"

    state = hass.states.get(f"{SENSOR_DOMAIN}.home_temperature")
    assert state is not None
    assert float(state.state) == -7


async def test_daily_forecast_sensors_registered_by_default(
    hass: HomeAssistant, gismeteo_api
):
    """Create daily entities without requiring the optional sensors setting."""
    entry = MockConfigEntry(domain=DOMAIN, data=TEST_CONFIG, options={})
    entry.add_to_hass(hass)
    registry = er.async_get(hass)
    unique_id = entry.entry_id.lower()
    old_forecast = registry.async_get_or_create(
        "sensor", DOMAIN, f"{unique_id}-0-temperature", config_entry=entry
    )
    old_current = registry.async_get_or_create(
        "sensor", DOMAIN, f"{unique_id}-temperature", config_entry=entry
    )
    old_condition = registry.async_get_or_create(
        "sensor", DOMAIN, f"{unique_id}-condition", config_entry=entry
    )
    old_pollen = registry.async_get_or_create(
        "sensor", DOMAIN, f"{unique_id}-pollen_birch", config_entry=entry
    )
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert registry.async_get(old_forecast.entity_id) is None
    assert registry.async_get(old_current.entity_id) is not None
    assert registry.async_get(old_condition.entity_id) is None
    assert registry.async_get(old_pollen.entity_id) is not None
    water_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{unique_id}-water_temperature"
    )
    assert (
        registry.async_get(water_id).disabled_by == er.RegistryEntryDisabler.INTEGRATION
    )
    today_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{unique_id}-period-today"
    )
    tomorrow_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{unique_id}-period-tomorrow"
    )
    week_id = registry.async_get_entity_id("sensor", DOMAIN, f"{unique_id}-period-week")

    assert today_id is not None
    assert tomorrow_id is not None
    assert week_id is not None
    assert registry.async_get(today_id).disabled_by is None
    assert registry.async_get(tomorrow_id).disabled_by is None
    assert registry.async_get(week_id).disabled_by is None
    assert (
        registry.async_get_entity_id("sensor", DOMAIN, f"{unique_id}-0-temperature")
        is None
    )
    registry.async_update_entity(tomorrow_id, disabled_by=er.RegistryEntryDisabler.USER)
    await hass.async_block_till_done()
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert registry.async_get(tomorrow_id).disabled_by == er.RegistryEntryDisabler.USER
    assert hass.states.get(tomorrow_id) is None


async def test_async_setup_entry_yaml(hass: HomeAssistant, gismeteo_api):
    """Test a successful setup entry from YAML."""
    hass.data[DOMAIN_YAML] = TEST_CONFIG_YAML

    await async_init_integration(
        hass,
        MockConfigEntry(
            domain=DOMAIN,
            source=SOURCE_IMPORT,
            title=TEST_NAME,
            unique_id=TEST_UNIQUE_ID,
            data={},
        ),
    )
    await hass.async_block_till_done(wait_background_tasks=True)

    state = hass.states.get(f"{WEATHER_DOMAIN}.home")
    assert state is not None
    assert state.state == "snowy"

    state = hass.states.get(f"{SENSOR_DOMAIN}.home_temperature")
    assert state is not None
    assert float(state.state) == -7


async def test_config_not_ready(hass: HomeAssistant):
    """Test for setup failure if connection to Gismeteo is missing."""
    location_data = load_fixture("location.xml")

    # pylint: disable=unused-argument
    def mock_data(*args: str, **kwargs: object) -> str:
        if args[0].find("/cities/") >= 0:
            return location_data
        raise ApiError

    with patch.object(GismeteoApiClient, "_async_get_data", side_effect=mock_data):
        entry = await async_init_integration(hass)

        assert entry.state == ConfigEntryState.SETUP_RETRY


async def test_unload_entry(hass: HomeAssistant, gismeteo_api):
    """Test successful unload of entry."""
    entry = await async_init_integration(hass)

    assert len(hass.config_entries.async_entries(DOMAIN)) == 1
    assert entry.state == ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()

    assert entry.state == ConfigEntryState.NOT_LOADED
    assert not hass.data.get(DOMAIN)
