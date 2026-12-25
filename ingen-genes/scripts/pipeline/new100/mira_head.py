"""InGen Genes, head of the Miragaia, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline after the skull drawing of the holotype ML 433 (Mateus et al. 2009, fig. 1c; only to take measurements): known are the beak bones, most of the nose, part of the upper jaw, one bone behind the eye and
the rear of the lower jaw. Long, low and narrow; the beak turns down at its tip and is a little wider there than behind; long nostril; 16 teeth a side, well behind the beak.
Guess: cheeks, skull roof, front of the lower jaw."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the beak
UP = [(-3, 2.0, -2.6, 3.0), (1, 3.1, -3.0, 4.0), (6, 2.9, -2.8, 4.1), (10, 2.4, -2.7, 3.2), (14.4, 1.5, -2.6, 2.3), (18.8, .1, -2.6, 1.4)]
LO = [(-1, -2.7, -5.6, 3.0), (5, -2.6, -6.0, 3.3), (11, -2.5, -4.9, 2.5), (16.4, -2.7, -4.6, 1.6), (19.4, -2.8, -4.5, 1.4)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.4, .6)
EYE = {(1, 1): "g", (2, 1): "p", (1, 2): "i", (2, 2): "p", (3, 1): "i", (3, 2): "s"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("bill", (3, 2, 5), (0, -1.5, 20.2), (13, 0, 0), "hbill"), *pair("billc", (1, 2, 5), (1.55, -1.9, 20.6), (13, 8, 0), "hbill"), box("roof", (2, 1, 4), (0, -.75, 21.0), (30, 0, 0), "hbill"), box("hook", (3, 3, 1), (0, -2.9, 22.7), (24, 0, 0), "hrim"),
        *pair("brow", (2, 1, 3), (3.4, 2.65, 8.4), (12, 12, -20), "hbrow"), *pair("brow2", (2, 1, 4), (3.7, 3.1, 5.4), (0, 4, -20), "hbrow"), *pair("post", (1, 2, 3), (4.2, 2.1, 2.2), (-10, -4, -16), "hbrow"),
        *pair("eye", (2, 4, 4), (3.8, .5, 6.2), (0, 9, 0), "heye"),
        *pair("cheek", (1, 4, 9), (3.4, -2.4, 9.4), (-3, 10, 0), "hskin"), *pair("jug", (1, 4, 4), (4.1, -1.7, 2.4), (0, -4, 0), "hskin"), *pair("nos", (1, 2, 4), (1.8, -.45, 17.0), (20, 7, -10), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.22 * k, .25, 3.1), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbill", (3, 2, 5), (0, -3.8 - j[1], 19.8 - j[0]), (-5, 0, 0), "hjbill"), *pair("teeth", (1, 1, 7), (2.0, -2.5 - j[1], 10.6 - j[0]), (0, 10, 0), "hpeg"),
        box("tongue", (2, 1, 9), (0, -2.6 - j[1], 10.6 - j[0]), (-2, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (206, 194, 160) if i % 2 == 0 else (150, 134, 106)
    if r == "heye":
        if not sf: return co.ring
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .5), "s": mul(eye, .76)}.get(e, co.ring)
    if r == "hlid": return mul(co.ring, 1.12)
    if r == "hrim": return mul(co.HORN, .97)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(co.HORN, 1.16 if face == "top" else 1.04 - .07 * j)
    if r == "hnose": return mul(co.HORN, .55) if sf and 1 <= a <= 3 and j == 0 else co.face(x, y, z, v, T)
    if face == "bottom" and bone == "head" and z > 8 and x < 2.2: return MOUTH
    if bone == "jaw" and face == "top": return MOUTH if x < 2.2 else mul(ram[1], .95)
    if r == "hbrow": return mul(co.face(x, y, z, 1, T), 1.06 if nr[1] > .6 else .88)
    return co.face(x, y, z, v, T)
