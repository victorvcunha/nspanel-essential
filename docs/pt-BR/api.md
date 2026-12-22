# API

[English](../api.md) · **Português**

Ações que o firmware registra no Home Assistant, para usar em automações e scripts.

## Nome das ações

Os exemplos usam `esphome.<painel>_<ação>`. O nome real vem do nome do dispositivo ESPHome em minúsculas, com espaços trocados
por `_`. Versões novas do Home Assistant usam o `friendly_name` (`"Interruptor da Sala"` → `interruptor_da_sala`); versões antigas
usavam o `name`. Confira em **Ferramentas de desenvolvedor** > **Ações**, procurando pelo nome do painel.

> [!IMPORTANT]
> As ações não validam os parâmetros. Valores errados (por exemplo uma cor que não seja uma lista de três inteiros de 0 a 255)
> podem travar o firmware e reiniciar o painel.

## Lista

<!-- markdownlint-disable MD013 -->
| Ação | O que faz |
| --- | --- |
| [`api_subscribe`, `api_subscribe_end`](#assinaturas-api_subscribe-api_subscribe_end) | Vincula entidades a componentes da tela, que o painel atualiza sozinho. |
| [`api_subscribe_icon_names`](api_subscribe.md#api_subscribe_icon_names) | Manda um bloco de nomes de ícones MDI pedido pelo painel. |
| [`buttons_setup`](api_subscribe.md#páginas-de-botões) | Manda as configurações de uma página de botões. |
| [`component_color`](#cor-de-um-componente-component_color) | Muda a cor do texto de um componente. |
| [`component_text_list`](#texto-de-um-componente-component_text_list) | Muda o texto de um componente, ou manda comandos para a tela. |
| [`component_val`](#valor-de-um-componente-component_val) | Muda o valor numérico de um componente. |
| [`components_visibility`](#mostrar-ou-esconder-componentes-components_visibility) | Mostra ou esconde componentes. |
| [`entity_details_show`](#abrir-os-detalhes-de-uma-entidade-entity_details_show) | Abre a página de detalhe de uma entidade. |
| [`entity_snapshot`](#estado-de-uma-página-de-detalhe-entity_snapshot) | Manda o estado das entidades de uma página de detalhe (uso do blueprint). |
| [`icon`](#ícone-icon) | Muda o ícone, a cor e a visibilidade de um componente de ícone. |
| [`page_alarm`](#página-do-alarme-page_alarm) | Atualiza a página do alarme. |
| [`rtttl_play`](#tocar-um-som-rtttl_play) | Toca uma melodia RTTTL. |
| [`upload_tft`](#gravar-um-tft-upload_tft) | Grava um `.tft` de uma URL. Precisa ser ligada. |
| [`wake_up`](#acordar-wake_up) | Acorda a tela. Precisa ser ligada. |
<!-- markdownlint-enable MD013 -->

O NSPanel Essential não tem as ações `notification_show`, `notification_clear`, `utilities_group_refresh` e `hw_button_state`
do NSPanel Easy.

### Assinaturas: `api_subscribe`, `api_subscribe_end`

Com `api_subscribe_icon_names` e `buttons_setup`, registram vínculos entre entidades do Home Assistant e componentes da tela.
Depois disso, o Home Assistant manda as mudanças de estado direto ao painel, que desenha sozinho, sem rodar automação.
É assim que funcionam as páginas de botões e o resumo. Veja [Assinaturas da API](api_subscribe.md).

### Cor de um componente: `component_color`

- `page` (texto): página do componente; vazio para a página atual ou variáveis globais; `mem` para variáveis de memória tratadas por pacotes.
- `id` (texto): componente.
- `color` (lista de inteiros): cor RGB, por exemplo `[255, 0, 0]`.

```yaml
action: esphome.<painel>_component_color
data:
  page: entitypage01
  id: relogio
  color: [255, 0, 0]
```

### Texto de um componente: `component_text_list`

- `page` (texto): página do componente, ou `mem`.
- `id` (texto): componente.
- `txt_list` (lista de textos): para componentes da tela, só o último item vale.

Destinos `mem` sempre disponíveis:

- `command`: cada item não vazio vai para a tela como um comando Nextion, na ordem. Por exemplo `txt_list: ["page buttonpage02"]`
  abre a página 2 de botões (veja [Abrir uma página](howto.md#abrir-uma-página)).
- `details_overlap`: título e ícone da próxima página de detalhe aberta com `entity_details_show`, no formato
  `[entidade, título, ícone]`, com o ícone como nome MDI (`mdi:<nome>`). Título ou ícone vazios usam os da entidade.
- `popup_select_options`: opções da lista de seleção (até 32, em páginas de 8).

```yaml
action: esphome.<painel>_component_text_list
data:
  page: mem
  id: details_overlap
  txt_list:
    - "light.sala"
    - "Luz de leitura"
    - "mdi:floor-lamp"
```

> [!NOTE]
> Outros destinos `mem` dependem do pacote que os trata (por exemplo `nspanel_esphome_version.yaml` para as versões,
> ou `nspanel_esphome_localization.yaml` para `language`).
> Sem o pacote, a ação é ignorada.

### Valor de um componente: `component_val`

- `page` (texto), `id` (texto) e `val` (inteiro).

```yaml
action: esphome.<painel>_component_val
data:
  page: cover
  id: coverslider
  val: 25
```

### Mostrar ou esconder componentes: `components_visibility`

- `page` (texto), `ids` (lista de textos) e `visible` (verdadeiro ou falso).

Só funciona com a página aberta; com outra página na tela, o comando falha e um erro vai para o log.

```yaml
action: esphome.<painel>_components_visibility
data:
  page: entitypage01
  ids: ["value01", "value02"]
  visible: false
```

### Abrir os detalhes de uma entidade: `entity_details_show`

- `entity` (texto): o `entity_id`. O domínio escolhe a página: `alarm_control_panel`, `button`, `climate`, `cover`, `fan`,
  `humidifier` (na página do aquecedor de água), `input_boolean`, `input_button`, `light`, `media_player`, `switch` e `water_heater`.
- `back_page` (texto): para onde voltar: `home` (a página principal) ou `buttonpage01` a `buttonpage04`. Vazio mantém o destino atual.

```yaml
action: esphome.<painel>_entity_details_show
data:
  entity: light.sala
  back_page: buttonpage01
```

### Estado de uma página de detalhe: `entity_snapshot`

Usada pelo blueprint: manda, em JSON, o estado e os atributos das entidades de uma página de detalhe quando ela abre e a cada mudança.
O painel desenha a página a partir disso. JSON com mais de 8 KB, ou para uma página que já fechou, é ignorado.

- `snapshot` (texto): `{"page", "constructor", "compact_unit_display", "settled", "entities": [{"role", "entity_id", "exists", "state", "name", "attributes"}]}`.

### Ícone: `icon`

- `page` (texto), `id` (texto).
- `icon` (texto): código do ícone na fonte do painel (veja a [tabela de ícones](../icons/cheatsheet.html)), por exemplo `"\uE6E8"`.
- `icon_color` (lista de inteiros): cor RGB.
- `visible` (verdadeiro ou falso).

```yaml
action: esphome.<painel>_icon
data:
  page: entitypage01
  id: value03_icon
  icon: "\uE6E8"
  icon_color: [255, 201, 77]
  visible: true
```

### Página do alarme: `page_alarm`

- `state` (texto): estado do alarme (`armed_home`, `disarmed`...).
- `supported_features` (inteiro): recursos do alarme, somando ARM_HOME = 1, ARM_AWAY = 2, ARM_NIGHT = 4, TRIGGER = 8,
  ARM_CUSTOM_BYPASS = 16 e ARM_VACATION = 32.
- `code_format` (texto): `number`, `text` ou `none`.
- `code_arm_required` (verdadeiro ou falso): se armar pede código.
- `entity` (texto): o `entity_id` do alarme.

```yaml
action: esphome.<painel>_page_alarm
data:
  state: disarmed
  supported_features: 31
  code_format: number
  code_arm_required: true
  entity: alarm_control_panel.casa
```

### Tocar um som: `rtttl_play`

- `tone` (texto): melodia RTTTL, começando pelo nome e dois-pontos. Exemplos: [RTTTL no ESPHome](https://esphome.io/components/rtttl/#common-beeps).

```yaml
action: esphome.<painel>_rtttl_play
data:
  tone: "dois curtos:d=4,o=5,b=100:16e6,16e6"
```

### Gravar um TFT: `upload_tft`

> [!IMPORTANT]
> Não vem registrada. Para ligar, use `include_action_upload_tft: true`.

- `url` (texto): endereço do `.tft`. `default` usa o endereço padrão (veja [Addon: gravação do TFT](addon_upload_tft.md#como-funciona)).

```yaml
action: esphome.<painel>_upload_tft
data:
  url: "http://192.168.1.10:8123/local/nspanel/nspanel_portrait.tft"
```

### Acordar: `wake_up`

> [!IMPORTANT]
> Não vem registrada. Para ligar, use `include_action_wake_up: true`.

- `reset_timer` (verdadeiro ou falso): reinicia a contagem do tempo sem uso e do brilho reduzido.

Com a tela acesa, só reinicia a contagem (se `reset_timer` for verdadeiro). Chamada a cada detecção de um sensor de presença,
mantém a tela acesa enquanto houver movimento. Para sensores binários, a opção [Wake-up sensors](blueprint.md#screensaver)
do blueprint faz isso sem automação.

```yaml
action: esphome.<painel>_wake_up
data:
  reset_timer: true
```

## Componentes da tela

### Resumo (`entitypage01`)

| Componente | O que é |
| --- | --- |
| `relogio` | Relógio (copiado de `boot.time`). |
| `config` | Botão de engrenagem no canto superior direito: abre as configurações da tela (`settings`). |
| `value01` a `value08` | Valor de cada card. Os cards 1 e 2 são escritos pelo firmware. |
| `value01_icon` a `value08_icon` | Ícone de cada card. |
| `value01_label` a `value08_label` | Nome de cada card. |
| `card01` a `card08` | Áreas de toque. Mandam o evento `button_click` (`entitypage01`, `cardNN`) quando o card não abre os detalhes. |
| `destaque` | Variável com o destaque dos 8 cards: 2 bits por card (0 normal, 1 ativo, 2 alerta), card 1 nos bits mais baixos. |

### Protetor de tela (`screensaver`)

O TFT desenha o bloco (relógio, data, temperatura e sensores) e o muda de lugar a cada minuto, só na vertical (9 posições). Os
textos ficam em variáveis globais da página, que podem ser escritas de qualquer página; depois de mudar um texto, ponha
`screensaver.redraw.val=1`.

| Componente | O que é |
| --- | --- |
| `temp` | Temperatura interna, a mesma do card 1 do resumo. Vazia: a linha não aparece. |
| `n1` a `n4` | Nome de cada linha de sensor (do blueprint). |
| `v1` a `v4` | Estado de cada linha, escrito pelo firmware a partir das assinaturas `ss1` a `ss4`. Linha com nome e estado vazios não aparece. |
| `redraw` | Pedido de redesenho do bloco. |

### Páginas de botões (`buttonpage01` a `buttonpage04`)

Os botões `button01` a `button08` de cada página são desenhados pelo firmware a partir de `buttons_setup` e das assinaturas.
Cada card tem o ícone (`buttonNNicon`), o status (`buttonNNbri`), o nome (`buttonNNtext`, 1ª linha) e a área
(`buttonNNarea`, 2ª linha).
Veja [Assinaturas da API](api_subscribe.md#páginas-de-botões).
