"""The panel's file in the ESPHome Device Builder, created by "Add panel".

Nothing here imports Home Assistant, so it can be tested on its own. Everything is blocking (runs in the executor).
"""
from __future__ import annotations

import base64
import os
import re
import secrets

REPOSITORY = "https://github.com/victorvcunha/nspanel-essential"
# ESPHome device names: lowercase letters, numbers, hyphens and underscores, up to 31 characters
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9_-]{0,29}[a-z0-9])?$")


def valid_name(name: str) -> bool:
    return bool(NAME_RE.match(name))


def device_text(name: str, friendly_name: str, temp_units: str) -> str:
    """The panel's YAML: the same as the installation guide, with a new API key."""
    key = base64.b64encode(secrets.token_bytes(32)).decode()
    friendly_name = (friendly_name or name).replace('"', "'")
    return f"""# Created by the NSPanel Essential integration. The firmware comes from GitHub (ref: latest), and the panel downloads
# the .tft of the same release. The panel's settings (buttons, summary, language...) are in the blueprint.
substitutions:
  device_name: "{name}"
  friendly_name: "{friendly_name}"
  wifi_ssid: !secret wifi_ssid
  wifi_password: !secret wifi_password
  api_encryption_key: "{key}"  # This panel's key for the API and OTA
  ota_encryption: true
  temp_units: "{temp_units}"
  upload_tft_automatically: true

# Customizations
##### My customization - Start #####
##### My customization - End #####

packages:
  remote_package:
    url: {REPOSITORY}
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml  # Basic package
      # Optional add-ons:
      # - esphome/nspanel_esphome_addon_display_light.yaml    # Screen as a light in HA
      # - esphome/nspanel_esphome_addon_bluetooth_proxy.yaml  # Bluetooth proxy
"""


def create_device(esphome_folder: str, name: str, friendly_name: str, temp_units: str) -> bool:
    """Create <esphome_folder>/<name>.yaml. Return False, without touching it, if the file already exists."""
    path = os.path.join(esphome_folder, f"{name}.yaml")
    if os.path.exists(path):
        return False
    os.makedirs(esphome_folder, exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        f.write(device_text(name, friendly_name, temp_units))
    return True
