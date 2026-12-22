# Rede

[English](../network.md) · **Português**

Como o painel se conecta ao Wi-Fi, como recebe o IP, o gateway e o DNS, que conexões faz, por que pode precisar de internet
e que regras de firewall liberam isso.

## Resumo

- O painel usa Wi-Fi de 2,4 GHz. O ESP32 não suporta 5 GHz.
- Por padrão, o IP, o gateway e o DNS vêm do roteador (DHCP).
- O Home Assistant e o ESPHome Device Builder é que se conectam ao painel. Por padrão, a hora vem do Home Assistant.
- Com a configuração padrão, o painel só precisa de internet para baixar o `.tft` do GitHub.
  Personalizações que acessam a internet, como [servidores de hora](customization.md#servidor-de-hora-sntp) públicos,
  precisam das próprias regras.
- Não há telemetria, análise de uso ou nuvem. Nada sobre a sua casa ou o Home Assistant sai da sua rede.

Tudo nesta página é personalização do YAML do painel (veja [Personalização](customization.md#como-personalizar)).
A lista completa de opções está no [componente Wi-Fi](https://esphome.io/components/wifi/) do ESPHome.

## Wi-Fi

O nome e a senha da rede são as substitutions `wifi_ssid` e `wifi_password`.
Para trocar num painel instalado, veja [Trocar a senha do Wi-Fi](howto.md#trocar-a-senha-do-wi-fi).

Rede oculta:

```yaml
wifi:
  networks:
    - id: !extend wifi_default
      hidden: true
  fast_connect: true
```

Duas redes (o painel tenta primeiro a de maior prioridade):

```yaml
wifi:
  networks:
    - id: !extend wifi_default
      priority: 10
    - ssid: !secret wifi_ssid_reserva
      password: !secret wifi_password_reserva
      priority: 0
```

## Endereço IP

Por padrão vem do DHCP do roteador, sem configuração.

> [!TIP]
> Para manter o mesmo IP, prefira uma reserva de DHCP no roteador a um IP fixo no painel:
> o gateway e o DNS continuam automáticos e o endereço muda sem regravar o firmware.

IP fixo no painel:

```yaml
wifi:
  networks:
    - id: !extend wifi_default
      manual_ip:
        static_ip: 192.168.0.123  # Fora da faixa do DHCP
        gateway: 192.168.0.1      # Normalmente o roteador
        subnet: 255.255.255.0
        dns1: 192.168.0.1         # Necessário para baixar o .tft do GitHub
        dns2: 1.1.1.1             # Opcional
```

Com IP fixo, o DHCP não é usado para nada: sem `dns1`, o painel fica sem DNS.

O ESPHome Device Builder acha o painel pelo nome (`<device_name>.local`). Se isso não funcionar na sua rede, ou durante a troca
do IP, informe o endereço:

```yaml
wifi:
  use_address: 192.168.0.100  # O IP atual do painel
```

Para trocar um IP fixo, ponha o endereço antigo em `use_address`, instale uma vez, e depois troque pelo novo (ou apague).

## Gateway e DNS

O **gateway** encaminha o tráfego para fora da sub-rede do painel: baixar o `.tft` do GitHub, chegar a um DNS público ou a
um servidor em outra sub-rede. Com o Home Assistant na mesma sub-rede, o uso diário não depende dele.

O **DNS** traduz nomes em IPs. O painel só precisa dele para conectar a um nome: o servidor do `.tft`
(`raw.githubusercontent.com`, por padrão) e servidores de hora configurados por nome.
Sem DNS, sirva o `.tft` de um servidor local pelo IP (veja [Sem internet](#sem-internet)).

> [!TIP]
> Para um servidor local, prefira o IP na URL (`http://192.168.0.100:8123/...`) a `homeassistant.local`: nomes `.local` usam
> mDNS, que pode não atravessar sub-redes.

## Sub-redes e VLANs diferentes

Com o painel em outra sub-rede ou VLAN:

- A descoberta (mDNS) não atravessa sub-redes, a não ser que o roteador repita. Adicione o painel à integração ESPHome pelo IP e
  use [`use_address`](#endereço-ip) no ESPHome Device Builder.
- Dê ao painel um IP fixo (reserva de DHCP ou IP manual).
- Libere as conexões de [Firewall](#firewall) entre as sub-redes.

## Conexão com o Home Assistant

O Home Assistant se conecta ao painel pela API nativa do ESPHome (TCP 6053): entidades, ações, configurações do blueprint e hora.
O ESPHome Device Builder usa a mesma porta para os logs e a TCP 3232 para o OTA.
Para criptografar, veja [API](customization.md#criptografia-da-api) e [OTA](customization.md#criptografia-do-ota).

Às vezes o ESP diz que está conectado sem estar, e só um reinício resolve. Por isso o painel reinicia quando fica
15 minutos sem Wi-Fi (padrão do ESPHome) ou 60 minutos sem o Home Assistant (padrão deste projeto). Para mudar (ou `0s` para desligar):

```yaml
api:
  reboot_timeout: 15min
```

O do Wi-Fi muda do mesmo jeito, com `wifi: reboot_timeout:`.

## Internet

### Por que o painel acessa a internet

O NSPanel tem dois processadores: o ESP32, com o firmware ESPHome, e a tela Nextion, com o `.tft`. Os dois precisam estar em
versões compatíveis. O firmware é instalado pela rede local, mas o `.tft` é baixado pelo próprio painel, de:

```text
https://raw.githubusercontent.com/victorvcunha/nspanel-essential/v<versão>/hmi/nspanel_portrait.tft
```

O download só acontece na gravação automática (cerca de 65 s depois da partida, quando o `.tft` da tela não bate com o firmware,
normalmente uma vez depois de atualizar o firmware), no botão **Update TFT display**, na ação `upload_tft` ou no botão
**Scan baud rate**. Fora isso, o painel não acessa a internet, a não ser com servidores de hora públicos em `sntp_servers`.

### O que é trocado

Na gravação, o painel faz pedidos HTTPS comuns (`HEAD` e `GET`, em partes com `Range`) para essa URL. Só vão a URL e cabeçalhos
genéricos; o servidor vê o seu IP público e, pela URL, a versão. Nada é enviado. Cada download tem cerca de 13,5 MB.

> [!NOTE]
> A conexão é criptografada, mas o painel não confere o certificado do servidor (limitação do componente Nextion do ESPHome).
> Se isso preocupa, [sirva o `.tft` localmente](#sem-internet).

### Bloqueando a internet

O uso diário não muda: Home Assistant, páginas, botões, relés, termostato e OTA continuam funcionando.
Só o download do `.tft` falha. Quando uma gravação é necessária e o download falha, o painel mostra a tela de gravação, tenta várias
vezes e reinicia; como o `.tft` continua desatualizado, tenta de novo na próxima partida, e fica praticamente inutilizável até conseguir.
Com `upload_tft_automatically: false`, ele não tenta sozinho, mas roda com um `.tft` desatualizado.

### Sem internet

- **Liberar só nas atualizações:** abra as regras de internet só enquanto atualiza o firmware (e o `.tft` em seguida).
- **Servir o `.tft` localmente:** baixe o `nspanel_portrait.tft` da [release](https://github.com/victorvcunha/nspanel-essential/releases)
  da versão do firmware, ponha num servidor local (a pasta `www` do Home Assistant, servida em `/local/`) e aponte
  `nextion_update_base_url` para a pasta. Veja [Servir o `.tft` pelo Home Assistant](addon_upload_tft.md#servir-o-tft-pelo-home-assistant).

## Firewall

Conexões para o painel:

| Origem | Destino | Protocolo / porta | Para quê |
| :- | :- | :- | :- |
| Home Assistant | Painel | TCP 6053 | API nativa do ESPHome |
| ESPHome Device Builder | Painel | TCP 6053 | Logs |
| ESPHome Device Builder | Painel | TCP 3232 | OTA |
| Qualquer | Painel | UDP 5353 | Descoberta (mDNS), só na mesma sub-rede |

Conexões do painel:

| Destino | Protocolo / porta | Para quê |
| :- | :- | :- |
| Servidor DHCP | UDP 67/68 | IP, gateway e DNS (não com IP fixo) |
| Servidor DNS | UDP/TCP 53 | Resolver nomes, como `raw.githubusercontent.com` |
| `raw.githubusercontent.com` | TCP 443 (HTTPS) | Download do `.tft` |
| Servidores de hora em `sntp_servers` (opcional) | UDP 123 (NTP) | Hora |
| Servidor local do `.tft` (opcional) | A porta da URL, como TCP 8123 | Download do `.tft` |

> [!TIP]
> Crie a regra do GitHub pelo nome (FQDN), se o firewall permitir: os IPs de `raw.githubusercontent.com` são de uma CDN e mudam sem aviso.

Fora do painel, o ESPHome Device Builder baixa os pacotes de `github.com` (o `remote_package`, a cada 5 minutos por padrão) e as
ferramentas de compilação, e o Home Assistant baixa o blueprint de `raw.githubusercontent.com` ao importar.
