"""InGen Genes, head of the voles, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on phylopic.org fcc26dae (E. Price, Microtus) and f7d6d04c (Myodes), CC0. Fact (ADW, Microtus ochrogaster, M. pinetorum): blunt round muzzle, small eyes, short round ears half hidden in the fur (10-15 mm; the woodland vole smaller still), orange chisels."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 7.6, -7.0, 7.6), (1, 7.0, -6.8, 7.4), (6, 4.8, -6.0, 6.0)]
MUZ = [(5, 5.0, -6.0, 5.7), (9, 2.4, -5.2, 4.4), (11.8, .2, -4.4, 2.8)]
LO = [(1, -5.6, -8.2, 5.2), (6, -5.4, -7.8, 4.2), (9.4, -4.8, -6.6, 2.8)]
JAW = (0, -2.6, .6)
EAR = (2.5, 2.6, -.9)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.56, wb=.72), *tube("hm", MUZ, "hskin", diag=1, wt=.60, wb=.76),
        box("nose", (3, 2, 1), (0, -1.0, 12.0), (12, 0, 0), "hnose"), box("tup", (2, 3, 1), (0, -5.0, 9.6), (-12, 0, 0), "fang"),
        *pair("cheek", (3, 7, 6), (5.5, -3.0, 3.4), (0, 10, 0), "hskin"),
        *pair("eye", (3, 3, 3), (4.9, 1.0, 6.2), (0, 28, 14), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.2 * k, .5, 2.88), (0, 0, 0), fine([box(f"{s}_lid", (3, 3, 3), (0, 0, 0), (0, 28 * k, 14 * k), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), box("tlo", (2, 3, 1), (0, -4.6 - j[1], 9.0 - j[0]), (-14, 0, 0), "fang")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-14, 30 * k, -30 * k), fine([box(f"{s}_e1", (6, 5, 1), (0, 2.2, 0), (0, 0, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); red = co.v == "desert"
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; f = lambda t, a=.8: co.fur(t, c, face, i, j, a)
    if r == "fang": return (236, 170, 76) if j < rh - 1 else (246, 206, 130)
    if r == "ear":
        if j == 0 and (face in ("east", "west") or i in (0, rw - 1)) and face != "bottom": return None
        skin = (186, 134, 114); rim = i in (0, rw - 1) or j == 0
        return f(3.4) if face == "back" or rim or red and j > 1 else mul(skin, .8 if j > 1 else .95)
    if r == "hnose": return (166, 112, 104) if not (face == "front" and j == 1 and i != 1) else (92, 54, 50)
    if r == "heye":
        if face not in ("east", "west", "front"): return f(1.6)
        return (232, 232, 232) if face in ("east", "west") and j == 0 and i == (0 if face == "west" else rw - 1) else (12, 10, 10)
    if r == "hlid": return f(1.8)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 5 and x < 3 and c.key[:2] in ("hs", "hm"): return MOUTH
    if bone == "jaw" or y < -4.6 and z > -2: return co.pale(c, i, j)
    if math.hypot(y - .9, z - 6.3) < 2.6 and x > 3: return f(4.6)
    return f(3.1 - .06 * y + (.5 if z > 9 else 0) + (.8 if y < -2.6 else 0))
