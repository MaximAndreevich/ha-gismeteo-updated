*Please :star: this repo if you find it useful*

# Gismeteo Weather Provider for Home Assistant

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]][license]

[![hacs][hacs-shield]][hacs]
[![Project Maintenance][maintenance-shield]][user_profile]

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
wind speed and pressure).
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
list in their attributes. Their forecasts come from the shared XML response used by the
weather entity, with no separate requests. Missing days are omitted; a sensor with no data
has an unknown state. The XML does not currently provide a monthly forecast. Older individual
daily forecast sensors and current weather sensors other than the four listed above
are removed from the entity registry.

The current weather sensors report temperature, humidity, wind speed and pressure.
Other available values can be read from the weather entity or forecast attributes.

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

[component]: https://github.com/Limych/ha-gismeteo
[commits-shield]: https://img.shields.io/github/commit-activity/y/Limych/ha-gismeteo.svg?style=popout
[commits]: https://github.com/Limych/ha-gismeteo/commits/dev
[hacs-shield]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=popout
[hacs]: https://hacs.xyz
[exampleimg]: https://github.com/Limych/ha-gismeteo/raw/dev/gismeteo_logo.jpg
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=popout
[forum]: https://community.home-assistant.io/t/gismeteo-weather-provider/109668
[license]: https://github.com/Limych/ha-gismeteo/blob/main/LICENSE.md
[license-shield]: https://img.shields.io/badge/license-Creative_Commons_BY--NC--SA_License-lightgray.svg?style=popout
[maintenance-shield]: https://img.shields.io/badge/maintainer-Andrey%20Khrolenok%20%40Limych-blue.svg?style=popout
[releases-shield]: https://img.shields.io/github/release/Limych/ha-gismeteo.svg?style=popout
[releases]: https://github.com/Limych/ha-gismeteo/releases
[releases-latest]: https://github.com/Limych/ha-gismeteo/releases/latest
[user_profile]: https://github.com/Limych
[report_bug]: https://github.com/Limych/ha-gismeteo/issues/new?template=bug_report.md
[suggest_idea]: https://github.com/Limych/ha-gismeteo/issues/new?template=feature_request.md
[contributors]: https://github.com/Limych/ha-gismeteo/graphs/contributors
