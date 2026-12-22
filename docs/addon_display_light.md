# Add-on: display light

**English** · [Português](pt-BR/addon_display_light.md)

Shows the panel's screen as a light in Home Assistant: it can be turned on, off and dimmed like any light,
and the screen can be part of the same automations and scenes as the lights (for example turning off every screen at night).

To turn it on, add the file to the `files:` list:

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
