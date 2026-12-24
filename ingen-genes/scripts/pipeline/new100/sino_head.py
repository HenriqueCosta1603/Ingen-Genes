"""InGen Genes, head of the Sinosauropteryx, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Measured along the tooth line on the skeletal by S. Hartman (skeletaldrawing.com, 2017, revised 2020), only to take measurements: skull 9 cm long, long low snout with a gently curved top, large round eye.
Fact: small simple teeth, down from the front of the eyes backwards (13 mm there), a dark mask over the eye with a pale cheek below it (Smithwick et al. 2017). Guess: lips, nostril, colour of the eye."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the tip of the snout; the tooth line is y -2.3
#      z, top, bottom, half width
UP = [(-2, 5.4, -2.0, 3.1), (2, 6.9, -2.3, 3.8), (7, 7.2, -2.3, 3.6), (12, 6.0, -2.3, 2.9), (17, 4.4, -2.3, 2.35), (21.4, 2.5, -2.25, 1.9), (25.2, .5, -2.15, 1.35)]
LO = [(-1, -2.3, -5.4, 3.5), (6, -2.4, -5.8, 2.8), (13, -2.4, -4.9, 2.2), (19, -2.4, -4.5, 1.8), (24.7, -2.6, -4.2, 1.35)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.2, .1)
EYE = (".iid.", "iggpi", "igppi", "ipppi", ".sss.")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        # down: thin locks that start between the eyes and get longer towards the nape
        box("down0", (4, 2, 5), (0, 6.5, 9.6), (13, 0, 0), "hdown", -.04), box("down1", (5, 2, 6), (0, 7.2, 5.4), (4, 0, 0), "hdown"), box("down2", (6, 2, 6), (0, 7.0, 1.0), (-14, 0, 0), "hdown", -.03), box("down3", (5, 3, 6), (0, 5.4, -3.0), (-28, 0, 0), "hdown", -.05),
        *pair("sidedown", (2, 5, 5), (3.0, 1.6, -2.4), (-14, -8, 0), "hside", -.04), *pair("cheek", (2, 4, 5), (3.1, -1.4, 1.6), (0, 4, 0), "hskin"),
        *pair("brow", (1, 1, 6), (3.45, 6.0, 7.4), (6, 8, -14), "hbrow"), *pair("eye", (2, 5, 5), (3.0, 2.9, 7.4), (0, 8, 0), "heye"),
        *[c for i, (z, x) in enumerate(((22.4, 1.35), (20.6, 1.65), (18.8, 1.85), (17.0, 2.05), (15.2, 2.2), (13.4, 2.4), (11.6, 2.6))) for c in pair(f"tooth{i}", (1, 1, 1), (x - .2, -2.55, z), (-12, 0, 0), "tooth", -.2)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.18 * k, 1.45, 3.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 8 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("beard", (3, 2, 5), (0, -5.2 - j[1], 1.0 - j[0]), (14, 0, 0), "hbeard", -.05), box("tongue", (2, 1, 12), (0, -2.35 - j[1], 11 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((21.8, 1.2), (19.8, 1.5), (17.8, 1.65), (15.8, 1.8))) for c in pair(f"ltooth{i}", (1, 1, 1), (x - .1, -2.2 - j[1], z - j[0]), (0, 0, 0), "tooth", -.24)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    mask, pale, snout = co.FACE[(co.v, int(co.male))]; f = .94 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
    if r == "tooth": return (240, 233, 214)
    if r == "heye":
        if not sf: return mul(mask, .95)
        return {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .9), "s": mul(co.eye, .74), ".": mul(mask, 1.05)}[EYE[j][a]] if (a, j) != (1, 1) else (250, 244, 228)
    if r == "hlid": return mul(mix(mask, snout, .3), 1.02)
    if r == "hbrow": return mul(mask, f * (1.12 if face == "top" else 1))
    if r == "hdown": return mul(mix(ram[1], ram[3], .5 if nz < .2 else 0), .9 if (i if face == "top" else j) % 2 else 1.04)
    if r == "hside": return mul(mix(ram[2], pale, max(0, min(1, (2.4 - y) / 3))), .92 if j % 2 else 1.04)
    if r == "hbeard": return mul(pale, .93 if i % 2 else 1.02)
    if face == "bottom" and bone == "head" and z > 4: return MOUTH
    if bone == "head" and sf and 21.4 < z < 23.2 and .2 < y < 1.3: return mul(snout, .4)                 # nostril
    if bone == "jaw": return MOUTH if face == "top" and z > 3 else mul(pale, f * (.9 if j == 0 and sf else .97 if face == "bottom" else 1))
    top = interp([(s[0], s[1]) for s in UP], z); n = rnd(math.floor(z), math.floor(y), 2) - .5
    hi = interp([(-2, 3.6), (3, 5.4), (8, 6.1), (13, 4.6), (18, 2.6)], z); lo = interp([(-2, 1.6), (3, .6), (8, -.4), (13, .8), (18, 1.6)], z)      # the mask: over the eye, narrowing to the snout and to the nape
    if -1 < z < 17.5 and lo + .5 * n < y < hi + .5 * n and x > 1.0: return mul(mask, f)
    if y <= lo + .5 * n and z < 19: return mul(pale, f)                                              # pale cheek and lip
    if z > 17: return mul(snout, f * (1.02 if y > .4 else .95))
    return mul(mix(ram[1], ram[2], .4 if (math.floor(z) + math.floor(x)) % 2 else 0), f)
