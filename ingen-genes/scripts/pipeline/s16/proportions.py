"""Skill step 1: proportions measured on the reference mask, as fractions of the animal's length, plus a copy of
the mask as target_mask.png.   py -3 scripts/pipeline/s16/proportions.py [species ...]"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import species16 as S16   # noqa: E402


def measure(sp):
    m = S16.ALL16[sp]()
    S = m.s16
    mask = S.mask
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    L = float(x1 - x0)
    ground = S.ground

    def seg(names):
        tot = 0.0
        for n in names:
            if n in S.meta:
                pr = S.meta[n]["profile"]
                tot += (pr[-1][1] - pr[0][0])
        return round(tot / S.k / L, 3)
    hip = None
    for n in ("l_thigh", "bl_upper", "l_leg"):
        if n in S.abs:
            hip = round((S.abs[n]["P"][1] / S.k) / L, 3)
            break
    head_top = None
    if "head" in S.meta:
        b = S.abs["head"]
        top = max(t for (_, _, t, _) in S.meta["head"]["profile"])
        head_top = round(((b["P"][1] + top) / S.k) / L, 3)
    thick = []
    for k in range(10):
        x = int(round(x0 + (k + 0.5) * L / 10))
        col = np.nonzero(mask[:, x])[0]
        thick.append(round(float(col.max() - col.min()) / L, 3) if len(col) else 0.0)
    out = dict(length_px=L, height_frac=round((ground - y0) / L, 3), hip_height=hip, head_height=head_top,
               head_length=seg(["head"]), neck_length=seg([n for n in S.meta if n.startswith("neck")]),
               trunk_length=seg(["body"]),
               tail_length=seg([n for n in S.meta if n.startswith("tail_") and n[5:].isdigit()] + ["tail"]),
               thickness_10=thick)
    d = S16.REF / sp
    (d / "proportions.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    shutil.copyfile(d / "mask.png", d / "target_mask.png")
    return out


if __name__ == "__main__":
    for sp in (sys.argv[1:] or S16.ALL16):
        print(sp, measure(sp))
