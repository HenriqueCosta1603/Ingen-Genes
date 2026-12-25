"""InGen Genes, head of the Borealopelta, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the silhouette of the skull of the holotype by M. A. Allard (phylopic.org 80592c68, public domain): long, deepest over the eye,
the face falls in a gentle curve to a narrow beak that hooks down, nostril at the very front, deep curved jaw.
Armour of the head: large smooth plates fused to the skull with grooves between them, a blunt boss over and behind the eye; no horns at the corners, unlike the ankylosaurids.
Guess: how wide the head was (the fossil is pressed), cheeks and lips."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the beak
UP = [(-4, 2.7, -3.1, 4.5), (1, 4.0, -3.7, 5.6), (5.5, 3.7, -3.1, 5.6), (9.5, 2.8, -3.2, 4.0), (13, .5, -3.9, 3.0), (16, -1.3, -4.3, 2.8)]
LO = [(-1, -3.5, -5.9, 3.9), (6, -3.4, -6.4, 4.5), (11.5, -3.7, -6.2, 3.2), (14.5, -4.6, -5.7, 2.1)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.7, .6)
EYE = {(1, 1): "g", (2, 1): "p", (1, 2): "i", (2, 2): "p", (3, 1): "i", (3, 2): "s"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -3.2, 18.6, 3, 3.2, "hbill", 4), box("roof", (4, 2, 5), (0, -1.5, 16.3), (24, 0, 0), "hbill"), box("hook", (3, 3, 2), (0, -4.9, 17.7), (-10, 0, 0), "hrim"), *pair("rim", (1, 2, 4), (2.1, -4.7, 15.8), (12, 14, 0), "hrim"),
        # plates: crown, forehead, nose; thin so that the outline stays that of the skull
        box("crown", (7, 1, 6), (0, 4.0, 1.4), (-8, 0, 0), "plate"), box("front", (6, 1, 5), (0, 3.6, 7.0), (18, 0, 0), "plate"), box("nose", (4, 1, 5), (0, 1.9, 11.4), (27, 0, 0), "plate"),
        *pair("brow", (2, 2, 6), (4.9, 3.1, 5.2), (8, 6, -30), "boss"), *pair("post", (2, 3, 3), (5.6, 1.6, .4), (0, 10, -12), "boss"), *pair("jug", (1, 3, 5), (5.4, -2.2, 3.2), (6, 4, 6), "boss"),
        *pair("eye", (2, 4, 4), (4.95, .7, 5.6), (0, 10, 0), "heye"),
        *pair("cheek", (1, 4, 7), (4.4, -3.3, 8.2), (-4, 12, 0), "hskin"), *pair("nos", (1, 2, 3), (2.7, -1.6, 16.4), (24, -4, -6), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.52 * k, .35, 2.8), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 10 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbill", (4, 2, 4), (0, -5.3 - j[1], 14.8 - j[0]), (-8, 0, 0), "hjbill"), box("tongue", (3, 1, 9), (0, -3.6 - j[1], 9 - j[0]), (-4, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .5), "d": ram[1], "s": mul(eye, .76)}.get(e, ram[1])
    if r == "hlid": return T(1.8, .15)
    if r in ("plate", "boss"):
        edge = (i in (0, rw - 1) or j in (0, rh - 1)) and face == "top" and r == "plate"
        return mul(mix(ram[2], co.X[0], (.16 if edge else .42) + .10 * (rnd(i // 2, j // 2, len(c.key)) - .5)), .98 if edge else 1.04 if nr[1] > .6 else .94)
    if r == "hrim": return mul(co.HORN, .85)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .3 if j == 0 and r == "hbill" else .05), 1.12 if face == "top" else 1.02 - .05 * j)
    if r == "hnose": return mul(ram[0], .6) if sf and j == 0 and a >= 1 else mix(ram[2], co.HORN, .4)
    if face == "bottom" and bone == "head" and z > 8 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        return T(4.4 if v > .15 else 5.2, .25)
    t = interp([(0, 5.2), (.25, 4.6), (.42, 3.5), (.62, 2.8), (.80, 2.3), (.95, 1.9)], v)
    if sf and v > .35 and ((math.floor(z) % 4 == 3) or (math.floor(y) + (math.floor(z) // 4) % 2 * 2) % 4 == 0): t -= .7       # grooves between the plates
    return T(t)
