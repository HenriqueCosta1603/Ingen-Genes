"""py -3 asheet.py <module> <texture stem> out view name:t,t,t ...   (t = share of the length)"""
import json, sys, importlib
from multiprocessing import Pool
from PIL import ImageDraw
from view import *
C = {}


def job(a):
    mod, tex, v, n, t = a; M = importlib.import_module(mod)
    if mod not in C: C[mod] = (M.fit()[0], json.load(open(HERE_ / f"assets/animations/entity/{M.SP}.animation.json"))["animations"], Image.open(HERE_ / f"assets/textures/entity/{M.SP}/{tex}.png"))
    m, A, im = C[mod]; an = A[f"animation.{M.SP}.{n}"]
    V = views(m, room=getattr(M, "ROOM", 0))[v]; s = {k: (x * 1.0 if k != "res" else x) for k, x in V.items() if k in ("ortho", "lens")}
    V = {**V, **getattr(M, "SHEET", {})}
    i = shot(faces(m, *BA.pose_from_anim(an, t * an["animation_length"])), im, **{**V, **({"lens": V["lens"] * .8} if "lens" in V and v == "head" else {})}, res=(500, 310)); ImageDraw.Draw(i).text((6, 4), f"{n} {t:.2f}", fill=0); return i
HERE_ = OUT.parent

if __name__ == "__main__":
    mod, tex, out, v, *L = sys.argv[1:]
    J = [(mod, tex, v, s.split(":")[0], float(t)) for s in L for t in s.split(":")[1].split(",")]
    with Pool(4) as p: I = p.map(job, J, 2)
    c = 4; w, h = I[0].size; S = Image.new("RGB", (w * c, h * -(-len(I) // c))); [S.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; S.save(OUT / f"{out}.png")
