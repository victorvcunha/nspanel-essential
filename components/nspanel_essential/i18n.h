// i18n.h
//
// Language of the panel: English or Portuguese, chosen in the Blueprint and saved on the panel.

#pragma once

#include <cstdint>
#include <string>

namespace esphome::nspanel_essential {

/// @brief Languages of the interface. The value is stored on the panel and sent to the TFT (`boot.lang`).
enum class Lang : uint8_t {
  EN = 0,  ///< English (default)
  PT = 1,  ///< Portuguese
};

/// @brief Current language of the interface.
extern Lang ui_lang;

/// @brief A text in both languages.
struct Tr {
  const char *en;
  const char *pt;
};

/// @brief The text in the current language.
inline const char *tr(const Tr &text) { return ui_lang == Lang::PT ? text.pt : text.en; }

/**
 * @brief Language from its code, as the Blueprint sends it.
 * @param code "pt" (or "pt-BR", "pt_PT"...) for Portuguese; anything else is English.
 */
Lang language_from_code(const std::string &code);

/// @brief Code of the current language: "en" or "pt".
const char *language_code();

/// @brief Full name of a weekday (0 = Monday) in the current language.
const char *weekday_name(int day, bool abbreviated);

/// @brief Name of a month (0 = January) in the current language.
const char *month_name(int month, bool abbreviated);

/// @brief Relative day of the forecast pages (0 = today ... 4 = in 4 days).
const char *relative_day(int days);

/// @brief Fixed texts of the interface.
namespace txt {
constexpr Tr UNAVAILABLE{"Unavailable", "Indisponível"};
constexpr Tr UNKNOWN{"Unknown", "Desconhecido"};
constexpr Tr NO_NAME{"No name", "Sem nome"};
constexpr Tr PLEASE_CONFIRM{"Please confirm", "Por favor, confirme"};
constexpr Tr PLEASE_SELECT{"Please select", "Por favor, selecione"};
constexpr Tr SELECT_PRESET{"Select preset mode", "Selecionar modo predefinido"};
constexpr Tr SELECT_EFFECT{"Select effect", "Selecionar efeito"};
constexpr Tr ON{"On", "Ligado"};
constexpr Tr OFF{"Off", "Desligado"};
constexpr Tr START{"Start", "Iniciar"};
constexpr Tr PAUSE{"Pause", "Pausar"};
constexpr Tr MODE{"Mode", "Modo"};
constexpr Tr BATTERY{"Battery", "Bateria"};
constexpr Tr DURATION{"Duration", "Duração"};
constexpr Tr BRIGHT{"Bright", "Claro"};
constexpr Tr DIM{"Dim", "Escuro"};
constexpr Tr FIRMWARE_UPDATE{"Firmware update", "Atualização do firmware"};
constexpr Tr TFT_UPDATE{"TFT update", "Atualização do TFT"};
constexpr Tr AM{"AM", "AM"};
constexpr Tr PM{"PM", "PM"};
constexpr Tr INDOOR{"Indoor", "Interna"};
constexpr Tr WEATHER{"Weather", "Tempo"};
constexpr Tr ALARM_HOME{"Home", "Em casa"};
constexpr Tr ALARM_AWAY{"Away", "Ausente"};
constexpr Tr ALARM_NIGHT{"Night", "Noturno"};
constexpr Tr ALARM_VACATION{"Vacation", "Férias"};
constexpr Tr ALARM_BYPASS{"Bypass", "Desvio"};
constexpr Tr ALARM_DISARM{"Disarm", "Desarmar"};
}  // namespace txt

}  // namespace esphome::nspanel_essential
