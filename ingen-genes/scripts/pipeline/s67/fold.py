"""lying down: legs folded under the body, knee forward beside the belly, feet flat and still (the solver can throw the knee over the back and jump)"""
from kit67 import *


def fold(mk, names=("rest", "sleep")):
    m = mk.m; P0 = ("thigh", "shin", "foot"); r0 = {b: m.parts["l_" + b].rot[0] for b in P0}
    for n in names:
        a = mk.A[n]; B = a["bones"]; T = f"{a['animation_length']:g}"; best = None

        def put(th, sh):
            ft = -82 - sum(r0.values()) - th - sh
            for s in "lr":
                B[f"{s}_thigh"]["position"] = {"0": [0, 0, 0]}
                for b, v in (("thigh", th), ("shin", sh), ("foot", ft), ("toe", -(th + sh + ft))): B[f"{s}_{b}"]["rotation"] = {"0": [v, 0, 0], T: [v, 0, 0]}
        for th in range(-90, -20, 3):
            for sh in range(20, 110, 3):
                put(th, sh); rot, pos = BA.pose_from_anim(a, 0.0)
                lo = {b: min(float(-p[1]) for c in m.parts["l_" + b].cubes for p in BA.corners(m, "l_" + b, c, rot, pos).values()) for b in (*P0, "toe")}
                e = abs(lo["toe"]) + 4 * sum(max(0, -v) for v in lo.values()) + .02 * abs(th + r0["thigh"] + 86)
                if best is None or e < best[0]: best = (e, th, sh, lo)
        put(best[1], best[2]); print(n, "legs", best)
