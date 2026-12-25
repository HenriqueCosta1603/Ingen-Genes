"""InGen Genes, head of the Struthiomimus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Measured along the tooth line on the skeletal of AMNH 5339 by S. Hartman (skeletaldrawing.com), only to take measurements: skull 24 cm long, very large eye, the snout low and slender.
Fact: no teeth at all, a horny beak on both jaws, its upper edge a little hollow (Osborn 1916); eyes to the sides, as in an ostrich. Guess: how far the horn reaches back, its colour, the short down of the face."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the tip of the beak; 0 = the jaw joint, the lower edge of the upper jaw is y 0
#      z, top, bottom, half width
UP = [(-2.4, 6.4, .2, 2.9), (.6, 8.6, .2, 3.7), (4.0, 8.9, .1, 3.8), (7.2, 7.0, .2, 3.0), (10.4, 5.0, .2, 2.3), (13.6, 3.6, .1, 2.0), (16.8, 2.5, -.05, 1.8), (19.2, 1.5, -.1, 1.3)]
LO = [(-1.4, .1, -2.4, 3.1), (4, 0, -2.7, 2.5), (9.4, 0, -2.1, 1.9), (14, -.1, -1.6, 1.6), (18.6, -.2, -1.2, 1.1)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, .1, .2)
EYE = (".iid.", "iggpi", "igppi", "ipppi", ".sss.")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *pair("cheek", (2, 3, 6), (2.7, 1.3, 2.6), (3, 6, 0), "hcheek"), *pair("brow", (1, 1, 6), (3.45, 7.8, 3.8), (2, 8, -16), "hbrow"), *pair("eye", (2, 5, 5), (3.0, 5.1, 4.2), (0, 9, 0), "heye"),
        box("culmen", (2, 1, 7), (0, 3.4, 13.8), (18.5, 0, 0), "hhorn", .04), box("nail", (2, 2, 1), (0, .6, 19.5), (22, 0, 0), "hhorn", .02),
        box("down0", (4, 1, 5), (0, 8.7, 3.0), (-3, 0, 0), "hdown", -.04), box("down1", (4, 2, 5), (0, 7.9, -.6), (-22, 0, 0), "hdown"), box("down2", (4, 3, 5), (0, 5.6, -3.0), (-40, 0, 0), "hdown", -.03),
        *pair("sidedown", (2, 5, 4), (2.6, 3.0, -1.6), (-10, -8, 0), "hside", -.04)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.18 * k, 2.55, 2.1), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("throat", (3, 2, 5), (0, -2.6 - j[1], .8 - j[0]), (12, 0, 0), "hbeard", -.05), box("tongue", (2, 1, 11), (0, -.05 - j[1], 9 - j[0]), (0, 0, 0), "tongue", -.05)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    ring, face_, crown, horn, tip = co.FACE[(co.v, int(co.male))]; f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    H = lambda: mul(mix(horn, tip, max(0, min(1, (z - 14.5) / 4))), 1.06 if j % 3 == 0 else .97)                                                     # noqa: E731
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return mul(ring, .95)
        return {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .9), "s": mul(co.eye, .74), ".": mul(ring, 1.04)}[EYE[j][a]] if (a, j) != (1, 1) else (250, 244, 228)
    if r == "hlid": return mul(mix(ring, face_, .3), 1.02)
    if r == "hbrow": return mul(ring, f * (1.10 if face == "top" else 1))
    if r == "hdown": return mul(crown, .88 if (i if face == "top" else j) % 2 else 1.05)
    if r == "hside": return mul(mix(crown, face_, .55), .92 if j % 2 else 1.04)
    if r == "hbeard": return mul(face_, .92 if i % 2 else 1.02)
    if r == "hhorn": return mul(H(), 1.06)
    if face == "bottom" and bone == "head" and z > 3: return MOUTH
    if bone == "jaw":
        if face == "top" and z > 2: return MOUTH
        return H() if z > 8.4 + .8 * y else mul(face_, f * (.88 if j == 0 and sf else .96))
    if sf and 14.6 < z < 16.6 and 1.2 < y < 2.2: return mul(horn, .38)                                  # nostril, near the tip
    if z > 9.6 + .9 * (y - 1): return H()                                                                 # the horn runs back along the mouth
    if r == "hcheek": return mul(face_, f * 1.04)
    top = interp([(s[0], s[1]) for s in UP], z)
    if y > top - 1.6: return mul(crown, f)
    if (z - 4.2) ** 2 + (y - 5.1) ** 2 < 11.5: return mul(ring, f)                                        # quiet bare ring round the eye
    if (z + .4) ** 2 + (y - 3.2) ** 2 < .8 and sf: return mul(face_, .5)                                 # ear
    return mul(face_, f)
