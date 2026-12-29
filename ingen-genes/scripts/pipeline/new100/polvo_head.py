"""InGen Genes, head of the octopus, sculpted on its own at twice the size and joined to the body afterwards (see niger_head.py).
Fact: the eyes stand out on two bumps and always keep the slit of the pupil level; golden iris; skin that can rise into horns over the eyes; no hard part but the beak, which sits underneath, between the arms."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
HD = [(-12, 15.5, -4, 11.6), (-5, 16, -6, 12.2), (2, 13, -6, 11.6), (7.5, 5.5, -6, 10.4), (10.5, -1.5, -6, 9.0)]


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*tube("hd", HD, "hskin", diag=3, wt=.55, wb=.8, hs=.6),
        *pair("bump", (9, 11, 12), (9.2, 14.6, -2.6), (0, 0, -24), "hskin"), *pair("brow", (7, 3, 10), (8.4, 20.0, -2.6), (0, 0, -30), "hskin", .1),
        *pair("horn", (2, 4, 2), (9.4, 22.6, -5.4), (-8, 0, -14), "horn"), *pair("horn2", (2, 2, 2), (9.8, 21.8, 0), (0, 0, -14), "horn", .1),
        *pair("eye", (4, 8, 9), (13.2, 14.4, -1.6), (0, 16, -16), "heye", .05)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (13.2 / K * k - .55 * k, 7.0, -.8), (0, 0, 0), fine([box(f"{s}_lid", (4, 9, 10), (0, 0, 0), (0, 16 * k, -16 * k), "hlid", .1)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; _, q, (x, y, z), nr = co.place(bone, c, face, i, j, rw, rh); n = rnd(i, j, sum(map(ord, c.key)))
    if r == "heye":
        if face not in ("east", "west"): return mul((150, 108, 40), .9 + .2 * n)
        if j in (3, 4) and 1 <= i < rw - 1: return (12, 9, 9)                                                                                # level slit
        return (250, 226, 130) if (i, j) in ((2, 1), (rw - 3, 1)) else mul((226, 178, 62) if co.v == "forest" else (206, 176, 104), 1.06 if j < 3 else .84)
    if r == "hlid": return co.skin(3.6, x, y, z, i, j, c, face, 3.0)
    if r == "horn": return co.skin(4.4, x, y, z, i, j, c, face, 3.0)
    if co.mood == "show" and "bump" in c.key and nr[0] ** 2 > .5: return (74, 36, 32)                                                      # dark ring round the eye
    if co.mood is None and math.hypot(abs(x) - 1.7, z - 1.2) < 1.0 and nr[1] > .3: return mix(co.ramp[5], (236, 214, 188), .35 + .3 * n)   # white spots between the eyes
    return co.skin(interp([(8, 4.2), (13, 3.2), (18, 2.4)], y), x, y, z, i, j, c, face, 4.0)
