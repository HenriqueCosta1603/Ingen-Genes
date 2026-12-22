"""Solves every rex animation again for the new skeleton (same generator, same timing, same speeds as 2.0.66) and writes it to ./assets."""
import json, sys
import trex as T
from kit67 import *
import far_kit as K
REAL = K.ASSETS; K.ASSETS = HERE / "assets"
import models61 as MM
m0, hip = T.fit()
K.fit_ground = lambda b, h: T.fit()
MM.GEN["tyrannosaurus"] = "trex"
(K.ASSETS / "geo/entity/tyrannosaurus.geo.json").write_text(json.dumps(G.geo_json(m0), indent=1) + "\n", encoding="utf-8")
T.build.__defaults__ = (hip,)
import gen_theropods61 as A
import re
A.DEFS = re.sub(r'(SCALE|STRETCH)\.put\("tyrannosaurus", [\d.]+F\)', r'\1.put("tyrannosaurus", 1.0F)', A.DEFS)
SP = "tyrannosaurus"


def dead(m):
    pose = {"head": -14, "jaw": 20, "neck_1": -14, "neck_2": -14, "tail_1": 4, "tail_2": 8, "tail_3": 10, "tail_4": 10}
    for s, k in (("l_", 1), ("r_", -1)): pose.update({s + "thigh": 14 * k, s + "shin": 16, s + "foot": 22, s + "toe": 24, s + "arm": 10 * k, s + "hand": 12})
    return {"animation_length": 1.0, "loop": True, "bones": {b: {"rotation": {"0": [v, 0, 0], "1": [v, 0, 0]}} for b, v in pose.items()}}


if __name__ == "__main__":
    # keep the speeds of 2.0.66: stride is a share of the hip height, the hip height in blocks changed a little
    old = {"walk": 1.77, "run": 6.64, "stalk": 1.35}
    mk = A.Maker(SP); k = 1.0587 * 1.07 * 41.4381 / (mk.H * 1.0)
    for g in old: c = list(mk.c[g]); c[1] *= k; mk.c[g] = tuple(c)
    lows = mk.make()
    if hasattr(T, "post"): T.post(mk)
    mk.A["dead"] = dead(mk.m); [mk.A["dead"]["bones"].update({b + "_lid": {"position": {"0": [0, -3.4, 0], "1": [0, -3.4, 0]}}}) for b in "lr"]
    (K.ASSETS / f"animations/entity/{SP}.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SP}.{n}": a for n, a in mk.A.items()}}, indent=1) + "\n", encoding="utf-8")
    print("m/s", {a: round(v, 2) for a, v in mk.speed.items()}, "k", round(k, 3), "hit ticks", round(mk.hit * 20, 1), "\nbelow floor", lows)
