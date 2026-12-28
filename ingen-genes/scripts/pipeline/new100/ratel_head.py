"""InGen Genes, head of the ratels (honey badgers), sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 0.83 cm.
Outline measured on phylopic.org 8952c22d (M. Michaud) and 71409c76 (S. Traver), both CC0. Fact (Wikipedia, Honey badger; SDZWA fact sheet): flat broad head with a short muzzle, wide brown nose, small deep-set black eyes, ears that are little more than ridges; pale crown, everything from the eyes down black."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 4.6, -5.4, 5.8), (1, 5.4, -5.8, 6.5), (6, 5.0, -5.6, 6.1), (10, 3.8, -5.0, 4.9)]
MUZ = [(9, 3.6, -4.8, 4.2), (13, 2.5, -4.5, 3.7), (16.2, 1.7, -3.9, 3.0)]
LO = [(1, -4.6, -7.6, 5.0), (7, -4.8, -7.6, 4.5), (12, -4.4, -7.0, 3.5), (15, -4.0, -6.0, 2.7)]
JAW = (0, -2.3, .8)
EAR = (3.2, .5, .2)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.66, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.64, wb=.8),
        box("nose", (5, 3, 2), (0, .1, 16.6), (12, 0, 0), "hnose"),
        *pair("cheek", (3, 7, 7), (5.6, -2.4, 3.4), (0, 4, 0), "hskin"),
        *pair("eye", (3, 3, 2), (4.85, .8, 10.0), (-6, -42, 0), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.03 * k, .2, 4.59), (0, 0, 0), fine([box(f"{s}_lid", (3, 3, 2), (0, 0, 0), (-6, -42 * k, 0), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), *pair("fang", (1, 2, 1), (1.9, -3.4 - j[1], 14.4 - j[0]), (0, 0, 0), "fang")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (0, 14 * k, 0), fine([box(f"{s}_e1", (1, 3, 4), (.3 * k, 0, 0), (0, 0, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west")
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    if r == "fang": return (226, 218, 198)
    if r == "ear": return co.black(4.6, c, face, i, j) if sf and 0 < j < rh - 1 and 0 < i < rw - 1 else co.black(2.2, c, face, i, j)
    if r == "hnose": return (74, 54, 48) if face == "top" or j == 0 else (30, 22, 22) if face == "front" and j == 1 and i in (1, rw - 2) else (56, 40, 37)
    if r == "heye":
        if face != "front": return co.black(1.4, c, face, i, j)
        a = i if q[0] < 0 else rw - 1 - i
        return (120, 110, 100) if (a, j) == (1, 0) else (10, 8, 8) if (a, j) == (1, 1) else co.black(3.4, c, face, i, j) if j == 0 else co.eye if j == 1 else co.black(4, c, face, i, j)
    if r == "hlid": return co.black(4.2, c, face, i, j)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 6 and x < 3 and c.key[:2] in ("hs", "hm"): return MOUTH
    edge = interp([(-4, 1.4), (4, 2.6), (8, 3.4), (10, 4.4)], z) + (rnd(int(z), 7) - .5) * .5                                              # the mantle begins between the eyes and passes over the ears
    if bone == "head" and y > edge and z < 9.6: return co.mantle(y - edge, c, face, i, j, x, y, z)
    return co.black(2.6 + (y + 6) * .12, c, face, i, j)
