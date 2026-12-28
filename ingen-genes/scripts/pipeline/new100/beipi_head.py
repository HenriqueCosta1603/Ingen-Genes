"""InGen Genes, head of the Beipiaosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Fact: lower jaw 65 percent of the thigh bone, so 18 cm: large for the family; slender, with more than 37 small leaf-shaped teeth on each side (Xu et al. 1999; Liao and Xu 2019).
Inferred from Erlikosaurus and Jianchangosaurus (snout and upper jaw of this species are not known): long low face that narrows evenly, very large nostril, toothless horny tip above, soft cheeks.
Guess: how far the horn reaches."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel (1 cm): x, y up, z towards the tip; 0 = the jaw joint, the lower edge of the upper jaw is y 0
#      z, top, bottom, half width
UP = [(-3.4, 6.4, .6, 2.7), (0, 8.2, .3, 3.4), (3.8, 8.9, 0, 3.5), (8.0, 8.1, 0, 3.0), (12.0, 6.6, 0, 2.4), (15.8, 5.4, -.1, 2.0), (19.0, 3.5, -.6, 1.4)]
LO = [(-1.6, .2, -2.0, 2.7), (3.0, 0, -2.8, 2.9), (8.0, 0, -2.6, 2.4), (13.0, -.1, -2.1, 1.9), (17.6, -.5, -1.9, 1.3)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, .1, .2)
EYE = (".iid.", "iggpi", "igppi", "ipppi", ".sss.")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *pair("cheek", (2, 3, 6), (2.6, 1.5, 3.0), (3, 6, 0), "hcheek"), *pair("brow", (1, 1, 6), (3.0, 7.9, 5.2), (6, 7, -16), "hbrow"), *pair("eye", (2, 5, 5), (2.75, 5.2, 5.4), (0, 7, 0), "heye"),
        box("nail", (2, 2, 3), (0, 2.3, 18.4), (30, 0, 0), "hhorn", .07), box("hook", (2, 2, 1), (0, -.3, 18.9), (10, 0, 0), "hhorn", .05),
        *[c for i, (z, x) in enumerate(((7.4, 2.35), (9.0, 2.15), (10.6, 1.95), (12.2, 1.75))) for c in pair(f"tooth{i}", (1, 1, 1), (x - .35, -.35, z), (0, 0, 0), "tooth", -.14)],
        # down: cap, nape, a beard under the ear; the long bristles stand on it
        box("down1", (5, 2, 6), (0, 7.6, -1.4), (-30, 0, 0), "hdown"), box("down2", (5, 3, 5), (0, 5.0, -3.6), (-52, 0, 0), "hdown", -.03), box("down3", (3, 1, 6), (0, 8.9, 2.0), (-6, 0, 0), "hdown", .03),
        *pair("sidedown", (2, 6, 5), (2.3, 3.2, -1.8), (-10, -8, 0), "hside", -.04),
        *[box(f"pm_hq{i}", (1, 1, L), (x, 8.6 - .55 * i, -2.2 - 1.6 * i), (-a, y, 0), "ebff", -.12 - .02 * i) for i, (x, L, a, y) in enumerate(((0, 9, -20, 0), (1.3, 10, -8, 10), (-1.3, 10, -10, -10), (.5, 10, 6, 4)))],
        *[box(f"pf_hq{i}", (1, 1, L), (x, 8.2 - .55 * i, -1.6 - 1.6 * i), (-a, y, 0), "ebff", -.12 - .02 * i) for i, (x, L, a, y) in enumerate(((0, 6, -10, 0), (1.2, 6, 0, 9), (-1.2, 6, -2, -9)))]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.0 * k, 2.6, 2.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("throat", (4, 3, 5), (0, -1.9 - j[1], .4 - j[0]), (12, 0, 0), "hbeard", -.05), box("tongue", (2, 1, 10), (0, -.05 - j[1], 9 - j[0]), (0, 0, 0), "tongue", -.05)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; m = co.male
    ring, face_, crown, horn, cheek = co.FACE[(co.v, int(m))]; f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
    if r == "tooth": return (228, 218, 192)
    if r == "ebff": return co.bristle(c, nz, j, i)
    if r == "heye":
        if not sf: return mul(ring, .95)
        return {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .9), "s": mul(co.eye, .74), ".": mul(ring, 1.04)}[EYE[j][a]] if (a, j) != (1, 1) else (246, 240, 226)
    if r == "hlid": return mul(mix(ring, face_, .3), 1.02)
    if r == "hbrow": return mul(ring, f * (1.10 if face == "top" else 1))
    if r == "hdown": return mul(crown, .86 if (i if face == "top" else j) % 2 else 1.06)
    if r == "hside": return mul(mix(crown, face_, .35), .90 if j % 2 else 1.05)
    if r == "hbeard": return mul(cheek, .92 if i % 2 else 1.02)
    if r == "hhorn": return mul(horn, 1.05 if j % 2 else .95)
    if face == "bottom" and bone == "head" and z > 3: return MOUTH
    if bone == "jaw":
        if face == "top" and z > 2: return MOUTH
        return mul(horn, f) if z > 15.4 else mul(cheek, f * (.84 if j == 0 and sf else .97))
    if sf and 13.0 < z < 16.6 and 2.8 < y < 4.4: return mul(horn, .5)                                  # the long nostril
    if z > 17.4 - .45 * max(0, 3 - y): return mul(horn, f)
    if (z - 5.4) ** 2 + (y - 5.2) ** 2 < 12: return mul(ring, f)                                          # quiet ring round the eye
    if (z + .2) ** 2 + (y - 3.2) ** 2 < .9 and sf: return mul(face_, .5)                                 # ear
    top = interp([(s[0], s[1]) for s in UP], z)
    if y > top - 1.3 and z < 9 + 1.5 * rnd(i, j, 3): return mul(crown, f)
    if y < 2.0 or r == "hcheek": return mul(mix(cheek, face_, .25), f)
    return mul(face_, f)
