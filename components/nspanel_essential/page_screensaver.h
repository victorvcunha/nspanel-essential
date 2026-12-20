// page_screensaver.h

#pragma once

#ifdef NSPANEL_ESSENTIAL_PAGE_SCREENSAVER

#include <cstdint>
#include <string>

#include "nextion_components.h"  // For HMIComponent
#include "pages.h"               // For page_names and get_page_id

#ifdef NSPANEL_ESSENTIAL_SUBSCRIBE
#include "api_subscriptions.h"
#endif  // NSPANEL_ESSENTIAL_SUBSCRIBE

/**
 * @file page_screensaver.h
 * @brief Nextion component definitions for the Screensaver page.
 *
 * NSPanel Essential: the screensaver shows a block with the clock, the date, the indoor
 * temperature and up to 4 sensor lines (name and state). The TFT draws the block and moves it
 * every minute, so nothing stays on the same pixels. The panel only writes the texts, to global
 * variables of the page (so they can be written from any page), and sets `screensaver.redraw`:
 * - `screensaver.temp`: the indoor temperature, as card 1 of the summary shows it;
 * - `screensaver.n1`..`n4`: the names, sent by the Blueprint (see screensaver_line());
 * - `screensaver.v1`..`v4`: the states, from the subscriptions `ss1`..`ss4` of the page "screensaver".
 */

namespace esphome::nspanel_essential {

namespace hmi::screensaver {

/**
 * @namespace screensaver
 * @brief Components for the Screensaver page.
 *
 * Component ID mapping for the Screensaver page.
 * Based on the Nextion HMI design file.
 * Note: All components are local scope, so names do not include a page prefix.
 */

// Display components
constexpr HMIComponent TEXT = {"text", 4};  ///< Start screen text, before ESPHome connects (30 chars max)
constexpr HMIComponent DATE = {"data", 8};  ///< Hidden: the date is drawn by the TFT with the block

// Touch capture components
constexpr HMIComponent WAKEUP = {"wakeup", 1};  ///< Full-screen wake-up touch area
constexpr HMIComponent SWIPE = {"swipe", 2};    ///< Swipe gesture capture area

// Timers (for reference — not visual, excluded from ALL[])
constexpr HMIComponent TIMER_SWIPESTORE = {"swipestore", 3};  ///< Swipe coordinate sampling timer (50 ms)

// All visual components for iteration (timers and touch caps excluded)
constexpr HMIComponent ALL[] = {TEXT, DATE};

constexpr size_t COMPONENT_COUNT = sizeof(ALL) / sizeof(ALL[0]);

}  // namespace hmi::screensaver

/// @brief Number of sensor lines on the screensaver.
static constexpr uint8_t SCREENSAVER_LINES = 4;

/**
 * @brief Set the indoor temperature shown on the screensaver.
 * @param text Formatted temperature; empty to hide the row.
 */
void screensaver_temp(const char *text);

/**
 * @brief Set the name and the unit of a sensor line, as sent by the Blueprint.
 * @param line Line number, 1 to SCREENSAVER_LINES.
 * @param name Name shown on the left; empty with no entity hides the line.
 * @param unit Unit appended to a numeric state (unit_of_measurement), may be empty.
 */
void screensaver_line(uint8_t line, const std::string &name, const std::string &unit);

/// @brief Send every text again, e.g. after a display restart or when Home Assistant comes and goes.
void screensaver_send();

#ifdef NSPANEL_ESSENTIAL_SUBSCRIBE
/// @brief Render a sensor line binding (`ss1`..`ss4`, see SubRenderFn).
void screensaver_sub_render(const SubBinding &binding, const SubRuntime &rt, const char *state, bool visible);
#endif  // NSPANEL_ESSENTIAL_SUBSCRIBE

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_PAGE_SCREENSAVER
