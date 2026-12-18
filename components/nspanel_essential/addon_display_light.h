// addon_display_light.h - Handle the display brighness/sleep as a light

#pragma once

#ifdef NSPANEL_ESSENTIAL_ADDON_DISPLAY_LIGHT

namespace esphome::nspanel_essential {

extern bool display_light_updating;  // Flag to prevent feedback loop when light component triggers set_brightness

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_ADDON_DISPLAY_LIGHT
