"""py -3 qa.py <module>: bones, animations, lowest point, joint jumps, unpainted texels - against what the mod loads today"""
import json, sys, importlib
from kit67 import *
from multiprocessing import Pool
from PIL import Image
RES = HERE / "antes/assets"                       # the mod as it was in 2.0.66


def low(a):
    mod, n = a; M = importlib.import_module(mod); m = M.fit()[0]; an = json.load(open(HERE / f"assets/animations/entity/{M.SP}.animation.json"))["animations"][n]; T = an["animation_length"]; lo, jump, prev = 9, (0, ""), None
    for k in range(25):
        r, p = BA.pose_from_anim(an, T * k / 24); lo = min(lo, min(-q[1] for b in m.order for c in m.parts[b].cubes for q in BA.corners(m, b, c, r, p).values()))
    for b, ch in an["bones"].items():
        K = sorted((float(t), v) for t, v in ch.get("rotation", {}).items())
        for (t0, v0), (t1, v1) in zip(K, K[1:]): jump = max(jump, (max(abs(x - y) for x, y in zip(v0, v1)), b))
    return n.split(".")[-1], round(float(lo), 2), jump


if __name__ == "__main__":
    mod = sys.argv[1]; M = importlib.import_module(mod); m, h = M.fit(); g = lambda p: json.load(open(p, encoding="utf-8"))
    B = lambda d: {b["name"]: b.get("parent") for b in d["minecraft:geometry"][0]["bones"]}
    OLD = (RES / f"geo/entity/{M.SP}.geo.json").exists()                                   # a species the mod has never had is checked against the Gallimimus: same bones, same clips
    if not OLD: RES, M_SP = PIPE.parents[1] / "common/src/main/resources/assets/ingen_genes", "gallimimus"
    else: M_SP = M.SP
    o, n = B(g(RES / f"geo/entity/{M_SP}.geo.json")), B(g(HERE / f"assets/geo/entity/{M.SP}.geo.json"))
    print("bones missing or re-parented:", {b for b in o if b not in n or n[b] != o[b]}, "| new:", set(n) - set(o))
    A = g(HERE / f"assets/animations/entity/{M.SP}.animation.json")["animations"]; O = {k.replace(M_SP, M.SP): v for k, v in g(RES / f"animations/entity/{M_SP}.animation.json")["animations"].items()}
    print("animations missing:", set(O) - set(A), "| length changed:", {k for k in O if OLD and k in A and abs(O[k]["animation_length"] - A[k]["animation_length"]) > .01})
    U = {}
    for b in m.order:
        for c in m.parts[b].cubes:
            for f, (u, v, w, hh) in P.face_rects(c.w, c.h, c.d).items():
                for i in range(w):
                    for j in range(hh): U.setdefault((c.uv[0] + u + i, c.uv[1] + v + j), set()).add(c.key)
    print("uv overlaps:", sum(len(s) > 1 for s in U.values()))
    for t in sorted((HERE if M_SP != M.SP else RES).glob(f"{'assets/' if M_SP != M.SP else ''}textures/entity/{M.SP}/*.png")):
        q = HERE / f"assets/textures/entity/{M.SP}/{t.name}"; im = Image.open(q).load(); e = {next(iter(s)) for p, s in U.items() if im[p][3] == 0} - {c.key for b in m.order for c in m.parts[b].cubes if c.role in getattr(M, "CUTOUT", ())}; print(t.name, "ok" if q.exists() else "MISSING", "unpainted:", sorted(e))
    with Pool(5) as p:
        for r in p.imap(low, [(mod, k) for k in A]): print(*r)
