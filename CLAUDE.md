# NSPanel Essential

Fork independente do NSPanel Easy (edwardtfn/NSPanel-Easy, licença MIT), a partir da **v2026.12.0**. Não acompanha mais o projeto original. Manter o aviso de copyright original no LICENSE.

## Decisões

- Nome: **NSPanel Essential**. Repositório público no GitHub do Victor.
- Hardware: só **Sonoff NSPanel US em pé** (`nspanel_portrait`, Nextion NX4832F035, rotação 180°). Remover EU, paisagem, blank e o tema claro.
- **Idiomas: inglês e português** (como no Guition Essential). O idioma da interface é escolhido no blueprint ("Language", em Localization) e salvo no painel (global `mui_language`); não há mais a substitution `language` nem os outros 53 idiomas do NSPanel Easy. Opção padrão "Home Assistant language" (`auto`): o blueprint resolve em `panel_language` pela variável `ha_language`, que a integração grava no blueprint que instala (`HA_LANGUAGE_LINE` em `blueprint_files.py`; importado à mão, fica `en`). As notificações do blueprint seguem `panel_language`. Primeira partida sem blueprint: inglês.
  - Firmware: textos em `components/nspanel_essential/i18n.{h,cpp}` (`tr(txt::X)`, `weekday_name`, `month_name`, `relative_day`; tabelas das páginas com `Tr{en, pt}`). Não escreva texto visível direto no código.
  - TFT: global `boot.lang` (0 inglês, 1 português), escrita pelo firmware. Os rótulos fixos ficam em inglês no layout (`layout_paginas.py`) e cada página põe o português no load (`if(boot.lang.val==1)`); os textos trocados pelo código da página usam o mesmo `if`.
  - Trocar o idioma redesenha o resumo, o protetor e a data e volta o painel para a página principal (`localization_language_update`).
  - Blueprint: nomes e descrições dos campos em inglês (o HA não traduz blueprints); as chaves não mudaram.
  - Documentação: o inglês é o idioma principal (`README.md`, `docs/`); o português é a versão traduzida (`README.pt-BR.md`, `docs/pt-BR/`).
- Visual: igual ao painel Guition ESP32-4848S040C_I (LVGL) do quarto principal.
  - Fundo preto `#000000` (no Guition é `#0B1426`).
  - Cards `#16233D` com borda `#2A3A5C`; ligado `#1B2D4D` com borda ciano `#3BC9F5`.
  - Ícone ligado âmbar `#FFC94D`, desligado `#7E8BA3`; texto `#E6ECF5`, secundário `#8E9BB3`/`#B8C4D8`; alerta `#FFB020`.

## Painéis em uso (todos NSPanel US, firmware/TFT/blueprint 2026.12.0)

- `nspanel_entrada`: Interruptor da Entrada
- `nspanel_hugo`: Interruptor 1 do Quarto Hugo
- `nspanel_alice`: Interruptor 1 do Quarto Alice

HA em `http://192.168.31.3:8123`. O `.tft` personalizado é servido de `/config/www/nspanel/nspanel_portrait_custom.tft` (substitution `nextion_update_url`).

## Estado atual

As mudanças do visual Guition já estão direto na fonte `hmi/src/nspanel_portrait` (aplicadas uma única vez com `ferramentas/personalizar.py`, que não deve ser rodado de novo). O `.tft` é compilado pelo CI a partir da fonte.

- **CI:** `hmi_build.yml` compila os `.hmi`/`.tft` a cada push na `main` que mexa em `hmi/src` e faz o commit dos arquivos gerados. `esphome_build.yml` compila o firmware a cada push na `main`. `versioning.yml` está só manual até o passo 3. Os workflows do projeto original que dependiam de segredos (Discord, Claude) ou da comunidade (stale, labeler, métricas, docs) foram removidos.
- **`ferramentas/`:**
  - `gerar_imagens.py` (+ `compor.py`): gera as imagens no estilo Guition (59 slots do tema escuro a partir de `hmi/dev/pics/mapping.yaml`, mais 136, 137 e 138). Roda no Windows com `pillow`, `pyyaml` e `pycairo`; as imagens geradas vão para `hmi/src/nspanel_portrait/pictures/picture-NNNN.png`.
  - `simular.py`: simulador headless do nxwright, com capturas e testes de toque e deslize. No simulador, o eixo vertical sai invertido em relação ao aparelho.
  - `capturas.py`: gera as capturas da documentação (`docs/pics/screens/en` e `pt`) no simulador, com dados de exemplo; rodar de novo ao mudar uma página.
  - `personalizar.py`: histórico do patch já aplicado.
- **Firmware ↔ TFT:** o TFT novo depende do firmware novo (o timer `cor_guition` e o redirecionamento da Home saíram do TFT). Atualizar os dois juntos.
- **Releases:** `release.yml` (manual) grava a versão, compila o TFT, cria a tag `v<versão>`, move a `latest` e publica a release. `ref_url`, `nextion_update_base_url` e o `source_url` do blueprint apontam para este repositório. O `nextion_update_url` do painel tem prioridade sobre a URL da release.
- Compilação local no Windows: instalar o nxwright `a392a62` num venv e repetir os passos de `hmi/dev/scripts/hmi_build.sh` (o script espera `venv/bin`, então não roda direto no Windows).

Mudanças já feitas:

- **Páginas de botões:**
  - Sem título, sem X e sem chips; grade 2×4 de cards 145×100: ícone no alto (font-08 fixa), status (`buttonNNbri`), nome (`buttonNNtext`, font-01, 1 linha) e área (`buttonNNarea`, font-00, `#8E9BB3`; IDs `sys0+43`, antes dos hotspots, que ficam em `sys0+51`); pontinhos de página no rodapé.
  - Duas linhas como no Guition: `buttons_setup` recebe `labels` e `areas`. No blueprint, "Name (line 1)" (vazio: nome da entidade sem a área, no começo ou no fim, com o "do/da/de") e "Area (line 2)" (vazio: `area_name` da entidade). Sem título de página nem tamanho de ícone (API 5.0).
  - Cor do nome (branco) e do status (`#B8C4D8`) iguais ligado e desligado, definidas no firmware (`BUTTON_COLOR_LABEL`/`BUTTON_COLOR_STATUS` em `page_buttons.h`).
  - Guarda contra deslize (`swipex2/swipey2` + `sys1`) para não acionar o botão.
- **Navegação:**
  - Puxar de cima para baixo abre o resumo (`entitypage01`); empurrar para cima volta (`resumo_origem=dp`).
  - Na `buttonpage01`, deslizar para a direita leva à última página de botões ativa.
- **Resumo (`entitypage01`):**
  - Relógio (font-05) copiado de `boot.time` (global da página `boot`, escrito pelo firmware). Sem título e sem data: no lugar, o botão de engrenagem `config` (ID 16, 44×44 no canto superior direito, ladrilho desenhado nas imagens 136–138 por `gerar_imagens.py`) abre `settings`; o voltar da `settings` volta ao resumo.
  - 8 cards 2×4 com fundo próprio (`cardNNbg`, IDs 3–10) e hotspots `card01..08` que mandam `localevent "entitypage01,short_click,cardNN"`.
  - Destaque pela variável global `entitypage01.destaque` (2 bits por card: 0 normal, 1 ativo, 2 alerta), aplicada por `destaque_tm` (150 ms).
  - **Cards fixos (firmware):** o card 1 mostra a temperatura interna (`card01:t`: sensor ou `climate`, entrada "Resumo, card 1 - Temperatura interna"; sem ela, sem valor ou sem HA, o sensor do próprio painel) e o toque abre a entidade climática principal (`card01:d`), se houver. O card 2 mostra o tempo: `card02:w` (condição → ícone e texto em português) e `card02:t` (temperatura externa; padrão o atributo `temperature` da entidade de tempo). O toque no card 2 abre `weather01` direto no TFT; nas páginas de previsão, o X e empurrar para cima voltam ao resumo. `page_resumo.cpp` escreve os dois cards ao abrir o resumo e a cada mudança. Os cards 3 a 8 continuam com as entidades 03 a 08 da Entities page 01 (as entradas 01 e 02 saíram).
  - **Nativo (firmware):** o blueprint principal vincula a entidade de cada linha da Entities page 01 pelas assinaturas (`api_subscribe`): `cardNN` (ativo), `cardNN:a` (alerta), `cardNN:d` (toque abre os detalhes no painel, pelo script `entity_details_open`). `page_resumo.cpp` classifica o estado (como as outras assinaturas; valor numérico ≤ 0 é inativo) e escreve `entitypage01.destaque`. Sem `:d`, o toque vai para o HA como `button_click` e roda a "Ação ao tocar" do card. Entradas no blueprint: "Resumo, card N - Destaque" e "Resumo, card N - Tocar abre os detalhes". Mudar os vínculos reinicia o painel (as assinaturas só valem no boot seguinte).
- **Protetor de tela:** o `relogio_tm` desenha com `xstr` um bloco de 320×320 (relógio font-06 e data de `boot.time`/`boot.date`, temperatura interna e até 4 linhas nome/estado) e o muda de lugar a cada minuto só na vertical (`pos` 0–8, de 14 em 14 px; `fill` apaga o anterior; linhas em font-03, de 40 px, na largura toda). `text`/`data` só servem à tela de partida. Os textos são globais da página (`temp`, `n1..n4`, `v1..v4`, `redraw=1` para redesenhar), escritos por `page_screensaver.cpp`: a temperatura vem de `resumo_cards_send` (a mesma do card 1), os nomes e unidades do blueprint (`text_list` em `mem`, `screensaver_lineN` = [nome, unidade]) e os estados das assinaturas `ss1..ss4` da página `screensaver` (traduzidos para português; binary_sensor pelo device_class). No blueprint: as cores e "Protetor de tela, linha N - Sensor/Nome".
- **Removidos nesta rodada:** a página e a ação `qrcode`; o select "Display Model" (o firmware assume sempre o NSPanel US, script `display_model_apply`); as opções de tamanho de fonte e de ícone do blueprint (`button_back_font` saiu do firmware); arquivos sem uso (`prebuilt/*.bin`, `hmi/dev/nextion2text`, `hmi/dev/*.md`, imagens de paisagem, `.coderabbit.yml`, scripts de métricas e de comentários).
- **Página principal:** substitution `home_page` (padrão `buttonpage01`, em `hw_display.yaml`) define o `home_page_id`; o timeout volta para ela e toda navegação para "home" abre ela.
- **Rótulos dos botões físicos:** o firmware desenha em qualquer página escolhida em "Hardware Buttons - Labels Pages" do blueprint (xstr y 446, recorte do fundo da página). Para a cor seguir a barra: `buttons_bar_text_follow_color: "true"`.
- **Ações dos cards:** no blueprint principal. "Resumo, card N - Ação ao tocar" (cards 3 a 8, e o card 1 em Weather and temperature) roda com "Tocar abre os detalhes" desligado: o painel manda `button_click` (`entitypage01`, `cardNN`) e o ramo "Summary cards" do "Button click" roda a ação. O blueprint `personalizacoes/` saiu.

- **Página da luz:** como o detalhe da luz do Guition, numa tela só: card da cor (slider vertical de matiz, no lugar da roda) e card do brilho (slider 92×280) lado a lado, ou só o brilho no centro numa luz sem cor; temperaturas predefinidas (2200–6500 K) no rodapé. Layout em `ferramentas/layout_paginas.py` (componentes na ordem dos IDs: o firmware usa 3 = efeitos, 4 = liga/desliga, 25 = liga/desliga grande); imagens 139–146 em `gerar_imagens.py`. O firmware manda `light_features_mask` sempre com o bit 5, `kmin`/`kmax`/`preset` e o matiz (`hs_color` e `color_mode` entraram no snapshot do blueprint).
- **Persiana e ar:** como as páginas do Guition. Persiana: Abrir/Parar/Fechar à esquerda, card da abertura à direita e posições predefinidas (0 a 100%) no rodapé; com inclinação, dois cards e os botões no rodapé (o firmware manda `tilt_mode` e `click sub_layout,1`, que troca `cover.pic` entre 147 e 149). Ar: card − alvo + (alvo único em `target_temp`; faixa em `target_high`/`target_low`, tocar escolhe qual o − e o + ajustam), fileira de modos desenhada pelo firmware (`picq` do fundo 150, `pic` dos cards 161–174, uma largura para cada quantidade de 1 a 7, e `xstr` do ícone; `button01..07` ficam escondidos e o hotspot `modos_toque` manda `climate,slot,N` pela posição do toque, com `modos_n` cards; o blueprint filtra os `hvac_modes` do snapshot por "Climate page - Modos exibidos"); a fileira de baixo (predefinição, ventilação, oscilação, `button08`/`button09`) é desenhada igual, em y 322, a partir do cache `climate_extras` (`climate_extra_set`), com o hotspot `extras_toque`: `exN` = código do N-ésimo card (1, 2, 3, 8, 9), `click button08/09` para os do blueprint e `climate,extra,N` para os outros; os componentes ficam escondidos e extras (predefinição = ID 26, ventilação = 27, oscilação = 28 com `swing_modes`/`swing_mode` no snapshot: com 2 modos o toque alterna, com mais abre a lista; `button08`/`button09`). Os sliders do ar só guardam o valor e ficam escondidos. O layout das três páginas sai de `ferramentas/layout_paginas.py`; o `theme_apply` não mexe mais nessas imagens.
- **Outras páginas de detalhe** (layout em `ferramentas/layout_paginas.py`, imagens 141, 148 e 153–160): ventilador (IDs dos toques e imagens em `page_fan.h`), mídia (como a do Guition: o que o aparelho não tem fica apagado e com `tsw 0`; `vol_step=1` quando só há `VOLUME_STEP`), aspirador (toques 16–18), temporizador, alarme (com card do estado), interruptor/botão (card 140/141) e aquecedor/umidificador (imagens do ar). Cards: `<nome>_card`, `_icon`, `_text` e a área de toque por cima.
- **Card sozinho na linha:** nas páginas de botões, os componentes `largoN{pic,text,icon,bri,area}` e o hotspot `largoN` (linha N, imagens 175/176) substituem o botão sozinho (pela máscara `is_buttonpageNN`, no load); o `largo_tm` copia texto, ícone, cor e estado (picc 47 = ligado) do botão escondido, que o firmware continua escrevendo, e o hotspot faz `click` nele. No resumo (cards 3 a 8), `largoNbg/_icon/_label/_value` (linhas 2 a 4, imagens 177–179 = 136–138 largas); o `largo_tm` (150 ms) decide pelo nome ou valor do card. As imagens largas saem de `alargar()` em `gerar_imagens.py`. No simulador, `vis b[n]` e `b[n].attr` são recusados (no aparelho funcionam).
- **Memória da tela:** 16 MB no total e o `.tft` tem cerca de 13,7 MB. Os slots sem uso são imagens de 1×1 (`SEM_USO` em `gerar_imagens.py`); as imagens não são comprimidas (uma tela inteira = 300 KB).
- **Expressões na Nextion:** são calculadas da esquerda para a direita, sem precedência (`a+=b/2` vira `(a+b)/2`).
- **Documentação:** em inglês em `docs/` e em português em `docs/pt-BR/` (mesmos nomes de arquivo, seletor de idioma no alto de cada página), só com o que existe (índice em `docs/README.md` e `docs/index.md`, navegação em `mkdocs.yml`; o site não é publicado). Guias próprios: `migration_nspanel_easy.md` (troca do NSPanel Easy), `interface.md` (páginas e gestos) e `development.md`. Os links do firmware e do blueprint apontam para as âncoras em inglês. Ao mudar algo visível, atualizar as duas versões.
- **Integração (HACS):** `custom_components/nspanel_essential` (+ `hacs.json`) só instala o blueprint em `blueprints/automation/victorvcunha/nspanel_essential_blueprint.yaml` (o mesmo caminho do import pelo GitHub), recarrega as automações quando ele muda e avisa por notificação ao instalar e ao atualizar. "Adicionar painel" (subentrada `panel` em `config_flow.py`, arquivo em `device_files.py`) cria `/config/esphome/<nome>.yaml` com chave da API nova, `ota_encryption`, os segredos do Wi-Fi e `ref: latest`, sem sobrescrever. Não mexe no `.tft` (continua vindo da release do GitHub) nem no firmware. A cópia em `custom_components/nspanel_essential/blueprints/` e a versão do `manifest.json` são gravadas pelo `release.yml`; na `main`, ficam as da última release (o `validate_integration.yml` confere, com hassfest e a validação do HACS).
- **Blueprint e modelo:** o firmware se identifica como `victorvcunha.nspanel-essential`, então o modelo no HA é `nspanel-essential`; o filtro de dispositivo e a contagem de painéis do blueprint aceitam `nspanel-essential` e `NSPanel-Easy`.
- **Nome:** tudo usa o nome novo: blueprint `nspanel_essential_blueprint.yaml`, componente `components/nspanel_essential` (namespace `esphome::nspanel_essential`, flags `NSPANEL_ESSENTIAL_*`), evento `esphome.nspanel_essential` e `nspanel_essential_page_refresh_request`. "NSPanel Easy" só fica onde fala do projeto original (licença, créditos, guia de migração, links de issues de lá, o modelo `NSPanel-Easy` aceito pelo filtro). O marcador "Easy" da EEPROM do TFT (`program.nx`) ficou, para não apagar o que os painéis guardam.

## Problemas conhecidos

- **Timeout Page:** resolvido com `home_page` (a `buttonpage01` é a página principal de verdade); falta testar no aparelho.
- Páginas de detalhe: todas com o layout do Guition; as de previsão do tempo só mudaram as cores. Falta ver tudo no aparelho.
- O Victor relatou outros bugs, ainda não detalhados.

## Roteiro

1. ~~Fork e base: aplicar as mudanças direto na fonte; GitHub Actions gerando o `.tft` (`hmi_build.yml`) e compilando o firmware.~~ Feito.
2. ~~Enxugar: remover os outros modelos e o tema claro.~~ Feito: só a fonte `nspanel_portrait`; o firmware tem um único modelo (`NSPanel US`, ID 2 na EEPROM) e não tem mais o select `Background type`. Os slots das imagens do tema claro continuam no `.tft` como 1×1 (o ID é a posição na lista e o firmware usa os números); `hmi/dev/pics` e `hmi/dev/*.md` ainda citam os outros modelos.
   - ~~Segunda limpeza~~ Feita: sem Chips, sem Home (e `home_simple`), sem Graph (só servia os valores da Home), sem Entities pages 02–04, Utilities e Notification, e sem os addons cover, climate heat/cool/dual e climate backup (dependia deles). Ficam as 4 páginas de botões e a Entities page 01 (resumo). Depois saíram também os addons PID (termostato embutido): nenhum painel usava. No `.tft`, os globais que a Home guardava (`time`, `date`, `units_sep`, `dec_sep`...) foram para a página `boot`.
3. Firmware: ~~cor do botão ligado; rótulos dos botões físicos em qualquer página; página principal configurável; versão e URL do `.tft` apontando para as releases do próprio repositório~~ (feito); ~~resumo nativo (destaque e toque)~~ (feito: o firmware acompanha as entidades).
4. ~~Blueprint: simplificar e incorporar o dos cards~~ Feito: um blueprint só (ações dos cards no principal); sem "Value column alignment" e "Show Entity Icons" (cards sempre com ícone e valor à esquerda); campos do resumo renomeados para "Resumo, card N - Entidade/Nome/Ícone" (as chaves continuam `entities_entityNN*`).
5. ~~Visual Guition nas páginas de detalhe~~ Feito (só cores e imagens; disposição original):
   - `gerar_imagens.py` desenha as peças (sliders da persiana, ventilador, luz e brilho; modos do ventilador; botões de ação das configurações; barra de temperatura do ar, slot 37) e passa como `trocas` ao `compor()`; os quadros do alarme (slots 42–45) são gravados direto, com o fundo nos cantos.
   - Cores das `.page.toml` e `.nx` das páginas de detalhe trocadas pela paleta; globais `color_pco_*` do `program.nx` e substitutions `THEME_DARK_COLOR_PCO_*` também.
   - Firmware: constantes `Colors::GUITION_*` em `nextion_constants.h`; alarme (botões e ícone), modos inativos do ar e do aquecedor, setas e modos do ventilador, botão de ligar da luz/ventilador, bateria da persiana e progresso da mídia.
