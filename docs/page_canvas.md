# Canvas page

**English** · [Português](pt-BR/page_canvas.md)

> [!WARNING]
> For advanced users: it requires Home Assistant automations, YAML, Jinja2 and the Nextion drawing commands.

The **canvas** page is an empty page with the default header (icon, title and close button).
Everything below the header is up to you: you draw by sending commands to the screen from an automation.
It is meant to show information that does not fit the ready-made pages.

## How it works

1. A Home Assistant **script** opens the page. Choose that script on a panel button.
2. An **automation**, triggered when the panel reports that the canvas is open, draws the content with the
   `esphome.<panel>_component_text_list` action.

Raw Nextion commands go with `page: mem` and `id: command`; each non-empty item of `txt_list` is sent as a command, in order:

```yaml
- action: esphome.<panel>_component_text_list
  data:
    page: mem
    id: command
    txt_list:
      - "fill 4,52,312,380,4359"
      - "xstr 12,60,200,32,3,59262,4359,0,1,1,\"Hello\""
```

## 1. Script to open the page

```yaml
script:
  open_canvas:
    alias: Open the canvas
    sequence:
      - action: esphome.<panel>_component_text_list
        data:
          page: mem
          id: command
          txt_list:
            # Optional: go back to the current page when closing (dp = current page).
            # Without it, the X goes back to the home page.
            - "back_page_id=dp"
            - "page canvas"
```

> [!NOTE]
> A page's numeric ID is its position in the `.tft` list and may change in an update.
> Prefer `dp` or the page's name.

## 2. Automation to draw

Trigger the automation when `sensor.<panel>_current_page` changes to `canvas`.

| Command | What for |
| ------- | -------- |
| `fill x,y,w,h,color` | Filled rectangle |
| `xstr x,y,w,h,font,color,background,align,xcen,ycen,"text"` | Text inside a box (alignment: 0 left, 1 center, 2 right) |
| `cirs x,y,r,color` | Filled circle (rounded corners) |
| `line x1,y1,x2,y2,color` | Line |

The colors are **RGB565** (16-bit integer). Full reference:
[Nextion Instruction Set](https://nextion.tech/instruction-set/#s4).

> [!IMPORTANT]
> Each command must be **under 255 bytes** once built. Commands of the same `txt_list` are sent in order;
> between separate calls the order is not guaranteed, so keep together what must go out in sequence (a `fill` and the text
> over it) and add a **50 ms delay between calls**. Very long lists block touch while they are sent.

The header has two components, `icon_state` (MDI icon by its Unicode code) and `page_label` (title).
For components, only the **last** item of `txt_list` counts:

```yaml
- action: esphome.<panel>_component_text_list
  data:
    page: canvas
    id: page_label
    txt_list:
      - "My title"
```

`xstr` always paints a solid background behind the text: use the color of the surface below as `background`.

## Example: next buses

```yaml
automation:
  - alias: Canvas - Next buses
    triggers:
      - trigger: state
        entity_id: sensor.<panel>_current_page
        to: canvas
    variables:
      font: 3
      card_bg: 4359        # #16233D, card color
      text: 59262          # #E6ECF5
      badge_color: 15966   # #3BC9F5, cyan
      card_x: 4
      card_y: 52           # right below the header
      card_w: 312
      card_h: 380          # above the hardware button labels
      margin: 8
      row_h: 44
      col_badge_x: "{{ card_x + margin }}"
      col_dest_x: "{{ card_x + margin + 54 }}"
      col_time_x: "{{ card_x + card_w - margin - 72 }}"
      max_rows: "{{ ((card_h - margin * 2) / row_h) | int }}"
      # Replace with data from a sensor
      departures:
        - line: "2"
          destination: "Downtown"
          minutes: "now"
        - line: "8"
          destination: "Bus station"
          minutes: "4 min"
    actions:
      - action: esphome.<panel>_component_text_list
        data:
          page: canvas
          id: icon_state
          txt_list:
            - "\uE0E6"  # mdi:bus
      - action: esphome.<panel>_component_text_list
        data:
          page: canvas
          id: page_label
          txt_list:
            - "Corner stop"
      - action: esphome.<panel>_component_text_list
        data:
          page: mem
          id: command
          txt_list:
            - "fill {{ card_x }},{{ card_y }},{{ card_w }},{{ card_h }},{{ card_bg }}"
      - delay:
          milliseconds: 50
      - repeat:
          count: "{{ [departures | count, max_rows] | min }}"
          sequence:
            - variables:
                d: "{{ departures[repeat.index - 1] }}"
                ry: "{{ card_y + margin + (repeat.index - 1) * row_h }}"
                by: "{{ ry + (row_h - 36) // 2 }}"
            - action: esphome.<panel>_component_text_list
              data:
                page: mem
                id: command
                txt_list:
                  - "fill {{ col_badge_x }},{{ by }},44,36,{{ badge_color }}"
                  - 'xstr {{ col_badge_x }},{{ by }},44,36,{{ font }},0,{{ badge_color }},1,1,1,"{{ d.line }}"'
                  - 'xstr {{ col_dest_x }},{{ ry }},{{ col_time_x - col_dest_x - 4 }},{{ row_h }},{{ font }},{{ text }},{{ card_bg }},0,1,1,"{{ d.destination }}"'
                  - 'xstr {{ col_time_x }},{{ ry }},72,{{ row_h }},{{ font }},{{ text }},{{ card_bg }},2,1,1,"{{ d.minutes }}"'
            - delay:
                milliseconds: 50
```

## Coordinates

A 320×480 px screen, all of it visible. The header takes the first 48 px; the hardware button labels start at y 446.

```txt
(0,0) ──────────── (319,0)
  │  header         │   48 px
  │─────────────────│
  │                 │
  │  free area      │   y=50 to ~y=440
  │                 │
(0,479) ────────(319,479)
```

## RGB565 colors

Convert colors with the [Nextion HMI Color Converter](https://nodtem66.github.io/nextion-hmi-color-convert/index.html).
The colors of the NSPanel Essential look:

| Color | Use | Value |
| ----- | ----- | ----- |
| `#000000` | Background | `0` |
| `#16233D` | Card | `4359` |
| `#E6ECF5` | Text | `59262` |
| `#3BC9F5` | Cyan (on) | `15966` |
| `#FFC94D` | Amber (icon on) | `65097` |
| `#FFB020` | Alert | `64900` |
| White | | `65535` |
| Black | | `0` |
