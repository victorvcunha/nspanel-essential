// addon_display_light.cpp - Display light component state definitions

#ifdef NSPANEL_ESSENTIAL_ADDON_DISPLAY_LIGHT

#include "addon_display_light.h"

namespace esphome::nspanel_essential {

bool display_light_updating = false;  // Flag to prevent feedback loop when light component triggers set_brightness

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_ADDON_DISPLAY_LIGHT
