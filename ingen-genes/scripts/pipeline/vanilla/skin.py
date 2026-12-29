"""Paints coats for the animals of the game itself: only textures, on the UV of the vanilla models, at twice the resolution (32 texels a metre, as our own animals).
models.json.gz comes from DumpModels.java (the shapes and UVs of the vanilla models at rest). Nothing is taken from the vanilla pictures.
Every texel knows where on the animal it sits: x to its left, Y up from the ground, z to its tail, all in model pixels (16 = 1 m)."""
import json, gzip, os, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = json.load(gzip.open(HERE + '/models.json.gz'))
K = 2


def hexa(s): return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)


def ramp(s): return np.array([hexa(c) for c in s.split()])


def mix(a, b, t): return a + (b - a) * t


def _h(a, seed):
    a = a.astype(np.int64); n = (a[..., 0] * 374761393 + a[..., 1] * 668265263 + a[..., 2] * 2147483647 + seed * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.


def blocks(P, cell, seed=0):
    """flat blotches with square corners, rows shifted: locks of hair"""
    q = P / np.array(cell, float); row = np.floor(q[..., 1]); q = q.copy(); sh = _h(np.stack([row, row * 0, row * 0], -1), seed + 7)
    q[..., 0] += sh * 3; q[..., 2] += sh * 5; col = np.floor(q[..., 0] + 0) * 13 + np.floor(q[..., 2]); q[..., 1] += _h(np.stack([col, col * 0, col * 0], -1), seed + 9)
    return _h(np.floor(q), seed)


def noise(P, cell, seed=0):
    q = P / np.array(cell, float); i = np.floor(q); f = q - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                o = o + w * _h(i + np.array([a, b, c]), seed)
    return o


class Skin:
    def __init__(s, key, only=None, skip=()):
        s.key = key; m = MODELS[key]; s.W, s.H = m['tex'][0] * K, m['tex'][1] * K
        s.rgba = np.zeros((s.H, s.W, 4)); s.P = np.zeros((s.H, s.W, 3)); s.N = np.zeros((s.H, s.W, 3)); s.L = np.zeros((s.H, s.W, 3)); s.T = np.zeros((s.H, s.W, 2)); s.S = np.ones((s.H, s.W, 2))
        s.part = np.full((s.H, s.W), '', object); s.face = {}; s.rect = {}
        for f in m['faces']:
            p = f['part']
            if p in skip or only and p not in only: continue
            v = np.array(f['v']); u0, u1 = v[:, 3].min() * s.W, v[:, 3].max() * s.W; w0, w1 = v[:, 4].min() * s.H, v[:, 4].max() * s.H
            X0, X1, Y0, Y1 = int(round(u0)), int(round(u1)), int(round(w0)), int(round(w1)); k = (p, f['cube'], tuple(f['n'])); s.rect[k] = (X0, Y0, X1, Y1)
            if X1 <= X0 or Y1 <= Y0: continue
            uv = v[:, 3:5] * [s.W, s.H]; A = np.c_[uv, np.ones(4)]; M, *_ = np.linalg.lstsq(A, v[:, [0, 1, 2, 5, 6, 7]], rcond=None)
            yy, xx = np.mgrid[Y0:Y1, X0:X1]; g = np.stack([xx + .5, yy + .5, np.ones(xx.shape)], -1) @ M
            free = s.part[Y0:Y1, X0:X1] == ''; sl = (slice(Y0, Y1), slice(X0, X1))
            G = g[..., :3].copy(); G[..., 1] = 24 - G[..., 1]
            e = v[:, :3]; n = np.cross(e[1] - e[0], e[2] - e[0]); n = n / (np.linalg.norm(n) or 1); c = e.mean(0)
            cen = np.mean([w[:3] for h in m['faces'] if h['part'] == p and h['cube'] == f['cube'] for w in h['v']], 0); n = n if np.dot(n, c - cen) >= 0 else -n
            s.P[sl][free] = G[free]; s.L[sl][free] = g[..., 3:][free]; s.N[sl][free] = [n[0], -n[1], n[2]]
            s.T[sl][free] = np.stack([xx - X0, yy - Y0], -1)[free]; s.S[sl][free] = (X1 - X0, Y1 - Y0); q = s.part[sl]; q[free] = p + ':%d' % f['cube']; s.face.setdefault(k, sl)

    def on(s, *names):
        o = np.zeros((s.H, s.W), bool)
        for n in names: o |= np.array([[a == n or a.startswith(n + ':') or a.split(':')[0].endswith(n) and n != '' for a in r] for r in s.part])
        return o

    @property
    def box(s):
        if not hasattr(s, '_box'): s._box = np.vectorize(lambda a: a.split(':')[0], otypes=[object])(s.part)
        return s._box

    @property
    def all(s): return s.part != ''

    def put(s, m, rgb, a=255):
        s.rgba[m, :3] = np.broadcast_to(rgb, s.P.shape)[m] if np.ndim(rgb) == 3 or np.ndim(rgb) == 1 else rgb; s.rgba[m, 3] = a

    def tone(s, pal, level):
        """a level of 0 to 1 becomes one of the flat colours of the ramp"""
        return pal[np.clip((np.clip(level, 0, .9999) * len(pal)).astype(int), 0, len(pal) - 1)]

    def light(s, lo=0, hi=20, amount=.30):
        """painted light: paler above, darker under the belly and low on the legs"""
        return amount * (np.clip((s.P[..., 1] - lo) / (hi - lo), 0, 1) - .5) + .13 * s.N[..., 1]

    def fur(s, seed=0, cell=(1.5, 2.5, 1.5), a=.30, b=.16):
        return a * (blocks(s.P, cell, seed) - .5) + b * (blocks(s.P, (.5, 1., .5), seed + 3) - .5)

    def stamp(s, key, art, pal, at=(0, 0), flip=False):
        """draws letters on a face, texel by texel, as one sees it; '.' leaves what is there"""
        X0, Y0, X1, Y1 = s.rect[key]
        for j, r in enumerate(art.strip('\n').split('\n')):
            r = r.strip()
            for i, c in enumerate(r[::-1] if flip else r):
                x, y = X0 + at[0] + i, Y0 + at[1] + j
                if c == '.' or not (X0 <= x < X1 and Y0 <= y < Y1): continue
                if c == '_': s.rgba[y, x] = 0
                else: s.rgba[y, x] = [*hexa(pal[c]), 255]

    def image(s): return Image.fromarray(np.clip(s.rgba, 0, 255).astype(np.uint8), 'RGBA')


FRONT, BACK, RIGHT, LEFT, TOP, BOTTOM = (0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0)
