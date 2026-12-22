# Customization

**English** · [Português](pt-BR/customization.md)

The panel's YAML accepts any ESPHome feature. Most components of this project have an `id`, which can be used with
`!extend` to add or change behavior, and `!remove` to take it away.
See the [ESPHome configuration types](https://esphome.io/guides/configuration-types.html).

> [!IMPORTANT]
> Customizations are your own responsibility. Keep an eye on memory use: near the limit, the panel becomes unstable or refuses
> the next updates.

Examples:

- [API encryption](#api-encryption)
- [OTA encryption](#ota-encryption) and [OTA password](#ota-password)
- [Web server](#web-server)
- [Without Home Assistant](#without-home-assistant)
- [Time server (SNTP)](#time-server-sntp) and [time zone](#time-zone)
- [Screen on sensor](#screen-on-sensor) and [current brightness](#current-brightness)
- [Sleep and wake-up buttons](#sleep-and-wake-up-buttons) and [wake up with the hardware buttons](#wake-up-with-the-hardware-buttons)
- [Deep sleep](#deep-sleep)
- [Scheduled actions](#scheduled-actions)
- [Hardware button scripts](#hardware-button-scripts), [double press](#double-press-on-the-hardware-buttons) and
  [momentary button](#momentary-button)
- [Relays: local mode](#expose-the-relays-local-mode), [interlock](#relay-interlock) and
  [three-way](#relays-as-a-three-way-switch)
- [Restart by holding a button](#restart-by-holding-a-button)
- [Reduce flash use](#reduce-flash-use), [compile on weak machines](#compile-on-weak-machines) and
  [partition table over OTA](#partition-table-over-ota)

The network settings (Wi-Fi, static IP, DNS, restart without connection) are in [Network](network.md).

## How to customize

Put the customizations in the marked area (or at the end of the YAML):

```yaml
substitutions:
  device_name: "nspanel_living_room"
  # ...

##### My customization - Start #####
# More detailed log (for diagnostics only)
logger:
  level: VERBOSE
##### My customization - End #####

packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
```

To remove a default setting:

```yaml
ota:
  - id: !extend ota_std
    password: !remove
```

> [!IMPORTANT]
> Removing components can stop the panel from talking to the blueprint or receiving OTA, and then flashing by cable is the only way left.

## Memory

After compiling, ESPHome shows the static use:

```log
RAM:   [=         ]  10.5% (used 34484 bytes from 327680 bytes)
Flash: [=======   ]  67.5% (used 1239253 bytes from 1835008 bytes)
```

On top of that, the firmware uses dynamic memory while it runs, which ESPHome does not check.
**Keep the static RAM below 20 % and the flash below 75 %.** Short on memory, the panel restarts on its own or does not even boot
(black screen), and only comes back by flashing a lighter firmware by cable.

- Be careful with heavy components, like `bluetooth_proxy`.
- Compile with **Manual download** before installing, to see the use without risking OTA.
- Near the flash limit, see [Reduce flash use](#reduce-flash-use).

## API encryption

Encrypts the communication with Home Assistant. Highly recommended, above all with an [alarm](alarm.md).

```yaml
substitutions:
  api_encryption_key: !secret api_encryption_key_panel_1
```

Use one key per panel. A new key can be generated on the [ESPHome native API](https://esphome.io/components/api/#configuration-variables) page.

> [!IMPORTANT]
> Changing the encryption can break the connection: then the panel must be removed from the ESPHome integration and added again.

## OTA encryption

Encrypts OTA with the same key as the API: it protects the firmware image (which contains the Wi-Fi password and the key) and
authenticates who sends the update, with no password needed. It requires API encryption.

```yaml
substitutions:
  api_encryption_key: !secret api_encryption_key_panel_1
  ota_encryption: true
```

> [!IMPORTANT]
> From then on the panel refuses OTA without the key. If the key is lost, only flashing by cable is left.

How to get there:

- **New panel, flashed by cable:** add the lines above before the first flash.
- **Panel with an empty `ota_password`:** the current firmware must offer encryption (the log shows
  `Encryption: offered, plaintext accepted`). If it does not, install once with `ota_encryption: false` and then with `true`.
- **Panel with an OTA password:** set `ota_encryption: true` and keep the current `ota_password` for one install; then
  leave `ota_password` empty.

At the end, the log shows `Encryption: required`.

### OTA password

Prefer encryption. To use a password only:

```yaml
substitutions:
  ota_password: !secret ota_password
```

To change an existing password, keep the current one in `ota_password`, install once with this snippet, then delete the snippet
and put the new password in `ota_password` (it does not work with `ota_encryption`):

```yaml
esphome:
  on_boot:
    - priority: 601.0
      then:
        - lambda: |-
            id(ota_std).set_auth_password("New password");
```

## Web server

```yaml
web_server:
  auth:
    username: !secret web_server_username
    password: !secret web_server_password
```

It uses a lot of memory.

## Without Home Assistant

Without Home Assistant, the panel does not open pages that depend on it: it goes back to the home page (and wakes up there, if the
wake-up page depends on Home Assistant). These work without it: the button pages (with the stored states), the summary (card 1
switches to the panel's sensor) and the settings.

After a restart without Home Assistant, the panel waits about a minute and finishes booting with the stored settings.
When Home Assistant comes back, it asks the blueprint for the settings again.

To play a sound when something is refused because Home Assistant is missing:

```yaml
substitutions:
  page_unavailable_sound: true
  tone_page_unavailable: "unavailable:d=16,o=5,b=160:a5,e5"  # Optional
```

## Time server (SNTP)

By default the time comes from Home Assistant; without it (for example after a power cut with Home Assistant down),
the clock shows `--:--`. Time servers only need Wi-Fi and bring the time before Home Assistant:

```yaml
substitutions:
  # The router and, as a backup, the NTP Pool
  sntp_servers: "192.168.0.1;0.pool.ntp.org;1.pool.ntp.org"
```

Prefer a server on your network (many routers have one). Public servers are on the internet (see [Network](network.md#internet)).
Until Home Assistant connects, the time uses the time zone detected at build time; if yours is different, see [Time zone](#time-zone).

> [!IMPORTANT]
> If you changed `time_provider` to `platform: sntp`, replace it with `sntp_servers`. Both together fail to compile.

## Time zone

```yaml
time:
  - id: !extend time_provider
    timezone: "America/Sao_Paulo"
```

## Screen on sensor

```yaml
binary_sensor:
  - name: Display state
    id: display_state
    platform: template
    lambda: |-
      return (current_page_id != get_page_id("screensaver"));
```

## Current brightness

```yaml
sensor:
  - id: current_brightness
    name: Display Current brightness
    platform: nextion
    variable_name: dim
    precision: 0
    accuracy_decimals: 0
    unit_of_measurement: "%"
    icon: mdi:brightness-percent
    internal: false
    disabled_by_default: false
```

## Sleep and wake-up buttons

```yaml
button:
  - name: Sleep
    id: force_sleep
    platform: template
    icon: mdi:sleep
    on_press:
      then:
        - script.execute: go_sleep
  - name: Wake-up
    id: force_wake_up
    platform: template
    icon: mdi:alarm
    on_press:
      then:
        - script.execute:
            id: wakeup
            reset_timer: true
```

## Wake up with the hardware buttons

By default, a press on a hardware button with the screen off only sends the event to Home Assistant. To also wake the screen up:

```yaml
substitutions:
  wakeup_with_button_press: true
  wakeup_with_button_press_dimmed: true  # Optional: wakes up at the dimmed brightness
```

It works on the panel itself, without the `wake_up` action. At the dimmed brightness, a touch on the screen goes back to the normal brightness.

## Deep sleep

The panel sleeps for 7 hours from 11 pm (screen off and no Wi-Fi); the left button wakes it up:

```yaml
deep_sleep:
  wakeup_pin:
    number: 14  # 14 is the left button, 27 the right one
    allow_other_uses: true
  wakeup_pin_mode: INVERT_WAKEUP

binary_sensor:
  - id: !extend left_button
    pin:
      allow_other_uses: true

time:
  - id: !extend time_provider
    on_time:
      - hours: 23
        minutes: 0
        seconds: 0
        then:
          - deep_sleep.enter:
              sleep_duration: 7h
```

## Scheduled actions

Schedules on the panel itself work without Wi-Fi and without Home Assistant:

```yaml
time:
  - id: !extend time_provider
    on_time:
      - hours: 7
        minutes: 30
        seconds: 0
        then:
          - switch.turn_on: relay_1
      - hours: 23
        minutes: 30
        seconds: 0
        then:
          - switch.turn_off: relay_1
```

## Hardware button scripts

Each event of the hardware buttons has a script that can be extended:
`button_left_press_short`, `button_left_press_long`, `button_left_press_double`, `button_left_release`
and the same with `right`. Example: controlling a Shelly cover directly when Home Assistant is down:

```yaml
http_request:

script:
  - id: !extend button_left_press_long
    then:
      - if:
          condition:
            - not:
                api.connected:
          then:
            - http_request.get:
                url: http://192.168.1.100/roller/0?go=open
  - id: !extend button_left_release
    then:
      - if:
          condition:
            - not:
                api.connected:
          then:
            - http_request.get:
                url: http://192.168.1.100/roller/0?go=stop
```

## Double press on the hardware buttons

Each hardware button can send the double press as an event of its own:

| Gesture | `command` of the `button_click` event | When |
| --- | --- | --- |
| Press | `short_click` | One press, released before another starts |
| Double press | `double_click` | Two presses in a row |
| Hold | `long_click` | With the button held for 0.8 s |

The blueprint has an action for each gesture. The double press is turned on per button:

```yaml
substitutions:
  hw_button_left_double_click: true
  # hw_button_right_double_click: true
  multi_click_press: 500ms  # Optional: longest press that still counts as a press
  multi_click_gap: 300ms    # Optional: gap between the two presses
```

**The cost:** with the option, every single press on that button is delayed by `multi_click_gap` (0.35 s), because the panel waits
for a possible second press. `multi_click_press` must stay below the 0.8 s of the hold.

## Momentary button

The relay stays on only while the button is pressed:

```yaml
binary_sensor:
  - id: !extend left_button
    on_click:
      then:
    on_press:
      then:
        - switch.turn_on: relay_1
    on_release:
      then:
        - switch.turn_off: relay_1
```

## Expose the relays' local mode

Creates switches in Home Assistant to turn the local control of each relay on and off (useful, for example, to cut the
power of a smart bulb when energy is expensive):

```yaml
switch:
  - name: Relay 1 Local
    platform: template
    id: relay1_local
    entity_category: config
    internal: false
    optimistic: true
    lambda: |-
      return static_cast<bool>(id(hardware_settings).relay1_local);
    on_state:
      then:
        - lambda: |-
            id(hardware_settings).relay1_local = x;
```

## Relay interlock

Keeps both relays from being on at the same time (for example on a cover motor). Read the
[ESPHome notes](https://esphome.io/components/switch/gpio.html#interlocking) first.

```yaml
switch:
  - id: !extend relay_1
    interlock: [relay_1, relay_2]
    interlock_wait_time: 500ms
  - id: !extend relay_2
    interlock: [relay_1, relay_2]
    interlock_wait_time: 500ms
```

## Relays as a three-way switch

The two relays become a two-position switch (SPDT), like a three-way switch: the panel replaces the switch wired to the line,
and the light keeps working from both ends without Wi-Fi and without Home Assistant. The relays are always in opposite states.

```yaml
switch:
  - id: !extend relay_1
    on_state:
      then:
        - lambda: |-
            relay_2->control(not x);
            global_preferences->sync();
  - id: !extend relay_2
    on_state:
      then:
        - lambda: |-
            relay_1->control(not x);
            global_preferences->sync();
```

Set the relays to local control in the blueprint for the buttons to work without Home Assistant.
`global_preferences->sync()` stores the state right away, which wears the flash if the relays change many times a minute.

> [!WARNING]
> This changes the behavior, not the wiring: have an electrician check the installation.
> Do not use it with anything that needs both relays off at the same time (like motors).

## Restart by holding a button

```yaml
binary_sensor:
  # Holding the left one for 15 s restarts the screen
  - id: !extend left_button
    on_multi_click:
      - timing:
          - ON for at least 15.0s
        invalid_cooldown: ${invalid_cooldown}
        then:
          - switch.turn_off: screen_power
          - delay: 5s
          - switch.turn_on: screen_power
          - delay: 2s
          - lambda: disp1->soft_reset();
  # Holding the right one for 15 s restarts the panel
  - id: !extend right_button
    on_multi_click:
      - timing:
          - ON for at least 15.0s
        invalid_cooldown: ${invalid_cooldown}
        then:
          - button.press: restart_nspanel
```

## Reduce flash use

Saves about 55 kB, at the cost of less detailed crash logs:

```yaml
esp32:
  framework:
    advanced:
      assertion_level: SILENT
```

Do not use `assertion_level: DISABLE`.

## Compile on weak machines

On machines with little memory (Raspberry Pi 3, under 2 GB):

```yaml
esphome:
  compile_process_limit: 1
```

## Framework

The project uses `esp-idf`, which uses less memory. `arduino` is no longer supported.
Changing the framework changes the partition table, so it requires flashing by cable.

## Partition table over OTA

Panels installed a long time ago, or coming from Tasmota, may have an old partition table, with a small NVS (20 KB instead of 448 KB).
Since ESPHome 2026.5 the table can be updated over OTA, without opening the panel.

> [!CAUTION]
> Keep the panel powered during the update (under 15 s). If power fails, it only comes back by cable.
> **Everything stored on the panel is erased** (calibration, brightness, relay states); the blueprint sends the pages again.

1. Allow the update and install the firmware:

   ```yaml
   ota:
     - id: !extend ota_std
       allow_partition_access: true
   ```

2. From the ESPHome command line:

   ```bash
   esphome compile your-panel.yaml
   esphome upload --partition-table your-panel.yaml
   ```

3. Remove `allow_partition_access` and install again.

With the ESPHome add-on in Home Assistant, the commands run inside the container
(`docker exec -it -w /config/esphome $(docker ps -q -f name=esphome) bash`, from a terminal with protection mode off).
More details in the [ESPHome documentation](https://esphome.io/components/ota/esphome/).
