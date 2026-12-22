# Alarm

**English** · [Português](pt-BR/alarm.md)

The panel controls a Home Assistant `alarm_control_panel` entity: it arms in the standard modes (Home, Away, Night,
Vacation or Custom bypass) and disarms.

It works with alarms without a code or with a numeric code. With a text code, the panel shows the page, but the commands go
without the code and the alarm refuses them.

> [!IMPORTANT]
> Anyone controlling an alarm should turn on [API encryption](customization.md#api-encryption), so nobody on the network
> can read and replay the commands.

## Setup

1. In Home Assistant's ESPHome integration, click **Configure** on the panel and turn on
   **Allow the device to perform Home Assistant actions**. The alarm commands go straight from the panel,
   without going through the blueprint.
   ![Allow Home Assistant actions](pics/Allow_the_device_to_perform_Home_Assistant_actions.png)
2. In the blueprint, choose the alarm entity on a button of a button page (or on a summary card).

A tap on the button opens the alarm page, where each mode is one tap. The button's icon changes with the state:

<!-- markdownlint-disable MD013 -->
| State | Color | Icon | Meaning |
| -- | -- | -- | -- |
| `disarmed` | White | ![shield-off-outline](pics/alarm-shield-off-outline.svg) `mdi:shield-off-outline` | Disarmed. |
| `armed_home` | Green | ![shield-home-outline](pics/alarm-shield-home-outline.svg) `mdi:shield-home-outline` | Armed home. |
| `armed_away` | Green | ![shield-lock-outline](pics/alarm-shield-lock-outline.svg) `mdi:shield-lock-outline` | Armed away. |
| `armed_night` | Green | ![shield-moon-outline](pics/alarm-shield-moon-outline.svg) `mdi:shield-moon-outline` | Armed night. |
| `armed_vacation` | Green | ![shield-airplane-outline](pics/alarm-shield-airplane-outline.svg) `mdi:shield-airplane-outline` | Armed vacation. |
| `armed_custom_bypass` | Green | ![shield-half-full](pics/alarm-shield-half-full.svg) `mdi:shield-half-full` | Armed with custom bypass. |
| `pending`, `arming` | Amber | ![shield-outline](pics/alarm-shield-outline.svg) `mdi:shield-outline` | Countdown before triggering or arming. |
| `disarming` | Amber | ![shield-off-outline](pics/alarm-shield-off-outline-amber.svg) `mdi:shield-off-outline` | Countdown to disarm. |
| `triggered` | Red | ![shield-alert-outline](pics/alarm-shield-alert-outline.svg) `mdi:shield-alert-outline` | Triggered. |
| `unknown`/`unavailable` | White | ![shield-alert-outline](pics/alarm-shield-alert-outline-white.svg) `mdi:shield-alert-outline` | Unknown state. |
<!-- markdownlint-enable MD013 -->

The available states depend on the alarm's integration in Home Assistant.

The `require_disarm_before_rearm: true` substitution forces disarming before arming in another mode.
The page can also be opened with the [`page_alarm`](api.md#alarm-page-page_alarm) action.
