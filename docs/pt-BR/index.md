---
description: Interface no estilo Guition para o Sonoff NSPanel US, com ESPHome e Home Assistant.
hide:
  - navigation
---

# NSPanel Essential

[English](../index.md) · **Português**

Firmware ESPHome, interface (`.tft`) e blueprint do Home Assistant para o **Sonoff NSPanel US em pé**, com um visual escuro de cards
(fundo preto, cards azul-marinho, destaque ciano e âmbar).

É um fork independente do [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy), enxugado: só o NSPanel US em pé, só o tema escuro,
4 páginas de botões e uma página de resumo, sem Home, chips, Utilities e notificações. A interface fica em inglês ou
português, escolhido no blueprint.

[Instalar](install.md){ .md-button .md-button--primary }
[Trocar do NSPanel Easy](migration_nspanel_easy.md){ .md-button }

## Como é

- **Páginas de botões:** grade 2×4 de cards com ícone, estado e nome; deslize para os lados para trocar de página.
- **Resumo:** puxe de cima para baixo. Relógio, temperatura interna, tempo e 6 cards que acendem (ativo ou alerta)
  conforme as entidades.
- **Tudo local:** o painel acompanha as entidades sozinho, pelas [assinaturas da API](api_subscribe.md), sem rodar automação a cada mudança.
  Os relés funcionam sem Wi-Fi.

Veja [Interface](interface.md).

## Documentação

- **Começar:** [Instalação](install.md) · [Trocar do NSPanel Easy](migration_nspanel_easy.md) ·
  [Backup do firmware original](backup_stock_firmware.md)
- **Configurar:** [Blueprint](blueprint.md) · [Interface](interface.md) · [Substitutions](substitutions.md) · [Idioma](localization.md) ·
  [Rede](network.md) · [Personalização](customization.md) · [Pinos](pins_customization.md) · [UART da tela](hw_uart.md)
- **Addons:** [Gravação do TFT](addon_upload_tft.md) · [Proxy Bluetooth](addon_bluetooth_proxy.md) ·
  [Luz da tela](addon_display_light.md) · [ESPectre](addon_espectre.md)
- **Guias:** [Como fazer](howto.md) · [Alarme](alarm.md)
- **Referência:** [API](api.md) · [Assinaturas da API](api_subscribe.md) · [Área das páginas](page_canvas.md) ·
  [Ícones](../icons/cheatsheet.html)
- **Problemas:** [Partida](error_initializing.md) · [Compilação](error_compiling.md) · [Gravação do TFT](tft_upload.md) ·
  [Compatibilidade](version_compatibility.md)
- **Projeto:** [Desenvolvimento](development.md)
