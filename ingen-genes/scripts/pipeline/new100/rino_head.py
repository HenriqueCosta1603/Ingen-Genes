"""InGen Genes, head of the African rhinoceroses, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 2.4 cm in the white cow.
Outline measured on phylopic.org 55b24c01 (white) and 0f140008 (black), both C. Mallet, public domain. Fact: white (Ceratotherium simum): very long head carried low, square lips as wide as the muzzle, hump on the nape, tall tube ears; black (Diceros bicornis): shorter upper lip with a pointed tip that grasps twigs, no hump, rounder ears;
both: two horns of keratin over the nose, front one to 60 cm (white) and 50 cm (black), small eyes at the sides, fringe on the ears. vb_ = white only, vf_ = black only."""
from kit67 import *
from skin import *
from niger_head import tube
from elefante_head import rod, crack
K = 2
#        z, top, bottom, half width
UP = [(-5, 12.0, -10.5, 8.0), (3, 11.4, -11, 9.0), (11, 7.6, -11, 8.4), (18, 6.4, -9.6, 7.0), (26, 6.0, -8.2, 5.6), (33, 4.4, -7.4, 5.2), (38, .6, -6.8, 4.4)]
LO = [(3, -6, -16.6, 7.0), (13, -7.0, -17, 6.6), (23, -7.6, -15.8, 5.2), (31, -7.6, -13.2, 4.2), (36.5, -7.0, -10.4, 3.8)]
JAW = (0, -4.4, 3.2)
EAR = (2.9, 5.4, -.4)
HORN = {"vb_": ([(30, 4), (31.8, 11), (31.4, 18), (29.0, 24.5), (25.4, 30)], (8, 6, 4, 2), [(20.5, 5), (20.6, 11), (19.4, 16)], (6, 4)),
        "vf_": ([(30, 4), (31.4, 10), (30.8, 16), (28.6, 21.5), (25.6, 26)], (7, 5, 3, 2), [(20.5, 5), (20.8, 12), (19.4, 19)], (6, 4))}


def add(m, parent, at, pitch):
    horns = []
    for s, (A, wa, B, wb) in HORN.items():
        for t, Q, w in (("h1", A, wa), ("h2", B, wb)):
            for i in range(len(w)):
                (z0, y0), (z1, y1) = Q[i], Q[i + 1]; L = math.hypot(z1 - z0, y1 - y0); a = math.degrees(math.atan2(z1 - z0, y1 - y0))
                horns.append(box(f"{s}{t}_{i}", (max(2, w[i] - 1), L + 1.0, w[i]), (0, (y0 + y1) / 2, (z0 + z1) / 2), (a, 0, 0), "horn", .02 * (len(w) - i), at=(i, len(w))))
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *horns,
        box("base1", (9, 4, 10), (0, 4.6, 30), (8, 0, 0), "hbase"), box("base2", (8, 3, 8), (0, 6.2, 20.4), (3, 0, 0), "hbase"),
        box("vb_lip", (13, 7, 6), (0, -4.6, 36.0), (6, 0, 0), "hlip"), box("vb_lip2", (11, 5, 7), (0, -3.2, 32.5), (0, 0, 0), "hskin"),
        box("vf_lip", (8, 7, 5), (0, -4.4, 36.6), (6, 0, 0), "hlip"), box("vf_hook", (4, 5, 3), (0, -6.4, 38.6), (-8, 0, 0), "hlip"),
        *pair("nos", (2, 3, 5), (4.9, .2, 34.6), (20, 12, 0), "hnose"),
        *pair("cheek", (3, 14, 11), (7.6, -6.0, 6), (0, 4, 0), "hskin"),
        *pair("eye", (2, 3, 4), (7.9, 1.6, 15.2), (0, 14, 0), "heye"), *pair("brow", (3, 2, 7), (7.9, 4.2, 15), (6, 14, -10), "hskin"), *pair("bag", (2, 2, 6), (7.8, -1.0, 15.2), (0, 14, 8), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.45 * k, .8, 7.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 3, 4), (0, 0, 0), (0, 14 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.86, diag=0), box("vb_chin", (9, 3, 6), (0, -8.8 - j[1], 34 - j[0]), (0, 0, 0), "hlip")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-20, -20 * k, -20 * k), fine([box(f"{s}_e1", (7, 13, 1), (0, 5.8, 0), (0, 0, 0), "ear"), *[box(f"{s}_e{n}", (1, 10, 3), (x, 4.6, 1.0), (0, 0, 0), "eside") for n, x in ((2, -2.8), (3, 2.8))]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; g = co.ramp
    T = lambda t, amp=.4: co.tone(t, c, face, i, j, x, y, z, amp)
    if r in ("ear", "eside"):
        if r == "ear" and face in ("front", "back"):
            u = abs(nx - .5) * 2; top = 1 - (u ** 2.4) * (.5 if co.v == "forest" else .75)
            if 1 - ny > top: return (52, 44, 38) if 1 - ny < top + .06 else None                             # fringe
            return mul(mix(g[2], (150, 112, 100), .35), .8 if u < .5 else 1) if face == "front" else T(3)
        return T(2.6) if r == "eside" and ny > .2 else None
    if r == "horn":
        k, n = c.at; t = (k + 1 - ny) / n; col = mix((124, 115, 101), (76, 69, 61), min(1, t * 1.2)); f = 1.06 if (i * 3 + j // 4) % 4 == 0 else .92 if rnd(i, j // 3, len(c.key)) < .25 else 1                                   # worn lengthwise fibres
        return mul(mix(col, (150, 140, 122), .4 if t > .85 else 0), f * (.9 if sf else 1))
    if r == "hbase": return mul(mix(T(2.2), (92, 84, 74), .5), .85 if (i + j) % 4 == 0 else 1)
    if r == "heye":
        if not sf: return g[1]
        return {(1, 1): (22, 17, 15), (2, 1): (30, 21, 17), (1, 0): (188, 180, 168), (2, 0): (30, 22, 18), (1, 2): co.eye, (2, 2): co.eye}.get((a, j), g[0])
    if r == "hlid": return T(1.6 if j else 2.4, .2)
    if r == "hnose": return (34, 28, 26) if sf and 1 <= j and 1 <= a <= 3 else T(2.4)
    if r == "hlip": return mul(mix(T(3.2, .3), (140, 120, 110), .3), .7 if face == "bottom" else .88 if (j + i // 3) % 4 == 0 else 1)
    if bone == "jaw" and face == "top": return MOUTH
    if face == "bottom" and bone == "head" and z > 12 and x < 3.4 and c.key.startswith("hs"): return MOUTH
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = max(0, min(1, (y - bot) / (top - bot)))
    t = interp([(0, 2.5), (.4, 2.9), (.8, 3.5), (1, 3.9)], v); e = math.hypot((z - 15.2) / 5, (y - 1.6) / 4.6)
    if sf and .8 < e < 1.7: t -= .9 if (e * 5) % 1.5 < .6 else 0                                                                   # wrinkles round the eye
    elif crack(co, x, y, z, 5.5): t -= .9
    if z < 1 and (z + y * .2) % 4 < 1: t -= .9                                                                                        # folds behind the jaw
    return co.mud(T(t), .30 * v, x, y, z)
