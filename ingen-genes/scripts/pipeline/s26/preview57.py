"""Quick textured preview of the animations (no Blender): contact sheet PNG and animated GIF.
  py -3 preview57.py <generator module> <species> <texture> <out prefix> sheet|gif name[:frames] ..."""
import importlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import far_kit as K                       # noqa: E402
import blender_audit as BA                # noqa: E402
import paint as P                         # noqa: E402

SHADE = {"top": 1.0, "bottom": 0.55, "east": 0.85, "west": 0.85, "front": 0.75, "back": 0.7}


def frame(m, tex, an, t, w=480, hgt=330, zoom=5.4, yaw=-62, shift=0.0, elev=12):
    rot, pos = BA.pose_from_anim(an, t)
    a, e = math.radians(yaw), math.radians(elev)
    cam = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    tilt = np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]])
    V = tilt @ cam
    im = Image.new("RGB", (w, hgt), (186, 208, 236))
    d = ImageDraw.Draw(im)
    base = (w * 0.47, hgt * 0.84)
    pr = lambda p: (base[0] + (V @ p)[0] * zoom / 2, base[1] + (V @ p)[1] * zoom / 2)     # noqa: E731
    for gx in range(-6, 6):
        for gz in range(-9, 9):
            s = 16 / m.scale
            q = [np.array([x * s, 0, z * s + shift % (2 * s)]) for x, z in ((gx, gz), (gx + 1, gz), (gx + 1, gz + 1), (gx, gz + 1))]
            d.polygon([pr(p) for p in q], fill=(130, 190, 110) if (gx + gz) % 2 else (142, 203, 121))
    polys = []
    for n in m.order:
        for c in m.parts[n].cubes:
            pts, rects = BA.corners(m, n, c, rot, pos), P.face_rects(c.w, c.h, c.d)
            for face, cs in BA.FACE_CORNERS.items():
                ru, rv, rw, rh = rects[face]
                p0, p1, p2 = pts[cs[0]], pts[cs[1]], pts[cs[2]]
                u, v = (p1 - p0) / max(1, rw), (p2 - p0) / max(1, rh)
                nrm = np.cross(V @ u, V @ v)
                if nrm[2] <= 0 and False:
                    continue
                for i in range(rw):
                    for j in range(rh):
                        px = tex.getpixel((c.uv[0] + ru + i, c.uv[1] + rv + j))
                        if px[3] < 128:
                            continue
                        q = [p0 + u * i + v * j, p0 + u * (i + 1) + v * j, p0 + u * (i + 1) + v * (j + 1), p0 + u * i + v * (j + 1)]
                        k = SHADE[face]
                        polys.append(((V @ (q[0] + q[2]) / 2)[2], [pr(x) for x in q], tuple(int(x * k) for x in px[:3])))
    polys.sort(key=lambda x: x[0])
    for _, q, col in polys:
        d.polygon(q, fill=col)
    return im


if __name__ == "__main__":
    mod, sp, texn, out, kind = sys.argv[1:6]
    g = importlib.import_module(mod)
    m, _ = K.fit_ground(g.build, g.HIP)
    tex = Image.open(K.ASSETS / f"textures/entity/{sp}/{texn}.png").convert("RGBA")
    an = json.loads((K.ASSETS / f"animations/entity/{sp}.animation.json").read_text(encoding="utf-8"))["animations"]
    for spec in ([None] if kind == "sheet" else sys.argv[6:]):
        if kind == "gif":
            n, k = spec.split(":")[0], int((spec + ":16").split(":")[1])
            a = an[f"animation.{sp}.{n}"]
            T = a["animation_length"]
            fr = [frame(m, tex, a, T * i / k) for i in range(k)]
            fr[0].save(f"{out}_{n}.gif", save_all=True, append_images=fr[1:], duration=max(20, int(T * 1000 / k)), loop=0)
            continue
        rows = []
        for spec in sys.argv[6:]:
            n, k = spec.split(":")[0], int((spec + ":6").split(":")[1])
            a = an[f"animation.{sp}.{n}"]
            for i in range(k):
                im = frame(m, tex, a, a["animation_length"] * i / k, 400, 260, 4.3)
                ImageDraw.Draw(im).text((6, 4), f"{n} {i}/{k}", fill=(0, 0, 0))
                rows.append(im)
        W = 4
        s = Image.new("RGB", (400 * W, 260 * math.ceil(len(rows) / W)))
        for i, im in enumerate(rows):
            s.paste(im, (i % W * 400, i // W * 260))
        s.save(out + ".png")
