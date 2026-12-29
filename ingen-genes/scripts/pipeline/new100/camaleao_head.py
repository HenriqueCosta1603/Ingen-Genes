"""InGen Genes, head of the chameleon, sculpted on its own at twice the size. 1 half pixel = 0.23 cm.
Outline measured on the profile phylopic.org 610a6dc2 (public domain). Fact (Wikipedia, Chameleon, Panther chameleon): helmet at the back of the skull, eyes in cones of skin with a pinhole that turn each on its own, two scaly ridges running to the tip of the snout (males), tongue longer than the body, shot out by a coiled muscle, with a sticky club at its tip."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-7, 11.2, -4.6, 3.4), (-1, 10.8, -5.2, 5.2), (6, 8.6, -5.0, 5.7), (12, 4.8, -4.6, 4.7), (18, 1.4, -3.8, 3.2)]
LO = [(-3, -4.8, -9.6, 4.4), (5, -4.9, -9.4, 4.8), (12, -4.5, -7.8, 3.9), (17.4, -3.7, -5.8, 2.7)]
JAW = (0, -2.3, -.6)
PIECES, LONG = 7, 12                                     # the tongue: tubes one inside the other, each comes out this far (px)


def add(m, parent, at, pitch=0):
    m.add("head", parent, at, (pitch, 0, 0), fine([*tube("hs", UP, "hskin", diag=1, wt=.5, wb=.8), box("casq", (2, 6, 10), (0, 11.2, -4.6), (-16, 0, 0), "casque"),
        *pair("ridge", (1, 2, 11), (3.0, 4.6, 13.4), (31, -10, 0), "ridge"), box("nose", (5, 5, 2), (0, -1.3, 18.2), (0, 0, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_eye", "head", (2.3 * k, 1.1, 3.6), (0, 0, 0), fine([box(f"{s}_cone", (3, 7, 7), (1.0 * k, 0, 0), (0, 0, 0), "cone"), box(f"{s}_cone2", (2, 5, 5), (2.6 * k, 0, 0), (0, 0, 0), "cone"), box(f"{s}_pin", (1, 3, 3), (3.7 * k, 0, 0), (0, 0, 0), "pin")], K))
        m.add(f"{s}_lid", f"{s}_eye", (1.55 * k, 0, 0), (0, 0, 0), fine([box(f"{s}_lidb", (1, 3, 3), (0, 0, 0), (0, 0, 0), "lid", .1)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))
    p = "head"
    for i in range(1, PIECES + 1):
        w = 2 if i < PIECES else 3; c = [box(f"ton{i}", (w, w, 22), (0, 0, -5), (0, 0, 0), "tongue", -.22 - .03 * i)] if i < PIECES else [box("ton7", (2, 2, 22), (0, 0, -6), (0, 0, 0), "tongue", -.5), box("club", (4, 3, 5), (0, 0, 5), (0, 0, 0), "club", -.1)]
        m.add(f"tongue_{i}", p, (0, -2.05, 2.4) if i == 1 else (0, 0, 0), (0, 0, 0), fine(c, K)); p = f"tongue_{i}"


def shot(k, rz):
    """the tongue out by k (0 to 1)"""
    return {f"tongue_{i}@pos": [0, 0, rz * LONG * k] for i in range(1, PIECES + 1)}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh)
    if r == "tongue": return (188, 104, 108) if (i + j) % 3 else (170, 88, 94)
    if r == "club": return (214, 132, 132) if face != "front" else (150, 66, 76)
    if r == "pin": return ((12, 10, 9) if (i, j) == (1, 1) else mul(co.eye, .9)) if face in ("east", "west") else co.eye
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    if r in ("cone", "lid"):
        a = math.atan2(q[1], q[2]); s = int((a + math.pi) / (math.pi / 4)); return co.coat("eye", s, 1, c, face, i, j)                        # rays round the pinhole
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and x < 3 and z > 2: return (206, 150, 128) if co.v == "forest" else (222, 190, 84)
    if r == "ridge": return co.coat("ridge", i, j, c, face, i, j)
    if r == "casque": return co.coat("ridge", i, j, c, face, i, j) if j == 0 else co.coat("head", y, z, c, face, i, j)
    if bone == "jaw": return co.coat("throat" if y < -7 else "lip", y, z, c, face, i, j)
    if y < -3.6: return co.coat("lip", y, z, c, face, i, j)
    return co.coat("head", y, z, c, face, i, j)
