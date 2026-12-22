# Problemas na gravação do TFT

[English](../tft_upload.md) · **Português**

Problemas comuns na gravação do `.tft` e o que fazer. A maioria não é deste projeto, e sim das telas Nextion e do ESPHome.

> [!IMPORTANT]
> Se o painel já teve o "nspanel-lovelace-ui" (joBr99) ou outro firmware que usa o *Active Reparse Mode* da Nextion, a primeira
> gravação pode precisar de várias tentativas. Depois da primeira gravação bem-sucedida, o modo fica desligado.

## "System data ERROR!" na tela

![System data ERROR](../pics/us_system_data_error_upside_down.jpg)

Calma: aparece (às vezes de cabeça para baixo) quando uma gravação ficou incompleta. A tela está sem um `.tft` válido;
uma gravação bem-sucedida resolve.

## "Model does not match" na tela

![Model does not match](../pics/model_does_not_match.jpg)

Normalmente um reinício volta o `.tft` anterior. Costuma vir de um arquivo corrompido ou de problema no servidor; veja
[Servir pelo Home Assistant](#servir-pelo-home-assistant), [HTTP em vez de HTTPS](#http-em-vez-de-https) e
[Conferir o tamanho do arquivo](#conferir-o-tamanho-do-arquivo).

> [!TIP]
> Com a gravação em andamento, o painel pode não responder ao reinício pelo Home Assistant. Desligue o disjuntor do painel, ou aperte com
> um alfinete o botão de reinício no furinho atrás do aparelho.

## Com IP fixo, configure um DNS

Sem DNS o painel não acha o GitHub. Veja [Rede](network.md#gateway-e-dns), ou sirva o `.tft` localmente pelo IP.

## Os controles de gravação não aparecem

Se **Update TFT display** não aparece na página do dispositivo e não dá para ativar a entidade, remova o painel da integração ESPHome,
reinicie o Home Assistant e adicione o painel de novo.

## Espere antes de gravar

Logo depois da partida a tela pode ainda não ter conectado ao firmware. Espere até 2 minutos. A versão do ESPHome na
[página de partida](error_initializing.md) indica que a conexão foi feita.

## Servir pelo Home Assistant

Se o painel não alcança `raw.githubusercontent.com`, sirva o `.tft` pelo Home Assistant e aponte `nextion_update_base_url` para a pasta.
Veja [Servir o `.tft` pelo Home Assistant](addon_upload_tft.md#servir-o-tft-pelo-home-assistant).
Use `nextion_update_url` só para um `.tft` próprio; ele tem prioridade sobre `nextion_update_base_url`.

## HTTP em vez de HTTPS

HTTPS às vezes falha no ESP. Use HTTP no servidor local e na URL.

## Use o IP em vez do nome

Troque `http://homeassistant.local:8123/local/nspanel` por `http://192.168.0.100:8123/local/nspanel`.

## Tire as personalizações

Personalizações pesadas podem deixar pouca memória para a gravação. Tire-as temporariamente. O Bluetooth não precisa sair: o addon para o
Bluetooth antes de gravar.

## Aumente os tempos limite

Se a gravação começa e para no meio (rede lenta ou Home Assistant ocupado), aumente os tempos:

```yaml
substitutions:
  tft_upload_http_timeout: 30s
  tft_upload_watchdog_timeout: 45s
```

Mantenha o do watchdog maior que o do HTTP.

## Conferir o tamanho do arquivo

Baixe o arquivo no computador pela mesma URL que o painel usa e compare o tamanho com o da
[release](https://github.com/victorvcunha/nspanel-essential/releases) (cerca de 13,5 MB).

## Desligue e ligue

Desligue o disjuntor do painel, espere 30 segundos e ligue de novo.

## Grave o firmware de novo

Comente as personalizações e os addons, deixando só o `nspanel_esphome.yaml`, instale, tente a gravação e depois volte com os addons.
Confira também se o firmware usa o `esp-idf` (o padrão); o `arduino` não é suportado.

## Outro servidor HTTP

Se o servidor estiver sobrecarregado, tente outro no computador (NGINX, Apache, ou `python -m http.server` numa pasta com o arquivo).

Se nada resolver, veja [Relatar um problema](howto.md#relatar-um-problema).
