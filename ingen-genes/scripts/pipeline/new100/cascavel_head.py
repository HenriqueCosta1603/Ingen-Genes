"""InGen Genes, head and rattle of the rattlesnake, sculpted at twice the size. 1 half pixel = 0.63 cm.
Fact (Wikipedia, Crotalus atrox, Crotalus horridus, Pit viper): broad triangular head set off from a thin neck, heat pit between eye and nostril, slit pupils under a jutting brow scale, long fangs that lie folded and swing out with the open mouth;
atrox: a dark band from the eye to the corner of the mouth between two pale lines; the rattle is a string of hollow horny rings, broadest at the base, one more with each moult."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-1, 2.0, -.6, 3.2), (2.0, 2.7, -.8, 4.9), (4.6, 2.9, -.8, 4.9), (8.2, 2.6, -.7, 3.7), (12, 2.0, -.7, 2.8)]
LO = [(.4, -.6, -2.4, 3.7), (4.4, -.6, -2.7, 4.5), (11.4, -.7, -2.0, 2.5)]
RINGS = ((1.75, 1.5), (1.55, 1.4), (1.35, 1.2), (1.1, 1.0), (.8, .8))   # half width, half height of each ring (half px)


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*tube("hs", UP, "hskin", wt=.7, hs=.7), box("nose", (4, 3, 1), (0, .75, 12.2), (0, 0, 0), "hskin"), *pair("eye", (1, 2, 2), (3.75, 1.35, 7.4), (0, -16, 0), "heye"),
        *pair("brow", (2, 1, 3), (3.1, 2.72, 7.3), (0, -16, 8), "hskin")], K))
    m.add("jaw", "head", (0, -.3, .4), (0, 0, 0), fine([*tube("hj", LO, "hjaw", (.8, -.6), wt=.9, hs=.8, diag=0)], K))
    m.add("fangs", "head", (0, -.35, 4.7), (0, 0, 0), fine([*pair("fang", (1, 1, 4), (1.5, .55, -1.6), (0, 0, 0), "fang")], K))
    m.add("tongue", "head", (0, -.42, 3.0), (0, 0, 0), fine([box("tng", (1, 1, 5), (0, 0, 0), (0, 0, 0), "tongue", -.3), *pair("tip", (1, 1, 3), (.6, 0, 3.4), (0, -24, 0), "tongue", -.32)], K))


def rattle(m, parent, at):
    m.add("rattle", parent, at, (0, 0, 0), fine([box(f"ring{i}", (max(1, round(2 * w)), max(1, round(2 * h)), 2), (0, 0, -.6 - 1.45 * i), (0, 0, 0), "ring", .03 * (i % 2)) for i, (w, h) in enumerate(RINGS)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role
    if r == "fang": return (238, 232, 214)
    if r == "tongue": return (30, 22, 26) if c.key[:3] == "tip" else (74, 34, 44)
    if r == "ring": k = ord(c.key[4]) - 48; return [(206, 182, 138), (176, 148, 104)][(j if face in ("left", "right", "top", "bottom") else i) % 2] if k else (150, 124, 86)
    (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); x, y, z = abs(q[0]) * K, -q[1] * K, -q[2] * K; t = lambda v, f=.6: co.tone(v, c, face, i, j, x, y, z, f)
    if r == "heye": return (12, 10, 8) if i == (0 if c.key[0] == "l" else rw - 1) and False else co.eye if j == 0 else (14, 11, 9)
    if bone == "jaw": return (206, 158, 150) if face == "top" else t(5.6 if face == "bottom" else 5.0)
    if face == "bottom" and z > 1: return (208, 162, 154)
    if c.key[:4] == "brow": return t(3.6 if face == "top" else 2.0)
    side = nr[1] < .55 and face not in ("top",)
    if side and 9.2 < z < 10.4 and .2 < y < 1.6: return (30, 22, 18)                                                      # the heat pit
    if z > 12 and y > 1.2 and 1.3 < x: return (34, 26, 22)                                                                 # nostrils
    if side:
        e = y - (1.2 - (7.4 - z) * .22)                                                                                 # the band runs down from the eye to the corner of the mouth
        if z < 8.4 and abs(e) < .75: return t(1.1) if co.v == "desert" else t(.9)
        if co.v == "desert" and (z < 9 and abs(e) < 1.35): return t(6)
        if y < -.1: return t(5)
    return t(3.4 + .6 * ((i + j) % 2) + (-.8 if vnoise(x, y, z, 3, 5) > .62 else 0))
