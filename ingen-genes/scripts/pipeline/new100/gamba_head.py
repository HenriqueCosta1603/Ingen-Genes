"""InGen Genes, head of the skunks, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 0.6 cm.
Outline measured on phylopic.org 11fa3ad4 (Mephitis) and e8073427 (Conepatus), both M. Michaud, CC0. Fact (Wikipedia, Striped skunk; Striped hog-nosed skunk): small conical head with a pointed muzzle, small round ears, small dark eyes;
the striped skunk has a thin white line from nose to forehead, the hog-nosed one none, but a long, bare, broad nose pad for rooting."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 5.0, -5.0, 5.4), (.6, 5.8, -5.4, 6.0), (5.6, 4.9, -5.2, 5.3), (9.2, 3.0, -4.6, 3.9)]
MUZ = [(8.2, 2.9, -4.4, 3.6), (12.4, 1.4, -4.1, 3.0), (16, .4, -3.6, 2.3)]
LO = [(1, -4.2, -7.0, 4.4), (6.5, -4.4, -7.0, 3.7), (11, -4.2, -6.4, 2.8), (14, -3.8, -5.6, 2.0)]
JAW = (0, -2.1, .7)
EAR = (2.35, 2.2, -.2)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.62, wb=.8),
        box("nose", (3, 3, 2), (0, -1.0, 16.6), (10, 0, 0), "hnose"), box("hg_n", (3, 3, 3), (0, -.9, 17.2), (6, 0, 0), "hnose", .25),
        *pair("cheek", (3, 6, 6), (4.8, -2.0, 2.6), (0, 6, 0), "hskin"),
        *pair("eye", (2, 3, 3), (4.2, 1.5, 7.4), (0, 22, 8), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.68 * k, .55, 3.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 3, 3), (0, 0, 0), (0, 22 * k, 8 * k), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), *pair("fang", (1, 2, 1), (1.5, -3.2 - j[1], 13.4 - j[0]), (0, 0, 0), "fang")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-6, 20 * k, -24 * k), fine([box(f"{s}_e1", (4, 3, 2), (0, .9, 0), (0, 0, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh)
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; b = lambda t: co.black(t, c, face, i, j); hog = co.v == "desert"
    if r == "fang": return (226, 218, 198)
    if r == "ear": return (70, 58, 56) if face == "front" and 1 <= i <= 2 and j >= 1 else b(2.6)
    if r == "hnose":
        n = (104, 74, 70) if hog else (52, 42, 43)
        return mul(n, .45) if face == "front" and j == 1 and i in (0, rw - 1) else mul(n, 1.25) if face == "top" or j == 0 else n
    if r == "heye":
        if face not in ("east", "west"): return b(2)
        return (150, 144, 140) if (i, j) == (1, 0) else (9, 7, 8)
    if r == "hlid": return b(3.4)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 6 and x < 3 and c.key[:2] in ("hs", "hm"): return MOUTH
    if bone == "head" and y > 0:
        if hog:
            if z < 2.4 and 1.2 < x < 4.2 and y > 3: return co.white(c, face, i, j)
        else:
            if x < .95 and 5 < z < 13.4: return co.white(c, face, i, j)                                                # the blaze
            if z < 3.2 - .4 * x + rnd(i, 5) and y > 3.4: return co.white(c, face, i, j)                                    # the cap
    if math.hypot((y - 1.5) * 1.1, z - 7.4) < 2.7 and x > 2.6: return b(4.6)
    return b(2.6 + (y + 5) * .10)
