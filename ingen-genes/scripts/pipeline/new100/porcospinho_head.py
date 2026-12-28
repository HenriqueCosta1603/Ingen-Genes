"""InGen Genes, head of the porcupines, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1 cm.
Outline measured on phylopic.org c55d, be83 (Erethizon) and cf85 (Hystrix), CC0. Fact (Wikipedia; Britannica): blunt, deep muzzle with a wide furry nose and large nostrils, small dark eyes, small round ears nearly hidden in the hair, orange incisors that show."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 6.6, -6.0, 6.8), (.6, 7.2, -6.6, 7.4), (6, 6.4, -6.2, 6.6), (9.4, 5.6, -5.4, 5.6)]
MUZ = [(8.2, 5.6, -5.4, 5.4), (11.8, 4.8, -5.2, 5.0), (14.6, 3.4, -4.6, 4.4)]
LO = [(1, -4.8, -8.6, 5.4), (7, -5.0, -8.6, 4.8), (10, -5.0, -8.0, 4.0), (12.6, -4.8, -7.2, 3.2)]
JAW = (0, -2.4, .6)
EAR = (2.9, 2.6, -.4)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *tube("hm", MUZ, "hskin", diag=2, wt=.68, wb=.84),
        box("nose", (6, 4, 2), (0, 1.0, 14.7), (14, 0, 0), "hnose"),
        *pair("cheek", (3, 8, 7), (5.8, -2.4, 2.8), (0, 5, 0), "hskin"),
        box("tup", (2, 2, 1), (0, -5.4, 14.0), (4, 0, 0), "iron"),
        *pair("eye", (2, 3, 3), (5.7, 2.0, 7.8), (0, 16, 6), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.42 * k, .8, 3.85), (0, 0, 0), fine([box(f"{s}_lid", (2, 3, 3), (0, 0, 0), (0, 16 * k, 6 * k), "hlid")], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), box("tlo", (2, 2, 1), (0, -6.9 - j[1], 12.9 - j[0]), (-4, 0, 0), "iron")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-6, 30 * k, -34 * k), fine([box(f"{s}_e1", (4, 4, 2), (0, 1.0, 0), (0, 0, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh)
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; f = lambda t, a=1: co.fur(t, c, face, i, j, a); cr = co.v == "desert"
    if r == "iron":
        if face in ("front", "top", "bottom"): return (232, 170, 92) if j == rh - 1 and rh > 1 else (170, 88, 28) if i == rw // 2 else (222, 138, 50)
        return (212, 190, 152)
    if r == "ear": return mix(co.ramp[2], (112, 82, 72), .6) if face == "front" and 1 <= i <= 2 and 1 <= j <= 2 else f(2.6, .5)
    if r == "hnose": return (10, 8, 9) if face == "front" and j in (1, 2) and i in (1, rw - 2) or face in ("east", "west") and j in (1, 2) else mix(co.ramp[3], (92, 72, 64), .5) if cr else mix(co.ramp[2], (60, 48, 44), .5)
    if r == "heye":
        if face not in ("east", "west"): return f(1.2, .3)
        return (170, 160, 148) if (i, j) == (1, 0) else (11, 8, 8)
    if r == "hlid": return f(1.8, .3)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 7 and x < 3.6 and c.key[:2] in ("hs", "hm"): return MOUTH
    if math.hypot(x - 5.4, (y - 2.0) * 1.1, (z - 7.8) * .8) < 2.8: t = 4.9 if not cr else 1.2
    elif cr and z < 5 and x > 4 and -5 < y < 0 and rnd(i, j, 4) > .55: t = 5.6                                                 # pale bristles on the cheek
    else: t = interp([(-9, 2.2), (-3, 3.0), (3, 3.4), (8, 2.6)], y) + (.8 if z > 11 else 0)
    return f(t, .8)
