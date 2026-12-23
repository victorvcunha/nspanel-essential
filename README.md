# NSPanel Essential

**English** · [Português](README.pt-BR.md)

ESPHome firmware, Nextion interface and Home Assistant blueprint for the **Sonoff NSPanel US in portrait** (Nextion NX4832F035), with a
dark card look: black background, navy cards, cyan highlights and amber icons.

- **4 button pages** in a 2×4 grid, switched with a swipe.
- **Summary** (pull down from the top): clock, indoor temperature, weather and 6 cards that light up with their entities.
- **Everything local:** the panel follows the entities on its own, with no automation running on every change. The relays work without Wi-Fi.
- Configured with a Home Assistant blueprint, no programming needed. The NSPanel Essential integration, installed from HACS,
  installs the blueprint and keeps it up to date.
- Interface in **English or Portuguese**, chosen in the blueprint.

| Buttons | Summary | Light | Screensaver |
| :-: | :-: | :-: | :-: |
| ![Buttons](docs/pics/screens/en/buttons.png) | ![Summary](docs/pics/screens/en/summary.png) | ![Light](docs/pics/screens/en/light_color.png) | ![Screensaver](docs/pics/screens/en/screensaver.png) |

More screens in [Interface](docs/interface.md).

## Getting started

- [Installation](docs/install.md)
- [Moving from NSPanel Easy to NSPanel Essential](docs/migration_nspanel_easy.md)
- [All the documentation](docs/README.md)

<!-- markdownlint-disable MD013 -->
[![Open the repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=victorvcunha&repository=nspanel-essential&category=integration)
<!-- markdownlint-enable MD013 -->

## Versions

Versions are published in [Releases](https://github.com/victorvcunha/nspanel-essential/releases), each with the `.tft` and the blueprint.
HACS shows each new version of the integration.
Firmware, `.tft` and blueprint must be on the same version: see
[Update NSPanel Essential](docs/howto.md#update-nspanel-essential).

## What changed from NSPanel Easy

- Only the NSPanel US in portrait and the dark theme; no Home, chips, Entities pages 02 to 04, Utilities, notifications or the cover,
  climate and PID add-ons.
- The look of the Guition panel on every page, with a black background.
- A native summary (the panel follows the entities), a screensaver with sensors, a configurable home page and hardware button labels on
  any page.
- A single blueprint, with the card actions, and the interface in English or Portuguese.

See the [migration guide](docs/migration_nspanel_easy.md).

## Origin and license

An independent fork of [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy) by Edward Firmo, from version v2026.12.0; it no longer
follows the original project. MIT license: see [LICENSE](LICENSE), with the original copyright notice kept.
