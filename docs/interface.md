# Interface

**English** · [Português](pt-BR/interface.md)

How the NSPanel Essential screen is organized and how to move around it.
The look follows the Guition panel: black background `#000000`, cards `#16233D` with a `#2A3A5C` border and, when on,
a `#1B2D4D` background with a cyan `#3BC9F5` border and an amber `#FFC94D` icon.

The texts of the screen are in English or Portuguese, as chosen in the blueprint (see [Language](localization.md)).

The pictures on this page come from a simulation of the screen with sample data.

## Page map

```text
                    pull down
  Button pages ────────────────────────▶ Summary ──tap card 2──▶ Weather forecast
  (1 ◀─▶ 2 ◀─▶ 3 ◀─▶ 4)  ◀─────────────          ◀── X or push up ──
                       push up
        │ long press (or tap, depending on the entity)
        ▼
  Details pages (light, climate, cover, media, fan...)
```

## Button pages

| Button page | Button alone in its row |
| :-: | :-: |
| ![Button page](pics/screens/en/buttons.png) | ![Button alone in its row](pics/screens/en/buttons_wide.png) |

There are up to 4 pages (`buttonpage01` to `buttonpage04`), each with a 2×4 grid of cards (8 buttons).
A button alone in its row (the other one without an entity) takes the whole row.
A page with no button configured in the blueprint is skipped.

Each card shows the icon at the top, the state right below it and, at the bottom, two lines: the entity's name and its area.
Both lines can be changed in the blueprint (see [Button pages](blueprint.md#button-pages)).
When on, the card gets a cyan border and an amber icon. The dots at the bottom show the current page.

- **Tap** a button to turn the entity on or off. Entities that do not turn on and off (climate, media...)
  open their details page. With **Buttons - Tap behavior** set to *Open details when adjustable*, lights with brightness,
  covers with position and fans with speed also open the details on a tap.
- **Long press** opens the entity's details page.
- **Swipe left** goes to the next button page; **right**, to the previous one.
  On the first page, swiping right goes to the last active page.
- **Pull down from the top** opens the summary.

A swipe never triggers the button where the finger started.

The home page is the one chosen in the panel's **Wake-up page** entity, in Home Assistant (`buttonpage01` by default): the panel
goes back to it after the idle timeout and when it wakes up. With `climate`, the panel wakes up on the air conditioner page and
the home page is `buttonpage01`.

## Summary

| Summary |
| :-: |
| ![Summary](pics/screens/en/summary.png) |

The summary (`entitypage01`) shows the clock at the top and, in the top right corner, the gear button that opens the
display settings. Below it there are 8 cards in a 2×4 grid. In cards 3 to 8, a card alone in its row (the other one without
an entity) takes the whole row.

| Card | Shows | Tap |
| :-: | :- | :- |
| 1 | Indoor temperature ("Indoor") | Opens the main climate entity, if there is one |
| 2 | Current weather: icon, condition and outdoor temperature | Opens the weather forecast |
| 3 to 8 | The entities of the blueprint's "Summary (cards 3 to 8)" section | Opens the entity's details or runs an action of yours |

**Card 1.** Uses the entity in "Summary, card 1 - Indoor temperature" (a sensor or a `climate`). Without it,
without a value or without a connection to Home Assistant, it shows the panel's own temperature sensor.

**Card 2.** The condition comes from the weather entity ("Weather entity from HA") and shows in the panel's language
(Sunny, Cloudy, Rainy...). The temperature comes from "Summary, card 2 - Outdoor temperature" or,
without it, from the weather entity itself.

**Cards 3 to 8.** Show the icon, value and name of each entity. A long value uses smaller letters to fit the card. Each card can have a **highlight**:

- **Active** (cyan border): the entity is on, open, playing, in use or above zero.
- **Alert** (amber `#FFB020` border and value): in the same conditions, for cards set as alert
  (for example an open window or a leak sensor).

The panel follows these entities on its own, without depending on the automation.
See [Blueprint](blueprint.md#summary-cards-3-to-8) to configure them.

Gestures on the summary:

- **Push up** goes back to the page you came from.
- **Swipe sideways** goes back to the home page.

## Weather forecast

| Forecast |
| :-: |
| ![Forecast](pics/screens/en/weather.png) |

There are 5 pages (`weather01` to `weather05`), one per day, from the blueprint's weather entity.
The **X** and **push up** go back to the summary. They follow the panel's colors (background and texts) but keep the
original layout.

## Details pages

They open with a long press on a button, a tap on a summary card or the `entity_details_show` action.
There are pages for light, air conditioner and thermostat, cover, fan, media, vacuum, water heater,
alarm, timer, selection (`select`/`input_select`), button and switch.
They all follow the Guition panel: a header with icon, name and **X**, and the controls in cards.

- **Colors:** black background `#000000`, main text `#E6ECF5`, secondary `#B8C4D8`, navigation (X) `#8E9BB3`.
- **Cards:** `#16233D` with a `#2A3A5C` border; on or chosen, `#1B2D4D` with a cyan `#3BC9F5` border and, on most
  pages, the amber `#FFC94D` icon.
- **Bars (sliders):** track `#2A3A5C` and cream fill `#F5E6C8`.
- **Lists and keypad:** selection, confirmation and the numeric keypad use the same colors.

### Light

| With color | Without color |
| :-: | :-: |
| ![With color](pics/screens/en/light_color.png) | ![Without color](pics/screens/en/light_white.png) |

Like the light details of the Guition panel, everything is on one screen, depending on what the light has:

- **Header:** the light's icon and name, the on/off button (amber when on) and the X. With effects, the effects
  button takes the place of the icon and the current effect shows on the color card.
- **Color:** a vertical color slider instead of the Guition color wheel, which does not fit the narrow NSPanel
  screen. It picks the hue at full saturation; the "Color" title takes the chosen color. To go back to white, use
  the temperatures below.
- **Brightness:** a vertical slider (1% to 100%), to the right of the color card; on a light without color, in the center.
  With the light off, the value shows "--".
- **Temperature presets:** at the bottom, 6 dots (2200, 2700, 3000, 4000, 5000 and 6500 K, within the light's range).
  The one closest to the current temperature (within 250 K) gets the cyan border. On a light with a white mode and
  no temperature, the bottom only has the white button.
- **On/off only:** a large on/off button in the center.

### Cover

| Position | With tilt |
| :-: | :-: |
| ![Position](pics/screens/en/cover.png) | ![With tilt](pics/screens/en/cover_tilt.png) |

Like the cover page of the Guition panel:

- **Header:** icon and name; below the name, the battery (when the cover has one).
- **Open, Stop and Close:** three buttons on the left.
- **Position:** a card on the right with the value and a vertical slider (0% closed, 100% open).
- **Preset positions:** at the bottom, 0%, 25%, 50%, 75% and 100%; the one equal to the current position gets the cyan
  border.
- **With tilt:** the position and tilt cards side by side, and Open, Stop and Close at the bottom
  (without the preset positions).

### Air conditioner and thermostat

| Single target | Range (heat and cool) |
| :-: | :-: |
| ![Single target](pics/screens/en/climate.png) | ![Range (heat and cool)](pics/screens/en/climate_range.png) |

Like the climate page of the Guition panel, adapted to the portrait screen:

- **Header:** the mode's icon, the name and, below it, the room temperature.
- **Temperature:** a card with **−**, the large target temperature and **+**. With a range (heat and cool), the two
  temperatures one above the other: tap the one you want to adjust (it gets highlighted) and use − and +. Below, the
  blueprint's extra values (humidity, for example).
- **Modes:** a row of icon-only cards; the current mode gets the cyan border and the icon in the mode's color. Only the
  modes the device has (and that are in "Climate page - Modes shown", in the blueprint) show, and the cards fill the whole
  width, with no gaps. The lower row (preset, fan, swing and the 2 blueprint buttons) does the same: only the buttons the
  device has, across the whole width.
  When they fit, the presets (eco, comfort...) go in the same row, on the right.
- **Extras:** preset and fan mode (they open the list to choose), swing and the 2 configurable blueprint buttons, when
  configured. With only two swing modes (off and vertical, for example), a tap switches between them; with more, it opens
  the list. Swing on gets the cyan border.

### Water heater and humidifier

They use the climate page, with a single target (temperature or humidity) and the current value below the name. The modes are
in the row of cards and the on/off button below it.

### Fan

| Fan |
| :-: |
| ![Fan](pics/screens/en/fan.png) |

- **On the left:** on/off, oscillation and mode (a tap opens the list). Only the ones the fan has show.
- **Speed:** a card on the right with a vertical slider and, at the bottom, 0%, 25%, 50%, 75% and 100%. The fan goes to
  the closest speed it has.
- **Up to 3 speeds, or modes only (up to 5):** a column of buttons instead of the slider.

### Media

| Media |
| :-: |
| ![Media](pics/screens/en/media.png) |

Like the media page of the Guition panel:

- **Header:** icon, name, state (Playing, Paused...) and the on/off button.
- **Music:** title, artist, progress and the previous, play/pause, next and stop buttons. What is not available is dimmed
  and does not respond to touch.
- **Volume:** mute, slider and the volume down and up buttons. On devices that only step the volume up and down (most
  TVs), only the two buttons remain.

### Vacuum and lawn mower

| Vacuum |
| :-: |
| ![Vacuum](pics/screens/en/vacuum.png) |

State and picture in a large card, the battery below the name and the Start/Pause, Stop and Dock buttons (hidden when it is
already docked).

### Timer

| Timer |
| :-: |
| ![Timer](pics/screens/en/timer.png) |

The countdown and the duration in a large card; below, Start/Pause/Resume and, while running or paused, Cancel and
Finish.

### Alarm

| Alarm |
| :-: |
| ![Alarm](pics/screens/en/alarm.png) |

The state in a card at the top and the modes in two rows of cards; the current one has the cyan border. Only the modes the
alarm has show. If it asks for a numeric code, a tap opens the keypad.

### Switch and button

| Switch |
| :-: |
| ![Switch](pics/screens/en/switch.png) |

A tall card in the center, with the icon and the state. Tapping the card turns it on and off, or presses the button.

## Hardware buttons

The two buttons below the screen control the relays or the entities chosen in the blueprint.
The colored bar above each button shows its state, and the label (text or icon) shows on the pages chosen in
"Hardware Buttons - Labels Pages". For the text to follow the bar color, turn on
"Hardware Buttons - Labels follow the bar color".

## Other pages

| Screensaver | Settings |
| :-: | :-: |
| ![Screensaver](pics/screens/en/screensaver.png) | ![Settings](pics/screens/en/settings.png) |

- **Screensaver:** comes on after the idle time set in the panel's brightness entities and shows the clock, the
  date, the indoor temperature (the same as card 1 of the summary) and up to 4 sensors chosen in the blueprint, with name and
  state. The sensor lines take the whole width, and the block moves down a little every minute (and back to the top after
  9 positions), so it does not mark the screen. Without Home Assistant, the states show as `--` and the temperature becomes
  the panel sensor's. A touch wakes it up. See also [Screensaver](blueprint.md#screensaver).
- **Settings** (brightness and timings): opened by the gear in the top right corner of the summary; the back button
  returns to the summary. The same settings are in the panel's entities in Home Assistant.
- **Startup:** shown while the firmware and the blueprint are not connected. See [Startup issues](error_initializing.md).
