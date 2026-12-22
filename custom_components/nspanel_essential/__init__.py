"""NSPanel Essential: installs the blueprint and keeps it on the integration's version.

- After Home Assistant starts, copies the blueprint to blueprints/automation/victorvcunha/nspanel_essential_blueprint.yaml
  (the same path as an import from GitHub), with the HA language written in it for its "Home Assistant language"
  option, and reloads the automations when it changed (also when the HA language changed).
- Shows a notification when the integration is installed or updated, reminding to update the panels' firmware.
- "Add panel", on the integration's page, creates the panel's file in the ESPHome Device Builder (config_flow.py).

The firmware comes from the ESPHome Device Builder and the .tft from the GitHub release, as before.
"""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.loader import async_get_integration

from . import blueprint_files

DOMAIN = "nspanel_essential"
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

# Messages in the Home Assistant language (Portuguese if it is in Portuguese; otherwise, English)
MESSAGES = {
    "pt": {
        "installed": "NSPanel Essential {version} instalado. O blueprint \"NSPanel Essential Configuration\" está em "
                     "Configurações > Automações e cenas > Blueprints: crie uma automação por painel. Para criar o "
                     "arquivo de um painel novo no ESPHome, use \"Adicionar painel\" na página da integração.",
        "updated": "NSPanel Essential atualizado para {version}, com o blueprint novo. Atualize agora o firmware de "
                   "cada painel no ESPHome Device Builder (\"Clean Build Files\" e depois \"Install\" > "
                   "\"Wirelessly\"); o painel grava o .tft novo sozinho em seguida.",
    },
    "en": {
        "installed": "NSPanel Essential {version} installed. The \"NSPanel Essential Configuration\" blueprint is in "
                     "Settings > Automations & scenes > Blueprints: create one automation per panel. To create a new "
                     "panel's file in ESPHome, use \"Add panel\" on the integration's page.",
        "updated": "NSPanel Essential updated to {version}, with the new blueprint. Now update each panel's firmware in "
                   "the ESPHome Device Builder (\"Clean Build Files\", then \"Install\" > \"Wirelessly\"); the panel "
                   "writes the new .tft on its own afterwards.",
    },
}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Install the blueprint once Home Assistant has started."""

    async def sync(_hass: HomeAssistant) -> None:
        await _sync(hass)

    entry.async_on_unload(async_at_started(hass, sync))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return True


async def _sync(hass: HomeAssistant) -> None:
    version = str((await async_get_integration(hass, DOMAIN)).version)
    destination = hass.config.path(*blueprint_files.DESTINATION)
    changed = await hass.async_add_executor_job(blueprint_files.install_blueprint, destination,
                                                hass.config.language)

    store = Store(hass, 1, DOMAIN)
    previous = (await store.async_load() or {}).get("version")
    if previous != version:
        await store.async_save({"version": version})

    if changed:
        # Automations read the blueprint again on reload
        await hass.services.async_call("automation", "reload", blocking=True)
    if previous is None:
        await _notify(hass, "installed", version)
    elif previous != version:
        await _notify(hass, "updated", version)


async def _notify(hass: HomeAssistant, key: str, version: str) -> None:
    message = MESSAGES[blueprint_files.language(hass.config.language)][key].format(version=version)
    await hass.services.async_call("persistent_notification", "create", {
        "notification_id": DOMAIN, "title": "NSPanel Essential", "message": message})
