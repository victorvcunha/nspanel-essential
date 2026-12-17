# NSPanel Essential

Firmware ESPHome, interface Nextion e blueprint do Home Assistant para o
**Sonoff NSPanel US em pé** (`nspanel_portrait`, Nextion NX4832F035), com o
visual escuro do painel Guition ESP32-4848S040C_I.

Fork independente do [NSPanel Easy](https://github.com/edwardtfn/NSPanel-Easy)
de Edward Firmo (licença MIT), a partir da versão **v2026.12.0**. Não acompanha
mais o projeto original. O README original foi mantido em
[README.upstream.md](README.upstream.md) e a documentação original em `docs/`.

## Estado

Em transição. Hoje o `.tft` personalizado é gerado pelos scripts de
[`projeto_fonte/`](projeto_fonte/), que aplicam patches sobre a fonte original:

1. `gerar_imagens.py`: gera as imagens no estilo Guition.
2. `personalizar.py`: edita `hmi/src/nspanel_portrait`.
3. `build_tft.sh`: compila o `.tft` com o nxwright.
4. `staging.sh` + `simular.py`: simulam o `.tft` e geram capturas.

## Roteiro

1. Aplicar as mudanças direto na fonte; GitHub Actions gerando o `.tft` e o firmware.
2. Remover os outros modelos (EU, paisagem) e o tema claro.
3. Firmware: cor do botão ligado, rótulos dos botões físicos, página principal
   configurável, resumo nativo, versão e URL do `.tft` apontando para este repositório.
4. Blueprint simplificado, com os cards do resumo incorporados.
5. Visual Guition nas páginas de detalhe.

## Licença

MIT. Veja [LICENSE](LICENSE); o aviso de copyright do projeto original foi mantido.
