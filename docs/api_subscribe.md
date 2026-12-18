# Assinaturas da API

As assinaturas fazem o painel receber o estado das entidades direto do Home Assistant, pela API do ESPHome, em vez de uma
automação reagir a cada mudança e mandar o resultado ao painel.

O blueprint continua decidindo *qual* entidade vai em *qual* componente. Registrado isso, o Home Assistant manda as mudanças de
estado direto ao painel, que desenha sozinho: sem rodar automação, sem rastreamento, sem entrada no diário de bordo.
É assim que funcionam as páginas de botões, os cards do resumo, os botões personalizados da página do clima, os sensores de
acordar e a referência de calibração.

## Por que existe

Sem assinaturas, cada mudança de estado de cada entidade mostrada dispara a automação do blueprint: milhares de execuções por dia
num painel com um sensor de presença agitado e algumas luzes. Com assinaturas, a automação roda uma vez por sessão.

## Como funciona

### Vínculos

Um **vínculo** liga uma entidade a um componente:

| Campo | Para quê |
| --- | --- |
| `page` | Página do componente, por exemplo `buttonpage01` |
| `component` | Componente da página, por exemplo `button01` |
| `entity` | O `entity_id` a acompanhar |
| `attribute` | Um atributo no lugar do estado; vazio usa o estado |
| `device_class` | Escolhe o ícone por domínio, classe e estado |
| `inverted` | Mostra o componente com a entidade inativa |

Os vínculos ficam guardados na partição NVS do painel. A aparência (ícones e cores) não fica guardada: chega a cada envio.

Um vínculo com `attribute` recebe só esse atributo, nunca o estado (é assim que o card 2 lê `temperature` de uma entidade de tempo
e o card 1 lê `current_temperature` de um `climate`). Um atributo que existe mas está vazio chega como `None`; um atributo ausente
não é mandado, e o painel fica com o último valor.

### Ciclo

1. **Partida.** Antes da API conectar, o painel carrega os vínculos guardados e registra uma assinatura por vínculo.
   Vínculos de `climate` assinam também o atributo `hvac_action`, a não ser que já usem outro atributo.
2. **Conexão.** O Home Assistant manda o estado atual de todas as entidades assinadas.
3. **Envio.** O blueprint chama `api_subscribe` uma vez por componente e fecha com `api_subscribe_end`, informando quantos mandou.
   Todas as chamadas levam o mesmo `push_id`.
4. **Gravação.** Se o conjunto recebido for diferente do guardado, o painel grava e reinicia. Se for igual (o normal a cada reconexão),
   nada acontece. Se a gravação falhar, o painel **não** reinicia: fica com os vínculos carregados na partida.
5. **Uso.** O Home Assistant manda as mudanças e o painel desenha.

### Por que reiniciar

O ESPHome só manda pedidos de assinatura ao Home Assistant logo depois da conexão. Como o blueprint só pode mandar os vínculos depois
de conectar, um vínculo novo não vale na mesma sessão: o painel grava e reinicia para registrá-lo a tempo na partida seguinte.
É uma limitação do ESPHome.

Por isso, **mudar as entidades vinculadas no blueprint reinicia o painel uma vez**. Mudar só a aparência (ícone, cor, nome) não reinicia.

## Opções

O pacote `nspanel_esphome_api_subscribe.yaml` já vem no pacote padrão e liga `api: homeassistant_states: true`.

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| --- | --- | --- |
| `api_subscribe_max` | `128` | Máximo de vínculos. |
| `api_subscribe_entity_len` | `96` | Tamanho máximo de um `entity_id`, com o terminador (32 a 255). Um `entity_id` maior não é vinculado; o log diz o tamanho necessário. |
| `api_subscribe_debounce` | `10s` | Silêncio depois do último vínculo antes de reiniciar. |
| `api_subscribe_timeout` | `120s` | Tempo sem o marcador de fim antes de gravar sem conferir. |
| `api_icon_names_block` | `400` | Nomes de ícones pedidos por bloco (1 a 1000). |
| `api_icon_names_timeout` | `5s` | Espera por um bloco antes de pedir de novo. |
| `api_icon_names_retries` | `3` | Tentativas por bloco antes de desenhar os ícones pelo domínio. |
| `api_icon_names_spread_ms` | `30000` | Fim da janela (ms) em que os painéis espalham o primeiro pedido. `0` pede na hora. |
| `api_icon_names_spread_min_ms` | `0` | Início dessa janela (ms). |
| `api_icon_names_pause_ms` | `1000` | Pausa (ms) entre blocos, dobrada a cada nova tentativa. |
| `api_subscribe_wipe_nvs_on_failure` | `false` | Apaga todo o armazenamento e reinicia quando não consegue gravar os vínculos. Leia [isto](#limpar-o-armazenamento-automaticamente) antes. |
<!-- markdownlint-enable MD013 -->

**Espalhar os painéis.** O blueprint informa a cada painel quantos painéis existem e a posição dele. Cada painel faz o primeiro pedido
na sua vez dentro da janela (com 3 painéis e os padrões: 0, 10 e 20 s). Para escolher a ordem, use `panel_order` em cada painel
(`0` primeiro).

## Ações

### `api_subscribe`

Registra um vínculo.

<!-- markdownlint-disable MD013 -->
| Parâmetro | Tipo | O que é |
| --- | --- | --- |
| `push_id` | texto | Identificador do envio, igual em todas as chamadas de um envio, até 23 caracteres. Veja [Identificador do envio](#identificador-do-envio). |
| `page` | texto | Página: `wakeup`, `calibration`, `buttonpage01` a `buttonpage04`, `climate` e `entitypage01` têm quem desenhe. |
| `component` | texto | Componente, por exemplo `button01` ou `card03`. |
| `entity` | texto | O `entity_id`. |
| `attribute` | texto | Atributo a acompanhar; vazio para o estado. |
| `device_class` | texto | `device_class` da entidade; vazio se não tiver. |
| `icon_on` / `icon_off` | texto | Código do ícone ativo/inativo; vazio resolve no painel. |
| `color_on` / `color_off` | lista de inteiros | Cor RGB ativa/inativa. |
| `inverted` | verdadeiro ou falso | Mostra o componente com a entidade inativa. |
| `icon_name` | texto | Ícone pelo nome (`mdi:lamp`), usado quando `icon_on` está vazio. |
<!-- markdownlint-enable MD013 -->

> [!IMPORTANT]
> Um envio substitui **todos** os vínculos. Chamar `api_subscribe` sozinho, fora de um envio completo, apaga os outros.

### `api_subscribe_end`

Fecha o envio: `push_id` (texto) e `count` (inteiro, quantos `api_subscribe` foram feitos).
Se a contagem não bater, o envio é descartado e os vínculos anteriores continuam valendo.
Vínculos além de `api_subscribe_max` são contados mas não guardados; o log diz quais ficaram de fora.

### `api_subscribe_icon_names`

Manda um bloco de nomes de ícones MDI, para o painel converter um nome (`icon_name`, ou o atributo `icon` de uma entidade nas páginas
de botões) no código do ícone. Os nomes vêm na ordem dos códigos: o nome na posição *n* é o ícone `U+E000 + n`.
Fica na PSRAM, não é gravado e não causa reinício.

O painel pede os blocos sozinho, com o evento `icon_names_request` (campos `start` e `count`), um de cada vez.

| Parâmetro | Tipo | O que é |
| --- | --- | --- |
| `start` | inteiro | Posição do primeiro nome do bloco. |
| `total` | inteiro | Quantos nomes a lista tem ao todo. |
| `names` | texto | Os nomes do bloco, separados por vírgula, sem `mdi:`. |

### Identificador do envio

O painel compara os `push_id` como texto para saber qual envio começou por último: um mais novo substitui o que está chegando, e chamadas
com um mais velho são ignoradas. Use um valor que ordene pelo horário e tenha uma letra (para o Home Assistant não converter em número):

```yaml
push_id: '{{ utcnow().strftime("%Y%m%dT%H%M%S%f") }}'
```

Calcule uma vez por envio e mande o mesmo valor em todas as chamadas, inclusive no `api_subscribe_end`.

## Páginas de botões

Cada botão tem um vínculo da entidade no componente `buttonNN` e vínculos opcionais no mesmo componente com um sufixo:

| Componente | Vincula | Para quê |
| --- | --- | --- |
| `buttonNN` | O estado da entidade | Fundo ligado, ícone, cor, disponibilidade |
| `buttonNN:v` | Um atributo de valor, ou `last_triggered` de automações e scripts | O valor abaixo do ícone |
| `buttonNN:c` | `rgb_color` (luzes) ou `action` (umidificadores) | A cor do ícone |
| `buttonNN:s` | O estado da State Indicator Entity | O fundo ligado, no lugar do estado da entidade |
| `buttonNN:i` | O atributo `icon` da entidade | Ícone que muda com o tempo |

O atributo de valor é `brightness` (luzes), `percentage` (ventiladores), `current_position` (persianas), `current_temperature` (climas)
e `current_humidity` (umidificadores).

O que não é vínculo chega uma vez por sessão com `buttons_setup`, uma chamada por página (fica na PSRAM, sem reinício):

| Parâmetro | Tipo | O que é |
| --- | --- | --- |
| `page` | texto | Página, por exemplo `buttonpage01`. |
| `page_label` | texto | Título (não aparece no NSPanel Essential). |
| `labels` | lista de textos | Nomes dos botões, na ordem. |
| `state_values` | lista de textos | State Values, na ordem; vazio usa o liga/desliga padrão. |
| `confirm` | inteiro | Botões que pedem confirmação (bit 0 = `button01`). |
| `icon_font` | inteiro | Fonte dos ícones. |
| `temperature_unit` | texto | Unidade depois da temperatura de um clima. |

## Resumo

Os cards do resumo (`entitypage01`) usam estes componentes:

| Componente | Vincula | Para quê |
| --- | --- | --- |
| `card01:t` | Sensor de temperatura, ou `current_temperature` de um `climate` | Valor do card 1 (sem ele, o sensor do painel) |
| `card01:d` | A entidade climática principal | Toque no card 1 abre os detalhes dela |
| `card02:w` | A entidade de tempo | Ícone e condição em português do card 2 |
| `card02:t` | Sensor de temperatura, ou `temperature` da entidade de tempo | Valor do card 2 |
| `card03` a `card08` | A entidade da linha | Destaque **ativo** |
| `card03:a` a `card08:a` | A entidade da linha | Destaque **alerta** |
| `card03:d` a `card08:d` | A entidade da linha | Toque abre os detalhes, pelo script `entity_details_open` |

O painel classifica o estado como nas outras assinaturas (valor numérico ≤ 0 é inativo) e escreve `entitypage01.destaque`.
Sem `:d`, o toque vai ao Home Assistant como evento `button_click`.

## Classificação do estado

Cada estado recebido cai numa de quatro categorias:

| Categoria | Normal | Invertido |
| --- | --- | --- |
| Ativo | Mostra | Esconde |
| Inativo | Esconde | Mostra |
| Transição | Mostra | Mostra |
| Não reconhecido (`unavailable`, `unknown`, `none`...) | Esconde | Esconde |

<!-- markdownlint-disable MD013 -->
| Domínio | Ativo | Transição | Inativo |
| --- | --- | --- | --- |
| `alarm_control_panel` | `armed_*`, `triggered` | `arming`, `pending`, `disarming` | `disarmed` |
| `climate` | `heat`, `heating`, `cool`, `cooling`, `heat_cool`, `dry`, `drying`, `fan`, `fan_only`, `auto` | — | `off`, `idle` |
| `cover` | `open` | `opening`, `closing` | `closed` |
| `lock` | `unlocked`, `open`, `jammed` | `locking`, `unlocking`, `opening` | `locked` |
| `water_heater` | `on`, `eco`, `electric`, `gas`, `heat_pump`, `high_demand`, `performance` | — | `off` |
| `input_number`, `number`, `sensor` | qualquer outro valor usável | — | `off`, `false` |
| os outros | `on`, `true`, `1`, `active`, `home`, `playing` | — | `off`, `false`, `0`, `not_home`, `idle`, `standby`, `paused` |
<!-- markdownlint-enable MD013 -->

Em `climate`, o `hvac_action` tem prioridade quando tem valor: um termostato em `heat` mas parado conta como inativo.

## Aparência

Para `alarm_control_panel`, `climate`, `cover`, `lock` e `water_heater`, o ícone e a cor mudam com o estado e o painel resolve sozinho
(mande os campos de ícone vazios). Um `icon_on`/`icon_off` preenchido tem prioridade; depois vem o `icon_name`.
Os outros domínios usam regras embutidas no firmware (ícone da classe para o estado, depois o padrão do domínio), que funcionam antes do
Home Assistant conectar. A cor é `color_on` ou `color_off`, conforme a classificação.

## Limites

- **Têm quem desenhe:** `buttonpage01` a `buttonpage04`, `entitypage01`, `climate` (botões personalizados `button08` e `button09`),
  `wakeup` (sensores de acordar) e `calibration` (referência de temperatura: componente `temperature` só para calibrar, ou `thermostat`
  para também ser a temperatura do termostato PID). Vínculos para outras páginas são aceitos e guardados, mas nada é desenhado
  (`[no renderer]` no log).
- **Uma mudança de vínculos custa um reinício.** Aparência, inversão e envios iguais não.
- **O painel não grava envios sem conferência indefinidamente:** depois de três envios seguidos sem o marcador de fim, fica com o último
  conjunto bom e registra um erro.

## Problemas

### Nada aparece depois de vincular

Confira os vínculos carregados no log (`dump_config`):

```text
[C][nspanel.api.sub]: Subscriptions
[C][nspanel.api.sub]:   Bindings: 3 of 128
[C][nspanel.api.sub]:   buttonpage01.button01 <- light.sala
[C][nspanel.api.sub]:   entitypage01.card02:w <- weather.casa
[C][nspanel.api.sub]:   entitypage01.card02:t <- weather.casa (temperature)
```

Se o vínculo aparece mas nada é desenhado, nenhum envio trouxe a aparência nesta sessão: reinicie o painel.
Para ver se o valor chega, ponha o log em `VERBOSE` e procure a linha `nspanel.api.sub` do componente.

### Um componente vinculado a um atributo não mostra nada

Confira em **Ferramentas de desenvolvedor** > **Estados** se a entidade tem mesmo o atributo. Um atributo ausente nunca é mandado.

### O painel reinicia a cada reconexão

O conjunto recebido é sempre diferente do guardado. Normalmente os vínculos chegam em ordem diferente a cada envio.

### `Push incomplete` no log

A contagem do marcador de fim não bateu. O envio foi descartado e os vínculos anteriores continuam. Um `entity_id` longo demais é recusado.

### `binding(s) over the limit` no log

O envio tinha mais vínculos que `api_subscribe_max`. Aumente o limite ou vincule menos componentes.

### `refusing to commit` no log

Três envios seguidos sem o marcador de fim. Confira se a automação chama `api_subscribe_end` depois do último vínculo.

### `failed the integrity check` no log

Os vínculos guardados estavam incompletos (por exemplo depois de uma queda de energia durante a gravação). O painel descarta todos e
começa sem vínculos; o blueprint manda de novo quando o Home Assistant conecta.

### `Could not persist` no log

Os vínculos não couberam na partição NVS: o painel roda com os vínculos da partida, que deixam de existir no próximo reinício.
A partição pode estar cheia ou fragmentada. Para limpar, acrescente este botão, instale e aperte **Restart with Factory Default Settings**:

```yaml
button:
  - platform: factory_reset
    name: Restart with Factory Default Settings
```

Isso apaga tudo o que está guardado no painel (calibração, brilho, tempos), não só os vínculos. Se acontecer de novo, a partição é pequena
demais (painéis instalados há muito tempo ou vindos do Tasmota têm `0x5000`): veja
[Tabela de partições pelo OTA](customization.md#tabela-de-partições-pelo-ota). A linha `NVS entries: ... used, ... free of ...` mostra
quanto da partição está ocupado.

#### Limpar o armazenamento automaticamente

```yaml
substitutions:
  api_subscribe_wipe_nvs_on_failure: 'true'
```

Com isso, o painel faz a limpeza sozinho e reinicia quando não consegue gravar os vínculos. Fica desligado por padrão porque apaga
**tudo** o que está guardado no painel. Use só com a [criptografia da API](customization.md#criptografia-da-api): sem ela, qualquer
aparelho da rede poderia provocar essa limpeza. A limpeza acontece no máximo uma vez por partida, para não entrar em ciclo.
