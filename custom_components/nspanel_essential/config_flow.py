"""Config flow: a single entry, with no fields (the panels are configured in the blueprint).

Picking the integration in "Add integration" adds it right away. Only one per Home Assistant (single_config_entry).
On the integration's page, "Add panel" creates the panel's file in the ESPHome Device Builder (a subentry per panel).
"""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, ConfigSubentryFlow, SubentryFlowResult
from homeassistant.core import callback

from . import device_files

DOMAIN = "nspanel_essential"


class NSPanelEssentialConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        return self.async_create_entry(title="NSPanel Essential", data={})

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        return {"panel": PanelSubentryFlow}


class PanelSubentryFlow(ConfigSubentryFlow):
    """Add panel: writes /config/esphome/<device_name>.yaml, ready to install from the ESPHome Device Builder."""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            name = user_input["device_name"].strip().lower()
            friendly_name = user_input.get("friendly_name", "").strip() or name
            esphome_folder = self.hass.config.path("esphome")
            if not device_files.valid_name(name):
                errors["device_name"] = "invalid_name"
            else:
                created = await self.hass.async_add_executor_job(
                    device_files.create_device, esphome_folder, name, friendly_name,
                    self.hass.config.units.temperature_unit)
                if not created:
                    errors["device_name"] = "already_exists"
                else:
                    return self.async_create_entry(title=friendly_name, data={"device_name": name},
                                                   unique_id=name, description_placeholders={"name": name})
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(vol.Schema({
                vol.Required("device_name"): str,
                vol.Optional("friendly_name", default=""): str,
            }), user_input),
            errors=errors,
        )
