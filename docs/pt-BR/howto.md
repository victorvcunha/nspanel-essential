# Como fazer

[English](../howto.md) · **Português**

Receitas para o dia a dia com o NSPanel Essential.

- [Atualizar o NSPanel Essential](#atualizar-o-nspanel-essential)
- [Usar outra versão](#usar-outra-versão)
- [Abrir uma página](#abrir-uma-página)
- [Acordar o painel](#acordar-o-painel)
- [Tocar um som (RTTTL)](#tocar-um-som-rtttl)
- [Iniciar automações por um botão](#iniciar-automações-por-um-botão)
- [Termostato do Home Assistant com os relés](#termostato-do-home-assistant-com-os-relés)
- [Trocar a senha do Wi-Fi](#trocar-a-senha-do-wi-fi)
- [Tirar os eventos do painel do recorder](#tirar-os-eventos-do-painel-do-recorder)
- [Relatar um problema](#relatar-um-problema)

Nos exemplos, `<painel>` é o nome do dispositivo no ESPHome (por exemplo `nspanel_sala`).

## Atualizar o NSPanel Essential

São três passos, sempre nesta ordem:

1. [Atualizar o firmware](#atualizar-o-firmware).
2. [Atualizar o TFT](#atualizar-o-tft) (normalmente automático).
3. [Atualizar o blueprint](#atualizar-o-blueprint).

Com `ref: latest` no YAML (o padrão), cada passo instala a última release. Não é preciso mudar o YAML.

> [!TIP]
> Se o blueprint for atualizado antes, nada quebra: ele pausa o painel e cria uma notificação até o firmware ser
> atualizado. A notificação some sozinha quando tudo está na mesma versão.

### Atualizar o firmware

1. No ESPHome Device Builder, abra o menu de três pontos do painel e escolha **Clean Build Files**,
   para o pacote novo ser baixado.
   ![Clean Build Files](../pics/esphome_dashboard_clean_build_files.png)
2. Clique em **Install** > **Wirelessly**.

O firmware é compilado e instalado; o painel reinicia no fim.

### Atualizar o TFT

Normalmente não há nada a fazer: cerca de um minuto depois de reiniciar com o firmware novo, o painel percebe que a
tela precisa de outro `.tft` e grava sozinho (de 10 a 20 minutos). Não desligue o painel durante a gravação.

Se não começar (por exemplo com `upload_tft_automatically: false`), vá à página do dispositivo no Home Assistant
e aperte **Update TFT display**.

### Atualizar o blueprint

Com a integração, o HACS mostra a versão nova: atualize o **NSPanel Essential** no HACS e reinicie o Home Assistant.
Depois do reinício, a integração instala o blueprint novo, recarrega as automações e mostra uma notificação.

Sem a integração:

1. Em **Configurações** > **Automações e cenas** > **Blueprints**, encontre **NSPanel Essential Configuration**.
2. No menu de três pontos, escolha **Reimportar blueprint** e confirme.
   ![Reimportar blueprint](../pics/ha_blueprint_dashboard_reimport.png)

As configurações são mantidas. Vale abrir a automação para ver se apareceram opções novas.

## Usar outra versão

As versões publicadas estão nas [releases](https://github.com/victorvcunha/nspanel-essential/releases).
Cada release tem a tag `v<versão>`; a tag `latest` sempre aponta para a última.

> [!IMPORTANT]
> Firmware, TFT e blueprint precisam estar na mesma versão.

- **Firmware:** no YAML, troque `ref: latest` pela tag, por exemplo `ref: v2026.12.1`, rode **Clean Build Files** e instale.
  `ref: main` pega o código mais recente, ainda sem release (por sua conta e risco).
- **TFT:** acompanha a versão do firmware sozinho: o firmware baixa o `.tft` da mesma tag.
  Se não gravar sozinho, aperte **Update TFT display**.
- **Blueprint:** com a integração, no HACS, abra o **NSPanel Essential**, escolha **Baixar novamente** no menu de três
  pontos, escolha a versão e reinicie o Home Assistant. Sem ela, edite o arquivo `/config/blueprints/automation/victorvcunha/nspanel_essential_blueprint.yaml` e cole o
  conteúdo do `nspanel_essential_blueprint.yaml` da tag desejada (no GitHub, abra o arquivo na tag e use **Copy raw file**).
  Depois, em **Ferramentas de desenvolvedor** > **YAML**, recarregue as automações.

## Abrir uma página

Para abrir uma página a partir de uma automação, mande o comando `page` da Nextion pela ação `component_text_list`:

```yaml
action: esphome.<painel>_component_text_list
data:
  page: mem
  id: command
  txt_list:
    - page buttonpage02
```

Páginas que abrem assim: `buttonpage01` a `buttonpage04`, `entitypage01` (resumo), `weather01` a `weather05`,
`settings` e `screensaver`.

Para a página de detalhe de uma entidade, use `entity_details_show`:

```yaml
action: esphome.<painel>_entity_details_show
data:
  entity: climate.sala
  back_page: buttonpage01
```

Veja a [API](api.md) para os detalhes de cada ação.

## Acordar o painel

A ação `wake_up` acorda o painel do protetor de tela e, se `reset_timer` for `true`, reinicia a contagem do tempo sem uso.
Com o painel já aceso, a página atual continua.

```yaml
action: esphome.<painel>_wake_up
data:
  reset_timer: true
```

> [!IMPORTANT]
> A ação `wake_up` não vem registrada. Para ligar, use a substitution `include_action_wake_up: true`.

Para sensores binários do Home Assistant (presença, porta), a opção [Wake-up sensors](blueprint.md#screensaver)
do blueprint faz isso sem automação e ainda mantém o painel aceso enquanto o sensor estiver `On`.

## Tocar um som (RTTTL)

A ação `rtttl_play` toca uma melodia no formato RTTTL no buzzer do painel. O texto precisa começar com o nome e dois-pontos:

```yaml
action: esphome.<painel>_rtttl_play
data:
  tone: "dois curtos:d=4,o=5,b=100:16e6,16e6"
```

Mais exemplos: <https://esphome.io/components/rtttl/#common-beeps>.

## Iniciar automações por um botão

Crie um ajudante **Alternar** (`input_boolean`) em **Configurações** > **Dispositivos e serviços** > **Ajudantes**,
use-o como gatilho da automação e escolha esse ajudante num botão do painel.
Outra opção é a **Custom action** do botão no blueprint.

## Termostato do Home Assistant com os relés

Para controlar um aquecedor com os relés, use um termostato do próprio Home Assistant, como o
[Generic Thermostat](https://www.home-assistant.io/integrations/generic_thermostat/) com o relé do painel como `heater`
e o sensor do painel como `target_sensor`, e escolher esse `climate` em **Main climate Entity** no blueprint.

## Trocar a senha do Wi-Fi

Com a [criptografia do OTA](customization.md#criptografia-do-ota) (`ota_encryption: true`) ou um `ota_password` próprio,
trocar o Wi-Fi não afeta o OTA:

1. Mude `wifi_ssid` e `wifi_password` (ou os segredos) e instale no painel, **ainda com a rede antiga funcionando**.
2. Depois mude a rede no roteador.

Se o seu `ota_password` for `${wifi_password}`, a senha do OTA muda junto. Nesse caso, antes, instale uma vez com este
trecho na área de personalização, que faz o painel aceitar a senha nova no próximo OTA, e depois apague o trecho:

```yaml
esphome:
  on_boot:
    - priority: 600
      then:
        - lambda: |-
            id(ota_std).set_auth_password("A nova senha do Wi-Fi");
```

Se o painel perder o Wi-Fi, só resta gravar pelo cabo (veja [Instalação](install.md#2-primeira-gravação-pelo-cabo)).

## Tirar os eventos do painel do recorder

O painel e o blueprint trocam muitos eventos (`esphome.nspanel_essential` e `nspanel_essential_page_refresh_request`),
e o recorder do Home Assistant guarda todos. Para deixá-los fora do banco de dados, ponha no `configuration.yaml`
e reinicie o Home Assistant:

```yaml
recorder:
  exclude:
    event_types:
      - esphome.nspanel_essential
      - nspanel_essential_page_refresh_request
```

Se já existir uma seção `recorder:`, acrescente só as linhas do `exclude`. Os painéis continuam funcionando igual;
os eventos só deixam de ser gravados e de aparecer no diário de bordo.

## Relatar um problema

Abra uma [issue](https://github.com/victorvcunha/nspanel-essential/issues) com:

- O que aparece na tela (uma foto ajuda) e o que você esperava.
- As versões do firmware, do TFT e do blueprint (na página do dispositivo: **Version - Firmware**, **Version - TFT**,
  **Version - Blueprint**) e do ESPHome e do Home Assistant.
- O log do ESPHome desde a partida do painel.
- O YAML da automação (**⋮** > **Editar em YAML**) e, se o problema for no blueprint, o rastreamento (**Rastreamentos**)
  logo depois de repetir o problema.
