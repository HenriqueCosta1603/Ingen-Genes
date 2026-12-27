"""InGen Genes, head of the Tuojiangosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline after the skull in the skeletal by S. Hartman (skeletaldrawing.com, only to take measurements). Fact (Dong et al. 1977, Maidment & Wei 2006): low, narrow head about half a metre long, roof of the
skull between the eyes broader than long, small leaf-shaped cheek teeth, none at the front, where a horny beak sat. Guess: cheeks, the exact shape of the beak (the tip of the snout is not known)."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the beak
UP = [(-4, 3.0, -3.0, 3.5), (1, 4.0, -3.4, 4.4), (5.5, 3.8, -3.1, 4.2), (10.5, 2.5, -2.8, 3.0), (15.5, 1.3, -2.7, 2.2), (18.6, .4, -2.7, 1.9)]
LO = [(-1, -3.0, -5.6, 3.3), (5, -3.0, -6.0, 3.7), (11.5, -2.9, -5.0, 2.6), (17.0, -3.2, -4.8, 1.8)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.4, .6)
EYE = {(1, 1): "g", (2, 1): "p", (1, 2): "i", (2, 2): "p", (3, 1): "i", (3, 2): "s"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("bill", (3, 2, 3), (0, -1.5, 19.4), (4, 0, 0), "hbill"), *pair("billc", (1, 2, 4), (1.45, -1.7, 18.2), (0, 14, 0), "hbill", .03), box("roof", (3, 2, 4), (0, -.1, 18.2), (20, 0, 0), "hskin"), box("hook", (2, 1, 2), (0, -2.7, 20.3), (0, 0, 0), "hrim"),
        *pair("brow", (2, 1, 4), (3.6, 3.3, 7.0), (12, 14, -20), "hbrow"), *pair("brow2", (2, 1, 4), (3.9, 3.7, 3.8), (0, 4, -20), "hbrow"),
        *pair("eye", (2, 4, 4), (4.1, .8, 4.9), (0, 10, 0), "heye"),
        *pair("cheek", (1, 3, 8), (3.6, -2.3, 8.0), (-3, 11, 0), "hskin"), *pair("jug", (1, 4, 4), (4.4, -1.8, 1.4), (0, -4, 0), "hskin"), *pair("nos", (1, 2, 4), (1.95, -.1, 15.9), (14, 6, -10), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.79 * k / 1.25, .4, 2.45), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbill", (3, 2, 4), (0, -4.2 - j[1], 18.0 - j[0]), (-4, 0, 0), "hjbill"), *pair("teeth", (1, 1, 7), (2.4, -2.8 - j[1], 8.8 - j[0]), (0, 10, 0), "hpeg"),
        box("tongue", (2, 1, 9), (0, -2.5 - j[1], 9.6 - j[0]), (-2, 0, 0), "tongue")], K))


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
    if face == "bottom" and bone == "head" and z > 8 and x < 1.9: return MOUTH
    if bone == "jaw" and face == "top": return MOUTH if x < 1.7 else mul(ram[1], .95)
    if r == "hbrow": return mul(T(2.6) if co.v == "arctic" else co.face(x, y, z, 1, T), 1.06 if nr[1] > .6 else .88)
    return co.face(x, y, z, v, T)
