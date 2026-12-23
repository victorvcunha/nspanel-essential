"""Gera as capturas das telas usadas na documentação, em inglês e em português (docs/pics/screens/<en|pt>/*.png).

Simula o .tft (nxwright headless) e escreve nos componentes o que o firmware e o blueprint escreveriam, com dados de
exemplo. Os textos e as cores fixos seguem o firmware (i18n.h, page_*.cpp): ao mudar lá, mudar aqui e gerar de novo.

Uso: python ferramentas/capturas.py [tela ...]     (sem nomes: todas)
Precisa do nxwright (a mesma versão do hmi_build.sh) e do pillow.
"""
import hashlib
import io
import re
import shutil
import sys
import tempfile
from pathlib import Path

from nxwright.mcp_server.headless import HeadlessSimulation
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "hmi/src/nspanel_portrait"
SAIDA = RAIZ / "docs/pics/screens"

# Cores RGB565 do firmware (nextion_constants.h)
TEXTO, SECUNDARIO, APAGADO = 59262, 48699, 17071
ICONE_ON, ICONE_OFF, CIANO, AZUL_FRIO = 65097, 31828, 15966, 1055

ICONES = dict(re.findall(r"(MDI_\w+) = \"\\u([0-9A-F]{4})\"",
                         (RAIZ / "components/nspanel_essential/all_icons.h").read_text(encoding="utf-8")))


def ic(nome):
    """Ícone pelo nome do MDI, na posição que ele tem nas fontes do .tft."""
    return chr(int(ICONES["MDI_" + nome.upper().replace("-", "_")], 16))


def prepara_fonte(destino):
    """Copia a fonte do TFT com as fontes de letra no lugar, como o hmi_build.sh."""
    shutil.copytree(FONTE, destino)
    por_hash = {hashlib.sha256(f.read_bytes()).hexdigest(): f for f in (RAIZ / "hmi/dev/fonts").glob("*.zi")}
    for linha in (FONTE / "fonts.sha256").read_text().splitlines():
        if linha.strip():
            soma, caminho = linha.split()
            alvo = destino / caminho
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(por_hash[soma], alvo)


class Painel:
    def __init__(self, fonte, pt):
        self.pt = pt
        self.s = HeadlessSimulation(str(fonte))
        self.s.wait(1500)
        self.cmd("esphome=1", "api=1", "brightness=100", "brightness_sleep=100", "dim=100", f"boot.lang.val={int(pt)}",
                 'boot.time.txt="19:42"', f'boot.date.txt="{self.t("Wednesday, 23.12", "Quarta-feira, 23.12")}"',
                 "is_buttonpage01=255", "is_buttonpage02=39", "is_buttonpage03=0", "is_buttonpage04=0",
                 "is_entitypage01=1", "screensaver_pco=36054")

    def t(self, en, pt):
        return pt if self.pt else en

    def num(self, valor):
        """Número com o separador decimal do idioma."""
        return valor.replace(".", ",") if self.pt else valor

    def cmd(self, *linhas):
        for linha in linhas:
            self.s.send(linha)

    def abre(self, pagina, *linhas):
        self.cmd("page " + pagina)
        self.s.wait(600)
        self.cmd(*linhas)
        self.s.wait(500)

    def detalhe(self, pagina, nome, icone, *linhas):
        self.abre(pagina, f'page_label.txt="{nome}"', f'icon_state.txt="{ic(icone)}"', *linhas)

    def foto(self):
        return Image.open(io.BytesIO(self.s.screen()["png"])).convert("RGB")


def partes(card, imagem=None, cor=None, texto=None, toque=None):
    """Card das páginas de detalhe: <card>_card, _icon, _text e a área de toque."""
    c = []
    for p in ("card", "icon", "text"):
        if imagem is not None:
            c.append(f"{card}_{p}.picc={imagem}")
        if toque:
            c.append(f"vis {card}_{p},1")
    if cor is not None:
        c.append(f"{card}_icon.pco={cor}")
    if texto is not None:
        c.append(f'{card}_text.txt="{texto}"')
    if toque:
        c.append(f"vis {toque},1")
    return c


# ---------------------------------------------------------------- páginas de botões e resumo
def botoes(p, pagina, itens):
    linhas = []
    for n, (icone, nome, area, ligado, valor) in itens.items():
        b = f"button{n:02d}"
        linhas += [f"{b}{x}.picc={47 if ligado else 46}" for x in ("pic", "bri", "text", "icon", "area")]
        linhas += [f"{b}text.pco=65535", f"{b}bri.pco={SECUNDARIO}",
                   f"{b}icon.pco={ICONE_ON if ligado else ICONE_OFF}", f'{b}icon.txt="{ic(icone)}"',
                   f'{b}text.txt="{nome}"', f'{b}area.txt="{area}"', f'{b}bri.txt="{valor or " "}"']
    p.abre(pagina, *linhas)
    p.s.wait(700)
    return p.foto()


def buttons(p):
    t = p.t
    sala, coz, quarto = t("Living room", "Sala"), t("Kitchen", "Cozinha"), t("Bedroom", "Quarto")
    return botoes(p, "buttonpage01", {
        1: ("ceiling-light", t("Ceiling", "Teto"), sala, True, "80%"),
        2: ("floor-lamp", t("Floor lamp", "Abajur"), sala, False, ""),
        3: ("led-strip-variant", t("LED strip", "Fita LED"), sala, True, "40%"),
        4: ("television", "TV", sala, False, ""),
        5: ("lightbulb", t("Counter", "Bancada"), coz, False, ""),
        6: ("coffee", t("Coffee maker", "Cafeteira"), coz, True, ""),
        7: ("fan", t("Fan", "Ventilador"), quarto, True, "50%"),
        8: ("blinds", t("Blind", "Persiana"), quarto, False, ""),
    })


def buttons_wide(p):
    t = p.t
    fora, gar = t("Garden", "Jardim"), t("Garage", "Garagem")
    return botoes(p, "buttonpage02", {  # máscara 39: 1, 2, 3 e 6; o 3 e o 6 ficam sozinhos na linha
        1: ("outdoor-lamp", t("Path", "Caminho"), fora, True, ""),
        2: ("sprinkler", t("Sprinkler", "Irrigação"), fora, False, ""),
        3: ("lightbulb-group", t("Balcony lights", "Luzes da varanda"), fora, True, "65%"),
        6: ("garage", t("Garage door", "Portão"), gar, False, ""),
    })


def cards_resumo(p, itens, destaque):
    linhas = []
    for n, (icone, nome, valor) in itens.items():
        linhas += [f'value{n:02d}_icon.txt="{ic(icone)}"', f'value{n:02d}_label.txt="{nome}"',
                   f'value{n:02d}.txt="{valor}"']
    linhas.append("destaque.val=" + str(sum(nivel << (2 * (n - 1)) for n, nivel in destaque.items())))
    p.abre("entitypage01", *linhas)
    p.s.wait(1300)
    return p.foto()


def fixos(p):
    return {1: ("thermometer", p.t("Indoor", "Interna"), p.num("23.5 °C")),
            2: ("weather-partly-cloudy", p.t("Partly cloudy", "Nuvens"), p.num("27.0 °C"))}


def summary(p):
    t = p.t
    return cards_resumo(p, {
        **fixos(p),
        3: ("lightbulb-group", t("Lights", "Luzes"), "3"),
        4: ("window-open-variant", t("Window", "Janela"), t("Open", "Aberta")),
        5: ("blinds", t("Blind", "Persiana"), t("Closed", "Fechado")),
        6: ("washing-machine", t("Washer", "Lavadora"), t("On", "Ligado")),
        7: ("flash", t("Power", "Consumo"), "640 W"),
        8: ("water-percent", t("Humidity", "Umidade"), "58 %"),
    }, {3: 1, 4: 2, 6: 1, 7: 1})


def screensaver(p):
    t = p.t
    linhas = [(t("Front door", "Porta da entrada"), t("Closed", "Fechada")),
              (t("Garage", "Garagem"), t("Open", "Aberto")),
              (t("Humidity", "Umidade"), "58 %"), (t("Power", "Consumo"), "640 W")]
    p.cmd(f'screensaver.temp.txt="{p.num("23.5 °C")}"')
    for n, (nome, valor) in enumerate(linhas, 1):
        p.cmd(f'screensaver.n{n}.txt="{nome}"', f'screensaver.v{n}.txt="{valor}"')
    p.abre("screensaver")
    p.s.wait(1500)
    return p.foto()


# ---------------------------------------------------------------- páginas de detalhe
def luz(p, nome, mascara, *linhas):
    p.detalhe("light", nome, "lightbulb", f"power_button.pco={ICONE_ON}", f"power_big.pco={ICONE_ON}",
              'light_value.txt="78 %"', 'light_value_2.txt="78 %"', "lightslider.val=78", "lightslider_c.val=78",
              *linhas, f"light_features_mask={mascara | 32}", "features.en=1")
    p.cmd("click sub_dots,1")
    p.s.wait(500)
    return p.foto()


def light_color(p):
    return luz(p, p.t("LED strip", "Fita LED"), 1 | 2 | 4 | 8, "colorslider.val=210", "cor_title.pco=1055",
               f'effect_label.txt="{p.t("Rainbow", "Arco-íris")}"', "preset.val=-1")


def light_white(p):
    return luz(p, p.t("Ceiling", "Teto"), 1 | 2, "preset.val=2")


def cover(p):
    p.detalhe("cover", p.t("Blind", "Persiana"), "blinds", "coverslider2.val=50", 'cover_value_2.txt="50 %"',
              f'battery_value.txt="{p.t("Battery", "Bateria")} 80 %"', "tilt_mode.val=0", "click sub_layout,1",
              "click sub_pre,1")
    return p.foto()


def cover_tilt(p):
    p.detalhe("cover", p.t("Office blind", "Persiana do escritório"), "blinds", "coverslider.val=40",
              'cover_value.txt="40 %"', "tiltslider.val=20", 'tilt_value.txt="20 %"', "tilt_mode.val=1",
              "click sub_layout,1")
    return p.foto()


def fileira(p, y, cards):
    """Fileira de cards que o firmware desenha na página do ar: (ícone, cor, ativo)."""
    k = len(cards)
    largura = (304 - 4 * (k - 1)) // k
    x = 8 + (304 - (largura * k + 4 * (k - 1))) // 2
    p.cmd(f"picq 8,{y},304,80,150")
    for icone, cor, ativo in cards:
        p.cmd(f"pic {x},{y},{161 + (k - 1) * 2 + int(ativo)}",
              f'xstr {x},{y},{largura},80,8,{cor},0,1,1,3,"{ic(icone)}"')
        x += largura + 4


def ar(p, nome, icone, atual, linhas, modos, extras):
    p.abre("climate", f'page_label.txt="{nome}"', f'target_icon.txt="{ic(icone)}"', "vis target_icon,1",
           f'current_temp.txt="{p.num(atual)}"', *linhas)
    fileira(p, 234, modos)
    fileira(p, 322, extras)
    p.s.wait(400)
    return p.foto()


def climate(p):
    off = ICONE_OFF
    return ar(p, p.t("Bedroom AC", "Ar do quarto"), "snowflake", "24.5 °C",
              [f'target_temp.txt="{p.num("23.0 °C")}"', "vis target_temp,1",
               f'value01_icon.txt="{ic("water-percent")}"', 'value01.txt="58 %"'],
              [("snowflake", AZUL_FRIO, True), ("water-percent", off, False), ("fan", off, False),
               ("power", off, False)],
              [("fan-auto", SECUNDARIO, False), ("arrow-oscillating", TEXTO, True)])


def climate_range(p):
    off = ICONE_OFF
    return ar(p, p.t("Thermostat", "Termostato"), "autorenew", "22.0 °C",
              [f'target_high.txt="{p.num("24.0 °C")}"', f'target_low.txt="{p.num("20.0 °C")}"', "vis target_high,1",
               "vis target_low,1", "active_slider.val=1"],
              [("autorenew", TEXTO, True), ("fire", off, False), ("snowflake", off, False), ("power", off, False)],
              [("fan-auto", SECUNDARIO, False)])


def fan(p):
    vel = [f"vis {x},1" for x in ("pnl_vel", "fan_value", "cap_vel", "fanslider", "pre0", "pre1", "pre2", "pre3",
                                  "pre4")]
    p.detalhe("fan", p.t("Fan", "Ventilador"), "fan",
              *partes("power", 148, ICONE_ON, p.t("On", "Ligado")),
              f'osc_icon.txt="{ic("autorenew")}"', *partes("osc", 148, ICONE_ON, toque="bt_oscillate"),
              *partes("mode", texto=p.t("Night", "Noturno"), toque="mode_button"),
              "fanslider.maxval=100", "fanslider.val=50", *vel, 'fan_value.txt="50 %"', "pos.val=50", "click sub_pre,1")
    return p.foto()


def media(p):
    t = p.t
    p.detalhe("media_player", t("Speaker", "Caixa de som"), "speaker", f'media_state.txt="{t("Playing", "Tocando")}"',
              f"bt_on_off.pco={ICONE_ON}", f'track.txt="{t("Evening Song", "Canção da Tarde")}"',
              f'artist.txt="{t("Sample Artist", "Artista de Exemplo")}"', "prg_total.val=245", "prg_current.val=80",
              f"time_progress.pco={CIANO}", "prg_timer.en=1", f'bt_play_pause.txt="{ic("pause")}"',
              "vol_slider.val=35", 'vol_text.txt="35%"')
    p.s.wait(1200)
    return p.foto()


def vacuum(p):
    t = p.t
    p.detalhe("vacuum", t("Vacuum", "Aspirador"), "robot-vacuum", f'state_label.txt="{t("Cleaning", "Limpando")}"',
              f'battery_value.txt="{t("Battery", "Bateria")} 80 %"', "vacuum_pic.pic=96",
              f'start_icon.txt="{ic("pause")}"', *partes("start", texto=t("Pause", "Pausar"), toque="bt_start_pause"),
              *partes("stop", toque="bt_stop"), *partes("return", toque="bt_return"))
    return p.foto()


def timer(p):
    p.detalhe("timer", p.t("Oven", "Forno"), "timer-outline", "timer_state.val=1", "refresh_bts.en=1",
              "remaining.val=754", f'duration_label.txt="{p.t("Duration", "Duração")} 15:00"', "tick.en=1")
    p.s.wait(1200)
    return p.foto()


def alarm(p):
    t = p.t
    linhas = []
    for modo, texto in (("home", t("Home", "Em casa")), ("away", t("Away", "Ausente")), ("night", t("Night", "Noturno")),
                        ("vacat", t("Vacation", "Férias")), ("bypass", t("Bypass", "Desvio")),
                        ("disarm", t("Disarm", "Desarmar"))):
        ativo = modo == "home"
        linhas += partes(f"bt_{modo}", 155 if ativo else 154, ICONE_ON if ativo else ICONE_OFF, texto, f"bt_{modo}")
        linhas.append(f"bt_{modo}_text.pco={TEXTO if ativo else SECUNDARIO}")
    p.detalhe("alarm", t("Alarm", "Alarme"), "shield-home", *linhas,
              f'state_icon.txt="{ic("shield-home-outline")}"', f"state_icon.pco={CIANO}",
              f'state_label.txt="{t("Armed: home", "Armado: em casa")}"')
    return p.foto()


def switch(p):
    p.detalhe("switch", p.t("Coffee maker", "Cafeteira"), "coffee", "state.val=1", "render.en=1")
    return p.foto()


def weather(p):
    valores = [("white-balance-sunny", "6 h"), ("weather-pouring", "2 mm - 40 %"), ("shield-sun", "7"),
               ("weather-windy", "14 km/h"), ("water-percent", "58 %")]
    linhas = ["weather_icon.pic=11", f'day.txt="{p.t("Today", "Hoje")}"',
              f'date.txt="{p.t("Wednesday, 23.12", "Quarta-feira, 23.12")}"', 'temperature.txt="19 °C / 28 °C"']
    for n, (icone, valor) in enumerate(valores, 1):
        linhas += [f'value{n:02d}_icon.txt="{ic(icone)}"', f'value{n:02d}.txt="{valor}"']
    p.abre("weather01", *linhas)
    return p.foto()


def settings(p):
    p.abre("settings", "brightslider.val=100", 'bright_text.txt="100%"', "dimslider.val=40", 'dim_text.txt="40%"',
           f'lbl_bright.txt="{p.t("Bright", "Claro")}"', f'lbl_dim.txt="{p.t("Dim", "Escuro")}"')
    return p.foto()


TELAS = {f.__name__: f for f in (buttons, buttons_wide, summary, screensaver, light_color, light_white, cover,
                                 cover_tilt, climate, climate_range, fan, media, vacuum, timer, alarm, switch,
                                 weather, settings)}


def main():
    nomes = sys.argv[1:] or list(TELAS)
    with tempfile.TemporaryDirectory() as tmp:
        fonte = Path(tmp) / "nspanel_portrait"
        prepara_fonte(fonte)
        for idioma in ("en", "pt"):
            pasta = SAIDA / idioma
            pasta.mkdir(parents=True, exist_ok=True)
            p = Painel(fonte, idioma == "pt")
            for nome in nomes:
                TELAS[nome](p).save(pasta / f"{nome}.png", optimize=True)
                print(idioma, nome)


if __name__ == "__main__":
    main()
