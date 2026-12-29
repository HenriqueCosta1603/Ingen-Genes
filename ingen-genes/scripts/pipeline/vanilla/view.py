"""Quick look at a coat on the vanilla model at rest: view([(key, image, tint, hidden parts)], yaw, pitch)."""
import numpy as np
from PIL import Image
from skin import MODELS


def view(layers, yaw=35, pitch=18, size=520, px=17, mid=(0, 11, 0), bg=(150, 186, 120)):
    a, b = np.radians(yaw), np.radians(pitch); Ry = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]); Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); R = Rx @ Ry
    out = np.zeros((size, size, 3)); out[:] = bg; Z = np.full((size, size), -1e9)
    for key, im, tint, hide in layers:
        t = np.asarray(im.convert('RGBA'), float); h, w = t.shape[:2]
        for f in MODELS[key]['faces']:
            if any(q in f['part'] for q in hide): continue
            v = np.array(f['v']); p = v[:, :3].copy(); p[:, 1] = 24 - p[:, 1]; p = p - mid; p[:, 2] *= -1; q = p @ R.T; s = np.c_[size / 2 - q[:, 0] * px, size / 2 - q[:, 1] * px]; n = np.cross(p[1] - p[0], p[2] - p[0]); n = np.abs(n / (np.linalg.norm(n) or 1))
            sh = .62 * n[0] + 1.0 * n[1] + .84 * n[2]
            if n[1] > .7 and f['n'][1] > 0: sh = .55
            for tri in ((0, 1, 2), (0, 2, 3)):
                S = s[list(tri)]; x0, y0 = np.floor(S.min(0)).astype(int).clip(0, size - 1); x1, y1 = np.ceil(S.max(0)).astype(int).clip(0, size - 1)
                if x1 <= x0 or y1 <= y0: continue
                M = np.array([[S[0, 0], S[1, 0], S[2, 0]], [S[0, 1], S[1, 1], S[2, 1]], [1, 1, 1]])
                if abs(np.linalg.det(M)) < 1e-6: continue
                yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; B = np.einsum('ij,jyx->iyx', np.linalg.inv(M), np.stack([xx + .5, yy + .5, np.ones(xx.shape)])); ins = (B >= -1e-6).all(0)
                z = np.einsum('i,iyx->yx', q[list(tri), 2], B); uv = np.einsum('ik,iyx->kyx', v[list(tri), 3:5], B); c = t[(uv[1] * h).astype(int).clip(0, h - 1), (uv[0] * w).astype(int).clip(0, w - 1)]
                sub = Z[y0:y1 + 1, x0:x1 + 1]; ok = ins & (z >= sub - 1e-3) & (c[..., 3] > 25); al = c[..., 3:] / 255; o = out[y0:y1 + 1, x0:x1 + 1]; col = c[..., :3] * np.array(tint) / 255 * sh * 1.05
                o[ok] = (o * (1 - al) + col * al)[ok]; sub[ok] = z[ok]
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def sheet(rows, path, **k):
    ims = [[view(l, y, p, **{**k, **(e or {})}) for l, y, p, e in r] for r in rows]; w = ims[0][0].width; S = Image.new('RGB', (w * max(map(len, ims)), w * len(ims)))
    for j, r in enumerate(ims):
        for i, x in enumerate(r): S.paste(x, (i * w, j * w))
    S.save(path)
