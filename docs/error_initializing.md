# Startup issues

**English** · [Português](pt-BR/error_initializing.md)

At boot, the firmware needs to connect to the Nextion screen and to Home Assistant, which sends the blueprint's settings.
If all goes well, the screen shows the project's name for a few seconds and then the home page.
Until Home Assistant connects, the values that come from it are empty or dimmed, and show up as they arrive.

The **startup page** only stays on the screen when the firmware does not connect to the screen within about 20 seconds, or while the
screen has an old `.tft` that must be written first. Often a restart fixes it; if it keeps showing, this guide helps.

The same page is the panel's status page: hold the background of the settings page for 2 seconds, or send the
`page boot` command (see [Open a page](howto.md#open-a-page)), to open it whenever you want. It stays open, at full brightness, until
it is closed with the X (which shows with the firmware connected), and stays open across restarts until it is closed.

## What the page shows

A checklist, refreshed every second: green when all is well, orange when it needs attention or is still in progress,
red when something is missing.

<!-- markdownlint-disable MD013 -->
| Row | Shows | Attention when |
| :-- | :-- | :-- |
| **Display** | The `.tft` version and the serial speed. | The firmware connected but the screen did not confirm (orange). |
| **ESPHome** | The firmware version and the ESPHome version that compiled it. | The firmware did not connect to the screen (red), or the `.tft` has another version (orange). |
| **Wi-Fi** | IP and signal. | No Wi-Fi (red) or signal below -75 dBm (orange). |
| **HA** | Whether the panel is connected to Home Assistant, and for how long. | No connection (red). |
| **Blueprint** | Blueprint version and the state of the settings: `complete`, `receiving`, `waiting` or `gave up`. | Incomplete (orange), no answer or gave up (red): tap to try again. |
| **Bindings** | Number of [subscriptions](api_subscribe.md). | None yet, or not checked (orange), or not stored (red). |
| **Icons** | The [icon names](api_subscribe.md#api_subscribe_icon_names) received. | Still arriving (orange), or the panel gave up (red): tap to try again. |
<!-- markdownlint-enable MD013 -->

Below, details of the screen: model (`Model`, 2 = NSPanel US), IDs of the home, wake-up and back pages (`Pages`), brightness
(`Brightness`) and number of button and entity pages in use. Include a photo of this page when asking for help.

## The firmware does not connect to the screen

The ESPHome version does not show on the page.

- **Old or missing firmware:** install the firmware again.
- **Different serial speed:** the default is 921600 bps. The panel looks for the other speeds on its own if the screen does not answer
  (see [Display UART](hw_uart.md)). If that does not fix it, write the `.tft` again (see [TFT upload issues](tft_upload.md)).

## The blueprint is not detected

The ESPHome version shows, but the blueprint's does not, or the **Blueprint** row stays red. Sometimes duplicated entities show up on the
device page, with IDs ending in `_2`, `_3`.

The panel asks the blueprint for the settings at boot, when the screen restarts and when the automation is saved or reloaded. If they
do not arrive complete, it asks again a few times; when it gives up, it goes on with what it has and the log shows
`Blueprint settings incomplete after 5 requests`.

<!-- markdownlint-disable MD013 -->
| Likely cause | What to do |
| :-- | :-- |
| Old or missing blueprint. | [Install the integration](install.md#5-install-the-integration-and-create-the-automation) or [update](howto.md#update-the-blueprint) the blueprint. |
| No automation created with the blueprint. | Create the automation in **Settings** > **Automations & scenes** > **Blueprints** > **NSPanel Essential Configuration**. |
| The panel is not chosen in the automation. | Open the automation and check the **NSPanel device** field. |
| The panel does not show in **NSPanel device**. | The panel must run the NSPanel Essential (or NSPanel Easy) firmware and be added to Home Assistant. |
| Missing permission for actions. | In the ESPHome integration, **Configure** the panel and turn on **Allow the device to perform Home Assistant actions**. |
| Connection problems (IDs with `_2`, actions not registered). | In **Settings** > **Devices & services** > **ESPHome**, remove the panel and add it again. |
<!-- markdownlint-enable MD013 -->

If nothing helps, see [Report a problem](howto.md#report-a-problem).
