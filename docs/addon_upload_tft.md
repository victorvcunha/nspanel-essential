# Add-on: TFT upload

**English** · [Português](pt-BR/addon_upload_tft.md)

The Nextion screen has its own controller, memory and firmware. The interface (pages, pictures, fonts) is compiled into a
`.tft` file that must be written to the screen. This add-on downloads the `.tft` from an HTTP/HTTPS server and writes it to the
screen over serial, on its own after boot or with the **Update TFT display** button in Home Assistant.

> [!NOTE]
> The add-on is already part of the default `nspanel_esphome.yaml` package. It only needs to be listed by hand by those who choose
> the packages one by one (`esphome/nspanel_esphome_addon_upload_tft.yaml`, after core and standard).

## How it works

At boot, the firmware compares the version of the `.tft` on the screen with its own. The `.tft` of each release has the same
version as the firmware and the blueprint, so any difference means the `.tft` is not the one for this firmware.

The file's address is decided like this:

1. If `nextion_update_url` is filled in, it is used as is.
2. Otherwise, the address is `nextion_update_base_url` + `/nspanel_portrait.tft`. The default of `nextion_update_base_url` is
   `https://raw.githubusercontent.com/victorvcunha/nspanel-essential/v<firmware version>/hmi`, that is,
   the `.tft` of the firmware's own release.

## Options

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| :- | :-: | :- |
| `upload_tft_automatically` | `true` | Writes the `.tft` on its own when the version does not match. With `false`, only with the **Update TFT display** button. |
| `upload_tft_wait_ms_after_setup` | `65432` (~65 s) | Wait after the screen boots before the automatic upload. |
| `tft_upload_http_timeout` | `10s` | How long to wait for the server's response. Increase it on slow networks. |
| `tft_upload_watchdog_timeout` | `15s` | How long the upload can stall before it is aborted. Keep it above `tft_upload_http_timeout`. |
| `nextion_update_base_url` | this repository's release | Folder the `.tft` is downloaded from (no trailing `/`). |
| `nextion_update_url` | empty | Full address of a `.tft`. It takes priority over everything. |
| `include_action_upload_tft` | `false` | Registers the `upload_tft` action in the API, to upload from scripts. |
| `include_button_scan_baud_rate` | `false` | Creates the **Scan baud rate** diagnostic button, which looks for the screen's speed and writes the `.tft`. |
<!-- markdownlint-enable MD013 -->

> [!WARNING]
> With `nextion_update_url`, the firmware always writes the file at that address, whatever its version.
> Keeping that file compatible with the firmware is up to you. An NSPanel Easy `.tft` does not work with NSPanel Essential.

## Examples

### Manual upload only

```yaml
substitutions:
  upload_tft_automatically: false
```

### Serve the `.tft` from Home Assistant

Useful when the panel cannot reach GitHub, or to test a `.tft` of your own.

1. Download `nspanel_portrait.tft` from the [release](https://github.com/victorvcunha/nspanel-essential/releases) of the same
   version as the firmware (or use your own `.tft`).
2. Copy it to `/config/www/nspanel/` in Home Assistant. That folder is served at `/local/`.
   If you just created the `www` folder, restart Home Assistant once.
3. In the panel's YAML, point to the folder or to the file:

   ```yaml
   substitutions:
     # The folder: the firmware adds /nspanel_portrait.tft
     nextion_update_base_url: "http://192.168.1.10:8123/local/nspanel"
     # or the exact file (takes priority):
     # nextion_update_url: "http://192.168.1.10:8123/local/nspanel/nspanel_portrait_custom.tft"
   ```

4. Install the firmware.

Prefer HTTP and Home Assistant's IP: HTTPS and DNS sometimes get in the way of the upload.
On each firmware update, first replace the file in the folder with the new version's: the version is not part of the local address.

## Automatic upload

With `upload_tft_automatically: true`, the panel:

1. Boots and connects to Home Assistant.
2. Reads the version of the screen's `.tft` and compares it with the firmware's.
3. If they differ, waits `upload_tft_wait_ms_after_setup` and starts the upload.

A `.tft` older than the minimum the firmware requires is always written again. A `.tft` that only has a different version
(but meets the minimum) is written again at most 3 times per firmware version, and no more after a successful upload.
That way a `.tft` of your own, which never matches the version, is not written again on every boot.
The **Update TFT display** button always uploads.

## Manual upload

1. In **Settings** > **Devices & services** > **ESPHome**, open the panel.
2. Under **Configuration**, press **Update TFT display**.

The screen shows the progress bar and the panel restarts at the end. Do not power it off during the upload.

## Memory

The upload needs a lot of free memory. With the [Bluetooth proxy](addon_bluetooth_proxy.md), the add-on stops Bluetooth
and frees its memory before uploading (about 3 more seconds); the panel restarts at the end and Bluetooth comes back.
If it cannot free it, the log shows `Bluetooth memory release failed` and the upload is attempted anyway.

## Serial speed search

If the screen does not answer at the configured speed (921600 bps) within a few minutes after boot, the panel tries every
Nextion speed until it finds the one that answers. This recovers panels with an interrupted upload, with the Sonoff firmware
(9600 or 115200 bps) or with the speed changed by hand. Once found, the panel writes the `.tft`, which sets the default speed again.
If none is found, it turns the screen off and on and tries again.
See also [Display UART](hw_uart.md).

## Problems

See [TFT upload issues](tft_upload.md).
