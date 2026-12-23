"""InGen Genes, head of the Lambeosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the skeletal of L. lambei by S. Hartman (skeletaldrawing.com), used only to take measurements: skull 0.82 m, deepest behind the eye,
a long narrow face that widens into a square bill turned down at the edge, deep jaw; the crest is a thin plate: a hatchet blade that rises above and before the eye
and a spur that points up and back.
Adult male: tall blade, long spur. Female: lower blade, short spur (Dodson 1975; others read the small ones as younger animals)."""
from kit67 import *
from skin import *
from niger_head import tube, arc, EYE
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-5, 4.6, -5.4, 3.6), (1, 8.0, -6.2, 5.2), (6.5, 9.4, -5.4, 5.5), (12, 8.6, -3.8, 4.4), (17, 5.6, -2.5, 3.5), (22, 3.4, -1.6, 3.4), (26.5, 2.7, -1.2, 4.0)]
LO = [(-3, -4.2, -8.8, 3.1), (5, -4.1, -7.5, 4.1), (12, -3.4, -6.0, 3.8), (19, -1.5, -4.8, 3.1), (25, -1.0, -4.1, 3.5)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -2.4, .8); CREST = (0, 4.2, 3.6)                         # hinges, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", .4, 31, 3, 4.5, "hbill"), *arc("rim", -1.6, 31.3, 1, 4.7, "hrim", 3), box("roof", (6, 2, 7), (0, 1.7, 26.4), (9, 0, 0), "hbill"),
        *pair("brow", (2, 2, 7), (4.5, 8.5, 6.0), (2, 5, -24), "hbrow"), *pair("eye", (2, 5, 5), (5.1, 5.6, 6.2), (0, 6, 0), "heye"),
        *pair("cheek", (2, 7, 8), (4.7, -2.4, 3.2), (12, 3, 0), "hskin"), *pair("lipfold", (1, 2, 10), (3.9, -2.9, 14.4), (-13, 7, 0), "hskin"),
        *pair("nos", (1, 2, 5), (3.6, 2.5, 23.6), (15, -8, -14), "hnose")], K))
    o = (CREST[2] * K, CREST[1] * K); at = lambda y, z: (0, y - o[1], z - o[0])
    m.add("crest", "head", CREST, (0, 0, 0), fine([
        box("cr_stem", (4, 9, 8), at(9.4, 9.0), (24, 0, 0), "hcrest"), box("cr_back", (3, 5, 8), at(9.6, 3.8), (14, 0, 0), "hcrest"),
        # male: tall blade that leans forward, corners cut in steps so that the edge reads as a rounded hatchet
        box("pm_blade", (3, 10, 7), at(13.6, 9.4), (10, 0, 0), "hcrest", .1), box("pm_edge", (3, 8, 9), at(15.2, 9.8), (10, 0, 0), "hcrest", .2), box("pm_cap", (3, 2, 6), at(19.6, 10.4), (10, 0, 0), "hcrest", .14), box("pm_fill", (3, 7, 5), at(12.2, 5.0), (-22, 0, 0), "hcrest", -.1),
        box("pm_spur", (2, 3, 12), at(11.2, -.8), (22, 0, 0), "hspur"), box("pm_tip", (1, 2, 3), at(13.6, -7.0), (30, 0, 0), "hspur"),
        box("pf_blade", (3, 8, 6), at(12.2, 9.0), (10, 0, 0), "hcrest", .1), box("pf_edge", (3, 5, 7), at(13.4, 9.3), (10, 0, 0), "hcrest", .2), box("pf_cap", (3, 1, 5), at(16.2, 9.7), (10, 0, 0), "hcrest", .14), box("pf_spur", (2, 3, 7), at(9.8, .6), (20, 0, 0), "hspur")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.62 * k, 2.8, 3.1), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -2.9 - j[1], 29.4 - j[0], 2, 3.8, "hjbill", 4),
        box("tongue", (3, 1, 13), (0, -2.0 - j[1], 14 - j[0]), (-6, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = dict(jaw=JAW, crest=CREST).get(bone, (0, 0, 0)); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot); rim, base = co.X
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[1], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 and 0 < a < 4 else ram[2])
    if r in ("hbrow", "hlid"): return T(1.9, .15)
    if r in ("hcrest", "hspur"):                                                                     # thin skin over bone: soft bands that follow the edge of the hatchet
        g = 1 + .07 * (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) + .05 * (BAY[j % 4][i % 4] / 16 - .5)
        if r == "hspur": d = 1 if z < (-3.4 if m else -.6) else .25
        else: d = max(0, math.hypot((y - (14.8 if m else 12.6)) * .8, z - 8.6) - (3.0 if m else 2.2)) / 3 if y > (12 if m else 11) else (z - 11.5) / 3
        col = mix(base, co.ridge, max(0, min(1, (y - 7.5) / 4)))                                     # grows out of the colour of the face
        return mul(mix(col, rim, .8 if d > .8 else .35 if d > .45 else 0), g * (.9 if face == "bottom" else 1.05 if nr[1] > .7 else 1))
    if r == "hrim": return mul(co.HORN, .85 if j else 1)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 26 else .06), 1.12 if face == "top" else 1.02 - .06 * j)
    if r == "hnose": return mul(ram[0], .6) if sf and j == 0 and 1 <= a <= 3 else mix(ram[2], co.HORN, .35)
    if face == "bottom" and bone == "head" and z > 12 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 9: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.5), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 4.0) ** 2 + (z + .4) ** 2 < 1.4: return mul(ram[0], .9)                            # ear
    if 7.2 < (y - 5.6) ** 2 + (z - 6.2) ** 2 < 17 and x > 3.4: t -= .5
    if sf and 10 < z < 20 and y < 1 and (z * .8 + y) % 4.6 < .8: t -= .5                               # folds of the cheek
    return co.face(T(t), "head", x, y, z, v)
