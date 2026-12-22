# Display UART

**English** · [Português](pt-BR/hw_uart.md)

This package configures the serial link between the ESP32 and the Nextion screen. It is part of the basic firmware and already comes
in `nspanel_esphome.yaml`. It also runs the **speed search at boot**, which recovers screens running at an unexpected speed
(after an old or Sonoff `.tft`, or an interrupted upload).

> [!NOTE]
> Almost nobody needs to change anything here.

## Options

<!-- markdownlint-disable MD013 -->
| Substitution | Default | What it does |
| :- | :-: | :- |
| `BAUD_RATE` | `921600` | Speed between the ESP32 and the screen. The project's `.tft` is compiled with 921600; changing it requires a `.tft` compiled with the same speed. |
| `BAUD_RATE_TIMEOUT` | `11s` | Wait for an answer at `BAUD_RATE` (after boot or after powering the screen again) before looking for another speed. |
| `BAUD_RATE_DELAY_AFTER_POWER_ON` | `2s` | Wait between powering the screen on and the first test. |
| `BAUD_RATE_PROBE_MS` | `1500` | Test time of each speed. |
| `uart_debug` | `false` | Logs the serial traffic. |
<!-- markdownlint-enable MD013 -->

## Speed search

The search starts when the screen does not answer at `BAUD_RATE` right after boot, when a watchdog cycle finds the screen
not answering after powering it again, or when a `.tft` upload starts with the screen not answering (if none is found, the upload is aborted).

The order is: `BAUD_RATE`, `921600`, `115200`, `9600` and then `230400`, `57600`, `38400`, `256000`, `512000`, `250000`, `19200`,
`31250`, `4800`, `2400`, stopping at the first one that answers.

- **Found:** the serial link switches to that speed. If it is not `BAUD_RATE`, the panel stays in fallback mode for this session and
  a `.tft` upload fixes the speed from the next boot on.
- **Not found:** the panel turns the screen off and on and tries again, indefinitely.

With the defaults, the search takes about 1.5 s at best and about 20 s for a full sweep.

## Diagnostics

The current speed shows on the startup page, next to the `.tft` version. In the log, the `UART` section shows the active
and the compiled speed; `Mode: FALLBACK (detected via scan)` means the screen answered at another speed and needs a
`.tft` upload. The search logs `Baud scan: found active rate ... bps` when it finds the screen.

The [TFT upload](addon_upload_tft.md#options) add-on can create the **Scan baud rate** button, which runs the same search on demand.
Problems: [TFT upload issues](tft_upload.md).
