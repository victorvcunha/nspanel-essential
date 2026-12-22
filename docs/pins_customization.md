# Pins

**English** · [Português](pt-BR/pins_customization.md)

> [!WARNING]
> The pins are already right for the NSPanel US. Only change them if you understand the hardware: wrong pins cause conflicts and restarts.

Each pin is a substitution. Simple values are the GPIO number; extra options (like `inverted`) are indented
(see the [ESPHome Pin Schema](https://esphome.io/guides/configuration-types/#pin-schema)):

```yaml
substitutions:
  GPIO_RELAY_1_PIN: 22
  GPIO_BUTTON_LEFT_PIN:
    number: 26
    inverted: true
```

| Substitution | Default | Function |
|---|---|---|
| `GPIO_BUTTON_LEFT_PIN` | `number: 14`, `inverted: true` | Left button |
| `GPIO_BUTTON_RIGHT_PIN` | `number: 27`, `inverted: true` | Right button |
| `GPIO_BUZZER_OUTPUT_PIN` | `21` | Buzzer (PWM) |
| `GPIO_DISPLAY_NEXTION_TX_PIN` | `16` | Screen TX (ESP32 → screen) |
| `GPIO_DISPLAY_NEXTION_RX_PIN` | `17` | Screen RX (screen → ESP32) |
| `GPIO_DISPLAY_POWER_PIN` | `number: 4`, `inverted: true` | Screen power |
| `GPIO_PSRAM_CLK_PIN` | `5` | PSRAM clock |
| `GPIO_PSRAM_CS_PIN` | `18` | PSRAM chip select |
| `GPIO_RELAY_1_PIN` | `22` | Relay 1 |
| `GPIO_RELAY_2_PIN` | `19` | Relay 2 |
| `GPIO_TEMPERATURE_ADC_PIN` | `38` | Analog input of the temperature sensor (NTC) |

After changing them, test each function and watch the boot log.
Restarts in a row usually mean a conflicting pin; reversed outputs, a swapped `inverted`.
