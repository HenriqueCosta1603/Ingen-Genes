"""InGen Genes, head of the pangolins, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 0.63 cm.
Outline measured on phylopic.org edf21703 (T. M. Keesey, walking upright) and f628f6fe (S. Traver), both CC0, only to take measurements. Fact (Wikipedia, Ground pangolin, White-bellied pangolin): a small cone without
teeth, scales on the crown down to between the eyes, bare face, ears that are only slits, and a sticky tongue of 25 to 70 cm."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-5, 5.2, -4.8, 5.6), (1, 5.0, -4.8, 5.2), (7, 3.6, -4.1, 3.9)]
MUZ = [(6.4, 3.6, -3.9, 3.6), (12, 2.2, -3.2, 2.5), (17, 1.0, -2.5, 1.8)]
LO = [(2, -4.0, -5.6, 3.2), (9, -3.6, -4.9, 2.2), (15.6, -2.4, -3.5, 1.5)]
JAW = (0, -1.9, .6)
PIECES, LONG = 5, 4.4                                     # the tongue: threads one inside the other, each comes out this far (px)


def add(m, parent, at, pitch=0):
    pl = lambda n, x, z, y, rx, rz, w=4, l=6: box(f"cr{n}", (w, 1, l), (x, y, z), (rx, 0, rz), "scale", .02 * (int(n[0]) % 3), row=int(n[0]))
    m.add("head", parent, at, (pitch, 0, 0), fine([*tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.66, wb=.8), box("nose", (3, 3, 2), (0, -.5, 17.2), (10, 0, 0), "hnose"),
        *[pl(f"0{i}", x, -4.2, 5.7 - abs(x) * .22, 4, -x * 6) for i, x in enumerate((-3.4, 0, 3.4))], *[pl(f"1{i}", x, .2, 5.3 - abs(x) * .22, 12, -x * 6) for i, x in enumerate((-4.4, -1.5, 1.5, 4.4))], *[pl(f"2{i}", x, 4.4, 4.7 - abs(x) * .22, 17, -x * 6, 3, 5) for i, x in enumerate((-2.6, 0, 2.6))], pl("3a", 0, 8.4, 3.8, 17, 0, 3, 5),
        *pair("ear", (1, 4, 2), (5.3, -.6, -1.0), (0, 0, 0), "ear"), *pair("eye", (2, 3, 3), (3.9, .3, 6.6), (0, -14, 0), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.72 * k, .15, 3.3), (0, 0, 0), fine([box(f"{s}_lid", (2, 3, 3), (0, 0, 0), (0, -14 * k, 0), "hlid", .04)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))
    p = "head"
    for i in range(1, PIECES + 1):
        m.add(f"tongue_{i}", p, (0, -1.45, 3.4) if i == 1 else (0, 0, 0), (0, 0, 0), fine([box(f"ton{i}", (1, 1, 11), (0, 0, -1), (0, 0, 0), "tongue", -.07 * i)], K)); p = f"tongue_{i}"


def shot(k, rz, bend=0):
    """the tongue out by k (0 to 1), curling by so many degrees at each piece"""
    return {**{f"tongue_{i}@pos": [0, 0, rz * LONG * k] for i in range(1, PIECES + 1)}, **{f"tongue_{i}": [bend * k, 0, 0] for i in range(1, PIECES + 1)}}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); g = co.FACE[co.v]
    if r == "tongue": return (198, 120, 122) if (i + j) % 3 else (178, 98, 104)
    if r == "scale": return co.plate(c, face, i, j, rw, rh, nz)
    if r == "ear": return mix(g[1], (0, 0, 0), .35) if i else g[2]
    if r == "hnose": return mix(g[0], (30, 22, 22), .5) if face == "front" and j == 1 and i != 1 else g[0]
    if r == "hlid": return g[1]
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    if r == "heye":
        if face not in ("east", "west"): return g[1]
        out = (q[0] > 0) == (nr[0] > 0)
        return g[1] if not out else (228, 224, 216) if (i if q[0] < 0 else rw - 1 - i, j) == (1, 0) else (14, 11, 11)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 4 and x < 2.4: return MOUTH
    if bone == "head" and z < 1.5 and y > -.6 and x > 2: return co.gap(c, face, i, j)                   # the scales end behind the eye
    t = interp([(-5, 3), (0, 2.6), (6, 1.8), (13, 1.2), (18, .5)], z) + (rnd(i // 2, j // 2, ord(face[0]), sum(map(ord, c.key))) - .5) * .9 - (.8 if y > 2 else 0) + (.7 if y < -2.6 else 0)
    return g[max(0, min(len(g) - 1, round(t)))]
