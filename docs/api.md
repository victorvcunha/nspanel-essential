# API

**English** · [Português](pt-BR/api.md)

Actions the firmware registers in Home Assistant, to use in automations and scripts.

## Action names

The examples use `esphome.<panel>_<action>`. The real name comes from the ESPHome device name in lowercase, with spaces replaced
by `_`. Newer Home Assistant versions use the `friendly_name` (`"Living Room Switch"` → `living_room_switch`); older versions
used the `name`. Check it in **Developer tools** > **Actions**, searching for the panel's name.

> [!IMPORTANT]
> The actions do not validate their parameters. Wrong values (for example a color that is not a list of three integers from 0 to 255)
> can crash the firmware and restart the panel.

## List

<!-- markdownlint-disable MD013 -->
| Action | What it does |
| --- | --- |
| [`api_subscribe`, `api_subscribe_end`](#subscriptions-api_subscribe-api_subscribe_end) | Binds entities to screen components, which the panel updates on its own. |
| [`api_subscribe_icon_names`](api_subscribe.md#api_subscribe_icon_names) | Sends a block of MDI icon names the panel asked for. |
| [`buttons_setup`](api_subscribe.md#button-pages) | Sends the settings of a button page. |
| [`component_color`](#color-of-a-component-component_color) | Changes the text color of a component. |
| [`component_text_list`](#text-of-a-component-component_text_list) | Changes the text of a component, or sends commands to the screen. |
| [`component_val`](#value-of-a-component-component_val) | Changes the numeric value of a component. |
| [`components_visibility`](#show-or-hide-components-components_visibility) | Shows or hides components. |
| [`entity_details_show`](#open-the-details-of-an-entity-entity_details_show) | Opens the details page of an entity. |
| [`entity_snapshot`](#state-of-a-details-page-entity_snapshot) | Sends the state of the entities of a details page (used by the blueprint). |
| [`icon`](#icon-icon) | Changes the icon, color and visibility of an icon component. |
| [`page_alarm`](#alarm-page-page_alarm) | Updates the alarm page. |
| [`rtttl_play`](#play-a-sound-rtttl_play) | Plays an RTTTL tune. |
| [`upload_tft`](#upload-a-tft-upload_tft) | Writes a `.tft` from a URL. Must be turned on. |
| [`wake_up`](#wake-up-wake_up) | Wakes the screen up. Must be turned on. |
<!-- markdownlint-enable MD013 -->

NSPanel Essential does not have the NSPanel Easy actions `notification_show`, `notification_clear`, `utilities_group_refresh` and
`hw_button_state`.

### Subscriptions: `api_subscribe`, `api_subscribe_end`

With `api_subscribe_icon_names` and `buttons_setup`, they register bindings between Home Assistant entities and screen components.
From then on, Home Assistant sends the state changes straight to the panel, which draws on its own, with no automation running.
That is how the button pages and the summary work. See [API subscriptions](api_subscribe.md).

### Color of a component: `component_color`

- `page` (text): the component's page; empty for the current page or global variables; `mem` for memory variables handled by packages.
- `id` (text): the component.
- `color` (list of integers): RGB color, for example `[255, 0, 0]`.

```yaml
action: esphome.<panel>_component_color
data:
  page: entitypage01
  id: relogio
  color: [255, 0, 0]
```

### Text of a component: `component_text_list`

- `page` (text): the component's page, or `mem`.
- `id` (text): the component.
- `txt_list` (list of texts): for screen components, only the last item counts.

`mem` targets always available:

- `command`: each non-empty item goes to the screen as a Nextion command, in order. For example `txt_list: ["page buttonpage02"]`
  opens button page 2 (see [Open a page](howto.md#open-a-page)).
- `details_overlap`: title and icon of the next details page opened with `entity_details_show`, in the format
  `[entity, title, icon]`, with the icon as an MDI name (`mdi:<name>`). An empty title or icon uses the entity's.
- `popup_select_options`: options of the selection list (up to 32, in pages of 8).

```yaml
action: esphome.<panel>_component_text_list
data:
  page: mem
  id: details_overlap
  txt_list:
    - "light.living_room"
    - "Reading light"
    - "mdi:floor-lamp"
```

> [!NOTE]
> Other `mem` targets depend on the package that handles them (for example `nspanel_esphome_version.yaml` for the versions,
> or `nspanel_esphome_localization.yaml` for `language`). Without the package, the action is ignored.

### Value of a component: `component_val`

- `page` (text), `id` (text) and `val` (integer).

```yaml
action: esphome.<panel>_component_val
data:
  page: cover
  id: coverslider
  val: 25
```

### Show or hide components: `components_visibility`

- `page` (text), `ids` (list of texts) and `visible` (true or false).

It only works with the page open; with another page on the screen, the command fails and an error goes to the log.

```yaml
action: esphome.<panel>_components_visibility
data:
  page: entitypage01
  ids: ["value01", "value02"]
  visible: false
```

### Open the details of an entity: `entity_details_show`

- `entity` (text): the `entity_id`. The domain picks the page: `alarm_control_panel`, `button`, `climate`, `cover`, `fan`,
  `humidifier` (on the water heater page), `input_boolean`, `input_button`, `light`, `media_player`, `switch` and `water_heater`.
- `back_page` (text): where to go back to: `home` (the home page) or `buttonpage01` to `buttonpage04`. Empty keeps the current target.

```yaml
action: esphome.<panel>_entity_details_show
data:
  entity: light.living_room
  back_page: buttonpage01
```

### State of a details page: `entity_snapshot`

Used by the blueprint: sends, as JSON, the state and attributes of the entities of a details page when it opens and on every change.
The panel draws the page from it. JSON over 8 KB, or for a page that has already closed, is ignored.

- `snapshot` (text): `{"page", "constructor", "compact_unit_display", "settled", "entities": [{"role", "entity_id", "exists", "state", "name", "attributes"}]}`.

### Icon: `icon`

- `page` (text), `id` (text).
- `icon` (text): the icon's code in the panel's font (see the [icon table](icons/cheatsheet.html)), for example `"\uE6E8"`.
- `icon_color` (list of integers): RGB color.
- `visible` (true or false).

```yaml
action: esphome.<panel>_icon
data:
  page: entitypage01
  id: value03_icon
  icon: "\uE6E8"
  icon_color: [255, 201, 77]
  visible: true
```

### Alarm page: `page_alarm`

- `state` (text): the alarm's state (`armed_home`, `disarmed`...).
- `supported_features` (integer): the alarm's features, adding up ARM_HOME = 1, ARM_AWAY = 2, ARM_NIGHT = 4, TRIGGER = 8,
  ARM_CUSTOM_BYPASS = 16 and ARM_VACATION = 32.
- `code_format` (text): `number`, `text` or `none`.
- `code_arm_required` (true or false): whether arming asks for a code.
- `entity` (text): the alarm's `entity_id`.

```yaml
action: esphome.<panel>_page_alarm
data:
  state: disarmed
  supported_features: 31
  code_format: number
  code_arm_required: true
  entity: alarm_control_panel.home
```

### Play a sound: `rtttl_play`

- `tone` (text): RTTTL tune, starting with the name and a colon. Examples: [RTTTL in ESPHome](https://esphome.io/components/rtttl/#common-beeps).

```yaml
action: esphome.<panel>_rtttl_play
data:
  tone: "two short:d=4,o=5,b=100:16e6,16e6"
```

### Upload a TFT: `upload_tft`

> [!IMPORTANT]
> Not registered by default. To turn it on, use `include_action_upload_tft: true`.

- `url` (text): address of the `.tft`. `default` uses the default address (see [Add-on: TFT upload](addon_upload_tft.md#how-it-works)).

```yaml
action: esphome.<panel>_upload_tft
data:
  url: "http://192.168.1.10:8123/local/nspanel/nspanel_portrait.tft"
```

### Wake up: `wake_up`

> [!IMPORTANT]
> Not registered by default. To turn it on, use `include_action_wake_up: true`.

- `reset_timer` (true or false): restarts the countdown of the idle time and of the dimmed brightness.

With the screen on, it only restarts the countdown (if `reset_timer` is true). Called on each detection of a presence sensor,
it keeps the screen on while there is motion. For binary sensors, the blueprint's [Wake-up sensors](blueprint.md#screensaver)
option does this without an automation.

```yaml
action: esphome.<panel>_wake_up
data:
  reset_timer: true
```

## Screen components

### Summary (`entitypage01`)

| Component | What it is |
| --- | --- |
| `relogio` | Clock (copied from `boot.time`). |
| `config` | Gear button in the top right corner: opens the display settings (`settings`). |
| `value01` to `value08` | Value of each card. Cards 1 and 2 are written by the firmware. |
| `value01_icon` to `value08_icon` | Icon of each card. |
| `value01_label` to `value08_label` | Name of each card. |
| `card01` to `card08` | Touch areas. They send the `button_click` event (`entitypage01`, `cardNN`) when the card does not open the details. |
| `destaque` | Variable with the highlight of the 8 cards: 2 bits per card (0 normal, 1 active, 2 alert), card 1 in the lowest bits. |

### Screensaver (`screensaver`)

The TFT draws the block (clock, date, temperature and sensors) and moves it every minute, vertically only (9 positions). The
texts are in global variables of the page, which can be written from any page; after changing a text, set
`screensaver.redraw.val=1`.

| Component | What it is |
| --- | --- |
| `temp` | Indoor temperature, the same as card 1 of the summary. Empty: the line does not show. |
| `n1` to `n4` | Name of each sensor line (from the blueprint). |
| `v1` to `v4` | State of each line, written by the firmware from the `ss1` to `ss4` subscriptions. A line with empty name and state does not show. |
| `redraw` | Request to redraw the block. |

### Button pages (`buttonpage01` to `buttonpage04`)

The buttons `button01` to `button08` of each page are drawn by the firmware from `buttons_setup` and the subscriptions.
Each card has the icon (`buttonNNicon`), the state (`buttonNNbri`), the name (`buttonNNtext`, line 1) and the area
(`buttonNNarea`, line 2).
See [API subscriptions](api_subscribe.md#button-pages).
