"""Kit das maquinas (2.0.68): cubos por osso + pintor pixel-art 1 texel = 1 pixel do modelo.

Espaco do modelo: x = direita de quem olha a frente, y = cima, z = para quem olha (frente = +z), em pixels
(16 = 1 bloco), origem no centro do chao. `save()` grava <id>.json (previa) e <id>.png + <id>_glow.png.
"""
import json, math, random
import numpy as np
from PIL import Image

FACES = ("f", "b", "r", "l", "t", "d")  # frente, tras, direita, esquerda, topo, baixo


def hexs(s):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]


# rampas escuro -> claro, com desvio de matiz (sombra fria, luz quente)
RAMP = {
    "ochre": hexs("4a2c14 70431a 98611c bd8223 d79f34 ecbd57 f8d886"),
    "iron": hexs("131216 1e1d22 2b2a30 3a3940 4c4b52 63626a 84838a"),
    "steel": hexs("2c2d33 42444b 5a5d64 757980 92969c b0b3b6 d2d3d0"),
    "rust": hexs("2e1712 4a2417 6b341b 8c4a22 ab6230 c68045 dba066"),
    "wood": hexs("2a1a10 3f2817 573820 6f4a2b 876038 a0774a b99062"),
    "brass": hexs("3c2510 5f3f17 87601f af842d cfa642 e8c765 f9e79c"),
    "red": hexs("33090c 560f12 7f1919 a62822 c94232 e26a4c f39c78"),
    "bone": hexs("6b5a44 8d795c ab9675 c6b391 dccbaa ecdfc4 f8f0de"),
    "rubber": hexs("0c0b0d 141316 1d1c20 28262b 343238 434148 56545c"),
    "stone": hexs("35322f 4a4642 5e5a54 736e67 88837a 9e998f b6b1a6"),
    "enamel": hexs("0e2422 153632 1d4a44 2a625a 3f7d73 62998d 93bcae"),
}


def value_noise(w, h, cell, rng):
    gw, gh = int(w / cell) + 3, int(h / cell) + 3
    g = rng.random((gh, gw))
    oy, ox = rng.random(2)
    y = np.arange(h)[:, None] / cell + oy
    x = np.arange(w)[None, :] / cell + ox
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = y - yi, x - xi
    a = g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx
    b = g[yi + 1, xi] * (1 - fx) + g[yi + 1, xi + 1] * fx
    return a * (1 - fy) + b * fy


class Tex:
    """Tela de uma face. L = nivel na rampa (float), depois vira cor; decalques pintam por cima."""

    def __init__(self, w, h, ramp, rng, base=3.0, noise=1.0, cell=3.0):
        self.w, self.h, self.rng = w, h, rng
        self.ramp = np.array(RAMP[ramp], float)
        self.L = base + (value_noise(w, h, cell, rng) - .5) * 2 * noise
        self.rgb = None
        self.a = np.full((h, w), 255, np.uint8)
        self.g = np.zeros((h, w, 4), np.uint8)

    def edges(self, hi=1.2, lo=1.2):
        w, h = self.w, self.h
        if h > 2:
            self.L[0, :] += hi
            self.L[-1, :] -= lo
        if w > 2:
            self.L[:, 0] += hi * .45
            self.L[:, -1] -= lo * .55
        return self

    def bake(self):
        i = np.clip(np.round(self.L), 0, len(self.ramp) - 1).astype(int)
        self.rgb = self.ramp[i]
        return self

    def px(self, x, y, c, glow=False):
        if 0 <= x < self.w and 0 <= y < self.h:
            c = hexs(c)[0] if isinstance(c, str) else c
            self.rgb[y, x] = c
            self.a[y, x] = 255
            if glow:
                self.g[y, x] = (*c, 255)

    def rect(self, x, y, w, h, c, glow=False):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, c, glow)

    def mix(self, x, y, ramp, lvl, k=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            c = np.array(RAMP[ramp][int(np.clip(round(lvl), 0, 6))], float)
            self.rgb[y, x] = self.rgb[y, x] * (1 - k) + c * k


def paint(mat, w, h, face, rng):
    R = rng
    if mat == "none":
        t = Tex(w, h, "iron", R).bake()
        t.a[:] = 0
        return t
    if mat == "ochre":  # tinta de maquina gasta: lascas mostram ferro e ferrugem nas bordas
        t = Tex(w, h, "ochre", R, 3.6 if face != "d" else 2.2, .8, 4)
        t.edges(1.3, 1.5)
        if face in "fbrl":
            t.L -= np.linspace(0, .9, h)[:, None]
        t.bake()
        n = value_noise(w, h, 2.2, R)
        yy, xx = np.mgrid[0:h, 0:w]
        e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
        chip = (n > .80) & (e <= 1) & (min(w, h) > 3)
        for y, x in zip(*np.where(chip)):
            t.mix(x, y, "rust", 1.6 + 2 * n[y, x])
        if min(w, h) >= 5 and face in "fbrl":
            for _ in range(max(1, w // 7)):  # escorrido de ferrugem
                x, y0, L = R.integers(1, w - 1), R.integers(1, max(2, h // 2)), R.integers(2, max(3, h // 2 + 1))
                for k in range(L):
                    if y0 + k < h - 1:
                        t.mix(x, y0 + k, "rust", 3, .55 * (1 - k / L))
        return t
    if mat in ("iron", "steel", "brass", "red", "enamel", "rust"):
        t = Tex(w, h, mat, R, 3.0 if face != "d" else 1.8, .75, 3.5)
        t.edges(1.5, 1.2)
        if mat == "steel":
            t.L += .5
        if mat in ("steel", "brass") and min(w, h) > 3:
            for k in range(-h, w, 9):  # brilho diagonal
                for y in range(1, h - 1):
                    x = k + y + 3
                    if 0 < x < w - 1:
                        t.L[y, x] += .7
        t.bake()
        if mat in ("steel", "iron") and min(w, h) > 2:
            n = value_noise(w, h, 2.4, R)
            for y, x in zip(*np.where(n > .9)):
                t.mix(x, y, "rust", 2.6, .75)
        return t
    if mat == "wood":
        t = Tex(w, h, "wood", R, 3, .4, 3)
        horiz = w >= h
        n = h if horiz else w
        for k in range(n):
            v = R.normal(0, .55)
            m = w if horiz else h
            line = v + np.repeat(R.normal(0, .5, m // 3 + 1), 3)[:m]
            if horiz:
                t.L[k, :] += line
            else:
                t.L[:, k] += line
        t.edges(1, 1.2)
        return t.bake()
    if mat == "bone":
        return Tex(w, h, "bone", R, 3.7, 1.1, 1.6).edges(.8, 1).bake()
    if mat == "powder":
        t = Tex(w, h, "bone", R, 4.2, 1.6, 1.1)
        return t.bake()
    if mat == "stone":
        return Tex(w, h, "stone", R, 3, 1.2, 2.2).edges(1, 1.2).bake()
    if mat == "rubber":
        return Tex(w, h, "rubber", R, 2.6, .5, 2).edges(1, .8).bake()
    if mat == "hazard":
        t = Tex(w, h, "ochre", R, 4.2, .6, 3).edges(.8, 1).bake()
        for y in range(h):
            for x in range(w):
                if ((x + y) // 3) % 2:
                    t.mix(x, y, "iron", 1.5 + R.random())
        return t
    if mat == "glass":
        t = Tex(w, h, "steel", R, 5, .3, 4).bake()
        t.rgb[:] = (196, 226, 220)
        t.a[:] = 38
        t.a[0, :] = t.a[-1, :] = 120
        t.a[:, 0] = t.a[:, -1] = 110
        for y in range(1, h - 1):
            for k in (2, 3):
                if k < w - 2 and 1 < y < h * .7:
                    t.a[y, k] = 120 if k == 2 else 80
        return t
    raise KeyError(mat)


class Model:
    def __init__(self, id, seed=7):
        self.id, self.bones, self.cubes, self.anims = id, [], [], {}
        self.rng = np.random.default_rng(seed)

    def bone(self, name, pivot, parent=None, rot=(0, 0, 0)):
        self.bones.append(dict(name=name, pivot=list(pivot), parent=parent, rot=list(rot)))
        return name

    def box(self, bone, frm, to, mat, rot=(0, 0, 0), pivot=None, art=None, faces=None, skip=""):
        """art: {face: funcao(Tex)}; faces: {face: material}; skip: faces escondidas."""
        frm, to = [min(a, b) for a, b in zip(frm, to)], [max(a, b) for a, b in zip(frm, to)]
        pivot = pivot or [(a + b) / 2 for a, b in zip(frm, to)]
        self.cubes.append(dict(bone=bone, frm=frm, to=to, mat=mat, rot=list(rot), pivot=list(pivot),
                               art=art or {}, faces=faces or {}, skip=skip))

    def disc(self, bone, c, r, z0, z1, mat, art=None, n=2):
        """disco de eixo z feito de n*2 cubos girados (octogono com n=2)."""
        s = r * math.tan(math.pi / (4 * n))
        for k in range(2 * n):
            a = k * 90 / n
            e = .02 * k
            self.box(bone, (c[0] - r, c[1] - s, z0 + e), (c[0] + r, c[1] + s, z1 - e if z1 - z0 > .2 else z1 + e), mat,
                     rot=(0, 0, a), pivot=(c[0], c[1], (z0 + z1) / 2), art=art if k == 2 * n - 1 else None)

    def save(self, out):
        faces = []
        for ci, c in enumerate(self.cubes):
            sx, sy, sz = [max(1, math.ceil(b - a - .05)) for a, b in zip(c["frm"], c["to"])]
            dims = dict(f=(sx, sy), b=(sx, sy), r=(sz, sy), l=(sz, sy), t=(sx, sz), d=(sx, sz))
            c["uv"] = {}
            for f in FACES:
                if f in c["skip"]:
                    continue
                w, h = dims[f]
                t = paint(c["faces"].get(f, c["mat"]), w, h, f, self.rng)
                if f in c["art"]:
                    c["art"][f](t)
                faces.append((h, w, ci, f, t))
        faces.sort(key=lambda q: (-q[0], -q[1]))
        for S in (64, 128, 256, 512):
            x = y = row = 0
            ok, pos = True, []
            for h, w, ci, f, t in faces:
                if x + w > S:
                    x, y, row = 0, y + row, 0
                if y + h > S:
                    ok = False
                    break
                pos.append((x, y))
                x += w
                row = max(row, h)
            if ok:
                break
        A, G = np.zeros((S, S, 4), np.uint8), np.zeros((S, S, 4), np.uint8)
        for (h, w, ci, f, t), (x, y) in zip(faces, pos):
            A[y:y + h, x:x + w, :3] = np.clip(t.rgb, 0, 255)
            A[y:y + h, x:x + w, 3] = t.a
            G[y:y + h, x:x + w] = t.g
            self.cubes[ci]["uv"][f] = [x, y, w, h]
        Image.fromarray(A).save(f"{out}/{self.id}.png")
        Image.fromarray(G).save(f"{out}/{self.id}_glow.png")
        js = dict(id=self.id, size=S, bones=self.bones, anims=self.anims,
                  cubes=[{k: c[k] for k in ("bone", "frm", "to", "rot", "pivot", "uv")} | dict(glass=c["mat"] == "glass") for c in self.cubes])
        json.dump(js, open(f"{out}/{self.id}.json", "w"))
        print(self.id, len(self.cubes), "cubos", len(self.bones), "ossos, textura", S)
