# Addon: tela como luz

[English](../addon_display_light.md) · **Português**

Mostra a tela do painel como uma luz no Home Assistant: dá para ligar, desligar e ajustar o brilho como qualquer luz,
e incluir a tela nas mesmas automações e cenas das luzes (por exemplo apagar todas as telas à noite).

Para ligar, acrescente o arquivo à lista `files:`:

```yaml
packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - esphome/nspanel_esphome_addon_display_light.yaml
```
