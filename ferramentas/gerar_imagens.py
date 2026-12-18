#!/usr/bin/env python3
"""Imagens do NSPanel Essential (retrato 320x480) no estilo do painel Guition.

Gera as imagens que substituem slots do .hmi (mesmo ID, via "Replace" no
Nextion Editor) e prévias com textos de exemplo.
"""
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

# ------------------------------------------------------------------ imagens para o .hmi
sys.path.insert(0, AQUI)
from compor import compor  # noqa: E402
SLOTS = os.path.join(OUT, "imagens_hmi")
feitos = compor(SLOTS, fundo, {
    "buttons_pages_background_inactive_dark": c_off,
    "buttons_pages_background_active_dark": c_on,
}, coords_novas={
    "buttons_pages_background_inactive_dark": [f"{x},{y}" for x, y in BOTOES],
    "buttons_pages_background_active_dark": [f"{x},{y}" for x, y in BOTOES],
})
tela("imagens_hmi/136.png", TILES, tam=(TILE_W, TILE_H), extras=[CONFIG])
# resumo com todos os cards destacados (o .tft recorta só o card que precisa), como na Guition:
# 137 = ativo (borda ciano), 138 = alerta (borda âmbar)
tela("imagens_hmi/137.png", TILES, tam=(TILE_W, TILE_H), extras=[CONFIG], borda="#3BC9F5", larg_borda=2)
tela("imagens_hmi/138.png", TILES, tam=(TILE_W, TILE_H), extras=[CONFIG], borda="#FFB020", larg_borda=2)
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
