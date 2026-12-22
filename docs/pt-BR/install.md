# Instalação

[English](../install.md) · **Português**

Este guia instala o NSPanel Essential num **Sonoff NSPanel US** montado em pé (botões abaixo da tela),
partindo do zero ou do firmware original da Sonoff.
Se o painel já roda o NSPanel Easy, siga o guia [Migrar do NSPanel Easy](migration_nspanel_easy.md), que é mais curto.

> [!IMPORTANT]
> O NSPanel Essential só funciona no NSPanel US em pé (tela Nextion NX4832F035).
> O modelo EU, o US deitado (paisagem) e o NSPanel Blank não são suportados.

A instalação tem três partes, que precisam estar sempre na mesma versão:

1. **Firmware** (ESPHome), instalado pelo ESPHome Device Builder.
2. **Interface** (arquivo `.tft` da tela Nextion), que o próprio firmware baixa e grava na tela.
3. **Blueprint** do Home Assistant, que envia as configurações ao painel. A **integração** NSPanel Essential, instalada pelo
   HACS, instala o blueprint, o atualiza a cada versão e cria os arquivos dos painéis no ESPHome.

## O que é preciso

- [HACS](https://hacs.xyz/) (a loja da comunidade do Home Assistant), para instalar a integração. Sem ele, o dispositivo
  é criado e o blueprint importado à mão (veja abaixo).
- Home Assistant com o **ESPHome Device Builder** (o add-on ESPHome) na versão mínima indicada em
  [Compatibilidade de versões](version_compatibility.md).
- Para a primeira gravação: um adaptador USB-serial TTL de **3,3 V**, fios jumper e uma chave de fenda.
  Depois disso, todas as atualizações são feitas pela rede (OTA).

## 1. Instalar a integração

1. Instale a integração pelo HACS:

   <!-- markdownlint-disable MD013 -->
   [![Abrir o repositório no HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=victorvcunha&repository=nspanel-essential&category=integration)
   <!-- markdownlint-enable MD013 -->

   Ou, no HACS, abra o menu de três pontos, escolha **Repositórios personalizados**, cole
   `https://github.com/victorvcunha/nspanel-essential`, escolha o tipo **Integração**, clique em **Adicionar**, procure
   **NSPanel Essential** e clique em **Baixar**.
2. Reinicie o Home Assistant (**Configurações** > **Sistema** > botão de energia > **Reiniciar o Home Assistant**).
3. Em **Configurações** > **Dispositivos e serviços** > **Adicionar integração**, procure **NSPanel Essential** e escolha.
   Ela é adicionada na hora, sem perguntas. Uma notificação avisa que foi instalada, e o blueprint
   **NSPanel Essential Configuration** aparece em **Configurações** > **Automações e cenas** > **Blueprints**.

A integração cuida do blueprint e cria os arquivos dos painéis no ESPHome. O firmware continua sendo instalado pelo
ESPHome Device Builder, e o painel continua baixando o `.tft` da release do GitHub.

**Sem o HACS:** crie o dispositivo à mão (veja o próximo passo), e importe o blueprint e atualize com
**Reimportar blueprint** a cada versão:

<!-- markdownlint-disable MD013 -->
[![Importar o blueprint no Home Assistant.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fvictorvcunha%2Fnspanel-essential%2Frefs%2Ftags%2Flatest%2Fnspanel_essential_blueprint.yaml)
<!-- markdownlint-enable MD013 -->

Ou, em **Configurações** > **Automações e cenas** > **Blueprints** > **Importar blueprint**, use o endereço
`https://raw.githubusercontent.com/victorvcunha/nspanel-essential/refs/tags/latest/nspanel_essential_blueprint.yaml`.

## 2. Criar o dispositivo no ESPHome

1. Em **Configurações** > **Dispositivos e serviços**, abra o **NSPanel Essential** e clique em **Adicionar painel**.
2. Informe o **Nome do dispositivo** (letras minúsculas, números, hífens e sublinhados, como `nspanel_sala`) e o
   **Nome no Home Assistant**, e clique em **Enviar**.

A integração cria `/config/esphome/<nome do dispositivo>.yaml`, que aparece no ESPHome Device Builder. Ele já vem com:

- uma chave da API própria, que também criptografa o OTA (`api_encryption_key` e `ota_encryption: true`);
- o Wi-Fi dos segredos do ESPHome (`wifi_ssid` e `wifi_password`, que o Device Builder cria no primeiro uso; confira em
  **Secrets**);
- a unidade de temperatura do Home Assistant (`temp_units`) e o pacote remoto com `ref: latest`.

Se já existir um arquivo com esse nome, nada é sobrescrito. Remover o painel da página da integração não apaga o arquivo.

### À mão

1. No ESPHome Device Builder, clique em **+ New Device**, dê um nome ao painel, escolha **ESP32** e clique em **Skip**.
   ![Novo dispositivo](../pics/ha_esphome_dashboard_new_device_01.png)
2. Clique em **Edit** no dispositivo criado e copie o valor de `key:` da seção `api:`.
   Guarde essa chave no arquivo de segredos (botão **Secrets**, no alto à direita), por exemplo como
   `api_encryption_key_painel_1`. Cada painel deve ter a sua.
   ![Chave da API](../pics/ha_esphome_dashboard_new_device_05.png)
3. Apague todo o conteúdo do arquivo e cole a configuração abaixo, trocando o nome do painel:

   ```yaml
   substitutions:
     device_name: "nspanel_sala"           # Nome do dispositivo (o mesmo do passo 1)
     friendly_name: "Interruptor da Sala"  # Nome que aparece no Home Assistant
     wifi_ssid: !secret wifi_ssid
     wifi_password: !secret wifi_password
     api_encryption_key: !secret api_encryption_key_painel_1
     ota_encryption: true                  # Criptografa o OTA com a chave da API
     temp_units: "°C"
     upload_tft_automatically: true        # Grava o .tft sozinho quando a versão muda

   # Personalizações
   ##### My customization - Start #####
   ##### My customization - End #####

   packages:
     remote_package:
       url: https://github.com/victorvcunha/nspanel-essential
       ref: latest
       refresh: 300s
       files:
         - nspanel_esphome.yaml  # Pacote básico
         # Addons opcionais:
         # - esphome/nspanel_esphome_addon_display_light.yaml    # Tela como luz no HA
         # - esphome/nspanel_esphome_addon_bluetooth_proxy.yaml  # Proxy Bluetooth
   ```

4. Clique em **Save**.

### Opções

Outras opções estão em [Substituições](substitutions.md) e [Personalização](customization.md).
Para fixar uma versão em vez de seguir sempre a última, troque `ref: latest` por `ref: v2026.12.1`
(veja [Usar outra versão](howto.md#usar-outra-versão)).

O idioma da tela (inglês ou português) é escolhido depois, no blueprint.

## 3. Primeira gravação (pelo cabo)

> [!CAUTION]
> **Tire o painel da energia antes de abrir.** Trabalhar com o aparelho aberto e ligado na parede pode causar choque elétrico.
> Use só componentes de 3,3 V: 5 V danifica a placa.

Se quiser guardar uma cópia do firmware original da Sonoff (o único jeito de voltar a ele), faça isso antes:
[Backup do firmware original](backup_stock_firmware.md).

1. Separe a parte da frente (tela e placa) da parte de trás (a que fica na parede). Cuidado com os pinos que ligam as duas.
2. Ligue o adaptador TTL à placa, com `RX` e `TX` cruzados, e o pino `IO0` ao `GND` para entrar no modo de gravação:

   | Placa do painel | Adaptador USB-serial |
   | :--: | :--: |
   | `3V3` | `VCC`/`3V3` |
   | `TX` | `RX` |
   | `RX` | `TX` |
   | `GND` | `GND` |
   | `IO0` | `GND` |

   ![Ligação do adaptador no modelo US](../pics/us_board_ttl_wiring.jpg)
3. No ESPHome Device Builder, abra o menu de três pontos do painel, escolha **Install** e depois **Manual download**.
   O firmware é compilado e baixado no computador.
4. Abra o [ESPHome Web](https://web.esphome.io/), clique em **Connect**, escolha a porta do adaptador e instale o arquivo baixado.
5. Monte o painel de volta e ligue na energia.

## 4. Primeira partida e gravação da interface

Nos primeiros minutos, o log mostra várias vezes `[W][nextion]: Not connected`. É normal:
o firmware procura a velocidade da serial da tela (o firmware da Sonoff usa outra).

Depois disso, o firmware confere a versão do `.tft`. Como a tela ainda tem a interface antiga,
ele baixa o `nspanel_portrait.tft` da release deste repositório e grava na tela (de 10 a 20 minutos, com barra de progresso).
Não desligue o painel durante a gravação.

Se a gravação não começar sozinha, vá à página do dispositivo no Home Assistant
(**Configurações** > **Dispositivos e serviços** > **ESPHome**) e aperte **Update TFT display**.
Problemas aqui: [Problemas na gravação do TFT](tft_upload.md).

## 5. Integrar ao Home Assistant

O Home Assistant normalmente descobre o painel sozinho e mostra uma notificação. Se não descobrir,
adicione pela [integração ESPHome](https://my.home-assistant.io/redirect/config_flow_start/?domain=esphome)
com o nome ou IP do painel. Quando o Home Assistant pedir a chave de criptografia, use a `api_encryption_key` do painel
(no arquivo dele, no ESPHome Device Builder).

Na página do dispositivo, em **Configurar**, ative **Permitir que o dispositivo execute ações do Home Assistant**.
Sem isso o blueprint não consegue conversar com o painel.

![Permitir ações do Home Assistant](../pics/Allow_the_device_to_perform_Home_Assistant_actions.png)

## 6. Criar a automação

1. Abra o blueprint **NSPanel Essential Configuration** (**Configurações** > **Automações e cenas** > **Blueprints**) e
   crie uma automação.
2. Escolha o painel em **NSPanel device**, preencha as páginas de botões e o resumo e salve. O **Language**, em
   Localization, segue o idioma do Home Assistant por padrão.

Todas as opções estão em [Blueprint](blueprint.md). As páginas e gestos da tela estão em [Interface](interface.md).

> [!IMPORTANT]
> Crie **uma automação por painel** e nunca use o mesmo painel em duas automações.

Para não lotar o banco de dados com os eventos do painel, veja
[Tirar os eventos do painel do recorder](howto.md#tirar-os-eventos-do-painel-do-recorder).

## Atualizações

Para atualizar um painel que já funciona, siga [Atualizar o NSPanel Essential](howto.md#atualizar-o-nspanel-essential).

## Configuração avançada

### Pacotes

O `nspanel_esphome.yaml` só junta três pacotes:

```yaml
packages:
  core_package: !include esphome/nspanel_esphome_core.yaml                    # Tela, PSRAM, sensores básicos
  standard_package: !include esphome/nspanel_esphome_standard.yaml            # Páginas e recursos padrão
  upload_tft_package: !include esphome/nspanel_esphome_addon_upload_tft.yaml  # Gravação do .tft
```

Quem precisa economizar memória pode listar os pacotes um a um em `files:` no lugar do `nspanel_esphome.yaml`.
O log mostra a memória livre na partida (`Free heap`).

### Ações da API que não vêm registradas

Cada ação da API ocupa memória na partida. Duas ficam fora por padrão:

| Ação | Para ligar |
| :- | :- |
| `upload_tft` | `include_action_upload_tft: true` |
| `wake_up` | `include_action_wake_up: true` |

### Cópia local dos pacotes

Também é possível copiar os arquivos para uma subpasta do ESPHome (por exemplo `packages/`) e usar `!include`
no lugar do pacote remoto. Assim o painel não recebe atualizações sozinho.

### Mudar a interface

A fonte da interface está em `hmi/src/nspanel_portrait`, no formato do nxwright.
Como compilar e testar está em [Desenvolvimento](development.md).
