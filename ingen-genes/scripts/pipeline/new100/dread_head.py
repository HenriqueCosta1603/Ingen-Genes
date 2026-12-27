"""InGen Genes, head of the Dreadnoughtus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Of its head only a piece of the upper jaw is known. The outline follows the head that S. Hartman gives it in his skeletal (skeletaldrawing.com, only measured):
short and high, arched over the eye where the bony nostrils open, then steep down to a broad, blunt snout with spoon shaped front teeth in a curve.
Guess: lips, the soft nostrils low on the snout, the folds of cheek and throat, the colours."""
from kit67 import *
from skin import *
from niger_head import tube, arc
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}
K = 3                                                              # thirds of a pixel: x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-7, 6.4, -5.6, 5.0), (-1, 10.0, -6.8, 6.3), (5, 12.0, -7.2, 6.6), (11, 11.8, -7.0, 6.1), (16, 9.2, -6.6, 5.2), (21, 4.6, -6.3, 5.0), (26.4, -.2, -6.0, 5.0)]
LO = [(-3, -5.4, -9.4, 4.7), (6, -6.1, -11.0, 5.3), (14, -6.0, -10.4, 4.8), (20, -6.1, -9.6, 4.6), (24, -6.2, -9.0, 4.1)]
JAW = (0, -2.4, .4)                                                # hinge, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("lip", -4.7, 29.4, 4, 5.0, "hlip"), *arc("peg", -6.6, 28.7, 2, 4.6, "hpeg", 2), box("roof", (6, 3, 8), (0, -.6, 25.4), (38, 0, 0), "hskin"), box("tip", (5, 3, 3), (0, -2.6, 28.0), (50, 0, 0), "hskin"),
        box("arch", (5, 3, 9), (0, 11.0, 9.4), (8, 0, 0), "hskin", .03),                               # the bony bow over the nostrils
        *pair("brow", (2, 2, 8), (5.6, 7.9, 3.6), (2, 5, -24), "hbrow"), *pair("eye", (2, 4, 4), (6.15, 4.6, 4.4), (0, 6, 0), "heye"),
        *pair("cheek", (2, 8, 9), (5.6, -3.0, 2.4), (10, 4, 0), "hskin"),                            # jaw muscle
        *pair("gum", (1, 3, 9), (4.9, -3.2, 15.5), (6, 6, 0), "hskin"),
        *pair("nos", (2, 4, 7), (3.2, 6.6, 17.8), (42, 5, -20), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.35 * k, 1.53, 1.47), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.75, hs=.95, diag=0),
        *arc("jlip", -8.3 - o[1], 27.6 - o[0], 2, 4.6, "hjlip"), *arc("jpeg", -7.0 - o[1], 26.9 - o[0], 1, 4.2, "hpeg", 2),
        box("tongue", (5, 1, 14), (0, -6.0 - o[1], 14 - o[0]), (0, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -10.6; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (214, 202, 172) if i % 2 == 0 else (150, 132, 104)
    if r == "heye":
        if not sf: return co.face(ram[1], x, y, z, .7)
        e = EYE.get((a, j)); eye = co.eye; d = co.face(ram[1], x, y, z, .7)
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.8, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .55) if sf and j == 1 and 2 <= a <= 4 else co.face(T(2.0, .2), x, y, z, .9)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 4.2: return MOUTH
    if bone == "jaw" and face == "top": return MOUTH if x < 3.4 else GUM if x < 4.2 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        edge = j == rh - 1 if r == "hlip" else j == 0
        if face not in ("top", "bottom") and edge: return mix(ram[1], co.HORN, .35)
        return co.face(T(2.5 + .4 * j if r == "hlip" and face not in ("top", "bottom") else 2.4 if r == "hlip" else 4.0, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 7: return mul(ram[1], .9)                                           # line of the mouth
        return co.face(T(3.9 if v > .2 else 4.8, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.3), (.40, 3.4), (.62, 2.8), (.80, 2.3), (.95, 1.8)], v)
    if sf and (y - 1.4) ** 2 + (z + 3.2) ** 2 < 1.5: return mul(ram[0], .9)                          # ear
    if 5 < (y - 4.4) ** 2 + (z - 4.2) ** 2 < 16 and x > 4: t -= .45                              # soft shade round the eye, no colour
    if sf and 10 < z < 21 and y < -1 and (z * .9 + y) % 4.6 < .9: t -= .5                            # folds of the cheek
    return co.face(T(t), x, y, z, v)
