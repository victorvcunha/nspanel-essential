# NSPanel Essential

Firmware ESPHome, interface Nextion e blueprint do Home Assistant para o **Sonoff NSPanel US em pé** (Nextion NX4832F035), com um visual
escuro de cards: fundo `#0B1426`, cards azul-marinho, destaque ciano e ícones âmbar.

- **4 páginas de botões** em grade 2×4, trocadas com um deslize.
- **Resumo** (puxe de cima para baixo): relógio, temperatura interna, tempo e 6 cards que acendem conforme as entidades.
- **Tudo local:** o painel acompanha as entidades sozinho, sem rodar automação a cada mudança. Relés e termostato PID funcionam sem Wi-Fi.
- Configurado por um blueprint do Home Assistant, sem programar.

## Começar

- [Instalação](docs/install.md)
- [Trocar do NSPanel Easy para o NSPanel Essential](docs/migracao_nspanel_easy.md)
- [Toda a documentação](docs/README.md)

[![Importar o blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fvictorvcunha%2Fnspanel-essential%2Frefs%2Ftags%2Flatest%2Fnspanel_essential_blueprint.yaml)

## Versões

As versões saem em [Releases](https://github.com/victorvcunha/nspanel-essential/releases), cada uma com o `.tft` e o blueprint.
Firmware, `.tft` e blueprint precisam estar na mesma versão: veja
[Atualizar o NSPanel Essential](docs/howto.md#atualizar-o-nspanel-essential).

## Roteiro

1. ~~Fork e base: mudanças direto na fonte, GitHub Actions gerando o `.tft` e o firmware.~~
2. ~~Enxugar: só o NSPanel US em pé e o tema escuro; sem Home, chips, Entities pages 02–04, Utilities, notificações e os addons cover e
   climate heat/cool/dual.~~
3. ~~Firmware: cor do botão ligado, rótulos dos botões físicos, página principal configurável, resumo nativo, releases próprias.~~
4. Blueprint simplificado, com as ações dos cards incorporadas.
5. Visual Guition nas páginas de detalhe e de previsão do tempo.

## Origem e licença

Fork independente do [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy) de Edward Firmo, a partir da versão v2026.12.0; não
acompanha mais o projeto original. Licença MIT: veja [LICENSE](LICENSE), com o aviso de copyright original mantido.
