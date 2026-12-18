// page_resumo.cpp

#include "page_resumo.h"

#if defined(NSPANEL_EASY_PAGE_ENTITIES) && defined(NSPANEL_EASY_SUBSCRIBE)

#include <cinttypes>
#include <cstdlib>
#include <cstring>

#include "esphome/components/nextion/nextion.h"
#include "esphome/core/log.h"

#include "nextion_components.h"

namespace esphome::nspanel_easy {

static const char *const TAG = "nspanel.page.resumo";

static uint16_t resumo_destaque = 0;               ///< 2 bits per card, as sent to the TFT
static uint16_t resumo_tap[RESUMO_CARDS] = {};     ///< Binding index + 1 of each card's `:d` binding; 0 for none
static ResumoDestaque resumo_level[RESUMO_CARDS] = {};  ///< Highlight of each card from its bindings

bool resumo_parse_target(const char *component, uint8_t &card, char &role) {
  if (component == nullptr || strncmp(component, "card", 4) != 0) {
    return false;
  }
  const char d1 = component[4];
  const char d2 = component[5];
  if (d1 < '0' || d1 > '9' || d2 < '0' || d2 > '9') {
    return false;
  }
  const uint8_t number = static_cast<uint8_t>(((d1 - '0') * 10) + (d2 - '0'));
  if (number < 1 || number > RESUMO_CARDS) {
    return false;
  }
  const char *suffix = component + 6;
  if (suffix[0] == '\0') {
    role = '\0';
  } else if (suffix[0] == ':' && (suffix[1] == 'a' || suffix[1] == 'd') && suffix[2] == '\0') {
    role = suffix[1];
  } else {
    return false;
  }
  card = number - 1;
  return true;
}

bool resumo_state_active(SubDomain domain, const char *state, bool visible) {
  if (!visible) {
    return false;
  }
  if (domain == SUB_DOMAIN_VALUE && state != nullptr) {
    // A numeric value counts as active only above zero (0 W, 0 %, a closed valve at 0)
    char *end = nullptr;
    const float value = strtof(state, &end);
    if (end != state && *end == '\0') {
      return value > 0.0f;
    }
  }
  return true;
}

void resumo_send() {
  if (nextion_display == nullptr) {
    return;  // Boot has not handed the display over yet
  }
  // A global variable of the page: set from any page, applied when the summary is shown
  nextion_display->send_command_printf("entitypage01.destaque.val=%" PRIu16, resumo_destaque);
}

void resumo_sub_render(const SubBinding &binding, const SubRuntime & /*rt*/, const char *state, bool visible) {
  uint8_t card = 0;
  char role = '\0';
  if (!resumo_parse_target(binding.component, card, role)) {
    ESP_LOGW(TAG, "'%s' is not a summary card", binding.component);
    return;
  }

  if (role == 'd') {
    resumo_tap[card] = static_cast<uint16_t>(&binding - sub_bindings) + 1;
    return;
  }

  const bool active = resumo_state_active(static_cast<SubDomain>(binding.domain), state, visible);
  resumo_level[card] = active ? (role == 'a' ? RESUMO_ALERTA : RESUMO_ATIVO) : RESUMO_NORMAL;

  const uint8_t shift = card * 2;
  const uint16_t destaque =
      static_cast<uint16_t>((resumo_destaque & ~(3U << shift)) | (static_cast<uint16_t>(resumo_level[card]) << shift));
  if (destaque == resumo_destaque) {
    return;
  }
  resumo_destaque = destaque;
  ESP_LOGD(TAG, "Card %u: %s (%s)", static_cast<unsigned>(card + 1),
           resumo_level[card] == RESUMO_ALERTA ? "alert" : (resumo_level[card] == RESUMO_ATIVO ? "active" : "normal"),
           state != nullptr ? state : "");
  resumo_send();
}

const char *resumo_tap_entity(const char *component) {
  uint8_t card = 0;
  char role = '\0';
  if (!resumo_parse_target(component, card, role) || role != '\0') {
    return nullptr;
  }
  const uint16_t idx = resumo_tap[card];
  if (idx == 0 || idx > sub_count) {
    return nullptr;
  }
  return sub_bindings[idx - 1].entity;
}

}  // namespace esphome::nspanel_easy

#endif  // NSPANEL_EASY_PAGE_ENTITIES && NSPANEL_EASY_SUBSCRIBE
