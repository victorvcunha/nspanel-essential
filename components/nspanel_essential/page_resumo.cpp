// page_resumo.cpp

#include "page_resumo.h"

#if defined(NSPANEL_ESSENTIAL_PAGE_ENTITIES) && defined(NSPANEL_ESSENTIAL_SUBSCRIBE)

#include <cinttypes>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "esphome/components/nextion/nextion.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include "all_icons.h"
#include "base.h"
#include "i18n.h"
#include "nextion_components.h"
#include "pages.h"
#include "text.h"

#ifdef NSPANEL_ESSENTIAL_PAGE_SCREENSAVER
#include "page_screensaver.h"
#endif  // NSPANEL_ESSENTIAL_PAGE_SCREENSAVER

namespace esphome::nspanel_essential {

static const char *const TAG = "nspanel.page.resumo";

static uint16_t resumo_destaque = 0;                    ///< 2 bits per card, as sent to the TFT
static uint16_t resumo_tap[RESUMO_CARDS] = {};          ///< Binding index + 1 of each card's `:d` binding; 0 for none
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
  } else if (suffix[0] == ':' && suffix[1] == 't' && suffix[2] == '\0' && number <= 2) {
    role = 't';  // Temperature: indoor on card 1, outdoor on card 2
  } else if (suffix[0] == ':' && suffix[1] == 'w' && suffix[2] == '\0' && number == 2) {
    role = 'w';  // Weather condition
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

// ---------------------------------------------------------------------------
// Cards 1 and 2: indoor temperature and weather

/// @brief A weather condition from Home Assistant, with its icon and text on card 2.
struct ResumoTempo {
  const char *condition;
  const char *icon;
  Tr text;
};

static constexpr ResumoTempo RESUMO_TEMPOS[] = {
    {"clear-night", Icons::MDI_WEATHER_NIGHT, {"Clear night", "Céu limpo"}},
    {"cloudy", Icons::MDI_WEATHER_CLOUDY, {"Cloudy", "Nublado"}},
    {"exceptional", Icons::MDI_ALERT_CIRCLE_OUTLINE, {"Alert", "Alerta"}},
    {"fog", Icons::MDI_WEATHER_FOG, {"Fog", "Neblina"}},
    {"hail", Icons::MDI_WEATHER_HAIL, {"Hail", "Granizo"}},
    {"lightning", Icons::MDI_WEATHER_LIGHTNING, {"Lightning", "Raios"}},
    {"lightning-rainy", Icons::MDI_WEATHER_LIGHTNING_RAINY, {"Thunderstorm", "Tempestade"}},
    {"partlycloudy", Icons::MDI_WEATHER_PARTLY_CLOUDY, {"Partly cloudy", "Nuvens"}},
    {"pouring", Icons::MDI_WEATHER_POURING, {"Pouring", "Chuva forte"}},
    {"rainy", Icons::MDI_WEATHER_RAINY, {"Rainy", "Chuva"}},
    {"snowy", Icons::MDI_WEATHER_SNOWY, {"Snowy", "Neve"}},
    {"snowy-rainy", Icons::MDI_WEATHER_SNOWY_RAINY, {"Snow and rain", "Neve e chuva"}},
    {"sunny", Icons::MDI_WEATHER_SUNNY, {"Sunny", "Ensolarado"}},
    {"windy", Icons::MDI_WEATHER_WINDY, {"Windy", "Ventania"}},
    {"windy-variant", Icons::MDI_WEATHER_WINDY_VARIANT, {"Breezy", "Vento"}},
};

static constexpr const char *RESUMO_SEM_VALOR = "--";  ///< Value of a card with nothing to show

static float resumo_local_c = NAN;  ///< Panel's own temperature, in °C
static float resumo_interna = NAN;  ///< Indoor temperature from Home Assistant (`card01:t`)
static float resumo_externa = NAN;  ///< Outdoor temperature (`card02:t`)
static int8_t resumo_tempo = -1;    ///< Index in RESUMO_TEMPOS of the condition (`card02:w`); -1 for none

/**
 * @brief Format a temperature as the other pages do: Celsius with one decimal, Fahrenheit with none.
 * @param value Temperature in the unit set by `temp_units`.
 * @param out Destination buffer.
 * @param size Size of the destination buffer.
 */
static void resumo_format_temp(float value, char *out, size_t size) {
  char buffer[16];
  const char *separator = (units_separator_str != nullptr) ? units_separator_str->c_str() : "";
#if NSPANEL_ESSENTIAL_HW_TEMPERATURE_IS_FAHRENHEIT
  snprintf(buffer, sizeof(buffer), "%.0f%s\u00b0F", value, separator);
#else   // Celsius
  snprintf(buffer, sizeof(buffer), "%.1f%s\u00b0C", value, separator);
#endif  // NSPANEL_ESSENTIAL_HW_TEMPERATURE_IS_FAHRENHEIT
  const char decimal =
      (decimal_separator_str == nullptr || decimal_separator_str->empty()) ? '.' : (*decimal_separator_str)[0];
  const std::string adjusted = adjustDecimalSeparator(buffer, decimal);
  strncpy(out, adjusted.c_str(), size - 1);
  out[size - 1] = '\0';
}

void resumo_cards_send() {
  if (nextion_display == nullptr) {
    return;
  }
  char text[16];

  // Card 1: Home Assistant's indoor temperature while it is usable, otherwise the panel's own sensor
  float interna = api_stale ? NAN : resumo_interna;
  if (std::isnan(interna) && !std::isnan(resumo_local_c)) {
#if NSPANEL_ESSENTIAL_HW_TEMPERATURE_IS_FAHRENHEIT
    interna = (resumo_local_c * 1.8f) + 32.0f;
#else   // Celsius
    interna = resumo_local_c;
#endif  // NSPANEL_ESSENTIAL_HW_TEMPERATURE_IS_FAHRENHEIT
  }
  if (std::isnan(interna)) {
    strncpy(text, RESUMO_SEM_VALOR, sizeof(text));
  } else {
    resumo_format_temp(interna, text, sizeof(text));
  }
#ifdef NSPANEL_ESSENTIAL_PAGE_SCREENSAVER
  // The screensaver shows the same temperature, from any page
  screensaver_temp(std::isnan(interna) ? "" : text);
#endif  // NSPANEL_ESSENTIAL_PAGE_SCREENSAVER
  if (current_page_id != get_page_id("entitypage01")) {
    return;  // Written again when the summary opens
  }
  nextion_display->set_component_text("value01_icon", Icons::MDI_THERMOMETER);
  nextion_display->set_component_text("value01_label", tr(txt::INDOOR));
  nextion_display->set_component_text("value01", text);

  // Card 2: the weather, only while Home Assistant is there
  const int8_t tempo = api_stale ? -1 : resumo_tempo;
  const float externa = api_stale ? NAN : resumo_externa;
  if (std::isnan(externa)) {
    strncpy(text, RESUMO_SEM_VALOR, sizeof(text));
  } else {
    resumo_format_temp(externa, text, sizeof(text));
  }
  nextion_display->set_component_text("value02_icon",
                                      tempo >= 0 ? RESUMO_TEMPOS[tempo].icon : Icons::MDI_WEATHER_PARTLY_CLOUDY);
  nextion_display->set_component_text("value02_label", tr(tempo >= 0 ? RESUMO_TEMPOS[tempo].text : txt::WEATHER));
  nextion_display->set_component_text("value02", text);
}

void resumo_temp_local(float celsius) {
  if (std::isnan(celsius) ? std::isnan(resumo_local_c) : std::fabs(celsius - resumo_local_c) < 0.05f) {
    return;  // Shown with one decimal: a smaller change would not show
  }
  resumo_local_c = celsius;
  if (std::isnan(resumo_interna) || api_stale) {
    resumo_cards_send();
  }
}

/**
 * @brief Render a binding of card 1 or 2 (temperature or weather condition).
 * @param card Card index, 0-based.
 * @param role 't' for a temperature, 'w' for the weather condition.
 * @param state State of the entity, or its attribute.
 */
static void resumo_fixed_render(uint8_t card, char role, const char *state) {
  if (role == 'w') {
    int8_t index = -1;
    for (size_t i = 0; i < sizeof(RESUMO_TEMPOS) / sizeof(RESUMO_TEMPOS[0]); ++i) {
      if (state != nullptr && strcmp(state, RESUMO_TEMPOS[i].condition) == 0) {
        index = static_cast<int8_t>(i);
        break;
      }
    }
    resumo_tempo = index;
  } else {
    const optional<float> value = (state != nullptr) ? parse_number<float>(state) : optional<float>{};
    (card == 0 ? resumo_interna : resumo_externa) = value.has_value() ? *value : NAN;
  }
  resumo_cards_send();
}

void resumo_sub_render(const SubBinding &binding, const SubRuntime & /*rt*/, const char *state, bool visible) {
  uint8_t card = 0;
  char role = '\0';
  if (!resumo_parse_target(binding.component, card, role)) {
    ESP_LOGW(TAG, "'%s' is not a summary card", binding.component);
    return;
  }

  if (role == 't' || role == 'w') {
    resumo_fixed_render(card, role, state);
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

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_PAGE_ENTITIES && NSPANEL_ESSENTIAL_SUBSCRIBE
