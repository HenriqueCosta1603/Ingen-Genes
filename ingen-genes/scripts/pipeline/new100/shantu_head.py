"""InGen Genes, head of the Shantungosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). Frame of the head of its closest relative, the Edmontosaurus (no. 33), every section measured anew.
Fact: skull 1.63 m, longer against the body than in any relative; low and flat, no crest; huge hollow round the nostril; broad toothless bill with a thick lip-like rim; toothless gap; about 1,500 teeth packed into four grinding blocks.
Guess: soft skin over the hollow of the nose, which the male can puff out; its colour."""
from kit67 import *
from skin import *
from niger_head import tube, arc
from maia_head import EYE
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-4, 6.4, -5.0, 3.7), (2, 9.0, -6.4, 5.4), (8, 9.2, -5.8, 5.8), (14, 8.2, -4.5, 5.0), (21, 6.9, -3.1, 3.9), (29, 5.7, -2.4, 3.2), (36, 4.6, -2.2, 3.8), (42, 3.2, -1.8, 4.6)]
LO = [(-1, -5.0, -9.2, 3.2), (8, -5.0, -10.2, 4.3), (17, -4.0, -9.2, 3.9), (27, -2.2, -7.6, 2.9), (37, -2.2, -7.2, 3.8)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -2.7, .9)                                               # hinge, in model pixels
GIFT = (0, -2.6, 18.6)                                            # what it holds in the bill


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -.2, 44.2, 5, 5.2, "hbill"), *arc("rim", -4.0, 45.6, 3, 5.7, "hrim", 3), box("roof", (8, 2, 8), (0, 2.5, 40.4), (20, 0, 0), "hbill"),
        *pair("billside", (2, 5, 8), (4.1, -1.0, 38.8), (6, 14, 0), "hbill", -.05),
        *pair("brow", (2, 2, 8), (5.2, 8.3, 9.8), (4, 6, -26), "hbrow"), *pair("eye", (2, 5, 5), (5.45, 5.3, 10.8), (0, 8, 0), "heye"),
        *pair("cheek", (2, 7, 9), (5.0, -2.4, 5.0), (12, 3, 0), "hskin"), *pair("lipfold", (1, 2, 16), (3.9, -3.0, 20.0), (-4, 7, 0), "hskin"),
        *pair("nos", (1, 4, 13), (3.1, 2.9, 31.6), (9, -8, -10), "hnose"), *pair("nosr", (1, 1, 15), (2.8, 5.3, 28.8), (10, -7, -10), "hskin"),
        # the skin over the hollow of the nose: a soft pad, high on the male, a low fold on the female
        *pair("pm_sac", (2, 4, 9), (3.0, 3.6, 28.2), (9, -7, -8), "hsac", .1), box("pm_sact", (5, 2, 10), (0, 6.2, 27.6), (9, 0, 0), "hsac", .08), box("pm_sacf", (4, 2, 5), (0, 5.0, 33.6), (24, 0, 0), "hsac", .02),
        *pair("pf_sac", (1, 3, 7), (3.1, 4.2, 26.6), (9, -7, -8), "hsac", .05)], K))
    m.add("gift", "head", GIFT, (0, 0, 0), [])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.86 * k, 2.65, 5.4), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 8 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -5.0 - j[1], 42.2 - j[0], 3, 4.7, "hjbill", 6),
        box("tongue", (3, 1, 19), (0, -3.4 - j[1], 20 - j[0]), (-3, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = dict(jaw=JAW).get(bone, (0, 0, 0)); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot); sac = co.X
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[1], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 and 0 < a < 4 else ram[2])
    if r in ("hbrow", "hlid"): return co.face(T(1.9, .15), "head", x, y, z, .9)
    if r == "hsac":                                                                                 # thin wrinkled skin, flushed towards the middle of the pad
        e = max(0, 1 - abs(z - 28) / 7); return mul(mix(ram[2], sac, (.62 if m else .3) * (.35 + .65 * e)), (.86 if (math.floor(z * 1.0) + (j if sf else i) // 2) % 3 == 0 else 1.04))
    if r == "hrim": return mul(co.HORN, (.98 if i % 2 else .82) * (1.05 if j == 0 else .92))        # the hanging edge of horn, with upright grooves
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 41 else .06), 1.12 if face == "top" else (1.03 if i % 2 else .93) - .04 * j)
    if r == "hnose": return mul(ram[0], .55) if sf and 0 < j < rh - 1 and 1 <= a <= 3 else mix(ram[2], co.HORN, .22)      # only the front of the hollow is open
    if face == "bottom" and bone == "head" and z > 14 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 11: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.5), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 4.0) ** 2 + (z - 1.0) ** 2 < 1.4: return mul(ram[0], .9)                          # ear
    if 7.2 < (y - 5.3) ** 2 + (z - 10.8) ** 2 < 17 and x > 3.6: t -= .5
    if sf and 14 < z < 28 and y < 1 and (z * .8 + y) % 4.6 < .8: t -= .5                             # folds of the cheek
    if sf and z < 1.5 and (z + y * .25) % 2.4 < .8: t -= .4                                          # folds behind the jaw
    return co.face(T(t), "head", x, y, z, v)
