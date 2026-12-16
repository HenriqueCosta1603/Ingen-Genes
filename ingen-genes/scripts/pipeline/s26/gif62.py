"""Animated sheet: every four-legged plant-eater walks, runs, then defends itself.  py -3 gif62.py out.gif"""
import json, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
import models61 as MM, far_kit as K, preview57 as V
import blender_audit as BA
N, DT, WALK, RUN = 48, .07, 1.0, 2.0


def strip(sp):
    m, _, _ = MM.load(sp)
    tex = Image.open(K.ASSETS / f"textures/entity/{sp}/male_forest.png").convert("RGBA")
    an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"]
    walk, run, att = (an[f"animation.{sp}.{n}"] for n in ("walk", "run", "attack"))
    (_, _, z0), (_, y1, z1) = m.bounds()
    z, out = 2 * min(330 / (z1 - z0), 170 / y1), []
    for i in range(N):
        t = i * DT
        a, t = (walk, t % walk["animation_length"]) if t < WALK else (run, t % run["animation_length"]) if t < RUN else (att, min(t - RUN, att["animation_length"]))
        spin = a["bones"]["root"].get("rotation")
        im = V.frame(m, tex, a, t, 900, 240, z, -72 - (BA.sample(spin, t)[1] if spin else 0), 0, 10)
        mid = int((z0 + z1) / 2 * z / 2)
        im = im.crop((223 + mid, 0, 623 + mid, 240))
        ImageDraw.Draw(im).text((8, 6), sp.capitalize(), fill=0)
        out.append(im)
    return out


if __name__ == "__main__":
    with Pool(7) as p:
        S = p.map(strip, list(MM.GEN)[8:15])
    fr = []
    for i in range(N):
        f = Image.new("RGB", (1600, 480), (186, 208, 236))
        for k, s in enumerate(S):
            f.paste(s[i], (k % 4 * 400, k // 4 * 240))
        fr.append(f.quantize(128))
    fr[0].save(sys.argv[1], save_all=True, append_images=fr[1:], duration=int(DT * 1000), loop=0)
    c = Image.new("RGB", (1600, 1440))
    for k, i in enumerate((20, 33, 35)):
        c.paste(fr[i].convert("RGB"), (0, 480 * k))
    c.save(sys.argv[1].replace(".gif", ".png"))
