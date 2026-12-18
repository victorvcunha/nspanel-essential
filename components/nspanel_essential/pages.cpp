// pages.cpp

#include "pages.h"

namespace esphome::nspanel_essential {

uint8_t current_page_id = 0;
// NSPanel Essential: set from the `home_page` substitution in boot_preparation
uint8_t home_page_id = get_page_id("buttonpage01");
uint8_t last_page_id = UINT8_MAX;
uint8_t wakeup_page_id = 1;

}  // namespace esphome::nspanel_essential
