# Blueprint

**English** · [Português](pt-BR/blueprint.md)

The **NSPanel Essential Configuration** blueprint is the Home Assistant automation that configures the panel:
what each button does, what the summary shows, the hardware buttons, the weather and the climate.
How to install it is in [Installation](install.md#1-install-the-integration), and how to create the automation, in
[Create the automation](install.md#6-create-the-automation).

This guide follows the order of the blueprint's sections and uses the option names as they appear there.

To keep the list short, the options of a button (icon, name, colors...) only show up after its entity is chosen.
Clearing the entity hides the options again, and hidden options have no effect.

The blueprint accepts any MDI icon from Home Assistant, but the screen only has the ones in the
[icon table](icons/cheatsheet.html).

> [!IMPORTANT]
> Use one automation per panel. Never choose the same panel in two automations.

## NSPanel device (required)

The panel this automation configures. The list shows the NSPanel Essential ESPHome devices
(and also the NSPanel Easy ones, for those migrating).

## Localization

- **Language:** the language of the screen and of the blueprint's notifications: **Home Assistant language** (the default),
  English or Portuguese (see [Language](localization.md)). It is saved on the panel; changing it takes the panel back to its
  home page.
- **Date Format** and **Time Format:** how the date and time show on the summary and on the forecast pages.
- **Temperature Unit:** °C or °F, for everything the panel shows (see [Language](localization.md#temperature-unit)).
- **System settings - Decimal Separator:** the decimal separator of numbers.
- **Compact unit display:** removes the space between the number and its unit.

## Weather and temperature

### Weather entity from HA

The weather entity used by **card 2 of the summary** (condition and temperature) and by the forecast pages.
Most integrations work; values the integration does not provide are left out.

Forecast values show as whole numbers, except where that would hide the change from one day to the next:
pressure in inHg and rain in inches have 2 decimals; pressure in kPa and rain in mm, 1.

### Weather pages - Show maximum temperature first

The forecast pages show `<min> / <max>`. Turn it on to show `<max> / <min>`.

### Summary, card 1 - Indoor temperature

A temperature sensor or a `climate` entity (its current temperature is used) for card 1 of the summary.
Leave it empty to use the panel's own sensor. The card also goes back to the panel's sensor when the entity
has no value or Home Assistant goes down.

### Summary, card 2 - Outdoor temperature

An outdoor temperature sensor for card 2. Empty, the card uses the temperature of the weather entity.

### NSPanel Temperature Sensor - Calibration Reference

The panel's sensor reads higher than the real temperature, because the panel itself warms up.
Choose a temperature sensor (or a `climate`) in the same room, near the panel but not right above it,
and the panel calibrates its own sensor against it automatically.

The panel keeps using its own sensor for everything, so it keeps working without Home Assistant. The reference only adjusts the
**Temperature Correction** entity:

- Calibration starts 30 minutes after boot, when the panel's warm-up settles.
- Once a minute, the correction moves slowly towards the difference between the reference and the uncorrected reading.
- The correction only changes in whole steps (0.1 °C or 1 °F) and is kept across restarts.
  It only changes when the calibrated value drifts ¾ of a step away (`temp_calibration_hysteresis`).

Calibration pauses and keeps the current correction when the reference is `unavailable`, `unknown` or not a number;
when Home Assistant has been away for more than `api_stale_grace_period` (30 s by default); when the reference
has not changed for 2 hours (`temp_calibration_max_age`); or when the difference is over 10 °C (18 °F), which usually
means a different unit.

> [!NOTE]
> The reference must be in the unit chosen in **Temperature Unit**. With a reference chosen, manual changes to the
> Temperature Correction are overwritten. Choosing or changing the reference restarts the panel once, like any
> [API subscription](api_subscribe.md). The timings can be changed with [substitutions](substitutions.md#advanced).

## Climate entity

- **Main climate Entity:** the main climate entity. Tapping card 1 of the summary opens its page.

## Climate page, Water heater page and Humidifier page

Custom buttons (entity, icon, color and long-press action) and values (sensors) shown on these details pages.

**Climate page - Modes shown:** the modes that show in the row of the climate page, among the ones the device has (empty:
all). It applies to every device opened on this panel. The cards resize to fill the whole width.

A climate entity with up to five presets shows the presets as buttons, next to the modes.
With more presets, the page has a button that opens the list. With fan modes, the fan button shows too.

> [!NOTE]
> The panel follows the entities of the custom buttons through [subscriptions](api_subscribe.md); changing these entities
> restarts the panel once.

## Hardware buttons

The two hardware buttons below the screen.

- **Visibility Pages:** the pages where the buttons' state bars show. Default: the button pages.
- **Labels Pages:** the pages where the labels show. Any page in the list can be chosen (button pages,
  summary, screensaver, forecast, details...).
- **Bar color when `On` / `Off`** and **Always Show Bar:** the bar colors and whether the bar also shows when off.
- **Activate relay N local fallback:** without Wi-Fi or Home Assistant, the button turns the relay on and off directly.
- **Relay N - Entity override:** when the button's entity is the panel's own relay, a press acts on the relay right away,
  even without Home Assistant. The blueprint recognizes the relay by an ID ending in `_relay_1`/`_relay_2`; use this option
  only if you renamed the relay or use an entity created from it (for example a light made with **Show as**).
- **Left/Right hardware button - Entity:** the entity the button turns on and off. Old groups (`group.*`) work.
- **Custom action** and **double click action:** your own actions on a press and a double press (the double press needs the
  `hw_button_left_double_click`/`hw_button_right_double_click` substitution, see
  [Customization](customization.md#double-press-on-the-hardware-buttons)).
- **Label type / Label text / Label icon:** the label above the button, as text (up to 10 characters) or an icon.
  Without Home Assistant, the label is dimmed, unless the button controls the relay locally.
- **Hold assignment** and **custom hold action:** what a long press does.
- **State Indicator Entity:** another entity for the bar and the icon to show the state of.
- **Text color:** the label color. For the label to follow the bar color, turn on
  **Hardware Buttons - Labels follow the bar color**.

## Button pages

**Button page 01 to 04:** 8 buttons per page, numbered from left to right and from top to bottom:

| | Page 1 | Page 2 | Page 3 | Page 4 |
| :--: | :--: | :--: | :--: | :--: |
| Row 1 | 1 · 2 | 9 · 10 | 17 · 18 | 25 · 26 |
| Row 2 | 3 · 4 | 11 · 12 | 19 · 20 | 27 · 28 |
| Row 3 | 5 · 6 | 13 · 14 | 21 · 22 | 29 · 30 |
| Row 4 | 7 · 8 | 15 · 16 | 23 · 24 | 31 · 32 |

For each button:

- **Entity:** the entity. A page with no entity at all is skipped when navigating.
- **Name (line 1):** the first line of the card. Empty uses the entity's name without the area name
  ("Main Bathroom Main Light" becomes "Main Light").
- **Area (line 2):** the second line of the card. Empty uses the area of the entity (or of its device).
- **Icon:** the icon (empty uses the entity's).
- **Icon color:** the icon color with the entity on. An "on" card gets a cyan border; the name (white) and the state
  (`#B8C4D8`) have fixed colors.
- **Require confirmation:** asks for confirmation before acting.
- **Custom action:** your own action instead of the default behavior.
- **State Indicator Entity** and **State Value:** another entity (and its value) that decides whether the card is on.

How a tap and a long press behave is in [Interface](interface.md#button-pages).

## Summary (cards 3 to 8)

The **Summary (cards 3 to 8)** section (formerly Entities page 01) configures the summary. Cards 1 and 2 are fixed (see
[Weather and temperature](#weather-and-temperature)); rows 3 to 8 are cards 3 to 8.

For each row 3 to 8:

- **Entity, Name and Icon:** the card's entity, name and icon.
- **Summary, card N - Highlight:**
  - *Active* (default): cyan border while the entity is on, open, playing, in use or above zero.
  - *Alert*: amber border and value in the same conditions. Good for open windows, leaks, alarms.
  - *Never highlight.*
- **Summary, card N - Tap opens details:** on (default), a tap opens the entity's details page right on the panel.
  Off, a tap runs the **Tap action**.
- **Summary, card N - Tap action:** your own action (turn on a scene, open a gate...), used with
  **Tap opens details** off. Card 1 has the same option in
  [Weather and temperature](#weather-and-temperature): it runs when there is no main climate entity.

> [!NOTE]
> The highlight and the tap are handled by the panel itself, which follows the entities through [subscriptions](api_subscribe.md).
> Changing a card's entity, highlight or tap restarts the panel once.

## Screensaver

- **Clock color** and **Background color:** the colors of the clock, date, temperature and states, and of the screensaver's
  background. The sensor names are in a darker shade; the font sizes are fixed.
- **Screensaver, line 1 to 4 - Sensor and Name:** up to 4 entities shown below the clock, with the name on the left
  and the state on the right. Numbers carry the entity's unit; doors, windows, presence, locks and other common states
  show in the panel's language. With no name, the entity's name is used. Changing the entities restarts the panel.
- The indoor temperature is the same as card 1 of the summary ([Summary, card 1 - Indoor temperature](#summary-card-1---indoor-temperature)).
- **Wake-up sensors:** binary sensors (presence, door...) that wake the panel up when they turn `On`.
  The panel stays lit while any of them is `On`. Without Home Assistant, the sensors are ignored.

## Media player

The refresh interval of the media page and the delay after each command.

## Entity details pages

Fine-tuning of the details pages: wait time between updates, fallback refresh interval,
maximum number of updates and sync timeout. The defaults suit almost everyone.

## Versioning

The panel and the blueprint check each other's versions on every boot.

- **Version check - Ignore older ESPHome firmware:** by default, the blueprint stops when the firmware is older than the
  minimum it requires. Turn it on to keep going while you update the firmware (new features only work afterwards).
  When the firmware removed actions the blueprint uses, it stops anyway and asks for a blueprint update.
- **Custom actions:** your own actions when the firmware, the `.tft` or the blueprint are outdated.
  The variables `blueprint_version`, `min_esphome_version_string`, `api_version`, `nspanel_name` and `nspanel_deviceid`
  can be used. For long tasks, call a script with `script.turn_on`.

Release tags have the format `v<version>` (for example `v2026.12.1`).

## Advanced settings

- **Unavailable entities - Button appearance:** how a button whose entity is unavailable looks.
- **Buttons - Tap behavior:** *Toggle* (a tap turns on and off; a long press opens the details) or
  *Open details when adjustable* (a tap opens the details of lights with brightness, covers with position and fans with speed).
- **Values - Hide when zero:** hides numeric values that round to 0.
- **Icon fallback color** on and off: the colors used when the entity has none.
- **Command Delay** and **Command Delay During Boot:** the delay between commands. Increase it if some pages load halfway on weak Wi-Fi.
