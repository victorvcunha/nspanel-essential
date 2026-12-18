// pages.cpp

#include "pages.h"

#ifdef NSPANEL_ESSENTIAL_PAGE_CLIMATE
#include "page_climate.h"
#endif  // NSPANEL_ESSENTIAL_PAGE_CLIMATE

namespace esphome::nspanel_essential {

uint8_t current_page_id = 0;
// NSPanel Essential: set from the `home_page` substitution in boot_preparation
uint8_t home_page_id = get_page_id("buttonpage01");
uint8_t last_page_id = UINT8_MAX;
uint8_t wakeup_page_id = 1;

bool is_page_offline_capable(uint8_t page_id) {
#ifdef NSPANEL_ESSENTIAL_PAGE_CLIMATE
  return is_page_offline_capable(page_id, climate_embedded_visible);
#else   // NSPANEL_ESSENTIAL_PAGE_CLIMATE
  return is_page_offline_capable(page_id, false);
#endif  // NSPANEL_ESSENTIAL_PAGE_CLIMATE
}

}  // namespace esphome::nspanel_essential
