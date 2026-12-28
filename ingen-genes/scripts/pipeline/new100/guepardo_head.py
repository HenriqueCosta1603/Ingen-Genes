"""InGen Genes, head of the cheetahs, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.15 cm.
Outline measured on phylopic.org 6290407d (nicubunu) and b660d937 (M. Michaud), both public domain. Fact (Wikipedia, Cheetah): small rounded head, short muzzle, high-set eyes that look forward, round pupils, black tear marks from the inner corner of the eye to the mouth, small round ears set wide apart with black backs;
Saharan cheetah: few or no spots on the face, tear marks often missing."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 4.6, -5.4, 4.6), (2, 7.8, -6.6, 6.6), (7, 8.8, -6.6, 7.2), (10.6, 7.4, -6.2, 6.0), (12.2, 6.2, -5.8, 4.6)]
MUZ = [(10, 3.0, -5.8, 3.0), (14.5, 2.0, -5.7, 2.9), (18, 1.2, -5.3, 2.7)]
LO = [(1, -5.0, -9.4, 5.0), (8, -5.6, -9.6, 4.6), (13, -5.4, -8.8, 3.2), (17, -5.2, -8.0, 2.6)]
JAW = (0, -2.6, .8)
EAR = (2.7, 3.2, 1.6)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.62, wb=.8),
        box("nose", (3, 2, 2), (0, .9, 17.8), (14, 0, 0), "hnose"), *pair("pad", (4, 5, 4), (1.9, -3.2, 16.6), (4, 10, 0), "hpad"),
        *pair("cheek", (3, 8, 7), (5.8, -3.6, 6.8), (0, 8, 0), "hskin"),
        *pair("eye", (4, 4, 2), (3.9, 2.4, 13.2), (-6, -28, 0), "heye"), *pair("brow", (5, 2, 3), (3.7, 5.6, 11.9), (12, 26, -10), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.95 * k, 1.2, 6.15), (0, 0, 0), fine([box(f"{s}_lid", (4, 4, 2), (0, 0, 0), (-6, -28 * k, 0), "hlid", .04)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (-8, 18 * k, -24 * k), fine([box(f"{s}_e1", (6, 5, 1), (0, 2.0, 0), (0, 0, 0), "ear"), box(f"{s}_e2", (4, 3, 1), (0, 1.2, -.9), (0, 0, 0), "eback")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); sah = co.v == "desert"
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; sd = 1 if q[0] > 0 else -1; g = co.ramp; W = co.WHITE[co.v]
    T = lambda t, amp=.3: co.tone(t, c, face, i, j, x, y, z, amp)
    if r in ("ear", "eback"):
        u = abs(nx - .5) * 2
        if r == "ear" and face in ("front", "back") and 1 - ny > 1 - .55 * u ** 3: return None
        if r == "eback": return (46, 38, 34) if not sah else (120, 96, 72)
        if face == "front": return mix(W, (186, 150, 132), .5) if u < .55 and ny > .3 else T(4)
        return ((44, 36, 32) if not sah else (124, 98, 74)) if ny > .3 else T(4.4)
    if r == "hnose": return (48, 34, 34) if face != "top" else (62, 46, 44)
    if r == "heye":
        if face != "front": return (40, 30, 25) if sf and (nz > .5) and j < 3 else T(3.4)
        dx = x - 4.2; a = 0 if dx < -.85 else 1 if dx < 0 else 2 if dx < .85 else 3; D_ = (38, 28, 24)                                    # 0 = inner corner
        return D_ if j == 0 or a == 0 and j == 2 else W if j == 3 else (222, 214, 196) if a == 1 and j == 1 else (18, 14, 12) if a in (1, 2) else co.eye
    if r == "hlid": return T(3.4) if j < rh - 1 else (40, 30, 25)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 8 and x < 3 and c.key[:2] in ("hs", "hm"): return MOUTH
    # tear mark: from the inner corner of the eye down beside the nose to the corner of the mouth
    if z > 12 and -5.4 < y < 2.4 and not (r == "hpad" and not sf) and not (sah and rnd(int(y)) < .55):
        want = interp([(-5.4, 3.7), (-2, 3.0), (2.4, 2.4)], y)
        if (abs(x - want) < .55 if not sf else abs(z - interp([(-5.4, 13.6), (-2, 14.4), (2.4, 15.0)], y)) < .7): return (30, 23, 21) if not sah else (112, 84, 64)
    if r == "hpad": return mul(W, .97) if (int(y * 1.3) + int(z)) % 3 or not sf else mix(W, (90, 74, 62), .5)                                     # rows of whisker roots
    if bone == "jaw": return mix(W, T(3), .15 if y < -7 else .35)
    v = (y + 6.6) / 15; t = interp([(0, 5.4), (.35, 4.6), (.6, 3.6), (1, 2.9)], v)
    if v < .34 and z > 3 or z > 13.5 and y < -1: return mix(W, T(4.6), .25)
    if 5.2 < y < 7.2 and x < 6 and 10.5 < z: t += 1.0                                                                                      # pale over the eyes
    if v > .4 and z < 13 and not sah and co.spot(x if not sf else z, y if not (face == "top") else z, sd + (7 if face == "top" else 0), 3.4, .75, .25): return mix(co.dark(20), g[2], .12)
    return T(t)
