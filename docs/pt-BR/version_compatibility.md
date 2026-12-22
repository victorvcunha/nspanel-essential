# Compatibilidade de versões

[English](../version_compatibility.md) · **Português**

O NSPanel Essential acompanha versões do **Home Assistant** e do **ESPHome** lançadas até um mês antes de cada release.
Por exemplo, um firmware de dezembro de 2026 costuma exigir Home Assistant e ESPHome de novembro de 2026 ou mais novos (`2026.11.x`).

> [!NOTE]
> É uma orientação, não uma garantia. Uma mudança incompatível numa dependência pode exigir uma versão mais nova.

## Versões mínimas exatas

- **ESPHome:** declarada no firmware (`min_esphome_compiler_version`) e conferida na compilação, que falha com uma mensagem clara se o
  ESPHome for antigo.
- **Home Assistant:** declarada no blueprint (`homeassistant: min_version`); o Home Assistant recusa importar um blueprint mais novo que ele.

Firmware, `.tft` e blueprint precisam estar na mesma versão (veja [Atualizar o NSPanel Essential](howto.md#atualizar-o-nspanel-essential)).
