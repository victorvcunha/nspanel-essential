# Interface

[English](../interface.md) · **Português**

Como a tela do NSPanel Essential se organiza e como navegar nela.
O visual segue o painel Guition: fundo preto `#000000`, cards `#16233D` com borda `#2A3A5C` e, quando ligados,
fundo `#1B2D4D` com borda ciano `#3BC9F5` e ícone âmbar `#FFC94D`.

Os textos da tela ficam em inglês ou português, conforme o blueprint (veja [Idioma](localization.md)).

As imagens desta página vêm de uma simulação da tela, com dados de exemplo.

## Mapa das páginas

```text
                    puxar para baixo
  Páginas de botões ───────────────────▶ Resumo ──toque no card 2──▶ Previsão do tempo
  (1 ◀─▶ 2 ◀─▶ 3 ◀─▶ 4)  ◀─────────────          ◀── X ou empurrar para cima ──
                       empurrar para cima
        │ toque longo (ou toque, conforme a entidade)
        ▼
  Páginas de detalhe (luz, ar, persiana, mídia, ventilador...)
```

## Páginas de botões

| Página de botões | Botão sozinho na linha |
| :-: | :-: |
| ![Página de botões](../pics/screens/pt/buttons.png) | ![Botão sozinho na linha](../pics/screens/pt/buttons_wide.png) |

São até 4 páginas (`buttonpage01` a `buttonpage04`), cada uma com uma grade 2×4 de cards (8 botões).
Um botão sozinho na linha (o outro sem entidade) ocupa a linha toda.
Uma página sem nenhum botão configurado no blueprint é pulada.

Cada card mostra o ícone no alto, o estado logo abaixo e, embaixo, duas linhas: o nome da entidade e a área.
As duas linhas podem ser trocadas no blueprint (veja [Button pages](blueprint.md#button-pages)).
Ligado, o card ganha borda ciano e ícone âmbar. Os pontinhos no rodapé indicam a página atual.

- **Tocar** num botão liga ou desliga a entidade. Entidades que não ligam e desligam (ar-condicionado, mídia...)
  abrem a página de detalhe. Com **Buttons - Tap behavior** em *Open details when adjustable*, luzes com brilho,
  persianas com posição e ventiladores com velocidade também abrem o detalhe no toque.
- **Toque longo** abre a página de detalhe da entidade.
- **Deslizar para a esquerda** vai para a próxima página de botões; **para a direita**, para a anterior.
  Na primeira página, deslizar para a direita leva à última página ativa.
- **Puxar de cima para baixo** abre o resumo.

Um deslize nunca aciona o botão em que o dedo começou.

A página principal é a escolhida na entidade **Wake-up page** do painel, no Home Assistant (padrão `buttonpage01`): é para ela que
o painel volta depois do tempo sem uso e ao acordar. Com `climate`, o painel acorda na página do ar e a página principal é a
`buttonpage01`.

## Resumo

| Resumo |
| :-: |
| ![Resumo](../pics/screens/pt/summary.png) |

O resumo (`entitypage01`) mostra no alto o relógio e, no canto superior direito, o botão de engrenagem que abre as
configurações da tela. Embaixo ficam 8 cards em grade 2×4. Nos cards 3 a 8, um card sozinho na linha (o outro sem
entidade) ocupa a linha toda.

| Card | Mostra | Toque |
| :-: | :- | :- |
| 1 | Temperatura interna ("Interna") | Abre a entidade climática principal, se houver |
| 2 | Tempo agora: ícone, condição e temperatura externa | Abre a previsão do tempo |
| 3 a 8 | As entidades da seção "Summary (cards 3 to 8)" do blueprint | Abre os detalhes da entidade ou roda uma ação sua |

**Card 1.** Usa a entidade de "Summary, card 1 - Indoor temperature" (um sensor ou um `climate`). Sem ela,
sem valor ou sem conexão com o Home Assistant, mostra o sensor de temperatura do próprio painel.

**Card 2.** A condição vem da entidade de tempo ("Weather entity from HA") e aparece no idioma do painel
(Ensolarado, Nublado, Chuva...). A temperatura vem de "Summary, card 2 - Outdoor temperature" ou,
sem ela, da própria entidade de tempo.

**Cards 3 a 8.** Mostram ícone, valor e nome de cada entidade. Um valor longo usa letras menores para caber no card. Cada card pode ter **destaque**:

- **Ativo** (borda ciano): a entidade está ligada, aberta, tocando, em uso ou com valor maior que zero.
- **Alerta** (borda e valor âmbar `#FFB020`): nas mesmas condições, para cards marcados como alerta
  (por exemplo uma janela aberta ou um sensor de vazamento).

O painel acompanha essas entidades sozinho, sem depender da automação.
Veja [Blueprint](blueprint.md#summary-cards-3-to-8) para configurar.

Gestos no resumo:

- **Empurrar para cima** volta para a página de onde você veio.
- **Deslizar para os lados** volta para a página principal.

## Previsão do tempo

| Previsão |
| :-: |
| ![Previsão](../pics/screens/pt/weather.png) |

São 5 páginas (`weather01` a `weather05`), uma por dia, a partir da entidade de tempo do blueprint.
O **X** e **empurrar para cima** voltam ao resumo. Seguem as cores do painel (fundo e textos), mas mantêm a
disposição original.

## Páginas de detalhe

Abrem pelo toque longo num botão, pelo toque num card do resumo ou pela ação `entity_details_show`.
Há páginas para luz, ar-condicionado e termostato, persiana, ventilador, mídia, aspirador, aquecedor de água,
alarme, temporizador, seleção (`select`/`input_select`), botão e interruptor.
Todas seguem o painel Guition: cabeçalho com ícone, nome e **X**, e os controles em cards.

- **Cores:** fundo preto `#000000`, texto principal `#E6ECF5`, secundário `#B8C4D8`, navegação (X) `#8E9BB3`.
- **Cards:** `#16233D` com borda `#2A3A5C`; ligado ou escolhido, `#1B2D4D` com borda ciano `#3BC9F5` e, na maioria das
  páginas, o ícone âmbar `#FFC94D`.
- **Barras (sliders):** trilho `#2A3A5C` e preenchimento creme `#F5E6C8`.
- **Listas e teclado:** seleção, confirmação e teclado numérico usam as mesmas cores.

### Luz

| Com cor | Sem cor |
| :-: | :-: |
| ![Com cor](../pics/screens/pt/light_color.png) | ![Sem cor](../pics/screens/pt/light_white.png) |

Como o detalhe da luz do painel Guition, tudo fica numa tela só, conforme o que a luz tem:

- **Cabeçalho:** ícone e nome da luz, o botão de liga/desliga (âmbar quando ligada) e o X. Com efeitos, o botão
  dos efeitos fica no lugar do ícone e o efeito atual aparece no card da cor.
- **Cor:** um slider vertical de cor no lugar da roda de cores do Guition, que não cabe na tela estreita do
  NSPanel. Escolhe o tom com a saturação toda; o título "Cor" fica na cor escolhida. Para voltar ao branco, use
  as temperaturas abaixo.
- **Brilho:** slider vertical (de 1% a 100%), à direita do card da cor; numa luz sem cor, no centro. Com a luz
  desligada, o valor mostra "--".
- **Temperaturas predefinidas:** no rodapé, 6 bolinhas (2200, 2700, 3000, 4000, 5000 e 6500 K, dentro da faixa
  da luz). A mais próxima da temperatura atual (até 250 K) fica com a borda ciano. Numa luz com modo branco e sem
  temperatura, o rodapé tem só o botão de branco.
- **Só liga/desliga:** um botão grande de liga/desliga no centro.

### Persiana

| Abertura | Com inclinação |
| :-: | :-: |
| ![Abertura](../pics/screens/pt/cover.png) | ![Com inclinação](../pics/screens/pt/cover_tilt.png) |

Como a página da persiana do Guition:

- **Cabeçalho:** ícone e nome; embaixo do nome, a bateria (quando a persiana tem).
- **Abrir, Parar e Fechar:** três botões à esquerda.
- **Abertura:** card à direita com o valor e o slider vertical (0% fechada, 100% aberta).
- **Posições predefinidas:** no rodapé, 0%, 25%, 50%, 75% e 100%; a igual à abertura atual fica com a borda
  ciano.
- **Com inclinação:** os cards da abertura e da inclinação lado a lado, e Abrir, Parar e Fechar no rodapé
  (sem as posições predefinidas).

### Ar-condicionado e termostato

| Alvo único | Faixa (aquecer e resfriar) |
| :-: | :-: |
| ![Alvo único](../pics/screens/pt/climate.png) | ![Faixa (aquecer e resfriar)](../pics/screens/pt/climate_range.png) |

Como a página do ar do Guition, adaptada à tela em pé:

- **Cabeçalho:** ícone do modo, nome e, embaixo, a temperatura ambiente.
- **Temperatura:** card com **−**, a temperatura alvo grande e **+**. Com faixa (aquecer e resfriar), as duas
  temperaturas uma sobre a outra: toque na que quer ajustar (fica destacada) e use o − e o +. Embaixo, os valores
  extras do blueprint (umidade, por exemplo).
- **Modos:** uma fileira de cards só com o ícone; o modo atual fica com a borda ciano e o ícone na cor do modo. Só
  aparecem os modos que o aparelho tem (e que estão em "Climate page - Modes shown", no blueprint), e os cards ocupam a
  largura toda, sem buracos. A fileira de baixo (predefinição, ventilação, oscilação e os 2 botões do blueprint) faz o
  mesmo: só os botões que o aparelho tem, na largura toda.
  Quando cabem, as predefinições (eco, conforto...) entram na mesma fileira, à direita.
- **Extras:** predefinição e ventilação (abrem a lista para escolher), oscilação e os 2 botões configuráveis do
  blueprint, quando configurados. Com só dois modos de oscilação (parado e vertical, por exemplo), o toque alterna entre
  eles; com mais, abre a lista. A oscilação ligada fica com a borda ciano.

### Aquecedor de água e umidificador

Usam a página do ar, com um alvo só (temperatura ou umidade) e o valor atual embaixo do nome. Os modos ficam na fileira
de cards e o liga/desliga embaixo dela.

### Ventilador

| Ventilador |
| :-: |
| ![Ventilador](../pics/screens/pt/fan.png) |

- **À esquerda:** ligar/desligar, oscilação e modo (o toque abre a lista). Só aparecem os que o ventilador tem.
- **Velocidade:** card à direita com o slider vertical e, no rodapé, 0%, 25%, 50%, 75% e 100%. O ventilador ajusta para
  a velocidade mais próxima que ele tem.
- **Até 3 velocidades, ou só modos (até 5):** uma coluna de botões no lugar do slider.

### Mídia

| Mídia |
| :-: |
| ![Mídia](../pics/screens/pt/media.png) |

Como a página de mídia do Guition:

- **Cabeçalho:** ícone, nome, estado (Tocando, Pausado...) e o liga/desliga.
- **Música:** título, artista, progresso e os botões anterior, tocar/pausar, próxima e parar. O que não está disponível
  fica apagado e sem toque.
- **Volume:** mudo, slider e os botões de diminuir e aumentar. Nos aparelhos que só aumentam e diminuem (a maioria das
  TVs), ficam só os dois botões.

### Aspirador e cortador de grama

| Aspirador |
| :-: |
| ![Aspirador](../pics/screens/pt/vacuum.png) |

Estado e desenho num card grande, bateria embaixo do nome e os botões Iniciar/Pausar, Parar e Base (escondido quando ele já
está na base).

### Temporizador

| Temporizador |
| :-: |
| ![Temporizador](../pics/screens/pt/timer.png) |

Contagem e duração num card grande; embaixo, Iniciar/Pausar/Retomar e, com ele em andamento ou pausado, Cancelar e
Concluir.

### Alarme

| Alarme |
| :-: |
| ![Alarme](../pics/screens/pt/alarm.png) |

O estado num card no alto e os modos em duas fileiras de cards; o atual tem a borda ciano. Só aparecem os modos que o
alarme tem. Se ele pede código numérico, o toque abre o teclado.

### Interruptor e botão

| Interruptor |
| :-: |
| ![Interruptor](../pics/screens/pt/switch.png) |

Um card alto no centro, com o ícone e o estado. Tocar no card liga e desliga, ou aciona o botão.

## Botões físicos

Os dois botões abaixo da tela controlam os relés ou as entidades escolhidas no blueprint.
A barra colorida acima de cada botão indica o estado, e o rótulo (texto ou ícone) aparece nas páginas marcadas em
"Hardware Buttons - Labels Pages". Para o texto acompanhar a cor da barra, ligue
"Hardware Buttons - Labels follow the bar color".

## Outras páginas

| Protetor de tela | Configurações |
| :-: | :-: |
| ![Protetor de tela](../pics/screens/pt/screensaver.png) | ![Configurações](../pics/screens/pt/settings.png) |

- **Protetor de tela:** entra depois do tempo sem uso definido nas entidades de brilho do painel e mostra o relógio, a
  data, a temperatura interna (a mesma do card 1 do resumo) e até 4 sensores escolhidos no blueprint, com nome e
  estado. As linhas dos sensores ocupam a largura toda, e o bloco desce um pouco a cada minuto (e volta ao alto
  depois de 9 posições), para não marcar a tela. Sem o Home Assistant, os estados aparecem como `--` e a temperatura passa a ser a do sensor do painel. Um toque acorda. Veja também
  [Screensaver](blueprint.md#screensaver).
- **Configurações** (brilho e tempos): abre pela engrenagem no canto superior direito do resumo; o botão de voltar
  retorna ao resumo. Os mesmos ajustes estão nas entidades do painel no Home Assistant.
- **Partida:** mostrada enquanto o firmware e o blueprint não se conectam. Veja [Problemas na partida](error_initializing.md).
