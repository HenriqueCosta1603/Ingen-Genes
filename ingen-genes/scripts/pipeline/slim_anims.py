#!/usr/bin/env python3
"""Drop the animation keyframes that a straight line between their neighbours already gives.

GeckoLib keeps three objects in memory for every keyframe, so millions of keys cost hundreds of MB on the client.
Every dropped key stays within TOL_ROT degrees / TOL_POS model pixels / TOL_SCALE of the original curve, on every axis.
The first and last key of a channel always stay, so loops still close.

    python3 scripts/pipeline/slim_anims.py [--check] [file ...]      default: every entity animation of the mod
Run it last, after build_geo.py or any script that writes .animation.json. Running it again changes almost nothing.
"""
import glob
import json
import os
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ANIMS = os.path.join(HERE, "../../common/src/main/resources/assets/ingen_genes/animations/entity")
TOL_ROT, TOL_POS, TOL_SCALE = 0.1, 0.02, 0.002


def plain(channel):
    """Only linear channels of plain numbers can be thinned; anything else is left alone."""
    return isinstance(channel, dict) and len(channel) > 2 and all(
        isinstance(v, list) and len(v) == 3 and all(isinstance(n, (int, float)) for n in v)
        for v in channel.values())


def slim(channel, tol):
    keys = sorted(channel, key=float)
    t = [float(k) for k in keys]
    v = [channel[k] for k in keys]
    keep = {0, len(keys) - 1}
    todo = [(0, len(keys) - 1)]
    while todo:
        a, b = todo.pop()
        worst, at = tol, None
        for i in range(a + 1, b):
            f = (t[i] - t[a]) / (t[b] - t[a])
            err = max(abs(v[a][n] + (v[b][n] - v[a][n]) * f - v[i][n]) for n in range(3))
            if err > worst:
                worst, at = err, i
        if at is not None:
            keep.add(at)
            todo += [(a, at), (at, b)]
    return {keys[i]: v[i] for i in sorted(keep)}


def run(job):
    path, check = job
    with open(path, encoding="utf-8") as f:
        text = f.read()
    data = json.loads(text)
    before = after = 0
    for anim in data["animations"].values():
        for bone in anim.get("bones", {}).values():
            for kind, channel in bone.items():
                n = len(channel) if isinstance(channel, dict) else 1
                before += n
                if plain(channel):
                    bone[kind] = slim(channel, {"rotation": TOL_ROT, "position": TOL_POS}.get(kind, TOL_SCALE))
                    n = len(bone[kind])
                after += n
    if not check and after != before:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, separators=(",", ":"))
    return before, after


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--check"]
    files = args or sorted(glob.glob(os.path.join(ANIMS, "*.animation.json")))
    with Pool() as pool:
        out = pool.map(run, [(f, "--check" in sys.argv) for f in files])
    print(f"{len(files)} files: {sum(o[0] for o in out)} -> {sum(o[1] for o in out)} keyframes")
