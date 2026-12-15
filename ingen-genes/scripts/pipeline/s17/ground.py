"""2.0.17 QA: lowest point (blocks) of every animation of every species, sampled finely, including the
GeckoLib root position keys. Usage: py -3 s17/ground.py [species...]"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parent / "s16")); sys.path.insert(0, str(HERE))
import species as S                      # noqa: E402
import geckolib_export as G              # noqa: E402
import blender_audit as BA               # noqa: E402


def lows(m, anims, n=24):
    out = {}
    sc = m.scale / 16
    for name, anim in anims["animations"].items():
        L = anim["animation_length"]
        vals = []
        for k in range(n + 1):
            rot, pos = BA.pose_from_anim(anim, L * k / n)
            y = min(-p[1] for b in m.order for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values())
            vals.append(y * sc)
        out[name.split(".")[-1]] = (min(vals), max(vals))
    return out


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for f in S.ALL:
        if only and f.__name__ not in only:
            continue
        m = f().finalize()
        r = lows(m, G.make_animations(m))
        print(f"{m.id:18s} " + "  ".join(f"{k}:{v[0]:+.2f}" for k, v in r.items()))
