# Network

**English** · [Português](pt-BR/network.md)

How the panel connects to Wi-Fi, how it gets its IP, gateway and DNS, which connections it makes, why it may need the internet
and which firewall rules allow that.

## Summary

- The panel uses 2.4 GHz Wi-Fi. The ESP32 does not support 5 GHz.
- By default, the IP, the gateway and the DNS come from the router (DHCP).
- Home Assistant and the ESPHome Device Builder are the ones that connect to the panel. By default, the time comes from Home Assistant.
- With the default configuration, the panel only needs the internet to download the `.tft` from GitHub.
  Customizations that reach the internet, like public [time servers](customization.md#time-server-sntp),
  need their own rules.
- There is no telemetry, usage analytics or cloud. Nothing about your home or Home Assistant leaves your network.

Everything on this page is a customization of the panel's YAML (see [Customization](customization.md#how-to-customize)).
The full list of options is in the ESPHome [Wi-Fi component](https://esphome.io/components/wifi/).

## Wi-Fi

The network name and password are the `wifi_ssid` and `wifi_password` substitutions.
To change them on an installed panel, see [Change the Wi-Fi password](howto.md#change-the-wi-fi-password).

Hidden network:

```yaml
wifi:
  networks:
    - id: !extend wifi_default
      hidden: true
  fast_connect: true
```

Two networks (the panel tries the higher priority first):

```yaml
wifi:
  networks:
    - id: !extend wifi_default
      priority: 10
    - ssid: !secret wifi_ssid_backup
      password: !secret wifi_password_backup
      priority: 0
```

## IP address

By default it comes from the router's DHCP, with no configuration.

> [!TIP]
> To keep the same IP, prefer a DHCP reservation on the router to a static IP on the panel:
> the gateway and the DNS stay automatic and the address changes without flashing the firmware again.

Static IP on the panel:

```yaml
wifi:
  networks:
    - id: !extend wifi_default
      manual_ip:
        static_ip: 192.168.0.123  # Outside the DHCP range
        gateway: 192.168.0.1      # Usually the router
        subnet: 255.255.255.0
        dns1: 192.168.0.1         # Needed to download the .tft from GitHub
        dns2: 1.1.1.1             # Optional
```

With a static IP, DHCP is not used for anything: without `dns1`, the panel has no DNS.

The ESPHome Device Builder finds the panel by name (`<device_name>.local`). If that does not work on your network, or while
changing the IP, give it the address:

```yaml
wifi:
  use_address: 192.168.0.100  # The panel's current IP
```

To change a static IP, put the old address in `use_address`, install once, then change it to the new one (or delete it).

## Gateway and DNS

The **gateway** forwards traffic out of the panel's subnet: downloading the `.tft` from GitHub, reaching a public DNS or
a server on another subnet. With Home Assistant on the same subnet, everyday use does not depend on it.

The **DNS** turns names into IPs. The panel only needs it to connect to a name: the `.tft` server
(`raw.githubusercontent.com`, by default) and time servers configured by name.
Without DNS, serve the `.tft` from a local server by IP (see [Without internet](#without-internet)).

> [!TIP]
> For a local server, prefer the IP in the URL (`http://192.168.0.100:8123/...`) to `homeassistant.local`: `.local` names use
> mDNS, which may not cross subnets.

## Different subnets and VLANs

With the panel on another subnet or VLAN:

- Discovery (mDNS) does not cross subnets, unless the router repeats it. Add the panel to the ESPHome integration by IP and
  use [`use_address`](#ip-address) in the ESPHome Device Builder.
- Give the panel a fixed IP (DHCP reservation or manual IP).
- Allow the [Firewall](#firewall) connections between the subnets.

## Connection with Home Assistant

Home Assistant connects to the panel through the ESPHome native API (TCP 6053): entities, actions, blueprint settings and time.
The ESPHome Device Builder uses the same port for the logs and TCP 3232 for OTA.
To encrypt them, see [API](customization.md#api-encryption) and [OTA](customization.md#ota-encryption).

Sometimes the ESP says it is connected when it is not, and only a restart fixes it. That is why the panel restarts after
15 minutes without Wi-Fi (the ESPHome default) or 60 minutes without Home Assistant (this project's default). To change it
(or `0s` to turn it off):

```yaml
api:
  reboot_timeout: 15min
```

The Wi-Fi one changes the same way, with `wifi: reboot_timeout:`.

## Internet

### Why the panel reaches the internet

The NSPanel has two processors: the ESP32, with the ESPHome firmware, and the Nextion screen, with the `.tft`. Both must be on
compatible versions. The firmware is installed over the local network, but the `.tft` is downloaded by the panel itself, from:

```text
https://raw.githubusercontent.com/victorvcunha/nspanel-essential/v<version>/hmi/nspanel_portrait.tft
```

The download only happens on the automatic upload (about 65 s after boot, when the screen's `.tft` does not match the firmware,
usually once after updating the firmware), on the **Update TFT display** button, on the `upload_tft` action or on the
**Scan baud rate** button. Otherwise, the panel does not reach the internet, except with public time servers in `sntp_servers`.

### What is exchanged

During the upload, the panel makes plain HTTPS requests (`HEAD` and `GET`, in parts with `Range`) to that URL. Only the URL and generic
headers go out; the server sees your public IP and, from the URL, the version. Nothing is sent. Each download is about 13.5 MB.

> [!NOTE]
> The connection is encrypted, but the panel does not check the server's certificate (a limitation of the ESPHome Nextion component).
> If that worries you, [serve the `.tft` locally](#without-internet).

### Blocking the internet

Everyday use does not change: Home Assistant, pages, buttons, relays, thermostat and OTA keep working.
Only the `.tft` download fails. When an upload is needed and the download fails, the panel shows the upload screen, tries several
times and restarts; as the `.tft` is still outdated, it tries again on the next boot, and is practically unusable until it succeeds.
With `upload_tft_automatically: false`, it does not try on its own, but runs with an outdated `.tft`.

### Without internet

- **Allow it only during updates:** open the internet rules only while updating the firmware (and the `.tft` right after).
- **Serve the `.tft` locally:** download `nspanel_portrait.tft` from the [release](https://github.com/victorvcunha/nspanel-essential/releases)
  of the firmware's version, put it on a local server (Home Assistant's `www` folder, served at `/local/`) and point
  `nextion_update_base_url` to the folder. See [Serve the `.tft` from Home Assistant](addon_upload_tft.md#serve-the-tft-from-home-assistant).

## Firewall

Connections to the panel:

| Source | Destination | Protocol / port | What for |
| :- | :- | :- | :- |
| Home Assistant | Panel | TCP 6053 | ESPHome native API |
| ESPHome Device Builder | Panel | TCP 6053 | Logs |
| ESPHome Device Builder | Panel | TCP 3232 | OTA |
| Any | Panel | UDP 5353 | Discovery (mDNS), same subnet only |

Connections from the panel:

| Destination | Protocol / port | What for |
| :- | :- | :- |
| DHCP server | UDP 67/68 | IP, gateway and DNS (not with a static IP) |
| DNS server | UDP/TCP 53 | Resolve names, like `raw.githubusercontent.com` |
| `raw.githubusercontent.com` | TCP 443 (HTTPS) | `.tft` download |
| Time servers in `sntp_servers` (optional) | UDP 123 (NTP) | Time |
| Local `.tft` server (optional) | The URL's port, like TCP 8123 | `.tft` download |

> [!TIP]
> Create the GitHub rule by name (FQDN), if the firewall allows it: the IPs of `raw.githubusercontent.com` belong to a CDN and change without notice.

Outside the panel, the ESPHome Device Builder downloads the packages from `github.com` (the `remote_package`, every 5 minutes by default)
and the build tools, and Home Assistant downloads the blueprint from `raw.githubusercontent.com` when importing it.
