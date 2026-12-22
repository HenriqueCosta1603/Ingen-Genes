"""py -3 lowbones.py <module>   lowest and highest reaching bones of every clip, to find what goes under the floor"""
import importlib, json, sys
from kit67 import *
M = importlib.import_module(sys.argv[1]); m, _ = M.fit(); d = json.load(open(HERE / f"assets/animations/entity/{M.SP}.animation.json"))["animations"]
for n, a in d.items():
    L = {}
    for i in range(24):
        rot, pos = BA.pose_from_anim(a, a["animation_length"] * i / 24)
        for b in m.order:
            if not m.parts[b].cubes or "lid" in b: continue
            y = min(-p[1] for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values())
            if y < L.get(b, (9e9,))[0]: L[b] = (round(float(y), 2), round(i / 24, 2))
    print(n.split(".")[-1], sorted(L.items(), key=lambda q: q[1])[:6])
