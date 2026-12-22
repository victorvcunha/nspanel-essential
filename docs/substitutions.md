# Substitutions

**English** · [Português](pt-BR/substitutions.md)

NSPanel Essential is tuned at build time by the `substitutions` in the panel's YAML.
This page lists the ones meant for users, with their default and effect.
The ones not listed here are internal (constants, values shared with the `.tft` or the blueprint) and may change without notice.

## How to use

Put the substitution in the `substitutions` section of the panel's YAML and install the firmware again.
Every substitution applies at build time, so it only takes effect after the next install.

```yaml
substitutions:
  device_name: "nspanel_living_room"
  friendly_name: "Living Room Switch"
  wifi_ssid: !secret wifi_ssid
  wifi_password: !secret wifi_password
  home_page: buttonpage02
  buttons_bar_text_follow_color: "true"
```

The language of the screen is not a substitution: it is chosen in the blueprint (see [Language](localization.md)).

## General

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| :- | :- | :- |
| `device_name` | `nspanel` | Device name in ESPHome; it also makes up the entity IDs. |
| `friendly_name` | `${device_name}` | Name in Home Assistant. |
| `name` | `${device_name}` | Old name, for configurations from old versions. Prefer `device_name`. |
| `api_encryption_key` | `""` | Encryption key of the communication with Home Assistant. Empty turns it off. See [Customization](customization.md#api-encryption). |
| `ota_encryption` | `false` | Encrypts OTA with the API key and starts requiring it. Recommended. See [Customization](customization.md#ota-encryption). |
| `ota_password` | `""` | OTA password. Empty turns it off. With `ota_encryption`, it only helps migrate a panel that still expects a password. |
| `temp_units` | `°C` | Temperature unit (`°C` or `°F`) of everything the panel shows on its own. The blueprint must use the same. |
| `sntp_servers` | `""` | Time servers (up to 3, separated by `;`), to show the time before Home Assistant connects. Empty uses Home Assistant only. |
<!-- markdownlint-enable MD013 -->

## Pages and screen

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| :- | :- | :- |
| `home_page` | `buttonpage01` | Home page: where the panel goes back to after the idle time, when it wakes up and on every navigation to "home". It can be `buttonpage01` to `buttonpage04` or `entitypage01` (summary). |
| `require_disarm_before_rearm` | `false` | With the alarm armed, hides the other modes: it must be disarmed first. See [Alarm](alarm.md). |
| `page_entities_value_font_large_max_len` | `8` | Longest value (in characters; narrow ones like `i`, `l`, `.` count as half) shown with the large font on the summary cards; longer ones use a smaller font. |
| `page_entities_value_font_medium_max_len` | `12` | Longest value shown with the medium font; longer ones use the smallest. It cannot be smaller than the previous one. |
| `wakeup_with_button_press` | `false` | A press on a hardware button wakes the screen up from the screensaver. |
| `wakeup_with_button_press_dimmed` | `false` | Woken up by the hardware button, the screen stays at the dimmed brightness. |
<!-- markdownlint-enable MD013 -->

## Hardware buttons

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| :- | :- | :- |
| `buttons_bar_text_follow_color` | `false` | Draws each button's label in the color of its bar (which follows the state), instead of the color chosen in the blueprint. |
| `hw_button_left_double_click` / `hw_button_right_double_click` | `false` | Turns on the double press for the button. With it, every single press is delayed by `multi_click_gap`. See [Customization](customization.md#double-press-on-the-hardware-buttons). |
| `multi_click_press` / `multi_click_gap` | `600ms` / `350ms` | Double press timings. |
| `invalid_cooldown` | `100ms` | Pause after an invalid sequence of presses. |
<!-- markdownlint-enable MD013 -->

The bar colors are chosen in the blueprint.

## Connection with Home Assistant

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| :- | :- | :- |
| `api_stale_grace_period` | `30s` | Time without Home Assistant until the values on the screen are marked as stale (card 1 of the summary switches to the panel's sensor, for example). After a restart, they stay that way until Home Assistant connects. |
| `panel_order` | `-1` | Position of this panel when the panels spread their requests to Home Assistant, from `0`. `-1` uses the order found by the blueprint. |
<!-- markdownlint-enable MD013 -->

## Sounds

The sounds use the [RTTTL](https://esphome.io/components/rtttl/) format: `name:d=duration,o=octave,b=tempo:notes`.

| Substitution | Default | What it does |
| :- | :- | :- |
| `boot_sound` | `false` | Plays `tone_boot` at the end of the boot. |
| `tone_boot` | `two short:d=4,o=5,b=100:16e6,16e6` | Boot sound. |
| `page_unavailable_sound` | `false` | Plays `tone_page_unavailable` when a page is refused because Home Assistant is missing. |
| `tone_page_unavailable` | `unavailable:d=16,o=5,b=160:a5,e5` | Sound of the refused page. |

## Advanced

Timings, memory and diagnostics. The defaults suit almost everyone; change them only to solve a specific problem.

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| :- | :- | :- |
| `api_subscribe_max` | `128` | Maximum number of [subscription](api_subscribe.md) bindings. |
| `api_subscribe_entity_len` | `96` | Maximum length of an `entity_id` in the subscriptions (32 to 255). Changing it discards the stored bindings once. |
| `api_subscribe_debounce` | `10s` | Silence after the last binding before the panel restarts to apply them. |
| `api_subscribe_timeout` | `120s` | Time without the end marker before storing the bindings without checking. |
| `api_subscribe_wipe_nvs_on_failure` | `false` | Erases the panel's storage when it cannot store the bindings. See [Subscriptions](api_subscribe.md#could-not-persist-in-the-log). |
| `api_icon_names_block`, `_retries`, `_timeout`, `_spread_ms`, `_spread_min_ms`, `_pause_ms` | `400`, `3`, `5s`, `30000`, `0`, `1000` | How the panel asks the blueprint for the list of icon names. See [Subscriptions](api_subscribe.md#options). |
| `ntc_source_filter_delta` | `0.002` | Minimum change of the temperature sensor's voltage before publishing a new value. Increase it if the temperature wobbles for no reason. |
| `ntc_source_filter_heartbeat` | `5min` | Interval to publish the temperature again even without a change. |
| `temp_calibration_warmup` | `30` | Minutes after boot before the [automatic calibration](blueprint.md#nspanel-temperature-sensor---calibration-reference) starts. |
| `temp_calibration_time_constant` | `30` | Minutes for the correction to cover about 63 % of a change. |
| `temp_calibration_max_age` | `120` | Minutes without a change of the reference before calibration pauses. |
| `temp_calibration_hysteresis` | `0.75` | Fraction of a correction step the calibrated value must move before the correction changes. |
| `THEME_DARK_COLOR_PCO_MAIN`, `_SECONDARY`, `_NAVIGATION`, `_UNSUPPORTED` | `59262`, `48699`, `36054`, `10699` | RGB565 colors of the main (`#E6ECF5`), secondary (`#B8C4D8`), navigation (`#8E9BB3`) and unavailable (`#2A3A5C`) texts. |
| `WIFI_USE_PSRAM` | `true` | Lets Wi-Fi use the PSRAM, freeing internal memory. |
| `memory_dump_details` | `false` | Details each memory region in the log. For diagnostics only. |
| `uart_debug` | `false` | Logs the traffic with the screen. For diagnostics only. |
<!-- markdownlint-enable MD013 -->

## On other pages

| Substitutions | Where |
| :- | :- |
| `BAUD_RATE`, `BAUD_RATE_TIMEOUT`, `BAUD_RATE_DELAY_AFTER_POWER_ON`, `BAUD_RATE_PROBE_MS` | [Display UART](hw_uart.md) |
| `GPIO_*` | [Pins](pins_customization.md) |
| `include_action_wake_up` | [How-to](howto.md#wake-the-panel-up) |
| TFT upload (`upload_tft_automatically`, `nextion_update_url`...) | [Add-on: TFT upload](addon_upload_tft.md#options) |
| `bluetooth_proxy_active_scan` | [Add-on: Bluetooth proxy](addon_bluetooth_proxy.md) |
| `espectre_*` | [Add-on: ESPectre](addon_espectre.md#options) |
