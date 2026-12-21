#!/usr/bin/env python3
"""Imagens do NSPanel Essential (retrato 320x480) no estilo do painel Guition.

Gera as imagens que substituem slots do .hmi (mesmo ID, via "Replace" no
Nextion Editor) e prévias com textos de exemplo.
"""
import colorsys
import math
import os

import sys

try:
    import cairocffi as cairo
except ImportError:  # no Windows, o pycairo já traz o cairo
    import cairo
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
# Uso: gerar_imagens.py [pasta de saída]  (padrão: ferramentas/saida)
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(AQUI, "saida")
os.makedirs(OUT, exist_ok=True)
W, H = 320, 480

FUNDO = "#0B1426"
CARD = "#16233D"
BORDA = "#2A3A5C"
LIGADO = "#1B2D4D"        # igual ao card "checked" da Guition
BORDA_LIG = "#3BC9F5"     # borda ciano de 2 px
CIANO = "#3BC9F5"

# Posições dos botões em buttonpage01..04 (x, y, 100x100) — iguais ao .hmi
# Grade subida 28 px (cabeçalho mais compacto) para abrir espaço às barras dos botões físicos (y 471)
# Páginas de botões sem título: cards maiores ocupando a tela toda (2 x 4)
BW, BH = 145, 100
# termina em y 434: abaixo ficam o rótulo (y 446) e a barra (y 471) dos botões físicos
BOTOES = [(10 + c * 155, 4 + r * 110) for r in range(4) for c in range(2)]


def geo_botao(x, y):
    """Posição (x, y, w, h) de cada componente do botão, a partir do canto do card."""
    return {
        "pic": (x, y, BW, BH),                     # buttonNNpic e buttonNN (hotspot)
        "icon": (x + (BW - 48) // 2, y + 6, 48, 48),   # ícone centralizado
        "bri": (x + 8, y + 52, BW - 16, 20),            # status logo abaixo do ícone
        "text": (x + 8, y + 70, BW - 16, 26),           # nome embaixo
    }
# Barras dos botões físicos desenhadas pelo firmware (NSPanel US em pé): x, y, w, h
BARRAS = [(16, 471, 120, 3), (183, 471, 120, 3)]

# Novo layout da entitypage01 (resumo): 2 colunas x 4 linhas
TILE_W, TILE_H = 145, 90
# cabeçalho de 62 px com relógio (como na Guition); termina em y 449, acima dos pontinhos e das barras
TILES = [(10 + c * 155, 62 + r * 99) for r in range(4) for c in range(2)]
# botão de configurações no canto superior direito do resumo (como na Guition), alinhado à direita dos cards
CONFIG = (266, 6, 44, 44)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def caixa(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def tela(nome, cards=(), cor=CARD, borda=BORDA, larg_borda=1, tam=(100, 100), r=16, extras=()):
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*rgb(FUNDO))
    ctx.paint()
    for x, y in cards:
        b = larg_borda / 2
        caixa(ctx, x + b, y + b, tam[0] - 2 * b, tam[1] - 2 * b, r)
        ctx.set_source_rgb(*rgb(cor))
        ctx.fill_preserve()
        ctx.set_line_width(larg_borda)
        ctx.set_source_rgb(*rgb(borda))
        ctx.stroke()
    for x, y, w, h in extras:  # botões avulsos, sempre com a borda normal
        caixa(ctx, x + 0.5, y + 0.5, w - 1, h - 1, 12)
        ctx.set_source_rgb(*rgb(CARD))
        ctx.fill_preserve()
        ctx.set_line_width(1)
        ctx.set_source_rgb(*rgb(BORDA))
        ctx.stroke()
    caminho = os.path.join(OUT, nome)
    sup.write_to_png(caminho)
    Image.open(caminho).convert("RGB").save(caminho)   # PNG sem alfa, como o editor espera
    return caminho


def card(nome, cor, borda, larg, w=BW, h=BH, m=0, r=16):
    """Card isolado com fundo transparente (fonte para a composição)."""
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(sup)
    b = larg / 2
    caixa(ctx, m + b, m + b, w - 2 * m - 2 * b, h - 2 * m - 2 * b, r)
    ctx.set_source_rgb(*rgb(cor))
    ctx.fill_preserve()
    ctx.set_line_width(larg)
    ctx.set_source_rgb(*rgb(borda))
    ctx.stroke()
    caminho = os.path.join(FONTES, nome)
    sup.write_to_png(caminho)
    return caminho


FONTES = os.path.join(OUT, "fontes")
os.makedirs(FONTES, exist_ok=True)
fundo = tela("fontes/fundo.png")
c_off = card("botao_off.png", CARD, BORDA, 1)
c_on = card("botao_on.png", LIGADO, BORDA_LIG, 2)

# ------------------------------------------------------------------ peças das páginas de detalhe
AMBAR = "#FFC94D"   # ícone ligado; aqui, o brilho da luz
TEXTO2 = "#B8C4D8"  # texto secundário


def peca(nome, w, h, r, cor, borda=None, larg=1, listras=None, fundo_cor=None):
    """Peça (fonte da composição) com cantos arredondados. listras=(cor, passo) desenha faixas horizontais
    (lâminas da persiana); fundo_cor pinta o retângulo todo antes, para as imagens copiadas direto (sem fundo)."""
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(sup)
    if fundo_cor:
        ctx.set_source_rgb(*rgb(fundo_cor))
        ctx.paint()
    b = larg / 2 if borda else 0
    caixa(ctx, b, b, w - 2 * b, h - 2 * b, r)
    ctx.set_source_rgb(*rgb(cor))
    ctx.fill_preserve()
    if listras:
        ctx.save()
        ctx.clip()
        cor_l, passo = listras
        ctx.set_source_rgb(*rgb(cor_l))
        for y in range(passo // 2, h, passo):
            ctx.rectangle(0, y, w, max(2, passo // 3))
        ctx.fill()
        ctx.restore()
        caixa(ctx, b, b, w - 2 * b, h - 2 * b, r)
    if borda:
        ctx.set_line_width(larg)
        ctx.set_source_rgb(*rgb(borda))
        ctx.stroke()
    else:
        ctx.new_path()
    caminho = os.path.join(FONTES, nome)
    sup.write_to_png(caminho)
    return caminho


def barra_clima(nome):
    """Fundo da página de clima (e do aquecedor de água): a barra da temperatura alvo, com - e +, num card.
    A faixa vai do ciano (frio) ao âmbar (quente), nas cores do painel Guition."""
    sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(sup)
    x, y, w, h = 9, 263, 302, 35           # mesma área da barra original
    caixa(ctx, x + 0.5, y + 0.5, w - 1, h - 1, h / 2)
    ctx.set_source_rgb(*rgb(CARD))
    ctx.fill_preserve()
    ctx.set_line_width(1)
    ctx.set_source_rgb(*rgb(BORDA))
    ctx.stroke()
    gx, gy, gw, gh = 49, 272, 222, 17      # sob o slider (x 49, largura 222)
    grad = cairo.LinearGradient(gx, 0, gx + gw, 0)
    grad.add_color_stop_rgb(0, *rgb(CIANO))
    grad.add_color_stop_rgb(0.5, *rgb(BORDA))
    grad.add_color_stop_rgb(1, *rgb("#FFB020"))
    caixa(ctx, gx, gy, gw, gh, gh / 2)
    ctx.set_source(grad)
    ctx.fill()
    ctx.set_source_rgb(*rgb(TEXTO2))     # - e +
    ctx.set_line_width(2.5)
    cy = y + h / 2
    for cx in (27, 293):
        ctx.move_to(cx - 7, cy)
        ctx.line_to(cx + 7, cy)
    ctx.move_to(293, cy - 7)
    ctx.line_to(293, cy + 7)
    ctx.stroke()
    caminho = os.path.join(FONTES, nome)
    sup.write_to_png(caminho)
    return caminho


pecas = {
    # configurações: barras de brilho e botões de ação
    "settings_brightness_slider_inactive": peca("brilho_off.png", 40, 250, 20, CARD, BORDA),
    "settings_brightness_slider_active": peca("brilho_on.png", 40, 250, 20, CIANO),
    "settings_button_action_reboot": peca("acao.png", 60, 60, 12, CARD, BORDA),
    "climate_background": barra_clima("clima.png"),
}
pecas["settings_dim_slider_inactive"] = pecas["settings_brightness_slider_inactive"]
pecas["settings_dim_slider_active"] = pecas["settings_brightness_slider_active"]
for ident in ("sleep", "theme", "status"):
    pecas["settings_button_action_" + ident] = pecas["settings_button_action_reboot"]

# ------------------------------------------------------------------ imagens para o .hmi
sys.path.insert(0, AQUI)
from compor import compor  # noqa: E402
SLOTS = os.path.join(OUT, "imagens_hmi")
feitos = compor(SLOTS, fundo, {
    "buttons_pages_background_inactive_dark": c_off,
    "buttons_pages_background_active_dark": c_on,
    **pecas,
}, coords_novas={
    "buttons_pages_background_inactive_dark": [f"{x},{y}" for x, y in BOTOES],
    "buttons_pages_background_active_dark": [f"{x},{y}" for x, y in BOTOES],
})
# Slots sem uso (tema claro e peças das páginas antigas): o ID é a posição na lista, então o slot continua existindo,
# mas com uma imagem de 1 x 1, para abrir espaço na memória da tela (16 MB).
SEM_USO = [17, *range(19, 30), 32, *range(39, 46), *range(48, 65), *range(67, 81), *range(88, 95), 97, 99, 101,
           *range(103, 134), 135]
for slot in SEM_USO:
    Image.new("RGB", (1, 1), FUNDO).save(os.path.join(SLOTS, f"{slot}.png"))
    feitos[slot] = "sem uso (1 x 1)"
tela("imagens_hmi/136.png", TILES, tam=(TILE_W, TILE_H), extras=[CONFIG])
# resumo com todos os cards destacados (o .tft recorta só o card que precisa), como na Guition:
# 137 = ativo (borda ciano), 138 = alerta (borda âmbar)
tela("imagens_hmi/137.png", TILES, tam=(TILE_W, TILE_H), extras=[CONFIG], borda="#3BC9F5", larg_borda=2)
tela("imagens_hmi/138.png", TILES, tam=(TILE_W, TILE_H), extras=[CONFIG], borda="#FFB020", larg_borda=2)

# ------------------------------------------------------------------ página da luz (como o detalhe da luz da Guition)
# Cards de 148 x 348: cor à esquerda e brilho à direita; sem cor, o brilho fica no centro.
# No rodapé, as temperaturas predefinidas (bolinhas), com a borda ciano na escolhida.
LUZ_PAINEL = (148, 348)
LUZ_PAINEIS_COR = [(8, 56), (164, 56)]
LUZ_PAINEL_CENTRO = [(86, 56)]
LUZ_SLIDER = (92, 280)                 # dentro do card, a 28 px da borda e 62 px do alto
LUZ_DOT = (46, 40)
LUZ_DOTS = [(6 + n * 52, 422) for n in range(6)]
LUZ_DOT_CORES = ["#FF9A3C", "#FFB46B", "#FFC687", "#FFE4C4", "#FFF2E6", "#DDE8FF"]   # 2200 K a 6500 K
LUZ_BRANCO = "#FFF2E6"


def luz_fundo(nome, paineis, borda_dot=BORDA, larg_dot=2, ligado=False):
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*rgb(FUNDO))
    ctx.paint()
    for x, y in paineis:
        b = 1 if ligado else 0.5
        caixa(ctx, x + b, y + b, LUZ_PAINEL[0] - 2 * b, LUZ_PAINEL[1] - 2 * b, 16)
        ctx.set_source_rgb(*rgb(LIGADO if ligado else CARD))
        ctx.fill_preserve()
        ctx.set_line_width(2 * b)
        ctx.set_source_rgb(*rgb(CIANO if ligado else BORDA))
        ctx.stroke()
    for (x, y), cor in zip(LUZ_DOTS, LUZ_DOT_CORES):
        b = larg_dot / 2
        caixa(ctx, x + b, y + b, LUZ_DOT[0] - larg_dot, LUZ_DOT[1] - larg_dot, LUZ_DOT[1] / 2 - b)
        ctx.set_source_rgb(*rgb(cor))
        ctx.fill_preserve()
        ctx.set_line_width(larg_dot)
        ctx.set_source_rgb(*rgb(borda_dot))
        ctx.stroke()
    caminho = os.path.join(SLOTS, nome)
    sup.write_to_png(caminho)
    Image.open(caminho).convert("RGB").save(caminho)


def luz_barra(nome, preencher):
    """Slider vertical de 92 x 280, raio 22, sobre o card. preencher(ctx) pinta a barra."""
    w, h = LUZ_SLIDER
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*rgb(CARD))
    ctx.paint()
    caixa(ctx, 0, 0, w, h, 22)
    preencher(ctx, w, h)
    ctx.fill()
    caminho = os.path.join(SLOTS, nome)
    sup.write_to_png(caminho)
    Image.open(caminho).convert("RGB").save(caminho)


def matiz(ctx, w, h):
    # de baixo (0°) para cima (360°): o valor do slider vertical cresce para cima
    grad = cairo.LinearGradient(0, h, 0, 0)
    for n in range(13):
        r, g, b = colorsys.hsv_to_rgb(n / 12 % 1.0, 1, 1)
        grad.add_color_stop_rgb(n / 12, r, g, b)
    ctx.set_source(grad)


luz_fundo("139.png", LUZ_PAINEIS_COR)                                # luz com cor (o brilho à direita)
luz_fundo("140.png", LUZ_PAINEL_CENTRO)                              # luz sem cor (o brilho no centro)
# só recortada: bolinhas escolhidas e, no centro, o card ligado do interruptor e do botão (o desligado sai da 140)
luz_fundo("141.png", LUZ_PAINEL_CENTRO, borda_dot=CIANO, larg_dot=4, ligado=True)
luz_barra("142.png", lambda ctx, w, h: ctx.set_source_rgb(*rgb(BORDA)))      # trilho do brilho
luz_barra("143.png", lambda ctx, w, h: ctx.set_source_rgb(*rgb("#F5E6C8")))  # brilho preenchido
luz_barra("144.png", matiz)                                                  # cor (matiz)
sup = cairo.ImageSurface(cairo.FORMAT_RGB24, *LUZ_DOT)                       # branco (luz sem temperatura)
ctx = cairo.Context(sup)
ctx.set_source_rgb(*rgb(FUNDO))
ctx.paint()
caixa(ctx, 1, 1, LUZ_DOT[0] - 2, LUZ_DOT[1] - 2, LUZ_DOT[1] / 2 - 1)
ctx.set_source_rgb(*rgb(LUZ_BRANCO))
ctx.fill_preserve()
ctx.set_line_width(2)
ctx.set_source_rgb(*rgb(BORDA))
ctx.stroke()
sup.write_to_png(os.path.join(SLOTS, "145.png"))
Image.open(os.path.join(SLOTS, "145.png")).convert("RGB").save(os.path.join(SLOTS, "145.png"))
sup = cairo.ImageSurface(cairo.FORMAT_RGB24, 84, 8)                         # marcador do slider de cor
ctx = cairo.Context(sup)
ctx.set_source_rgb(*rgb(FUNDO))
ctx.paint()
ctx.rectangle(1, 1, 82, 6)
ctx.set_source_rgb(*rgb("#E6ECF5"))
ctx.fill()
sup.write_to_png(os.path.join(SLOTS, "146.png"))
Image.open(os.path.join(SLOTS, "146.png")).convert("RGB").save(os.path.join(SLOTS, "146.png"))


# ------------------------------------------------------------------ persiana e ar (como as páginas da Guition)
def fundo_paginas(nome, cards, circulos=()):
    """Tela com cards: cada card é (x, y, w, h, raio, cor, borda, largura da borda).
    circulos: (x, y, d, sinal) = botões redondos de - e + (sinal -1 ou 1)."""
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*rgb(FUNDO))
    ctx.paint()
    for x, y, w, h, r, cor, borda, larg in cards:
        b = larg / 2
        caixa(ctx, x + b, y + b, w - larg, h - larg, max(r - b, 1))
        ctx.set_source_rgb(*rgb(cor))
        ctx.fill_preserve()
        ctx.set_line_width(larg)
        ctx.set_source_rgb(*rgb(borda))
        ctx.stroke()
    for x, y, d, sinal in circulos:
        ctx.arc(x + d / 2, y + d / 2, d / 2 - 0.5, 0, 2 * math.pi)
        ctx.set_source_rgb(*rgb(LIGADO))
        ctx.fill_preserve()
        ctx.set_line_width(1)
        ctx.set_source_rgb(*rgb(BORDA))
        ctx.stroke()
        cx, cy, m = x + d / 2, y + d / 2, d * 0.18
        ctx.set_source_rgb(*rgb("#E6ECF5"))
        ctx.set_line_width(4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(cx - m, cy)
        ctx.line_to(cx + m, cy)
        if sinal > 0:
            ctx.move_to(cx, cy - m)
            ctx.line_to(cx, cy + m)
        ctx.stroke()
    caminho = os.path.join(SLOTS, nome)
    sup.write_to_png(caminho)
    Image.open(caminho).convert("RGB").save(caminho)


def c(x, y, w, h, r=16, cor=CARD, borda=BORDA, larg=1):
    return (x, y, w, h, r, cor, borda, larg)


# Persiana: botões Abrir/Parar/Fechar à esquerda, card da abertura à direita (como a luz),
# posições predefinidas (0 a 100%) no rodapé. Com inclinação: dois cards e os botões no rodapé.
PE_BOTOES = [c(8, 56 + n * 120, 148, 108) for n in range(3)]
PE_PAINEL = c(164, 56, 148, 348)
PE_PRESETS = [(8 + n * 62, 422, 56, 40) for n in range(5)]
PRESET_COR = "#24375C"
fundo_paginas("147.png", PE_BOTOES + [PE_PAINEL] + [c(x, y, w, h, 20, PRESET_COR, BORDA, 2) for x, y, w, h in PE_PRESETS])
# 148 só é recortada: posições escolhidas e os cards da esquerda ligados (página do ventilador)
PE_BOTOES_LIG = [c(8, 56 + n * 120, 148, 108, 16, LIGADO, CIANO, 2) for n in range(3)]
fundo_paginas("148.png", PE_BOTOES_LIG + [PE_PAINEL] + [c(x, y, w, h, 20, PRESET_COR, CIANO, 4) for x, y, w, h in PE_PRESETS])
fundo_paginas("149.png", [c(8, 56, 148, 348), PE_PAINEL] + [c(8 + n * 104, 422, 96, 40, 20) for n in range(3)])
# Ar: card da temperatura (- alvo +), os modos (7 cards) e os botões extras (predefinição, ventilação, oscilação e
# os 2 do blueprint). 150 é o fundo da página; 151 e 152 só são recortados (cards normais e os escolhidos: o modo
# atual e a oscilação ligada).
AR_PAINEL = c(8, 56, 304, 170)
AR_CIRCULOS = [(18, 88, 64, -1), (238, 88, 64, 1)]
AR_MODOS = [(8 + n * 44, 234, 40, 80) for n in range(7)]
AR_EXTRAS = [(8 + n * 62, 322, 56, 80) for n in range(5)]
fundo_paginas("150.png", [AR_PAINEL], AR_CIRCULOS)
fundo_paginas("151.png", [AR_PAINEL] + [c(x, y, w, h, 12) for x, y, w, h in AR_MODOS]
              + [c(*e) for e in AR_EXTRAS], AR_CIRCULOS)
fundo_paginas("152.png", [AR_PAINEL] + [c(x, y, w, h, 12, LIGADO, CIANO, 2) for x, y, w, h in AR_MODOS]
              + [c(*e, 16, LIGADO, CIANO, 2) for e in AR_EXTRAS], AR_CIRCULOS)
# 161 a 174: um card da fileira de modos do ar para cada quantidade de modos (1 a 7), normal e escolhido, desenhado
# pelo firmware com `pic`: a fileira ocupa sempre a largura toda (304 px, 4 px entre os cards).
AR_MODOS_LARG = [(304 - 4 * (k - 1)) // k for k in range(1, 8)]
for k, larg in enumerate(AR_MODOS_LARG):
    for sel in (0, 1):
        nome = f"{161 + k * 2 + sel}.png"
        fundo_paginas(nome, [c(0, 0, larg, 80, 12, LIGADO, CIANO, 2) if sel else c(0, 0, larg, 80, 12)])
        caminho = os.path.join(SLOTS, nome)
        Image.open(caminho).crop((0, 0, larg, 80)).save(caminho)

# ------------------------------------------------------------------ outras páginas de detalhe, com os mesmos cards
# 153: card grande no alto (aspirador e temporizador). 154 e 155 (só recortadas: normal e escolhido): o card do
# estado do alarme e duas fileiras de 3 cards (a de baixo também serve ao aspirador e ao temporizador).
# 156 e 157 (só recortadas): a coluna de 5 botões do ventilador (velocidades ou modos); a 156 traz também o
# botão de tocar desabilitado da mídia. 158: mídia. 159 e 160: slider do volume.
CARDS_3X2 = [(8 + n * 104, y, 96, 106) for y in (198, 318) for n in range(3)]
VENT_MODOS = [(164, 56 + n * 72, 148, 60) for n in range(5)]
MIDIA_PLAY = (88, 220, 76)
MIDIA_BOTOES = [(18, 228, 60), (174, 228, 60), (244, 228, 60)]   # anterior, próxima, parar
fundo_paginas("153.png", [c(8, 56, 304, 250)])
fundo_paginas("154.png", [c(8, 56, 304, 130)] + [c(*e) for e in CARDS_3X2])
fundo_paginas("155.png", [c(8, 56, 304, 130)] + [c(*e, 16, LIGADO, CIANO, 2) for e in CARDS_3X2])


def redondo(x, y, d, cor, borda=None):
    return (x, y, d, d, d / 2, cor, borda or cor, 1)


x, y, d = MIDIA_PLAY
fundo_paginas("156.png", [(x - 4, y - 4, d + 4, d + 8, 1, CARD, CARD, 1), redondo(x, y, d, BORDA)]
              + [c(*e, 14) for e in VENT_MODOS])
fundo_paginas("157.png", [c(*e, 14, LIGADO, CIANO, 2) for e in VENT_MODOS])
fundo_paginas("158.png", [c(8, 56, 304, 248), c(8, 312, 304, 124), redondo(x, y, d, CIANO)]
              + [redondo(*e, LIGADO, BORDA) for e in MIDIA_BOTOES])


def barra_volume(nome, cor):
    """Slider horizontal do volume (188 x 44, raio 18), sobre o card."""
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, 188, 44)
    ctx = cairo.Context(sup)
    ctx.set_source_rgb(*rgb(CARD))
    ctx.paint()
    caixa(ctx, 0, 0, 188, 44, 18)
    ctx.set_source_rgb(*rgb(cor))
    ctx.fill()
    caminho = os.path.join(SLOTS, nome)
    sup.write_to_png(caminho)
    Image.open(caminho).convert("RGB").save(caminho)


barra_volume("159.png", BORDA)
barra_volume("160.png", "#F5E6C8")
# aspirador e cortador: os desenhos ficam dentro do card, então levam a cor dele no fundo
for slot, desenho in {96: "vacuum_active", 98: "vacuum_docked", 100: "lawn_mower_active",
                      102: "lawn_mower_docked"}.items():
    fig = Image.open(os.path.join(RAIZ, "hmi", "dev", "pics", "vacuum", desenho + ".png")).convert("RGBA")
    base = Image.new("RGBA", fig.size, CARD)
    base.alpha_composite(fig)
    base.convert("RGB").save(os.path.join(SLOTS, f"{slot}.png"))
    feitos[slot] = desenho
for slot, ident in {153: "panel_top", 154: "cards_3x2", 155: "cards_3x2_selected", 156: "fan_modes",
                    157: "fan_modes_selected", 158: "media_background", 159: "volume_track",
                    160: "volume_fill", **{161 + k * 2 + s: f"climate_mode_card_{k + 1}{'_selected' if s else ''}"
                                           for k in range(7) for s in (0, 1)}}.items():
    feitos[slot] = ident
for slot, ident in {147: "cover_background", 148: "cover_presets_selected", 149: "cover_background_tilt",
                    150: "climate_background", 151: "climate_cards", 152: "climate_cards_selected"}.items():
    feitos[slot] = ident
for slot, ident in {146: "light_hue_marker", 139: "light_background_color", 140: "light_background_centered", 141: "light_presets_selected",
                    142: "light_brightness_track", 143: "light_brightness_fill", 144: "light_hue", 145: "light_white"}.items():
    feitos[slot] = ident

# 175 a 179: cards largos (a linha toda), para o botão ou o card sozinho na linha. Saem das imagens dos cards
# normais (46 e 47 dos botões; 136 a 138 do resumo): a ponta esquerda do card da esquerda, a direita do card da
# direita e, no meio, uma coluna do centro repetida.
def alargar(origem, destino, linhas, ponta=40):
    im = Image.open(os.path.join(SLOTS, origem)).convert("RGB")
    novo = im.copy()
    for y, h in linhas:
        esq = im.crop((10, y, 10 + ponta, y + h))
        dir_ = im.crop((310 - ponta, y, 310, y + h))
        meio = im.crop((80, y, 81, y + h))
        novo.paste(esq, (10, y))
        for x in range(10 + ponta, 310 - ponta):
            novo.paste(meio, (x, y))
        novo.paste(dir_, (310 - ponta, y))
    novo.save(os.path.join(SLOTS, destino))


LINHAS_BOTOES = [(4 + n * 110, 100) for n in range(4)]
LINHAS_RESUMO = [(62 + n * 99, 90) for n in range(4)]
for origem, destino, linhas, ident in ((46, 175, LINHAS_BOTOES, "button_wide"), (47, 176, LINHAS_BOTOES, "button_wide_pressed"),
                                       (136, 177, LINHAS_RESUMO, "summary_wide"), (137, 178, LINHAS_RESUMO, "summary_wide_active"),
                                       (138, 179, LINHAS_RESUMO, "summary_wide_alert")):
    alargar(f"{origem}.png", f"{destino}.png", linhas)
    feitos[destino] = ident

with open(os.path.join(SLOTS, "LEIA-ME.txt"), "w") as f:
    f.write("Cada arquivo N.png substitui a imagem de ID N no Nextion Editor (Picture > Replace).\n")
    f.write("136.png e uma imagem NOVA (Add): fundo da pagina de resumo (entitypage01).\n\n")
    for slot, ident in sorted(feitos.items()):
        f.write(f"{slot:>3}  {ident}\n")

# ------------------------------------------------------------------ prévias
# Opcionais: precisam da fonte MDI (MDI_TTF) e da DejaVu (DEJAVU_DIR)
MDI_TTF = os.environ.get("MDI_TTF", "")
DEJAVU_DIR = os.environ.get("DEJAVU_DIR", "/usr/share/fonts/truetype/dejavu")
if not (os.path.isfile(MDI_TTF) and os.path.isdir(DEJAVU_DIR)):
    print("imagens do .hmi em", SLOTS, "(sem prévias: defina MDI_TTF e DEJAVU_DIR)")
    sys.exit(0)
MDI = ImageFont.truetype(MDI_TTF, 30)
MDI_S = ImageFont.truetype(MDI_TTF, 26)
F = os.path.join(DEJAVU_DIR, "DejaVuSans.ttf")
FB = os.path.join(DEJAVU_DIR, "DejaVuSans-Bold.ttf")
f16, f18, f22, f26 = (ImageFont.truetype(F, s) for s in (13, 15, 18, 22))
fb22 = ImageFont.truetype(FB, 20)


def ic(cp):
    return chr(cp)


def barras(d, on, off):
    for (x, y, w, h), cor in zip(BARRAS, (on, off)):
        d.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=1, fill=cor)


def rotulos(d):
    # mesmas posições do firmware na Home (xstr 120 x 24, centralizado)
    for (x, y), txt, cor in (((16, 446), "Luz entrada", (31, 169, 255)), ((184, 446), "Corredor", (90, 100, 120))):
        d.text((x + 60, y + 12), txt, font=f18, fill=cor, anchor="mm")


def previa_botoes():
    off = Image.open(os.path.join(SLOTS, "46.png"))
    on = Image.open(os.path.join(SLOTS, "47.png"))
    im = off.copy()
    d = ImageDraw.Draw(im)
    itens = [  # (nome, ícone, ligado, brilho)
        ("Teto", 0xF0335, True, "78%"), ("Cabeceira", 0xF06B5, False, ""),
        ("Fita LED", 0xF1A71, True, "40%"), ("Closet", 0xF0335, False, ""),
        ("Banheiro", 0xF0335, False, ""), ("Espelho", 0xF06E8, True, ""),
        ("Ar", 0xF0F1D, False, ""), ("Persiana", 0xF111C, False, ""),
    ]
    for (x, y), (nome, cp, lig, bri) in zip(BOTOES, itens):
        if lig:
            im.paste(on.crop((x, y, x + BW, y + BH)), (x, y))
        g = geo_botao(x, y)
        txt = (255, 255, 255)
        icor = (255, 201, 77) if lig else (126, 139, 163)
        gx, gy, gw, gh = g["icon"]
        d.text((gx + gw // 2, gy + gh // 2), ic(cp), font=MDI, fill=icor, anchor="mm")
        if bri:
            gx, gy, gw, gh = g["bri"]
            d.text((gx + gw // 2, gy + gh // 2), bri, font=f16, fill=(184, 196, 216), anchor="mm")
        gx, gy, gw, gh = g["text"]
        d.text((gx + gw // 2, gy + gh // 2), nome, font=f18, fill=txt, anchor="mm")
    d.text((160, 468), "● ○", font=f16, fill=(126, 139, 163), anchor="mm")
    barras(d, (31, 169, 255), (90, 100, 120))
    rotulos(d)
    im.save(os.path.join(OUT, "previa_buttonpage01.png"))


def previa_resumo():
    im = Image.open(os.path.join(SLOTS, "136.png")).copy()
    d = ImageDraw.Draw(im)
    itens = [  # (rótulo, ícone, valor, cor do ícone)
        ("Luzes", 0xF0335, "3 acesas", (255, 201, 77)), ("Janela", 0xF05AE, "Fechada", (142, 155, 179)),
        ("Persiana", 0xF111C, "Aberta 40%", (59, 201, 245)), ("Armário", 0xF0E4E, "Fechado", (142, 155, 179)),
        ("Ar", 0xF0F1D, "Frio 23°", (59, 201, 245)), ("Mídia", 0xF075A, "Tocando", (59, 201, 245)),
        ("Temp.", 0xF050F, "24,5 °C", (255, 176, 32)), ("Umidade", 0xF058E, "58 %", (59, 201, 245)),
    ]
    for (x, y), (rot, cp, val, cor) in zip(TILES, itens):
        d.text((x + 24, y + 25), ic(cp), font=MDI_S, fill=cor, anchor="mm")
        d.text((x + 44, y + 25), rot, font=f18, fill=(142, 155, 179), anchor="lm")
        d.text((x + 10, y + 60), val, font=f22, fill=(230, 236, 245), anchor="lm")
    barras(d, (31, 169, 255), (90, 100, 120))
    d.text((10, 34), "09:41", font=ImageFont.truetype(F, 50), fill=(230, 236, 245), anchor="lm")
    d.text((168, 24), "Suíte Principal", font=ImageFont.truetype(FB, 17), fill=(230, 236, 245), anchor="lm")
    d.text((168, 48), "Qui, 17 dez", font=f16, fill=(142, 155, 179), anchor="lm")
    im.save(os.path.join(OUT, "previa_entitypage01.png"))


previa_botoes()
previa_resumo()
a = Image.open(os.path.join(OUT, "previa_buttonpage01.png"))
b = Image.open(os.path.join(OUT, "previa_entitypage01.png"))
c = Image.new("RGB", (W * 2 + 20, H), "white")
c.paste(a, (0, 0))
c.paste(b, (W + 20, 0))
c.save(os.path.join(OUT, "previas.png"))
print("ok")

# tabela de posições para o guia
with open(os.path.join(OUT, "tabela_botoes.md"), "w") as f:
    f.write("| Botão | buttonNNpic e buttonNN | buttonNNicon | buttonNNbri | buttonNNtext |\n|---|---|---|---|---|\n")
    for i, (x, y) in enumerate(BOTOES, 1):
        g = geo_botao(x, y)
        f.write(f"| {i:02d} | " + " | ".join(", ".join(map(str, g[k])) for k in ("pic", "icon", "bri", "text")) + " |\n")
