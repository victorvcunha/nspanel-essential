# Pinos

[English](../pins_customization.md) · **Português**

> [!WARNING]
> Os pinos já vêm certos para o NSPanel US. Só mude se entender o hardware: pinos errados causam conflitos e reinícios.

Cada pino é uma substitution. Valores simples são o número do GPIO; opções extras (como `inverted`) vão indentadas
(veja o [Pin Schema do ESPHome](https://esphome.io/guides/configuration-types/#pin-schema)):

```yaml
substitutions:
  GPIO_RELAY_1_PIN: 22
  GPIO_BUTTON_LEFT_PIN:
    number: 26
    inverted: true
```

| Substitution | Padrão | Função |
|---|---|---|
| `GPIO_BUTTON_LEFT_PIN` | `number: 14`, `inverted: true` | Botão esquerdo |
| `GPIO_BUTTON_RIGHT_PIN` | `number: 27`, `inverted: true` | Botão direito |
| `GPIO_BUZZER_OUTPUT_PIN` | `21` | Buzzer (PWM) |
| `GPIO_DISPLAY_NEXTION_TX_PIN` | `16` | TX da tela (ESP32 → tela) |
| `GPIO_DISPLAY_NEXTION_RX_PIN` | `17` | RX da tela (tela → ESP32) |
| `GPIO_DISPLAY_POWER_PIN` | `number: 4`, `inverted: true` | Alimentação da tela |
| `GPIO_PSRAM_CLK_PIN` | `5` | Clock da PSRAM |
| `GPIO_PSRAM_CS_PIN` | `18` | Chip select da PSRAM |
| `GPIO_RELAY_1_PIN` | `22` | Relé 1 |
| `GPIO_RELAY_2_PIN` | `19` | Relé 2 |
| `GPIO_TEMPERATURE_ADC_PIN` | `38` | Entrada analógica do sensor de temperatura (NTC) |

Depois de mudar, teste cada função e acompanhe o log da partida.
Reinícios em sequência costumam indicar um pino em conflito; saídas ao contrário, o `inverted` trocado.
