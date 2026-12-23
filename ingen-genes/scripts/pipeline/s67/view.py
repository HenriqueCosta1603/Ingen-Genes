"""py -3 view.py <species module> <texture|clay> <out> views...   quick numpy renders framed from the model's own bounds"""
import importlib, sys
from pathlib import Path
from multiprocessing import Pool
from PIL import Image
from fast import *
from kit67 import HERE
OUT = HERE / "out"
CLAY = dict(claw=(235, 235, 225), tooth=(255, 255, 245), brow=(190, 120, 80), nasal=(180, 130, 95), lid=(120, 90, 80), jaw=(150, 130, 115), mouth=(120, 40, 40), tongue=(170, 80, 80))


def clay(m):
    im = Image.new("RGBA", (m.tex_w, m.tex_h)); px = im.load()
    for n in m.order:
        for c in m.parts[n].cubes:
            for f, (u, v, w, h) in P.face_rects(c.w, c.h, c.d).items():
                for i in range(w):
                    for j in range(h):
                        b = CLAY.get(c.role, (170, 150, 130)); e = .86 if i in (0, w - 1) or j in (0, h - 1) else 1
                        px[c.uv[0] + u + i, c.uv[1] + v + j] = (*[int(x * e) for x in b], 255)
    return im


def views(m, k=1 / 16, room=0):
    """room = pixels kept free ahead of the animal, for clips in which it stretches out"""
    lo, hi = (np.array(v) * k for v in m.bounds()); hi[2] += room * k; c = (lo + hi) / 2; L, Ht = hi[2] - lo[2], hi[1]     # x, y up, z forward -> Blender x, -z, y
    H = [p for n in m.order if n in ("head", "jaw") for q in m.parts[n].cubes for p in m.cube_corners(n, q).values()]
    H = np.array(H) * k; h0, h1 = H.min(0), H.max(0); hc = (h0 + h1) / 2; hc = np.array([0, hc[2], -hc[1]]); r = np.linalg.norm(h1 - h0)
    cy, cz = -c[2], Ht / 2; d = max(L, Ht * 1.8)
    q = lambda t, a, n, h=.3, l=44: dict(cam=[t[0] - n * math.sin(math.radians(a)), t[1] - n * math.cos(math.radians(a)), t[2] + n * h], target=list(t), lens=l)
    return {"side": dict(cam=[-60, cy, cz], target=[0, cy, cz], ortho=max(L * 1.06, Ht * 1.75)), "front": dict(cam=[0, -60, cz], target=[0, 0, cz], ortho=Ht * 1.75), "top": dict(cam=[0, cy, 60], target=[0, cy, 0], ortho=d * 1.06, roll=90),
            "q": q((0, cy, cz * .95), 48, d * 1.42, .16), "qb": q((0, cy, cz * .95), 132, d * 1.42, .24), "head": q(hc, 32, r * 2.7, .1), "headside": dict(cam=[-60, hc[1], hc[2]], target=list(hc), ortho=r * 1.25), "headfront": q(hc, 4, r * 2.7, .02), "low": q((0, -.3 * L / 12, Ht * .22), 50, d * .6, .2)}


def job(a):
    mod, tex, v, p = a; m = importlib.import_module(mod).fit()[0]
    im = clay(m) if tex == "clay" else Image.open(tex); im = shot(faces(m), im, **views(m)[v]); im.save(p); return p


if __name__ == "__main__":
    mod, tex, out, *vs = sys.argv[1:]; m = importlib.import_module(mod).fit()[0]; a, b = m.bounds()
    print("cubes", sum(len(p.cubes) for p in m.parts.values()), "len", round((b[2] - a[2]) / 16, 2), "h", round(b[1] / 16, 2), "w", round((b[0] - a[0]) / 16, 2), "atlas", m.tex_w, m.tex_h)
    with Pool(4) as p: F = p.map(job, [(mod, tex, v, str(OUT / f"_{out}_{v}.png")) for v in vs])
    I = [Image.open(f) for f in F]; w, h = I[0].size; S = Image.new("RGB", (w * 2, h * -(-len(I) // 2))); [S.paste(i, (n % 2 * w, n // 2 * h)) for n, i in enumerate(I)]; S.save(OUT / f"{out}.png")
