# Substituições

O NSPanel Essential é ajustado na compilação pelas `substitutions` do YAML do painel.
Esta página lista as que são para o usuário, com o padrão e o efeito.
As que não aparecem aqui são internas (constantes, valores compartilhados com o `.tft` ou o blueprint) e podem mudar sem aviso.

## Como usar

Ponha a substitution na seção `substitutions` do YAML do painel e instale o firmware de novo.
Toda substitution vale na compilação, então só tem efeito depois da próxima instalação.

```yaml
substitutions:
  device_name: "nspanel_sala"
  friendly_name: "Interruptor da Sala"
  wifi_ssid: !secret wifi_ssid
  wifi_password: !secret wifi_password
  home_page: buttonpage02
  buttons_bar_text_follow_color: "true"
```

## Geral

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| :- | :- | :- |
| `device_name` | `nspanel` | Nome do dispositivo no ESPHome; também forma os IDs das entidades. |
| `friendly_name` | `${device_name}` | Nome no Home Assistant. Também aparece no alto do resumo. |
| `name` | `${device_name}` | Nome antigo, para configurações de versões antigas. Prefira `device_name`. |
| `api_encryption_key` | `""` | Chave de criptografia da comunicação com o Home Assistant. Vazio desliga. Veja [Personalização](customization.md#criptografia-da-api). |
| `ota_encryption` | `false` | Criptografa o OTA com a chave da API e passa a exigi-la. Recomendado. Veja [Personalização](customization.md#criptografia-do-ota). |
| `ota_password` | `""` | Senha do OTA. Vazio desliga. Com `ota_encryption`, só serve para migrar um painel que ainda espera senha. |
| `language` | `en` | Idioma dos textos do painel. Veja [Idioma](localization.md). |
| `temp_units` | `°C` | Unidade de temperatura (`°C` ou `°F`) de tudo que o painel mostra sozinho. O blueprint precisa usar a mesma. |
| `sntp_servers` | `""` | Servidores de hora (até 3, separados por `;`), para mostrar a hora antes do Home Assistant conectar. Vazio usa só o Home Assistant. |
<!-- markdownlint-enable MD013 -->

## Páginas e tela

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| :- | :- | :- |
| `home_page` | `buttonpage01` | Página principal: para onde o painel volta depois do tempo sem uso, ao acordar e em toda navegação para "home". Pode ser `buttonpage01` a `buttonpage04` ou `entitypage01` (resumo). |
| `button_back_font` | `"8"` | Fonte do ícone de voltar/fechar. |
| `require_disarm_before_rearm` | `false` | Com o alarme armado, esconde os outros modos: é preciso desarmar antes. Veja [Alarme](alarm.md). |
| `page_entities_value_font_large_max_len` | `8` | Maior valor (em caracteres; estreitos como `i`, `l`, `.` contam meio) mostrado com a fonte grande nos cards do resumo; maiores usam uma fonte menor. |
| `page_entities_value_font_medium_max_len` | `12` | Maior valor mostrado com a fonte média; maiores usam a menor. Não pode ser menor que o anterior. |
| `page_button_color_idle`, `_pressed`, `_unavail`, `_ring` | `16904`, `15483`, `10565`, `21162` | Cores RGB565 do botão na página de detalhe de botões (`button`). |
| `page_switch_color_off`, `_on`, `_pending`, `_thumb` | `16904`, `15483`, `33840`, `63390` | Cores RGB565 da chave na página de detalhe de interruptores (`switch`). |
| `qrcode_background_color` / `qrcode_foreground_color` | `65535` / `0` | Cores RGB565 do QR code. |
| `qrcode_border_size` | `8` | Borda do QR code. |
| `qrcode_restore_value` | `false` | Guarda o último QR code e o título entre reinícios. |
| `qrcode_initial_value` / `qrcode_title_initial_value` | `''` | QR code e título até o primeiro ser recebido. |
| `wakeup_with_button_press` | `false` | Um toque num botão físico acorda a tela do protetor de tela. |
| `wakeup_with_button_press_dimmed` | `false` | Acordada pelo botão físico, a tela fica no brilho reduzido. |
<!-- markdownlint-enable MD013 -->

## Botões físicos

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| :- | :- | :- |
| `buttons_bar_text_follow_color` | `false` | Desenha o rótulo de cada botão na cor da barra (que segue o estado), em vez da cor escolhida no blueprint. |
| `hw_button_left_double_click` / `hw_button_right_double_click` | `false` | Liga o toque duplo no botão. Com ele, todo toque simples atrasa `multi_click_gap`. Veja [Personalização](customization.md#toque-duplo-nos-botões-físicos). |
| `multi_click_press` / `multi_click_gap` | `600ms` / `350ms` | Tempos do toque duplo. |
| `invalid_cooldown` | `100ms` | Pausa depois de uma sequência de toques inválida. |
<!-- markdownlint-enable MD013 -->

As cores das barras são escolhidas no blueprint.

## Conexão com o Home Assistant

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| :- | :- | :- |
| `api_stale_grace_period` | `30s` | Tempo sem o Home Assistant até os valores da tela serem marcados como desatualizados (o card 1 do resumo passa ao sensor do painel, por exemplo). Depois de um reinício, ficam assim até o Home Assistant conectar. |
| `panel_order` | `-1` | Posição deste painel quando os painéis espalham os pedidos ao Home Assistant, a partir de `0`. `-1` usa a ordem achada pelo blueprint. |
<!-- markdownlint-enable MD013 -->

## Sons

Os sons usam o formato [RTTTL](https://esphome.io/components/rtttl/): `nome:d=duração,o=oitava,b=andamento:notas`.

| Substitution | Padrão | O que faz |
| :- | :- | :- |
| `boot_sound` | `false` | Toca `tone_boot` no fim da partida. |
| `tone_boot` | `two short:d=4,o=5,b=100:16e6,16e6` | Som da partida. |
| `page_unavailable_sound` | `false` | Toca `tone_page_unavailable` quando uma página é recusada por falta do Home Assistant. |
| `tone_page_unavailable` | `unavailable:d=16,o=5,b=160:a5,e5` | Som da página recusada. |

## Avançado

Tempos, memória e diagnóstico. Os padrões servem para quase todos; mude só para resolver um problema específico.

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| :- | :- | :- |
| `api_subscribe_max` | `128` | Máximo de vínculos das [assinaturas](api_subscribe.md). |
| `api_subscribe_entity_len` | `96` | Tamanho máximo de um `entity_id` nas assinaturas (32 a 255). Mudar descarta os vínculos guardados uma vez. |
| `api_subscribe_debounce` | `10s` | Silêncio depois do último vínculo antes do painel reiniciar para aplicar. |
| `api_subscribe_timeout` | `120s` | Tempo sem o marcador de fim antes de gravar os vínculos sem conferir. |
| `api_subscribe_wipe_nvs_on_failure` | `false` | Apaga o armazenamento do painel quando não consegue gravar os vínculos. Veja [Assinaturas](api_subscribe.md#could-not-persist-no-log). |
| `api_icon_names_block`, `_retries`, `_timeout`, `_spread_ms`, `_spread_min_ms`, `_pause_ms` | `400`, `3`, `5s`, `30000`, `0`, `1000` | Como o painel pede ao blueprint a lista de nomes de ícones. Veja [Assinaturas](api_subscribe.md#opções). |
| `ntc_source_filter_delta` | `0.002` | Variação mínima da tensão do sensor de temperatura antes de publicar um valor novo. Aumente se a temperatura oscilar à toa. |
| `ntc_source_filter_heartbeat` | `5min` | Intervalo para publicar a temperatura de novo mesmo sem mudança. |
| `temp_calibration_warmup` | `30` | Minutos depois da partida antes da [calibração automática](blueprint.md#nspanel-temperature-sensor---calibration-reference) começar. |
| `temp_calibration_time_constant` | `30` | Minutos para a correção cobrir cerca de 63 % de uma mudança. |
| `temp_calibration_max_age` | `120` | Minutos sem mudança da referência antes da calibração pausar. |
| `temp_calibration_hysteresis` | `0.75` | Fração de um passo da correção que o valor calibrado precisa andar antes da correção mudar. |
| `temp_reference_max_age` | `temp_calibration_max_age` | Minutos sem mudança da referência antes do [termostato PID](addon_climate.md#fonte-da-temperatura) voltar ao sensor do painel. |
| `THEME_DARK_COLOR_PCO_MAIN`, `_SECONDARY`, `_NAVIGATION`, `_UNSUPPORTED` | `65535`, `52857`, `33808`, `6339` | Cores RGB565 dos textos principal, secundário, de navegação e indisponível. |
| `WIFI_USE_PSRAM` | `true` | Deixa o Wi-Fi usar a PSRAM, liberando memória interna. |
| `memory_dump_details` | `false` | Detalha cada região de memória no log. Só para diagnóstico. |
| `uart_debug` | `false` | Registra no log o tráfego com a tela. Só para diagnóstico. |
<!-- markdownlint-enable MD013 -->

## Em outras páginas

| Substitutions | Onde |
| :- | :- |
| `BAUD_RATE`, `BAUD_RATE_TIMEOUT`, `BAUD_RATE_DELAY_AFTER_POWER_ON`, `BAUD_RATE_PROBE_MS` | [UART da tela](hw_uart.md) |
| `GPIO_*` | [Pinos](pins_customization.md) |
| `include_action_wake_up` | [Como fazer](howto.md#acordar-o-painel) |
| Gravação do TFT (`upload_tft_automatically`, `nextion_update_url`...) | [Addon: gravação do TFT](addon_upload_tft.md#opções) |
| Termostato PID | [Addon: termostato PID](addon_climate.md#opções) |
| `bluetooth_proxy_active_scan` | [Addon: proxy Bluetooth](addon_bluetooth_proxy.md) |
| `espectre_*` | [Addon: ESPectre](addon_espectre.md#opções) |
