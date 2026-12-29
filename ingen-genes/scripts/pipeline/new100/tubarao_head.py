"""InGen Genes, head of the sharks, sculpted on its own at twice the size and joined to the trunk afterwards (see niger_head.py).
Fact: great white: pointed cone of a snout, black eye without a third lid (it rolls back when it bites), broad triangular teeth, the upper jaw comes forward out of the skull; tiger shark: short snout, blunt and wide as a shovel, large eye with a white third lid, notched teeth, long furrows at the corners of the mouth.
gw_ and ti_ cubes exist on one race only."""
from kit67 import *
from skin import *
from niger_head import tube
import peixe as PX
K = 2; AT = 38.0; JAW = (3.0, -4.6)                                      # where it joins the trunk; joint of the jaw (z, y) in the head
# z, top, bottom, half width (real size, from the joint of the head)
UP = [(-2, 11.2, -4.2, 9.5), (5, 10.0, -4.4, 9.0), (11, 8.2, -4.2, 8.0)]
WHITE = [(11, 8.2, -4.2, 8.0), (17, 6.1, -3.2, 5.9), (21.4, 4.3, -1.6, 3.9), (24.6, 2.7, .2, 2.0)]
TIGER = [(11, 8.2, -4.2, 8.0), (16, 6.6, -3.6, 7.4), (19.6, 4.4, -2.6, 6.6)]
LO = [(-1, -5.0, -10.4, 8.6), (5, -4.9, -9.4, 7.8), (10.4, -4.8, -7.8, 5.8), (13.6, -4.8, -6.6, 3.8)]
big = lambda P: [tuple(v * K for v in p) for p in P]


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*tube("hd", big(UP), "hskin", diag=2, wt=.5, wb=.86, hs=.55),
        *tube("gw_sn", big(WHITE), "hskin", diag=2, wt=.5, wb=.7, hs=.5), *tube("ti_sn", big(TIGER), "hskin", diag=2, wt=.62, wb=.86, hs=.5),
        box("roof", (13, 1, 20), (0, -8.6, 15), (0, 0, 0), "mouth"),
        *pair("gw_eye", (2, 4, 4), (15.0, 5.0, 23.4), (0, 14, -8), "heye", .2), *pair("ti_eye", (2, 5, 5), (15.4, 5.4, 25.4), (0, 10, -8), "heye", .2),
        *pair("gw_nos", (3, 1, 2), (6.4, -5.0, 36.6), (12, 30, 0), "nos", .1), *pair("ti_nos", (4, 1, 2), (7.6, -6.2, 36.0), (8, 20, 0), "nos", .1)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (6.1 * k, 2.6, 12.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 6, 6), (0, 0, 0), (0, 12 * k, -8 * k), "hlid", .1)], K))
    # the gums that slide out of the skull with the upper teeth
    m.add("upjaw", "head", (0, -3.4, 6), (0, 0, 0), fine([*pair("ug", (2, 4, 15), (9.6, .8, 3.6), (0, -20, 0), "gum"), box("ugf", (12, 4, 2), (0, .8, 12.6), (0, 0, 0), "gum", .05),
        *pair("ut", (1, 5, 16), (9.9, -3.0, 3.6), (0, -20, 0), "teeth"), box("utf", (12, 5, 1), (0, -3.0, 12.9), (0, 0, 0), "teeth"), *pair("ut2", (1, 3, 13), (8.5, -2.4, 2.8), (0, -20, 0), "teeth")], K))
    o = (JAW[0] * K, JAW[1] * K)
    m.add("jaw", "head", (0, JAW[1], JAW[0]), (0, 0, 0), fine([*PX.stagger(tube("hj", big(LO), "hjaw", o, wt=.9, wb=.6, hs=.9, diag=1), "hj", .1), box("floor", (11, 1, 18), (0, .2, 8), (0, 0, 0), "mouth", .1),
        *pair("lt", (1, 5, 16), (10.4, 1.8, 10.0), (0, -22, 0), "lteeth"), box("ltf", (10, 5, 1), (0, 1.8, 18.6), (0, 0, 0), "lteeth"), *pair("lt2", (1, 3, 13), (8.8, 1.2, 9.0), (0, -22, 0), "lteeth")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; _, q, (x, y, z), nr = co.place(bone, c, face, i, j, rw, rh); n = rnd(i, j, sum(map(ord, c.key)))
    if r in ("teeth", "lteeth"):
        if face in ("top", "bottom"): return None
        if (rw if face in ("east", "west", "front", "back") else 0) < 2: return None
        down = j if r == "teeth" else rh - 1 - j; k = (i + (2 if "2" in c.key else 0)) % 5                                               # broad triangles five texels wide, points away from the gum
        if not ((1, 1, 1, 1, 1), (1, 1, 1, 1, 1), (0, 1, 1, 1, 0), (0, 1, 1, 1, 0), (0, 0, 1, 0, 0))[max(0, down + 5 - rh)][k]: return None
        return mul((246, 244, 234), 1.0 if k == 2 else .88)
    if r == "gum": return mul((196, 118, 118), .9 + .16 * n)
    if r == "mouth": return mul((150, 62, 66), .85 + .2 * n)
    if r == "nos": return (26, 24, 28)
    if r == "heye":
        if face not in ("east", "west"): return mul(co.ramp[2], .9)
        if co.v == "forest": return (62, 70, 86) if (i, j) in ((1, 1), (rw - 2, 1)) else (10, 11, 14)
        e = i in (0, rw - 1) or j in (0, rh - 1)
        if e: return mul((186, 184, 158), .9 + .1 * n)
        return (92, 98, 92) if (i, j) in ((1, 1), (rw - 2, 1)) else (9, 10, 11)
    if r == "hlid": return mul((214, 214, 206), .92 + .1 * n)
    if r == "hjaw" and nr[1] > .6: return mul((150, 62, 66), .85 + .2 * n)
    if r == "hskin" and nr[1] < -.75 and z < 53 and abs(x) < 6.4 and y > 9: return mul((150, 62, 66), .8 + .2 * n)
    return co.hide(x, y, z, nr, c, face, i, j, n)
