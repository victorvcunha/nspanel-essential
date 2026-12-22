# Addon: proxy Bluetooth

[English](../addon_bluetooth_proxy.md) · **Português**

Transforma o painel num [proxy Bluetooth](https://esphome.io/components/bluetooth_proxy/) do ESPHome, ampliando o alcance do
Bluetooth do Home Assistant: serve para dispositivos Bluetooth perto do painel e para rastrear dispositivos BLE (celulares, etiquetas)
de cômodo em cômodo. Para poupar recursos, a busca BLE só roda enquanto o Home Assistant está conectado ao painel.

> [!IMPORTANT]
> O Bluetooth usa bastante memória e aumenta muito o tamanho do firmware.
> Veja [Memória](customization.md#memória) e [Reduzir o uso da flash](customization.md#reduzir-o-uso-da-flash).

## Instalação

Acrescente o arquivo à lista `files:`, depois do pacote básico:

```yaml
packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
      - esphome/nspanel_esphome_addon_bluetooth_proxy.yaml
```

| Substitution | Padrão | O que faz |
| --- | --- | --- |
| `bluetooth_proxy_active_scan` | `"true"` | Pede respostas de busca aos dispositivos: mais dados (como nomes), mais uso do rádio. |

O addon de [gravação do TFT](addon_upload_tft.md) para o Bluetooth e libera a memória antes de gravar, então os dois funcionam juntos.

## No Home Assistant

O Home Assistant descobre o painel como um adaptador Bluetooth, em **Configurações** > **Dispositivos e serviços** > **Bluetooth**.
Nenhuma entidade nova aparece na página do painel.
