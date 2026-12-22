# Installation

**English** · [Português](pt-BR/install.md)

This guide installs NSPanel Essential on a **Sonoff NSPanel US** mounted in portrait (buttons below the screen),
starting from scratch or from the Sonoff stock firmware.
If the panel already runs NSPanel Easy, follow the shorter [Moving from NSPanel Easy](migration_nspanel_easy.md) guide.

> [!IMPORTANT]
> NSPanel Essential only works on the NSPanel US in portrait (Nextion NX4832F035 screen).
> The EU model, the US in landscape and the NSPanel Blank are not supported.

The installation has three parts, which must always be on the same version:

1. **Firmware** (ESPHome), installed by the ESPHome Device Builder.
2. **Interface** (the `.tft` file of the Nextion screen), which the firmware itself downloads and writes to the screen.
3. Home Assistant **blueprint**, which sends the settings to the panel. The NSPanel Essential **integration**, installed from
   HACS, installs the blueprint, updates it with each version and creates the panels' files in ESPHome.

## What you need

- [HACS](https://hacs.xyz/) (the Home Assistant community store), to install the integration. Without it, the device is
  created and the blueprint imported by hand (see below).
- Home Assistant with the **ESPHome Device Builder** (the ESPHome add-on) at the minimum version listed in
  [Version compatibility](version_compatibility.md).
- For the first flash: a **3.3 V** USB-serial TTL adapter, jumper wires and a screwdriver.
  After that, every update is done over the network (OTA).

## 1. Install the integration

1. Install the integration from HACS:

   <!-- markdownlint-disable MD013 -->
   [![Open the repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=victorvcunha&repository=nspanel-essential&category=integration)
   <!-- markdownlint-enable MD013 -->

   Or, in HACS, open the three-dot menu, choose **Custom repositories**, paste `https://github.com/victorvcunha/nspanel-essential`,
   choose the type **Integration**, click **Add**, then search for **NSPanel Essential** and click **Download**.
2. Restart Home Assistant (**Settings** > **System** > power button > **Restart Home Assistant**).
3. In **Settings** > **Devices & services** > **Add integration**, search for **NSPanel Essential** and pick it. It is added
   right away, with no questions. A notification says it was installed, and the **NSPanel Essential Configuration** blueprint
   shows up in **Settings** > **Automations & scenes** > **Blueprints**.

The integration takes care of the blueprint and creates the panels' files in ESPHome. The firmware is still installed from
the ESPHome Device Builder and the panel still downloads the `.tft` from the GitHub release.

**Without HACS:** create the device by hand (see the next step), and import the blueprint and update it with
**Re-import blueprint** on each version:

<!-- markdownlint-disable MD013 -->
[![Import the blueprint into Home Assistant.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fvictorvcunha%2Fnspanel-essential%2Frefs%2Ftags%2Flatest%2Fnspanel_essential_blueprint.yaml)
<!-- markdownlint-enable MD013 -->

Or, in **Settings** > **Automations & scenes** > **Blueprints** > **Import blueprint**, use the address
`https://raw.githubusercontent.com/victorvcunha/nspanel-essential/refs/tags/latest/nspanel_essential_blueprint.yaml`.

## 2. Create the device in ESPHome

1. In **Settings** > **Devices & services**, open **NSPanel Essential** and click **Add panel**.
2. Give the **Device name** (lowercase letters, numbers, hyphens and underscores, like `nspanel_living_room`) and the
   **Name in Home Assistant**, and click **Submit**.

The integration creates `/config/esphome/<device name>.yaml`, which shows up in the ESPHome Device Builder. It comes with:

- an API key of its own, which also encrypts OTA (`api_encryption_key` and `ota_encryption: true`);
- the Wi-Fi from the ESPHome secrets (`wifi_ssid` and `wifi_password`, which the Device Builder creates the first time it is
  used; check them in **Secrets**);
- the temperature unit of Home Assistant (`temp_units`) and the remote package with `ref: latest`.

If a file with that name already exists, nothing is overwritten. Removing the panel from the integration's page does not delete
the file.

### By hand

1. In the ESPHome Device Builder, click **+ New Device**, give the panel a name, choose **ESP32** and click **Skip**.
   ![New device](pics/ha_esphome_dashboard_new_device_01.png)
2. Click **Edit** on the new device and copy the value of `key:` in the `api:` section.
   Keep that key in the secrets file (the **Secrets** button, top right), for example as
   `api_encryption_key_panel_1`. Each panel must have its own.
   ![API key](pics/ha_esphome_dashboard_new_device_05.png)
3. Delete everything in the file and paste the configuration below, changing the panel's name:

   ```yaml
   substitutions:
     device_name: "nspanel_living_room"        # Device name (the same as in step 1)
     friendly_name: "Living Room Switch"       # Name shown in Home Assistant
     wifi_ssid: !secret wifi_ssid
     wifi_password: !secret wifi_password
     api_encryption_key: !secret api_encryption_key_panel_1
     ota_encryption: true                      # Encrypts OTA with the API key
     temp_units: "°C"
     upload_tft_automatically: true            # Writes the .tft on its own when the version changes

   # Customizations
   ##### My customization - Start #####
   ##### My customization - End #####

   packages:
     remote_package:
       url: https://github.com/victorvcunha/nspanel-essential
       ref: latest
       refresh: 300s
       files:
         - nspanel_esphome.yaml  # Basic package
         # Optional add-ons:
         # - esphome/nspanel_esphome_addon_display_light.yaml    # Screen as a light in HA
         # - esphome/nspanel_esphome_addon_bluetooth_proxy.yaml  # Bluetooth proxy
   ```

4. Click **Save**.

### Options

More options are in [Substitutions](substitutions.md) and [Customization](customization.md).
To pin a version instead of always following the latest, change `ref: latest` to `ref: v2026.12.1`
(see [Use another version](howto.md#use-another-version)).

The language of the screen (English or Portuguese) is chosen later, in the blueprint.

## 3. First flash (by cable)

> [!CAUTION]
> **Disconnect the panel from power before opening it.** Working on the device open and wired to the wall can cause an electric shock.
> Use only 3.3 V parts: 5 V damages the board.

If you want to keep a copy of the Sonoff stock firmware (the only way to go back to it), do it first:
[Back up the stock firmware](backup_stock_firmware.md).

1. Separate the front part (screen and board) from the back part (the one on the wall). Mind the pins that join them.
2. Wire the TTL adapter to the board, with `RX` and `TX` crossed, and the `IO0` pin to `GND` to enter flashing mode:

   | Panel board | USB-serial adapter |
   | :--: | :--: |
   | `3V3` | `VCC`/`3V3` |
   | `TX` | `RX` |
   | `RX` | `TX` |
   | `GND` | `GND` |
   | `IO0` | `GND` |

   ![Adapter wiring on the US model](pics/us_board_ttl_wiring.jpg)
3. In the ESPHome Device Builder, open the panel's three-dot menu, choose **Install** and then **Manual download**.
   The firmware is compiled and downloaded to the computer.
4. Open [ESPHome Web](https://web.esphome.io/), click **Connect**, choose the adapter's port and install the downloaded file.
5. Put the panel back together and power it on.

## 4. First boot and interface upload

In the first minutes, the log shows `[W][nextion]: Not connected` several times. That is normal:
the firmware is looking for the screen's serial speed (the Sonoff firmware uses another one).

After that, the firmware checks the `.tft` version. As the screen still has the old interface,
it downloads `nspanel_portrait.tft` from this repository's release and writes it to the screen (10 to 20 minutes, with a progress bar).
Do not power off the panel during the upload.

If the upload does not start on its own, go to the device page in Home Assistant
(**Settings** > **Devices & services** > **ESPHome**) and press **Update TFT display**.
Problems here: [TFT upload issues](tft_upload.md).

## 5. Add it to Home Assistant

Home Assistant usually discovers the panel on its own and shows a notification. If it does not,
add it through the [ESPHome integration](https://my.home-assistant.io/redirect/config_flow_start/?domain=esphome)
with the panel's name or IP. When Home Assistant asks for the encryption key, use the panel's `api_encryption_key`
(in its file, in the ESPHome Device Builder).

On the device page, under **Configure**, turn on **Allow the device to perform Home Assistant actions**.
Without it the blueprint cannot talk to the panel.

![Allow Home Assistant actions](pics/Allow_the_device_to_perform_Home_Assistant_actions.png)

## 6. Create the automation

1. Open the **NSPanel Essential Configuration** blueprint (**Settings** > **Automations & scenes** > **Blueprints**) and
   create an automation.
2. Choose the panel in **NSPanel device**, fill in the button pages and the summary, and save. The **Language**, in
   Localization, follows the Home Assistant language by default.

Every option is in [Blueprint](blueprint.md). The pages and gestures of the screen are in [Interface](interface.md).

> [!IMPORTANT]
> Create **one automation per panel** and never use the same panel in two automations.

To keep the panel's events from filling up the database, see
[Keep the panel's events out of the recorder](howto.md#keep-the-panels-events-out-of-the-recorder).

## Updates

To update a panel that already works, follow [Update NSPanel Essential](howto.md#update-nspanel-essential).

## Advanced configuration

### Packages

`nspanel_esphome.yaml` only gathers three packages:

```yaml
packages:
  core_package: !include esphome/nspanel_esphome_core.yaml                    # Screen, PSRAM, basic sensors
  standard_package: !include esphome/nspanel_esphome_standard.yaml            # Default pages and features
  upload_tft_package: !include esphome/nspanel_esphome_addon_upload_tft.yaml  # .tft upload
```

Those who need to save memory can list the packages one by one in `files:` instead of `nspanel_esphome.yaml`.
The log shows the free memory at boot (`Free heap`).

### API actions that are not registered

Each API action takes memory at boot. Two are left out by default:

| Action | To turn it on |
| :- | :- |
| `upload_tft` | `include_action_upload_tft: true` |
| `wake_up` | `include_action_wake_up: true` |

### Local copy of the packages

You can also copy the files to a subfolder of ESPHome (for example `packages/`) and use `!include`
instead of the remote package. That way the panel does not get updates on its own.

### Changing the interface

The source of the interface is in `hmi/src/nspanel_portrait`, in the nxwright format.
How to build and test it is in [Development](development.md).
