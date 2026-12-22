# Add-on: Bluetooth proxy

**English** · [Português](pt-BR/addon_bluetooth_proxy.md)

Turns the panel into an ESPHome [Bluetooth proxy](https://esphome.io/components/bluetooth_proxy/), extending the reach of
Home Assistant's Bluetooth: useful for Bluetooth devices near the panel and to track BLE devices (phones, tags)
from room to room. To save resources, the BLE scan only runs while Home Assistant is connected to the panel.

> [!IMPORTANT]
> Bluetooth uses a lot of memory and makes the firmware much bigger.
> See [Memory](customization.md#memory) and [Reduce flash use](customization.md#reduce-flash-use).

## Installation

Add the file to the `files:` list, after the basic package:

```yaml
packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - esphome/nspanel_esphome_addon_bluetooth_proxy.yaml
```

| Substitution | Default | What it does |
| --- | --- | --- |
| `bluetooth_proxy_active_scan` | `"true"` | Asks devices for scan responses: more data (like names), more radio use. |

The [TFT upload](addon_upload_tft.md) add-on stops Bluetooth and frees its memory before uploading, so both work together.

## In Home Assistant

Home Assistant discovers the panel as a Bluetooth adapter, in **Settings** > **Devices & services** > **Bluetooth**.
No new entity shows up on the panel's page.
