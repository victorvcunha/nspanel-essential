# TFT upload issues

**English** · [Português](pt-BR/tft_upload.md)

Common problems when writing the `.tft` and what to do. Most of them are not from this project, but from the Nextion screens and ESPHome.

> [!IMPORTANT]
> If the panel once had "nspanel-lovelace-ui" (joBr99) or another firmware that uses the Nextion *Active Reparse Mode*, the first
> upload may take several attempts. After the first successful upload, the mode stays off.

## "System data ERROR!" on the screen

![System data ERROR](pics/us_system_data_error_upside_down.jpg)

Don't worry: it shows (sometimes upside down) when an upload was left incomplete. The screen has no valid `.tft`;
a successful upload fixes it.

## "Model does not match" on the screen

![Model does not match](pics/model_does_not_match.jpg)

Usually a restart brings back the previous `.tft`. It tends to come from a corrupted file or a server problem; see
[Serve it from Home Assistant](#serve-it-from-home-assistant), [HTTP instead of HTTPS](#http-instead-of-https) and
[Check the file size](#check-the-file-size).

> [!TIP]
> With the upload in progress, the panel may not answer a restart from Home Assistant. Turn off the panel's breaker, or press
> the reset button in the small hole on the back of the device with a pin.

## With a static IP, set a DNS

Without DNS the panel cannot find GitHub. See [Network](network.md#gateway-and-dns), or serve the `.tft` locally by IP.

## The upload controls do not show

If **Update TFT display** does not show on the device page and the entity cannot be enabled, remove the panel from the ESPHome
integration, restart Home Assistant and add the panel again.

## Wait before uploading

Right after boot the screen may not have connected to the firmware yet. Wait up to 2 minutes. The ESPHome version on the
[startup page](error_initializing.md) means the connection is made.

## Serve it from Home Assistant

If the panel cannot reach `raw.githubusercontent.com`, serve the `.tft` from Home Assistant and point `nextion_update_base_url` to the folder.
See [Serve the `.tft` from Home Assistant](addon_upload_tft.md#serve-the-tft-from-home-assistant).
Use `nextion_update_url` only for a `.tft` of your own; it takes priority over `nextion_update_base_url`.

## HTTP instead of HTTPS

HTTPS sometimes fails on the ESP. Use HTTP on the local server and in the URL.

## Use the IP instead of the name

Replace `http://homeassistant.local:8123/local/nspanel` with `http://192.168.0.100:8123/local/nspanel`.

## Remove the customizations

Heavy customizations may leave little memory for the upload. Remove them temporarily. Bluetooth does not have to go: the add-on stops
Bluetooth before uploading.

## Raise the timeouts

If the upload starts and stops halfway (slow network or busy Home Assistant), raise the timeouts:

```yaml
substitutions:
  tft_upload_http_timeout: 30s
  tft_upload_watchdog_timeout: 45s
```

Keep the watchdog one larger than the HTTP one.

## Check the file size

Download the file on the computer from the same URL the panel uses and compare its size with the one in the
[release](https://github.com/victorvcunha/nspanel-essential/releases) (about 13.5 MB).

## Power it off and on

Turn off the panel's breaker, wait 30 seconds and turn it on again.

## Flash the firmware again

Comment out the customizations and add-ons, leaving only `nspanel_esphome.yaml`, install, try the upload and then bring the add-ons back.
Also check that the firmware uses `esp-idf` (the default); `arduino` is not supported.

## Another HTTP server

If the server is overloaded, try another one on the computer (NGINX, Apache, or `python -m http.server` in a folder with the file).

If nothing helps, see [Report a problem](howto.md#report-a-problem).
