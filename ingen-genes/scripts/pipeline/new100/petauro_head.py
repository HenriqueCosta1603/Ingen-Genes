"""InGen Genes, head of the gliders, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on phylopic.org 735f29a4 (S. Traver) and 59897ba2 (M. Michaud), CC0. Fact (Wikipedia, Sugar glider): short pointed muzzle with a pink nose, huge dark eyes far apart, large thin naked ears that turn;
black stripe from the nose over the brow, dark ring round the eye that runs to the ear, dark patch behind the ear with a pale spot below it, a bald gland on the forehead of the male."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 5.6, -4.6, 5.8), (.6, 6.6, -5.2, 6.6), (5.4, 5.6, -5.0, 5.8), (8.2, 3.8, -4.5, 4.4)]
MUZ = [(7.4, 3.5, -4.4, 4.1), (10, 1.6, -4.0, 3.0), (12, .2, -3.4, 2.0)]
LO = [(1, -4.0, -6.4, 4.4), (6, -4.2, -6.4, 3.6), (8.6, -4.0, -5.8, 2.8), (10.8, -3.5, -4.9, 1.8)]
JAW = (0, -2.0, .6)
EAR = (2.7, 2.2, -.2)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.60, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.62, wb=.8),
        box("nose", (3, 2, 2), (0, -.8, 12.4), (10, 0, 0), "hnose"),
        *pair("cheek", (3, 6, 6), (5.0, -2.0, 2.8), (0, 6, 0), "hskin"),
        *pair("eye", (3, 4, 4), (4.5, 1.3, 6.5), (0, 30, 10), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.02 * k, .55, 3.05), (0, 0, 0), fine([box(f"{s}_lid", (3, 4, 4), (0, 0, 0), (0, 30 * k, 10 * k), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), box("tlo", (1, 2, 1), (0, -3.4 - j[1], 10.6 - j[0]), (-14, 0, 0), "fang")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-10, 34 * k, -40 * k), fine([box(f"{s}_e1", (6, 7, 1), (0, 2.8, 0), (0, 0, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); yb = co.v == "desert"
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; f = lambda t, a=.8: co.fur(t, c, face, i, j, a)
    if r == "fang": return (232, 226, 206)
    if r == "ear":
        if face in ("front", "back") and j == 0 and i in (0, rw - 1): return None
        skin = (74, 60, 56) if yb else (204, 160, 150)
        return mul(skin, .82 if 0 < i < rw - 1 and 0 < j else 1.05) if face == "front" else mix(skin, co.INK[co.v], .55 if j > rh - 4 else .15)
    if r == "hnose": return mul((70, 50, 48) if yb else (214, 140, 134), .6 if face == "front" and j == 1 and i != 1 else 1)
    if r == "heye":
        if face not in ("east", "west", "front"): return co.ink(c, i, j)
        if face == "front": return (14, 10, 10)
        return (236, 236, 236) if (i, j) in ((1, 0),) else (52, 34, 26) if j == rh - 1 else (12, 9, 9)
    if r == "hlid": return co.ink(c, i, j, 1.3)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 6 and x < 3 and c.key[:2] in ("hs", "hm"): return MOUTH
    if bone == "jaw" or y < -1.8 and not (z < 2 and x > 5): return co.pale(c, i, j)
    if co.male and x < 1.3 and 1.4 < z < 4.6 and y > 3: return (206, 158, 132) if not yb else (150, 110, 90)                       # the gland
    if y > 0 and x < (1.5 if z < 7 else 1.1): return co.ink(c, i, j)
    if math.hypot((y - 1.3) * 1.1, z - 6.5) < 3.3 and x > 2.4 or x > 3.6 and .2 < y < 3.4 and z < 5: return co.ink(c, i, j, 1.2)
    return f(3.6 + .10 * y)
