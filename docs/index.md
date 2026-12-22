---
description: A Guition-style interface for the Sonoff NSPanel US, with ESPHome and Home Assistant.
hide:
  - navigation
---

# NSPanel Essential

**English** · [Português](pt-BR/index.md)

ESPHome firmware, interface (`.tft`) and Home Assistant blueprint for the **Sonoff NSPanel US in portrait**, with a dark card look
(black background, navy cards, cyan and amber highlights).

It is an independent, slimmed-down fork of [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy): only the NSPanel US in portrait,
only the dark theme, 4 button pages and a summary page, with no Home, chips, Utilities or notifications. The interface is in English or
Portuguese, chosen in the blueprint.

[Install](install.md){ .md-button .md-button--primary }
[Move from NSPanel Easy](migration_nspanel_easy.md){ .md-button }

## What it looks like

- **Button pages:** a 2×4 grid of cards with icon, state and name; swipe sideways to change page.
- **Summary:** pull down from the top. Clock, indoor temperature, weather and 6 cards that light up (active or alert) with their entities.
- **Everything local:** the panel follows the entities on its own, through [API subscriptions](api_subscribe.md), with no automation
  running on every change. The relays work without Wi-Fi.

See [Interface](interface.md).

## Documentation

- **Getting started:** [Installation](install.md) · [Move from NSPanel Easy](migration_nspanel_easy.md) ·
  [Back up the stock firmware](backup_stock_firmware.md)
- **Configuration:** [Blueprint](blueprint.md) · [Interface](interface.md) · [Substitutions](substitutions.md) ·
  [Language](localization.md) · [Network](network.md) · [Customization](customization.md) · [Pins](pins_customization.md) ·
  [Display UART](hw_uart.md)
- **Add-ons:** [TFT upload](addon_upload_tft.md) · [Bluetooth proxy](addon_bluetooth_proxy.md) ·
  [Display light](addon_display_light.md) · [ESPectre](addon_espectre.md)
- **Guides:** [How-to](howto.md) · [Alarm](alarm.md)
- **Reference:** [API](api.md) · [API subscriptions](api_subscribe.md) · [Page canvas](page_canvas.md) ·
  [Icons](icons/cheatsheet.html)
- **Troubleshooting:** [Startup](error_initializing.md) · [Compiling](error_compiling.md) · [TFT upload](tft_upload.md) ·
  [Compatibility](version_compatibility.md)
- **Project:** [Development](development.md)
