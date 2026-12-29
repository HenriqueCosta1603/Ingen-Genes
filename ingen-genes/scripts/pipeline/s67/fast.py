"""z-buffer renderer in numpy (about 0.3 s a picture): same cameras as shots.py, Minecraft-like face light."""
import math
import numpy as np
from PIL import Image
from kit67 import BA, P, D
LIGHTS = [np.array(v, float) / np.linalg.norm(v) for v in ((-.5, -.75, .85), (.6, .5, .6))]      # Blender axes: x, y back, z up


def faces(m, rot={}, pos={}, k=1 / 16, kz=1.0):
    out = []; RR = D.Model._rot(*rot.get("root", (0, 0, 0))); r0 = pos.get("root", (0, 0, 0)); r0 = np.array([r0[0], -r0[1], r0[2]], float)                      # the whole animal turning (tail strikes)
    for n in m.order:
        for c in m.parts[n].cubes:
            pts = BA.corners(m, n, c, rot, pos)
            if any(rot.get("root", (0, 0, 0))) and "root" not in m.parts: pts = {e: RR @ (np.asarray(p, float) - r0) + r0 for e, p in pts.items()}
            q = {a: np.array([p[0] * k, p[2] * k * kz, -p[1] * k]) for a, p in pts.items()}
            mid = sum(q.values()) / 8
            for f, cs in P.FACE_CORNERS.items():
                ru, rv, rw, rh = P.face_rects(c.w, c.h, c.d)[f]
                a, b, d = q[cs[0]], q[cs[1]], q[cs[2]]
                out.append((a, b - a, d - a, c.uv[0] + ru, c.uv[1] + rv, rw, rh, n, c.key, mid))
    return out


def shot(fs, tex, cam, target, res=(1000, 620), ortho=None, lens=42, roll=None, bg=(190, 210, 238), ground=True, **_):
    W, H = res
    cam, tg = np.array(cam, float), np.array(target, float)
    f = tg - cam; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0]); r = np.array([1., 0, 0]) if np.linalg.norm(r) < 1e-6 else r / np.linalg.norm(r)
    if roll: r = np.array([0, 1., 0])
    u = np.cross(r, f)
    s = W / ortho if ortho else W * lens / 36
    T = np.asarray(tex.convert("RGBA")).astype(np.float32)
    img = np.zeros((H, W, 3), np.float32); img[:] = bg
    zb = np.full((H, W), 1e9, np.float32)
    ids = np.full((H, W), -1, np.int32)
    thin = [np.full((H, W), 1e9, np.float32), np.zeros((H, W, 4), np.float32)] if ((T[..., 3] > 20) & (T[..., 3] < 250)).any() else None     # glass: the nearest see-through layer is laid over what is behind it
    X, Y = np.meshgrid(np.arange(W) + .5 - W / 2, H / 2 - np.arange(H) - .5)
    if ortho is None or not (abs(f[2]) < .02):
        if ground:
            if ortho: o = cam + r * (X[..., None] / s) + u * (Y[..., None] / s); dr = f[None, None, :]
            else: o = cam; dr = f + r * (X[..., None] / s) + u * (Y[..., None] / s)
            dz = np.broadcast_to(dr[..., 2], X.shape); t = -(o[..., 2] if ortho else o[2]) / np.where(np.abs(dz) < 1e-6, 1e-6, dz)
            p = o + dr * t[..., None]; ok = (t > 0) & (np.abs(p[..., 0]) < 14) & (np.abs(p[..., 1]) < 14)
            chk = ((np.floor(p[..., 0]) + np.floor(p[..., 1])) % 2)[..., None]
            img[ok] = (np.array([134, 196, 114]) + chk * 8)[ok]; zb[ok] = t[ok]
    for i, (a, e1, e2, tu, tv, rw, rh, n, key, mid) in enumerate(fs):
        nr = np.cross(e2, e1); ln = np.linalg.norm(nr)
        if ln < 1e-9: continue
        nr = nr / ln
        if nr @ (a + (e1 + e2) / 2 - mid) < 0: nr = -nr                 # the bottom face has a mirrored uv: its winding says nothing
        if (nr @ f if ortho else nr @ (a - cam)) >= 0: continue
        cs = np.array([a, a + e1, a + e2, a + e1 + e2]) - cam
        sx, sy, sz = cs @ r, cs @ u, cs @ f
        if not ortho:
            if sz.min() < .05: continue
            sx, sy = sx / sz, sy / sz
        px, py = W / 2 + sx * s, H / 2 - sy * s
        x0, x1, y0, y1 = max(0, int(px.min())), min(W, int(px.max()) + 2), max(0, int(py.min())), min(H, int(py.max()) + 2)
        if x0 >= x1 or y0 >= y1: continue
        xx, yy = X[y0:y1, x0:x1, None] / s, Y[y0:y1, x0:x1, None] / s
        if ortho: o, d = cam + r * xx + u * yy, f
        else: o, d = cam, f + r * xx + u * yy
        den = d @ nr
        t = ((a - o) @ nr) / np.where(np.abs(den) < 1e-9, 1e-9, den) if ortho else ((a - cam) @ nr) / np.where(np.abs(den) < 1e-9, 1e-9, den)
        p = o + d * t[..., None] - a
        U, V = p @ e1 / (e1 @ e1), p @ e2 / (e2 @ e2)
        ok = (U >= 0) & (U < 1) & (V >= 0) & (V < 1) & (t < zb[y0:y1, x0:x1])
        if not ok.any(): continue
        col = T[(tv + (V * rh).clip(0, rh - 1)).astype(int), (tu + (U * rw).clip(0, rw - 1)).astype(int)]
        L = min(1.0, .46 + .62 * sum(max(0, nr @ l) for l in LIGHTS))
        if thin:
            g = ok & (col[..., 3] > 20) & (col[..., 3] < 250) & (t < thin[0][y0:y1, x0:x1]); thin[0][y0:y1, x0:x1][g] = t[g]; thin[1][y0:y1, x0:x1][g] = np.dstack([col[..., :3] * L, col[..., 3] / 255])[g]; ok &= col[..., 3] >= 250
        ok &= col[..., 3] > 127
        img[y0:y1, x0:x1][ok] = (col[..., :3] * L)[ok]; zb[y0:y1, x0:x1][ok] = t[ok]; ids[y0:y1, x0:x1][ok] = i
    if thin: g = thin[0] < zb; w = thin[1][..., 3:]; img[g] = (img * (1 - w) + thin[1][..., :3] * w)[g]
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8)); im.ids = ids
    return im


def _job(a):
    import shots
    from trex67 import fit
    tex, v, p, only = a; m, _ = fit(); fs = [q for q in faces(m) if not only or q[7] in ("head", "jaw")]
    im = shot(fs, Image.open(shots.OUT / tex), **shots.V[v]); im.save(p)


if __name__ == "__main__":
    import sys, shots
    from multiprocessing import Pool
    only = "-h" in sys.argv
    if only: sys.argv.remove("-h")
    J = [(sys.argv[1], v, shots.OUT / f"{sys.argv[2]}_{v}.png", only) for v in sys.argv[3:]]
    with Pool(min(4, len(J))) as p: p.map(_job, J)
    shots.sheet([j[2] for j in J], shots.OUT / f"{sys.argv[2]}.png")
