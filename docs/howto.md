# How-to

**English** · [Português](pt-BR/howto.md)

Recipes for everyday use of NSPanel Essential.

- [Update NSPanel Essential](#update-nspanel-essential)
- [Use another version](#use-another-version)
- [Open a page](#open-a-page)
- [Wake the panel up](#wake-the-panel-up)
- [Play a sound (RTTTL)](#play-a-sound-rtttl)
- [Start automations from a button](#start-automations-from-a-button)
- [Home Assistant thermostat with the relays](#home-assistant-thermostat-with-the-relays)
- [Change the Wi-Fi password](#change-the-wi-fi-password)
- [Keep the panel's events out of the recorder](#keep-the-panels-events-out-of-the-recorder)
- [Report a problem](#report-a-problem)

In the examples, `<panel>` is the device name in ESPHome (for example `nspanel_living_room`).

## Update NSPanel Essential

There are three steps, always in this order:

1. [Update the firmware](#update-the-firmware).
2. [Update the TFT](#update-the-tft) (usually automatic).
3. [Update the blueprint](#update-the-blueprint).

With `ref: latest` in the YAML (the default), each step installs the latest release. There is no need to change the YAML.

> [!TIP]
> If the blueprint is updated first, nothing breaks: it pauses the panel and creates a notification until the firmware is
> updated. The notification goes away on its own when everything is on the same version.

### Update the firmware

1. In the ESPHome Device Builder, open the panel's three-dot menu and choose **Clean Build Files**,
   so the new package is downloaded.
   ![Clean Build Files](pics/esphome_dashboard_clean_build_files.png)
2. Click **Install** > **Wirelessly**.

The firmware is compiled and installed; the panel restarts at the end.

### Update the TFT

Usually there is nothing to do: about a minute after restarting with the new firmware, the panel notices that the
screen needs another `.tft` and writes it on its own (10 to 20 minutes). Do not power off the panel during the upload.

If it does not start (for example with `upload_tft_automatically: false`), go to the device page in Home Assistant
and press **Update TFT display**.

### Update the blueprint

With the integration, HACS shows the new version: update **NSPanel Essential** in HACS and restart Home Assistant.
After the restart, the integration installs the new blueprint, reloads the automations and shows a notification.

Without the integration:

1. In **Settings** > **Automations & scenes** > **Blueprints**, find **NSPanel Essential Configuration**.
2. In the three-dot menu, choose **Re-import blueprint** and confirm.
   ![Re-import blueprint](pics/ha_blueprint_dashboard_reimport.png)

The settings are kept. It is worth opening the automation to see whether new options showed up.

## Use another version

The published versions are in the [releases](https://github.com/victorvcunha/nspanel-essential/releases).
Each release has the `v<version>` tag; the `latest` tag always points to the newest one.

> [!IMPORTANT]
> Firmware, TFT and blueprint must be on the same version.

- **Firmware:** in the YAML, change `ref: latest` to the tag, for example `ref: v2026.12.1`, run **Clean Build Files** and
  install. `ref: main` takes the most recent code, not yet released (at your own risk).
- **TFT:** follows the firmware's version on its own: the firmware downloads the `.tft` of the same tag.
  If it does not write it on its own, press **Update TFT display**.
- **Blueprint:** with the integration, in HACS, open **NSPanel Essential**, choose **Redownload** in the three-dot menu, pick
  the version and restart Home Assistant. Without it, edit the file `/config/blueprints/automation/victorvcunha/nspanel_essential_blueprint.yaml` and paste the
  contents of `nspanel_essential_blueprint.yaml` from the tag you want (on GitHub, open the file at the tag and use
  **Copy raw file**). Then, in **Developer tools** > **YAML**, reload the automations.

## Open a page

To open a page from an automation, send the Nextion `page` command through the `component_text_list` action:

```yaml
action: esphome.<panel>_component_text_list
data:
  page: mem
  id: command
  txt_list:
    - page buttonpage02
```

Pages that open this way: `buttonpage01` to `buttonpage04`, `entitypage01` (summary), `weather01` to `weather05`,
`settings` and `screensaver`.

For the details page of an entity, use `entity_details_show`:

```yaml
action: esphome.<panel>_entity_details_show
data:
  entity: climate.living_room
  back_page: buttonpage01
```

See the [API](api.md) for the details of each action.

## Wake the panel up

The `wake_up` action wakes the panel up from the screensaver and, if `reset_timer` is `true`, restarts the idle countdown.
With the panel already lit, the current page stays.

```yaml
action: esphome.<panel>_wake_up
data:
  reset_timer: true
```

> [!IMPORTANT]
> The `wake_up` action is not registered by default. To turn it on, use the `include_action_wake_up: true` substitution.

For Home Assistant binary sensors (presence, door), the blueprint's [Wake-up sensors](blueprint.md#screensaver) option
does this without an automation and also keeps the panel lit while the sensor is `On`.

## Play a sound (RTTTL)

The `rtttl_play` action plays an RTTTL tune on the panel's buzzer. The text must start with a name and a colon:

```yaml
action: esphome.<panel>_rtttl_play
data:
  tone: "two short:d=4,o=5,b=100:16e6,16e6"
```

More examples: <https://esphome.io/components/rtttl/#common-beeps>.

## Start automations from a button

Create a **Toggle** helper (`input_boolean`) in **Settings** > **Devices & services** > **Helpers**,
use it as the automation's trigger and choose that helper on a panel button.
Another option is the button's **Custom action** in the blueprint.

## Home Assistant thermostat with the relays

To control a heater with the relays, use a thermostat from Home Assistant itself, like the
[Generic Thermostat](https://www.home-assistant.io/integrations/generic_thermostat/) with the panel's relay as `heater`
and the panel's sensor as `target_sensor`, and choose that `climate` in **Main climate Entity** in the blueprint.

## Change the Wi-Fi password

With [OTA encryption](customization.md#ota-encryption) (`ota_encryption: true`) or an `ota_password` of its own,
changing the Wi-Fi does not affect OTA:

1. Change `wifi_ssid` and `wifi_password` (or the secrets) and install on the panel, **while the old network still works**.
2. Then change the network on the router.

If your `ota_password` is `${wifi_password}`, the OTA password changes along with it. In that case, first install once with
this snippet in the customization area, which makes the panel accept the new password on the next OTA, and then delete
the snippet:

```yaml
esphome:
  on_boot:
    - priority: 600
      then:
        - lambda: |-
            id(ota_std).set_auth_password("The new Wi-Fi password");
```

If the panel loses Wi-Fi, the only way left is flashing by cable (see [Installation](install.md#2-first-flash-by-cable)).

## Keep the panel's events out of the recorder

The panel and the blueprint exchange many events (`esphome.nspanel_essential` and `nspanel_essential_page_refresh_request`),
and the Home Assistant recorder stores all of them. To keep them out of the database, put this in `configuration.yaml`
and restart Home Assistant:

```yaml
recorder:
  exclude:
    event_types:
      - esphome.nspanel_essential
      - nspanel_essential_page_refresh_request
```

If there is already a `recorder:` section, add only the `exclude` lines. The panels keep working the same;
the events are just no longer stored or shown in the logbook.

## Report a problem

Open an [issue](https://github.com/victorvcunha/nspanel-essential/issues) with:

- What shows on the screen (a photo helps) and what you expected.
- The versions of the firmware, the TFT and the blueprint (on the device page: **Version - Firmware**, **Version - TFT**,
  **Version - Blueprint**) and of ESPHome and Home Assistant.
- The ESPHome log from the panel's boot.
- The automation's YAML (**⋮** > **Edit in YAML**) and, if the problem is in the blueprint, the trace (**Traces**)
  right after repeating the problem.
