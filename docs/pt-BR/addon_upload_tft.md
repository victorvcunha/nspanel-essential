# Addon: gravação do TFT

[English](../addon_upload_tft.md) · **Português**

A tela Nextion tem controlador, memória e firmware próprios. A interface (páginas, imagens, fontes) é compilada num
arquivo `.tft` que precisa ser gravado na tela. Este addon baixa o `.tft` de um servidor HTTP/HTTPS e grava na tela pela serial,
sozinho depois da partida ou pelo botão **Update TFT display** no Home Assistant.

> [!NOTE]
> O addon já vem no pacote padrão `nspanel_esphome.yaml`. Só é preciso listá-lo à mão quem escolhe os pacotes um a um
> (`esphome/nspanel_esphome_addon_upload_tft.yaml`, depois do core e do standard).

## Como funciona

Na partida, o firmware compara a versão do `.tft` gravado na tela com a sua própria. O `.tft` de cada release tem a mesma
versão do firmware e do blueprint, então qualquer diferença quer dizer que o `.tft` não é o deste firmware.

O endereço do arquivo é decidido assim:

1. Se `nextion_update_url` estiver preenchido, ele é usado como está.
2. Senão, o endereço é `nextion_update_base_url` + `/nspanel_portrait.tft`. O padrão de `nextion_update_base_url` é
   `https://raw.githubusercontent.com/victorvcunha/nspanel-essential/v<versão do firmware>/hmi`, ou seja,
   o `.tft` da mesma release do firmware.

## Opções

<!-- markdownlint-disable MD013 -->
| Substitution | Padrão | O que faz |
| :- | :-: | :- |
| `upload_tft_automatically` | `true` | Grava o `.tft` sozinho quando a versão não bate. Com `false`, só pelo botão **Update TFT display**. |
| `upload_tft_wait_ms_after_setup` | `65432` (~65 s) | Espera depois da partida da tela antes da gravação automática. |
| `tft_upload_http_timeout` | `10s` | Tempo de espera pela resposta do servidor. Aumente em redes lentas. |
| `tft_upload_watchdog_timeout` | `15s` | Tempo que a gravação pode ficar parada antes de ser abortada. Deixe acima do `tft_upload_http_timeout`. |
| `nextion_update_base_url` | release deste repositório | Pasta de onde o `.tft` é baixado (sem `/` no fim). |
| `nextion_update_url` | vazio | Endereço completo de um `.tft`. Tem prioridade sobre tudo. |
| `include_action_upload_tft` | `false` | Registra a ação `upload_tft` na API, para gravar a partir de scripts. |
| `include_button_scan_baud_rate` | `false` | Cria o botão de diagnóstico **Scan baud rate**, que procura a velocidade da tela e grava o `.tft`. |
<!-- markdownlint-enable MD013 -->

> [!WARNING]
> Com `nextion_update_url`, o firmware sempre grava o arquivo desse endereço, seja qual for a versão.
> Manter esse arquivo compatível com o firmware fica por sua conta. Um `.tft` do NSPanel Easy não funciona com o NSPanel Essential.

## Exemplos

### Só gravação manual

```yaml
substitutions:
  upload_tft_automatically: false
```

### Servir o `.tft` pelo Home Assistant

Útil quando o painel não alcança o GitHub, ou para testar um `.tft` próprio.

1. Baixe o `nspanel_portrait.tft` da [release](https://github.com/victorvcunha/nspanel-essential/releases) da mesma versão
   do firmware (ou use o seu `.tft`).
2. Copie para `/config/www/nspanel/` no Home Assistant. Essa pasta é servida em `/local/`.
   Se acabou de criar a pasta `www`, reinicie o Home Assistant uma vez.
3. No YAML do painel, aponte para a pasta ou para o arquivo:

   ```yaml
   substitutions:
     # A pasta: o firmware acrescenta /nspanel_portrait.tft
     nextion_update_base_url: "http://192.168.1.10:8123/local/nspanel"
     # ou o arquivo exato (tem prioridade):
     # nextion_update_url: "http://192.168.1.10:8123/local/nspanel/nspanel_portrait_custom.tft"
   ```

4. Instale o firmware.

Prefira HTTP e o IP do Home Assistant: HTTPS e DNS às vezes atrapalham a gravação.
A cada atualização do firmware, troque antes o arquivo da pasta pelo da versão nova: a versão não faz parte do endereço local.

## Gravação automática

Com `upload_tft_automatically: true`, o painel:

1. Parte e se conecta ao Home Assistant.
2. Lê a versão do `.tft` da tela e compara com a do firmware.
3. Se forem diferentes, espera `upload_tft_wait_ms_after_setup` e começa a gravação.

Um `.tft` mais antigo que o mínimo exigido pelo firmware é sempre regravado. Um `.tft` que só tem versão diferente
(mas atende ao mínimo) é regravado no máximo 3 vezes por versão do firmware, e não mais depois de uma gravação bem-sucedida.
Assim um `.tft` próprio, que nunca bate com a versão, não é regravado a cada partida.
O botão **Update TFT display** sempre grava.

## Gravação manual

1. Em **Configurações** > **Dispositivos e serviços** > **ESPHome**, abra o painel.
2. Em **Configurar**, aperte **Update TFT display**.

A tela mostra a barra de progresso e o painel reinicia no fim. Não desligue durante a gravação.

## Memória

A gravação precisa de bastante memória livre. Com o [proxy Bluetooth](addon_bluetooth_proxy.md), o addon para o Bluetooth
e libera a memória dele antes de gravar (cerca de 3 segundos a mais); o painel reinicia no fim e o Bluetooth volta.
Se não conseguir liberar, o log mostra `Bluetooth memory release failed` e a gravação é tentada mesmo assim.

## Procura da velocidade da serial

Se a tela não responde na velocidade configurada (921600 bps) em alguns minutos depois da partida, o painel testa todas as
velocidades da Nextion até achar a que responde. Isso recupera painéis com gravação interrompida, com o firmware da Sonoff
(9600 ou 115200 bps) ou com a velocidade mudada à mão. Achando, o painel grava o `.tft`, que volta a impor a velocidade padrão.
Não achando, desliga e liga a tela e tenta de novo.
Veja também [UART da tela](hw_uart.md).

## Problemas

Veja [Problemas na gravação do TFT](tft_upload.md).
