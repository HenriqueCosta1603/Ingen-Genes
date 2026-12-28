"""InGen Genes, head of the Scelidosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). Outline from the silhouette by S. Hartman, details after Norman (2020).
Fact: low and long, triangular from above, snout flat on top, large round eye with a bony brow, a tiny beak with teeth behind it at the front of the upper jaw, a pair of short curved horns that point back from the rear
corners of the roof, a small blunt horn behind the cheek, deep jaw at the rear. Guess: cheeks, lips, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # half pixels (1.9 cm): x, y up, z towards the beak
UP = [(-2, 3.4, -2.6, 4.4), (2, 4.2, -2.8, 4.9), (6, 3.7, -2.8, 4.3), (10, 2.4, -2.9, 3.4), (14, .8, -3.1, 2.4), (16.6, -.6, -3.3, 1.7)]
LO = [(-1, -2.8, -5.0, 3.9), (4, -2.9, -5.6, 3.7), (9, -3.0, -5.2, 2.9), (14.8, -3.3, -4.6, 1.7)]
JAW = (0, -1.4, .2)
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (7, 6, 3), (0, .2, -3.0), (-10, 0, 0), "hskin"),
        box("bill", (3, 3, 2), (0, -2.0, 17.0), (12, 0, 0), "hbill"), box("nasal", (3, 1, 9), (0, 2.5, 10.6), (24, 0, 0), "hroof"), box("crown", (6, 1, 5), (0, 4.3, 2.4), (-4, 0, 0), "hroof"),
        *pair("brow", (2, 1, 5), (4.4, 3.6, 5.8), (8, 10, -16), "horn"),
        # the horns of the rear corners: short, curved, back and up
        *pair("sq", (3, 3, 4), (2.9, 4.4, -1.4), (22, -12, 0), "horn"), *pair("sqa", (2, 2, 4), (3.5, 5.8, -4.2), (28, -12, 0), "horntip"), *pair("pm_sqt", (1, 1, 3), (3.9, 7.0, -6.6), (22, -10, 0), "horntip"),
        *pair("qj", (2, 2, 3), (4.5, -1.8, -.6), (10, -20, 0), "horn"),
        *pair("eye", (2, 4, 4), (4.25, .9, 5.6), (0, 14, 0), "heye"), *pair("nos", (1, 2, 2), (2.3, -.6, 14.2), (22, 14, 0), "hnose"),
        *pair("tth", (1, 2, 4), (1.7, -3.2, 13.6), (0, 14, 0), "hteeth"), *pair("cheek", (1, 3, 7), (3.7, -3.0, 7.6), (-2, 13, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.55 * k, .45, 2.8), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (.60 * k * 2 / 2, 0, 0), (0, 14 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.60, hs=.95, diag=0), box("jbill", (2, 2, 3), (0, -4.0 - o[1], 15.0 - o[0]), (-10, 0, 0), "hjbill"), box("tongue", (3, 1, 8), (0, -2.9 - o[1], 8.0 - o[0]), (-3, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; X = co.X; m = co.male
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)                                          # noqa: E731
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "heye":
        dark = mix(ram[0], co.head_, .30)
        if not sf: return dark
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, dark)
    if r == "hlid": return mix(T(1.8, .15), co.head_, .6)
    if r == "hroof": return mul(co.face(T(2.2, .3), x, y, z, .97, False), .94 if (i + j) % 3 == 0 else 1.04)                      # small bones grown on to the roof
    if r == "hteeth": return (226, 218, 196) if j == rh - 1 and sf and a % 2 == 0 else mul(ram[1], .8)
    if r == "horn" and c.key.endswith("brow"): return mul(mix(X[1], co.head_, .65), 1.05 if face == "top" else .85)
    if r == "horn": return mul(mix(X[1], X[0], .25 + .1 * (j % 2)), (.84 if (j if sf else i) % 3 == 1 else 1) * (1.06 if nr[1] > .4 else .94))      # furrows along the horn
    if r == "horntip": return mul(X[0], .98 if (j if sf else i) % 2 == 0 else .88)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[2], .15), 1.12 if face == "top" else 1.02 - .06 * j)
    if r == "hnose": return mul(ram[0], .45) if sf and a < 2 and j else mix(T(1.6, .2), co.head_, .6)
    if face == "bottom" and bone == "head" and z > 7 and x < 2.4: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        return co.face(T(4.0 if v > .15 else 4.8, .25), x, y, z, v, True)
    t = interp([(0, 4.6), (.25, 4.0), (.42, 3.2), (.62, 2.6), (.80, 2.2), (.95, 1.8)], v)
    if sf and (math.floor(z) % 3 == 0 or math.floor(y + (1.5 if math.floor(z / 3) % 2 else 0)) % 3 == 0) and z > 7.5: t -= .7     # scales of the cheek
    return co.face(T(t), x, y, z, v, False)
