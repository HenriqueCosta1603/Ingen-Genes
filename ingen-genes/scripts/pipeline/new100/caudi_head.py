"""InGen Genes, head of the Caudipteryx, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Measured on the outline by S. Hartman (phylopic.org, CC BY 3.0), only to take measurements: skull a good 7 cm long, short and deep, large eye, the snout a blunt beak.
Fact: a few long thin teeth at the tip of the upper jaw that lean forward, none in the lower jaw (Ji et al. 1998, Zhou et al. 2000). Guess: how far the horn reaches back, colours, the short tuft on the nape."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2.5                                                            # thirds of a pixel: x, y up, z towards the tip of the beak; 0 = the jaw joint, the lower edge of the upper jaw is y 0
#      z, top, bottom, half width
UP = [(-5.0, 11.0, 1.0, 4.4), (-1.0, 14.2, .3, 5.6), (4.0, 14.8, .1, 5.8), (8.5, 12.4, 0, 4.9), (13.0, 8.6, 0, 3.3), (17.0, 5.6, -.1, 2.2), (20.6, 2.6, -.3, 1.3)]
LO = [(-2.0, .1, -3.6, 4.6), (4.0, 0, -4.4, 3.9), (10.0, 0, -3.1, 2.6), (15.0, -.1, -2.3, 1.8), (19.2, -.3, -1.6, 1.0)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, .1, .1)
EYE = ("..iid..", ".iiiid.", "iigppii", "iipppii", "iipppid", ".iiidd.", "..sss..")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *pair("cheek", (3, 6, 8), (3.9, 3.1, 1.6), (4, 5, 0), "hcheek"), *pair("eye", (2, 7, 7), (5.3, 8.2, 5.2), (0, 9, 0), "heye"), *pair("brow", (2, 1, 9), (5.1, 12.2, 5.0), (8, 9, -18), "hbrow"),
        box("culmen", (2, 1, 9), (0, 6.3, 15.2), (38, 0, 0), "hhorn", .04), box("nail", (2, 3, 1), (0, .7, 20.9), (16, 0, 0), "hhorn", .02),
        box("down0", (7, 1, 8), (0, 14.6, 4.6), (4, 0, 0), "hdown", -.04), box("down1", (6, 3, 8), (0, 13.4, -1.2), (-24, 0, 0), "hdown"), box("down2", (6, 4, 8), (0, 10.0, -5.2), (-44, 0, 0), "hdown", -.03),
        *[box(f"tuft{i}", (2, 1, L), (x, y, z), (r, yw, 0), "htuft", -.02 * i) for i, (x, y, z, r, yw, L) in enumerate(((0, 13.6, -6.0, -12, 0, 8), (1.6, 12.6, -5.8, -20, -9, 7), (-1.6, 12.4, -5.8, -20, 9, 7)))],
        *pair("sidedown", (3, 7, 6), (3.25, 4.6, -3.2), (-14, -9, 0), "hside", -.04),
        *[c for i, (z, x, L) in enumerate(((20.0, .5, 1), (18.8, 1.1, 2), (17.4, 1.5, 2), (16.0, 1.85, 1))) for c in pair(f"tooth{i}", (1, L, 1), (x, -.5 - L / 2 + .6, z + .2), (-22, 0, 0), "tooth", -.24)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (5.3 / K * k - .40 * k, 8.2 / K, 5.2 / K), (0, 0, 0), fine([box(f"{s}_lid", (2, 7, 8), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("throat", (5, 3, 7), (0, -4.0 - j[1], .6 - j[0]), (14, 0, 0), "hbeard", -.05), box("tongue", (3, 1, 13), (0, -.05 - j[1], 9 - j[0]), (0, 0, 0), "tongue", -.05)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    ring, face_, crown, horn, tip = co.FACE[(co.v, int(co.male))]; f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    H = lambda: mul(mix(horn, tip, max(0, min(1, (z - 14) / 6))), 1.05 if j % 3 == 0 else .97)                                                       # noqa: E731
    if r == "tongue": return TONGUE
    if r == "tooth": return (238, 230, 208)
    if r == "heye":
        if not sf: return mul(ring, .95)
        if (a, j) == (2, 2): return (250, 244, 228)
        return {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .86), "s": mul(co.eye, .72), ".": mul(ring, 1.03)}[EYE[j][a]]
    if r == "hlid": return mul(mix(ring, face_, .3), 1.02)
    if r == "hbrow": return mul(mix(ring, crown, .5), f)
    if r in ("hdown", "htuft"): return mul(crown, .88 if (i if face == "top" else j) % 2 else 1.06)
    if r == "hside": return mul(mix(crown, face_, .35), .92 if j % 2 else 1.04)
    if r == "hbeard": return mul(co.throat(), .92 if i % 2 else 1.02)
    if r == "hhorn": return mul(H(), 1.05)
    if face == "bottom" and bone == "head" and z > 4: return MOUTH
    if bone == "jaw":
        if face == "top" and z > 3: return MOUTH
        return H() if z > 9.5 + .8 * y else mul(face_ if co.v != "forest" else mix(face_, co.throat(), .6), f * (.9 if j == 0 and sf else .97))
    if sf and 13.4 < z < 15.8 and 4.4 < y < 5.8: return mul(horn, .42)                                   # nostril, high on the beak
    if z > 11.4 + .55 * (y - 1): return H()                                                               # the horn runs back along the mouth
    if r == "hcheek": return co.cheek(face_, y, z, f)
    top = interp([(s[0], s[1]) for s in UP], z)
    if y > top - 2.6: return mul(crown, f)
    if (z - 5.2) ** 2 + (y - 8.2) ** 2 < 23: return mul(ring, f)
    if (z + 1.6) ** 2 + (y - 5.0) ** 2 < 1.6 and sf: return mul(face_, .5)                               # ear
    return co.cheek(face_, y, z, f)
