# Idioma

[English](../localization.md) · **Português**

O NSPanel Essential tem dois idiomas: **inglês** e **português**. O idioma vale para todos os textos da tela: datas, dias
da semana, rótulos das páginas, estados (Ligado, Aberta, Tocando...), condições do tempo e os textos do protetor de tela.

## Escolher o idioma

O idioma é escolhido no blueprint: **Language**, na seção Localization (veja [Blueprint](blueprint.md#localization)).
O padrão, **Home Assistant language**, usa o português quando o Home Assistant está em português e o inglês nos outros casos.
Ele depende da integração NSPanel Essential, que grava o idioma do Home Assistant no blueprint que instala (um blueprint
importado fica em inglês); depois de trocar o idioma do Home Assistant, reinicie-o. As notificações do blueprint seguem o
mesmo idioma.

- O painel guarda a escolha: depois de um reinício, ou sem o Home Assistant, a tela continua no mesmo idioma.
- Trocar o idioma redesenha os textos e leva o painel de volta à página principal.
- Antes da primeira conexão com o blueprint, o painel fica em inglês.

Não é preciso instalar o firmware de novo para trocar.

> [!NOTE]
> Os nomes das opções do blueprint ficam sempre em inglês, porque o Home Assistant não traduz blueprints. Os nomes das
> entidades e das áreas vêm do Home Assistant como foram cadastrados.

> [!NOTE]
> Quem vem do NSPanel Easy: a substitution `language` não existe mais e pode ser apagada do YAML. Os outros idiomas do
> projeto original saíram, porque a interface nova só tem textos em inglês e em português.

## Unidade de temperatura

A unidade é definida em dois lugares, que precisam bater:

- **Blueprint:** a opção **Temperature Unit**, em Localization. Vale para os valores que o blueprint manda ao painel.
- **ESPHome:** a substitution `temp_units`. Vale para o que o painel mostra sozinho, inclusive sem o Home Assistant
  (como o card 1 do resumo com o sensor do painel).

```yaml
substitutions:
  temp_units: "°F"
```

Definir só um dos dois deixa o painel com as unidades misturadas.
