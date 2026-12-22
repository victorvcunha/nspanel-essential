# Política de segurança

## Versões com correção

Só a versão mais recente recebe correções de segurança. Mantenha firmware, `.tft` e blueprint atualizados juntos.

## Relatar uma vulnerabilidade

Não relate vulnerabilidades em issues públicas. Use o
[relato privado de vulnerabilidades](https://github.com/victorvcunha/nspanel-essential/security/advisories/new) do GitHub, com:

- a descrição da vulnerabilidade e o impacto;
- o componente afetado (firmware, `.tft` ou blueprint) e a versão;
- os passos para reproduzir.

É um projeto pessoal, mantido no tempo livre: as respostas não têm prazo garantido.

## Escopo

Dentro: a configuração ESPHome e os componentes deste repositório, o `.tft` e o blueprint.

Fora: vulnerabilidades do próprio ESPHome, Home Assistant ou firmware da Nextion (relate ao projeto correspondente, como o
[ESPHome](https://github.com/esphome/esphome/security) ou o [Home Assistant](https://github.com/home-assistant/core/security)), e problemas
causados pela configuração do usuário, como desligar a criptografia da API ou usar uma senha fraca no OTA.
