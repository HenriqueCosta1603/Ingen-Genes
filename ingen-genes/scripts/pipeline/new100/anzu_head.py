"""InGen Genes, head of the Anzu, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Measured on Scott Hartman's skeletal drawing (2024) in the frame of the jaw line, only to take measurements: beak tip to jaw joint 38 cm, top of the crest 34 cm above the jaw joint.
Fact: toothless, less heavily built than in its Asian relatives; the crest, made by the bones of the snout, is the largest of its group and paper-thin (Lamanna et al. 2014).
Guess: horn on the crest and the wattles of the throat."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the tip of the beak; 0 = the jaw joint, the lower edge of the upper jaw is y 0
#      z, top, bottom, half width
UP = [(-3.4, 8.4, .4, 3.1), (0, 11.8, .2, 4.0), (4.4, 13.2, 0, 4.2), (9.0, 12.8, 0, 3.8), (13.4, 11.2, 0, 3.1), (17.6, 9.8, 0, 2.5), (21.6, 7.4, -.3, 1.9), (25.0, 3.4, -1.0, 1.3)]
LO = [(-2.0, .1, -2.4, 3.1), (3.4, 0, -3.6, 3.3), (8.6, 0, -4.4, 2.8), (14.0, -.1, -4.3, 2.3), (19.0, -.3, -3.2, 1.7), (22.6, -.7, -1.9, 1.1)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, .1, .2)
GIFT = (0, -.2, 11.6)                                              # what it holds in the tip of the beak
EYE = (".iid.", "iggpi", "igppi", "ipppi", ".sss.")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *pair("cheek", (2, 4, 7), (3.0, 1.9, 2.8), (3, 6, 0), "hcheek"), *pair("brow", (1, 1, 7), (3.7, 10.4, 6.8), (4, 7, -14), "hbrow"), *pair("eye", (2, 5, 5), (3.5, 7.7, 7.0), (0, 7, 0), "heye"),
        box("culmen", (2, 1, 9), (0, 8.6, 20.2), (38, 0, 0), "hhorn", .04), box("nail", (2, 3, 1), (0, .8, 25.0), (12, 0, 0), "hhorn", .06),
        # crest: a thin blade that rises behind the eye and falls in one curve to the beak; lower on the female
        box("pm_cr0", (2, 13, 9), (0, 17.6, 3.6), (-6, 0, 0), "hcrest", .06), box("pm_cr1", (2, 9, 13), (0, 17.2, 9.6), (38, 0, 0), "hcrest", .10), box("pm_cr2", (2, 6, 10), (0, 10.8, 17.4), (56, 0, 0), "hcrest", .02),
        box("pm_cr3", (2, 11, 5), (0, 15.4, -.6), (-20, 0, 0), "hcrest", -.02),
        box("pf_cr0", (2, 8, 8), (0, 14.6, 4.0), (-4, 0, 0), "hcrest", .06), box("pf_cr1", (2, 6, 11), (0, 14.4, 9.4), (28, 0, 0), "hcrest", .10), box("pf_cr2", (2, 5, 9), (0, 9.6, 17.3), (42, 0, 0), "hcrest", .03), box("pf_cr3", (2, 7, 4), (0, 12.2, -.8), (-26, 0, 0), "hcrest", -.02),
        box("down1", (6, 2, 7), (0, 10.0, -2.0), (-34, 0, 0), "hdown"), box("down2", (5, 3, 6), (0, 6.6, -4.4), (-54, 0, 0), "hdown", -.03),
        *pair("sidedown", (2, 6, 5), (2.6, 4.0, -2.4), (-10, -8, 0), "hside", -.04)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.38 * k, 3.85, 3.5), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    m.add("gift", "head", GIFT, (0, 0, 0), [])
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("throat", (4, 3, 6), (0, -2.8 - j[1], .4 - j[0]), (12, 0, 0), "hbeard", -.05), box("tongue", (2, 1, 13), (0, -.05 - j[1], 11 - j[0]), (0, 0, 0), "tongue", -.05),
        *pair("pm_wat", (1, 7, 3), (1.1, -6.4 - j[1], 1.6 - j[0]), (4, 6, 4), "hwattle"), *pair("pf_wat", (1, 4, 2), (1.0, -4.9 - j[1], 1.4 - j[0]), (4, 6, 4), "hwattle")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; V = co.v; m = co.male
    ring, face_, crown, crest, edge, horn, wat = co.FACE[(V, int(m))]; f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    H = lambda: mul(mix(horn, (40, 36, 34), .5 * max(0, min(1, (z - 19) / 5))), 1.06 if j % 3 == 0 else .97)                                          # noqa: E731
    if r == "tongue": return TONGUE
    if r == "hwattle": return mul(wat, f * (.88 if j < 2 else 1.06 if j > rh - 3 else 1))
    if r == "heye":
        if not sf: return mul(ring, .95)
        return {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .9), "s": mul(co.eye, .74), ".": mul(ring, 1.04)}[EYE[j][a]] if (a, j) != (1, 1) else (250, 244, 228)
    if r == "hlid": return mul(mix(ring, face_, .3), 1.02)
    if r == "hbrow": return mul(ring, f * (1.10 if face == "top" else 1))
    if r == "hcrest":                                                                                       # growth lines that follow the outer edge, paler rim
        d = math.hypot(z - 5, (y - 9) * .95); o = 15.6 if m else 9.6; k = max(0, min(1, (d - 3) / (o - 3)))
        t = mix(crest, edge, k * k); return mul(t, (.88 if math.floor(d * .8) % 3 == 0 else 1.03) * f * (1.06 if face == "top" else 1))
    if r == "hdown": return mul(crown, .88 if (i if face == "top" else j) % 2 else 1.05)
    if r == "hside": return mul(mix(crown, face_, .45), .92 if j % 2 else 1.04)
    if r == "hbeard": return mul(face_, .92 if i % 2 else 1.02)
    if r == "hhorn": return mul(H(), 1.06)
    if face == "bottom" and bone == "head" and z > 3: return MOUTH
    if bone == "jaw":
        if face == "top" and z > 2: return MOUTH
        return H() if z > 9.6 - .5 * y else mul(face_, f * (.88 if j == 0 and sf else .96))
    if sf and 14.0 < z < 17.0 and 5.4 < y < 6.9: return mul(horn, .38)                                  # nostril
    if z > 13.0 + .30 * (y - 1): return H()
    if r == "hcheek": return mul(face_, f * 1.04)
    top = interp([(s[0], s[1]) for s in UP], z)
    if (z - 7.0) ** 2 + (y - 7.7) ** 2 < 13: return mul(ring, f)                                          # quiet bare ring round the eye
    if (z + .4) ** 2 + (y - 4.6) ** 2 < .9 and sf: return mul(face_, .5)                                 # ear
    if y > top - 1.6: return mul(mix(crest, face_, .35), f)
    return mul(face_, f)
