"""InGen Genes, head of the brown bears, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.7 cm.
Outline measured on phylopic.org 1cddcd20 (K. Caspar) and 8cab53e9 (M.-A. Allard), both CC0. Fact (San Diego Zoo fact sheet, Ursus arctos): broad head, dished face (the forehead rises steeply from the muzzle), short round ears far apart, small eyes, wide dark nose, long canines."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-5, 7.4, -6.6, 8.2), (-.5, 9.6, -7.8, 9.8), (4.6, 9.4, -7.6, 9.4), (8.6, 6.2, -6.4, 7.2)]
MUZ = [(6.8, 3.6, -5.8, 5.4), (12, 2.7, -5.6, 4.7), (16.6, 2.2, -5.0, 4.2)]
LO = [(.5, -5.6, -9.8, 6.6), (7, -5.8, -9.6, 5.3), (12, -5.4, -8.7, 4.4), (15.4, -5.0, -7.4, 3.7)]
JAW = (0, -2.8, .8)
EAR = (3.75, 4.1, -.5)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.78), *tube("hm", MUZ, "hskin", diag=1, wt=.62, wb=.8),
        box("nose", (5, 4, 2), (0, .5, 17.2), (10, 0, 0), "hnose"),
        *pair("cheek", (4, 11, 9), (7.9, -2.8, .6), (0, 6, 4), "hskin"),
        *pair("brow", (4, 2, 4), (5.0, 5.9, 7.2), (30, -14, -10), "hskin"),
        *pair("eye", (3, 3, 2), (5.3, 2.7, 9.2), (-8, -36, 0), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.28 * k, 1.15, 4.2), (0, 0, 0), fine([box(f"{s}_lid", (3, 3, 2), (0, 0, 0), (-8, -36 * k, 0), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), *pair("fang", (1, 3, 1), (3.1, -4.4 - j[1], 14.3 - j[0]), (0, 0, 0), "fang"), box("tongue", (4, 1, 10), (0, -5.2 - j[1], 9.5 - j[0]), (2, 0, 0), "tongue")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-6, -14 * k, -20 * k), fine([box(f"{s}_e1", (5, 4, 3), (0, 1.2, 0), (0, 0, 0), "ear"), box(f"{s}_e2", (3, 1, 3), (0, 3.6, 0), (0, 0, 0), "ear", -.05)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west")
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; f = lambda t, a=1: co.fur(t, c, face, i, j, a)
    if r == "fang": return (228, 218, 196)
    if r == "tongue": return TONGUE
    if r == "ear":
        if face == "front" and c.h == 4 and 1 <= i <= 3 and j >= 1: return mix(co.ramp[2], (96, 70, 58), .4) if i == 2 or j > 1 else f(1.6, .4)
        return f(2.4 if face in ("top", "front") or j == 0 else 1.7, .6)
    if r == "hnose": return (62, 52, 50) if face == "top" or j == 0 else (14, 11, 12) if face == "front" and j == 2 and i in (1, rw - 2) else (34, 28, 28)
    if r == "heye":
        if face != "front": return f(1.0, .3)
        a = i if q[0] < 0 else rw - 1 - i
        return (196, 182, 160) if (a, j) == (0, 0) else (12, 9, 8) if (a, j) in ((1, 0), (1, 1)) else co.eye if (a, j) in ((0, 1), (2, 1)) else f(.8, .2)
    if r == "hlid": return f(1.4, .3)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 7 and x < 4 and c.key[:2] in ("hs", "hm"): return MOUTH
    if bone == "head" and c.key[:2] == "hm" and y < -4.4 and face in ("east", "west", "front"): return mul(co.ramp[1], .8)                               # line of the lips
    if z > 8.6: t = 4.6 if y > .5 else 4.2                                                                                                              # paler muzzle
    elif math.hypot(x - 5.4, (y - 2.7) * 1.1, (z - 8.4) * .8) < 2.6: t = 1.5                                                                                # dark round the eye
    else: t = interp([(-9, 2.4), (-3, 3.3), (4, 4.0), (8, 3.6)], y)
    return f(t, .8)
