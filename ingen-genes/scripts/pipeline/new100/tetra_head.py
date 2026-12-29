"""InGen Genes, head of the Mexican tetra, sculpted on its own at twice the size and joined to the trunk afterwards.
Fact: the cave form has no eyes at all, skin over the sockets, a wide lower jaw with more teeth and taste buds and rows of large sense organs over the cheeks (the pale dots); the young one still has tiny eyes that waste away. The river form has large eyes and a small mouth."""
from kit67 import *
from skin import *
from niger_head import tube
import peixe as PX
K = 2; AT = 13.0; JAW = (7.6, -1.6)
UP = [(-1.6, 7.1, -6.3, 3.8), (4, 5.0, -5.2, 3.6), (8.6, 2.9, -4.0, 2.9), (12.6, .6, -1.4, 1.7)]
LO = [(0, -.2, -1.9, 2.4), (3.2, -.1, -1.3, 2.1), (5.4, .4, -.4, 1.4)]
big = lambda P: [tuple(v * K for v in p) for p in P]
EYE = (0.0, 6.6)


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*PX.stagger(tube("hd", big(UP), "hskin", diag=2, wt=.42, wb=.5, hs=.55, o=(.8, .8)), "hd", .08), *pair("eye", (2, 6, 6), (3.0 * K, .1 * K, 6.6 * K), (0, 13, -4), "heye", .1), *pair("beye", (1, 2, 2), (3.3 * K, .2 * K, 6.8 * K), (0, 13, -4), "beye", .1),
        *pair("nos", (1, 1, 2), (1.1 * K, 1.5 * K, 10.4 * K), (28, 0, 0), "nos", .1)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.4 * k, .1, 6.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 6, 6), (0, 0, 0), (0, 13 * k, -4 * k), "hlid", .2)], K))
    m.add("jaw", "head", (0, JAW[1], JAW[0]), (0, 0, 0), fine([*PX.stagger(tube("hj", big(LO), "hjaw", wt=.95, wb=.6, hs=.8, diag=1), "hj", .07), *pair("jt", (1, 1, 3), (1.15 * K, .25 * K, 4.2 * K), (0, 12, 0), "hteeth", -.2)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; _, q, (x, y, z), nr = co.place(bone, c, face, i, j, rw, rh); n = rnd(i, j, sum(map(ord, c.key))); cave = co.v == "forest"
    if r == "nos": return co.ramp[1]
    if r == "hteeth": return (244, 240, 228)
    if r == "beye": return (36, 24, 34)
    if r == "heye":
        if face not in ("east", "west"): return (150, 160, 160)
        d = max(abs(i - (rw - 1) / 2), abs(j - (rh - 1) / 2)); k = i if face == "east" else rw - 1 - i
        if (k, j) == (2, 1): return (240, 246, 250)
        if d < 1.6: return (14, 14, 20)
        if (i in (0, rw - 1)) and (j in (0, rh - 1)): return co.ramp[3]
        return (222, 178, 84) if j < 2 else (218, 222, 214)
    if r == "hlid": return mul((226, 178, 172) if cave else (190, 194, 178), .92 + .1 * n)
    if r == "hjaw" and nr[1] > .6: return (222, 130, 128)
    return co.hide(x, y, z, nr, c, face, i, j, n, True)
