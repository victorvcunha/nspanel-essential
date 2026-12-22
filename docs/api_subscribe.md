# API subscriptions

**English** · [Português](pt-BR/api_subscribe.md)

Subscriptions make the panel get the state of entities straight from Home Assistant, through the ESPHome API, instead of an
automation reacting to every change and sending the result to the panel.

The blueprint still decides *which* entity goes in *which* component. Once that is registered, Home Assistant sends the state
changes straight to the panel, which draws on its own: no automation runs, no trace, no logbook entry.
That is how the button pages, the summary cards, the custom buttons of the climate page, the wake-up sensors and the
calibration reference work.

## Why it exists

Without subscriptions, every state change of every entity shown triggers the blueprint's automation: thousands of runs a day
on a panel with a busy presence sensor and a few lights. With subscriptions, the automation runs once per session.

## How it works

### Bindings

A **binding** links an entity to a component:

| Field | What for |
| --- | --- |
| `page` | The component's page, for example `buttonpage01` |
| `component` | The page's component, for example `button01` |
| `entity` | The `entity_id` to follow |
| `attribute` | An attribute instead of the state; empty uses the state |
| `device_class` | Picks the icon by domain, class and state |
| `inverted` | Shows the component with the entity inactive |

The bindings are stored in the panel's NVS partition. The look (icons and colors) is not stored: it arrives with every push.

A binding with `attribute` only gets that attribute, never the state (that is how card 2 reads `temperature` from a weather entity
and card 1 reads `current_temperature` from a `climate`). An attribute that exists but is empty arrives as `None`; a missing attribute
is not sent, and the panel keeps the last value.

### Cycle

1. **Boot.** Before the API connects, the panel loads the stored bindings and registers one subscription per binding.
   `climate` bindings also subscribe to the `hvac_action` attribute, unless they already use another attribute.
2. **Connection.** Home Assistant sends the current state of every subscribed entity.
3. **Push.** The blueprint calls `api_subscribe` once per component and closes with `api_subscribe_end`, saying how many it sent.
   All calls carry the same `push_id`.
4. **Storage.** If the set received differs from the stored one, the panel stores it and restarts. If it is the same (the usual case on
   every reconnection), nothing happens. If storing fails, the panel does **not** restart: it keeps the bindings loaded at boot.
5. **Use.** Home Assistant sends the changes and the panel draws.

### Why restart

ESPHome only sends subscription requests to Home Assistant right after connecting. As the blueprint can only send the bindings after
connecting, a new binding does not apply in the same session: the panel stores it and restarts to register it in time on the next boot.
It is an ESPHome limitation.

That is why **changing the bound entities in the blueprint restarts the panel once**. Changing only the look (icon, color, name) does not.

## Options

The `nspanel_esphome_api_subscribe.yaml` package is already part of the default package and turns on `api: homeassistant_states: true`.

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| --- | --- | --- |
| `api_subscribe_max` | `128` | Maximum number of bindings. |
| `api_subscribe_entity_len` | `96` | Maximum length of an `entity_id`, with the terminator (32 to 255). A longer `entity_id` is not bound; the log says the length needed. |
| `api_subscribe_debounce` | `10s` | Silence after the last binding before restarting. |
| `api_subscribe_timeout` | `120s` | Time without the end marker before storing without checking. |
| `api_icon_names_block` | `400` | Icon names requested per block (1 to 1000). |
| `api_icon_names_timeout` | `5s` | Wait for a block before asking again. |
| `api_icon_names_retries` | `3` | Attempts per block before drawing the icons by domain. |
| `api_icon_names_spread_ms` | `30000` | End of the window (ms) in which the panels spread their first request. `0` asks right away. |
| `api_icon_names_spread_min_ms` | `0` | Start of that window (ms). |
| `api_icon_names_pause_ms` | `1000` | Pause (ms) between blocks, doubled on each new attempt. |
| `api_subscribe_wipe_nvs_on_failure` | `false` | Erases all storage and restarts when the bindings cannot be stored. Read [this](#clear-the-storage-automatically) first. |
<!-- markdownlint-enable MD013 -->

**Spreading the panels.** The blueprint tells each panel how many panels there are and its position. Each panel makes its first request
in its turn within the window (with 3 panels and the defaults: 0, 10 and 20 s). To choose the order, use `panel_order` on each panel
(`0` first).

## Actions

### `api_subscribe`

Registers a binding.

<!-- markdownlint-disable MD013 -->
| Parameter | Type | What it is |
| --- | --- | --- |
| `push_id` | text | Push identifier, the same in every call of a push, up to 23 characters. See [Push identifier](#push-identifier). |
| `page` | text | Page: `wakeup`, `calibration`, `buttonpage01` to `buttonpage04`, `climate` and `entitypage01` have a renderer. |
| `component` | text | Component, for example `button01` or `card03`. |
| `entity` | text | The `entity_id`. |
| `attribute` | text | Attribute to follow; empty for the state. |
| `device_class` | text | The entity's `device_class`; empty if it has none. |
| `icon_on` / `icon_off` | text | Code of the active/inactive icon; empty is resolved on the panel. |
| `color_on` / `color_off` | list of integers | Active/inactive RGB color. |
| `inverted` | true or false | Shows the component with the entity inactive. |
| `icon_name` | text | Icon by name (`mdi:lamp`), used when `icon_on` is empty. |
<!-- markdownlint-enable MD013 -->

> [!IMPORTANT]
> A push replaces **all** bindings. Calling `api_subscribe` alone, outside a complete push, deletes the others.

### `api_subscribe_end`

Closes the push: `push_id` (text) and `count` (integer, how many `api_subscribe` calls were made).
If the count does not match, the push is discarded and the previous bindings stay.
Bindings beyond `api_subscribe_max` are counted but not stored; the log says which ones were left out.

### `api_subscribe_icon_names`

Sends a block of MDI icon names, for the panel to turn a name (`icon_name`, or an entity's `icon` attribute on the button pages)
into the icon's code. The names come in the order of the codes: the name at position *n* is icon `U+E000 + n`.
It stays in PSRAM, is not stored and does not cause a restart.

The panel asks for the blocks on its own, with the `icon_names_request` event (fields `start` and `count`), one at a time.

| Parameter | Type | What it is |
| --- | --- | --- |
| `start` | integer | Position of the block's first name. |
| `total` | integer | How many names the list has in total. |
| `names` | text | The block's names, separated by commas, without `mdi:`. |

### Push identifier

The panel compares the `push_id` values as text to know which push started last: a newer one replaces the one arriving, and calls
with an older one are ignored. Use a value that sorts by time and has a letter (so Home Assistant does not turn it into a number):

```yaml
push_id: '{{ utcnow().strftime("%Y%m%dT%H%M%S%f") }}'
```

Compute it once per push and send the same value in every call, including `api_subscribe_end`.

## Button pages

Each button has a binding of the entity on the `buttonNN` component and optional bindings on the same component with a suffix:

| Component | Binds | What for |
| --- | --- | --- |
| `buttonNN` | The entity's state | On background, icon, color, availability |
| `buttonNN:v` | A value attribute, or `last_triggered` of automations and scripts | The value below the icon |
| `buttonNN:c` | `rgb_color` (lights) or `action` (humidifiers) | The icon's color |
| `buttonNN:s` | The state of the State Indicator Entity | The on background, instead of the entity's state |
| `buttonNN:i` | The entity's `icon` attribute | An icon that changes over time |

The value attribute is `brightness` (lights), `percentage` (fans), `current_position` (covers), `current_temperature` (climates)
and `current_humidity` (humidifiers).

What is not a binding arrives once per session with `buttons_setup`, one call per page (it stays in PSRAM, no restart):

| Parameter | Type | What it is |
| --- | --- | --- |
| `page` | text | Page, for example `buttonpage01`. |
| `labels` | list of texts | Line 1 of each button (the name), in order. |
| `areas` | list of texts | Line 2 of each button (the area), in order. |
| `state_values` | list of texts | State Values, in order; empty uses the default on/off. |
| `confirm` | integer | Buttons that ask for confirmation (bit 0 = `button01`). |
| `temperature_unit` | text | Unit after a climate's temperature. |

## Summary

The summary cards (`entitypage01`) use these components:

| Component | Binds | What for |
| --- | --- | --- |
| `card01:t` | Temperature sensor, or `current_temperature` of a `climate` | Value of card 1 (without it, the panel's sensor) |
| `card01:d` | The main climate entity | A tap on card 1 opens its details |
| `card02:w` | The weather entity | Icon and condition of card 2, in the panel's language |
| `card02:t` | Temperature sensor, or `temperature` of the weather entity | Value of card 2 |
| `card03` to `card08` | The row's entity | **Active** highlight |
| `card03:a` to `card08:a` | The row's entity | **Alert** highlight |
| `card03:d` to `card08:d` | The row's entity | A tap opens the details, through the `entity_details_open` script |

The panel classifies the state as in the other subscriptions (a numeric value ≤ 0 is inactive) and writes `entitypage01.destaque`.
Without `:d`, the tap goes to Home Assistant as a `button_click` event.

## State classification

Each state received falls into one of four categories:

| Category | Normal | Inverted |
| --- | --- | --- |
| Active | Shows | Hides |
| Inactive | Hides | Shows |
| Transition | Shows | Shows |
| Not recognized (`unavailable`, `unknown`, `none`...) | Hides | Hides |

<!-- markdownlint-disable MD013 -->
| Domain | Active | Transition | Inactive |
| --- | --- | --- | --- |
| `alarm_control_panel` | `armed_*`, `triggered` | `arming`, `pending`, `disarming` | `disarmed` |
| `climate` | `heat`, `heating`, `cool`, `cooling`, `heat_cool`, `dry`, `drying`, `fan`, `fan_only`, `auto` | — | `off`, `idle` |
| `cover` | `open` | `opening`, `closing` | `closed` |
| `lock` | `unlocked`, `open`, `jammed` | `locking`, `unlocking`, `opening` | `locked` |
| `water_heater` | `on`, `eco`, `electric`, `gas`, `heat_pump`, `high_demand`, `performance` | — | `off` |
| `input_number`, `number`, `sensor` | any other usable value | — | `off`, `false` |
| the others | `on`, `true`, `1`, `active`, `home`, `playing` | — | `off`, `false`, `0`, `not_home`, `idle`, `standby`, `paused` |
<!-- markdownlint-enable MD013 -->

On `climate`, `hvac_action` takes priority when it has a value: a thermostat in `heat` but idle counts as inactive.

## Look

For `alarm_control_panel`, `climate`, `cover`, `lock` and `water_heater`, the icon and color change with the state and the panel resolves
them on its own (send the icon fields empty). A filled-in `icon_on`/`icon_off` takes priority; then comes `icon_name`.
The other domains use rules built into the firmware (the class's icon for the state, then the domain's default), which work before
Home Assistant connects. The color is `color_on` or `color_off`, depending on the classification.

## Limits

- **They have a renderer:** `buttonpage01` to `buttonpage04`, `entitypage01`, `climate` (custom buttons `button08` and `button09`),
  `wakeup` (wake-up sensors) and `calibration` (temperature reference to calibrate the panel's sensor, `temperature` component).
  Bindings for other pages are accepted and stored, but nothing is drawn (`[no renderer]` in the log).
- **A change of bindings costs a restart.** The look, inversion and identical pushes do not.
- **The panel does not store unchecked pushes forever:** after three pushes in a row without the end marker, it keeps the last
  good set and logs an error.

## Problems

### Nothing shows after binding

Check the loaded bindings in the log (`dump_config`):

```text
[C][nspanel.api.sub]: Subscriptions
[C][nspanel.api.sub]:   Bindings: 3 of 128
[C][nspanel.api.sub]:   buttonpage01.button01 <- light.living_room
[C][nspanel.api.sub]:   entitypage01.card02:w <- weather.home
[C][nspanel.api.sub]:   entitypage01.card02:t <- weather.home (temperature)
```

If the binding shows but nothing is drawn, no push brought the look in this session: restart the panel.
To see whether the value arrives, set the log to `VERBOSE` and look for the component's `nspanel.api.sub` line.

### A component bound to an attribute shows nothing

Check in **Developer tools** > **States** that the entity really has the attribute. A missing attribute is never sent.

### The panel restarts on every reconnection

The set received is always different from the stored one. Usually the bindings arrive in a different order on each push.

### `Push incomplete` in the log

The count of the end marker did not match. The push was discarded and the previous bindings stay. An `entity_id` that is too long is refused.

### `binding(s) over the limit` in the log

The push had more bindings than `api_subscribe_max`. Raise the limit or bind fewer components.

### `refusing to commit` in the log

Three pushes in a row without the end marker. Check that the automation calls `api_subscribe_end` after the last binding.

### `failed the integrity check` in the log

The stored bindings were incomplete (for example after a power cut while storing). The panel discards all of them and
starts with no bindings; the blueprint sends them again when Home Assistant connects.

### `Could not persist` in the log

The bindings did not fit in the NVS partition: the panel runs with the bindings from boot, which are gone on the next restart.
The partition may be full or fragmented. To clear it, add this button, install and press **Restart with Factory Default Settings**:

```yaml
button:
  - platform: factory_reset
    name: Restart with Factory Default Settings
```

This erases everything stored on the panel (calibration, brightness, timings), not just the bindings. If it happens again, the partition
is too small (panels installed long ago or coming from Tasmota have `0x5000`): see
[Partition table over OTA](customization.md#partition-table-over-ota). The line `NVS entries: ... used, ... free of ...` shows
how much of the partition is in use.

#### Clear the storage automatically

```yaml
substitutions:
  api_subscribe_wipe_nvs_on_failure: 'true'
```

With this, the panel clears it on its own and restarts when it cannot store the bindings. It is off by default because it erases
**everything** stored on the panel. Use it only with [API encryption](customization.md#api-encryption): without it, any
device on the network could trigger that wipe. The wipe happens at most once per boot, so it does not loop.
