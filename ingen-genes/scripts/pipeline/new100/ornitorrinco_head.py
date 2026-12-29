"""InGen Genes, head of the platypus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Fact (australian.museum, Wikipedia, Platypus): soft leathery bill, dark blue-grey above and pale, pinkish below, with rows of pores that feel touch and electricity; a loose shield of the same skin turns up over the forehead and one hangs over the throat;
nostrils on top near the tip; small eyes and the ear hole share one furrow, which shuts under water; a pale patch before the eye. No teeth, horny plates instead."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-3, 5.6, -4.8, 8.2), (2, 5.8, -4.6, 8.4), (8, 4.6, -3.8, 7.0), (11.6, 2.8, -2.6, 5.2)]
JAW = (0, -1.6, 2.4)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.76),
        box("shield", (12, 3, 1), (0, 3.3, 10.7), (-58, 0, 0), "shield"), box("shield2", (8, 2, 1), (0, 4.5, 8.9), (-62, 0, 0), "shield"),
        box("bill1", (10, 3, 6), (0, 1.0, 13.6), (6, 0, 0), "bill", .1), box("bill2", (12, 2, 7), (0, .3, 18.6), (2, 0, 0), "bill"), box("bill3", (10, 2, 2), (0, .05, 22.6), (0, 0, 0), "bill", -.1), box("ridge", (4, 1, 8), (0, 1.9, 16.4), (7, 0, 0), "bill", .1),
        *pair("eye", (2, 3, 3), (6.9, 2.5, 7.4), (0, 14, 12), "heye", .05)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.32 * k, 1.25, 3.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 3, 3), (0, 0, 0), (0, 14 * k, 12 * k), "hlid", .1)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([box("hj1", (9, 2, 8), (0, -3.6 - j[1], 9.0 - j[0]), (-14, 0, 0), "hjaw"), box("chin", (12, 1, 3), (0, -3.0 - j[1], 11.0 - j[0]), (24, 0, 0), "shield"), box("jb1", (9, 1, 8), (0, -1.5 - j[1], 15.2 - j[0]), (-3, 0, 0), "jbill"), box("jb2", (8, 1, 3), (0, -1.2 - j[1], 20.4 - j[0]), (0, 0, 0), "jbill")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); B = co.BILL[co.v]; n = rnd(i, j, sum(map(ord, c.key)))
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    if r in ("bill", "jbill"):
        under = nr[1] < -.5
        if r == "bill" and under or r == "jbill" and face == "top": return (150, 96, 92)
        if r == "jbill": return mul((206, 164, 150), .90 + .14 * n) if n < .88 else (120, 104, 108)                                     # pale and blotched below
        if face == "top" and c.key == "bill3" and j == 0 and i in (3, rw - 4): return (18, 18, 22)                                      # nostrils
        t = 1.06 if nr[1] > .5 else .82
        if nr[1] > .5 and (i + 2 * j) % 5 == 0: return mul(B, .80)                                                                      # pores in rows
        return mul(B, t * (.95 + .1 * n))
    if r == "shield": return mul(B, (.86 if j % 2 else 1.02) + .08 * n) if bone == "head" else mul((196, 150, 138), .9 + .12 * n)
    if r == "heye":
        if face not in ("east", "west"): return co.fur(1.2, c, face, i, j, .3)
        return (190, 186, 180) if (i, j) == (1, 0) else (14, 11, 10)
    if r == "hlid": return co.fur(1.4, c, face, i, j, .3)
    if bone == "jaw": return mul(co.BELLY[co.v], .92 + .12 * n)
    if math.hypot(x - 6.0, (y + .6) * 1.3, z - 9.6) < 1.9: return mul((222, 200, 158), .92 + .1 * n)                                        # the pale patch before the eye
    if z < 5 and 1.6 < y < 3.4 and x > 7 and nr[0] ** 2 > .3: return co.ramp[0]                                                           # furrow of the ear
    return mul(co.BELLY[co.v], .85 + .1 * n) if y < -2.8 else co.fur(interp([(-3, 3.6), (0, 2.6), (5, 2.0)], y), c, face, i, j, .8)
