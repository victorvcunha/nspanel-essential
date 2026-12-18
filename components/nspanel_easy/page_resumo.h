// page_resumo.h

#pragma once

#if defined(NSPANEL_EASY_PAGE_ENTITIES) && defined(NSPANEL_EASY_SUBSCRIBE)

#include <cstdint>

#include "api_subscriptions.h"

/**
 * @file page_resumo.h
 * @brief NSPanel Essential: the summary page (entitypage01) drawn from subscriptions.
 *
 * The Blueprint binds the entity of each card, and the panel follows its state:
 * - `cardNN`: highlights the card (cyan border) while the entity is active;
 * - `cardNN:a`: the same, as an alert (amber border and value);
 * - `cardNN:d`: a tap on the card opens the details page of the entity, on the panel.
 *   Without it, the tap goes to Home Assistant as a `button_click` event.
 *
 * The highlight of the 8 cards is sent to the TFT in the global variable
 * `entitypage01.destaque`, 2 bits per card (0 normal, 1 active, 2 alert), card 1
 * in the lowest bits. The page applies it with its `destaque_tm` timer.
 */

namespace esphome::nspanel_easy {

/// @brief Number of cards on the summary page.
static constexpr uint8_t RESUMO_CARDS = 8;

/// @brief Highlight of a card, as the TFT reads it.
enum ResumoDestaque : uint8_t {
  RESUMO_NORMAL = 0,
  RESUMO_ATIVO = 1,
  RESUMO_ALERTA = 2,
};

/**
 * @brief Parse a summary card target, e.g. "card03" or "card03:a".
 * @param component Component name of the binding.
 * @param card Receives the card index, 0-based.
 * @param role Receives the role suffix: '\0' (active), 'a' (alert) or 'd' (details on tap).
 * @return false when the component is not a card target.
 */
bool resumo_parse_target(const char *component, uint8_t &card, char &role);

/**
 * @brief Whether a card's state counts as active.
 * Like the other subscriptions, plus a numeric value at or below zero counting as inactive.
 * @param domain Domain of the bound entity.
 * @param state Effective state string.
 * @param visible Visibility from the generic classification.
 * @return true when the card is highlighted.
 */
bool resumo_state_active(SubDomain domain, const char *state, bool visible);

/// @brief Render a summary card binding (see SubRenderFn).
void resumo_sub_render(const SubBinding &binding, const SubRuntime &rt, const char *state, bool visible);

/// @brief Send the highlight of every card to the TFT, e.g. after a display restart.
void resumo_send();

/**
 * @brief Entity a tap on a card opens, when the card has a `cardNN:d` binding.
 * @param component The touched component, e.g. "card03".
 * @return The entity_id, or nullptr when the tap goes to Home Assistant.
 */
const char *resumo_tap_entity(const char *component);

}  // namespace esphome::nspanel_easy

#endif  // NSPANEL_EASY_PAGE_ENTITIES && NSPANEL_EASY_SUBSCRIBE
