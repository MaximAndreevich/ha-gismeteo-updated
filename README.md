*Please :star: this repo if you find it useful*

# Gismeteo Weather Provider for Home Assistant

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]][license]

[![hacs][hacs-shield]][hacs]

[![Community Forum][forum-shield]][forum]

_Component to integrate with Gismeteo weather provider._

This component can be used in two different ways: as a weather provider and as a set of sensors.

![Gismeteo Logo][exampleimg]

*NB. You can find a real example of using this component in [my Home Assistant configuration](https://github.com/Limych/HomeAssistantConfiguration).*

I also suggest you [visit the support topic][forum] on the community forum.

## Installation

### Install from HACS (recommended)

1. Have [HACS][hacs] installed, this will allow you to easily manage and track updates.
1. Search for "Gismeteo Weather Provider".
1. Click Install below the found integration.
1. _If you want to configure component via Home Assistant UI..._\
    in the HA UI go to "Configuration" -> "Integrations" click "+" and search for "Gismeteo".
1. _If you want to configure component via `configuration.yaml`..._\
    follow instructions below, then restart Home Assistant.

### Manual installation

1. Using the tool of choice open the directory (folder) for your HA configuration (where you find `configuration.yaml`).
1. If you do not have a `custom_components` directory (folder) there, you need to create it.
1. In the `custom_components` directory (folder) create a new folder called `gismeteo`.
1. Download file `gismeteo.zip` from the [latest release section][latest-release] in this repository.
1. Extract _all_ files from this archive you downloaded in the directory (folder) `gismeteo` you created.
1. Restart Home Assistant
1. _If you want to configure component via Home Assistant UI..._\
    in the HA UI go to "Configuration" -> "Integrations" click "+" and search for "Gismeteo".
1. _If you want to configure component via `configuration.yaml`..._\
    follow instructions below, then restart Home Assistant.

## Breaking Changes

- Since version 3.0.0...
    - the format of the component settings in file `configuration.yaml` has been changed. Now all the component settings are collected in a single block `gismeteo`.
    - forecast sensor is removed from component. Use `forecast_days` option instead.
- Since version 2.2.0 forecast sensor has the name `... 3h Forecast` instead of `... Forecast`.

## Configuration Examples

Adding the following to your `configuration.yaml` file will create two weather locations,
one for the home coordinates and one for the remote location.

Each location provides a weather entity, four forecast sensors (today, tomorrow,
three days and a week), and four current weather sensors (temperature, humidity,
wind speed and pressure). Additional sensors are available but disabled by default.
```yaml
# Example configuration.yaml entry
gismeteo:
  sweet_home:

  dacha:
    name: Our Country House
    latitude: ...
    longitude: ...
```

See below detailed descriptions to configure component.

## Configuration variables

**gismeteo:**\
  _(map) (**Required**)_\
  Map of your weather locations.

> **name:**\
>   _(string) (Optional)_\
>   Name to use in the frontend.
>
> **latitude:**\
>   _(float) (Optional) (Default: coordinates from the Home Assistant configuration)_\
>   Latitude coordinate to monitor weather of (required if `longitude` is specified).
>
> **longitude:**\
>   _(float) (Optional) (Default: coordinates from the Home Assistant configuration)_\
>   Longitude coordinate to monitor weather of (required if `latitude` is specified).
>
> **show_on_map:**\
>   _(boolean) (Optional)_\
>   Enables showing the location of the weather station on the map.\
>   _Default value: false_
>
> **add_sensors:**\
>   _(legacy option)_ Accepted for compatibility; the four current weather sensors are always created.
>
> **forecast_days:**\
>   _(legacy option)_ Accepted for compatibility; it no longer creates individual forecast sensors.

The four forecast sensors are created for every location. Today and tomorrow
show the weather condition as their state and the day's forecast as attributes. The three-day
and week sensors show the number of available days as their state and provide a `forecast`
list and separate `day_1` through `day_3` or `day_7` attributes. `day_1` is today;
missing calendar days have no corresponding attribute. The list omits missing days,
so its indexes can differ from the day numbers. Their forecasts come from the shared XML
response used by the weather entity, with no separate requests. Missing days are omitted; a sensor with no data
has an unknown state. The XML does not currently provide a monthly forecast. Older individual
daily forecast sensors and unsupported legacy current weather sensors are removed
from the entity registry.

The weather entity provides current conditions and daily and hourly forecasts for
the standard Home Assistant weather card. Forecast availability and intervals
depend on the source. Storm status and the wind direction label are available
as additional attributes when provided by the source.

Additional sensors for precipitation, rain, snow, geomagnetic field, water
temperature, pollen indices and road condition are disabled by default. Enable
the sensors you need on the Gismeteo device page under **Settings > Devices &
services**. Pollen and road conditions use today's daily data; some values may
be unavailable for a location. Rain and snow can be estimates based on the
reported precipitation intensity. All sensors share the existing weather data
and do not make additional requests.

| Additional sensor | Meaning |
| --- | --- |
| Precipitation | Amount reported by the source, in mm |
| Rain amount / Snow amount | Reported or estimated amount, in mm |
| Geomagnetic field | Geomagnetic activity index from the source |
| Water temperature | Water temperature where available |
| Birch / Grass / Ragweed pollen index | Today's pollen index for each plant |
| Road condition | Today's reported road surface condition |

The forecast period sensors expose their details as attributes. Today and
tomorrow show the forecast condition as their state; the three-day and weekly
sensors show the number of available forecast days. The `forecast` attribute
contains the individual days for those longer periods, which are also available as
separate `day_1` to `day_3` or `day_7` attributes.

## Track updates

You can automatically track new versions of this component and update it by [HACS][hacs].

## Troubleshooting

To enable debug logs use this configuration:
```yaml
# Example configuration.yaml entry
logger:
  default: info
  logs:
    custom_components.gismeteo: debug
```
... then restart HA.

## Contributions are welcome!

This is an active open-source project. We are always open to people who want to
use the code or contribute to it.

We have set up a separate document containing our [contribution guidelines](CONTRIBUTING.md).

Thank you for being involved! :heart_eyes:

## Authors & contributors

The original setup of this component is by [Andrey "Limych" Khrolenok](https://github.com/Limych).

For a full list of all authors and contributors, check [the contributor's page][contributors].

## License

creative commons Attribution-NonCommercial-ShareAlike 4.0 International License

See separate [license file](LICENSE.md) for full text.

***

[component]: https://github.com/MaximAndreevich/ha-gismeteo-updated
[commits-shield]: https://img.shields.io/github/commit-activity/y/MaximAndreevich/ha-gismeteo-updated.svg?style=popout
[commits]: https://github.com/MaximAndreevich/ha-gismeteo-updated/commits/dev
[hacs-shield]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=popout
[hacs]: https://hacs.xyz
[exampleimg]: gismeteo_logo.jpg
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=popout
[forum]: https://community.home-assistant.io/t/gismeteo-weather-provider/109668
[license]: LICENSE.md
[license-shield]: https://img.shields.io/badge/license-Creative_Commons_BY--NC--SA_License-lightgray.svg?style=popout
[releases-shield]: https://img.shields.io/github/release/MaximAndreevich/ha-gismeteo-updated.svg?style=popout
[releases]: https://github.com/MaximAndreevich/ha-gismeteo-updated/releases
[latest-release]: https://github.com/MaximAndreevich/ha-gismeteo-updated/releases/latest
[report_bug]: https://github.com/MaximAndreevich/ha-gismeteo-updated/issues/new?template=bug.yml
[suggest_idea]: https://github.com/MaximAndreevich/ha-gismeteo-updated/issues/new?template=feature_request.yml
[contributors]: https://github.com/MaximAndreevich/ha-gismeteo-updated/graphs/contributors
