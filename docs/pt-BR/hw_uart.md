# UART da tela

[English](../hw_uart.md) · **Português**

Este pacote configura a serial entre o ESP32 e a tela Nextion. Faz parte do firmware básico e já vem no `nspanel_esphome.yaml`.
Ele também faz a **procura da velocidade na partida**, que recupera telas operando numa velocidade inesperada
(depois de um `.tft` antigo ou da Sonoff, ou de uma gravação interrompida).

> [!NOTE]
> Quase ninguém precisa mudar nada aqui.

## Opções

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| :- | :-: | :- |
| `BAUD_RATE` | `921600` | Velocidade entre o ESP32 e a tela. O `.tft` do projeto é compilado com 921600; mudar exige um `.tft` compilado com a mesma velocidade. |
| `BAUD_RATE_TIMEOUT` | `11s` | Espera por resposta em `BAUD_RATE` (depois da partida ou de religar a tela) antes de procurar outra velocidade. |
| `BAUD_RATE_DELAY_AFTER_POWER_ON` | `2s` | Espera entre ligar a tela e o primeiro teste. |
| `BAUD_RATE_PROBE_MS` | `1500` | Tempo de teste de cada velocidade. |
| `uart_debug` | `false` | Registra no log o tráfego da serial. |
<!-- markdownlint-enable MD013 -->

## Procura da velocidade

A procura começa quando a tela não responde em `BAUD_RATE` logo depois da partida, quando um ciclo do watchdog acha a tela
sem responder depois de religar, ou quando uma gravação de `.tft` começa com a tela sem responder (sem achar, a gravação é abortada).

A ordem é: `BAUD_RATE`, `921600`, `115200`, `9600` e depois `230400`, `57600`, `38400`, `256000`, `512000`, `250000`, `19200`,
`31250`, `4800`, `2400`, parando na primeira que responde.

- **Achou:** a serial passa a usar essa velocidade. Se não for `BAUD_RATE`, o painel fica em modo de reserva nesta sessão e
  uma gravação do `.tft` acerta a velocidade a partir da próxima partida.
- **Não achou:** o painel desliga e liga a tela e tenta de novo, indefinidamente.

Com os padrões, a procura leva cerca de 1,5 s no melhor caso e uns 20 s numa varredura completa.

## Diagnóstico

A velocidade atual aparece na página de partida, ao lado da versão do `.tft`. No log, a seção `UART` mostra a velocidade
ativa e a compilada; `Mode: FALLBACK (detected via scan)` indica que a tela respondeu em outra velocidade e precisa de uma
gravação do `.tft`. A procura registra `Baud scan: found active rate ... bps` quando acha a tela.

O addon de [gravação do TFT](addon_upload_tft.md#opções) pode criar o botão **Scan baud rate**, que faz a mesma procura na hora.
Problemas: [Problemas na gravação do TFT](tft_upload.md).
