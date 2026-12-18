# Blueprint

O blueprint **NSPanel Essential Configuration** é a automação do Home Assistant que configura o painel:
o que cada botão faz, o que o resumo mostra, os botões físicos, o tempo e o clima.
Como importar e criar a automação está em [Instalação](install.md#5-importar-o-blueprint-e-criar-a-automação).

Os nomes das opções no Home Assistant ainda estão em inglês, menos as do resumo.
Este guia segue a ordem das seções do blueprint.

Para manter a lista curta, as opções de um botão (ícone, nome, cores...) só aparecem depois que a entidade é escolhida.
Limpar a entidade esconde as opções de novo, e escondidas elas não têm efeito.

O blueprint aceita qualquer ícone MDI do Home Assistant, mas a tela só tem os da
[tabela de ícones](icons/cheatsheet.html).

> [!IMPORTANT]
> Use uma automação por painel. Nunca escolha o mesmo painel em duas automações.

## NSPanel device (obrigatório)

O painel que esta automação configura. A lista mostra os dispositivos ESPHome do NSPanel Essential
(e também os do NSPanel Easy, para quem está migrando).

O idioma não é escolhido aqui: é a substitution `language` no YAML do ESPHome (veja [Idioma](localization.md)).

## Localization

- **Date Format** e **Time Format:** como a data e a hora aparecem no resumo e nas páginas de previsão.
- **Temperature Unit:** precisa ser a mesma da substitution `temp_units` do firmware.
- **System settings - Decimal Separator:** separador decimal dos números.
- **Compact unit display:** tira o espaço entre o número e a unidade.

## Weather and temperature

### Weather entity from HA

A entidade de tempo usada no **card 2 do resumo** (condição e temperatura) e nas páginas de previsão.
A maioria das integrações funciona; valores que a integração não fornece ficam de fora.

Os valores da previsão aparecem como números inteiros, menos onde isso esconderia a variação de um dia para o outro:
a pressão em inHg e a chuva em polegadas têm 2 casas decimais; a pressão em kPa e a chuva em mm, 1.

### Weather pages - Show maximum temperature first

As páginas de previsão mostram `<mín> / <máx>`. Ligue para mostrar `<máx> / <mín>`.

### Resumo, card 1 - Temperatura interna

Um sensor de temperatura ou uma entidade `climate` (usa a temperatura atual dela) para o card 1 do resumo.
Deixe vazio para usar o sensor do próprio painel. O card também volta para o sensor do painel quando a entidade
fica sem valor ou o Home Assistant cai.

### Resumo, card 2 - Temperatura externa

Um sensor de temperatura externa para o card 2. Vazio, o card usa a temperatura da entidade de tempo.

### NSPanel Temperature Sensor - Calibration Reference

O sensor do painel marca mais que a temperatura real, porque o próprio painel esquenta.
Escolha um sensor de temperatura (ou um `climate`) no mesmo cômodo, perto do painel mas não logo acima dele,
e o painel calibra o próprio sensor contra ele automaticamente.

O painel continua usando o próprio sensor para tudo, inclusive o termostato do [addon PID](addon_climate.md),
e assim segue funcionando sem o Home Assistant. A referência só ajusta a entidade **Temperature Correction**:

- A calibração começa 30 minutos depois da partida, quando o aquecimento do painel se estabiliza.
- Uma vez por minuto, a correção anda devagar na direção da diferença entre a referência e a leitura sem correção.
- A correção só muda em passos inteiros (0,1 °C ou 1 °F) e é guardada entre reinícios.
  Ela só muda quando o valor calibrado se afasta ¾ de passo (`temp_calibration_hysteresis`).

A calibração pausa e mantém a correção atual quando a referência fica `unavailable`, `unknown` ou sem número;
quando o Home Assistant está fora por mais de `api_stale_grace_period` (30 s por padrão); quando a referência
não muda há 2 horas (`temp_calibration_max_age`); ou quando a diferença passa de 10 °C (18 °F), o que costuma
indicar unidade diferente.

> [!NOTE]
> A referência precisa estar na mesma unidade de `temp_units`. Com uma referência escolhida, mudanças manuais na
> Temperature Correction são sobrescritas. Escolher ou trocar a referência reinicia o painel uma vez, como qualquer
> [assinatura da API](api_subscribe.md). Os tempos podem ser mudados por [substituições](substitutions.md#avançado).

## Climate entity

- **Main climate Entity:** a entidade climática principal. O toque no card 1 do resumo abre a página dela.
  Com o [addon PID](addon_climate.md), escolha aqui o termostato criado pelo painel.
- **Embedded thermostat - Entity override:** o blueprint reconhece o termostato do próprio painel pelo ID terminado em
  `_thermostat`. Se você renomeou a entidade, escolha-a aqui para ela continuar sendo controlada no painel.
- **Embedded Thermostat - Regulate on the Calibration Reference:** com o addon PID e uma referência de calibração,
  o termostato regula pela referência em vez do sensor calibrado do painel.

## Climate page, Water heater page e Humidifier page

Botões personalizados (entidade, ícone, cor e ação de toque longo) e valores (sensores) mostrados nessas páginas de detalhe.

Uma entidade climática com até cinco presets mostra os presets como botões, ao lado dos modos.
Com mais presets, a página tem um botão que abre a lista. Com modos de ventilação, aparece também o botão do ventilador.

> [!NOTE]
> O painel acompanha as entidades dos botões personalizados por [assinaturas](api_subscribe.md); trocar essas entidades
> reinicia o painel uma vez.

## QR code

- **QR Code page - Label:** título da página.
- **QR Code content entity:** entidade cujo estado vira o QR code.
- **QR Code content - Fallback static value:** texto fixo, usado sem a entidade.

Para uma rede Wi-Fi, use `WIFI:S:<nome da rede>;T:WPA;P:<senha>;;`.

## Hardware buttons

Os dois botões físicos abaixo da tela.

- **Visibility Pages:** páginas em que as barras de estado dos botões aparecem. Padrão: as páginas de botões.
- **Labels Pages:** páginas em que os rótulos aparecem. Qualquer página da lista pode ser escolhida (páginas de botões,
  resumo, protetor de tela, previsão, detalhes...).
- **Bar color when `On` / `Off`** e **Always Show Bar:** cores das barras e se a barra aparece também desligada.
- **Activate relay N local fallback:** sem Wi-Fi ou sem Home Assistant, o botão liga e desliga o relé direto.
- **Relay N - Entity override:** quando a entidade do botão é o relé do próprio painel, o toque age no relé na hora,
  mesmo sem o Home Assistant. O blueprint reconhece o relé pelo ID terminado em `_relay_1`/`_relay_2`; use esta opção
  só se renomeou o relé ou usa uma entidade criada a partir dele (por exemplo uma luz com **Mostrar como**).
- **Left/Right hardware button - Entity:** entidade que o botão liga e desliga. Grupos antigos (`group.*`) funcionam.
- **Custom action** e **double click action:** ações suas no toque e no toque duplo (o toque duplo precisa da
  substitution `hw_button_left_double_click`/`hw_button_right_double_click`, veja [Personalização](customization.md#toque-duplo-nos-botões-físicos)).
- **Label type / Label text / Label icon:** rótulo acima do botão, em texto (até 10 caracteres) ou ícone.
  Sem o Home Assistant, o rótulo fica apagado, a não ser que o botão controle o relé localmente.
- **Hold assignment** e **custom hold action:** o que o toque longo faz.
- **State Indicator Entity:** outra entidade para a barra e o ícone mostrarem o estado.
- **Text color:** cor do rótulo. Para o rótulo seguir a cor da barra, use a substitution
  `buttons_bar_text_follow_color: "true"`.

## Button pages

**Button pages - Overall / Icon size:** tamanho dos ícones nos cards.

**Button page 01 a 04:** 8 botões por página, numerados da esquerda para a direita e de cima para baixo:

| | Página 1 | Página 2 | Página 3 | Página 4 |
| :--: | :--: | :--: | :--: | :--: |
| Linha 1 | 1 · 2 | 9 · 10 | 17 · 18 | 25 · 26 |
| Linha 2 | 3 · 4 | 11 · 12 | 19 · 20 | 27 · 28 |
| Linha 3 | 5 · 6 | 13 · 14 | 21 · 22 | 29 · 30 |
| Linha 4 | 7 · 8 | 15 · 16 | 23 · 24 | 31 · 32 |

Para cada botão:

- **Entity:** a entidade. Uma página sem nenhuma entidade é pulada na navegação.
- **Label** e **Icon:** nome e ícone (vazio usa o `friendly_name` e o ícone da entidade).
- **Icon color:** cor do ícone com a entidade ligada. O card ligado ganha borda ciano; o nome (branco) e o estado
  (`#B8C4D8`) têm cores fixas.
- **Require confirmation:** pede confirmação antes de agir.
- **Custom action:** uma ação sua no lugar do comportamento padrão.
- **State Indicator Entity** e **State Value:** outra entidade (e o valor dela) que define se o card está ligado.

O **Page title** não aparece na tela: as páginas de botões não têm título.
O comportamento do toque e do toque longo está em [Interface](interface.md#páginas-de-botões).

## Resumo (Entities page 01)

A Entities page 01 é o resumo. Os cards 1 e 2 são fixos (veja [Weather and temperature](#weather-and-temperature));
as linhas 3 a 8 são os cards 3 a 8.

**Entities pages - Overall:** alinhamento da coluna de valores e se os ícones das entidades aparecem.

Para cada linha 3 a 8:

- **Entity, Label e Icon:** a entidade, o nome e o ícone do card.
- **Resumo, card N - Destaque:**
  - *Ativo* (padrão): borda ciano enquanto a entidade está ligada, aberta, tocando, em uso ou com valor maior que zero.
  - *Alerta*: borda e valor âmbar nessas mesmas condições. Bom para janelas abertas, vazamento, alarme.
  - *Nunca destacar.*
- **Resumo, card N - Tocar abre os detalhes:** ligado (padrão), o toque abre a página de detalhe da entidade direto no painel.
  Desligado, o toque vai para o Home Assistant como evento `button_click` (página `entitypage01`, componente `cardNN`),
  para uma ação sua (veja abaixo).

O **Page title** não aparece: o resumo mostra o nome do painel (`friendly_name`).

> [!NOTE]
> O destaque e o toque são feitos pelo próprio painel, que acompanha as entidades por [assinaturas](api_subscribe.md).
> Mudar a entidade, o destaque ou o toque de um card reinicia o painel uma vez.

### Ações personalizadas dos cards

O blueprint `personalizacoes/nspanel_resumo_cards.yaml` roda uma ação sua quando um card com
**Tocar abre os detalhes** desligado é tocado. Importe pelo endereço
`https://raw.githubusercontent.com/victorvcunha/nspanel-essential/refs/heads/main/personalizacoes/nspanel_resumo_cards.yaml`
e crie uma automação por painel, escolhendo a ação de cada card. Ele vai ser incorporado ao blueprint principal mais adiante.

## Screensaver

- **Display time**, tamanho e cor da fonte, e cor de fundo do protetor de tela.
- **Wake-up sensors:** sensores binários (presença, porta...) que acordam o painel quando ficam `On`.
  O painel fica aceso enquanto algum estiver `On`. Sem o Home Assistant, os sensores são ignorados.

## Media player

Intervalo de atualização da página de mídia e atraso depois de cada comando.

## Entity details pages

Ajustes finos das páginas de detalhe: tempo de espera entre atualizações, intervalo de atualização de reserva,
número máximo de atualizações e tempo limite de sincronização. Os padrões servem para quase todos.

## Versioning

O painel e o blueprint conferem as versões um do outro a cada partida.

- **Version check - Ignore older ESPHome firmware:** por padrão, o blueprint para quando o firmware é mais antigo que o
  mínimo que ele exige. Ligue para continuar enquanto atualiza o firmware (recursos novos só funcionam depois).
  Quando o firmware removeu ações que o blueprint usa, ele para de qualquer jeito e pede atualização do blueprint.
- **Custom actions:** ações suas quando o firmware, o `.tft` ou o blueprint estão desatualizados.
  As variáveis `blueprint_version`, `min_esphome_version_string`, `api_version`, `nspanel_name` e `nspanel_deviceid`
  podem ser usadas. Para tarefas longas, chame um script com `script.turn_on`.

As tags das releases têm o formato `v<versão>` (por exemplo `v2026.12.1`).

## Advanced settings

- **Unavailable entities - Button appearance:** como aparece um botão cuja entidade está indisponível.
- **Buttons - Tap behavior:** *Toggle* (o toque liga e desliga; o toque longo abre os detalhes) ou
  *Open details when adjustable* (o toque abre os detalhes de luzes com brilho, persianas com posição e ventiladores com velocidade).
- **Values - Hide when zero:** esconde valores numéricos que arredondam para 0.
- **Icon fallback color** ligado e desligado: cores usadas quando a entidade não tem uma.
- **Back/Close Button Icon Size:** tamanho do ícone de voltar/fechar.
- **Command Delay:** atraso entre comandos. Aumente se algumas páginas carregarem pela metade com Wi-Fi fraco.
