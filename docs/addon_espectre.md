# Add-on: ESPectre motion detection

**English** · [Português](pt-BR/addon_espectre.md)

Uses the panel's Wi-Fi traffic as a motion sensor, with the ESPHome ESPectre component.
See [ESPectre.dev](https://espectre.dev) to understand how it works and for its license.

With the screen off, motion wakes the panel up. To use ESPectre only as a sensor in Home Assistant, without waking the screen,
use `espectre_wake_on_motion: "false"`. For good results, calibrate each panel with the room empty
(in **Settings** > **Devices** > **ESPHome**).

> [!NOTE]
> The panel handles this add-on along with everything else, but keep an eye on the firmware size.
> Bluetooth and ESPectre at the same time is especially heavy, because they share the same radio; the combination is not recommended.

## Requirements

ESPHome 2026.11.0 or newer, which already ships the ESPectre component.

## Installation

```yaml
packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - esphome/nspanel_esphome_addon_espectre.yaml
```

## Options

All values in quotes:

<!-- markdownlint-disable MD013 -->
| Substitution | Values | Default | What it does |
| :- | :-: | :-: | :- |
| `espectre_detection_algorithm` | `"high_accuracy"` or `"lightweight"` | `"high_accuracy"` | Detection algorithm (see the ESPectre documentation). |
| `espectre_traffic_generator_mode` | `"ping"`, `"dns"`, `"dns_tcp"`, `"wifi_raw"` or `"external"` | `"wifi_raw"` | Where the measured traffic comes from. `"external"` with the traffic generator app. |
| `espectre_quiet_boot_log` | `"false"` or `"true"` | `"false"` | Holds the ESPectre status line in the log until the end of the boot. |
| `espectre_wake_on_motion` | `"true"` or `"false"` | `"true"` | `"false"` does not wake the screen on motion; the sensor keeps working. |
<!-- markdownlint-enable MD013 -->

## Entities

| Entity | Type | What it is |
| :- | :- | :- |
| ESPectre Motion | Binary sensor | Motion detected. Wakes the screen up (unless `espectre_wake_on_motion` is `"false"`). |
| Calibration Active | Binary sensor | On during calibration. |
| Movement Score | Sensor | Current motion level. |
| Motion Threshold, Motion On Hits, Motion Off Hits | Number | Detection tuning. |
| CSI Traffic Source, Detection Profile, CSI Packet Spacing | Select | Traffic and detection. |
| Sensing Enabled | Switch | Turns detection on or off; kept across restarts. |
| Recalibrate | Button | `lightweight`: calibrates again (empty room). `high_accuracy`: restores the default threshold. |
| Generator Rate, Traffic TX/RX Rate, CSI Accepted Rate, CSI Temporal Occupancy, WiFi RSSI | Sensor (diagnostic) | Traffic diagnostics. |
| Refresh Diagnostics | Button (diagnostic) | Refreshes the diagnostic sensors. |

Detection stops during OTA and the TFT upload and comes back after the restart.

## Network load

> [!WARNING]
> By default, each panel sends a stream of about 100 packets per second to the router, all the time.
> Users have seen problems from about 3 panels on, and one router could not cope with 7. With more than two ESPectre devices, consider:
>
> - The [ESPectre traffic generator app](https://espectre.dev/guides/home-assistant/#ha-traffic-generator) in Home Assistant,
>   with the panels in `"external"` mode: a single multicast stream for all of them.
> - Sending each panel's traffic to another host: `traffic_generator_target_ip` in `espectre:` and the `"ping"`, `"dns"` or `"dns_tcp"` mode.

More details in [traffic sources](https://esphome.io/components/espectre/#traffic-sources).

## Together with Bluetooth

It works, but for long-term use a separate Bluetooth proxy is better. This setting shares the radio without Bluetooth getting in ESPectre's way:

```yaml
esp32:
  framework:
    type: esp-idf
    sdkconfig_options:
      CONFIG_ESP_COEX_SW_COEXIST_ENABLE: n

esp32_ble_tracker:
  software_coexistence: false
  scan_parameters:
    interval: 100ms
    window: 5ms
```
