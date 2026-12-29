"""Small modelling kit for the new shapes of the game's own animals: boxes, some of them turned, on the bones that the game itself moves.
Everything is written as the animal stands: x to its left, Y up from the ground, z to its tail, in model pixels (16 = 1 m). Turns are in degrees, the way the game counts them:
x > 0 = nose down, a leg swings back, a tail lifts. The kit lays out the texture and writes the shape that VanillaShape.java reads."""
import json, os, math, numpy as np
import skin
OUT = os.path.join(skin.HERE, '../../../common/src/main/resources/assets/ingen_genes/shapes/')


def turn(r):
    x, y, z = np.radians(r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


class Geo:
    def __init__(s, name, width=128): s.name, s.width, s.parts, s.cubes = name, width, {}, []

    def part(s, name, at, up=None, rot=(0, 0, 0), rest=None):
        """a bone. rest = the turn at which the game leaves it standing: what hangs from it is still written as it stands"""
        s.parts[name] = dict(at=np.array(at, float), up=up, rot=rot if rest is None else rest)
        if rest is not None: s.parts[name + '_in'] = dict(at=np.array(at, float), up=name, rot=[-a for a in rest])
        return name

    def bone(s, p): return p + '_in' if p + '_in' in s.parts else p

    def box(s, name, part, lo, size, rot=None, at=None, grow=0, share=None):
        """lo = lowest corner (x, Y, z). rot turns this box alone, around at (its middle if not said). share = uses the texture of that box"""
        part = s.bone(part)
        if rot is not None:
            s.parts[name] = dict(at=np.array(at if at is not None else np.array(lo) + np.array(size) / 2., float), up=part, rot=rot); part = name
        s.cubes.append(dict(name=name, part=part, lo=np.array(lo, float), size=np.array(size, float), grow=grow, share=share)); return name

    def both(s, name, part, lo, size, rot=None, at=None, **k):
        """the same on both sides: written for the left one. A '*' in the names becomes left or right"""
        for side, m in (('left', 1), ('right', -1)):
            l = list(lo); r, a = rot, at
            if m < 0:
                l[0] = -lo[0] - size[0]
                if rot is not None: r = (rot[0], -rot[1], -rot[2])
                if at is not None: a = (-at[0], at[1], at[2])
            n = name.replace('*', side); s.box(n, part.replace('*', side), l, size, r, a, **k)

    def pair(s, name, at, up=None, **k):
        for side, m in (('left', 1), ('right', -1)): s.part(name.replace('*', side), (at[0] * m, *at[1:]), up and up.replace('*', side), **k)

    def pack(s):
        todo = [c for c in s.cubes if not c['share']]; row = {}
        for c in todo: w, h, d = c['size']; c['wh'] = (math.ceil(2 * (w + d)), math.ceil(h + d))
        sky = [0] * s.width
        for c in sorted(todo, key=lambda c: (-c['wh'][1], -c['wh'][0])):
            w, h = c['wh']; best = min((max(sky[x:x + w]), x) for x in range(s.width - w + 1)); c['uv'] = (best[1], best[0]); sky[best[1]:best[1] + w] = [best[0] + h] * w
        for c in s.cubes:
            if c['share']: c['uv'] = next(q for q in s.cubes if q['name'] == c['share'])['uv']
        s.height = 2 ** math.ceil(math.log2(max(sky))); return s

    def world(s, p):
        if p is None: return np.eye(3), np.zeros(3)
        q = s.parts[p]; R, t = s.world(q['up']); base = s.parts[q['up']]['at'] if q['up'] else np.array([0, 24., 0]); d = (q['at'] - base) * [1, -1, 1]
        return R @ turn(q['rot']), t + R @ d

    def done(s):
        s.pack(); faces = []; W, H = s.width, s.height; js = {n: dict(n=n, p=q['up'], at=[round(float(v), 4) for v in (q['at'] - (s.parts[q['up']]['at'] if q['up'] else [0, 24, 0])) * [1, -1, 1]], r=[round(math.radians(a), 5) for a in q['rot']], c=[]) for n, q in s.parts.items()}; s.solid = []
        for c in s.cubes:
            at = s.parts[c['part']]['at']; w, h, d = c['size']; g = c['grow']; o = np.array([c['lo'][0] - at[0], at[1] - c['lo'][1] - h, c['lo'][2] - at[2]]); u, v = c['uv']
            js[c['part']]['c'].append([u, v, *[round(float(k), 3) for k in o], *[float(k) for k in c['size']], g]); R, t = s.world(c['part']); a = o - g; b = o + c['size'] + g; s.solid.append((c['name'], R, t, a, b))
            V = [np.array(q) for q in ((a[0], a[1], a[2]), (b[0], a[1], a[2]), (b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2]))]
            U = (u, u + d, u + d + w, u + d + w + w, u + d + w + d, u + 2 * (d + w)); T = (v, v + d, v + d + h)
            for ids, u0, v0, u1, v1, n in (((5, 4, 0, 1), U[1], T[0], U[2], T[1], (0, -1, 0)), ((2, 3, 7, 6), U[2], T[1], U[3], T[0], (0, 1, 0)), ((0, 4, 7, 3), U[0], T[1], U[1], T[2], (-1, 0, 0)), ((1, 0, 3, 2), U[1], T[1], U[2], T[2], (0, 0, -1)), ((5, 1, 2, 6), U[2], T[1], U[4], T[2], (1, 0, 0)), ((4, 5, 6, 7), U[4], T[1], U[5], T[2], (0, 0, 1))):
                f = [[*(R @ V[i] + t), p / W, q / H, *V[i]] for i, p, q in zip(ids, (u1, u0, u0, u1), (v0, v0, v1, v1))]; faces.append(dict(part=c['name'], cube=0, n=n, v=f, bone=c['part']))
        s.js = dict(tex=[W, H], parts=list(js.values())); skin.MODELS[s.name] = dict(tex=[W, H], faces=faces, solid=s.solid); return s

    def save(s):
        os.makedirs(OUT, exist_ok=True); json.dump(s.js, open(OUT + s.name + '.json', 'w'), separators=(',', ':')); return s


def shade(S):
    """how much of the light other boxes keep away from each texel, 0 to 1"""
    P = S.P.copy(); P[..., 1] = 24 - P[..., 1]; N = S.N * [1, -1, 1]; own = np.vectorize(lambda a: a.split(':')[0], otypes=[object])(S.part); o = np.zeros(S.part.shape)
    up = np.array([0, -.6, 0])
    for name, R, t, a, b in skin.MODELS[S.key]['solid']:
        for r in (.7, 1.6, 2.8):
            L = (P + N * r + up * r - t) @ R; o += (own != name) * ((L > a) & (L < b)).all(-1) / 3.
    return np.clip(o, 0, 1)
