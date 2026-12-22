"""py -3 flycmp.py <module>   old and new with the wings open (glide): from above and three quarters, same camera"""
import sys
import compare as C
from compare import *
m = {w: load(w) for w in ("old", "new")}; I = {}; r = None
for w in ("new", "old"):
    an = json.load(open(AN[w]))["animations"][f"animation.{SP}.glide"]; k, z = KK[w]; F_ = faces(m[w], *BA.pose_from_anim(an, 0), k / 16, z); P_ = np.array([f[9] for f in F_]); print(w, "span and length", np.ptp(P_, axis=0).round(2))
    if r is None: r = np.ptp(P_, axis=0).max(); c = (P_.min(0) + P_.max(0)) / 2
    im = Image.open(TX[w])
    for v, V in (("cima", dict(cam=[0, c[1], 60], target=[0, c[1], 0], ortho=r * 1.12, roll=None)), ("34", dict(cam=[-r * .62, c[1] - r * .95, c[2] + r * .42], target=[0, c[1], c[2]], lens=36))):
        if v == "cima": V["cam"][1] -= .01
        I[w, v] = shot(F_, im, **V, ground=False, res=(1000, 560))
S = Image.new("RGB", (2010, 1130), (24, 24, 28))
for a, v in enumerate(("34", "cima")):
    for b, w in enumerate(("old", "new")): S.paste(label(I[w, v], NAME[w]), (b * 1010, a * 570))
S.save(OUT / f"{MOD}_asas_abertas.png")
