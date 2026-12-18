# Personalização

O YAML do painel aceita qualquer recurso do ESPHome. A maioria dos componentes deste projeto tem um `id`, que pode ser
usado com `!extend` para acrescentar ou trocar comportamento, e `!remove` para tirar.
Veja os [tipos de configuração do ESPHome](https://esphome.io/guides/configuration-types.html).

> [!IMPORTANT]
> Personalizações são por sua conta. Acompanhe o uso de memória: perto do limite, o painel fica instável ou não aceita
> as próximas atualizações.

Exemplos:

- [Criptografia da API](#criptografia-da-api)
- [Criptografia do OTA](#criptografia-do-ota) e [senha do OTA](#senha-do-ota)
- [Servidor web](#servidor-web)
- [Sem o Home Assistant](#sem-o-home-assistant)
- [Servidor de hora (SNTP)](#servidor-de-hora-sntp) e [fuso horário](#fuso-horário)
- [Sensor de tela acesa](#sensor-de-tela-acesa) e [brilho atual](#brilho-atual)
- [Botões de dormir e acordar](#botões-de-dormir-e-acordar) e [acordar pelos botões físicos](#acordar-pelos-botões-físicos)
- [Sono profundo](#sono-profundo)
- [Ações agendadas](#ações-agendadas)
- [Presets do clima](#presets-do-clima)
- [Scripts dos botões físicos](#scripts-dos-botões-físicos), [toque duplo](#toque-duplo-nos-botões-físicos) e
  [botão de pulso](#botão-de-pulso)
- [Relés: modo local](#expor-o-modo-local-dos-relés), [intertravamento](#intertravamento-dos-relés) e
  [paralelo (three-way)](#relés-como-paralelo-three-way)
- [Reiniciar segurando o botão](#reiniciar-segurando-o-botão)
- [Reduzir o uso da flash](#reduzir-o-uso-da-flash), [compilar em máquinas fracas](#compilar-em-máquinas-fracas) e
  [tabela de partições pelo OTA](#tabela-de-partições-pelo-ota)

As configurações de rede (Wi-Fi, IP fixo, DNS, reinício sem conexão) estão em [Rede](network.md).

## Como personalizar

Ponha as personalizações na área marcada (ou no fim do YAML):

```yaml
substitutions:
  device_name: "nspanel_sala"
  # ...

##### My customization - Start #####
# Log mais detalhado (só para diagnóstico)
logger:
  level: VERBOSE
##### My customization - End #####

packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
```

Para tirar uma configuração padrão:

```yaml
ota:
  - id: !extend ota_std
    password: !remove
```

> [!IMPORTANT]
> Tirar componentes pode impedir o painel de conversar com o blueprint ou de receber OTA, e aí só resta gravar pelo cabo.

## Memória

Depois de compilar, o ESPHome mostra o uso estático:

```log
RAM:   [=         ]  10.5% (used 34484 bytes from 327680 bytes)
Flash: [=======   ]  67.5% (used 1239253 bytes from 1835008 bytes)
```

Além disso, o firmware usa memória dinâmica enquanto roda, que o ESPHome não confere.
**Mantenha a RAM estática abaixo de 20 % e a flash abaixo de 75 %.** Faltando memória, o painel reinicia sozinho ou nem parte
(tela preta), e só volta gravando pelo cabo um firmware mais leve.

- Cuidado com componentes pesados, como o `bluetooth_proxy`.
- Compile com **Manual download** antes de instalar, para ver o uso sem arriscar o OTA.
- Perto do limite da flash, veja [Reduzir o uso da flash](#reduzir-o-uso-da-flash).

## Criptografia da API

Criptografa a comunicação com o Home Assistant. Muito recomendada, principalmente com [alarme](alarm.md).

```yaml
substitutions:
  api_encryption_key: !secret api_encryption_key_painel_1
```

Use uma chave por painel. Uma chave nova pode ser gerada na página da [API nativa do ESPHome](https://esphome.io/components/api/#configuration-variables).

> [!IMPORTANT]
> Mudar a criptografia pode quebrar a conexão: aí é preciso remover o painel da integração ESPHome e adicionar de novo.

## Criptografia do OTA

Criptografa o OTA com a mesma chave da API: protege a imagem do firmware (que contém a senha do Wi-Fi e a chave) e autentica
quem manda a atualização, sem precisar de senha. Exige a criptografia da API.

```yaml
substitutions:
  api_encryption_key: !secret api_encryption_key_painel_1
  ota_encryption: true
```

> [!IMPORTANT]
> Depois disso o painel recusa OTA sem a chave. Perdida a chave, só gravando pelo cabo.

Como chegar lá:

- **Painel novo, gravado pelo cabo:** ponha as linhas acima antes da primeira gravação.
- **Painel com `ota_password` vazio:** o firmware atual precisa oferecer a criptografia (o log mostra
  `Encryption: offered, plaintext accepted`). Se não mostrar, instale uma vez com `ota_encryption: false` e depois com `true`.
- **Painel com senha de OTA:** ponha `ota_encryption: true` e mantenha o `ota_password` atual por uma instalação; depois
  deixe `ota_password` vazio.

Ao final, o log mostra `Encryption: required`.

### Senha do OTA

Prefira a criptografia. Para usar só senha:

```yaml
substitutions:
  ota_password: !secret ota_password
```

Para trocar uma senha existente, mantenha a atual em `ota_password`, instale uma vez com este trecho e depois apague o trecho e
ponha a senha nova em `ota_password` (não funciona com `ota_encryption`):

```yaml
esphome:
  on_boot:
    - priority: 601.0
      then:
        - lambda: |-
            id(ota_std).set_auth_password("Senha nova");
```

## Servidor web

```yaml
web_server:
  auth:
    username: !secret web_server_username
    password: !secret web_server_password
```

Usa bastante memória.

## Sem o Home Assistant

Sem o Home Assistant, o painel não abre páginas que dependem dele: volta para a página principal (e acorda nela, se a página de
acordar depender do Home Assistant). Funcionam sem ele as páginas de botões (com os estados guardados), o resumo (o card 1 passa a
mostrar o sensor do painel), as configurações, o QR code e a página do clima com o termostato embutido.

Depois de um reinício sem o Home Assistant, o painel espera cerca de um minuto e termina a partida com as configurações guardadas.
Quando o Home Assistant volta, ele pede as configurações ao blueprint de novo.

Para tocar um som quando algo é recusado por falta do Home Assistant:

```yaml
substitutions:
  page_unavailable_sound: true
  tone_page_unavailable: "unavailable:d=16,o=5,b=160:a5,e5"  # Opcional
```

## Servidor de hora (SNTP)

Por padrão a hora vem do Home Assistant; sem ela (por exemplo depois de uma queda de energia com o Home Assistant fora),
o relógio mostra `--:--`. Servidores de hora só precisam do Wi-Fi e trazem a hora antes do Home Assistant:

```yaml
substitutions:
  # O roteador e, de reserva, o NTP Pool
  sntp_servers: "192.168.0.1;0.pool.ntp.org;1.pool.ntp.org"
```

Prefira um servidor na sua rede (muitos roteadores têm). Servidores públicos estão na internet (veja [Rede](network.md#internet)).
Até o Home Assistant conectar, a hora usa o fuso detectado na compilação; se for outro, veja [Fuso horário](#fuso-horário).

> [!IMPORTANT]
> Se você trocou o `time_provider` para `platform: sntp`, troque por `sntp_servers`. Os dois juntos falham na compilação.

## Fuso horário

```yaml
time:
  - id: !extend time_provider
    timezone: "America/Sao_Paulo"
```

## Sensor de tela acesa

```yaml
binary_sensor:
  - name: Display state
    id: display_state
    platform: template
    lambda: |-
      return (current_page_id != get_page_id("screensaver"));
```

## Brilho atual

```yaml
sensor:
  - id: current_brightness
    name: Display Current brightness
    platform: nextion
    variable_name: dim
    precision: 0
    accuracy_decimals: 0
    unit_of_measurement: "%"
    icon: mdi:brightness-percent
    internal: false
    disabled_by_default: false
```

## Botões de dormir e acordar

```yaml
button:
  - name: Sleep
    id: force_sleep
    platform: template
    icon: mdi:sleep
    on_press:
      then:
        - script.execute: go_sleep
  - name: Wake-up
    id: force_wake_up
    platform: template
    icon: mdi:alarm
    on_press:
      then:
        - script.execute:
            id: wakeup
            reset_timer: true
```

## Acordar pelos botões físicos

Por padrão, um toque num botão físico com a tela apagada só manda o evento ao Home Assistant. Para acordar a tela também:

```yaml
substitutions:
  wakeup_with_button_press: true
  wakeup_with_button_press_dimmed: true  # Opcional: acorda no brilho reduzido
```

Funciona no próprio painel, sem a ação `wake_up`. Com o brilho reduzido, um toque na tela volta ao brilho normal.

## Sono profundo

O painel dorme 7 horas a partir das 23h (tela apagada e sem Wi-Fi); o botão esquerdo acorda:

```yaml
deep_sleep:
  wakeup_pin:
    number: 14  # 14 é o botão esquerdo, 27 o direito
    allow_other_uses: true
  wakeup_pin_mode: INVERT_WAKEUP

binary_sensor:
  - id: !extend left_button
    pin:
      allow_other_uses: true

time:
  - id: !extend time_provider
    on_time:
      - hours: 23
        minutes: 0
        seconds: 0
        then:
          - deep_sleep.enter:
              sleep_duration: 7h
```

## Ações agendadas

Agendamentos no próprio painel funcionam sem Wi-Fi e sem o Home Assistant:

```yaml
time:
  - id: !extend time_provider
    on_time:
      - hours: 7
        minutes: 30
        seconds: 0
        then:
          - switch.turn_on: relay_1
      - hours: 23
        minutes: 30
        seconds: 0
        then:
          - switch.turn_off: relay_1
```

Com o [addon PID](addon_climate.md), dá para agendar o termostato com `climate.control` no `thermostat_embedded`.

## Presets do clima

Com o [addon PID](addon_climate.md) dual:

```yaml
climate:
  - id: !extend thermostat_embedded
    default_preset: "Home"
    preset:
      - name: "Off"
        default_target_temperature_low: ${temp_min} ${temp_units}
        mode: "off"
      - name: Home
        default_target_temperature_low: 21 ${temp_units}
        mode: "heat"
      - name: Away
        default_target_temperature_low: 16.5 ${temp_units}
        mode: "heat"
```

## Scripts dos botões físicos

Cada evento dos botões físicos tem um script que pode ser estendido:
`button_left_press_short`, `button_left_press_long`, `button_left_press_double`, `button_left_release`
e os mesmos com `right`. Exemplo: controlar uma persiana Shelly direto quando o Home Assistant está fora:

```yaml
http_request:

script:
  - id: !extend button_left_press_long
    then:
      - if:
          condition:
            - not:
                api.connected:
          then:
            - http_request.get:
                url: http://192.168.1.100/roller/0?go=open
  - id: !extend button_left_release
    then:
      - if:
          condition:
            - not:
                api.connected:
          then:
            - http_request.get:
                url: http://192.168.1.100/roller/0?go=stop
```

## Toque duplo nos botões físicos

Cada botão físico pode mandar o toque duplo como evento próprio:

| Gesto | `command` do evento `button_click` | Quando |
| --- | --- | --- |
| Toque | `short_click` | Um toque, solto antes de outro começar |
| Toque duplo | `double_click` | Dois toques seguidos |
| Segurar | `long_click` | Com o botão segurado por 0,8 s |

O blueprint tem uma ação para cada gesto. O toque duplo é ligado por botão:

```yaml
substitutions:
  hw_button_left_double_click: true
  # hw_button_right_double_click: true
  multi_click_press: 500ms  # Opcional: toque mais longo que ainda conta como toque
  multi_click_gap: 300ms    # Opcional: intervalo entre os dois toques
```

**O custo:** com a opção, todo toque simples naquele botão atrasa `multi_click_gap` (0,35 s), porque o painel espera um possível
segundo toque. `multi_click_press` precisa ficar abaixo dos 0,8 s do segurar.

## Botão de pulso

O relé fica ligado só enquanto o botão está apertado:

```yaml
binary_sensor:
  - id: !extend left_button
    on_click:
      then:
    on_press:
      then:
        - switch.turn_on: relay_1
    on_release:
      then:
        - switch.turn_off: relay_1
```

## Expor o modo local dos relés

Cria interruptores no Home Assistant para ligar e desligar o controle local de cada relé (útil, por exemplo, para cortar a
energia de uma lâmpada inteligente quando a energia está cara):

```yaml
switch:
  - name: Relay 1 Local
    platform: template
    id: relay1_local
    entity_category: config
    internal: false
    optimistic: true
    lambda: |-
      return static_cast<bool>(id(hardware_settings).relay1_local);
    on_state:
      then:
        - lambda: |-
            id(hardware_settings).relay1_local = x;
```

## Intertravamento dos relés

Impede os dois relés de ficarem ligados juntos (por exemplo num motor de persiana). Leia antes as
[observações do ESPHome](https://esphome.io/components/switch/gpio.html#interlocking).

```yaml
switch:
  - id: !extend relay_1
    interlock: [relay_1, relay_2]
    interlock_wait_time: 500ms
  - id: !extend relay_2
    interlock: [relay_1, relay_2]
    interlock_wait_time: 500ms
```

## Relés como paralelo (three-way)

Os dois relés viram uma chave de duas posições (SPDT), como num interruptor paralelo (three-way): o painel substitui o interruptor
ligado à fase, e a luz continua funcionando nas duas pontas sem Wi-Fi e sem o Home Assistant. Os relés ficam sempre em estados opostos.

```yaml
switch:
  - id: !extend relay_1
    on_state:
      then:
        - lambda: |-
            relay_2->control(not x);
            global_preferences->sync();
  - id: !extend relay_2
    on_state:
      then:
        - lambda: |-
            relay_1->control(not x);
            global_preferences->sync();
```

Ponha os relés em controle local no blueprint para os botões funcionarem sem o Home Assistant.
`global_preferences->sync()` grava o estado na hora, o que gasta a flash se os relés mudarem muitas vezes por minuto.

> [!WARNING]
> Isso muda o comportamento, não a ligação elétrica: confira a instalação com um eletricista.
> Não use com nada que precise dos dois relés desligados ao mesmo tempo (como motores).

## Reiniciar segurando o botão

```yaml
binary_sensor:
  # Segurar o esquerdo por 15 s reinicia a tela
  - id: !extend left_button
    on_multi_click:
      - timing:
          - ON for at least 15.0s
        invalid_cooldown: ${invalid_cooldown}
        then:
          - switch.turn_off: screen_power
          - delay: 5s
          - switch.turn_on: screen_power
          - delay: 2s
          - lambda: disp1->soft_reset();
  # Segurar o direito por 15 s reinicia o painel
  - id: !extend right_button
    on_multi_click:
      - timing:
          - ON for at least 15.0s
        invalid_cooldown: ${invalid_cooldown}
        then:
          - button.press: restart_nspanel
```

## Reduzir o uso da flash

Economiza cerca de 55 kB, ao custo de logs de travamento menos detalhados:

```yaml
esp32:
  framework:
    advanced:
      assertion_level: SILENT
```

Não use `assertion_level: DISABLE`.

## Compilar em máquinas fracas

Em máquinas com pouca memória (Raspberry Pi 3, menos de 2 GB):

```yaml
esphome:
  compile_process_limit: 1
```

## Framework

O projeto usa o `esp-idf`, que gasta menos memória. O `arduino` não é mais suportado.
Trocar de framework muda a tabela de partições, então exige gravar pelo cabo.

## Tabela de partições pelo OTA

Painéis instalados há muito tempo, ou vindos do Tasmota, podem ter uma tabela de partições antiga, com a NVS pequena (20 KB em vez de 448 KB).
Desde o ESPHome 2026.5 dá para atualizar a tabela pelo OTA, sem abrir o painel.

> [!CAUTION]
> Mantenha o painel ligado durante a atualização (menos de 15 s). Se a energia cair, só volta pelo cabo.
> **Tudo o que está guardado no painel é apagado** (calibração, brilho, estado dos relés); o blueprint manda as páginas de novo.

1. Libere a atualização e instale o firmware:

   ```yaml
   ota:
     - id: !extend ota_std
       allow_partition_access: true
   ```

2. Pela linha de comando do ESPHome:

   ```bash
   esphome compile seu-painel.yaml
   esphome upload --partition-table seu-painel.yaml
   ```

3. Tire o `allow_partition_access` e instale de novo.

No add-on do ESPHome no Home Assistant, os comandos rodam dentro do container
(`docker exec -it -w /config/esphome $(docker ps -q -f name=esphome) bash`, por um terminal com o modo de proteção desligado).
Mais detalhes na [documentação do ESPHome](https://esphome.io/components/ota/esphome/).
