# Migrar do NSPanel Easy

[English](../migration_nspanel_easy.md) · **Português**

Este guia troca um painel que roda o [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy) pelo NSPanel Essential,
sem abrir o painel: tudo é feito pela rede (OTA) e pelo Home Assistant.

O NSPanel Essential nasceu do NSPanel Easy **v2026.12.0**. O firmware, o `.tft` e o blueprint seguem a mesma estrutura,
então o dispositivo no Home Assistant, as entidades e as ações (`esphome.<painel>_...`) continuam com os mesmos nomes.
Mudam de nome o arquivo do blueprint (`nspanel_essential_blueprint.yaml`), o evento do painel (`esphome.nspanel_easy` virou
`esphome.nspanel_essential`, e `nspanel_easy_page_refresh_request` virou `nspanel_essential_page_refresh_request`) e o
componente do firmware (`nspanel_easy` virou `nspanel_essential`).

O blueprint é instalado pela **integração** NSPanel Essential, do [HACS](https://hacs.xyz/), que também o mantém atualizado. O
NSPanel Easy não tinha: é a única peça nova no Home Assistant.

## Antes de começar

- O painel precisa ser um **NSPanel US montado em pé**. O modelo EU e o US deitado (paisagem) não são suportados.
- Atualize o NSPanel Easy para a **v2026.12.0** antes, se estiver numa versão mais antiga. A partir dela a troca é direta.
- Para instalar a integração, o Home Assistant precisa do [HACS](https://hacs.xyz/). Sem ele, dá para importar o blueprint à mão.
- Guarde uma cópia do YAML do painel no ESPHome e da automação do blueprint (no editor da automação, **Editar em YAML**).
- Firmware, `.tft` e blueprint precisam ir juntos para o NSPanel Essential: o `.tft` novo depende do firmware novo.
  Durante a troca o painel pode ficar alguns minutos com a tela de partida ou com a página de "versão desatualizada"; é esperado.

## O que muda

**Visual.** Tema escuro no estilo do painel Guition: fundo preto, cards azul-marinho com borda e destaque ciano quando
ligados. O tema claro não existe mais.

**Idioma.** Só inglês e português, escolhido no blueprint (**Language**, em Localization; por padrão, o idioma do Home
Assistant) e guardado no painel. A substitution `language` saiu (veja [Idioma](localization.md)).

**Páginas.** Ficam:

- As 4 **páginas de botões**, agora uma grade 2×4 de cards (8 por página), sem título e sem chips. Cada card tem duas
  linhas: o nome da entidade e a área.
- O **resumo** (a antiga Entities page 01): relógio, botão de engrenagem (abre as configurações) e 8 cards.
  Os cards 1 e 2 são fixos (temperatura interna e tempo); os cards 3 a 8 mostram as entidades 03 a 08 da Entities page 01.
- As páginas de detalhe (luz, ar-condicionado, persiana, mídia, ventilador etc.), a previsão do tempo, o alarme,
  as configurações e o protetor de tela (agora com relógio e data).

Veja [Interface](interface.md) para os gestos.

**Saíram:**

<!-- markdownlint-disable MD013 -->
| Recurso do NSPanel Easy | No NSPanel Essential |
| :- | :- |
| Home page (e Home simples) | Não existe. A página principal é a da entidade **Wake-up page** (padrão `buttonpage01`). |
| Chips | Não existem. |
| Valores e gráficos da Home | Use os cards do resumo. |
| Botões personalizados da Home | Use as páginas de botões. |
| Entities pages 02 a 04 | Não existem. Só a Entities page 01, que virou o resumo. |
| Utilities page | Não existe. |
| Página de notificação (`notification_show`, `notification_clear`) | Não existe. Use as notificações do Home Assistant. |
| Addon `cover` | Não existe. Controle as persianas pelo Home Assistant, com um botão na página de botões. |
| Addons `climate_heat`, `climate_cool`, `climate_dual`, `climate_backup` e os termostatos PID (`climate_pid_single`, `climate_pid_dual`) | Não existem. Use um termostato do Home Assistant (como o [Generic Thermostat](howto.md#termostato-do-home-assistant-com-os-relés)). |
| Página de QR code (ação `qrcode`) | Não existe. |
| Select **Display Model** do dispositivo | Não existe: o modelo é sempre o NSPanel US em pé. |
| Tamanhos de fonte e de ícone no blueprint | Fixos no código. |
| Modelos EU, US paisagem e Blank | Não são suportados. |
<!-- markdownlint-enable MD013 -->

## 1. Firmware (ESPHome)

Abra o YAML do painel no ESPHome Device Builder e troque o pacote remoto:

```yaml
packages:
  remote_package:
    url: https://github.com/victorvcunha/nspanel-essential  # Era https://github.com/edwardtfn/NSPanel-Easy
    ref: latest
    refresh: 300s
    files:
      - nspanel_esphome.yaml
```

Confira também:

- **Addons que saíram:** apague das listas `files:` os arquivos `nspanel_esphome_addon_climate_heat.yaml`,
  `..._climate_cool.yaml`, `..._climate_dual.yaml`, `esphome/nspanel_esphome_addon_climate_backup.yaml` e
  `esphome/nspanel_esphome_addon_cover.yaml`, e também os termostatos PID
  (`nspanel_esphome_addon_climate_pid_single.yaml` e `..._pid_dual.yaml`). Quem usava o termostato com relé pode passar
  para um termostato do Home Assistant, como o Generic Thermostat.
- **Substitutions que saíram:** apague, se tiver, `home_page_simple`, `chips_page_alarm`, `chips_page_buttons`,
  `chips_page_screensaver`, `climate_chip_visibility_default`, `pid_boost_chip`, `wifi_icon_colors`, `cover_device_class`,
  `backup_heater_relay`, `backup_cooler_relay`, `climate_backup_delay`, `graph_draw_batch_delay`,
  `graph_draw_queue_timeout`, `graph_refresh_interval`, `interlock_wait_time`, `qrcode_icon_color_initial_value`, `qrcode_background_color`,
  `qrcode_foreground_color`, `qrcode_border_size`, `qrcode_restore_value`, `qrcode_initial_value`,
  `qrcode_title_initial_value`, `button_back_font`, `tone_notification` e `language` (o idioma agora é escolhido no
  blueprint). Elas não quebram a compilação, mas não fazem mais nada.
  O mesmo vale para `require_disarm_before_rearm`, `temp_units` e `buttons_bar_text_follow_color` (as duas últimas agora são
  opções do blueprint).
- **Substitution `name`:** troque por `device_name`. Se o YAML só tiver `name`, o painel é compilado como `nspanel` e aparece
  no Home Assistant como outro dispositivo.
- **Fahrenheit:** a entidade **Temperature Correction** agora é em °C. Ajuste de novo se você a tinha mudado.
- **Personalizações** que usavam a Home, os chips, a página de notificação ou as Entities pages 02 a 04 precisam sair
  (por exemplo `home_vis_set`, `home_value_redraw`, `is_home_page`): esses scripts não existem mais e a compilação falha.
- **Personalizações em C++** (lambdas) que usavam o namespace `nspanel_easy::` ou as flags `NSPANEL_EASY_...` passam a
  usar `nspanel_essential::` e `NSPANEL_ESSENTIAL_...`.
- **Automações suas** que escutavam o evento `esphome.nspanel_easy` (ou o excluíam do recorder) passam a usar
  `esphome.nspanel_essential`.
- **`.tft` personalizado:** se você usava `nextion_update_url` para servir um `.tft` próprio, apague a linha (o firmware
  passa a baixar o `nspanel_portrait.tft` da release deste repositório) ou aponte para o `.tft` do NSPanel Essential.
  Um `.tft` do NSPanel Easy não funciona com este firmware.

Depois:

1. No menu de três pontos do painel, escolha **Clean Build Files** (para baixar o pacote novo).
2. Clique em **Install** > **Wirelessly**.

O painel reinicia com o firmware novo e, cerca de um minuto depois, baixa e grava o `.tft` novo sozinho
(de 10 a 20 minutos, com barra de progresso). Não desligue durante a gravação.
Se não começar, aperte **Update TFT display** na página do dispositivo no Home Assistant.
Problemas: [Problemas na gravação do TFT](tft_upload.md).

> [!NOTE]
> Na página do dispositivo no Home Assistant, o modelo passa de `NSPanel-Easy` para `nspanel-essential` e o fabricante,
> para `victorvcunha`. É o mesmo dispositivo: as entidades e o histórico continuam.

## 2. Blueprint

O blueprint do NSPanel Essential é um arquivo novo no Home Assistant, ao lado do antigo. Quem o instala é a integração.

1. Instale a integração:

   <!-- markdownlint-disable MD013 -->
   [![Abrir o repositório no HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=victorvcunha&repository=nspanel-essential&category=integration)
   <!-- markdownlint-enable MD013 -->

   Ou, no HACS, abra o menu de três pontos, escolha **Repositórios personalizados**, cole
   `https://github.com/victorvcunha/nspanel-essential`, escolha o tipo **Integração**, clique em **Adicionar**, procure
   **NSPanel Essential** e clique em **Baixar**.
2. Reinicie o Home Assistant e, em **Configurações** > **Dispositivos e serviços** > **Adicionar integração**, escolha
   **NSPanel Essential**. Uma notificação avisa que foi instalada. O blueprint aparece como **NSPanel Essential Configuration**
   e fica em `blueprints/automation/victorvcunha/nspanel_essential_blueprint.yaml`.
3. Abra a automação do painel, clique em **⋮** > **Editar em YAML** e troque o caminho do blueprint:

   ```yaml
   use_blueprint:
     path: victorvcunha/nspanel_essential_blueprint.yaml  # Era edwardtfn/nspanel_easy_blueprint.yaml
     input:
       # ... suas configurações continuam aqui
   ```

4. Salve e volte ao editor visual para revisar as configurações (veja abaixo). Em Localization, o **Language** segue o idioma
   do Home Assistant por padrão; escolha inglês ou português ali para fixar.
5. Repita os passos 3 e 4 para cada painel. Quando nenhuma automação usar mais o blueprint antigo, apague-o em
   **Configurações** > **Automações e cenas** > **Blueprints**.

**Sem o HACS:** importe o blueprint à mão no lugar dos passos 1 e 2 (ele vai para o mesmo caminho) e atualize com
**Reimportar blueprint** a cada versão:

<!-- markdownlint-disable MD013 -->
[![Importar o blueprint no Home Assistant.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fvictorvcunha%2Fnspanel-essential%2Frefs%2Ftags%2Flatest%2Fnspanel_essential_blueprint.yaml)
<!-- markdownlint-enable MD013 -->

As configurações que continuam existindo mantêm o valor: páginas de botões, botões físicos, relés, tempo,
clima, protetor de tela, versões e configurações avançadas.

### Configurações que mudaram

<!-- markdownlint-disable MD013 -->
| Antes (NSPanel Easy) | Agora (NSPanel Essential) |
| :- | :- |
| Home page - Indoor Temperature Sensor | **Summary, card 1 - Indoor temperature** (mesmo valor). Sem ela, o card mostra o sensor do próprio painel. |
| Home page - Outdoor Temperature Sensor | **Summary, card 2 - Outdoor temperature** (mesmo valor). Sem ela, usa a temperatura da entidade de tempo. |
| Entities page 01, entidades 01 e 02 | Saíram: os cards 1 e 2 do resumo são fixos. Mova o que estava nelas para as entidades 03 a 08. |
| Entities page 01, entidades 03 a 08 | Continuam: são os cards 3 a 8 do resumo. Ganharam **Highlight**, **Tap opens details** e **Tap action**. |
| Localization (idioma do firmware) | **Language**, em Localization: idioma do Home Assistant, inglês ou português. |
| Button page, Button N - Label | **Name (line 1)**, 1ª linha do card. Vazio usa o nome da entidade sem a área. Ganhou a **Area (line 2)**. |
| Home page (valores, botões, relés, cores), Chips, Utilities, Notifications, Entities pages 02 a 04, QR code, títulos das páginas, tamanhos de fonte e de ícone, `sun_zone` | Saíram. |
<!-- markdownlint-enable MD013 -->

As entradas que saíram ficam guardadas no YAML da automação, sem efeito.
Para limpar, apague-as em **Editar em YAML**.

> [!NOTE]
> Mudar as entidades dos cards do resumo (destaque e toque) reinicia o painel uma vez: as assinaturas das entidades
> só valem a partir da partida seguinte. Veja [Assinaturas da API](api_subscribe.md).

Para que o toque num card do resumo rode uma ação sua (em vez de abrir os detalhes da entidade), desligue
**Tap opens details** do card e escolha a **Tap action**. Veja [Blueprint](blueprint.md#summary-cards-3-to-8).

## 3. Conferir

- A tela mostra a página de botões no visual novo.
- Puxar de cima para baixo abre o resumo, com o relógio, a engrenagem das configurações e os cards.
- Na página do dispositivo no Home Assistant, **Version - Firmware**, **Version - TFT** e **Version - Blueprint**
  mostram a mesma versão.

Daqui em diante, as atualizações vêm pelo HACS (o blueprint) e pelo ESPHome Device Builder (o firmware): veja
[Atualizar o NSPanel Essential](howto.md#atualizar-o-nspanel-essential).

Se o painel ficar na tela de partida, veja [Problemas na partida](error_initializing.md).

## Voltar para o NSPanel Easy

Faça o caminho inverso: aponte o pacote de volta para `https://github.com/edwardtfn/NSPanel-Easy`, apague o
`nextion_update_url` se tiver posto um, rode **Clean Build Files** e **Install**, e troque o `path:` da automação para
`edwardtfn/nspanel_easy_blueprint.yaml`. O firmware do NSPanel Easy grava o `.tft` dele sozinho.
Se nenhum painel usar mais o NSPanel Essential, remova também a integração (em **Configurações** > **Dispositivos e serviços**
e depois no HACS).
As configurações que saíram do blueprint (Home, chips etc.) precisam ser preenchidas de novo.
