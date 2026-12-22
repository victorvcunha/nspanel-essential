"""Config flow: a single entry, with no fields (the panels are configured in the blueprint).

Picking the integration in "Add integration" adds it right away. Only one per Home Assistant (single_config_entry).
"""
from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

DOMAIN = "nspanel_essential"


class NSPanelEssentialConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        return self.async_create_entry(title="NSPanel Essential", data={})
