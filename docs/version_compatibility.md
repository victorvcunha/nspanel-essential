# Version compatibility

**English** · [Português](pt-BR/version_compatibility.md)

NSPanel Essential follows the **Home Assistant** and **ESPHome** versions released up to a month before each release.
For example, a firmware from December 2026 usually requires Home Assistant and ESPHome from November 2026 or newer (`2026.11.x`).

> [!NOTE]
> It is a guideline, not a guarantee. A breaking change in a dependency may require a newer version.

## Exact minimum versions

- **ESPHome:** declared in the firmware (`min_esphome_compiler_version`) and checked at build time, which fails with a clear message if
  ESPHome is too old.
- **Home Assistant:** declared in the blueprint (`homeassistant: min_version`); Home Assistant refuses to import a blueprint newer than itself.

Firmware, `.tft` and blueprint must be on the same version (see [Update NSPanel Essential](howto.md#update-nspanel-essential)).
