"""InGen Genes, head of the kangaroos, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 0.89 cm.
Outline measured on the profile phylopic.org 624e3d80 (M. Scroggie) and the front view b1619eda, both CC0. Fact (UNSW Fowlers Gap guide to kangaroos, 2022; Wikipedia): the red kangaroo has a square muzzle, a white stripe
from the corner of the mouth towards the ear and a wide band of naked nose skin; the eastern grey has fine hair all over the muzzle, a narrow naked band, a pale patch between the eyes and pale tips to the ears, no stripe."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-5, 3.6, -4.6, 3.6), (0, 6.0, -5.8, 5.2), (5, 6.3, -5.6, 5.4), (9.5, 5.0, -5.0, 4.4)]
MUZ = [(8.6, 4.8, -4.6, 3.7), (14, 3.4, -4.1, 3.0), (19.6, 2.0, -3.7, 2.7)]
LO = [(1, -4.4, -7.0, 3.8), (7, -4.5, -6.7, 3.0), (13, -3.9, -5.8, 2.2), (18, -3.4, -5.0, 1.8)]
JAW = (0, -2.2, .8)
EAR = (1.7, 2.7, .2)


def ears(k, s):
    """a long leaf that stands up, its hollow turned outwards and forwards"""
    return fine([box(f"{s}_e0", (3, 3, 2), (0, .8, 0), (0, 0, 0), "ear"), box(f"{s}_e1", (5, 11, 1), (0, 7.4, .1), (0, 0, 0), "ear"), box(f"{s}_e2", (3, 3, 1), (0, 14.2, .12), (0, 0, 0), "ear", -.04)], K)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.66, wb=.8),
        box("nose", (4, 3, 2), (0, .7, 19.7), (12, 0, 0), "hnose"), box("lip", (4, 2, 2), (0, -2.3, 19.4), (-8, 0, 0), "hskin"),
        *pair("cheek", (2, 6, 8), (4.6, -2.6, 4.0), (0, 5, 0), "hskin"),
        *pair("brow", (2, 1, 5), (4.1, 4.2, 8.0), (6, -14, -16), "hskin"),
        *pair("eye", (2, 4, 4), (4.5, 2.0, 8.2), (0, -14, 0), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.02 * k, 1.0, 4.1), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 4), (0, 0, 0), (0, -14 * k, 0), "hlid", .04)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-12, 38 * k, 14 * k), ears(k, s))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); red = co.v == "desert"
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; g = co.ramp; W = co.WHITE[co.v]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x, y, z, amp); BLK = (38, 32, 31)
    if r == "ear":
        h = -q[1] * K
        if c.key.endswith("e1") and j in (0, rh - 1) and i in (0, rw - 1) and face in ("front", "back"): return None
        if c.key.endswith("e2") and j == 0 and i != 1: return None
        if face == "front": return mix(W, (214, 164, 148), .5 if 0 < i < rw - 1 else .1)                                                  # pale hair over pink skin
        if h > 12.4: return mix(W, T(5), .3) if not red else T(2.4)
        return T(3.2 if not red else 3.6)
    if r == "hnose": return (40, 32, 33) if face != "top" else (62, 52, 52)
    if r == "heye":
        if not sf: return BLK
        return (24, 17, 15) if j in (0, 3) and i in (0, 3) else (236, 230, 220) if j == 1 and i == 1 else co.eye if j == 3 or i in (0, 3) and j == 2 else (22, 15, 13)
    if r == "hlid": return T(3.4)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 7 and x < 2.6 and c.key[:2] in ("hs", "hm"): return MOUTH
    if red and z > 17.2 and y > -.6 and x < 1.9: return mix(BLK, (120, 104, 100), .25)                                                    # broad naked nose
    if bone == "jaw": return mix(W, T(5), .25)
    d = math.hypot(z - 8.2, y - 2.0)
    if d < 3.4 and x > 2.4: return mix(W, T(5.5), .3) if not red else T(4.8)                                                             # light ring
    if red:
        line = interp([(6, -.6), (17, -2.6)], z)
        if x > 1.8 and z < 18 and abs(y - (-1.7 + (12 - z) * .16)) < 1.0: return mix(W, T(6), .12)                                         # white stripe, mouth to ear
        if x > 1.4 and z > 12 and -.9 < y < 1.5: return mix(BLK, T(3), .35)                                                             # dark whisker patch over it
        if y < -2.6: return mix(W, T(5), .4)
        return T(interp([(-3, 4.6), (2, 3.8), (6, 3.0)], y))
    if z > 5 and z < 10.5 and y > 4 and x < 2.0: return T(5.2)                                                                           # pale diamond between the eyes
    if z > 12.5 and y > -.5: return mix(T(2.2), BLK, interp([(12, .1), (19, .5)], z))                                                    # hairy muzzle, darker to the tip
    if y < -2.4: return mix(W, T(5), .3)
    return T(interp([(-3, 4.6), (2, 3.6), (6, 2.7)], y))
