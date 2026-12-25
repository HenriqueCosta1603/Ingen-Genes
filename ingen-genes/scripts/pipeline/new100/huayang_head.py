"""InGen Genes, head of the Huayangosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline after the skull in the skeletal by S. Hartman (skeletaldrawing.com, only to take measurements). Fact (Sereno & Dong 1992): shorter, deeper and broader than in later plated dinosaurs, seven small
teeth on each side of the FRONT of the upper jaw, which all later ones have lost, a low bump of horn behind the eye, long nostril at the tip, leaf-shaped cheek teeth.
Guess: cheeks, a narrow horny rim before the teeth."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the beak
UP = [(-4, 3.4, -3.4, 4.0), (1, 4.7, -3.8, 5.1), (5.5, 4.6, -3.3, 5.0), (10, 3.3, -3.0, 4.0), (14, 1.9, -3.0, 3.2), (16.6, .7, -3.0, 2.5)]
LO = [(-1, -3.4, -6.4, 3.8), (5, -3.3, -6.7, 4.3), (10.5, -3.2, -5.7, 3.4), (15.4, -3.9, -5.6, 2.3)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.4, .6)
EYE = {(1, 1): "g", (2, 1): "p", (1, 2): "i", (2, 2): "p", (3, 1): "i", (3, 2): "s"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("bill", (3, 2, 2), (0, -1.6, 17.3), (0, 0, 0), "hbill"), *pair("billc", (1, 2, 2), (1.85, -1.65, 16.7), (0, 24, 0), "hbill", .03), box("roof", (4, 2, 4), (0, .1, 16.4), (24, 0, 0), "hskin"), box("hook", (3, 1, 1), (0, -2.8, 17.9), (0, 0, 0), "hrim"),
        *pair("brow", (2, 1, 4), (4.2, 3.8, 7.2), (14, 12, -20), "hbrow"), *pair("brow2", (2, 1, 4), (4.5, 4.3, 4.0), (0, 4, -20), "hbrow"),
        *pair("horn", (2, 2, 3), (4.3, 4.5, .8), (18, -4, -24), "hhorn"), *pair("hornp", (1, 2, 1), (4.7, 5.7, -.2), (-24, 0, -24), "hhorn"),
        *pair("eye", (2, 4, 4), (4.75, 1.0, 5.0), (0, 9, 0), "heye"),
        *pair("cheek", (1, 4, 7), (4.4, -2.7, 7.6), (-3, 11, 0), "hskin"), *pair("jug", (1, 4, 4), (5.1, -2.0, 1.4), (0, -4, 0), "hskin"), *pair("nos", (1, 2, 4), (2.95, .55, 13.9), (18, 8, -10), "hnose"),
        *[c for i, (x, z) in enumerate(((2.35, 16.2), (2.7, 14.8), (2.95, 13.4), (3.2, 12.0))) for c in pair(f"ftooth{i}", (1, 1, 1), (x - .4, -3.3, z), (0, 8, 0), "ftooth", -.12)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.03 * k / 1.25, .5, 2.5), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbill", (3, 2, 3), (0, -4.9 - j[1], 16.3 - j[0]), (-4, 0, 0), "hjbill"), *pair("teeth", (1, 1, 7), (2.9, -3.0 - j[1], 8.8 - j[0]), (0, 10, 0), "hpeg"),
        box("tongue", (2, 1, 9), (0, -2.7 - j[1], 9.6 - j[0]), (-2, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (206, 194, 160) if i % 2 == 0 else (150, 134, 106)
    if r == "ftooth": return (236, 226, 200) if (i + j) % 2 == 0 or rw < 2 else (196, 182, 150)
    if r == "hhorn": return mul(co.HORN, 1.25 if face == "top" else 1.05 - .08 * j)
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
    if r == "hbrow": return mul(T(2.6) if co.v == "arctic" else co.face(x, y, z, 1, T), 1.06 if nr[1] > .6 else .88)
    return co.face(x, y, z, v, T)
