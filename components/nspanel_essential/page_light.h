// page_light.h

#pragma once

#ifdef NSPANEL_ESSENTIAL_PAGE_LIGHT

#include <cstdint>
#include <string>

#include "entity_snapshot.h"

/**
 * @file page_light.h
 * @brief Light settings page, rendered from the Blueprint's entity snapshot (issue #636).
 */

namespace esphome::nspanel_essential {

/// @brief What a light lets the page adjust; also the page's features mask (bits 0 to 5).
struct LightFeatures {
  bool brightness{false};  ///< Bit 0: brightness slider
  bool color_temp{false};  ///< Bit 1: colour temperature presets
  bool color{false};       ///< Bit 2: colour (hue) slider
  bool effects{false};     ///< Bit 3: effect picker
  bool white{false};       ///< Bit 4: white button, for a white mode without colour temperature

  /// @brief The features as the page's light_features_mask. Bit 5 is always set, so an on/off light
  /// (no other bit) still tells the page its features arrived and gets its power button.
  int mask() const {
    return (brightness ? 1 : 0) + (color_temp ? 2 : 0) + (color ? 4 : 0) + (effects ? 8 : 0) + (white ? 16 : 0) + 32;
  }
};

/// @brief Colour temperatures of the presets in the page's footer, as in the Guition panel.
constexpr int LIGHT_PRESETS_KELVIN[] = {2200, 2700, 3000, 4000, 5000, 6500};
/// @brief Number of colour temperature presets.
constexpr int LIGHT_PRESETS_COUNT = sizeof(LIGHT_PRESETS_KELVIN) / sizeof(LIGHT_PRESETS_KELVIN[0]);

/**
 * @brief What a light supports, as the Blueprint worked it out.
 *
 * From `supported_features`, `supported_color_modes` and the brightness and
 * colour temperature the light reports. Colour support comes only from the
 * features and colour modes: `rgb_color` is also reported by colour
 * temperature only lights. As in Home Assistant, every colour mode other than on/off also
 * supports brightness, which the Blueprint detected from the `brightness`
 * attribute being present (the snapshot leaves out empty attributes).
 *
 * @param entity The light, from the snapshot.
 * @return The features; all false for an entity that is not a light.
 */
LightFeatures light_features(const SnapshotEntity &entity);

/**
 * @brief Brightness as a percentage, as the page shows it.
 *
 * @param entity The light, from the snapshot.
 * @return 0 to 100; 0 when the light reports no brightness (e.g. off).
 */
int light_brightness_pct(const SnapshotEntity &entity);

/// @brief Colour temperature range and value, in kelvin, as the page shows them.
struct LightColorTemp {
  int min{2000};      ///< min_color_temp_kelvin
  int max{6535};      ///< max_color_temp_kelvin
  int current{4268};  ///< color_temp_kelvin, or the middle of the range when out of it
};

/**
 * @brief Colour temperature of a light, as the page shows it.
 *
 * @param entity The light, from the snapshot.
 * @return The range and value; a missing or out-of-range value is the middle of the range.
 */
LightColorTemp light_color_temp(const SnapshotEntity &entity);

/**
 * @brief Current effect, trimmed; empty when none.
 *
 * @param entity The light, from the snapshot.
 * @return The effect.
 */
std::string light_current_effect(const SnapshotEntity &entity);

/**
 * @brief Whether the light shows a colour now (colour mode hs, xy, rgb, rgbw or rgbww).
 *
 * @param entity The light, from the snapshot.
 * @return false for a light that is off or in a white or colour temperature mode.
 */
bool light_in_color_mode(const SnapshotEntity &entity);

/**
 * @brief The colour temperature preset the light is at, as the Guition panel highlights it.
 *
 * The nearest preset (each one kept within the light's range), when the light is on, not in a colour
 * mode, and within 250 K of it.
 *
 * @param entity The light, from the snapshot.
 * @param temp Its colour temperature range and value.
 * @return 0 to LIGHT_PRESETS_COUNT - 1, or -1 for none.
 */
int light_preset_index(const SnapshotEntity &entity, const LightColorTemp &temp);

/**
 * @brief Hue of the light's colour, from `hs_color`.
 *
 * @param entity The light, from the snapshot.
 * @return 0 to 359, or -1 when the light is not in a colour mode or reports no hue.
 */
int light_hue(const SnapshotEntity &entity);

/**
 * @brief A hue at full saturation and value, in RGB565, as the page tints the colour card's title.
 *
 * @param hue 0 to 359.
 * @return The colour.
 */
uint16_t light_hue_rgb565(int hue);

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_PAGE_LIGHT
