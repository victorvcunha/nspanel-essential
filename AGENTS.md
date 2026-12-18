# AGENTS.md

Orientação para agentes de IA que trabalham no NSPanel Essential. Leia também o [CLAUDE.md](CLAUDE.md) (decisões e estado do projeto)
e o [CONTRIBUTING.md](CONTRIBUTING.md).

## Visão geral

O NSPanel Essential é um fork independente do NSPanel Easy (v2026.12.0), só para o **Sonoff NSPanel US em pé** (`nspanel_portrait`,
Nextion NX4832F035), com o visual escuro Guition. Documentação e textos da interface em português. Três camadas que andam juntas:

| Camada | Onde | Linguagem |
| --- | --- | --- |
| Firmware ESPHome | `nspanel_esphome*.yaml`, `esphome/`, `components/nspanel_essential/` | YAML, C++, Python (codegen) |
| Blueprint do Home Assistant | `nspanel_essential_blueprint.yaml` | YAML, Jinja2 |
| Tela Nextion (HMI/TFT) | `hmi/src/nspanel_portrait/` | fonte do nxwright; `.hmi`/`.tft` gerados a partir dela |

Não há outros modelos (EU, paisagem), tema claro, Home, chips, Entities pages 02–04, Utilities nem notificações.

## Estrutura

- `nspanel_esphome.yaml`: ponto de entrada; puxa os pacotes de `esphome/`.
- `esphome/`: pacotes ESPHome por assunto (`hw_*`, `page_*`, `addon_*`, `api*`, `core`, `standard`, `version`).
- `components/nspanel_essential/`: componente externo. Código de página protegido pelas flags `NSPANEL_ESSENTIAL_PAGE_*`.
  O resumo (cards 1 e 2, destaque e toque) fica em `page_resumo.cpp`.
- `nspanel_essential_blueprint.yaml`: blueprint (muito grande; edite com cuidado). O evento do painel é `esphome.nspanel_essential`
  (no projeto original, `esphome.nspanel_easy`).
- `personalizacoes/`: blueprint das ações personalizadas dos cards (até ir para o principal).
- `hmi/src/nspanel_portrait/`: fonte da tela, a referência. O `.hmi` e o `.tft` em `hmi/` são gerados pela CI.
- `ferramentas/`: `gerar_imagens.py`/`compor.py` (imagens Guition), `simular.py` (simulador headless), `personalizar.py` (histórico;
  não rodar de novo).
- `docs/`: documentação do usuário, em português.
- `.test/`: configurações compiladas pela CI.
- `versioning/`: arquivos de versão gravados pelo workflow de release. Não edite.
- `.rules/`: configurações dos linters.

## Compilar e validar

```bash
pip install -r .github/requirements.txt
pip install -r .github/requirements-clang-format.txt
pip install esphome

find ./components/nspanel_essential \( -name '*.h' -o -name '*.c' -o -name '*.cpp' \) -print0 | xargs -0 -r clang-format --style=file -i
yamllint -c ./.rules/yamllint.yml .
flake8 --max-line-length=200 components/nspanel_essential
markdownlint-cli2 --config .rules/.markdownlint.jsonc "**/*.md"
esphome compile .test/esphome_idf_basic.yaml
```

O TFT é compilado por `hmi/dev/scripts/hmi_build.sh` (nxwright `a392a62`); no Windows, repita os passos do script num venv
(veja [docs/desenvolvimento.md](docs/desenvolvimento.md)).

## Versões e compatibilidade

- CalVer (`AAAA.M.seq`). A versão é gravada pelo workflow manual `release.yml`, que também cria a tag `v<versão>` e move a `latest`.
  Não mude números de versão à mão.
- As três camadas conferem as versões umas das outras. Quando uma passar a depender de uma versão mais nova de outra, suba o mínimo
  no mesmo commit: `min_blueprint_version`, `min_tft_version` e `min_esphome_compiler_version` em `esphome/nspanel_esphome_version.yaml`;
  `min_version` (Home Assistant) no cabeçalho do blueprint; `min_esphome_version` nas variáveis do blueprint.
- O TFT novo depende do firmware novo: publique os dois juntos.
- Ações da API têm `api_version` (`"MAJOR.MINOR"` no firmware, `[MAJOR, MINOR]` no blueprint): ação nova sobe o MINOR; remover uma
  ação ou mudar parâmetros sobe o MAJOR nos dois.
- Nunca use `yq` para gravar o blueprint (estraga os escapes Unicode), `esphome/nspanel_esphome_version.yaml` ou
  `.github/ISSUE_TEMPLATE/bug.yml`. Use `sed` ou um script Python.

## Commits

- Commits direto na `main` (projeto pessoal). Um push na `main` dispara `esphome_build.yml` e, se mexer em `hmi/src`, `hmi_build.yml`,
  que faz o commit do `.hmi`/`.tft` gerados.
- Mensagens em português. Títulos de PR no formato `<prefixo>: <Descrição>` (`fix`, `feat`, `improve`, `ci`, `docs`, `style`,
  `build`, `refactor`, `test`, `chore`).

## General coding rules

- Keep the project lean: do not add sensors, globals or entities when the data is already reachable through an existing path. No speculative abstractions.
- Never remove existing comments or inline documentation unless explicitly asked.
- Prefer explicit over implicit: explicit enum comparisons instead of range checks, and explicit `if`/`else if` branches instead of a catch-all `else` where it improves defense in depth.
- No trailing whitespace, LF line endings, newline at end of file.
- Deliver complete edits. Do not leave placeholders such as `// ... rest unchanged`.

## C++ (components/nspanel_essential)

Follow ESPHome's C++ conventions and the repository `.clang-format`.

- Namespace: `esphome::nspanel_essential`. Close namespaces with a comment (`}  // namespace esphome::nspanel_essential`).
- Headers use `#pragma once`. Page-specific files are wrapped in `#ifdef NSPANEL_ESSENTIAL_PAGE_<NAME>`.
- Always comment what a preprocessor `#else` or `#endif` closes (e.g. `#endif  // NSPANEL_ESSENTIAL_PAGE_BUTTONS`).
- Document public declarations with Doxygen blocks (`@brief`, `@param`, `@return`) and use trailing `///<` comments for constants and struct members. Keep trailing comments aligned.
- Comment non-obvious includes with what they provide (e.g. `#include "pages.h"  // For page_names and get_page_id`).
- Numeric parsing: use `parse_number<T>()` (returns `optional<T>`); never `stof`, `stoi` or `atoi`.
- Format strings: `PRId32`/`PRIu32` for fixed-width integers, `%zu` for `size_t`.
- Compare `std::string` with `==`; use `strcmp()` with `.c_str()` only against `char[]`.
- Bit-field members cannot be bound to references; use `static_cast<bool>(member)` when passing them.
- Use `get_page_id()` / `get_object_id()` compile-time lookups instead of `${PAGE_*_ID}` substitutions in new code.
- Prefer `ExternalRAMAllocator` (PSRAM) for large or growing containers.
- The loop task stack is static; check stack usage with `uxTaskGetStackHighWaterMark(nullptr)`, not heap functions.

## ESPHome YAML (esphome/)

- One concern per package file; follow the existing `nspanel_esphome_<area>_<name>.yaml` naming.
- New optional functionality should be opt-in, following the existing `include_action_*` pattern.
- `wait_for_trigger` does not support a dynamic `entity_id`.
- Nextion `on_setup` fires once per ESPHome run and cannot detect a display restart mid-run.
- Keep lines within 200 characters and use yamllint-clean syntax (`on:` keys need `# yamllint disable-line rule:truthy` where applicable).

## Blueprint (nspanel_essential_blueprint.yaml)

- Action calls to the panel use `nspanel_name`, not `device_name`.
- Validate entity IDs with `"." in entity_id` combined with `states[entity_id] is not none` (see the canonical checks below).
- `has_value()` tests for a non-unknown/unavailable state, not existence.
- Jinja2 `~` is string concatenation, not bitwise NOT.
- `default()` arguments are evaluated eagerly; nested attribute access inside them can still raise. Use `default(x, true)` to also catch `None`.
- Use `select("search", ...)` for string lists, not `selectattr(None, "search", ...)`.
- `supported_color_modes` returns enum objects; map with `map(attribute='value') | list` before comparing.
- Compare versions as integer tuples, never lexicographically.
- Do not confuse `last_changed` with `last_updated`.
- `ServiceNotFound` is re-raised by Home Assistant even with `continue_on_error`.

### Size and repetition

- Home Assistant expands YAML anchors when it loads the Blueprint: an anchored block is a full copy in every place it is used, in every panel's automation.
  Anchors keep the file short, but only logic that exists once in the expanded configuration keeps the automation small (edwardtfn/NSPanel-Easy#657).
- Compute a value once in `variables` and reuse it, instead of repeating the same expression in several templates.
- Prefer data over template branches: a mapping of states to values is stored once, while a template written inside an anchor is copied with it (see `entity_state_styles`).
- Pull requests that change the Blueprint get a metrics report in the "Validate Blueprint YAML" job summary (`.github/scripts/blueprint_metrics.py`).
  Check that the expanded size and the number of distinct templates do not grow without a reason.
- Refactorings of the "Variable Entity" anchor must keep its output: run `.github/scripts/test_variable_entity.py` against the Blueprint before the change.

### Canonical checks

Use one form per check, so the same test reads the same everywhere. Change existing code to these forms only in focused PRs, verifying edge cases (`None`, `""`, undefined).

| Check | Form |
| --- | --- |
| Value that can be missing | `x is defined and ...` (see below) |
| Non-empty string | `x is string and x \| length > 0` |
| Entity ID | `x is string and "." in x and states[x] is not none`; inside the "Variable Entity" anchor, use `entity_id_valid`. |
| State is unknown or unavailable | `x in enum.states.unknown` (also covers `None` and `""`); for an entity, `has_value(entity_id)` or `not has_value(entity_id)` |
| State is on or off | `x in enum.states.on` / `enum.states.off`, plus `enum.states[domain]` for domain-specific states. |
| RGB color | `x is list and x \| count == 3` |
| Icon name | `x is string and x is match "mdi:"`, then the `all_icon_names` lookup on `(x.split("mdi:") \| last)`. |
| Fallback that also replaces `None` | `x \| default(fallback, true)` |

Do not compare states with literal lists such as `["unknown", "unavailable"]`.
Test `is defined` only for values that can really be missing: event data (`nspanel_event.*`), attributes, trigger-dependent variables, keys of user-provided mappings and list items.
Inputs always have a value, and variables set earlier in the same run are always defined, so they need no `is defined`.

## Nextion HMI (hmi/)

- Edit the source in `hmi/src/<project>/`: page code in `pages/*.nx`, components in `pages/*.page.toml`, macros in `macros.nx`, global code in `program.nx`.
  Code is strict Nextion syntax; do not switch a project to nxlang.
- `.hmi` and `.tft` files are build outputs. Do not edit or commit them; CI builds them from the source (`hmi/dev/scripts/hmi_build.sh`) and commits them to `main`.
- `if` conditions and commands such as `fill` and `cirs` do not accept inline arithmetic. Pre-compute values into scratch variables (`sys0`..`sys2`, `sya0`..`sya1`) first.
- Array indexes must also be pre-computed: `sys2=sys0+11` then `vis b[sys2],0`, never `vis b[sys0+11],0`.
- Variable names are limited to 14 characters.
- Escape sequences (`\uXXXX`, `\xNN`) are not supported in event code at runtime.
- Draw `fill` before `cirs` to avoid overwriting rounded corners.
- `vis` state is not preserved across page navigation, while `.txt` and `.pco` of global components are.
- `rest` always returns to the boot page and resets globals to the values declared in `Program.s`.
- Component names referenced from ESPHome must match the declared names exactly; wrong names produce silent `0x1A` errors.
- Icons come from the MDI font pipeline in `hmi/dev/fonts/`; `all_icons.h`, `all_icons.json` and the Blueprint's `all_icon_names` / `special_icons` lines are generated and must not be edited by hand.
- In the Blueprint, a fixed icon is its glyph with the icon name in a comment (`{{ "\uE392" }}{# mdi:thermostat #}`).
  An icon name known only at run time is looked up in `all_icon_names`: its position gives the codepoint (U+E000 + position).

## Documentation

- Update `docs/` (in Portuguese) in the same change when behavior, options or requirements visible to users change.
- Markdown must pass markdownlint (line length 200).
- Write for end users: describe behavior as it actually is, including limitations.

## Things agents must not do

- Edit files under `versioning/` or bump versions manually.
- Change the Blueprint, firmware or TFT version by hand; the release workflow sets it.
- Run `ferramentas/personalizar.py` again (its patch is already in the source).
- Edit generated files (`all_icons.h`, `all_icons.json`, the Blueprint's `all_icon_names` / `special_icons` lines, `hmi/*.hmi`, `hmi/*.tft`) instead of their sources.
- Commit compiled binaries (`.tft`, `.bin`) unless explicitly asked.
- Reformat or restructure unrelated code in the same change.
- Remove comments, docs or existing opt-in guards without being asked.
