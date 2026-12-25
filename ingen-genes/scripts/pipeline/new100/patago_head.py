"""InGen Genes, head of the Patagotitan, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
No skull of Patagotitan is known. The outline follows the head that S. Hartman gives it in his skeletal (skeletaldrawing.com, only measured) and the skulls of its relatives Sarmientosaurus and Tapuiasaurus:
high at the eye, a long face that slopes down, a snout a little wider than the waist behind it, rounded in front, narrow teeth like pencils only at the front, the bony nostril high on the face.
Guess: lips, the soft nostrils, the folds of the throat, the colours."""
from kit67 import *
from skin import *
from niger_head import tube, arc
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}
K = 2                                                              # half pixels: x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-6, 4.6, -4.0, 3.9), (-1, 7.2, -5.2, 4.9), (4, 7.7, -5.6, 5.2), (9, 6.6, -5.4, 4.8), (14, 4.5, -4.8, 3.9), (19, 1.6, -4.6, 3.8), (22.6, -.6, -4.5, 3.9)]
LO = [(-2, -4.1, -7.6, 3.8), (6, -4.6, -8.7, 4.4), (13, -4.5, -8.0, 3.8), (18, -4.6, -7.3, 3.72), (20.6, -4.7, -7.0, 3.3)]
JAW = (0, -2.7, .6)                                                # hinge, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("lip", -3.0, 25.8, 3, 4.1, "hlip"), *arc("peg", -5.0, 25.2, 1, 3.7, "hpeg", 2), box("roof", (5, 3, 7), (0, -1.3, 22.4), (30, 0, 0), "hskin"), box("tip", (4, 2, 3), (0, -1.9, 24.6), (42, 0, 0), "hskin"),
        *pair("brow", (2, 2, 8), (4.2, 6.7, 4.6), (4, 5, -24), "hbrow"), *pair("eye", (2, 4, 4), (4.85, 3.5, 5.4), (0, 6, 0), "heye"),
        *pair("cheek", (2, 6, 8), (4.5, -3.0, 2.8), (10, 4, 0), "hskin"),                          # jaw muscle
        *pair("nos", (2, 3, 7), (2.3, 3.5, 14.2), (25, 5, -20), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.60 * k, 1.7, 2.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.75, hs=.95, diag=0),
        *arc("jlip", -6.3 - o[1], 24.4 - o[0], 2, 3.8, "hjlip"), *arc("jpeg", -5.2 - o[1], 23.8 - o[0], 1, 3.4, "hpeg", 2),
        box("tongue", (4, 1, 12), (0, -4.6 - o[1], 12 - o[0]), (0, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -8.4; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (214, 202, 172) if i % 2 == 0 else (150, 132, 104)
    if r == "heye":
        if not sf: return co.face(ram[1], x, y, z, .7)
        e = EYE.get((a, j)); eye = co.eye; d = co.face(ram[1], x, y, z, .7)
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.8, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .55) if sf and j == 1 and 2 <= a <= 4 else co.face(T(2.0, .2), x, y, z, .9)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 3.4: return MOUTH
    if bone == "jaw" and face == "top": return MOUTH if x < 2.6 else GUM if x < 3.4 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        edge = j == rh - 1 if r == "hlip" else j == 0
        if face not in ("top", "bottom") and edge: return mix(ram[1], co.HORN, .35)
        return co.face(T(2.5 + .4 * j if r == "hlip" and face not in ("top", "bottom") else 2.4 if r == "hlip" else 4.0, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 7: return mul(ram[1], .9)                                           # line of the mouth
        return co.face(T(3.9 if v > .2 else 4.8, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.3), (.40, 3.4), (.62, 2.8), (.80, 2.3), (.95, 1.8)], v)
    if sf and (y - 2.4) ** 2 + (z + 1.6) ** 2 < 1.3: return mul(ram[0], .9)                          # ear
    if 5 < (y - 3.4) ** 2 + (z - 5.4) ** 2 < 14 and x > 3.4: t -= .45                              # soft shade round the eye, no colour
    if sf and 10 < z < 21 and y < -1 and (z * .9 + y) % 4.6 < .9: t -= .5                            # folds of the cheek
    return co.face(T(t), x, y, z, v)
