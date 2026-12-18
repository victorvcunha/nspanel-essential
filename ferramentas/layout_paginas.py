#!/usr/bin/env python3
"""Layout das páginas de detalhe da luz, da persiana e do ar (como as páginas do painel Guition).

Reescreve hmi/src/nspanel_portrait/pages/{light,cover,climate}.page.toml. A ordem dos componentes é a dos
IDs: o firmware usa alguns (luz: 3 efeitos, 4 e 25 liga/desliga; ar: 26 predefinição, 27 ventilação e
28 oscilação, em page_climate.h). O código das páginas fica nos .nx; as imagens (139 a 152) vêm de gerar_imagens.py.
Na página do ar, os componentes que só guardam valores (variáveis, timers, sliders) são copiados do
climate.page.toml atual.

Uso, na raiz do projeto: python ferramentas/layout_paginas.py
"""
import tomllib

PAGES = "hmi/src/nspanel_portrait/pages/"
out = []


def pagina(nome, pic):
    out.clear()
    out.append(f'[page]\nname = "{nome}"\ntype = "page"\nsendkey = 3\nx = 0\ny = 0\nw = 320\nh = 480\n'
               f'sta = 2\nbco = "#0b1426"\npic = "{pic}"\n')


def gravar(nome):
    with open(PAGES + nome + ".page.toml", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))


def comp(**kv):
    linhas = []
    for k, v in kv.items():
        if isinstance(v, str):
            v = '"' + v.encode("unicode_escape").decode().replace("\\x", "\\u00").replace('"', '\\"') + '"'
        linhas.append(f"{k} = {v}")
    out.append("[[component]]\n" + "\n".join(linhas) + "\n")


def texto(name, x, y, w, h, font, picc="picture-0000", pco="#e6ecf5", txt="", sendkey=None, xcen=1, maxl=None):
    kv = dict(name=name, type="text")
    if sendkey is not None:
        kv["sendkey"] = sendkey
    kv.update(x=x, y=y, w=w, h=h, sta=0, font=font, bco="#0b1426", picc=picc, pco=pco, xcen=xcen, txt=txt)
    if maxl is not None:
        kv["txt_maxl"] = maxl
    comp(**kv)


def slider(name, x, pic, pic1, maxval, minval=0, cursor=False):
    kv = dict(name=name, type="slider", sendkey=3, x=x, y=118, w=92, h=280, mode=1, sta=2, psta=1 if cursor else 0,
              pic=pic, pic1=pic1)
    if cursor:
        kv["pic2"] = "picture-0146"   # marcador: barra branca de 84 x 8 (o tamanho da imagem)
    else:
        kv.update(pco="#f5e6c8", wid=0, hig=0)   # sem marcador, como na Guition
    kv.update(val=minval, minval=minval, maxval=maxval)
    comp(**kv)


def slider_y(name, x, maxval=100):
    comp(name=name, type="slider", sendkey=3, x=x, y=118, w=92, h=280, mode=1, sta=2, psta=0,
         pic="picture-0142", pic1="picture-0143", pco="#f5e6c8", wid=0, hig=0, val=0, minval=0, maxval=maxval)


# ------------------------------------------------------------------ luz
def luz():
    BG, COR, CEN = "picture-0139", "picture-0139", "picture-0140"
    pagina("light", "picture-0000")
    # 1-5: cabeçalho (o firmware usa os IDs 3 e 4 no toque)
    texto("page_label", 46, 8, 162, 30, "font-02", xcen=0, maxl=100)                       # 1
    texto("icon_state", 10, 8, 35, 35, "font-08", xcen=1)                                  # 2
    texto("effect_button", 2, 0, 44, 48, "font-08", pco="#b8c4d8", txt="\ue673", sendkey=3, maxl=3)  # 3
    texto("power_button", 210, 0, 50, 48, "font-08", pco="#7e8ba3", txt="\ue424", sendkey=3, maxl=3)  # 4
    comp(name="button_back", type="button", sendkey=3, x=260, y=0, w=60, h=48, sta=0, style=0, font="font-08",
         picc="picture-0000", bco="#0b1426", picc2="picture-0000", bco2="#0b1426", pco="#8e9bb3", txt="\ue158",
         txt_maxl=3)                                                                       # 5
    # 6-8: os cards
    texto("pnl_cor", 8, 56, 148, 348, "font-00", picc=COR)                                 # 6
    texto("pnl_bri", 164, 56, 148, 348, "font-00", picc=COR)                               # 7
    texto("pnl_bri_c", 86, 56, 148, 348, "font-00", picc=CEN)                              # 8
    # 9-11: cor
    texto("cor_title", 14, 64, 136, 30, "font-02", picc=COR, txt="Cor", maxl=10)          # 9
    texto("effect_label", 14, 94, 136, 18, "font-00", picc=COR, pco="#7e8ba3", maxl=40)   # 10
    slider("colorslider", 36, "picture-0144", "picture-0144", 359, cursor=True)            # 11
    # 12-14: brilho à direita
    texto("light_value", 170, 64, 136, 30, "font-02", picc=COR, maxl=10)                   # 12
    texto("bri_caption", 170, 94, 136, 18, "font-00", picc=COR, pco="#7e8ba3", txt="Brilho", maxl=10)  # 13
    slider("lightslider", 192, "picture-0142", "picture-0143", 100, minval=1)               # 14
    # 15-17: brilho no centro (luz sem cor)
    texto("light_value_2", 92, 64, 136, 30, "font-02", picc=CEN, maxl=10)                  # 15
    texto("bri_caption_c", 92, 94, 136, 18, "font-00", picc=CEN, pco="#7e8ba3", txt="Brilho", maxl=10)  # 16
    slider("lightslider_c", 114, "picture-0142", "picture-0143", 100, minval=1)             # 17
    # 18-23: temperaturas predefinidas; 24: branco (luz com modo branco e sem temperatura)
    for n in range(6):
        texto(f"dot{n}", 6 + n * 52, 422, 46, 40, "font-00", picc=BG, sendkey=3)           # 18-23
    comp(name="dot_w", type="picture", sendkey=3, x=137, y=422, w=46, h=40, pic="picture-0145")  # 24
    # 25: liga/desliga grande, para a luz só de liga/desliga
    texto("power_big", 130, 200, 60, 60, "font-10", pco="#7e8ba3", txt="\ue424", sendkey=3, maxl=3)  # 25
    # sub-rotinas e variáveis
    comp(name="hsv2rgb", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="rgb888to565", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="sub_send", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="sub_dots", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="sub_kelvin", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    for v in ("rgb565", "r", "g", "b", "h", "s", "v", "p", "q", "t", "f", "kmin", "kmax", "preset", "kelvin"):
        comp(name=v, type="variable")
    comp(name="va1", type="variable", sta=1, txt_maxl=20)
    comp(name="va2", type="variable", sta=1)
    comp(name="va3", type="variable", sta=1)
    comp(name="lightsetting", type="variable", sta=1, txt="", txt_maxl=255)
    comp(name="features", type="timer", tim=50, en=0)
    gravar("light")


# ------------------------------------------------------------------ persiana
def persiana():
    A, T = "picture-0147", "picture-0149"
    pagina("cover", "picture-0147")
    # cabeçalho
    texto("page_label", 46, 6, 212, 30, "font-02", picc=A, xcen=0, maxl=100)                 # 1
    texto("icon_state", 10, 8, 35, 35, "font-08", picc=A)                                     # 2
    comp(name="button_back", type="button", sendkey=3, x=260, y=0, w=60, h=48, sta=0, style=0, font="font-08",
         picc=A, bco="#0b1426", picc2=A, bco2="#0b1426", pco="#8e9bb3", txt="\ue158", txt_maxl=3)  # 3
    texto("battery_value", 46, 36, 210, 18, "font-00", picc=A, pco="#7e8ba3", xcen=0, maxl=20)   # 4
    texto("battery_icon", 0, 0, 2, 2, "font-00", picc=A, maxl=3)                              # 5 (sem uso)
    # sem inclinação: botões à esquerda
    for n, (nome, icone, rot) in enumerate((("open", "\uf11d", "Abrir"), ("stop", "\ue666", "Parar"),
                                             ("close", "\uf11b", "Fechar"))):
        y = 56 + n * 120
        texto(f"{nome}_card", 8, y, 148, 108, "font-00", picc=A, sendkey=3)                  # 6, 9, 12
        texto(f"cover_{nome}", 14, y + 24, 60, 60, "font-10", picc=A, txt=icone, sendkey=3, maxl=3)  # 7, 10, 13
        texto(f"{nome}_label", 76, y + 40, 76, 28, "font-01", picc=A, xcen=0, txt=rot, sendkey=3, maxl=10)  # 8, 11, 14
    texto("cover_value_2", 170, 64, 136, 30, "font-02", picc=A, maxl=10)                      # 15
    texto("cap_pos", 170, 94, 136, 18, "font-00", picc=A, pco="#7e8ba3", txt="Abertura", maxl=12)  # 16
    slider_y("coverslider2", 192)                                                             # 17
    for n, pct in enumerate((0, 25, 50, 75, 100)):
        texto(f"pre{n}", 8 + n * 62, 422, 56, 40, "font-01", picc=A, txt=f"{pct}%", sendkey=3, maxl=5)  # 18-22
    # com inclinação
    texto("cover_value", 14, 64, 136, 30, "font-02", picc=T, maxl=10)                         # 23
    texto("cap_pos_t", 14, 94, 136, 18, "font-00", picc=T, pco="#7e8ba3", txt="Abertura", maxl=12)  # 24
    slider_y("coverslider", 36)                                                               # 25
    texto("tilt_value", 170, 64, 136, 30, "font-02", picc=T, maxl=10)                         # 26
    texto("cap_tilt", 170, 94, 136, 18, "font-00", picc=T, pco="#7e8ba3", txt="Inclinação", maxl=12)  # 27
    slider_y("tiltslider", 192)                                                               # 28
    for n, (nome, icone) in enumerate((("open_s", "\uf11d"), ("stop_s", "\ue666"), ("close_s", "\uf11b"))):
        texto(nome, 8 + n * 104, 422, 96, 40, "font-08", picc=T, txt=icone, sendkey=3, maxl=3)  # 29-31
    comp(name="sub_layout", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="sub_pre", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="sub_pos", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="va1", type="variable", sta=1, txt_maxl=20)
    comp(name="coversetting", type="variable", sta=1, txt="", txt_maxl=60)
    comp(name="tilt_mode", type="variable")
    comp(name="pos", type="variable")
    gravar("cover")


# ------------------------------------------------------------------ ar
def ar():
    orig = {c["name"]: c for c in tomllib.load(open(PAGES + "climate.page.toml", "rb"))["component"]}
    F, C = "picture-0150", "picture-0151"
    ICON_FONT = orig["target_icon"]["font"]
    pagina("climate", "picture-0150")

    def igual(name, **novo):
        kv = dict(orig[name])
        kv.update(novo)
        comp(**kv)


    # cabeçalho e temperatura ambiente
    texto("page_label", 46, 6, 212, 30, "font-02", picc=F, xcen=0, maxl=100)                 # 1
    texto("target_icon", 10, 8, 35, 35, ICON_FONT, picc=F, sendkey=3)                        # 2
    comp(name="button_back", type="button", sendkey=3, x=260, y=0, w=60, h=48, sta=0, style=0, font="font-08",
         picc=F, bco="#0b1426", picc2=F, bco2="#0b1426", pco="#8e9bb3", txt="\ue158", txt_maxl=3)  # 3
    texto("cur_label", 46, 36, 66, 18, "font-00", picc=F, pco="#7e8ba3", xcen=0, txt="Ambiente", maxl=12)  # 4
    texto("current_temp", 112, 36, 146, 18, "font-00", picc=F, pco="#b8c4d8", xcen=0, maxl=20)  # 5
    # card da temperatura: - alvo +
    comp(name="decrease_temp", type="hotspot", sendkey=3, x=18, y=88, w=64, h=64)            # 6
    comp(name="increase_temp", type="hotspot", sendkey=3, x=238, y=88, w=64, h=64)           # 7
    texto("target_temp", 86, 82, 148, 76, "font-05", picc=F, maxl=15)                        # 8
    texto("target_high", 86, 68, 148, 48, "font-04", picc=F, sendkey=3, maxl=15)             # 9
    texto("target_low", 86, 122, 148, 48, "font-04", picc=F, pco="#b8c4d8", sendkey=3, maxl=15)  # 10
    for n in range(4):                                                                       # 11-18
        x = 12 + n * 74
        texto(f"value0{n + 1}_icon", x, 186, 26, 30, ICON_FONT, picc=F, pco="#8e9bb3", maxl=3)
        texto(f"value0{n + 1}", x + 26, 186, 48, 30, "font-01", picc=F, xcen=0, maxl=10)
    # modos (o firmware escolhe o que cada um faz; o escolhido recorta a imagem 152)
    for n in range(7):                                                                       # 19-25
        kv = dict(orig[f"button0{n + 1}"])
        kv.update(x=8 + n * 44, y=234, w=40, h=80, sta=0, picc=C, bco="#16233d", xcen=1, ycen=1)
        comp(**kv)
    # extras: predefinição, ventilação e os 2 botões do blueprint
    for n, nome in enumerate(("preset_button", "fan_button", "swing_button", "button08", "button09")):  # 26-30
        kv = dict(orig.get(nome, orig["fan_button"]))  # a oscilação nasce como cópia da ventilação
        kv.update(name=nome, x=8 + n * 62, y=322, w=56, h=80, sta=0, picc=C, bco="#16233d", xcen=1, ycen=1)
        comp(**kv)
    # sliders: só guardam o valor (a página não os mostra, como a Guition)
    for nome in ("climateslider", "slider_high", "slider_low"):                               # 31-33
        igual(nome, x=8, y=440, w=304, h=25)
    for nome in ("climatesetting", "lastclick", "timer0", "temp_offset", "temp_step", "temp_number0", "va2",
                 "click_comp", "click_timer", "active_slider", "is_temp_range", "timer1", "timer2", "temp_number1",
                 "temp_number2", "temp_unit", "temp_low_max", "temp_high_min", "temp_gap", "button_font"):
        igual(nome)
    gravar("climate")


luz()
persiana()
ar()
