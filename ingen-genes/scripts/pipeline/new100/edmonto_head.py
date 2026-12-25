"""InGen Genes, head of the Edmontosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the skeletal of E. annectens by S. Hartman (skeletaldrawing.com, skull 1.18 m) with the soft parts of Sereno et al. 2025 (Science), used only
to take measurements: long low skull, flat forehead, huge nostril hollow roofed by skin, narrow waist before a broad bill, bill of horn that hangs well below the bone, toothless gap behind it.
Identity: the comb of soft skin on the back of the head (Bell et al. 2014): no bone in it, rounded, in two lobes like the comb of a rooster.
Adult male: high comb. Female: low comb (guess: nobody knows which sex had the larger one)."""
from kit67 import *
from skin import *
from niger_head import tube, arc
from maia_head import EYE
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-4, 6.6, -5.0, 3.6), (2, 9.6, -6.2, 5.3), (8, 9.9, -5.6, 5.7), (13, 9.2, -4.4, 5.0), (19, 7.9, -3.0, 3.8), (26, 6.5, -2.3, 3.0), (32, 5.2, -2.3, 3.5), (37, 3.6, -1.8, 4.1)]
LO = [(-1, -5.0, -8.8, 3.1), (7, -5.0, -9.8, 4.2), (15, -4.0, -9.0, 3.8), (24, -2.2, -7.4, 2.8), (32, -2.2, -7.0, 3.4)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -2.7, .9); CREST = (0, 4.6, 2.4)                         # hinges, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -.2, 39.2, 5, 4.5, "hbill"), *arc("rim", -4.0, 40.6, 3, 4.9, "hrim", 3), box("roof", (6, 2, 8), (0, 2.6, 35.6), (22, 0, 0), "hbill"),
        *pair("billside", (2, 5, 7), (3.7, -1.0, 34.4), (6, 14, 0), "hbill", -.05),
        *pair("brow", (2, 2, 8), (5.1, 9.0, 9.6), (3, 6, -26), "hbrow"), *pair("eye", (2, 5, 5), (5.4, 6.0, 10.6), (0, 8, 0), "heye"),
        *pair("cheek", (2, 7, 9), (5.0, -2.4, 5.0), (12, 3, 0), "hskin"), *pair("lipfold", (1, 2, 14), (3.8, -3.0, 18.4), (-4, 7, 0), "hskin"),
        *pair("nos", (1, 4, 12), (2.9, 3.6, 28.0), (12, -6, -10), "hnose"), *pair("nosr", (1, 1, 14), (2.7, 6.2, 25.8), (12, -6, -10), "hskin")], K))
    o = (CREST[2] * K, CREST[1] * K); at = lambda x, y, z: (x, y - o[1], z - o[0])
    m.add("crest", "head", CREST, (0, 0, 0), fine([
        # soft comb: a high lobe over the eyes and a lower one that hangs over the nape
        box("pm_foot", (5, 3, 14), at(0, 10.2, 5.0), (0, 0, 0), "hcrest", .04), box("pm_a", (4, 4, 11), at(0, 13.2, 5.6), (-4, 0, 0), "hcrest"), box("pm_b", (3, 3, 7), at(0, 16.0, 5.4), (-6, 0, 0), "hcrest"), box("pm_e", (3, 3, 5), at(0, 14.4, 10.2), (46, 0, 0), "hcrest", -.03), box("pm_g", (3, 3, 5), at(0, 14.6, .4), (-40, 0, 0), "hcrest", -.05),
        box("pm_front", (3, 3, 7), at(0, 11.2, 11.6), (38, 0, 0), "hcrest", -.04), box("pm_c", (3, 5, 5), at(0, 11.6, -2.2), (-20, 0, 0), "hcrest"), box("pm_d", (4, 3, 4), at(0, 8.8, -3.8), (-38, 0, 0), "hcrest", .05),
        box("pf_foot", (4, 3, 12), at(0, 10.0, 4.4), (0, 0, 0), "hcrest", .04), box("pf_a", (3, 2, 7), at(0, 12.0, 4.8), (-4, 0, 0), "hcrest"), box("pf_front", (3, 2, 5), at(0, 10.2, 10.2), (30, 0, 0), "hcrest", -.04),
        box("pf_c", (3, 3, 4), at(0, 9.6, -2.6), (-26, 0, 0), "hcrest")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.82 * k, 3.0, 5.3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 8 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -5.0 - j[1], 37.4 - j[0], 3, 4.0, "hjbill", 6),
        box("tongue", (3, 1, 16), (0, -3.4 - j[1], 18 - j[0]), (-3, 0, 0), "tongue")], K))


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
    if r in ("hbrow", "hlid"): return co.face(T(1.9, .15), "head", x, y, z, .9)
    if r == "hcrest":                                                                                # soft skin: small pebbles, folds that fan out from the foot, a lighter edge
        g = 1 + .10 * (rnd(i, j, sum(map(ord, c.key))) - .5) + .05 * (BAY[j % 4][i % 4] / 16 - .5)
        hi = 17.4 if m else 12.8; e = max(0, min(1, (y - 9.4) / (hi - 9.4))); fan = (math.degrees(math.atan2(z - 4.5, max(.5, y - 5))) + 90) % 17 < 4
        k = mix(mix(base, co.ridge, min(1, .25 + e * 1.1)), rim, .7 if e > .86 or face == "top" and e > .5 else 0)
        return mul(k, g * (.86 if fan and e < .8 else 1))
    if r == "hrim": return mul(co.HORN, (.98 if i % 2 else .82) * (1.05 if j == 0 else .92))        # the hanging edge of horn, with upright grooves
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 37 else .06), 1.12 if face == "top" else (1.03 if i % 2 else .93) - .04 * j)
    if r == "hnose": return mul(ram[0], .55) if sf and 0 < j < rh - 1 and 1 <= a <= 3 else mix(ram[2], co.HORN, .22)      # only the front of the hollow is open
    if face == "bottom" and bone == "head" and z > 14 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 11: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.5), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 4.0) ** 2 + (z - 1.0) ** 2 < 1.4: return mul(ram[0], .9)                          # ear
    if 7.2 < (y - 6.0) ** 2 + (z - 10.6) ** 2 < 17 and x > 3.6: t -= .5
    if sf and 13 < z < 26 and y < 1 and (z * .8 + y) % 4.6 < .8: t -= .5                             # folds of the cheek
    if sf and z < 1.5 and (z + y * .25) % 2.4 < .8: t -= .4                                          # folds behind the jaw
    return co.face(T(t), "head", x, y, z, v)
