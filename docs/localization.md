# Language

**English** · [Português](pt-BR/localization.md)

NSPanel Essential has two languages: **English** and **Portuguese**. The language applies to every text on the screen: dates,
weekdays, page labels, states (On, Open, Playing...), weather conditions and the screensaver texts.

## Choosing the language

The language is chosen in the blueprint: **Language**, in the Localization section (see [Blueprint](blueprint.md#localization)).
The default, **Home Assistant language**, uses Portuguese when Home Assistant is in Portuguese and English otherwise. It needs
the NSPanel Essential integration, which writes the Home Assistant language into the blueprint it installs (an imported
blueprint stays in English); after changing the Home Assistant language, restart it. The blueprint's notifications follow the
same language.

- The panel keeps the choice: after a restart, or without Home Assistant, the screen stays in the same language.
- Changing the language redraws the texts and takes the panel back to its home page.
- Before the first connection with the blueprint, the panel is in English.

There is no need to install the firmware again to change it.

> [!NOTE]
> The names of the blueprint options are always in English, because Home Assistant does not translate blueprints. The names of
> entities and areas come from Home Assistant as they were registered.

> [!NOTE]
> Coming from NSPanel Easy: the `language` substitution no longer exists and can be removed from the YAML. The other languages of
> the original project were dropped, because the new interface only has texts in English and Portuguese.

## Temperature unit

The unit is set in two places, which must match:

- **Blueprint:** the **Temperature Unit** option, in Localization. It applies to the values the blueprint sends to the panel.
- **ESPHome:** the `temp_units` substitution. It applies to what the panel shows on its own, even without Home Assistant
  (like card 1 of the summary with the panel's sensor).

```yaml
substitutions:
  temp_units: "°F"
```

Setting only one of them leaves the panel with mixed units.
