#!/usr/bin/env python3
"""Aplica o visual "Guition" à fonte do NSPanel Essential (retrato) e grava a fonte nova.

Uso: personalizar.py <fonte original> <fonte nova> <pasta com N.png>
"""
import os
import re
import shutil
import sys

SRC, DST, PICS = sys.argv[1:4]
shutil.rmtree(DST, ignore_errors=True)
shutil.copytree(SRC, DST)
PG = os.path.join(DST, "pages")


def ler(p):
    return open(p, encoding="utf-8").read()


def gravar(p, s):
    open(p, "w", encoding="utf-8", newline="\n").write(s)


def troca(s, velho, novo, n=1):
    assert s.count(velho) >= n, f"não encontrado: {velho[:70]!r}"
    return s.replace(velho, novo, n)


# ------------------------------------------------------------------ .page.toml
def comp_set(toml, nome, **attrs):
    """Muda/adiciona atributos simples de um [[component]] pelo nome."""
    blocos = toml.split("\n[[component]]\n")
    achou = False
    for i, b in enumerate(blocos):
        if re.search(r'^name = "%s"$' % re.escape(nome), b, re.M):
            achou = True
            for k, v in attrs.items():
                val = f'"{v}"' if isinstance(v, str) else str(v)
                if re.search(rf"^{k} = ", b, re.M):
                    b = re.sub(rf"^{k} = .*$", f"{k} = {val}", b, count=1, flags=re.M)
                else:
                    b = b.rstrip("\n") + f"\n{k} = {val}\n"
            blocos[i] = b
    assert achou, nome
    return "\n[[component]]\n".join(blocos)


def comp_insere_depois(toml, depois, blocos_novos):
    """Insere componentes logo depois de `depois` (ficam por baixo dos seguintes)."""
    blocos = toml.split("\n[[component]]\n")
    for i, b in enumerate(blocos):
        if re.search(r'^name = "%s"$' % re.escape(depois), b, re.M):
            novos = []
            for nome, tipo, attrs in blocos_novos:
                linhas = [f'name = "{nome}"', f'type = "{tipo}"']
                for k, v in attrs.items():
                    linhas.append(f'{k} = "{v}"' if isinstance(v, str) else f"{k} = {v}")
                novos.append("\n".join(linhas) + "\n")
            blocos[i] = b.rstrip("\n") + "\n"
            blocos[i + 1:i + 1] = novos
            return "\n[[component]]\n".join(blocos)
    raise AssertionError(depois)


def comp_add(toml, nome, tipo, **attrs):
    linhas = [f'name = "{nome}"', f'type = "{tipo}"']
    for k, v in attrs.items():
        linhas.append(f'{k} = "{v}"' if isinstance(v, str) else f"{k} = {v}")
    return toml.rstrip("\n") + "\n\n[[component]]\n" + "\n".join(linhas) + "\n"


# ------------------------------------------------------------------ .nx
def evento(nx, cab):
    """(início, fim) do corpo do evento 'on <cab>:'."""
    i = nx.index(f"on {cab}:\n") + len(f"on {cab}:\n")
    m = re.search(r"\n\non ", nx[i:])
    return i, (i + m.start() + 1) if m else len(nx)


def troca_bloco_y(nx, novo):
    i, f = evento(nx, "swipe.up")
    corpo = nx[i:f]
    k = corpo.index("  // Touch has ended, y")
    return nx[:i] + corpo[:k] + novo + nx[f:]


# ------------------------------------------------------------------ imagens
app = ler(os.path.join(DST, "app.toml"))
for f in sorted((f for f in os.listdir(PICS) if f.endswith(".png")), key=lambda f: int(f[:-4])):
    n = int(f[:-4])
    shutil.copy(os.path.join(PICS, f), os.path.join(DST, "pictures", f"picture-{n:04d}.png"))
    if f'"picture-{n:04d}"' not in app:   # imagem nova: entra no fim da lista (o ID é a posição)
        ultima = re.findall(r'    "picture-\d{4}",\n', app)[-1]
        app = troca(app, ultima, ultima + f'    "picture-{n:04d}",\n')
gravar(os.path.join(DST, "app.toml"), app)

# ------------------------------------------------------------------ Program.s
p = os.path.join(DST, "program.nx")
gravar(p, troca(ler(p), "int home_page_id=1, back_page_id=1, wakeup_page_id=1\n",
                "int home_page_id=1, back_page_id=1, wakeup_page_id=1\n"
                "int resumo_origem=0  // página de onde o resumo foi aberto\n"
                "int resumo_aplicado=-1  // último destaque desenhado nos cards do resumo\n"))

# distância (|dx| + |dy|) entre onde o dedo encostou e onde soltou, em sys1
GUARDA = """  sys1=tch2-swipex2
  if(sys1<0)
  {
    sys1=0-sys1
  }
  sys2=tch3-swipey2
  if(sys2<0)
  {
    sys2=0-sys2
  }
  sys1+=sys2
"""

# ------------------------------------------------------------------ páginas de botões
BW, BH = 145, 100
BOTOES = [(10 + c * 155, 4 + r * 110) for r in range(4) for c in range(2)]

Y_BOTOES = """  // Touch has ended, y
  if(tch1==0)
  {
    swipec=swipey-tch3
    // Puxar de cima para baixo: abre o resumo
    // (no aparelho o sinal é o inverso do simulador: tela montada com rotação de 180°)
    if(swipec>100)
    {
      if(is_entitypage01>=1)
      {
        resumo_origem=dp
        page entitypage01
      }
    }
  }
"""

COR_GUITION = """  // nome (IDs 19 a 26) e status (IDs 35 a 42) no estilo da Guition:
  // o firmware escreve o botão ligado em cinza-escuro (10597), feito para o card claro original
  for(sys0=19;sys0<=26;sys0++)
  {
    if(b[sys0].pco==10597)
    {
      b[sys0].pco=65535
    }
  }
  for(sys0=35;sys0<=42;sys0++)
  {
    if(b[sys0].pco!=48699)
    {
      b[sys0].pco=48699
    }
  }
"""

for n in range(1, 5):
    nome = f"buttonpage{n:02d}"
    t = ler(os.path.join(PG, nome + ".page.toml"))
    t = comp_set(t, "page_index", x=110, y=460, w=100, h=20)
    for i, (x, y) in enumerate(BOTOES, 1):
        b = f"button{i:02d}"
        t = comp_set(t, b + "pic", x=x, y=y, w=BW, h=BH)
        t = comp_set(t, b, x=x, y=y, w=BW, h=BH)
        t = comp_set(t, b + "icon", x=x + (BW - 48) // 2, y=y + 6, w=48, h=48, xcen=1, ycen=1)
        t = comp_set(t, b + "bri", x=x + 8, y=y + 52, w=BW - 16, h=20, xcen=1, ycen=1)
        t = comp_set(t, b + "text", x=x + 8, y=y + 70, w=BW - 16, h=26, xcen=1, ycen=1)
    t = comp_add(t, "cor_guition", "timer", tim=50, en=1)
    gravar(os.path.join(PG, nome + ".page.toml"), t)

    nx = ler(os.path.join(PG, nome + ".nx"))
    # sem chips nem título (o espaço vai para a grade); o X perde a função sem a Home
    i, f = evento(nx, nome + ".load")
    corpo = nx[i:f]
    a = corpo.index("  if(chips_buttons==1)\n")
    b = corpo.index("  // Set up button slots from bitmask")
    corpo = (corpo[:a]
             + "  // Visual Guition: sem título, sem chips e sem o X\n"
             + "  vis page_label,0\n  vis label_chips,0\n  vis button_back,0\n"
             + "  for(sys0=51;sys0<=60;sys0++)\n  {\n    vis sys0,0\n  }\n"
             + corpo[b:])
    nx = nx[:i] + corpo + nx[f:]
    nx = troca_bloco_y(nx, Y_BOTOES)
    # o deslize que começa em cima de um botão não pode acionar o botão
    for i in range(1, 9):
        b = f"button{i:02d}"
        nx = troca(nx, f"on {b}.down:\n", f"on {b}.down:\n  swipex2=tch0  // onde o dedo encostou\n  swipey2=tch1\n")
        nx = troca(nx, f"on {b}.up:\n", f"on {b}.up:\n{GUARDA}  if(sys1>40)\n  {{\n    click_timer.en=0  // foi um deslize: não aciona o botão\n  }}\n")
    if n == 1:
        i, f = evento(nx, "swipe.up")
        corpo = nx[i:f]
        corpo = troca(corpo, """    // From Left to Right
    if(swipec>swipedx)
    {
      page home_page_id
    }
""", """    // From Left to Right: última página de botões ativa (loop)
    if(swipec>swipedx)
    {
      if(is_buttonpage04>=1)
      {
        page buttonpage04
      }else if(is_buttonpage03>=1)
      {
        page buttonpage03
      }else if(is_buttonpage02>=1)
      {
        page buttonpage02
      }
    }
""")
        nx = nx[:i] + corpo + nx[f:]
    nx = nx.rstrip("\n") + "\n\non cor_guition.timer:\n" + COR_GUITION
    gravar(os.path.join(PG, nome + ".nx"), nx)

# ------------------------------------------------------------------ resumo (entitypage01)
# Desenha o destaque dos cards: cada card recorta o fundo da imagem 136 (normal),
# 137 (ativo, borda ciano) ou 138 (alerta, borda âmbar). O fundo do card vem primeiro,
# depois o que fica por cima dele.
DESTAQUE = "  // destaque dos cards (2 bits por card), como na Guition\n  resumo_aplicado=destaque.val\n  sys0=destaque.val\n"
for i in range(1, 9):
    v = f"value{i:02d}"
    DESTAQUE += f"""  // card {i}
  sys1=sys0%4
  sys0=sys0/4
  if(sys1==1)
  {{
    sys2=137
    sys3=65535
  }}else if(sys1==2)
  {{
    sys2=138
    sys3=64900
  }}else
  {{
    sys2=136
    sys3=59262
  }}
  card{i:02d}bg.picc=sys2
  {v}_icon.picc=sys2
  {v}_label.picc=sys2
  {v}.picc=sys2
  {v}.pco=sys3
"""
TW, TH = 145, 90
TILES = [(10 + c * 155, 62 + r * 99) for r in range(4) for c in range(2)]
t = ler(os.path.join(PG, "entitypage01.page.toml"))
t = comp_set(t, "page_label", x=140, y=6, w=174, h=28, font="font-02", xcen=0, ycen=1)
for i, (x, y) in enumerate(TILES, 1):
    v = f"value{i:02d}"
    t = comp_set(t, v + "_icon", x=x + 8, y=y + 10, w=32, h=30, ycen=1)
    t = comp_set(t, v + "_label", x=x + 44, y=y + 10, w=96, h=30, font="font-01", ycen=1, isbr=0)
    t = comp_set(t, v, x=x + 8, y=y + 44, w=130, h=34, ycen=1)
t = comp_insere_depois(t, "swipestore", [
    (f"card{i:02d}bg", "text", dict(vscope=0, sendkey=0, x=x, y=y, w=TW, h=TH, sta=0, font="font-00",
                                     picc="picture-0136", pco="#ffffff", txt="", txt_maxl=1))
    for i, (x, y) in enumerate(TILES, 1)])
# destaque de cada card (2 bits por card: 0 normal, 1 ativo, 2 alerta), escrito pelo HA
t = comp_add(t, "destaque", "variable", vscope=1, sta=0, val=0)
t = comp_add(t, "relogio", "text", vscope=0, x=8, y=2, w=128, h=54, sta=0, font="font-05",
             picc="picture-0136", pco="#e6ecf5", xcen=0, ycen=1, txt="", txt_maxl=5)
t = comp_add(t, "data", "text", vscope=0, x=140, y=34, w=174, h=22, sta=0, font="font-00",
             picc="picture-0136", pco="#8e9bb3", xcen=0, ycen=1, txt="", txt_maxl=25)
t = comp_add(t, "relogio_tm", "timer", tim=1000, en=1)
t = comp_add(t, "destaque_tm", "timer", tim=150, en=1)
# toque nos cards: um hotspot por card (por cima de tudo, por isso no fim da lista)
for i, (x, y) in enumerate(TILES, 1):
    t = comp_add(t, f"card{i:02d}", "hotspot", sendkey=3, x=x, y=y, w=TW, h=TH)
gravar(os.path.join(PG, "entitypage01.page.toml"), t)

nx = ler(os.path.join(PG, "entitypage01.nx"))
nx = troca(nx, """  // set background image and fg color to all components
  b[0].pic=pic_background_main
  for(sys0=3;sys0<=29;sys0++)
  {
    b[sys0].picc=pic_background_main
    b[sys0].pco=color_pco_main
  }
  button_back.font=button_back_font
  button_back.picc2=pic_background_main
""", """  // fundo do resumo (imagem 136) e cores no estilo da Guition
  b[0].pic=136
  for(sys0=11;sys0<=37;sys0++)
  {
    b[sys0].picc=136
    b[sys0].pco=color_pco_main
  }
  // rótulos dos cards (IDs 11 a 19) em cinza-azulado; nome do painel em branco-gelo
  for(sys0=11;sys0<=19;sys0++)
  {
    b[sys0].pco=36054
  }
  page_label.pco=59262
  // relógio e data copiados da Home (o firmware atualiza os componentes globais de lá)
  relogio.txt=home.time.txt
  data.txt=home.date.txt
""" + DESTAQUE + """  vis button_back,0
  button_back.font=button_back_font
  button_back.picc2=136
""")
nx = troca_bloco_y(nx, """  // Touch has ended, y
  if(tch1==0)
  {
    swipec=swipey-tch3
    // Empurrar de baixo para cima: volta para a página de onde veio
    if(swipec<-100)
    {
      if(resumo_origem>0)
      {
        page resumo_origem
      }else
      {
        page buttonpage01
      }
    }
  }
""")
for i in range(1, 9):
    nx = nx.rstrip("\n") + f"""

on card{i:02d}.down:
  swipex2=tch0  // onde o dedo encostou
  swipey2=tch1

on card{i:02d}.up:
{GUARDA}  if(sys1<=40)
  {{
    // toque (não deslize): avisa o HA, que executa a ação do card
    printh 92
    prints "localevent",0
    printh 00
    prints "entitypage01,short_click,card{i:02d}",0
    printh 00
    printh FF FF FF
  }}
"""
nx = nx.rstrip("\n") + """

on relogio_tm.timer:
  relogio.txt=home.time.txt
  data.txt=home.date.txt

on destaque_tm.timer:
  if(destaque.val!=resumo_aplicado)
  {
""" + "\n".join("  " + l if l else l for l in DESTAQUE.splitlines()) + """
  }
"""
gravar(os.path.join(PG, "entitypage01.nx"), nx)

# ------------------------------------------------------------------ Home escondida
p = os.path.join(PG, "home.nx")
gravar(p, troca(ler(p), "on home.load:\n", """on home.load:
  // Home escondida: com o HA conectado, vai direto para a página de botões
  if(api==1)
  {
    page buttonpage01
  }
"""))
print("fonte personalizada em", DST)
