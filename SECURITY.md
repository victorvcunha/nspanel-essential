# Security policy

**English** · [Português](SECURITY.pt-BR.md)

## Supported versions

Only the latest version receives security fixes. Keep firmware, `.tft` and blueprint updated together.

## Reporting a vulnerability

Do not report vulnerabilities in public issues. Use GitHub's
[private vulnerability reporting](https://github.com/victorvcunha/nspanel-essential/security/advisories/new), with:

- a description of the vulnerability and its impact;
- the affected component (firmware, `.tft` or blueprint) and its version;
- the steps to reproduce it.

This is a personal project, maintained in free time: answers have no guaranteed deadline.

## Scope

In scope: the ESPHome configuration and the components in this repository, the `.tft` and the blueprint.

Out of scope: vulnerabilities of ESPHome, Home Assistant or the Nextion firmware themselves (report them to the corresponding project,
such as [ESPHome](https://github.com/esphome/esphome/security) or [Home Assistant](https://github.com/home-assistant/core/security)), and
problems caused by the user's configuration, such as turning off the API encryption or using a weak OTA password.
