// page_light.cpp

#ifdef NSPANEL_ESSENTIAL_PAGE_LIGHT

#include "page_light.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <vector>

namespace esphome::nspanel_essential {

/**
 * @brief Parse a whole attribute text as a number.
 *
 * @param text Attribute text.
 * @param value Receives the number.
 * @return false when the text is empty or not entirely a number.
 */
static bool light_number(const std::string &text, float &value) {
  if (text.empty()) {
    return false;
  }
  char *end = nullptr;
  value = strtof(text.c_str(), &end);
  return end != text.c_str() && *end == '\0' && std::isfinite(value);
}

LightFeatures light_features(const SnapshotEntity &entity) {
  LightFeatures features;
  if (!entity.exists || entity.entity_id.compare(0, 6, "light.") != 0) {
    return features;
  }
  const int supported = atoi(entity.attribute("supported_features", "0").c_str());
  const std::vector<std::string> *modes = entity.list("supported_color_modes");
  auto has_mode = [modes](std::initializer_list<const char *> wanted) {
    if (modes == nullptr) {
      return false;
    }
    for (const char *mode : wanted) {
      if (std::find(modes->begin(), modes->end(), mode) != modes->end()) {
        return true;
      }
    }  // for each wanted mode
    return false;
  };
  float number = 0.0f;
  features.brightness = (supported & 1) != 0 ||
                        has_mode({"brightness", "color_temp", "hs", "xy", "rgb", "rgbw", "rgbww", "white"}) ||
                        (light_number(entity.attribute("brightness"), number) && number >= 0.0f);
  features.color_temp = (supported & 2) != 0 || has_mode({"color_temp"}) ||
                        (light_number(entity.attribute("color_temp_kelvin"), number) && number >= 0.0f);
  // Not from rgb_color: Home Assistant reports it for every light able to show a colour, also colour
  // temperature only lights (as a tuple, which the Blueprint's `is list` test never matched)
  features.color = (supported & 16) != 0 || has_mode({"hs", "xy", "rgb", "rgbw", "rgbww"});
  features.effects = (supported & 4) != 0;
  // The `white` colour mode is a single white, selected with a button as in Home Assistant. With a colour
  // temperature, the slider already brings the light back to white, and the button is its tab.
  features.white = !features.color_temp && has_mode({"white"});
  return features;
}

int light_brightness_pct(const SnapshotEntity &entity) {
  float brightness = 0.0f;
  if (!light_number(entity.attribute("brightness"), brightness)) {
    return 0;
  }
  return static_cast<int>(lroundf(static_cast<float>(static_cast<int>(brightness)) * 100.0f / 255.0f));
}

LightColorTemp light_color_temp(const SnapshotEntity &entity) {
  LightColorTemp temp;
  float number = 0.0f;
  if (light_number(entity.attribute("min_color_temp_kelvin"), number)) {
    temp.min = static_cast<int>(number);
  }
  if (light_number(entity.attribute("max_color_temp_kelvin"), number)) {
    temp.max = static_cast<int>(number);
  }
  const int current = light_number(entity.attribute("color_temp_kelvin"), number) ? static_cast<int>(number) : -1;
  temp.current = (current >= temp.min && current <= temp.max) ? current : (temp.min + temp.max) / 2;
  return temp;
}

std::string light_current_effect(const SnapshotEntity &entity) {
  std::string effect = entity.attribute("effect");
  const size_t first = effect.find_first_not_of(" \t\r\n");
  if (first == std::string::npos) {
    return "";
  }
  const size_t last = effect.find_last_not_of(" \t\r\n");
  return effect.substr(first, last - first + 1);
}

bool light_in_color_mode(const SnapshotEntity &entity) {
  if (entity.state != "on") {
    return false;
  }
  const std::string mode = entity.attribute("color_mode");
  return mode == "hs" || mode == "xy" || mode == "rgb" || mode == "rgbw" || mode == "rgbww";
}

int light_preset_index(const SnapshotEntity &entity, const LightColorTemp &temp) {
  float number = 0.0f;
  if (entity.state != "on" || light_in_color_mode(entity) ||
      !light_number(entity.attribute("color_temp_kelvin"), number)) {
    return -1;
  }
  const int current = static_cast<int>(number);
  int best = -1;
  int best_distance = 0;
  for (int n = 0; n < LIGHT_PRESETS_COUNT; n++) {
    const int target = std::min(std::max(LIGHT_PRESETS_KELVIN[n], temp.min), temp.max);
    const int distance = std::abs(current - target);
    if (best < 0 || distance < best_distance) {
      best = n;
      best_distance = distance;
    }
  }  // for each preset
  return best_distance <= 250 ? best : -1;
}

int light_hue(const SnapshotEntity &entity) {
  if (!light_in_color_mode(entity)) {
    return -1;
  }
  const std::vector<std::string> *hs = entity.list("hs_color");
  float hue = 0.0f;
  if (hs == nullptr || hs->empty() || !light_number(hs->front(), hue)) {
    return -1;
  }
  const int rounded = static_cast<int>(lroundf(hue)) % 360;
  return rounded < 0 ? rounded + 360 : rounded;
}

uint16_t light_hue_rgb565(int hue) {
  // The same conversion as the page's hsv2rgb (saturation and value 255), so the tint matches
  const int h = std::min(std::max(hue, 0), 359) * 1536 / 360;
  const int f = h & 0xff;
  const int q = ((65536 - 255 * f) * 255) >> 16;
  const int t = ((65536 - (256 - f) * 255) * 255) >> 16;
  int r = 255, g = 255, b = 255;
  switch (h >> 8) {
    case 1:
      r = q, g = 255, b = 0;
      break;
    case 2:
      r = 0, g = 255, b = t;
      break;
    case 3:
      r = 0, g = q, b = 255;
      break;
    case 4:
      r = t, g = 0, b = 255;
      break;
    case 5:
      r = 255, g = 0, b = q;
      break;
    default:
      r = 255, g = t, b = 0;
      break;
  }  // switch (sector)
  return static_cast<uint16_t>(((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3));
}

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_PAGE_LIGHT
