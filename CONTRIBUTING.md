# Contributing

**English** · [Português](CONTRIBUTING.pt-BR.md)

NSPanel Essential is a personal project, made for the NSPanel US in portrait. Issues and pull requests are welcome, as long as they follow
the focus of the project (see the [README](README.md)). Everyone must follow the [Code of conduct](CODE_OF_CONDUCT.md).

## Issues

Use the issue templates. For problems, include the firmware, `.tft` and blueprint versions, the ESPHome log and a photo of the screen
(see [Report a problem](docs/howto.md#report-a-problem)).

## Pull requests

- One subject per pull request, against `main`.
- Title in the format `<prefix>: <Description starting with a capital letter>`, without a final period. Prefixes: `fix`, `feat`,
  `improve`, `ci`, `docs`, `style`, `build`, `refactor`, `test`, `chore`. The title is checked by the CI (`validate_pr_title.yml`).
- Change the source, not the generated files: the interface is in `hmi/src/nspanel_portrait/`; the `.hmi` and `.tft` in `hmi/` are
  built by the CI.
- Update `docs/` when you change something the user sees.
- Pass the checks: yamllint (`.rules/yamllint.yml`), markdownlint (`.rules/.markdownlint.jsonc`), clang-format (`.clang-format`) and
  flake8 (`--max-line-length=200`).

See [Development](docs/development.md) to build and test.

## Style

- C++: the ESPHome conventions and the repository's `.clang-format` (120-column limit).
- YAML: 200 characters per line at most.
- Markdown: 200 characters per line at most.
- Documentation and interface texts in English and Portuguese: English is the main language; when you change one, update the other.
  Interface texts go in `components/nspanel_essential/i18n.h` (firmware) or behind `boot.lang` (TFT), never straight in the code.

## Use of AI

Contributions made with the help of AI are accepted, as long as the author has reviewed and understands what they are sending.
