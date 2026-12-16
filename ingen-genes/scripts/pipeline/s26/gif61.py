"""Animated sheet: every predator runs, then attacks, at real speed.  py -3 gif61.py out.gif"""
import json, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw
import models61 as MM, far_kit as K, preview57 as V
N, DT, RUN = 36, .07, 1.2


def strip(sp):
    m, _, _ = MM.load(sp)
    tex = Image.open(K.ASSETS / f"textures/entity/{sp}/male_forest.png").convert("RGBA")
    an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"]
    run, att, out = an[f"animation.{sp}.run"], an[f"animation.{sp}.attack"], []
    z = 5.1 * 30 / max(m.parts["l_thigh"].pivot[1], 28) * (.85 if sp in ("spinosaurus", "baryonyx", "tyrannosaurus") else 1)
    for i in range(N):
        t = i * DT
        a, t = (run, t % run["animation_length"]) if t < RUN else (att, min(t - RUN, att["animation_length"]))
        im = V.frame(m, tex, a, t, 400, 250, z, -72, 0, 10)
        ImageDraw.Draw(im).text((8, 6), sp.capitalize(), fill=0)
        out.append(im)
    return out


if __name__ == "__main__":
    with Pool(8) as p:
        S = p.map(strip, list(MM.GEN)[:8])
    fr = []
    for i in range(N):
        f = Image.new("RGB", (1600, 500))
        for k, s in enumerate(S):
            f.paste(s[i], (k % 4 * 400, k // 4 * 250))
        fr.append(f.quantize(128))
    fr[0].save(sys.argv[1], save_all=True, append_images=fr[1:], duration=int(DT * 1000), loop=0)
    fr[22].convert("RGB").save(sys.argv[1].replace(".gif", ".png"))
