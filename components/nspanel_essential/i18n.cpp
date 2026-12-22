// i18n.cpp

#include "i18n.h"

namespace esphome::nspanel_essential {

Lang ui_lang = Lang::EN;

Lang language_from_code(const std::string &code) {
  if (code.size() >= 2 && (code[0] == 'p' || code[0] == 'P') && (code[1] == 't' || code[1] == 'T')) {
    return Lang::PT;
  }
  return Lang::EN;
}

const char *language_code() { return ui_lang == Lang::PT ? "pt" : "en"; }

static constexpr Tr WEEKDAYS[7] = {
    {"Monday", "Segunda-feira"},  {"Tuesday", "Terça-feira"}, {"Wednesday", "Quarta-feira"},
    {"Thursday", "Quinta-feira"}, {"Friday", "Sexta-feira"},  {"Saturday", "Sábado"},
    {"Sunday", "Domingo"},
};

static constexpr Tr WEEKDAYS_SHORT[7] = {
    {"Mon", "Seg"}, {"Tue", "Ter"}, {"Wed", "Qua"}, {"Thu", "Qui"}, {"Fri", "Sex"}, {"Sat", "Sáb"}, {"Sun", "Dom"},
};

static constexpr Tr MONTHS[12] = {
    {"January", "Janeiro"},    {"February", "Fevereiro"}, {"March", "Março"},       {"April", "Abril"},
    {"May", "Maio"},           {"June", "Junho"},         {"July", "Julho"},        {"August", "Agosto"},
    {"September", "Setembro"}, {"October", "Outubro"},    {"November", "Novembro"}, {"December", "Dezembro"},
};

static constexpr Tr MONTHS_SHORT[12] = {
    {"Jan", "Jan"}, {"Feb", "Fev"}, {"Mar", "Mar"}, {"Apr", "Abr"}, {"May", "Mai"}, {"Jun", "Jun"},
    {"Jul", "Jul"}, {"Aug", "Ago"}, {"Sep", "Set"}, {"Oct", "Out"}, {"Nov", "Nov"}, {"Dec", "Dez"},
};

static constexpr Tr RELATIVE_DAYS[5] = {
    {"Today", "Hoje"},          {"Tomorrow", "Amanhã"},     {"In 2 days", "Em 2 dias"},
    {"In 3 days", "Em 3 dias"}, {"In 4 days", "Em 4 dias"},
};

const char *weekday_name(int day, bool abbreviated) {
  if (day < 0 || day > 6) {
    return "";
  }
  return tr(abbreviated ? WEEKDAYS_SHORT[day] : WEEKDAYS[day]);
}

const char *month_name(int month, bool abbreviated) {
  if (month < 0 || month > 11) {
    return "";
  }
  return tr(abbreviated ? MONTHS_SHORT[month] : MONTHS[month]);
}

const char *relative_day(int days) {
  if (days < 0 || days > 4) {
    return "";
  }
  return tr(RELATIVE_DAYS[days]);
}

}  // namespace esphome::nspanel_essential
