"""InGen Genes, head of the meerkats, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 0.42 cm.
Outline measured on the profiles phylopic.org 3f51cce3 (A. Wilson) and 44ead7ca (M. Michaud), both CC0. Fact (Wikipedia, Meerkat; ADW; Zenodo 5698475): mostly white head with tan crown, black patches round big forward-looking eyes, pointed muzzle with a dark nose, small black crescent-shaped ears low on the sides of the head."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 4.4, -5.0, 4.6), (1, 6.8, -6.0, 6.2), (6, 6.8, -6.0, 6.3), (9.8, 5.0, -5.2, 4.7)]
MUZ = [(9, 3.8, -4.6, 3.4), (14, 1.5, -4.2, 2.5), (18.4, .5, -3.6, 1.7)]
LO = [(1, -4.6, -7.4, 4.4), (7, -4.8, -7.3, 3.7), (12, -4.3, -6.3, 2.4), (16, -3.8, -5.3, 1.6)]
JAW = (0, -2.2, .8)
EAR = (3.15, .7, .3)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8), *tube("hm", MUZ, "hskin", diag=1, wt=.62, wb=.8),
        box("nose", (3, 3, 2), (0, -.4, 18.8), (10, 0, 0), "hnose"),
        *pair("cheek", (2, 7, 7), (5.6, -2.8, 4.6), (0, 6, 0), "hskin"),
        *pair("eye", (4, 4, 2), (4.6, 1.9, 11.5), (-8, -34, 0), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.09 * k, .87, 5.49), (0, 0, 0), fine([box(f"{s}_lid", (4, 4, 2), (0, 0, 0), (-8, -34 * k, 0), "hlid", .04)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (0, 24 * k, -8 * k), fine([box(f"{s}_e1", (1, 4, 4), (.4 * k, 0, 0), (0, 0, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); dk = co.v == "forest"
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; g = co.ramp; W = co.WHITE[co.v]
    T = lambda t, amp=.3: co.tone(t, c, face, i, j, x, y, z, amp); BLK = (34, 28, 27) if dk else (52, 41, 36)
    if r == "ear":
        if sf and j in (0, rh - 1) and i in (0, rw - 1): return None                                                                     # crescent
        return mix(BLK, (112, 88, 74), .45) if sf and 0 < j < rh - 1 and i in (1, 2) and j > 1 else BLK
    if r == "hnose": return (44, 32, 32) if face != "top" else (62, 48, 46)
    if r == "heye":
        if face != "front": return BLK
        a = i if q[0] < 0 else 3 - i
        return BLK if j in (0, 3) else (232, 226, 212) if j == 1 and a == 1 else (14, 10, 9) if a in (1, 2) else co.eye
    if r == "hlid": return mix(BLK, T(3), .25)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 7 and x < 2.6 and c.key[:2] in ("hs", "hm"): return MOUTH
    d = math.hypot((z - 9.4) / 1.25, (y - 1.7) / (1 if y > 1.7 else 1.15)) + rnd(int(y), int(z), 5) * .35
    if d < 3.0 and x > 2.6: return BLK                                                                                                    # the patch round the eye
    if bone == "jaw": return W
    if z > 15.4 and y > -1.6 and x < 1.6: return mix((96, 72, 60), T(3), .4)                                                              # dark bridge behind the nose
    if y > 4.6 or z < 3 and y > 1.5: return T(interp([(1, 4.4), (5, 3.4), (7, 2.7)], y))                                                   # tan crown
    if z > 9 and x < 1.9 and y > 0: return mix(W, T(3.4), .55)
    return mix(W, T(5), .22 if y > 0 else .08)
