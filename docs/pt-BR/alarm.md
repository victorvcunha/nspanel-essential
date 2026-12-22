# Alarme

[English](../alarm.md) · **Português**

O painel controla uma entidade `alarm_control_panel` do Home Assistant: arma nos modos padrão (Em casa, Ausente, Noite,
Férias ou Desvio personalizado) e desarma.

Funciona com alarmes sem código ou com código numérico. Com código de texto, o painel mostra a página, mas os comandos vão
sem o código e o alarme recusa.

> [!IMPORTANT]
> Quem controla um alarme deve ligar a [criptografia da API](customization.md#criptografia-da-api), para ninguém na rede
> poder ler e repetir os comandos.

## Configuração

1. Na integração ESPHome do Home Assistant, clique em **Configurar** no painel e ative
   **Permitir que o dispositivo execute ações do Home Assistant**. Os comandos do alarme saem direto do painel,
   sem passar pelo blueprint.
   ![Permitir ações do Home Assistant](../pics/Allow_the_device_to_perform_Home_Assistant_actions.png)
2. No blueprint, escolha a entidade do alarme num botão de uma página de botões (ou num card do resumo).

O toque no botão abre a página do alarme, onde cada modo é um toque. O ícone do botão muda com o estado:

<!-- markdownlint-disable MD013 -->
| Estado | Cor | Ícone | Significado |
| -- | -- | -- | -- |
| `disarmed` | Branco | ![shield-off-outline](../pics/alarm-shield-off-outline.svg) `mdi:shield-off-outline` | Desarmado. |
| `armed_home` | Verde | ![shield-home-outline](../pics/alarm-shield-home-outline.svg) `mdi:shield-home-outline` | Armado em casa. |
| `armed_away` | Verde | ![shield-lock-outline](../pics/alarm-shield-lock-outline.svg) `mdi:shield-lock-outline` | Armado ausente. |
| `armed_night` | Verde | ![shield-moon-outline](../pics/alarm-shield-moon-outline.svg) `mdi:shield-moon-outline` | Armado noite. |
| `armed_vacation` | Verde | ![shield-airplane-outline](../pics/alarm-shield-airplane-outline.svg) `mdi:shield-airplane-outline` | Armado férias. |
| `armed_custom_bypass` | Verde | ![shield-half-full](../pics/alarm-shield-half-full.svg) `mdi:shield-half-full` | Armado com desvio personalizado. |
| `pending`, `arming` | Âmbar | ![shield-outline](../pics/alarm-shield-outline.svg) `mdi:shield-outline` | Contagem antes de disparar ou de armar. |
| `disarming` | Âmbar | ![shield-off-outline](../pics/alarm-shield-off-outline-amber.svg) `mdi:shield-off-outline` | Contagem para desarmar. |
| `triggered` | Vermelho | ![shield-alert-outline](../pics/alarm-shield-alert-outline.svg) `mdi:shield-alert-outline` | Disparado. |
| `unknown`/`unavailable` | Branco | ![shield-alert-outline](../pics/alarm-shield-alert-outline-white.svg) `mdi:shield-alert-outline` | Estado desconhecido. |
<!-- markdownlint-enable MD013 -->

Os estados disponíveis dependem da integração do alarme no Home Assistant.

A substitution `require_disarm_before_rearm: true` obriga a desarmar antes de armar em outro modo.
A página também pode ser aberta pela ação [`page_alarm`](api.md#página-do-alarme-page_alarm).
