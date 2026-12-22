# Como contribuir

O NSPanel Essential é um projeto pessoal, feito para o NSPanel US em pé. Issues e pull requests são bem-vindos, desde que sigam o foco do
projeto (veja o [README](README.pt-BR.md)). Todos devem seguir o [Código de conduta](CODE_OF_CONDUCT.md).

## Issues

Use os modelos de issue. Para problemas, inclua as versões de firmware, `.tft` e blueprint, o log do ESPHome e uma foto da tela
(veja [Relatar um problema](docs/pt-BR/howto.md#relatar-um-problema)).

## Pull requests

- Um assunto por pull request, contra a `main`.
- Título no formato `<prefixo>: <Descrição começando com maiúscula>`, sem ponto final. Prefixos: `fix`, `feat`, `improve`, `ci`, `docs`,
  `style`, `build`, `refactor`, `test`, `chore`. O título é conferido pela CI (`validate_pr_title.yml`).
- Mude a fonte, não os gerados: a interface fica em `hmi/src/nspanel_portrait/`; o `.hmi` e o `.tft` em `hmi/` são gerados pela CI.
- Atualize `docs/` quando mudar algo que o usuário vê.
- Passe nas validações: yamllint (`.rules/yamllint.yml`), markdownlint (`.rules/.markdownlint.jsonc`), clang-format (`.clang-format`) e
  flake8 (`--max-line-length=200`).

Veja [Desenvolvimento](docs/pt-BR/development.md) para compilar e testar.

## Estilo

- C++: convenções do ESPHome e o `.clang-format` do repositório (limite de 120 colunas).
- YAML: limite de 200 caracteres por linha.
- Markdown: limite de 200 caracteres por linha.
- Documentação e textos da interface em inglês e em português: o inglês é o principal; ao mudar um, atualize o outro.

## Uso de IA

Contribuições feitas com ajuda de IA são aceitas, desde que o autor tenha revisado e entenda o que está mandando.
