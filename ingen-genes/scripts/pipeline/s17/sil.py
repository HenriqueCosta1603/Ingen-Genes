"""InGen Genes 2.0.17 - software silhouette of a model (rest pose) in side / front / top view, and the IoU against
the masks of the new reference sheet (references/<sp>/sheet17/side_mask.png).  py -3 sil.py [species ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
ROOT = HERE.parent.parent.parent

VIEW = {"side": (2, 1, -1), "front": (0, 1, 1), "top": (2, 0, -1)}   # (screen-x axis, screen-y axis, x sign)


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def silhouette(m, view="side", ppu=4.0, stretch=1.0, pose=None):
    """mask (y down) of the model; model space is x, y-down, z-back"""
    ax, ay, sgn = VIEW[view]
    polys = []
    for n in m.order:
        for c in m.parts[n].cubes:
            P = m.cube_corners(n, c, pose)
            pts = []
            for p in P.values():
                X = p[ax] * (sgn if ax == 2 else 1)
                if ax == 2:
                    X = -p[2] * stretch               # forward to the right
                Y = p[ay] if ay == 1 else p[0]
                pts.append((X, Y))
            polys.append(hull(pts))
    xs = [p[0] for pl in polys for p in pl]
    ys = [p[1] for pl in polys for p in pl]
    x0, y0 = min(xs), min(ys)
    W, H = int((max(xs) - x0) * ppu) + 4, int((max(ys) - y0) * ppu) + 4
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    for pl in polys:
        d.polygon([((x - x0) * ppu + 2, (y - y0) * ppu + 2) for x, y in pl], fill=255)
    return np.asarray(img) > 127


def model(sp):
    import species as S
    return {f.__name__: f for f in S.ALL}[sp]().finalize()


def stretch_of(m):
    import build_geo as BG
    return BG.stretch(m)


if __name__ == "__main__":
    import sculptor as SC
    sps = sys.argv[1:]
    out = ROOT / "docs" / "audit" / "s17"
    out.mkdir(parents=True, exist_ok=True)
    for sp in sps:
        m = model(sp)
        sil = silhouette(m, "side", 4.0, stretch_of(m))
        ref = np.asarray(Image.open(ROOT / "references" / sp / "sheet17" / "side_mask.png")) > 127
        v, ov = SC.iou(ref, sil, norm="length")
        Image.fromarray(ov).save(out / f"{sp}_side_overlay.png")
        print(f"{sp:20s} IoU(side, new sheet) = {v:.3f}")
