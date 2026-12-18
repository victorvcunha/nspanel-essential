# Addon: termostato PID

Este addon transforma o painel num termostato que controla os relés com um controlador PI e PWM lento,
usando o sensor de temperatura do próprio painel. Serve para sistemas lentos, de muita massa térmica,
como piso aquecido a água: em vez de abrir a válvula até atingir a temperatura (e passar do ponto enquanto o
contrapiso continua soltando calor), o controlador abre a válvula por uma fração de cada ciclo, na medida da demanda.

A regulação roda inteira no painel e continua funcionando sem Wi-Fi e sem o Home Assistant.

> [!NOTE]
> Os addons de termostato liga/desliga do NSPanel Easy (`climate_heat`, `climate_cool`, `climate_dual` e `climate_backup`)
> não existem no NSPanel Essential. Para um termostato liga/desliga, use o
> [Generic Thermostat](howto.md#termostato-do-home-assistant-com-os-relés) do Home Assistant.

## Atenção

1. Cada relé do NSPanel aguenta 2 A: 150 W por canal e 300 W no total em 110 V; 300 W por canal e 600 W no total em 220 V.
   Não ligue cargas maiores direto no relé.
2. É preciso definir a temperatura desejada na entidade `climate` (no Home Assistant ou na página do clima no painel).

## Variantes

<!-- markdownlint-disable MD013 -->
| Pacote | Temperaturas | Aquecer/resfriar | Relés |
| :- | :-: | :- | :- |
| `nspanel_esphome_addon_climate_pid_single.yaml` | Uma | Escolha central, por uma entidade do Home Assistant (por exemplo junto com a bomba de calor) | Um relé (`valve_relay`) para aquecer e resfriar |
| `nspanel_esphome_addon_climate_pid_dual.yaml` | Duas (mínima/máxima) | No painel, pelo modo do termostato (`heat`, `cool`, `heat_cool`) | Um relé para cada (`heater_relay`, `cooler_relay`) |
<!-- markdownlint-enable MD013 -->

> [!IMPORTANT]
> Use **só um** dos dois pacotes (isso é conferido na compilação). Eles já incluem a base do clima.

## Instalação

Acrescente o pacote à lista `files:` do YAML do painel:

```yaml
substitutions:
  # ...
  valve_relay: "1"  # Relé das válvulas: "1" ou "2"

packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - nspanel_esphome_addon_climate_pid_single.yaml
      # - nspanel_esphome_addon_climate_pid_dual.yaml
```

O addon cria a entidade do termostato (`climate.<painel>_thermostat`) na página do dispositivo.
Escolha essa entidade em **Main climate Entity** no [blueprint](blueprint.md#climate-entity): assim o toque no card 1 do
resumo abre a página do termostato. Se o ID da entidade não terminar em `_thermostat` (por exemplo depois de renomear),
escolha-a também em **Embedded thermostat - Entity override**.

## Como funciona

- O termostato embutido (`thermostat_embedded`) continua sendo a interface e guarda a temperatura desejada, então a página
  do clima e o blueprint funcionam como sempre. Ele só aciona o relé fictício `relay_0`.
- Dois controladores PID internos (aquecer e resfriar) fazem o controle de verdade e são sincronizados com o termostato a
  cada `pid_sync_interval` segundos.
- A saída do controlador (0–100 %) vira ciclos liga/desliga do relé. Cada pulso dura no mínimo `pid_min_on_time` e cada pausa
  no mínimo `pid_min_off_time`: um pulso mais curto é pulado e uma pausa mais curta mantém o relé ligado.
  A saída é lida no começo de cada ciclo, então uma mudança no meio do ciclo nunca corta um pulso nem liga o relé duas vezes.
  Desligar o cômodo, mudar o modo e o boost valem na hora.
- Os controladores usam a mesma temperatura do termostato (veja [Fonte da temperatura](#fonte-da-temperatura)).
- Com um controlador parado, o termo integral é mantido; ele também é gravado na memória a cada 30 minutos e volta depois de um reinício.
- *Dual:* aquecer e resfriar nunca rodam juntos. Se os dois pedirem, ganha o que tem a temperatura mais longe do alvo.
  `heater_relay` e `cooler_relay` precisam ser relés diferentes.
- *Single:* o termostato oferece `off` e `heat`, que significam "cômodo desligado/ligado". Se o sistema aquece ou resfria vem de
  `pid_mode_entity` e fica gravado na memória, para valer sem o Home Assistant. Ao mudar o modo, os termos integrais são zerados
  e a válvula fecha antes do outro controlador assumir. O ícone da página do clima mostra fogo (aquecer) ou floco de neve (resfriar).

> [!IMPORTANT]
> Sem o Home Assistant o painel reinicia depois de `api: reboot_timeout` (60 min neste projeto); sem Wi-Fi, depois de
> `wifi: reboot_timeout` (15 min no ESPHome). Cada reinício interrompe a regulação por pouco tempo e encerra o boost.
> Cabeças termostáticas de radiador, se houver, precisam ficar bem acima da temperatura desejada, senão dois controladores brigam.
> Os relés usados pelo PID precisam ser só dele: um botão físico ligado ao mesmo relé briga com o PWM.

> [!WARNING]
> O PID foi feito para acionar **atuadores de válvula de zona**, não a fonte de calor. Não ligue o relé na entrada de demanda
> de uma caldeira ou bomba de calor: os ciclos de PWM ligam e desligam várias vezes por hora e desgastam compressores e queimadores.
> O sistema precisa aguentar todas as zonas fechadas ao mesmo tempo (bypass, válvula de alívio ou tanque de reserva).
> Cada ciclo entre 0 e 100 % aciona o relé duas vezes: até 144 vezes por dia com o período padrão de 20 minutos.

> [!CAUTION]
> Resfriar pelo piso faz superfícies abaixo do ponto de orvalho acumularem condensação, o que estraga o piso e a construção.
> O PID não monitora o ponto de orvalho. Resfriamento exige proteção de ponto de orvalho no próprio sistema (bomba de calor ou coletor).
> Não resfrie pelo piso em cômodos úmidos, como banheiros e cozinhas.

## Fonte da temperatura

Por padrão, o termostato usa o sensor do próprio painel, com a correção de temperatura da página do dispositivo.
Esse sensor marca mais que o real, porque o painel esquenta. Escolha uma
[referência de calibração](blueprint.md#nspanel-temperature-sensor---calibration-reference) no blueprint para corrigir sozinho.

Se a referência fica em outro ponto do cômodo e você quer que o termostato siga ela, ligue
**Embedded Thermostat - Regulate on the Calibration Reference** no blueprint. O termostato volta para o sensor calibrado do painel quando
a referência fica sem valor, quando o Home Assistant cai por mais de `api_stale_grace_period` (30 s), quando a referência não muda há
2 horas (`temp_reference_max_age`) ou quando ela difere mais de 10 °C (18 °F) do sensor do painel.

## Opções

Além de `temp_units`, `temp_min`, `temp_max`, `target_low`, `target_high` e das histereses (`heat_deadband`, `heat_overrun`,
`cool_deadband`, `cool_overrun`, que no modo PID só afetam a atividade mostrada na tela):

<!-- markdownlint-disable MD013 -->
| Substitution | Pacote | Padrão | O que faz |
| :- | :-: | :-: | :- |
| `valve_relay` | single | `1` | Relé das válvulas, para aquecer e resfriar. |
| `heater_relay` / `cooler_relay` | dual | — | Relés de aquecer e de resfriar. |
| `pid_mode_entity` | single | `input_select.climate_mode` | Entidade com o modo central. |
| `pid_mode_heat_state` / `pid_mode_cool_state` | single | `Heat` / `Cool` | Estados dessa entidade que escolhem aquecer e resfriar. |
| `pid_kp` | ambos | `0.3` | Ganho proporcional (`0.3` = 30 % por kelvin). Só vale na primeira partida. |
| `pid_tn` | ambos | `180` | Tempo integral, em minutos. Só vale na primeira partida. |
| `pid_kd` | ambos | `0.0` | Termo derivativo; deixe em 0 em sistemas lentos. |
| `pid_deadband` | ambos | `0.25` | Faixa morta em kelvin em volta do alvo. Só vale na primeira partida. |
| `pwm_period` | ambos | `1200` | Ciclo do PWM em segundos. Só vale na primeira partida. |
| `pid_min_on_time` / `pid_min_off_time` | ambos | `180` | Tempo mínimo ligado/desligado do relé, em segundos (de `pid_min_time_limit` a 900). |
| `pid_min_time_limit` | ambos | `60` | Limite inferior dos dois tempos mínimos. |
| `pid_starting_integral` | ambos | `0.0` | Termo integral na primeira partida (0 a 1), para acomodar mais rápido. |
| `pid_sync_interval` | ambos | `10` | Segundos entre as sincronizações termostato → controladores. |
| `pid_sample_interval` | ambos | `30` | Segundos entre os cálculos dos controladores. |
| `pid_boost_duration` | single | `30` | Duração do boost, em minutos. Só vale na primeira partida. |
| `pid_boost_value` | single | `""` | Valor da página do clima (`value01` a `value04`) que mostra o tempo restante do boost. Deixe o mesmo valor vazio no blueprint. |
| `pid_comfort_entity` / `pid_eco_entity` | single | `input_number.climate_comfort` / `..._eco` | Entidades com as temperaturas dos presets Conforto e Eco. |
| `pid_comfort_temp` / `pid_eco_temp` | single | `21`/`18` °C | Temperaturas dos presets até as entidades informarem um valor. |
| `pid_preset_buttons` | single | `true` | Conforto e Eco como botões na página do clima, em vez da lista de presets. |
| `pid_number_mode` | ambos | `box` | Como os números aparecem no Home Assistant: `box` ou `slider`. |
| `pid_name_*` | ambos | nomes em inglês | Nomes das entidades (por exemplo para traduzir ou manter IDs). |
<!-- markdownlint-enable MD013 -->

## Entidades

Depois da primeira partida, os parâmetros vêm destas entidades (com `restore_value`), e mudanças valem na hora, sem regravar:

| Entidade | O que é |
| :- | :- |
| PID kp, PID Tn, PID PWM period, PID Deadband | Parâmetros de ajuste. |
| PID Reset integral | Botão que zera os termos integrais. |
| PID Heat output / PID Cool output | Saída dos controladores (0–100 %), diagnóstico. |
| PID Heat integral / PID Cool integral | Termos integrais, diagnóstico. |
| PID Operating mode | *Single:* modo em uso no painel. |
| PID Boost, PID Boost duration, PID Boost end | *Single:* boost, duração e fim do boost em andamento. |

Os tempos mínimos não aparecem no Home Assistant de propósito: valores curtos demais estragam atuadores.
Quem entende o risco pode expô-los na área de personalização:

```yaml
number:
  - id: !extend pid_tuning_min_on_time
    internal: false
    restore_value: true
  - id: !extend pid_tuning_min_off_time
    internal: false
    restore_value: true
```

## Boost (single)

O interruptor **PID Boost** abre a válvula toda por **PID Boost duration** minutos, ignorando o controlador
(no modo resfriar, resfria no máximo). Na página do clima, um botão de foguete liga e desliga o boost.
Desligar o interruptor encerra antes; ligar de novo reinicia a contagem. O boost é ignorado com o cômodo desligado e
termina quando o cômodo desliga ou o modo muda. O sensor **PID Boost end** mostra o fim como contagem regressiva.

## Presets (single)

O pacote single oferece os presets **Comfort**, **Eco** e **Off**. Na página do clima, Conforto (sofá) e Eco (folha) são
botões; cada um fica destacado enquanto a temperatura desejada é igual à dele. Conforto e Eco ligam o cômodo e ajustam a
temperatura para o valor de `pid_comfort_entity` ou `pid_eco_entity`, que fica gravado para valer sem o Home Assistant.

O pacote dual tem os presets `Off` e `Home`. Para criar outros, veja [Presets do clima](customization.md#presets-do-clima).

## Ajuste fino

A cada `pid_sample_interval`, o controlador calcula a saída somando duas partes:

- **Proporcional (`kp`):** reage à diferença atual. Com `kp` 0,3, um cômodo 1 K abaixo do alvo soma 30 %.
- **Integral (`Tn`):** acumula a diferença ao longo do tempo e, acomodado, representa a carga básica do cômodo.

A saída vira o tempo ligado de cada ciclo: 25 % de um ciclo de 20 minutos deixa o relé 5 minutos ligado e 15 desligado.

| Entidade | Aumente quando | Diminua quando |
| :- | :- | :- |
| PID kp | O cômodo demora muito para chegar ao alvo. | A temperatura oscila em volta do alvo ou a saída salta. |
| PID Tn | O cômodo passa do ponto e oscila devagar, em horas. | Uma diferença persistente demora muito para sumir. |
| PID PWM period | O relé deve ligar menos vezes, ou os atuadores são lentos. | O sistema reage rápido, como radiadores. |
| PID Deadband | A saída reage nervosa a pequenas variações. | A temperatura deve ficar mais justa. |

Os padrões servem para piso aquecido em contrapiso (`kp` 0,3, `Tn` 180 min, ciclo de 20 min). Radiadores costumam ir melhor
com `kp` 0,6, `Tn` 50 min e ciclo de 10 min. Mude um valor por vez, de 30 % a 50 %, e espere um dia.
Use **PID Reset integral** só depois de uma mudança grande (curva de aquecimento nova, por exemplo).

## Exemplos

### Uma temperatura, modo central

No Home Assistant:

```yaml
input_select:
  climate_mode:
    name: Modo do clima
    options:
      - Heat
      - Cool
```

No painel:

```yaml
substitutions:
  valve_relay: "1"
  pid_mode_entity: input_select.climate_mode

packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - nspanel_esphome_addon_climate_pid_single.yaml
```

### Duas temperaturas (radiadores)

```yaml
substitutions:
  heater_relay: "1"
  cooler_relay: "2"
  pid_kp: "0.6"
  pid_tn: "50"
  pwm_period: "600"

packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - nspanel_esphome_addon_climate_pid_dual.yaml
```

O pacote single também funciona com o blueprint [Advanced Heating Control](https://github.com/panhans/HomeAssistant):
use o modo `heat` no AHC e aponte `pid_comfort_entity`/`pid_eco_entity` para os mesmos `input_number` de conforto e eco do AHC.
