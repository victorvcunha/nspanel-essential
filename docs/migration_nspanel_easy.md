# Moving from NSPanel Easy

**English** · [Português](pt-BR/migration_nspanel_easy.md)

This guide replaces [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy) with NSPanel Essential on a panel,
without opening it: everything is done over the network (OTA) and in Home Assistant.

NSPanel Essential was born from NSPanel Easy **v2026.12.0**. The firmware, the `.tft` and the blueprint keep the same structure,
so the device in Home Assistant, the entities and the actions (`esphome.<panel>_...`) keep the same names.
What gets a new name is the blueprint file (`nspanel_essential_blueprint.yaml`), the panel's event (`esphome.nspanel_easy` became
`esphome.nspanel_essential`, and `nspanel_easy_page_refresh_request` became `nspanel_essential_page_refresh_request`) and the
firmware component (`nspanel_easy` became `nspanel_essential`).

The blueprint is installed by the NSPanel Essential **integration**, from [HACS](https://hacs.xyz/), which also keeps it up to
date. NSPanel Easy did not have it: it is the only new piece in Home Assistant.

## Before you start

- The panel must be an **NSPanel US mounted in portrait**. The EU model and the US in landscape are not supported.
- Update NSPanel Easy to **v2026.12.0** first, if it is on an older version. From there the move is direct.
- To install the integration, Home Assistant needs [HACS](https://hacs.xyz/). Without it, the blueprint can be imported by hand.
- Keep a copy of the panel's YAML in ESPHome and of the blueprint automation (in the automation editor, **Edit in YAML**).
- Firmware, `.tft` and blueprint must move to NSPanel Essential together: the new `.tft` depends on the new firmware.
  During the move the panel may show the startup screen or the "outdated version" page for a few minutes; that is expected.

## What changes

**Look.** A dark theme in the style of the Guition panel: black background, navy cards with a border and a cyan highlight
when on. The light theme no longer exists.

**Language.** English and Portuguese only, chosen in the blueprint (**Language**, in Localization; by default, the Home
Assistant language) and kept on the panel. The `language` substitution is gone (see [Language](localization.md)).

**Pages.** These stay:

- The 4 **button pages**, now a 2×4 grid of cards (8 per page), with no title and no chips. Each card has two
  lines: the entity's name and its area.
- The **summary** (formerly Entities page 01): clock, gear button (opens the settings) and 8 cards.
  Cards 1 and 2 are fixed (indoor temperature and weather); cards 3 to 8 show entities 03 to 08 of Entities page 01.
- The details pages (light, air conditioner, cover, media, fan etc.), the weather forecast, the alarm,
  the settings and the screensaver (now with clock, date and sensors).

See [Interface](interface.md) for the gestures.

**Removed:**

<!-- markdownlint-disable MD013 -->
| NSPanel Easy feature | In NSPanel Essential |
| :- | :- |
| Home page (and simple Home) | Does not exist. The home page is the one in the **Wake-up page** entity (`buttonpage01` by default). |
| Chips | Do not exist. |
| Home values and graphs | Use the summary cards. |
| Home custom buttons | Use the button pages. |
| Entities pages 02 to 04 | Do not exist. Only Entities page 01, which became the summary. |
| Utilities page | Does not exist. |
| Notification page (`notification_show`, `notification_clear`) | Does not exist. Use Home Assistant notifications. |
| `cover` add-on | Does not exist. Control covers through Home Assistant, with a button on a button page. |
| `climate_heat`, `climate_cool`, `climate_dual`, `climate_backup` add-ons and the PID thermostats (`climate_pid_single`, `climate_pid_dual`) | Do not exist. Use a Home Assistant thermostat (like the [Generic Thermostat](howto.md#home-assistant-thermostat-with-the-relays)). |
| QR code page (`qrcode` action) | Does not exist. |
| The device's **Display Model** select | Does not exist: the model is always the NSPanel US in portrait. |
| Font and icon sizes in the blueprint | Fixed in the code. |
| The other languages (`language` substitution) | English or Portuguese, in the blueprint. |
| EU, US landscape and Blank models | Not supported. |
<!-- markdownlint-enable MD013 -->

## 1. Firmware (ESPHome)

Open the panel's YAML in the ESPHome Device Builder and change the remote package:

```yaml
packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential  # Was https://github.com/edwardtfn/NSPanel-Easy
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
```

Also check:

- **Removed add-ons:** delete from the `files:` lists the files `nspanel_esphome_addon_climate_heat.yaml`,
  `..._climate_cool.yaml`, `..._climate_dual.yaml`, `esphome/nspanel_esphome_addon_climate_backup.yaml` and
  `esphome/nspanel_esphome_addon_cover.yaml`, and also the PID thermostats
  (`nspanel_esphome_addon_climate_pid_single.yaml` and `..._pid_dual.yaml`). Those who used the relay thermostat can move
  to a Home Assistant thermostat, like the Generic Thermostat.
- **Removed substitutions:** delete, if you have them, `home_page_simple`, `chips_page_alarm`, `chips_page_buttons`,
  `chips_page_screensaver`, `climate_chip_visibility_default`, `pid_boost_chip`, `wifi_icon_colors`, `cover_device_class`,
  `backup_heater_relay`, `backup_cooler_relay`, `climate_backup_delay`, `graph_draw_batch_delay`,
  `graph_draw_queue_timeout`, `graph_refresh_interval`, `interlock_wait_time`, `qrcode_icon_color_initial_value`,
  `qrcode_background_color`, `qrcode_foreground_color`, `qrcode_border_size`, `qrcode_restore_value`, `qrcode_initial_value`,
  `qrcode_title_initial_value`, `button_back_font`, `tone_notification` and `language` (the language is now chosen in the
  blueprint). They do not break the build, but no longer do anything.
  The same goes for `require_disarm_before_rearm`, `temp_units` and `buttons_bar_text_follow_color` (the last two are now
  options of the blueprint).
- **`name` substitution:** replace it with `device_name`. If the YAML only has `name`, the panel is compiled as `nspanel` and
  shows up in Home Assistant as another device.
- **Fahrenheit:** the **Temperature Correction** entity is now in °C. Set it again if you had adjusted it.
- **Customizations** that used the Home page, the chips, the notification page or Entities pages 02 to 04 must go
  (for example `home_vis_set`, `home_value_redraw`, `is_home_page`): those scripts no longer exist and the build fails.
- **C++ customizations** (lambdas) that used the `nspanel_easy::` namespace or the `NSPANEL_EASY_...` flags now
  use `nspanel_essential::` and `NSPANEL_ESSENTIAL_...`.
- **Your automations** that listened to the `esphome.nspanel_easy` event (or excluded it from the recorder) now use
  `esphome.nspanel_essential`.
- **Custom `.tft`:** if you used `nextion_update_url` to serve your own `.tft`, delete the line (the firmware
  then downloads `nspanel_portrait.tft` from this repository's release) or point it to the NSPanel Essential `.tft`.
  An NSPanel Easy `.tft` does not work with this firmware.

Then:

1. In the panel's three-dot menu, choose **Clean Build Files** (to download the new package).
2. Click **Install** > **Wirelessly**.

The panel restarts with the new firmware and, about a minute later, downloads and writes the new `.tft` on its own
(10 to 20 minutes, with a progress bar). Do not power it off during the upload.
If it does not start, press **Update TFT display** on the device page in Home Assistant.
Problems: [TFT upload issues](tft_upload.md).

> [!NOTE]
> On the device page in Home Assistant, the model changes from `NSPanel-Easy` to `nspanel-essential` and the manufacturer
> to `victorvcunha`. It is the same device: the entities and the history stay.

## 2. Blueprint

The NSPanel Essential blueprint is a new file in Home Assistant, next to the old one. The integration installs it.

1. Install the integration:

   <!-- markdownlint-disable MD013 -->
   [![Open the repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=victorvcunha&repository=nspanel-essential&category=integration)
   <!-- markdownlint-enable MD013 -->

   Or, in HACS, open the three-dot menu, choose **Custom repositories**, paste `https://github.com/victorvcunha/nspanel-essential`,
   choose the type **Integration**, click **Add**, then search for **NSPanel Essential** and click **Download**.
2. Restart Home Assistant and, in **Settings** > **Devices & services** > **Add integration**, pick **NSPanel Essential**.
   A notification says it was installed. The blueprint shows as **NSPanel Essential Configuration** and lives in
   `blueprints/automation/victorvcunha/nspanel_essential_blueprint.yaml`.
3. Open the panel's automation, click **⋮** > **Edit in YAML** and change the blueprint path:

   ```yaml
   use_blueprint:
     path: victorvcunha/nspanel_essential_blueprint.yaml  # Was edwardtfn/nspanel_easy_blueprint.yaml
     input:
       # ... your settings stay here
   ```

4. Save and go back to the visual editor to review the settings (see below). **Language**, in Localization, follows the
   Home Assistant language by default; choose English or Portuguese there to fix it.
5. Repeat steps 3 and 4 for each panel. When no automation uses the old blueprint anymore, delete it in
   **Settings** > **Automations & scenes** > **Blueprints**.

**Without HACS:** import the blueprint by hand instead of steps 1 and 2 (it goes to the same path) and update it with
**Re-import blueprint** on each version:

<!-- markdownlint-disable MD013 -->
[![Import the blueprint into Home Assistant.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fvictorvcunha%2Fnspanel-essential%2Frefs%2Ftags%2Flatest%2Fnspanel_essential_blueprint.yaml)
<!-- markdownlint-enable MD013 -->

The settings that still exist keep their value: button pages, hardware buttons, relays, weather,
climate, screensaver, versions and advanced settings.

### Settings that changed

<!-- markdownlint-disable MD013 -->
| Before (NSPanel Easy) | Now (NSPanel Essential) |
| :- | :- |
| Home page - Indoor Temperature Sensor | **Summary, card 1 - Indoor temperature** (same value). Without it, the card shows the panel's own sensor. |
| Home page - Outdoor Temperature Sensor | **Summary, card 2 - Outdoor temperature** (same value). Without it, the weather entity's temperature is used. |
| Entities page 01, entities 01 and 02 | Removed: cards 1 and 2 of the summary are fixed. Move what was in them to entities 03 to 08. |
| Entities page 01, entities 03 to 08 | Kept: they are cards 3 to 8 of the summary. They gained **Highlight**, **Tap opens details** and **Tap action**. |
| Localization (firmware language) | **Language**, in Localization: Home Assistant language, English or Portuguese. |
| Button page, Button N - Label | **Name (line 1)**, the first line of the card. Empty uses the entity's name without the area. **Area (line 2)** was added. |
| Home page (values, buttons, relays, colors), Chips, Utilities, Notifications, Entities pages 02 to 04, QR code, page titles, font and icon sizes, `sun_zone` | Removed. |
<!-- markdownlint-enable MD013 -->

The removed inputs stay stored in the automation's YAML, with no effect.
To clean them up, delete them in **Edit in YAML**.

> [!NOTE]
> Changing the entities of the summary cards (highlight and tap) restarts the panel once: the entity subscriptions
> only apply from the next boot. See [API subscriptions](api_subscribe.md).

For a tap on a summary card to run an action of yours (instead of opening the entity's details), turn off the card's
**Tap opens details** and choose the **Tap action**. See [Blueprint](blueprint.md#summary-cards-3-to-8).

## 3. Check

- The screen shows the button page with the new look.
- Pulling down from the top opens the summary, with the clock, the settings gear and the cards.
- On the device page in Home Assistant, **Version - Firmware**, **Version - TFT** and **Version - Blueprint**
  show the same version.

From then on, updates come through HACS (the blueprint) and the ESPHome Device Builder (the firmware): see
[Update NSPanel Essential](howto.md#update-nspanel-essential).

If the panel stays on the startup screen, see [Startup issues](error_initializing.md).

## Going back to NSPanel Easy

Do it the other way around: point the package back to `https://github.com/edwardtfn/NSPanel-Easy`, delete
`nextion_update_url` if you added one, run **Clean Build Files** and **Install**, and change the automation's `path:` to
`edwardtfn/nspanel_easy_blueprint.yaml`. The NSPanel Easy firmware writes its own `.tft` on its own.
If no panel uses NSPanel Essential anymore, also remove the integration (in **Settings** > **Devices & services**, then in HACS).
The settings removed from the blueprint (Home, chips etc.) must be filled in again.
