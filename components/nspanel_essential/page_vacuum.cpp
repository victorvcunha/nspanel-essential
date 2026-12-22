// page_vacuum.cpp

#ifdef NSPANEL_ESSENTIAL_PAGE_VACUUM

#include "page_vacuum.h"

#include <cmath>
#include <cstdlib>

#include "i18n.h"

namespace esphome::nspanel_essential {

/**
 * @brief Parse a whole text as a finite number.
 *
 * @param text Text to parse.
 * @param value Receives the number.
 * @return false when the text is empty or not entirely a number.
 */
static bool vacuum_number(const std::string &text, float &value) {
  if (text.empty()) {
    return false;
  }
  char *end = nullptr;
  value = strtof(text.c_str(), &end);
  return end != text.c_str() && *end == '\0' && std::isfinite(value);
}

VacuumView vacuum_view(const SnapshotEntity &entity, const SnapshotEntity *battery) {
  VacuumView view;
  view.mower = entity.entity_id.compare(0, 11, "lawn_mower.") == 0;
  const std::string &state = entity.state;
  view.active =
      state == "cleaning" || state == "mowing" || state == "returning" || state == "paused" || state == "idle";
  view.docked = state == "docked";
  view.running = state == "cleaning" || state == "mowing" || state == "returning";

  const int supported = atoi(entity.attribute("supported_features", "0").c_str());
  if (view.mower) {
    view.start_pause = (supported & (1 | 2)) != 0;  // START_MOWING, PAUSE
    view.stop = false;
    view.return_home = (supported & 4) != 0;  // DOCK
  } else {
    view.start_pause = (supported & (8192 | 4)) != 0;  // START, PAUSE
    view.stop = (supported & 8) != 0;                  // STOP
    view.return_home = (supported & 16) != 0;          // RETURN_HOME
  }

  // Rounded half up (+0.5 then truncated); battery levels are never negative
  float level = 0.0f;
  if (vacuum_number(entity.attribute("battery_level"), level) ||
      (battery != nullptr && battery->exists && vacuum_number(battery->state, level))) {
    view.battery = static_cast<int>(level + 0.5f);
  }

  // State in the panel's language; a state that is not standard is shown as it came
  static constexpr struct {
    const char *state;
    Tr label;
  } LABELS[] = {
      {"cleaning", {"Cleaning", "Limpando"}},
      {"mowing", {"Mowing", "Cortando"}},
      {"returning", {"Returning to base", "Voltando à base"}},
      {"docked", {"Docked", "Na base"}},
      {"paused", {"Paused", "Pausado"}},
      {"idle", {"Idle", "Parado"}},
      {"error", {"Error", "Com erro"}},
      {"unavailable", txt::UNAVAILABLE},
      {"unknown", txt::UNAVAILABLE},
  };
  view.state_label = state;
  for (const auto &entry : LABELS) {
    if (state == entry.state) {
      view.state_label = tr(entry.label);
      break;
    }  // if (standard state)
  }  // for each standard state
  return view;
}

int vacuum_picture(const VacuumView &view) {
  const int base = view.mower ? 100 : 96;  // Active dark, active light, docked dark, docked light
  return base + (view.active ? 0 : 2);     // Only the dark pictures
}

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_PAGE_VACUUM
