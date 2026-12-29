"""InGen Genes, head of the leaf slugs, sculpted on its own at twice the size and joined to the body afterwards (see niger_head.py).
Fact: blunt, slightly notched in front; two rolled-up feelers like a folded leaf, nearly a third as long as the body; tiny black eyes in a pale patch just behind them, hardly more than light and dark; the front corners of the foot stand out like a second pair of feelers."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
HD = [(-3, 5.6, -4.6, 6.8), (6, 6.2, -5.0, 7.4), (12, 5.0, -5.2, 7.0), (16, 2.6, -5.0, 5.4)]


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*tube("hd", HD, "hskin", diag=3, wt=.6, wb=.86, hs=.6), *pair("lip", (5, 5, 4), (2.9, -2.4, 15.6), (0, 12, 0), "hskin", .05), *pair("lobe", (8, 2, 5), (7.4, -4.6, 11), (0, -24, 6), "lobe"), *pair("eye", (2, 3, 3), (7.0, 2.6, 4.0), (0, 0, -24), "heye", .1)], K))
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_horn", "head", (1.9 * k, 2.0, 5.2), (-46, -k * 26, 0), fine([box(f"{s}_h1", (4, 4, 9), (0, 0, 3.6), (0, 0, 0), "horn"), box(f"{s}_h2", (3, 5, 7), (0, 0, 3.8), (0, 0, 0), "horn", .05)], K))
        m.add(f"{s}_horn2", f"{s}_horn", (0, 0, 3.7), (10, 0, 0), fine([box(f"{s}_h3", (3, 3, 10), (0, 0, 4.4), (0, 0, 0), "horn"), box(f"{s}_h4", (2, 2, 3), (0, 0, 9.6), (0, 0, 0), "htip")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; _, q, (x, y, z), nr = co.place(bone, c, face, i, j, rw, rh); n = rnd(i, j, sum(map(ord, c.key)))
    if r == "heye": return (236, 240, 230) if face in ("east", "west") and (i, j) == (1, 0) else (12, 12, 14)
    if r == "htip": return mul(co.TIP(), .92 + .12 * n)
    if r == "horn":
        if face == "front" and c.key.endswith("h3") is False and 0 < i < rw - 1 and 0 < j < rh - 1: return mul(co.cols()[1], .8)
        return co.flesh(2.8 + (.6 if nr[1] > 0 else 0), x, y, z, i, j, c, face, 3.0)
    if r == "lobe": return co.flesh(4.4, x, y, z, i, j, c, face, 3.0)
    d = math.hypot(z - 12.6, y - 4.1)
    if abs(nr[0]) > .3 and d < 2.0: return mul(co.PALE(), .92 + .1 * n)                                                                      # pale patch round the eye
    return co.flesh(interp([(0, 5.0), (3, 4.0), (5.5, 3.0)], y), x, y, z, i, j, c, face, 4.0)
