# Problemas na partida

[English](../error_initializing.md) · **Português**

Na partida, o firmware precisa se conectar à tela Nextion e ao Home Assistant, que manda as configurações do blueprint.
Se tudo der certo, a tela mostra o nome do projeto por alguns segundos e depois a página principal.
Até o Home Assistant conectar, os valores que vêm dele ficam vazios ou apagados, e aparecem à medida que chegam.

A **página de partida** só fica na tela quando o firmware não se conecta à tela em uns 20 segundos, ou enquanto a tela tem um `.tft`
antigo que precisa ser gravado antes. Muitas vezes reiniciar resolve; se ela continuar aparecendo, este guia ajuda.

A mesma página é a página de estado do painel: segure o fundo da página de configurações por 2 segundos, ou mande o comando
`page boot` (veja [Abrir uma página](howto.md#abrir-uma-página)), para abrir quando quiser. Ela fica aberta, com brilho total, até ser
fechada no X (que aparece com o firmware conectado), e continua aberta entre reinícios até ser fechada.

## O que a página mostra

Uma lista de verificação, atualizada a cada segundo: verde quando está tudo bem, laranja quando precisa de atenção ou ainda está em andamento,
vermelho quando falta.

<!-- markdownlint-disable MD013 -->
| Linha | Mostra | Atenção quando |
| :-- | :-- | :-- |
| **Display** | Versão do `.tft` e velocidade da serial. | O firmware conectou mas a tela não confirmou (laranja). |
| **ESPHome** | Versão do firmware e do ESPHome que o compilou. | O firmware não conectou à tela (vermelho), ou o `.tft` tem outra versão (laranja). |
| **Wi-Fi** | IP e sinal. | Sem Wi-Fi (vermelho) ou sinal abaixo de -75 dBm (laranja). |
| **HA** | Se o painel está conectado ao Home Assistant, e há quanto tempo. | Sem conexão (vermelho). |
| **Blueprint** | Versão do blueprint e estado das configurações: `complete`, `receiving`, `waiting` ou `gave up`. | Incompleto (laranja), sem resposta ou desistiu (vermelho): toque para tentar de novo. |
| **Bindings** | Número de [assinaturas](api_subscribe.md). | Nenhuma ainda, ou não conferidas (laranja), ou não gravadas (vermelho). |
| **Icons** | Os [nomes de ícones](api_subscribe.md#api_subscribe_icon_names) recebidos. | Ainda chegando (laranja), ou o painel desistiu (vermelho): toque para tentar de novo. |
<!-- markdownlint-enable MD013 -->

Abaixo, detalhes da tela: modelo (`Model`, 2 = NSPanel US), IDs das páginas principal, de acordar e de volta (`Pages`), brilhos
(`Brightness`) e número de páginas de botões e de entidades em uso. Inclua uma foto desta página ao pedir ajuda.

## O firmware não se conecta à tela

A versão do ESPHome não aparece na página.

- **Firmware antigo ou ausente:** instale o firmware de novo.
- **Velocidade da serial diferente:** o padrão é 921600 bps. O painel procura sozinho as outras velocidades se a tela não responder
  (veja [UART da tela](hw_uart.md)). Se não resolver, grave o `.tft` de novo (veja [Problemas na gravação do TFT](tft_upload.md)).

## O blueprint não é detectado

A versão do ESPHome aparece, mas a do blueprint não, ou a linha **Blueprint** fica vermelha. Às vezes aparecem entidades duplicadas na
página do dispositivo, com IDs terminados em `_2`, `_3`.

O painel pede as configurações ao blueprint na partida, quando a tela reinicia e quando a automação é salva ou recarregada. Se não chegarem
completas, pede de novo algumas vezes; quando desiste, segue com o que tem e o log mostra `Blueprint settings incomplete after 5 requests`.

<!-- markdownlint-disable MD013 -->
| Causa provável | O que fazer |
| :-- | :-- |
| Blueprint antigo ou não instalado. | [Instale a integração](install.md#5-instalar-a-integração-e-criar-a-automação) ou [atualize](howto.md#atualizar-o-blueprint) o blueprint. |
| Nenhuma automação criada com o blueprint. | Crie a automação em **Configurações** > **Automações e cenas** > **Blueprints** > **NSPanel Essential Configuration**. |
| O painel não está escolhido na automação. | Abra a automação e confira o campo **NSPanel device**. |
| O painel não aparece em **NSPanel device**. | O painel precisa estar com o firmware do NSPanel Essential (ou do NSPanel Easy) e integrado ao Home Assistant. |
| Falta permissão para ações. | Na integração ESPHome, **Configurar** no painel e ative **Permitir que o dispositivo execute ações do Home Assistant**. |
| Conexão com problemas (IDs com `_2`, ações não registradas). | Em **Configurações** > **Dispositivos e serviços** > **ESPHome**, remova o painel e adicione de novo. |
<!-- markdownlint-enable MD013 -->

Se nada resolver, veja [Relatar um problema](howto.md#relatar-um-problema).
