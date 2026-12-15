"""Silhouette from an oblique camera (yaw about the vertical axis, then a downward look), for references drawn
in perspective (the Pteranodon panel shows its spread wings from the front-left and above). Searches the camera
that best matches the reference mask with the software silhouette.
    py -3 scripts/pipeline/s16/oblique.py <species>  -> prints the best yaw/pitch and IoU (by length)"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import sculptor as SC   # noqa: E402


def view_silhouette(m, yaw, pitch, ppu=4.0):
    """camera looking from the animal's left side (+x), turned `yaw` degrees toward the front and tilted `pitch`
    degrees down; screen x = toward the snout, screen y = up"""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, spp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    polys, xs, ys = [], [], []
    for n in m.order:
        for c in m.parts[n].cubes:
            P = []
            for q in m.cube_corners(n, c).values():
                X, Y, Z = q[0], -q[1], -q[2]                 # intuitive: x left, y up, z forward
                # yaw: rotate about y so the camera sees more of the front
                sx_ = Z * cy - X * sy                        # screen right
                depth = Z * sy + X * cy
                sy_ = Y * cp - depth * spp                   # look down: far points rise on screen... (ortho)
                P.append((sx_, sy_))
            polys.append(SC._hull(np.array(P)))
            xs += [p[0] for p in P]
            ys += [p[1] for p in P]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    W, H = int((x1 - x0) * ppu) + 2, int((y1 - y0) * ppu) + 2
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for h in polys:
        d.polygon([((a - x0) * ppu, (y1 - b) * ppu) for a, b in h], fill=255)
    return np.asarray(im) > 0


def best_camera(m, ref, yaws=range(0, 61, 5), pitches=range(0, 41, 5)):
    best = None
    for yw in yaws:
        for pt in pitches:
            sil = view_silhouette(m, yw, pt, 3.0)
            v, _ = SC.iou(ref, sil, norm="length")
            if best is None or v > best[0]:
                best = (v, yw, pt)
    return best


if __name__ == "__main__":
    import species16 as S16
    sp = sys.argv[1]
    m = S16.ALL16[sp]()
    m.finalize()
    ref = np.asarray(Image.open(S16.REF / sp / "mask.png")) > 127
    v, yw, pt = best_camera(m, ref)
    sil = view_silhouette(m, yw, pt, 4.0)
    v2, ov = SC.iou(ref, sil, norm="length")
    Image.fromarray(ov).resize((ov.shape[1] * 2, ov.shape[0] * 2), Image.NEAREST).save(HERE / "_dev" / f"{sp}_oblique.png")
    print(f"{sp}: best yaw={yw} pitch={pt} IoU(length)={v2:.3f}")
