# NSPanel Essential

Fork independente do NSPanel Easy (edwardtfn/NSPanel-Easy, licença MIT), a partir da **v2026.12.0**. Não acompanha mais o projeto original. Manter o aviso de copyright original no LICENSE.

## Decisões

- Nome: **NSPanel Essential**. Repositório público no GitHub do Victor.
- Hardware: só **Sonoff NSPanel US em pé** (`nspanel_portrait`, Nextion NX4832F035, rotação 180°). Remover EU, paisagem, blank e o tema claro.
- Idioma da interface e da documentação: português.
- Visual: igual ao painel Guition ESP32-4848S040C_I (LVGL) do quarto principal.
  - Fundo `#0B1426`.
  - Cards `#16233D` com borda `#2A3A5C`; ligado `#1B2D4D` com borda ciano `#3BC9F5`.
  - Ícone ligado âmbar `#FFC94D`, desligado `#7E8BA3`; texto `#E6ECF5`, secundário `#8E9BB3`/`#B8C4D8`; alerta `#FFB020`.

## Painéis em uso (todos NSPanel US, firmware/TFT/blueprint 2026.12.0)

- `nspanel_entrada`: Interruptor da Entrada
- `nspanel_hugo`: Interruptor 1 do Quarto Hugo
- `nspanel_alice`: Interruptor 1 do Quarto Alice

HA em `http://192.168.31.3:8123`. O `.tft` personalizado é servido de `/config/www/nspanel/nspanel_portrait_custom.tft` (substitution `nextion_update_url`).

## Estado atual

As mudanças do visual Guition já estão direto na fonte `hmi/src/nspanel_portrait` (aplicadas uma única vez com `ferramentas/personalizar.py`, que não deve ser rodado de novo). Compilada, a fonte gera um `.tft` idêntico byte a byte ao `nspanel_portrait_custom.tft` instalado nos painéis.

- **CI:** `hmi_build.yml` compila os `.hmi`/`.tft` a cada push na `main` que mexa em `hmi/src` e faz o commit dos arquivos gerados. `esphome_build.yml` compila o firmware a cada push na `main`. `versioning.yml` está só manual até o passo 3. Os workflows do projeto original que dependiam de segredos (Discord, Claude) ou da comunidade (stale, labeler, métricas, docs) foram removidos.
- **`ferramentas/`:**
  - `gerar_imagens.py` (+ `compor.py`): gera as imagens no estilo Guition (59 slots do tema escuro a partir de `hmi/dev/pics/mapping.yaml`, mais 136, 137 e 138). Roda no Windows com `pillow`, `pyyaml` e `pycairo`; as imagens geradas vão para `hmi/src/nspanel_portrait/pictures/picture-NNNN.png`.
  - `simular.py`: simulador headless do nxwright, com capturas e testes de toque e deslize. No simulador, o eixo vertical sai invertido em relação ao aparelho.
  - `personalizar.py`: histórico do patch já aplicado.
- **`personalizacoes/`:** `nspanel_rotulos_botoes.yaml` (colar no YAML do painel) e o blueprint `nspanel_resumo_cards.yaml`, até serem incorporados ao firmware e ao blueprint (passos 3 e 4).
- Compilação local no Windows: instalar o nxwright `a392a62` num venv e repetir os passos de `hmi/dev/scripts/hmi_build.sh` (o script espera `venv/bin`, então não roda direto no Windows).

Mudanças já feitas:

- **Páginas de botões:**
  - Sem título, sem X e sem chips; grade 2×4 de cards 145×100 com ícone centralizado, status abaixo e nome embaixo; pontinhos de página no rodapé.
  - Timer `cor_guition` (50 ms) corrige a cor do texto do botão ligado. O firmware força `10597`; corrigir no firmware.
  - Guarda contra deslize (`swipex2/swipey2` + `sys1`) para não acionar o botão.
- **Navegação:**
  - Puxar de cima para baixo abre o resumo (`entitypage01`); empurrar para cima volta (`resumo_origem=dp`).
  - Na `buttonpage01`, deslizar para a direita leva à última página de botões ativa.
- **Resumo (`entitypage01`):**
  - Relógio (font-05) copiado de `home.time`/`home.date`; `page_label` (font-02) com o nome do painel.
  - 8 cards 2×4 com fundo próprio (`cardNNbg`, IDs 3–10) e hotspots `card01..08` que mandam `localevent "entitypage01,short_click,cardNN"`.
  - Destaque pela variável global `entitypage01.destaque` (2 bits por card: 0 normal, 1 ativo, 2 alerta), aplicada por `destaque_tm` (150 ms).
- **Home escondida:** com `api==1`, o Preinitialize vai para a `buttonpage01`.
- **YAML (`personalizacoes/nspanel_rotulos_botoes.yaml`):** `!extend refresh_hardware_buttons_labels` desenha os rótulos dos botões físicos nas páginas de botões (xstr y 446), com `buttons_bar_text_follow_color: "true"`.
- **Blueprint `personalizacoes/nspanel_resumo_cards.yaml`:** ação e destaque dos cards (evento `esphome.nspanel_easy`, `component_val` em `entitypage01.destaque`).

## Problemas conhecidos

- **Timeout Page:** o firmware manda para a "home" → a Home redireciona → o firmware vê a página recarregada e zera todos os timers. Na `buttonpage01`, a página recarrega a cada timeout e a tela nunca escurece nem apaga. Paliativo: Timeout Page = 0. Correção: tornar a `buttonpage01` a página principal de verdade (`home_page_id`) no firmware.
- Faixa roxa na página de mídia (do `.tft` original).
- Páginas de detalhe (luz, ar, persiana, mídia) ainda com os controles originais.
- O Victor relatou outros bugs, ainda não detalhados.

## Roteiro

1. ~~Fork e base: aplicar as mudanças direto na fonte; GitHub Actions gerando o `.tft` (`hmi_build.yml`) e compilando o firmware.~~ Feito.
2. ~~Enxugar: remover os outros modelos e o tema claro.~~ Feito: só a fonte `nspanel_portrait`; o firmware tem um único modelo (`NSPanel US`, ID 2 na EEPROM) e não tem mais o select `Background type`. As imagens do tema claro continuam nos slots do `.tft` (o ID é a posição na lista e o firmware usa os números); `hmi/dev/pics` e `docs/` ainda citam os outros modelos.
3. Firmware: cor do botão ligado; rótulos dos botões físicos em qualquer página; página principal configurável; resumo nativo (destaque e ações); versão e URL do `.tft` apontando para as releases do próprio repositório.
4. Blueprint: simplificar e incorporar o dos cards.
5. Visual Guition nas páginas de detalhe.
