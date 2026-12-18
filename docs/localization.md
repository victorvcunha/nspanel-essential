# Idioma

O NSPanel Essential mostra datas, dias da semana e os textos do firmware no idioma escolhido.
O idioma é definido na compilação, no YAML do ESPHome: só os textos dele vão para o painel, o que poupa memória e
mantém os textos certos mesmo sem o Home Assistant.

## Escolher o idioma

```yaml
substitutions:
  language: pt
```

O padrão é `en` (inglês), usado também quando o código não existe. Depois de mudar, instale o firmware de novo.

> [!NOTE]
> O resumo foi feito em português: o rótulo "Interna" do card 1 e as condições do tempo do card 2
> (Ensolarado, Nublado, Chuva...) aparecem em português seja qual for o idioma.
> Os nomes das opções do blueprint estão em inglês, menos as do resumo.

### Idiomas disponíveis

| Código | Idioma |
| :--- | :------- |
| `af` | Africâner |
| `ar` | Árabe |
| `bg` | Búlgaro |
| `bn` | Bengali |
| `bs` | Bósnio |
| `ca` | Catalão |
| `cs` | Tcheco |
| `cy` | Galês |
| `da` | Dinamarquês |
| `de` | Alemão |
| `el` | Grego |
| `en` | Inglês *(padrão)* |
| `es` | Espanhol |
| `et` | Estoniano |
| `eu` | Basco |
| `fa` | Persa (farsi) |
| `fi` | Finlandês |
| `fr` | Francês |
| `gl` | Galego |
| `he` | Hebraico |
| `hi` | Híndi |
| `hr` | Croata |
| `hu` | Húngaro |
| `id` | Indonésio |
| `is` | Islandês |
| `it` | Italiano |
| `ja` | Japonês |
| `jv` | Javanês |
| `ko` | Coreano |
| `lt` | Lituano |
| `lv` | Letão |
| `mk` | Macedônio |
| `ms` | Malaio |
| `nb` | Norueguês (bokmål) |
| `nl` | Holandês |
| `pa` | Punjabi (gurmukhi) |
| `pl` | Polonês |
| `pt` | Português |
| `ro` | Romeno |
| `ru` | Russo |
| `sk` | Eslovaco |
| `sl` | Esloveno |
| `sq` | Albanês |
| `sr` | Sérvio |
| `sv` | Sueco |
| `sw` | Suaíli |
| `ta` | Tâmil |
| `th` | Tailandês |
| `tr` | Turco |
| `uk` | Ucraniano |
| `ur` | Urdu |
| `vi` | Vietnamita |
| `zh-cn` | Chinês (simplificado) |
| `zh-tw` | Chinês (tradicional) |

> [!NOTE]
> Idiomas com escrita não latina (árabe, bengali, chinês, cirílico, devanágari, grego, gurmukhi, hebraico, japonês,
> coreano, persa, tâmil, tailandês, urdu) precisam de uma fonte do `.tft` com esses caracteres.
> Se aparecerem quadrados ou interrogações, a fonte não tem os caracteres.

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
