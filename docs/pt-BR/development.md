# Desenvolvimento

[English](../development.md) · **Português**

Como o projeto está organizado e como compilar, testar e publicar.

## Estrutura

| Pasta ou arquivo | O que tem |
| --- | --- |
| `nspanel_esphome.yaml`, `esphome/` | Firmware (pacotes ESPHome) e addons. |
| `components/nspanel_essential/` | Componente C++ do firmware (assinaturas, páginas de botões, resumo, textos...). |
| `hmi/src/nspanel_portrait/` | Fonte da interface da tela, em texto (formato do nxwright): páginas, imagens, fontes. |
| `hmi/nspanel_portrait.hmi`, `hmi/nspanel_portrait.tft` | Projeto e `.tft` gerados pela CI a partir da fonte. Não edite à mão. |
| `nspanel_essential_blueprint.yaml` | Blueprint do Home Assistant. |
| `custom_components/nspanel_essential/`, `hacs.json` | Integração do HACS: instala e atualiza o blueprint e cria os arquivos dos painéis ("Adicionar painel"). |
| `ferramentas/` | Scripts de apoio (abaixo). |
| `prebuilt/` | YAML do firmware pré-compilado. |
| `docs/` | A documentação em inglês; `docs/pt-BR/` tem a versão em português. |

## Idiomas

A interface tem dois idiomas, inglês e português, escolhidos no blueprint e salvos no painel (global `mui_language`).

- **Firmware:** todo texto visível fica em `components/nspanel_essential/i18n.{h,cpp}`: `tr(txt::X)` para textos soltos,
  `weekday_name`, `month_name` e `relative_day` para datas, e pares `Tr{en, pt}` nas tabelas das páginas. Não escreva texto
  visível direto no código.
- **TFT:** o firmware escreve a global `boot.lang` (0 inglês, 1 português). Os rótulos fixos ficam em inglês no layout
  (`ferramentas/layout_paginas.py`) e cada página põe os em português no load com `if(boot.lang.val==1)`; os textos trocados
  pelo código da página usam o mesmo `if`.
- **Trocar o idioma** roda o script `localization_language_update`, que cada pacote estende para redesenhar os próprios textos,
  e depois volta à página principal.
- **Blueprint:** nomes e descrições dos campos em inglês (o Home Assistant não traduz blueprints).
- **Documentação:** o inglês é o idioma principal (`README.md`, `docs/`); o português é a tradução (`README.pt-BR.md`,
  `docs/pt-BR/`). Mude os dois juntos.

## Compilar o TFT

A CI (`hmi_build.yml`) compila a fonte a cada push na `main` que mexa em `hmi/src` e faz o commit do `.hmi` e do `.tft` gerados.
Para compilar localmente:

- **Linux ou WSL:** `hmi/dev/scripts/hmi_build.sh` (instala o nxwright `a392a62` num venv próprio e compila tudo).
- **Windows:** o script espera `venv/bin`. Instale o nxwright `a392a62` num venv e repita os passos do script: copiar a fonte para uma
  pasta temporária, copiar as fontes listadas em `fonts.sha256` (procuradas por hash em `hmi/dev/fonts`) e rodar
  `nxwright compile --firmware hmi/dev/firmware/nextion-1.68.2-NX4832F035.tft --project-file <saída>.hmi --no-lock --no-backup <pasta> <saída>.tft`.

## Ferramentas

<!-- markdownlint-disable MD013 -->
| Script | O que faz |
| --- | --- |
| `ferramentas/gerar_imagens.py` (+ `compor.py`) | Gera as imagens no estilo Guition (os slots do tema escuro a partir de `hmi/dev/pics/mapping.yaml`, mais 136 a 179) em `hmi/src/nspanel_portrait/pictures/`. Precisa de `pillow`, `pyyaml` e `pycairo`. |
| `ferramentas/simular.py` | Simula o `.tft` sem o aparelho (nxwright headless), como se o firmware mandasse os dados: capturas de tela e testes de toque e deslize. No simulador o eixo vertical sai invertido em relação ao aparelho. |
| `ferramentas/capturas.py` | Gera as capturas de tela da documentação (`docs/pics/screens/`), em inglês e português, com o simulador e dados de exemplo. Rode de novo ao mudar uma página. Precisa de `nxwright` e `pillow`. |
| `ferramentas/layout_paginas.py` | Reescreve o layout (`.page.toml`) das páginas de detalhe, como as do Guition. A ordem dos componentes é a dos IDs que o firmware usa. |
| `ferramentas/personalizar.py` | Histórico do patch que aplicou o visual Guition à fonte. **Não rode de novo.** |
<!-- markdownlint-enable MD013 -->

## Firmware

A CI (`esphome_build.yml`) compila o firmware a cada push na `main`. Para compilar localmente, aponte o pacote do seu YAML para a pasta
local:

```yaml
packages:
  local:
    url: file:///caminho/para/nspanel-essential
    files:
      - nspanel_esphome.yaml
```

ou use `packages: !include caminho/nspanel_esphome.yaml`.

O `.tft` novo depende do firmware novo: mude e publique os dois juntos.

## Validações

Em PRs, a CI roda yamllint (`.rules/yamllint.yml`), markdownlint (`.rules/.markdownlint.jsonc`), verificação de links, clang-format,
shellcheck, validação do blueprint e do Python.

## Publicar uma versão

1. Em **Actions** > **Release** > **Run workflow**, informe a versão (`AAAA.M.seq`, por exemplo `2026.12.2`) ou deixe vazio para a
   próxima do mês.
2. O workflow grava a versão no firmware, no `.tft` e no blueprint, compila o `.tft`, cria a tag `v<versão>`, move a tag `latest` e publica
   a release com o `nspanel_portrait.tft` e o blueprint. Também grava a versão no `manifest.json` da integração e copia o
   blueprint para `custom_components/nspanel_essential/blueprints/`, que é o que o HACS instala (a cópia na `main` é a da última
   release).

Os painéis com `ref: latest` pegam o firmware novo na próxima instalação; o `.tft` vem de
`https://raw.githubusercontent.com/victorvcunha/nspanel-essential/v<versão>/hmi/nspanel_portrait.tft`, e o blueprint do `latest`.

## Origem

O NSPanel Essential é um fork independente do [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy) (licença MIT) a partir da v2026.12.0
e não acompanha mais o projeto original. Os documentos em `hmi/dev/` vêm do projeto original e podem citar os outros modelos.
