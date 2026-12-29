"""InGen Genes, head of the danios, sculpted on its own at twice the size and joined to the trunk afterwards.
Fact: small mouth that points upwards, large eye with a silvery ring, two pairs of barbels (long in Danio kyathit), gill cover with a blue sheen and a dark spot."""
from kit67 import *
from skin import *
from niger_head import tube
import peixe as PX
K = 2; AT = 15.0; JAW = (6.4, -1.5)
UP = [(-1.6, 4.5, -5.6, 3.3), (4, 3.4, -5.3, 3.1), (7.6, 2.2, -3.9, 2.6), (10.6, .9, -1.1, 1.5)]
LO = [(0, -.1, -1.5, 2.0), (3.0, -.1, -1.0, 1.7), (4.7, .3, -.4, 1.1)]
big = lambda P: [tuple(v * K for v in p) for p in P]


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*PX.stagger(tube("hd", big(UP), "hskin", diag=2, wt=.45, wb=.55, hs=.55, o=(.8, .8)), "hd", .08), *pair("eye", (2, 5, 5), (2.78 * K, .1 * K, 5.9 * K), (0, 12, -4), "heye", .1), *pair("nos", (1, 1, 1), (1.0 * K, 1.35 * K, 8.7 * K), (30, 0, 0), "nos", .1),
        *pair("barb", (1, 1, 5), (1.3 * K, -1.6 * K, 9.2 * K), (24, 158, 0), "barb", -.3), *pair("kbarb", (1, 1, 7), (1.7 * K, -2.2 * K, 7.4 * K), (34, 164, 0), "barb", -.3)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.2 * k, .1, 5.9), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 5), (0, 0, 0), (0, 12 * k, -4 * k), "hlid", .2)], K))
    m.add("jaw", "head", (0, JAW[1], JAW[0]), (0, 0, 0), fine([*PX.stagger(tube("hj", big(LO), "hjaw", wt=.95, wb=.6, hs=.8, diag=1), "hj", .07)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; _, q, (x, y, z), nr = co.place(bone, c, face, i, j, rw, rh); n = rnd(i, j, sum(map(ord, c.key)))
    baby = co.mood == "baby"
    if r == "nos": return co.ramp[0]
    if r == "barb": return mix(co.ramp[4], co.GOLD[co.v], .5)
    if r == "heye":
        if face not in ("east", "west"): return (150, 160, 160)
        d = max(abs(i - (rw - 1) / 2), abs(j - (rh - 1) / 2)); k = i if face == "east" else rw - 1 - i
        if (k, j) == (1, 1): return (236, 244, 250)
        if d < 1.6: return (12, 14, 22)
        if (i in (0, rw - 1)) and (j in (0, rh - 1)): return co.ramp[2] if not baby else (90, 100, 110)
        return mix((214, 220, 206), co.GOLD[co.v], .45 if j < 2 else .1)
    if r == "hlid": return mul((206, 208, 188), .92 + .1 * n)
    if r == "hjaw" and nr[1] > .6: return (206, 150, 140)
    return co.hide(x, y, z, nr, c, face, i, j, n, True)
