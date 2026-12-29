"""InGen Genes, head of the basilisks, sculpted on its own at twice the size. 1 half pixel = 0.25 cm.
Outline measured on phylopic.org fa3e8938 (J. Arenas-Monroy, Corytophanidae) and cc96084a (L. Frishkoff), both CC0. Fact (Wikipedia, Plumed basilisk, Common basilisk; Animal Diversity Web): narrow pointed snout, big eye with a round pupil under a sharp brow, open ear disc, a crest of skin on a blade of gristle at the back of the skull: tall and round in males (the plumed one has a second small one ahead of it), low in females."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-6, 6.4, -5.2, 3.9), (1, 7.6, -5.0, 5.0), (7, 7.0, -4.6, 4.8), (12, 4.6, -4.2, 3.7), (16.5, 2.4, -3.8, 2.8), (19.2, .6, -3.6, 2.1)]
LO = [(-3, -4.6, -8.6, 4.0), (5, -4.4, -8.0, 4.3), (11, -4.1, -7.0, 3.4), (16, -3.8, -5.9, 2.5), (18.7, -3.6, -5.0, 1.9)]
JAW = (0, -2.2, -.8)
FIN = (28, 22, -8.0, 14.0)                                    # the crest box: length, height, middle z, middle y


def add(m, parent, at, pitch=0):
    m.add("head", parent, at, (pitch, 0, 0), fine([*tube("hs", UP, "hskin", diag=1, wt=.5, wb=.8), box("fin", (1, FIN[1], FIN[0]), (0, FIN[3], FIN[2]), (0, 0, 0), "fin", -.2),
        *pair("brow", (2, 1, 8), (3.9, 5.9, 7.4), (16, -9, 0), "brow"), *pair("eye", (2, 5, 5), (4.6, 2.6, 7.2), (0, -9, 0), "heye"), box("nose", (3, 3, 1), (0, -1.7, 19.4), (0, 0, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.80 * k, 1.3, 3.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 5), (0, 0, 0), (0, -9 * k, 0), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))


def crest(co, y, z):
    """how high the crest of this sex and kind stands over that place of the skull"""
    if not co.male: return interp([(-15, 7), (-12, 9.5), (-7, 10), (0, 8), (4, 6)], z) if co.v == "forest" else interp([(-16, 7), (-13, 10.5), (-8, 11), (0, 8.5), (5, 6)], z)
    if co.v == "forest": return max(interp([(-21.5, 12), (-21, 16), (-19, 20), (-15.5, 23), (-11, 23.4), (-6, 21), (-1, 16.4), (3, 11), (4.2, 7)], z), interp([(4.2, 7), (4.8, 10.6), (6, 11.2), (8, 9), (9.4, 5)], z))
    return interp([(-20.5, 10), (-20, 14), (-17, 17.6), (-13, 18.6), (-8, 17), (-2, 13), (4, 8.6), (7, 5)], z)


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh)
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    if r == "fin":
        if face not in ("east", "west"): return None
        top = crest(co, y, z); low = interp([(-22, 13), (-16, 8), (-9, 3), (-4, 3)], z)                                                                          # the hind edge hangs free over the neck
        if y > top or y < low: return None
        return co.coat("finedge" if y > top - 1.2 else "fin", y - 5, z + y * .45, c, face, i, j)
    if r == "heye":
        if face not in ("east", "west"): return co.coat("head", 2, z, c, face, i, j)
        a, b = min(i, rw - 1 - i), min(j, rh - 1 - j)
        if a == 0 and b == 0: return co.coat("socket", y, z, c, face, i, j)
        d = math.hypot(i - (rw - 1) / 2, j - (rh - 1) / 2)
        if d < .8: return (12, 10, 9)
        if (i, j) == ((1, 1) if face == "west" else (rw - 2, 1)): return (250, 246, 226)
        return co.eye if d < 1.6 else mul(co.eye, .72)
    if r == "hlid": return co.coat("socket", y, z, c, face, i, j)
    if r == "brow": return co.coat("brow", y, z, c, face, i, j)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and x < 3 and z > 0: return (214, 150, 140)
    if bone == "jaw": return co.coat("lip" if y > -5.6 else "throat", y, z, c, face, i, j)
    if face in ("east", "west") and 9 <= z and abs(y - .2) < .8 and 16.4 < z < 17.8: return (24, 22, 18)                                                     # nostril
    if math.hypot(y + .6, z - .2) < 1.9 and x > 3: return co.coat("ear", y, z, c, face, i, j)
    if y < -3.2: return co.coat("lip", y, z, c, face, i, j)
    return co.coat("head", y, z, c, face, i, j)
