# NSPanel Essential

[English](README.md) · **Português**

Firmware ESPHome, interface Nextion e blueprint do Home Assistant para o **Sonoff NSPanel US em pé** (Nextion NX4832F035), com um visual
escuro de cards: fundo preto, cards azul-marinho, destaque ciano e ícones âmbar.

- **4 páginas de botões** em grade 2×4, trocadas com um deslize.
- **Resumo** (puxe de cima para baixo): relógio, temperatura interna, tempo e 6 cards que acendem conforme as entidades.
- **Tudo local:** o painel acompanha as entidades sozinho, sem rodar automação a cada mudança. Os relés funcionam sem Wi-Fi.
- Configurado por um blueprint do Home Assistant, sem programar.
- Interface em **inglês ou português**, escolhido no blueprint.

## Começar

- [Instalação](docs/pt-BR/install.md)
- [Trocar do NSPanel Easy para o NSPanel Essential](docs/pt-BR/migration_nspanel_easy.md)
- [Toda a documentação](docs/pt-BR/README.md)

<!-- markdownlint-disable MD013 -->
[![Importar o blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fvictorvcunha%2Fnspanel-essential%2Frefs%2Ftags%2Flatest%2Fnspanel_essential_blueprint.yaml)
<!-- markdownlint-enable MD013 -->

## Versões

As versões saem em [Releases](https://github.com/victorvcunha/nspanel-essential/releases), cada uma com o `.tft` e o blueprint.
Firmware, `.tft` e blueprint precisam estar na mesma versão: veja
[Atualizar o NSPanel Essential](docs/pt-BR/howto.md#atualizar-o-nspanel-essential).

## O que mudou em relação ao NSPanel Easy

- Só o NSPanel US em pé e o tema escuro; sem Home, chips, Entities pages 02 a 04, Utilities, notificações e os addons
  cover, climate e PID.
- Visual do painel Guition em todas as páginas, com fundo preto.
- Resumo nativo (o painel acompanha as entidades), protetor de tela com sensores, página principal configurável e
  rótulos dos botões físicos em qualquer página.
- Um blueprint só, com as ações dos cards, e a interface em inglês ou português.

Veja o [guia de troca](docs/pt-BR/migration_nspanel_easy.md).

## Origem e licença

Fork independente do [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy) de Edward Firmo, a partir da versão v2026.12.0; não
acompanha mais o projeto original. Licença MIT: veja [LICENSE](LICENSE), com o aviso de copyright original mantido.
