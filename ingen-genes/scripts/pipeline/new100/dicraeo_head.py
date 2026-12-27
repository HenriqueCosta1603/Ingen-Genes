"""InGen Genes, head of the Dicraeosaurus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Measured on the skull rebuilt by Janensch (1935, fig. 114; only used to take measurements): 60 cm long without the teeth, the row of teeth laid level, one third of a pixel = 2.3 cm.
Fact: the face falls in one straight slope from the crown to the lips; deepest behind the eye; muzzle short and cut off square, thin peg teeth only in front; lower jaw deepest at the chin; a hole in the roof of the skull behind the eyes, larger than in any
relative, that Janensch took for the seat of a third eye that feels light. Here it is a small pale window in the skin of the crown.
Guess: that window, lips, the fleshy nostril low on the snout, colours."""
from kit67 import *
from skin import *
from niger_head import tube
from europa_head import arc
EYE = {(a, j): ch for j, r in enumerate((".iii.", "igppi", "ipppi", ".iss.")) for a, ch in enumerate(r) if ch != "."}
K = 3
#        z, top, bottom, half width of the upper head
UP = [(-2.5, 4.0, -2.4, 4.2), (1.2, 6.4, -3.6, 5.2), (4.6, 7.0, -4.6, 5.3), (8.6, 5.6, -5.0, 4.6), (12.6, 3.2, -5.1, 3.8), (17, .8, -5.2, 3.5), (21.2, -1.4, -5.3, 3.5)]
LO = [(-.5, -3.8, -6.6, 4.5), (6, -5.2, -8.4, 4.4), (12, -5.4, -8.8, 3.7), (17, -5.5, -9.6, 3.3), (20.6, -5.6, -9.8, 3.2)]
JAW = (0, -1.4, .3)
GIFT = (0, -1.75, 6.9)                                             # a torch lies across the front teeth, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (7, 7, 5), (0, .6, -3.2), (-20, 0, 0), "hskin"),
        *arc("lip", -3.4, 23.2, 4, 3.8, "hlip"), *arc("peg", -5.9, 22.7, 2, 3.4, "hpeg", 2), *pair("spoon", (1, 1, 6), (3.2, -5.6, 17.6), (0, 2, 0), "hpeg"),
        *pair("lipside", (1, 2, 9), (3.45, -4.5, 16.6), (0, 2, 0), "hlip"),
        *pair("brow", (2, 2, 7), (4.55, 6.0, 4.0), (6, 5, -26), "hbrow"), *pair("eye", (2, 4, 5), (4.75, 3.1, 4.6), (0, 7, 0), "heye"),
        *pair("cheek", (2, 6, 6), (4.6, -2.8, 1.2), (12, 5, 0), "hskin"), *pair("nos", (1, 2, 3), (3.1, -1.7, 19.6), (30, 3, 0), "hnose"),
        box("third", (3, 1, 3), (0, 6.75, .6), (-22, 0, 0), "hthird")], K))
    m.add("gift", "head", GIFT, (0, 0, 0), [])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.0 * k, 1.04, 1.54), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 6), (0, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.8, hs=.95, diag=0),
        *arc("jlip", -7.8 - o[1], 22.4 - o[0], 4, 3.6, "hjlip"), *arc("jpeg", -5.8 - o[1], 21.9 - o[0], 2, 3.0, "hpeg", 2),
        box("tongue", (4, 1, 11), (0, -5.5 - o[1], 11 - o[0]), (0, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -9.6; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (222, 210, 180) if i % 2 == 0 else (164, 144, 112)
    if r == "hthird": return mix(ram[5], (206, 190, 170), .45) if face == "top" and i == 1 and j == 1 else mix(ram[4], (196, 170, 150), .3) if face == "top" else ram[2]
    if r == "heye":
        d = co.face(T(2.0, .1), x, y, z, .7)
        if not sf: return d
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.8, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .45) if sf and (a, j) in ((1, 0), (1, 1)) else mix(co.face(T(2.6, .2), x, y, z, .7), ram[3], .14)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 2.8: return MOUTH
    if bone == "jaw" and face == "top" and r != "hjlip": return MOUTH if x < 2.2 else GUM if x < 3 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        edge = j == rh - 1 if r == "hlip" else j == 0 and c.key[:4] == "jlip"
        if face not in ("top", "bottom") and edge: return co.face(mix(T(2.4, .2), GUM, .16), x, y, z, v)
        return co.face(T(2.5 + .25 * j if face not in ("top", "bottom") else 2.4 if r == "hlip" else 3.8, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 8: return mul(ram[1], .9)
        return co.face(T(3.7 if v > .2 else 4.6, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.2), (.40, 3.4), (.62, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - .6) ** 2 + (z + 1.0) ** 2 < 1.3: return mul(ram[0], .9)                          # ear
    if 6 < (y - 3.1) ** 2 + (z - 4.4) ** 2 < 14 and x > 3.4: t -= .45                              # soft shade round the eye, no colour
    if ((z - 9.8) / 2.6) ** 2 + ((y - .2 + .5 * (z - 9.8)) / 1.9) ** 2 < 1 and x > 2.4: t -= .5         # skin sunk over the opening before the eye
    if sf and 5 < z < 14 and y < -2.4 and (z * .9 + y) % 4.6 < .9: t -= .4                             # folds of the cheek
    return co.face(T(t), x, y, z, v)
