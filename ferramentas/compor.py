"""Recompõe as imagens do tema escuro (retrato) do NSPanel Essential a partir do mapping.yaml.
Composição das imagens em Pillow (substitui o antigo generate_images.sh), com fundo e botões trocáveis."""
import os, sys, yaml
from PIL import Image

PICS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hmi", "dev", "pics")
def compor(out_dir, fundo, trocas=None, orient="portrait", coords_novas=None):
    trocas = trocas or {}
    coords_novas = coords_novas or {}
    os.makedirs(out_dir, exist_ok=True)
    m = yaml.safe_load(open(os.path.join(PICS, "mapping.yaml"), encoding="utf-8"))
    bg = Image.open(fundo).convert("RGBA")
    feitos = {}
    for e in m:
        slot = e.get("dark")
        if slot is None:
            continue
        ob = e.get(orient, {}) or {}
        src = ob.get("src") or e.get("src")
        src = trocas.get(e["id"], src and os.path.join(PICS, src))
        if e["id"] == "background_dark":
            Image.open(fundo).convert("RGB").save(os.path.join(out_dir, f"{slot}.png")); feitos[slot] = e["id"]; continue
        if e.get("copy"):
            continue   # cópias diretas (ícones de clima etc.) não dependem do fundo
        coords, dim = coords_novas.get(e["id"], ob.get("coordinates")), ob.get("dimensions")
        if not coords or not src or not os.path.isfile(src):
            continue
        s = Image.open(src).convert("RGBA")
        can = bg.copy()
        if isinstance(coords, list):
            for c in coords:
                x, y = map(int, c.split(","))
                can.alpha_composite(s, (x, y))
            res = can
        else:
            x, y = map(int, coords.split(","))
            w, h = map(int, dim.split("x"))
            can.alpha_composite(s, (x, y))
            res = can.crop((x, y, x + w, y + h))
        res.convert("RGB").save(os.path.join(out_dir, f"{slot}.png"))
        feitos[slot] = e["id"]
    return feitos
if __name__ == "__main__":
    f = compor(sys.argv[1], sys.argv[2])
    print(len(f), "imagens")
