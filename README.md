# NSPanel Essential

Firmware ESPHome, interface Nextion e blueprint do Home Assistant para o
**Sonoff NSPanel US em pé** (`nspanel_portrait`, Nextion NX4832F035), com o
visual escuro do painel Guition ESP32-4848S040C_I.

Fork independente do [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy)
de Edward Firmo (licença MIT), a partir da versão **v2026.12.0**. Não acompanha
mais o projeto original. O README original foi mantido em
[README.upstream.md](README.upstream.md) e a documentação original em `docs/`.

## Estrutura

- `hmi/src/nspanel_portrait`: fonte da interface Nextion, já com o visual Guition.
  O GitHub Actions compila o `.tft` a cada push na `main` e faz o commit em `hmi/`.
- `ferramentas/`: geração das imagens no estilo Guition e simulador do `.tft`.
- `personalizacoes/`: blueprint dos cards do resumo, até ser incorporado ao blueprint
  principal.
- Releases: workflow manual `Release` no GitHub Actions; o firmware baixa o componente
  e o `.tft` da tag `v<versão>` deste repositório.

## Roteiro

1. Aplicar as mudanças direto na fonte; GitHub Actions gerando o `.tft` e o firmware.
2. ~~Remover os outros modelos (EU, paisagem) e o tema claro; tirar Chips, Home,
   Entities pages 02–04, Utilities, Notification e os addons cover e climate
   heat/cool/dual.~~ Feito.
3. Firmware: cor do botão ligado, rótulos dos botões físicos, página principal
   configurável, resumo nativo, versão e URL do `.tft` apontando para este repositório.
4. Blueprint simplificado, com os cards do resumo incorporados.
5. Visual Guition nas páginas de detalhe.

## Licença

MIT. Veja [LICENSE](LICENSE); o aviso de copyright do projeto original foi mantido.
