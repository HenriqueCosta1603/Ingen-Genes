"""InGen Genes, head of the Maiasaura, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the skeletal of the adult by S. Hartman (skeletaldrawing.com) and on the skull roofs in McFeeters et al. 2021 (Acta Palaeontologica Polonica 66),
used only to take measurements: holotype skull 0.82 m; straight flat forehead, long low muzzle, large long nostril, blunt square bill, deep jaw.
Identity: the crest is not a comb along the head but a short wall ACROSS it, just before the eyes: a half circle seen from the front, hollowed like a dish on the side of the muzzle.
Adult male: higher wall with a coloured dish. Female: lower wall (which sex had the larger crest is not known)."""
from kit67 import *
from skin import *
from niger_head import tube, arc
EYE = {(a, j): ch for j, r in enumerate((".iii.", "ippgi", "ipppi", "ipppi", ".sss.")) for a, ch in enumerate(r) if ch != "."}      # large dark pupil: a gentle look
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-4, 5.4, -4.8, 3.6), (1.4, 9.2, -5.8, 5.2), (8, 9.7, -5.0, 5.5), (12.5, 8.0, -3.9, 5.0), (17, 6.2, -3.4, 3.9), (22.5, 4.3, -3.4, 3.2), (27.5, 3.1, -3.1, 3.5), (30.5, 1.9, -3.0, 3.9)]
LO = [(-1.5, -4.6, -8.4, 3.0), (5.5, -4.6, -9.4, 4.0), (12.5, -3.9, -8.4, 3.7), (19, -3.4, -7.3, 3.0), (25.5, -3.1, -7.0, 3.3)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -2.5, .7); CREST = (0, 4.0, 6.0)                         # hinges, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -1.4, 30.6, 3, 4.3, "hbill"), *arc("rim", -3.6, 31.0, 2, 4.6, "hrim", 3), box("roof", (6, 2, 6), (0, .9, 29.0), (14, 0, 0), "hbill"),
        *pair("brow", (2, 2, 7), (4.7, 8.4, 7.0), (0, 6, -26), "hbrow"), *pair("eye", (2, 5, 5), (5.0, 5.2, 8.6), (0, 8, 0), "heye"),
        *pair("cheek", (2, 7, 8), (4.6, -2.6, 4.0), (12, 3, 0), "hskin"), *pair("lipfold", (1, 2, 11), (3.8, -3.3, 15.4), (-4, 7, 0), "hskin"),
        *pair("nos", (1, 3, 8), (3.1, 1.7, 24.6), (17, -3, -12), "hnose"), *pair("nosr", (1, 1, 9), (2.9, 3.9, 23.6), (15, -3, -12), "hskin")], K))
    o = (CREST[2] * K, CREST[1] * K); at = lambda x, y, z: (x, y - o[1], z - o[0])
    m.add("crest", "head", CREST, (0, 0, 0), fine([
        # the wall, five plates that make half a circle; it leans a little forward
        box("cr_foot", (10, 3, 2), at(0, 8.6, 11.6), (10, 0, 0), "hcrest", .04),
        box("pm_mid", (5, 5, 2), at(0, 10.8, 12.0), (10, 0, 0), "hcrest"), *pair("pm_side", (3, 5, 2), at(3.5, 9.8, 11.9), (10, 0, -24), "hcrest", .05), *pair("pm_low", (2, 3, 2), at(4.9, 7.9, 11.6), (10, 0, -44), "hcrest", .1),
        box("pf_mid", (5, 3, 2), at(0, 10.0, 11.9), (10, 0, 0), "hcrest"), *pair("pf_side", (3, 3, 2), at(3.4, 9.2, 11.8), (10, 0, -22), "hcrest", .05), *pair("pf_low", (2, 2, 2), at(4.7, 7.7, 11.5), (10, 0, -42), "hcrest", .1),
        # keel in the middle of the dish and its two edges, that run out on the muzzle
        box("cr_keel", (1, 2, 6), at(0, 6.5, 15.0), (22, 0, 0), "hcrest", .1), *pair("cr_edge", (1, 3, 6), at(4.1, 4.9, 14.6), (22, -12, 0), "hcrest", .1)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.62 * k, 2.6, 4.3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 8 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -5.4 - j[1], 28.4 - j[0], 3, 3.8, "hjbill", 4),
        box("tongue", (3, 1, 13), (0, -3.6 - j[1], 14 - j[0]), (-3, 0, 0), "tongue")], K))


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
    if r == "hcrest":
        g = 1 + .07 * (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) + .05 * (BAY[j % 4][i % 4] / 16 - .5)
        R = math.hypot(x, y - 6.2); hi = 6.6 if m else 5.0
        if c.key.startswith(("cr_keel", "cr_edge")): return mul(mix(ram[1], base, .5), g)
        if face == "north" or nr[2] < -.6: return mul(mix(base, ram[1], .4), g)                       # the back of the wall is plain
        return mul(mix(mix(base, co.ridge, max(0, min(1, (y - 6.6) / 3)) * (1 if m else .7)), rim, .85 if R > hi - .9 else 0), g * (1.05 if face == "top" else 1))
    if r == "hrim": return mul(co.HORN, .85 if j else 1)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 28 else .06), 1.12 if face == "top" else 1.02 - .06 * j)
    if r == "hnose": return mul(ram[0], .55) if sf and 0 < j < rh - 1 and 2 <= a <= rw - 2 else mix(ram[2], co.HORN, .35)
    if face == "bottom" and bone == "head" and z > 12 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 9: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.5), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 4.0) ** 2 + (z - .8) ** 2 < 1.4: return mul(ram[0], .9)                            # ear
    if 7.2 < (y - 5.2) ** 2 + (z - 8.6) ** 2 < 17 and x > 3.4: t -= .5
    if sf and 11 < z < 21 and y < 1 and (z * .8 + y) % 4.6 < .8: t -= .5                               # folds of the cheek
    return co.face(T(t), "head", x, y, z, v)
