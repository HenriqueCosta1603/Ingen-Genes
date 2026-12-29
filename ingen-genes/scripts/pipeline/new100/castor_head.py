"""InGen Genes, head of the beavers, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.2 cm.
Outline measured on phylopic.org be8670c2 (M. Michaud, CC0) and b3dd721e (public domain). Fact (Wikipedia, Beaver): broad heavy head on a thick neck, blunt muzzle with large round nostrils at the side, small eyes and small round ears high up,
four chisel-shaped incisors whose front is orange with iron; the lips close behind them, so they show with the mouth shut."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-5, 7.0, -6.4, 7.6), (0, 7.6, -7.0, 8.2), (5.6, 6.8, -6.4, 7.6), (10, 5.0, -5.4, 6.0)]
MUZ = [(8.6, 5.0, -5.6, 5.8), (12.4, 4.3, -5.4, 5.4), (15.6, 3.4, -5.0, 4.8)]
LO = [(1, -5.0, -9.4, 6.2), (7, -5.2, -9.6, 5.6), (11, -5.2, -9.2, 4.8), (13.8, -5.0, -8.2, 4.0)]
JAW = (0, -2.7, .6)
EAR = (3.0, 3.1, -.2)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.68, wb=.84),
        box("nose", (6, 4, 2), (0, 1.8, 15.7), (12, 0, 0), "hnose"),
        *pair("cheek", (4, 9, 8), (6.6, -2.6, 2.6), (0, 5, 0), "hskin"),
        box("tup", (4, 3, 1), (0, -6.0, 15.0), (4, 0, 0), "iron"),
        *pair("eye", (2, 3, 3), (6.75, 2.7, 7.6), (0, 14, 6), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.95 * k, 1.15, 3.75), (0, 0, 0), fine([box(f"{s}_lid", (2, 3, 3), (0, 0, 0), (0, 14 * k, 6 * k), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), box("tlo", (4, 2, 1), (0, -7.6 - j[1], 14.3 - j[0]), (-4, 0, 0), "iron")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-8, 24 * k, -26 * k), fine([box(f"{s}_e1", (4, 3, 2), (0, .8, 0), (0, 0, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh)
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; f = lambda t, a=1: co.fur(t, c, face, i, j, a)
    if r == "iron":
        if face in ("front", "top", "bottom"): return (236, 168, 84) if j == rh - 1 and rh > 1 else (176, 84, 20) if i in (1, 2) else (226, 130, 38)
        return (214, 190, 150)
    if r == "ear": return mix(co.ramp[1], (70, 52, 44), .5) if face == "front" and 1 <= i <= 2 and j >= 1 else f(1.2, .5)
    if r == "hnose": return (58, 48, 46) if face == "top" or j == 0 else (12, 9, 10) if face == "front" and j in (1, 2) and i in (0, rw - 1) or face in ("east", "west") and j in (1, 2) else (34, 27, 27)
    if r == "heye":
        if face not in ("east", "west"): return f(1.2, .3)
        a = i if face == ("east" if q[0] < 0 else "west") else rw - 1 - i
        return (176, 164, 150) if (i, j) == (1, 0) else (12, 9, 8)
    if r == "hlid": return f(1.6, .3)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 7 and x < 4 and c.key[:2] in ("hs", "hm"): return MOUTH
    if bone == "head" and c.key[:2] == "hm" and y < -3.6 and z > 11 and face in ("east", "west", "front"): return mul(co.ramp[1], .85)
    if math.hypot(x - 6.2, (y - 2.7) * 1.1, (z - 7.6) * .8) < 2.8: t = 4.7
    else: t = interp([(-9, 2.6), (-3, 3.6), (3, 3.5), (8, 2.6)], y) + (.4 if z > 11 else 0)
    return f(t, .8)
