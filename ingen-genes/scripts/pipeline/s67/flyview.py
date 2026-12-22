"""py -3 flyview.py <module> <texture stem> out anim:t ...   wings open: top, below and three quarters, framed on the pose"""
import json, sys, importlib
from view import *
mod, tex, out, *L = sys.argv[1:]; M = importlib.import_module(mod); m = M.fit()[0]; A = json.load(open(OUT.parent / f"assets/animations/entity/{M.SP}.animation.json"))["animations"]; im = Image.open(OUT.parent / f"assets/textures/entity/{M.SP}/{tex}.png"); I = []
for s in L:
    n, t = s.split(":"); an = A[f"animation.{M.SP}.{n}"]; F_ = faces(m, *BA.pose_from_anim(an, float(t) * an["animation_length"])); P_ = np.array([f[9] for f in F_]); c = (P_.min(0) + P_.max(0)) / 2; r = np.ptp(P_, axis=0).max()
    for v in (dict(cam=[0, c[1], 60], target=[0, c[1], 0], ortho=r * 1.15, roll=90), dict(cam=[-r * .8, c[1] - r * 1.0, c[2] + r * .55], target=[0, c[1], c[2]], lens=38), dict(cam=[-r * .7, c[1] - r * .9, c[2] - r * .5], target=[0, c[1], c[2]], lens=38), dict(cam=[0, -60, c[2]], target=[0, 0, c[2]], ortho=r * 1.15)): I.append(shot(F_, im, **v, ground=False))
S = Image.new("RGB", (2000, 620 * (len(I) // 2))); [S.paste(i, (k % 2 * 1000, k // 2 * 620)) for k, i in enumerate(I)]; S.save(OUT / f"{out}.png")
