"""Blueprint file handling for the NSPanel Essential integration.

Nothing here imports Home Assistant, so it can be tested on its own. Everything is blocking (runs in the executor).
"""
from __future__ import annotations

import os

FOLDER = os.path.dirname(os.path.abspath(__file__))
BLUEPRINT = os.path.join(FOLDER, "blueprints", "nspanel_essential_blueprint.yaml")
# The same path Home Assistant uses when the blueprint is imported from GitHub (blueprints/automation/<user>/<file>),
# so automations created from an imported blueprint keep working and get the updates.
DESTINATION = ("blueprints", "automation", "victorvcunha", "nspanel_essential_blueprint.yaml")
# The blueprint's "Home Assistant language" option reads this variable (templates cannot read the HA language)
HA_LANGUAGE_LINE = "  ha_language: en  # NSPANEL_ESSENTIAL_HA_LANGUAGE\n"


def language(ha_language: str | None) -> str:
    """The language of the integration's messages: Portuguese if Home Assistant is in Portuguese; otherwise, English."""
    return "pt" if (ha_language or "").lower().startswith("pt") else "en"


def install_blueprint(destination: str, ha_language: str | None = None) -> bool:
    """Copy the integration's blueprint to the destination, with the Home Assistant language written in it.

    Return True if the file was created or changed.
    """
    with open(BLUEPRINT, encoding="utf-8") as f:
        new = f.read()
    new = new.replace(HA_LANGUAGE_LINE, HA_LANGUAGE_LINE.replace(" en ", f" {language(ha_language)} ", 1), 1)
    if os.path.exists(destination):
        with open(destination, encoding="utf-8") as f:
            if f.read() == new:
                return False
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    temporary = destination + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    os.replace(temporary, destination)
    return True
