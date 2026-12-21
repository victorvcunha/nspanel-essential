#!/usr/bin/env python3
"""Layout das páginas de detalhe (como as páginas do painel Guition).

Reescreve hmi/src/nspanel_portrait/pages/*.page.toml da luz, persiana, ar, ventilador, mídia, aspirador,
interruptor, botão, temporizador, alarme e aquecedor de água. A ordem dos componentes é a dos IDs: o firmware usa
alguns (luz: 3 efeitos, 4 e 25 liga/desliga; ar: 26 predefinição, 27 ventilação e 28 oscilação, em page_climate.h;
ventilador: 22 a 29; aspirador: 16 a 18). O código das páginas fica nos .nx; as imagens (139 a 160) vêm de
gerar_imagens.py. Na página do ar, os componentes que só guardam valores (variáveis, timers, sliders) são copiados
do climate.page.toml atual.

Uso, na raiz do projeto: python ferramentas/layout_paginas.py
"""
import tomllib

PAGES = "hmi/src/nspanel_portrait/pages/"
out = []


def pagina(nome, pic):
    out.clear()
    out.append(f'[page]\nname = "{nome}"\ntype = "page"\nsendkey = 3\nx = 0\ny = 0\nw = 320\nh = 480\n'
               f'sta = 2\nbco = "#000000"\npic = "{pic}"\n')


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
    kv.update(x=x, y=y, w=w, h=h, sta=0, font=font, bco="#000000", picc=picc, pco=pco, xcen=xcen, txt=txt)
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
         picc="picture-0000", bco="#000000", picc2="picture-0000", bco2="#000000", pco="#8e9bb3", txt="\ue158",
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
         picc=A, bco="#000000", picc2=A, bco2="#000000", pco="#8e9bb3", txt="\ue158", txt_maxl=3)  # 3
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
         picc=F, bco="#000000", picc2=F, bco2="#000000", pco="#8e9bb3", txt="\ue158", txt_maxl=3)  # 3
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
    # Fileira de modos desenhada pelo firmware (cards da largura certa para a quantidade de modos, imagens
    # 161 a 174): uma área de toque só, que descobre o card pela posição do toque
    comp(name="modos_toque", type="hotspot", sendkey=3, x=8, y=234, w=304, h=80)
    comp(name="modos_n", type="variable", sta=0, val=0)
    comp(name="modos_slot", type="variable", sta=1, txt="", txt_maxl=4)
    # Fileira de baixo (predefinição, ventilação, oscilação e os 2 botões do blueprint), desenhada do mesmo
    # jeito: extras_n cards e, da esquerda para a direita, exN = código do botão (1, 2, 3, 8 ou 9)
    comp(name="extras_toque", type="hotspot", sendkey=3, x=8, y=322, w=304, h=80)
    comp(name="extras_n", type="variable", sta=0, val=0)
    for n in range(1, 6):
        comp(name=f"ex{n}", type="variable", sta=0, val=0)
    comp(name="ex_sel", type="variable", sta=0, val=0)
    gravar("climate")


# ------------------------------------------------------------------ peças comuns das outras páginas
def cabecalho(p, largura=212, icone="icon_state", sub=None, fonte_icone="font-08"):
    """IDs 1 a 3: nome, ícone e o X; sub = (nome, texto) do texto pequeno embaixo do nome (ID 4)."""
    texto("page_label", 46, 6 if sub else 8, largura, 30, "font-02", picc=p, xcen=0, maxl=100)
    texto(icone, 10, 8, 35, 35, fonte_icone, picc=p, maxl=3)
    comp(name="button_back", type="button", sendkey=3, x=260, y=0, w=60, h=48, sta=0, style=0, font="font-08",
         picc=p, bco="#000000", picc2=p, bco2="#000000", pco="#8e9bb3", txt="\ue158", txt_maxl=3)
    if sub:
        texto(sub, 46, 36, 160, 18, "font-00", picc=p, pco="#7e8ba3", xcen=0, maxl=30)


def cartao(prefixo, x, y, w, h, icone, rotulo, picc, hs, fonte="font-01"):
    """Card com o ícone em cima e o texto embaixo; a área de toque (hs) vem por último, por cima de tudo."""
    meio = y + (h - 84) // 2
    texto(f"{prefixo}_card", x, y, w, h, "font-00", picc=picc, maxl=1)
    texto(f"{prefixo}_icon", x + (w - 52) // 2, meio, 52, 52, "font-10", picc=picc, pco="#b8c4d8", txt=icone, maxl=3)
    texto(f"{prefixo}_text", x + 4, meio + 54, w - 8, 28, fonte, picc=picc, pco="#b8c4d8", txt=rotulo, maxl=30)
    toques.append(dict(name=hs, type="hotspot", sendkey=3, x=x, y=y, w=w, h=h))


toques = []


def por_toques():
    for t in toques:
        comp(**t)
    toques.clear()


# ------------------------------------------------------------------ ventilador
def ventilador():
    """Como a persiana: ligar, oscilação e modo à esquerda; velocidade à direita, com as posições no rodapé.
    Com até 3 velocidades (ou só modos), a coluna de botões mode_bt1 a mode_bt5 no lugar do slider."""
    A, Z = "picture-0147", "picture-0000"
    pagina("fan", Z)
    cabecalho(Z)                                                                              # 1-3
    cartao("power", 8, 56, 148, 108, "\ue424", "Ligar", A, "power_button")                     # 4-6
    cartao("osc", 8, 176, 148, 108, "\ue069", "Oscilação", A, "bt_oscillate")                  # 7-9
    cartao("mode", 8, 296, 148, 108, "\uf541", "Modo", A, "mode_button")                       # 10-12
    texto("pnl_vel", 164, 56, 148, 348, "font-00", picc=A, maxl=1)                            # 13
    texto("fan_value", 170, 64, 136, 30, "font-02", picc=A, maxl=10)                          # 14
    texto("cap_vel", 170, 94, 136, 18, "font-00", picc=A, pco="#7e8ba3", txt="Velocidade", maxl=12)  # 15
    slider_y("fanslider", 192)                                                                # 16
    for n, pct in enumerate((0, 25, 50, 75, 100)):                                            # 17-21
        texto(f"pre{n}", 8 + n * 62, 422, 56, 40, "font-01", picc=A, txt=f"{pct}%", sendkey=3, maxl=5)
    for n in range(5):                                                                        # 22-26
        texto(f"mode_bt{n + 1}", 164, 56 + n * 72, 148, 60, "font-01", picc="picture-0156", sendkey=3, maxl=20)
    por_toques()                                                                              # 27-29
    comp(name="sub_pre", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="sub_pos", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="sub_txt", type="hotspot", sendkey=3, x=0, y=0, w=2, h=2)
    comp(name="pos", type="variable")
    comp(name="fansetting", type="variable", sta=1, txt="", txt_maxl=60)
    comp(name="va0", type="variable", sta=1, txt="", txt_maxl=20)
    comp(name="timer0", type="timer", tim=400, en=0)
    gravar("fan")


# ------------------------------------------------------------------ mídia
def midia():
    M = "picture-0158"
    pagina("media_player", M)
    cabecalho(M, largura=160, sub="media_state")                                              # 1-4
    texto("bt_on_off", 210, 0, 50, 48, "font-08", picc=M, pco="#7e8ba3", txt="\ue424", sendkey=3, maxl=3)  # 5
    texto("track", 18, 64, 284, 62, "font-02", picc=M, maxl=255)                              # 6
    texto("artist", 18, 128, 284, 44, "font-01", picc=M, pco="#8e9bb3", maxl=150)             # 7
    comp(name="time_progress", type="progress-bar", x=18, y=180, w=284, h=6, val=0, bco="#2a3a5c", pco="#3bc9f5")
    texto("time_current", 18, 190, 90, 20, "font-00", picc=M, pco="#8e9bb3", xcen=0, maxl=10)  # 9
    texto("time_total", 212, 190, 90, 20, "font-00", picc=M, pco="#8e9bb3", xcen=2, maxl=10)   # 10
    for nome, x, icone in (("bt_prev", 18, "\ue4ad"), ("bt_next", 174, "\ue4ac"), ("bt_stop", 244, "\ue4da")):
        texto(nome, x, 228, 60, 60, "font-08", picc=M, txt=icone, sendkey=3, maxl=3)           # 11-13
    texto("bt_play_pause", 88, 220, 76, 76, "font-10", picc=M, pco="#000000", txt="\ue409", sendkey=3, maxl=3)  # 14
    texto("bt_mute", 14, 318, 48, 40, "font-08", picc=M, pco="#b8c4d8", txt="\ue57f", sendkey=3, maxl=3)  # 15
    texto("cap_vol", 66, 324, 120, 28, "font-01", picc=M, pco="#b8c4d8", xcen=0, txt="Volume", maxl=10)  # 16
    texto("vol_text", 212, 324, 90, 28, "font-01", picc=M, xcen=2, txt="0%", maxl=6)           # 17
    texto("bt_vol_down", 12, 366, 50, 52, "font-08", picc=M, txt="\ue75d", sendkey=3, maxl=3)  # 18
    comp(name="vol_slider", type="slider", sendkey=3, x=66, y=370, w=188, h=44, mode=0, sta=2, psta=0,
         pic="picture-0159", pic1="picture-0160", pco="#f5e6c8", wid=0, hig=0, val=0, minval=0, maxval=100)  # 19
    texto("bt_vol_up", 258, 366, 50, 52, "font-08", picc=M, txt="\ue75c", sendkey=3, maxl=3)   # 20
    texto("vol_vazio", 8, 312, 304, 124, "font-00", picc="picture-0000", maxl=1)              # 21: sem volume
    comp(name="lastclick", type="variable", sta=1, txt="", txt_maxl=60)
    comp(name="timer0", type="timer", tim=400, en=0)
    comp(name="va0", type="variable", sta=1, txt="", txt_maxl=20)
    for v in ("is_muted", "vol_step", "prg_current", "prg_total"):
        comp(name=v, type="variable")
    comp(name="prg_timer", type="timer", tim=1000, en=0)
    gravar("media_player")


# ------------------------------------------------------------------ aspirador e cortador de grama
def aspirador():
    P, B = "picture-0153", "picture-0154"
    pagina("vacuum", P)
    cabecalho(P, sub="battery_value")                                                         # 1-4
    texto("state_label", 18, 66, 284, 30, "font-02", picc=P, maxl=30)                         # 5
    comp(name="vacuum_pic", type="picture", x=80, y=116, w=160, h=160, pic="picture-0098")    # 6
    cartao("start", 8, 318, 96, 106, "\ue409", "Iniciar", B, "bt_start_pause")                # 7-9
    cartao("stop", 112, 318, 96, 106, "\ue4da", "Parar", B, "bt_stop")                        # 10-12
    cartao("return", 216, 318, 96, 106, "\uef9b", "Base", B, "bt_return")                     # 13-15
    por_toques()                                                                              # 16-18
    gravar("vacuum")


# ------------------------------------------------------------------ interruptor e botão
def liga_desliga(nome, icone, rotulo):
    """Um card alto no centro (o do brilho da luz sem cor) com o ícone e o estado; tocar nele aciona."""
    Z, C = "picture-0000", "picture-0140"
    pagina(nome, Z)
    cabecalho(Z)                                                                              # 1-3
    texto("card", 86, 56, 148, 348, "font-00", picc=C, maxl=1)                                # 4
    texto("state_icon", 120, 176, 80, 80, "font-10", picc=C, pco="#7e8ba3", txt=icone, maxl=3)  # 5
    texto("state_text", 92, 270, 136, 30, "font-02", picc=C, txt=rotulo, maxl=20)              # 6
    comp(name="touch_area", type="hotspot", sendkey=3, x=86, y=56, w=148, h=348)              # 7
    comp(name="state", type="variable", val=-1)
    comp(name="render", type="timer", tim=50, en=0)
    if nome == "button":
        comp(name="icon", type="variable", sta=1, txt="", txt_maxl=4)
        comp(name="solta", type="timer", tim=1500, en=0)
    gravar(nome)


# ------------------------------------------------------------------ temporizador
def temporizador():
    P, B = "picture-0153", "picture-0154"
    pagina("timer", P)
    cabecalho(P)                                                                              # 1-3
    texto("countdown", 14, 80, 292, 160, "font-06", picc=P, maxl=16)                          # 4
    texto("duration_label", 14, 256, 292, 30, "font-01", picc=P, pco="#8e9bb3", maxl=30)      # 5
    cartao("play", 8, 318, 96, 106, "\ue409", "Iniciar", B, "bt_play_hs")                     # 6-8
    cartao("cancel", 112, 318, 96, 106, "\ue155", "Cancelar", B, "bt_cancel_hs")              # 9-11
    cartao("finish", 216, 318, 96, 106, "\ue12b", "Concluir", B, "bt_finish_hs")              # 12-14
    por_toques()                                                                              # 15-17
    for v in ("remaining", "timer_state", "dur_secs"):
        comp(name=v, type="variable", val=-2 if v == "timer_state" else 0)
    comp(name="va0", type="variable", sta=1, txt="", txt_maxl=20)
    comp(name="tick", type="timer", tim=1000, en=0)
    comp(name="refresh_bts", type="timer", tim=50, en=0)
    gravar("timer")


# ------------------------------------------------------------------ alarme
def alarme():
    Z, B = "picture-0000", "picture-0154"
    pagina("alarm", Z)
    cabecalho(Z)                                                                              # 1-3
    texto("pnl_estado", 8, 56, 304, 130, "font-00", picc=B, maxl=1)                           # 4
    texto("state_icon", 124, 66, 72, 66, "font-10", picc=B, maxl=3)                           # 5
    texto("state_label", 18, 138, 284, 34, "font-02", picc=B, maxl=30)                        # 6
    modos = (("home", "\ue689", "Em casa"), ("away", "\ue99c", "Ausente"), ("night", "\uf827", "Noturno"),
             ("vacat", "\ue6ba", "Férias"), ("bypass", "\ue77f", "Desvio"), ("disarm", "\ue99d", "Desarmar"))
    for n, (nome, icone, rot) in enumerate(modos):                                            # 7-24
        cartao(f"bt_{nome}", 8 + n % 3 * 104, 198 + n // 3 * 120, 96, 106, icone, rot, B, f"bt_{nome}")
    por_toques()                                                                              # 25-30
    comp(name="lastclick", type="variable", sta=1, txt="", txt_maxl=255)
    comp(name="code_format", type="variable", sta=1, txt="", txt_maxl=15)
    comp(name="entity", type="variable", sta=1, txt="", txt_maxl=100)
    comp(name="code_arm_req", type="variable", sta=1, txt="", txt_maxl=1)
    gravar("alarm")


# ------------------------------------------------------------------ aquecedor de água e umidificador
def aquecedor():
    """A página do ar sem a faixa de temperaturas: card - alvo +, modos e o liga/desliga."""
    orig = {c["name"]: c for c in tomllib.load(open(PAGES + "water_heater.page.toml", "rb"))["component"]}
    F, C = "picture-0150", "picture-0151"
    ICON_FONT = orig["target_icon"]["font"]
    pagina("water_heater", F)
    cabecalho(F, icone="target_icon", sub="cur_label", fonte_icone=ICON_FONT)                 # 1-4
    texto("current_temp", 112, 36, 146, 18, "font-00", picc=F, pco="#b8c4d8", xcen=0, maxl=25)  # 5
    comp(name="decrease_temp", type="hotspot", sendkey=3, x=18, y=88, w=64, h=64)             # 6
    comp(name="increase_temp", type="hotspot", sendkey=3, x=238, y=88, w=64, h=64)            # 7
    texto("target", 86, 82, 148, 76, "font-05", picc=F, maxl=15)                              # 8
    for n in range(4):                                                                        # 9-16
        x = 12 + n * 74
        texto(f"value0{n + 1}_icon", x, 186, 26, 30, ICON_FONT, picc=F, pco="#8e9bb3", maxl=3)
        texto(f"value0{n + 1}", x + 26, 186, 48, 30, "font-01", picc=F, xcen=0, maxl=10)
    for n in range(8):                                                                        # 17-24
        pos = dict(x=8 + n * 44, y=234, w=40, h=80) if n < 7 else dict(x=8, y=322, w=56, h=80)
        texto(f"button0{n + 1}", font="font-08", picc=C, pco="#7e8ba3", txt=orig[f"button0{n + 1}"]["txt"],
              sendkey=3, maxl=3, **pos)
    # só guarda o valor: a página não mostra o slider
    comp(name="slider", type="slider", sendkey=3, x=8, y=440, w=304, h=25, sta=1, psta=0, bco="#000000",
         pco="#000000", val=200, maxval=400)                                                  # 25
    comp(name="climatesetting", type="variable", sta=1, txt="", txt_maxl=50)
    comp(name="temp_unit", type="variable", sta=1, txt="°", txt_maxl=10)
    comp(name="lastclick", type="variable", sta=1, txt="", txt_maxl=60)
    comp(name="va1", type="variable", sta=1, txt="", txt_maxl=20)
    comp(name="timer0", type="timer", tim=1000, en=0)
    comp(name="temp_number0", type="variable")
    comp(name="temp_offset", type="variable")
    comp(name="temp_step", type="variable", val=1)
    gravar("water_heater")


luz()
persiana()
ar()
ventilador()
midia()
aspirador()
liga_desliga("switch", "\ue424", "")
liga_desliga("button", "", "Pressionar")
temporizador()
alarme()
aquecedor()
