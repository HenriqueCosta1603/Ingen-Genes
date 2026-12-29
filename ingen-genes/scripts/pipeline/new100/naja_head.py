"""InGen Genes, head and hood of the spitting cobra, head sculpted at twice the size. 1 half pixel = 0.63 cm.
Fact (Wikipedia, Naja nigricincta, Naja nigricollis; Westhoff et al. 2005 and Young et al. 2009 on spitting): short broad head hardly set off from the neck, round pupils, fangs with a forward opening; the hood is long ribs of the neck folded back at rest, black in this species, on the throat too."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-1, 2.5, -.6, 3.4), (3.5, 2.8, -.7, 4.2), (8, 2.6, -.7, 3.7), (12, 1.5, -.7, 2.6)]
LO = [(0, -.6, -2.6, 3.5), (5, -.6, -2.6, 3.8), (11.4, -.7, -1.9, 2.3)]
#  bone, reach of a folded rib to the side when open (px), length
HOOD = (("neck_5", 1.6, 5), ("neck_6", 3.0, 6), ("neck_7", 3.7, 6), ("neck_8", 2.6, 5))


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([*tube("hs", UP, "hskin", wt=.66, hs=.7), box("nose", (3, 2, 2), (0, .4, 12.2), (14, 0, 0), "hskin"), *pair("eye", (1, 2, 2), (3.35, 1.0, 7.8), (0, -14, 0), "heye")], K))
    m.add("jaw", "head", (0, -.3, .4), (0, 0, 0), fine([*tube("hj", LO, "hjaw", (.8, -.6), wt=.9, hs=.8, diag=0)], K))
    m.add("fangs", "head", (0, -.3, 5.0), (0, 0, 0), fine([*pair("fang", (1, 3, 1), (1.4, 1.0, 0), (-16, 0, 0), "fang")], K))
    m.add("tongue", "head", (0, -.42, 3.0), (0, 0, 0), fine([box("tng", (1, 1, 5), (0, 0, 0), (0, 0, 0), "tongue", -.3), *pair("tip", (1, 1, 3), (.6, 0, 3.4), (0, -24, 0), "tongue", -.32)], K))
    for b, w, l in HOOD:
        for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_rib{b[-1]}", b, (0, .1, 2.5), (0, 0, 0), fine([box(f"{s}_hood{b[-1]}", (round(2 * w) + 1, 1, l * 2), (0, {'5': 0, '6': .36, '7': .72, '8': .18}[b[-1]] + .09 * k, 0), (0, 0, 0), "hood")], K))


def spread(k, rx):
    """the hood opened by k (0 to 1): the ribs come out of the sides and bend forward"""
    p = {}
    for b, w, l in HOOD:
        for s, q in (("l", 1), ("r", -1)): p[f"{s}_rib{b[-1]}@pos"] = [rx * q * k * (w * .5 + 1.55), 0, 0]; p[f"{s}_rib{b[-1]}"] = [0, 0, rx * q * k * 12]
    return p


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role
    if r == "fang": return (236, 230, 212)
    if r == "tongue": return (38, 24, 30) if c.key[:3] == "tip" else (92, 40, 48)
    (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); x, y, z = abs(q[0]) * K, -q[1] * K, -q[2] * K
    if r == "hood": return co.dark(2.4 + .8 * ((i + j) % 2), c, face, i, j) if nr[1] > -.5 else co.dark(3.4 if j % 4 else 2.6, c, face, i, j)
    if r == "heye": return (10, 8, 8) if j == 0 and i == 0 else (206, 196, 180) if j == 0 else co.eye if j == 1 else (10, 8, 8)
    if bone == "jaw": return (176, 116, 112) if face == "top" else co.dark(3.6 if face == "bottom" else 2.6, c, face, i, j)
    if face == "bottom" and z > 1: return (182, 124, 118)
    return co.dark(2.2 + (.9 if y > 2 else 0) + .5 * ((i + j) % 2) + (.5 if z > 11 else 0), c, face, i, j)
