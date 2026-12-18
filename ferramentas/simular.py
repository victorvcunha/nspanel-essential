"""Simula o .tft personalizado como se o firmware estivesse mandando os dados,
e salva capturas das páginas (PNG).

Uso: simular.py <fonte com fontes> <pasta de saída>
"""
import os
import sys

from nxwright.mcp_server.headless import HeadlessSimulation

SRC, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)


def mdi(cp):  # código MDI (F0xxx) -> fonte do NSPanel Essential (E000 + índice)
    return chr(0xE000 + cp - 0xF0001)


s = HeadlessSimulation(SRC)
s.wait(1500)


def cmd(*linhas):
    for linha in linhas:
        s.send(linha)


def captura(nome):
    s.wait(200)
    r = s.screen()
    open(os.path.join(OUT, nome + ".png"), "wb").write(r["png"])
    return r


# "Firmware": HA conectado, páginas configuradas, hora e data
cmd("api=1", "is_buttonpage01=255", "is_buttonpage02=15", "is_entitypage01=1",
    'boot.time.txt="09:41"', 'boot.date.txt="Qui, 17 dez"')

# ------------------------------------------------------------ página de botões
cmd("page buttonpage01")
s.wait(300)
botoes = [  # nome, ícone, ligado, brilho
    ("Teto", 0xF0335, True, "78%"), ("Cabeceira", 0xF08DD, False, ""),
    ("Fita LED", 0xF07D6, True, "40%"), ("Closet", 0xF0335, False, ""),
    ("Banheiro", 0xF0335, False, ""), ("Espelho", 0xF06E8, True, ""),
    ("Ar", 0xF001B, False, ""), ("Persiana", 0xF111C, False, ""),
]
for i, (nome, ic, lig, bri) in enumerate(botoes, 1):
    b = f"button{i:02d}"
    pic = 47 if lig else 46
    fg = 10597 if lig else 65535          # o que o firmware manda (cinza-escuro se ligado)
    icor = 65097 if lig else 31796         # cores sugeridas no blueprint
    cmd(f"{b}pic.picc={pic}", f"{b}bri.picc={pic}", f"{b}text.picc={pic}", f"{b}icon.picc={pic}",
        f"{b}bri.pco={fg}", f"{b}text.pco={fg}", f"{b}icon.pco={icor}", f"{b}icon.font=8",
        f'{b}icon.txt="{mdi(ic)}"', f'{b}bri.txt="{bri}"', f'{b}text.txt="{nome}"')
r = captura("buttonpage01")
print(r["text"])

# ------------------------------------------------------------ resumo
cmd("page entitypage01")
s.wait(300)
itens = [
    ("Luzes", 0xF0335, "3 acesas", 65097), ("Janela", 0xF05AE, "Fechada", 36054),
    ("Persiana", 0xF111C, "Aberta 40%", 15999), ("Armário", 0xF0E4E, "Aberto", 64900),
    ("Ar", 0xF001B, "Frio 23°", 15999), ("Mídia", 0xF075A, "Tocando", 15999),
    ("Temp.", 0xF050F, "24,5 °C", 64900), ("Umidade", 0xF058E, "58 %", 15999),
]
cmd('page_label.txt="Suíte Principal"')
for i, (rot, ic, val, cor) in enumerate(itens, 1):
    v = f"value{i:02d}"
    cmd(f'{v}_label.txt="{rot}"', f'{v}_icon.txt="{mdi(ic)}"', f"{v}_icon.pco={cor}", f'{v}.txt="{val}"')
# destaque como o HA mandaria: luzes, persiana, ar e mídia ativos; armário (porta aberta) em alerta
cmd("entitypage01.destaque.val=1425")
s.wait(1200)   # o timer do relógio copia a hora da Home
r = captura("entitypage01")
print(r["text"])

# ------------------------------------------------------------ Home escondida
cmd("page home")
s.wait(300)
print("depois de 'page home':", s.screen(picture=False)["page"])

# ------------------------------------------------------------ testes de toque
def eventos(desde):
    """Textos que a tela mandou pela serial (o log vem em hexadecimal)."""
    saida = []
    for l in s.log(desde):
        linha = l["line"]
        if linha.startswith("sends ") and len(linha) > 20:
            try:
                saida.append(bytes.fromhex(linha[6:]).decode())
            except ValueError:
                pass
    return [t for t in saida if "click" in t]


def ultimo():
    return len(s.log())


def deslize(x0, y0, x1, y1):
    s.press(x0, y0)
    s.wait(120)
    s.move(x1, y1)
    s.release()
    s.wait(300)


print("\n== testes ==")
s.send("page entitypage01"); s.wait(300)
n = ultimo(); s.press(85, 200); s.wait(80); s.release(); s.wait(200)
print("toque no card03 ->", eventos(n))
# no simulador o eixo vertical sai invertido em relação ao aparelho (rotação de 180° do .tft):
# aqui "para baixo" no simulador = "para cima" no aparelho
n = ultimo(); deslize(85, 150, 85, 400)
print("deslize (aparelho: p/ cima) começando no card ->", s.screen(picture=False)["page"], eventos(n))
s.send("page entitypage01"); s.wait(300)
n = ultimo(); s.press(240, 200); s.wait(80); s.release(); s.wait(200)
print("toque no card04 ->", eventos(n))
s.send("page buttonpage01"); s.wait(300)
n = ultimo(); s.press(85, 170); s.wait(80); s.release(); s.wait(200)
print("toque no botão 03 ->", eventos(n))
n = ultimo(); deslize(85, 400, 85, 150)
print("deslize (aparelho: p/ baixo) começando no botão 07 ->", s.screen(picture=False)["page"], eventos(n))
