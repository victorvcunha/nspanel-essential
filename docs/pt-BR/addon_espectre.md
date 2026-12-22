# Addon: detecção de movimento ESPectre

[English](../addon_espectre.md) · **Português**

Usa o tráfego Wi-Fi do painel como sensor de movimento, com o componente ESPectre do ESPHome.
Veja [ESPectre.dev](https://espectre.dev) para entender como funciona e para a licença dele.

Com a tela apagada, um movimento acorda o painel. Para usar o ESPectre só como sensor no Home Assistant, sem acordar a tela,
use `espectre_wake_on_motion: "false"`. Para bons resultados, calibre cada painel com o cômodo vazio
(em **Configurações** > **Dispositivos** > **ESPHome**).

> [!NOTE]
> O painel aguenta este addon junto com o resto, mas fique de olho no tamanho do firmware.
> Bluetooth e ESPectre ao mesmo tempo é especialmente pesado, porque dividem o mesmo rádio; a combinação não é recomendada.

## Requisitos

ESPHome 2026.11.0 ou mais novo, que já traz o componente ESPectre.

## Instalação

```yaml
packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - esphome/nspanel_esphome_addon_espectre.yaml
```

## Opções

Todos os valores entre aspas:

<!-- markdownlint-disable MD013 -->
| Substitution | Valores | Padrão | O que faz |
| :- | :-: | :-: | :- |
| `espectre_detection_algorithm` | `"high_accuracy"` ou `"lightweight"` | `"high_accuracy"` | Algoritmo de detecção (veja a documentação do ESPectre). |
| `espectre_traffic_generator_mode` | `"ping"`, `"dns"`, `"dns_tcp"`, `"wifi_raw"` ou `"external"` | `"wifi_raw"` | De onde vem o tráfego medido. `"external"` com o app gerador de tráfego. |
| `espectre_quiet_boot_log` | `"false"` ou `"true"` | `"false"` | Segura a linha de estado do ESPectre no log até o fim da partida. |
| `espectre_wake_on_motion` | `"true"` ou `"false"` | `"true"` | `"false"` não acorda a tela com movimento; o sensor continua funcionando. |
<!-- markdownlint-enable MD013 -->

## Entidades

| Entidade | Tipo | O que é |
| :- | :- | :- |
| ESPectre Motion | Sensor binário | Movimento detectado. Acorda a tela (a menos que `espectre_wake_on_motion` seja `"false"`). |
| Calibration Active | Sensor binário | Ligado durante a calibração. |
| Movement Score | Sensor | Nível de movimento atual. |
| Motion Threshold, Motion On Hits, Motion Off Hits | Número | Ajuste da detecção. |
| CSI Traffic Source, Detection Profile, CSI Packet Spacing | Seleção | Tráfego e detecção. |
| Sensing Enabled | Interruptor | Liga ou desliga a detecção; mantido entre reinícios. |
| Recalibrate | Botão | `lightweight`: calibra de novo (cômodo vazio). `high_accuracy`: volta o limiar padrão. |
| Generator Rate, Traffic TX/RX Rate, CSI Accepted Rate, CSI Temporal Occupancy, WiFi RSSI | Sensor (diagnóstico) | Diagnóstico do tráfego. |
| Refresh Diagnostics | Botão (diagnóstico) | Atualiza os sensores de diagnóstico. |

A detecção para durante o OTA e a gravação do TFT e volta depois do reinício.

## Carga na rede

> [!WARNING]
> Por padrão, cada painel manda um fluxo de cerca de 100 pacotes por segundo para o roteador, o tempo todo.
> Usuários viram problemas a partir de uns 3 painéis, e um roteador que não aguentou 7. Com mais de dois aparelhos ESPectre, considere:
>
> - O [app gerador de tráfego do ESPectre](https://espectre.dev/guides/home-assistant/#ha-traffic-generator) no Home Assistant,
>   com os painéis em modo `"external"`: um único fluxo multicast para todos.
> - Mandar o tráfego de cada painel para outro host: `traffic_generator_target_ip` em `espectre:` e o modo `"ping"`, `"dns"` ou `"dns_tcp"`.

Mais detalhes em [fontes de tráfego](https://esphome.io/components/espectre/#traffic-sources).

## Junto com o Bluetooth

Funciona, mas para uso prolongado é melhor um proxy Bluetooth separado. Este ajuste divide o rádio sem o Bluetooth atrapalhar o ESPectre:

```yaml
esp32:
  framework:
    type: esp-idf
    sdkconfig_options:
      CONFIG_ESP_COEX_SW_COEXIST_ENABLE: n

esp32_ble_tracker:
  software_coexistence: false
  scan_parameters:
    interval: 100ms
    window: 5ms
```
