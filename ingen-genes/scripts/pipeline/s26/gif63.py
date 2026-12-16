"""Animated sheet of the last four: walk, run, attack, and one more of their own.  py -3 gif63.py out.gif"""
import json, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
import models61 as MM, far_kit as K, preview57 as V
N, DT = 60, .07
OWN = {"gallimimus": "eat", "oviraptor": "call", "microraptor": "display", "pachycephalosaurus": "headbutt"}


def strip(sp):
    m, _, _ = MM.load(sp)
    tex = Image.open(K.ASSETS / f"textures/entity/{sp}/male_forest.png").convert("RGBA")
    an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"]
    (_, _, z0), (_, y1, z1) = m.bounds()
    z, out = 2 * min(330 / (z1 - z0), 170 / y1), []
    for i in range(N):
        t = i * DT
        n, t = ("walk", t) if t < .9 else ("run", t) if t < 1.9 else ("attack", t - 1.9) if t < 2.8 else (OWN[sp], t - 2.8)
        a = an[f"animation.{sp}.{n}"]
        im = V.frame(m, tex, a, t % a["animation_length"] if a.get("loop") else min(t, a["animation_length"]), 900, 240, z, -72, 0, 10)
        mid = int((z0 + z1) / 2 * z / 2)
        im = im.crop((223 + mid, 0, 623 + mid, 240))
        ImageDraw.Draw(im).text((8, 6), sp.capitalize(), fill=0)
        out.append(im)
    return out


if __name__ == "__main__":
    with Pool(4) as p:
        S = p.map(strip, list(OWN))
    fr = []
    for i in range(N):
        f = Image.new("RGB", (800, 480))
        for k, s in enumerate(S):
            f.paste(s[i], (k % 2 * 400, k // 2 * 240))
        fr.append(f.quantize(128))
    fr[0].save(sys.argv[1], save_all=True, append_images=fr[1:], duration=int(DT * 1000), loop=0)
    c = Image.new("RGB", (1600, 960))
    for k, i in enumerate((16, 32, 46, 54)):
        c.paste(fr[i].convert("RGB"), (k % 2 * 800, k // 2 * 480))
    c.save(sys.argv[1].replace(".gif", ".png"))
