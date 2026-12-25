"""InGen Genes, head of the Saltasaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Of the skull only the back of the brain case and some pieces of the snout were found (Powell 1992, 2003). The outline follows the skeletal of its closest relative Neuquensaurus (Otero 2010, fig. 1)
and the whole skulls of the titanosaurs Nemegtosaurus and Tapuiasaurus: small, high at the eye, one long slope down to a rounded snout, teeth like pencils only at the front, the bony nostril high on the face.
Guess: lips, the soft nostrils, the beads round the eye (its unhatched relatives from Auca Mahuevo had skin of small beads), the colours."""
from kit67 import *
from skin import *
from niger_head import tube, arc
import patago_head as PH
K = 1.8                                                            # everything below in these units to the model pixel: x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-5, 4.0, -3.6, 3.4), (-1, 6.0, -4.6, 4.3), (3, 6.5, -4.9, 4.6), (7, 5.6, -4.7, 4.2), (11, 3.9, -4.3, 3.5), (15, 1.6, -4.1, 3.0), (18, -.3, -4.0, 2.8)]
LO = [(-2, -3.7, -6.7, 3.4), (4, -4.1, -7.6, 3.9), (10, -4.0, -7.0, 3.35), (14, -4.1, -6.4, 3.0), (17.2, -4.2, -6.1, 2.6)]
JAW = (0, -2.6, .4)                                                # hinge, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("lip", -2.7, 20.8, 3, 3.2, "hlip", 4), box("peg", (4, 1, 2), (0, -4.5, 18.9), (0, 0, 0), "hpeg"), *pair("pegs", (1, 1, 4), (2.2, -4.45, 16.6), (0, 14, 0), "hpeg"), *pair("lips", (1, 3, 10), (2.75, -2.9, 13.4), (0, 3, 0), "hlip"), box("roof", (4, 3, 6), (0, -1.0, 17.8), (30, 0, 0), "hskin"), box("tip", (3, 2, 3), (0, -1.5, 19.6), (42, 0, 0), "hskin"),
        *pair("brow", (2, 2, 7), (3.7, 5.6, 3.8), (4, 5, -24), "hbrow"), *pair("eye", (2, 4, 4), (4.25, 2.6, 4.4), (0, 6, 0), "heye"),
        *pair("cheek", (2, 5, 7), (3.95, -2.8, 2.2), (10, 4, 0), "hskin"),                         # jaw muscle
        *pair("nos", (2, 3, 6), (2.0, 2.9, 11.2), (28, 5, -20), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.74 * k, 1.45, 2.45), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.75, hs=.95, diag=0),
        *arc("jlip", -5.7 - o[1], 19.8 - o[0], 2, 3.2, "hjlip", 4), *pair("jlips", (1, 2, 8), (2.45, -5.5 - o[1], 12.6 - o[0]), (0, 3, 0), "hjlip"), box("jpeg", (3, 1, 2), (0, -4.7 - o[1], 17.7 - o[0]), (0, 0, 0), "hpeg"),
        box("tongue", (4, 1, 9), (0, -4.1 - o[1], 9.5 - o[0]), (0, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -7.4; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (214, 202, 172) if i % 2 == 0 else (150, 132, 104)
    if r == "heye":
        if not sf: return co.face(ram[1], x, y, z, .7)
        e = PH.EYE.get((a, j)); eye = co.eye; d = co.face(ram[1], x, y, z, .7)
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.8, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .55) if sf and j == 1 and 2 <= a <= 3 else co.face(T(2.0, .2), x, y, z, .9)
    if face == "bottom" and bone == "head" and z > 7 and nr[1] < 0 and x < 3.0: return MOUTH
    if bone == "jaw" and face == "top": return MOUTH if x < 2.3 else GUM if x < 3.0 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        edge = j == rh - 1 if r == "hlip" else j == 0
        if face not in ("top", "bottom") and edge: return mix(ram[1], co.HORN, .35)
        return co.face(T(2.5 + .4 * j if r == "hlip" and face not in ("top", "bottom") else 2.4 if r == "hlip" else 4.0, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 5.5: return mul(ram[1], .9)                                         # line of the mouth
        return co.face(T(3.9 if v > .2 else 4.8, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.3), (.40, 3.4), (.62, 2.8), (.80, 2.3), (.95, 1.8)], v)
    if sf and (y - 1.8) ** 2 + (z + 1.2) ** 2 < 1.2: return mul(ram[0], .9)                          # ear
    if 5 < (y - 2.6) ** 2 + (z - 4.4) ** 2 < 13 and x > 3.0: t -= .45                              # soft shade round the eye, no colour
    if v > .62 and z < 9 and (int(x + 9) + int(z + 9)) % 3 == 0: t += .55                           # small beads on the crown
    if sf and 8 < z < 17 and y < -1 and (z * .9 + y) % 4.4 < .9: t -= .5                             # folds of the cheek
    return co.face(T(t), x, y, z, v)
