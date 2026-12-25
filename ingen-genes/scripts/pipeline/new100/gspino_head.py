"""InGen Genes, head of the Gigantspinosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Only the lower jaws of this animal are known (about 30 small leaf-shaped teeth a side). Upper skull after its relatives from the same rocks and time, Huayangosaurus and Tuojiangosaurus
(outlines by S. Hartman, phylopic.org, only to take measurements): low, long and narrow, flat roof, three small bones over the eye, long nostril, narrow horny beak without teeth, deep rear of the jaw.
Guess: cheeks, length of the beak, the row of little bones under the throat (known in Stegosaurus)."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the beak
UP = [(-4, 3.0, -3.0, 3.4), (1, 4.1, -3.4, 4.3), (5.5, 3.9, -3.0, 4.3), (10, 2.6, -2.8, 3.2), (14, 1.3, -2.8, 2.4), (16.4, .4, -2.7, 1.7)]
LO = [(-1, -3.1, -5.6, 3.1), (5, -3.0, -5.9, 3.6), (11, -2.9, -5.0, 2.7), (15.4, -3.1, -4.7, 1.8)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.4, .6)
EYE = {(1, 1): "g", (2, 1): "p", (1, 2): "i", (2, 2): "p", (3, 1): "i", (3, 2): "s"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("bill", (3, 3, 5), (0, -1.5, 17.3), (0, 0, 0), "hbill"), *pair("billc", (1, 3, 6), (1.75, -1.5, 16.4), (0, 9, 0), "hbill"), box("roof", (3, 2, 5), (0, -.2, 17.2), (16, 0, 0), "hbill"), box("hook", (2, 2, 2), (0, -3.1, 18.9), (-10, 0, 0), "hrim"),
        *pair("brow", (2, 1, 3), (3.5, 3.15, 7.4), (14, 12, -20), "hbrow"), *pair("brow2", (2, 1, 4), (3.8, 3.7, 4.4), (0, 4, -20), "hbrow"), *pair("post", (1, 2, 3), (4.4, 2.8, 1.4), (-10, -4, -16), "hbrow"),
        *pair("eye", (2, 4, 4), (4.0, .9, 5.2), (0, 9, 0), "heye"),
        *pair("cheek", (1, 4, 8), (3.6, -2.5, 8.2), (-3, 11, 0), "hskin"), *pair("jug", (1, 4, 4), (4.3, -1.8, 1.6), (0, -4, 0), "hskin"), *pair("nos", (1, 2, 4), (2.2, .1, 14.6), (16, 8, -10), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.28 * k, .45, 2.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbill", (3, 2, 5), (0, -3.9 - j[1], 16.4 - j[0]), (-6, 0, 0), "hjbill"), *pair("teeth", (1, 1, 7), (2.1, -2.7 - j[1], 9.6 - j[0]), (0, 10, 0), "hpeg"),
        box("tongue", (2, 1, 9), (0, -2.7 - j[1], 9.6 - j[0]), (-2, 0, 0), "tongue")], K))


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
    if r == "hrim": return mul(co.HORN, .85)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(co.HORN, 1.16 if face == "top" else 1.04 - .07 * j)
    if r == "hnose": return mul(co.HORN, .55) if sf and 1 <= a <= 2 and j == 0 else co.face(x, y, z, v, T)
    if face == "bottom" and bone == "head" and z > 8 and x < 2.4: return MOUTH
    if bone == "jaw" and face == "top": return MOUTH if x < 2.2 else mul(ram[1], .95)
    if r == "hbrow": return mul(co.face(x, y, z, 1, T), 1.06 if nr[1] > .6 else .88)
    return co.face(x, y, z, v, T)
