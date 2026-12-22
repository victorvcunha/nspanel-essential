# Back up the stock firmware

**English** · [Português](pt-BR/backup_stock_firmware.md)

An optional step: keep a copy of the Sonoff stock firmware of the panel's ESP32 before the first flash.
With it, the panel can be taken back to its factory state (to test a fault with the Sonoff software, use the warranty, sell or give it away).

## Why do it

Each panel leaves the factory with its own credentials stored in the ESP32, which the eWeLink cloud uses to identify it.
The first flash erases those credentials forever. Copies of the stock firmware found on the internet have the credentials of another
panel, and the eWeLink app refuses the device.

> [!IMPORTANT]
> The backup is only possible **before** the first flash. With more than one panel, back up each one and label them well
> (for example `nspanel_living_room_stock.bin`): each backup only works on the panel it came from.

## What it covers

The backup covers the ESP32. The memory of the Nextion screen cannot be read, so the original Sonoff `.tft` is not included; to restore
everything, you also need the original `.tft`, which this project does not distribute.

> [!CAUTION]
> The file has the panel's credentials and may have your Wi-Fi name and password. Keep it safe and **never share it**, not even in GitHub issues.

## Make the backup

Use the same USB-serial adapter wiring as the first flash, with `IO0` to `GND` (see [Installation](install.md#2-first-flash-by-cable)).

1. Install `esptool` (it needs [Python](https://www.python.org/downloads/)):

   ```bash
   pip install esptool
   ```

2. Find the adapter's serial port (for example `COM3` on Windows or `/dev/ttyUSB0` on Linux).
3. Read the whole flash (4 MB):

   ```bash
   esptool --port <PORT> --baud 115200 read-flash 0 0x400000 nspanel_stock.bin
   ```

4. Check the backup:

   ```bash
   esptool --port <PORT> --baud 115200 verify-flash 0 nspanel_stock.bin
   ```

   Only go on if the check succeeds.

Close the terminal to free the port and go on with flashing the firmware.

## Restore

1. **Screen:** with NSPanel Essential still running, put the original `.tft` on a local server and send it with the
   [`upload_tft`](api.md#upload-a-tft-upload_tft) action (turn on `include_action_upload_tft: true` first).
   After that the screen no longer answers the firmware; that is expected.
2. **ESP32:** open the panel, wire it as for the first flash and write the backup of **this** panel:

   ```bash
   esptool --port <PORT> --baud 115200 write-flash 0 nspanel_stock.bin
   ```

3. Put it together and power it on. The panel comes back with the Sonoff interface and can be paired in eWeLink.

Without a backup, the panel cannot fully go back to stock; you can still write just the original `.tft`, for comparison.
