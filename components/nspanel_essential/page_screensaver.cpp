// page_screensaver.cpp

#ifdef NSPANEL_ESSENTIAL_PAGE_SCREENSAVER

#include "page_screensaver.h"

#include <cstdio>
#include <cstring>

#include "esphome/components/nextion/nextion.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include "base.h"
#include "text.h"

/**
 * @file page_screensaver.cpp
 * @brief NSPanel Essential: texts of the screensaver block (indoor temperature and sensor lines).
 */

namespace esphome::nspanel_essential {

static const char *const TAG = "nspanel.page.screensaver";

/// @brief One sensor line of the screensaver.
struct ScreensaverLine {
  std::string name;          ///< Name, from the Blueprint
  std::string unit;          ///< unit_of_measurement, from the Blueprint
  std::string state;         ///< Last raw state
  std::string domain;        ///< Domain of the entity, e.g. "binary_sensor"
  std::string device_class;  ///< device_class of the entity
  bool bound = false;        ///< A subscription feeds the line
};

static ScreensaverLine screensaver_lines[SCREENSAVER_LINES];
static std::string screensaver_temp_text;  ///< Indoor temperature as last set

/// @brief A text without the characters that would end the Nextion string.
static std::string screensaver_clean(const std::string &text, size_t max_len) {
  std::string out;
  for (char c : text) {
    if (c != '"' && c != '\\' && c != '\r' && c != '\n') {
      out += c;
    }
  }
  if (out.size() > max_len) {
    // Cut on a character boundary (UTF-8 continuation bytes are 10xxxxxx)
    size_t cut = max_len;
    while (cut > 0 && (static_cast<uint8_t>(out[cut]) & 0xC0) == 0x80) {
      --cut;
    }
    out.resize(cut);
  }
  return out;
}

/// @brief Write a global text of the page; the TFT redraws the block with screensaver_redraw().
static void screensaver_write(const char *variable, const std::string &text) {
  if (nextion_display == nullptr) {
    return;
  }
  nextion_display->send_command_printf("screensaver.%s.txt=\"%s\"", variable, screensaver_clean(text, 23).c_str());
}

static void screensaver_redraw() {
  if (nextion_display != nullptr) {
    nextion_display->send_command("screensaver.redraw.val=1");
  }
}

/// @brief State label of a binary_sensor, by device_class: {device_class, on, off}.
struct ScreensaverBinaryLabel {
  const char *device_class;
  const char *on;
  const char *off;
};

static constexpr ScreensaverBinaryLabel SCREENSAVER_BINARY[] = {
    {"battery", "Baixa", "Normal"},
    {"battery_charging", "Carregando", "Sem carga"},
    {"carbon_monoxide", "Detectado", "Normal"},
    {"cold", "Frio", "Normal"},
    {"connectivity", "Conectado", "Desconectado"},
    {"door", "Aberta", "Fechada"},
    {"garage_door", "Aberto", "Fechado"},
    {"gas", "Detectado", "Normal"},
    {"heat", "Quente", "Normal"},
    {"light", "Claro", "Escuro"},
    {"lock", "Destrancada", "Trancada"},
    {"moisture", "Molhado", "Seco"},
    {"motion", "Movimento", "Parado"},
    {"moving", "Movendo", "Parado"},
    {"occupancy", "Ocupado", "Livre"},
    {"opening", "Aberto", "Fechado"},
    {"presence", "Presente", "Ausente"},
    {"problem", "Problema", "OK"},
    {"running", "Rodando", "Parado"},
    {"safety", "Inseguro", "Seguro"},
    {"smoke", "Fumaça", "Normal"},
    {"sound", "Som", "Silêncio"},
    {"tamper", "Violado", "Normal"},
    {"update", "Disponível", "Atualizado"},
    {"vibration", "Vibrando", "Parado"},
    {"window", "Aberta", "Fechada"},
};

/// @brief Portuguese label of the common states of the other domains.
struct ScreensaverStateLabel {
  const char *state;
  const char *label;
};

static constexpr ScreensaverStateLabel SCREENSAVER_STATES[] = {
    {"on", "Ligado"},
    {"off", "Desligado"},
    {"open", "Aberta"},
    {"closed", "Fechada"},
    {"opening", "Abrindo"},
    {"closing", "Fechando"},
    {"locked", "Trancada"},
    {"unlocked", "Destrancada"},
    {"locking", "Trancando"},
    {"unlocking", "Destrancando"},
    {"jammed", "Travada"},
    {"home", "Em casa"},
    {"not_home", "Fora"},
    {"heat", "Aquecer"},
    {"cool", "Resfriar"},
    {"heat_cool", "Auto"},
    {"auto", "Auto"},
    {"dry", "Secar"},
    {"fan_only", "Ventilar"},
    {"playing", "Tocando"},
    {"paused", "Pausado"},
    {"idle", "Parado"},
    {"standby", "Em espera"},
    {"buffering", "Carregando"},
    {"cleaning", "Limpando"},
    {"docked", "Na base"},
    {"returning", "Voltando"},
    {"mowing", "Cortando"},
    {"active", "Ativo"},
    {"disarmed", "Desarmado"},
    {"armed_home", "Em casa"},
    {"armed_away", "Ausente"},
    {"armed_night", "Noturno"},
    {"armed_vacation", "Férias"},
    {"armed_custom_bypass", "Desvio"},
    {"arming", "Armando"},
    {"pending", "Pendente"},
    {"triggered", "Disparado"},
    {"above_horizon", "Dia"},
    {"below_horizon", "Noite"},
    {"unavailable", "Indisponível"},
};

/// @brief The state as the line shows it.
static std::string screensaver_format(const ScreensaverLine &line) {
  if (api_stale || line.state.empty() || line.state == "unknown") {
    return "--";
  }
  const char *state = line.state.c_str();
  if (line.domain == "binary_sensor" && (line.state == "on" || line.state == "off")) {
    for (const ScreensaverBinaryLabel &label : SCREENSAVER_BINARY) {
      if (line.device_class == label.device_class) {
        return line.state == "on" ? label.on : label.off;
      }
    }
  }
  const optional<float> number = parse_number<float>(line.state);
  if (number.has_value()) {
    char buffer[24];
    const char *dot = strchr(state, '.');
    if (dot != nullptr && strlen(dot + 1) > 1) {
      snprintf(buffer, sizeof(buffer), "%.1f", *number);  // At most one decimal
    } else {
      snprintf(buffer, sizeof(buffer), "%s", state);
    }
    const char decimal =
        (decimal_separator_str == nullptr || decimal_separator_str->empty()) ? '.' : (*decimal_separator_str)[0];
    std::string text = adjustDecimalSeparator(buffer, decimal);
    if (!line.unit.empty()) {
      const bool joined = (line.unit == "%");
      text += (joined || units_separator_str == nullptr) ? "" : *units_separator_str;
      text += line.unit;
    }
    return text;
  }
  for (const ScreensaverStateLabel &label : SCREENSAVER_STATES) {
    if (line.state == label.state) {
      return label.label;
    }
  }
  return line.state;
}

/// @brief Write the name and the state of a line (0-based).
static void screensaver_line_send(uint8_t index) {
  const ScreensaverLine &line = screensaver_lines[index];
  char variable[4];
  const bool shown = line.bound || !line.name.empty();
  snprintf(variable, sizeof(variable), "n%u", static_cast<unsigned>(index + 1));
  screensaver_write(variable, shown ? line.name : "");
  variable[0] = 'v';
  screensaver_write(variable, line.bound ? screensaver_format(line) : "");
}

void screensaver_temp(const char *text) {
  const std::string value = (text != nullptr) ? text : "";
  if (value == screensaver_temp_text) {
    return;
  }
  screensaver_temp_text = value;
  screensaver_write("temp", value);
  screensaver_redraw();
}

void screensaver_line(uint8_t line, const std::string &name, const std::string &unit) {
  if (line < 1 || line > SCREENSAVER_LINES) {
    ESP_LOGW(TAG, "No screensaver line %u", static_cast<unsigned>(line));
    return;
  }
  ScreensaverLine &target = screensaver_lines[line - 1];
  if (target.name == name && target.unit == unit) {
    return;
  }
  target.name = name;
  target.unit = unit;
  screensaver_line_send(line - 1);
  screensaver_redraw();
}

void screensaver_send() {
  screensaver_write("temp", screensaver_temp_text);
  for (uint8_t i = 0; i < SCREENSAVER_LINES; ++i) {
    screensaver_line_send(i);
  }
  screensaver_redraw();
}

#ifdef NSPANEL_ESSENTIAL_SUBSCRIBE
void screensaver_sub_render(const SubBinding &binding, const SubRuntime & /*rt*/, const char *state, bool /*visible*/) {
  const char *component = binding.component;
  if (strncmp(component, "ss", 2) != 0 || component[2] < '1' || component[2] > '0' + SCREENSAVER_LINES ||
      component[3] != '\0') {
    ESP_LOGW(TAG, "'%s' is not a screensaver line", component);
    return;
  }
  ScreensaverLine &line = screensaver_lines[component[2] - '1'];
  const char *dot = strchr(binding.entity, '.');
  line.domain = (dot != nullptr) ? std::string(binding.entity, dot - binding.entity) : "";
  line.device_class = binding.device_class;
  line.bound = true;
  // The classification hands an unusable state over as nullptr or empty: "--" until there is a value
  const std::string value = (state != nullptr) ? state : "";
  if (value == line.state) {
    return;
  }
  line.state = value;
  ESP_LOGD(TAG, "Line %c: %s", component[2], value.c_str());
  screensaver_line_send(component[2] - '1');
  screensaver_redraw();
}
#endif  // NSPANEL_ESSENTIAL_SUBSCRIBE

}  // namespace esphome::nspanel_essential

#endif  // NSPANEL_ESSENTIAL_PAGE_SCREENSAVER
