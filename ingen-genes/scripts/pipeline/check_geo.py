#!/usr/bin/env python3
"""2.0.11 QA: rebuilds every cube of <species>.geo.json the way GeckoLib 4.6 does (pivot x negated, rotation
x/y negated, rotationZYX around the pivot) and compares the 8 corners with the 2.0.10 vanilla ModelPart path
(model_dsl.world, then the renderer's (-1,-1,1) flip). Any mismatch means the export convention is wrong."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import species as S  # noqa: E402

GEO = HERE.parent.parent / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes" / "geo" / "entity"


def rot(rx, ry, rz):
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def gecko_corners(geo):
    bones = {b["name"]: b for b in geo["minecraft:geometry"][0]["bones"]}
    cache = {}

    def M(name):
        if name in cache:
            return cache[name]
        b = bones[name]
        p = np.array([-b["pivot"][0], b["pivot"][1], b["pivot"][2]])
        r = b.get("rotation", [0, 0, 0])
        R = rot(math.radians(-r[0]), math.radians(-r[1]), math.radians(r[2]))
        A = np.eye(4)
        A[:3, :3] = R
        A[:3, 3] = p - R @ p
        if "parent" in b:
            A = M(b["parent"]) @ A
        cache[name] = A
        return A

    out = {}
    for name, b in bones.items():
        for k, c in enumerate(b.get("cubes", [])):
            o, s = c["origin"], c["size"]
            x0 = -(o[0] + s[0])
            pts = []
            for X in (x0, x0 + s[0]):
                for Y in (o[1], o[1] + s[1]):
                    for Z in (o[2], o[2] + s[2]):
                        pts.append((M(name) @ np.array([X, Y, Z, 1.0]))[:3])
            out[(name, k)] = sorted(tuple(np.round(p, 3)) for p in pts)
    return out


def vanilla_corners(m):
    out = {}
    for n in m.order:
        for k, c in enumerate(m.parts[n].cubes):
            pts = [np.array([-p[0], -p[1], p[2]]) for p in m.cube_corners(n, c).values()]
            out[(n, k)] = sorted(tuple(np.round(p, 3)) for p in pts)
    return out


def main():
    bad = 0
    for f in S.ALL:
        m = f().finalize()
        geo = json.loads((GEO / f"{m.id}.geo.json").read_text(encoding="utf-8"))
        g, v = gecko_corners(geo), vanilla_corners(m)
        worst = 0.0
        for key in v:
            if key not in g:                     # 2.0.16: geo.json older than the spec (not regenerated yet)
                worst = float("inf")
                break
            a, b = np.array(g[key]), np.array(v[key])
            worst = max(worst, float(np.abs(a - b).max()))
        status = "OK" if worst < 1e-2 else "MISMATCH"
        bad += status != "OK"
        print(f"  {m.id:16s} cubes={len(v):3d} max corner error={worst:.4f}  {status}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
