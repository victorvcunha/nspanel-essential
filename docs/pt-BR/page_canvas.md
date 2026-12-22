# Página canvas

[English](../page_canvas.md) · **Português**

> [!WARNING]
> Para usuários avançados: exige automações do Home Assistant, YAML, Jinja2 e os comandos de desenho da Nextion.

A página **canvas** é uma página vazia com o cabeçalho padrão (ícone, título e botão de fechar).
Tudo abaixo do cabeçalho fica por sua conta: você desenha mandando comandos para a tela a partir de uma automação.
Serve para mostrar informações que não cabem nas páginas prontas.

## Como funciona

1. Um **script** do Home Assistant abre a página. Escolha esse script num botão do painel.
2. Uma **automação**, disparada quando o painel informa que a canvas está aberta, desenha o conteúdo com a ação
   `esphome.<painel>_component_text_list`.

Comandos brutos da Nextion vão com `page: mem` e `id: command`; cada item não vazio de `txt_list` é mandado como um comando, na ordem:

```yaml
- action: esphome.<painel>_component_text_list
  data:
    page: mem
    id: command
    txt_list:
      - "fill 4,52,312,380,4359"
      - "xstr 12,60,200,32,3,59262,4359,0,1,1,\"Olá\""
```

## 1. Script para abrir a página

```yaml
script:
  abrir_canvas:
    alias: Abrir a canvas
    sequence:
      - action: esphome.<painel>_component_text_list
        data:
          page: mem
          id: command
          txt_list:
            # Opcional: voltar para a página atual ao fechar (dp = página atual).
            # Sem isso, o X volta para a página principal.
            - "back_page_id=dp"
            - "page canvas"
```

> [!NOTE]
> O ID numérico de uma página é a posição dela na lista do `.tft` e pode mudar numa atualização.
> Prefira `dp` ou o nome da página.

## 2. Automação para desenhar

Dispare a automação quando `sensor.<painel>_current_page` mudar para `canvas`.

| Comando | Para quê |
| ------- | -------- |
| `fill x,y,w,h,cor` | Retângulo cheio |
| `xstr x,y,w,h,fonte,cor,fundo,alinh,xcen,ycen,"texto"` | Texto dentro de uma caixa (alinhamento: 0 esquerda, 1 centro, 2 direita) |
| `cirs x,y,r,cor` | Círculo cheio (cantos arredondados) |
| `line x1,y1,x2,y2,cor` | Linha |

As cores são **RGB565** (inteiro de 16 bits). Referência completa:
[Nextion Instruction Set](https://nextion.tech/instruction-set/#s4).

> [!IMPORTANT]
> Cada comando precisa ter **menos de 255 bytes** depois de montado. Comandos de uma mesma `txt_list` são mandados em ordem;
> entre chamadas separadas a ordem não é garantida, então deixe juntos o que precisa sair em sequência (um `fill` e o texto
> por cima) e ponha um `delay` de **50 ms entre as chamadas**. Listas muito longas travam o toque enquanto são mandadas.

O cabeçalho tem dois componentes, `icon_state` (ícone MDI pelo código Unicode) e `page_label` (título).
Para componentes, só o **último** item de `txt_list` vale:

```yaml
- action: esphome.<painel>_component_text_list
  data:
    page: canvas
    id: page_label
    txt_list:
      - "Meu título"
```

O `xstr` sempre pinta um fundo sólido atrás do texto: use como `fundo` a cor da superfície embaixo.

## Exemplo: próximos ônibus

```yaml
automation:
  - alias: Canvas - Próximos ônibus
    triggers:
      - trigger: state
        entity_id: sensor.<painel>_current_page
        to: canvas
    variables:
      font: 3
      card_bg: 4359        # #16233D, cor dos cards
      text: 59262          # #E6ECF5
      badge_color: 15966   # #3BC9F5, ciano
      card_x: 4
      card_y: 52           # logo abaixo do cabeçalho
      card_w: 312
      card_h: 380          # acima dos rótulos dos botões físicos
      margin: 8
      row_h: 44
      col_badge_x: "{{ card_x + margin }}"
      col_dest_x: "{{ card_x + margin + 54 }}"
      col_time_x: "{{ card_x + card_w - margin - 72 }}"
      max_rows: "{{ ((card_h - margin * 2) / row_h) | int }}"
      # Troque por dados de um sensor
      partidas:
        - linha: "2"
          destino: "Centro"
          minutos: "agora"
        - linha: "8"
          destino: "Rodoviária"
          minutos: "4 min"
    actions:
      - action: esphome.<painel>_component_text_list
        data:
          page: canvas
          id: icon_state
          txt_list:
            - "\uE0E6"  # mdi:bus
      - action: esphome.<painel>_component_text_list
        data:
          page: canvas
          id: page_label
          txt_list:
            - "Ponto da esquina"
      - action: esphome.<painel>_component_text_list
        data:
          page: mem
          id: command
          txt_list:
            - "fill {{ card_x }},{{ card_y }},{{ card_w }},{{ card_h }},{{ card_bg }}"
      - delay:
          milliseconds: 50
      - repeat:
          count: "{{ [partidas | count, max_rows] | min }}"
          sequence:
            - variables:
                p: "{{ partidas[repeat.index - 1] }}"
                ry: "{{ card_y + margin + (repeat.index - 1) * row_h }}"
                by: "{{ ry + (row_h - 36) // 2 }}"
            - action: esphome.<painel>_component_text_list
              data:
                page: mem
                id: command
                txt_list:
                  - "fill {{ col_badge_x }},{{ by }},44,36,{{ badge_color }}"
                  - 'xstr {{ col_badge_x }},{{ by }},44,36,{{ font }},0,{{ badge_color }},1,1,1,"{{ p.linha }}"'
                  - 'xstr {{ col_dest_x }},{{ ry }},{{ col_time_x - col_dest_x - 4 }},{{ row_h }},{{ font }},{{ text }},{{ card_bg }},0,1,1,"{{ p.destino }}"'
                  - 'xstr {{ col_time_x }},{{ ry }},72,{{ row_h }},{{ font }},{{ text }},{{ card_bg }},2,1,1,"{{ p.minutos }}"'
            - delay:
                milliseconds: 50
```

## Coordenadas

Tela de 320×480 px, toda visível. O cabeçalho ocupa os primeiros 48 px; os rótulos dos botões físicos ficam a partir de y 446.

```txt
(0,0) ──────────── (319,0)
  │  cabeçalho      │   48 px
  │─────────────────│
  │                 │
  │  área livre     │   y=50 a ~y=440
  │                 │
(0,479) ────────(319,479)
```

## Cores RGB565

Converta cores com o [Nextion HMI Color Converter](https://nodtem66.github.io/nextion-hmi-color-convert/index.html).
As cores do visual do NSPanel Essential:

| Cor | Uso | Valor |
| ----- | ----- | ----- |
| `#000000` | Fundo | `0` |
| `#16233D` | Card | `4359` |
| `#E6ECF5` | Texto | `59262` |
| `#3BC9F5` | Ciano (ligado) | `15966` |
| `#FFC94D` | Âmbar (ícone ligado) | `65097` |
| `#FFB020` | Alerta | `64900` |
| Branco | | `65535` |
| Preto | | `0` |
