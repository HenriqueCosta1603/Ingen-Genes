"""InGen Genes, head of the Ornithomimus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Fact: a small, long, bird-like skull of about 23 cm without a single tooth, a horny beak on both jaws, very large eye openings to the sides. Against the Struthiomimus: lower, the beak slimmer and longer.
Guess: how far the horn reaches back, its colour, and the quills on the nape of the males."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the tip of the beak; 0 = the jaw joint, the lower edge of the upper jaw is y 0
#      z, top, bottom, half width
UP = [(-2.4, 6.0, .2, 2.8), (.6, 8.1, .2, 3.5), (4.0, 8.4, .1, 3.6), (7.4, 6.4, .2, 2.8), (11.0, 4.4, .2, 2.1), (14.8, 3.2, .1, 1.85), (18.2, 2.3, -.05, 1.7), (20.8, 1.4, -.1, 1.25)]
LO = [(-1.4, .1, -2.3, 3.0), (4, 0, -2.5, 2.4), (10, 0, -1.9, 1.8), (15.4, -.1, -1.45, 1.55), (20.2, -.2, -1.1, 1.05)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, .1, .2)
EYE = (".iid.", "iggpi", "igppi", "ipppi", ".sss.")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *pair("cheek", (2, 3, 6), (2.7, 1.3, 2.6), (3, 6, 0), "hcheek"), *pair("brow", (1, 1, 6), (3.3, 7.4, 3.8), (2, 8, -16), "hbrow"), *pair("eye", (2, 5, 5), (2.85, 4.8, 4.2), (0, 9, 0), "heye"),
        box("culmen", (2, 1, 8), (0, 2.95, 14.8), (16, 0, 0), "hhorn", .04), box("nail", (2, 2, 1), (0, .55, 21.1), (20, 0, 0), "hhorn", .02),
        box("down0", (4, 1, 5), (0, 8.2, 3.0), (-3, 0, 0), "hdown", -.04), box("down1", (4, 2, 5), (0, 7.4, -.6), (-22, 0, 0), "hdown"), box("down2", (4, 3, 5), (0, 5.2, -3.0), (-40, 0, 0), "hdown", -.03),
        *pair("sidedown", (2, 5, 4), (2.6, 3.0, -1.6), (-10, -8, 0), "hside", -.04)], K))
    m.add("pm_quills", "head", (0, 3.6, -1.2), (0, 0, 0), fine([box(f"quill{i}", (1, 1, L), (x, y, -L * .42), (a, yw, 0), "hquill", n=i) for i, (x, y, a, yw, L) in enumerate(((0, .6, 8, 0, 10), (1.2, .1, 0, -10, 9), (-1.2, .1, 0, 10, 9), (.7, -1.0, -10, -5, 8), (-.7, -1.0, -10, 5, 8)))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.12 * k, 2.4, 2.1), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("throat", (3, 2, 5), (0, -2.6 - j[1], .8 - j[0]), (12, 0, 0), "hbeard", -.05), box("tongue", (2, 1, 12), (0, -.05 - j[1], 9.6 - j[0]), (0, 0, 0), "tongue", -.05)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    ring, face_, crown, horn, tip = co.FACE[(co.v, int(co.male))]; f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    H = lambda: mul(mix(horn, tip, max(0, min(1, (z - 16) / 4.4))), 1.06 if j % 3 == 0 else .97)                                                     # noqa: E731
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return mul(ring, .95)
        return {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .9), "s": mul(co.eye, .74), ".": mul(ring, 1.04)}[EYE[j][a]] if (a, j) != (1, 1) else (250, 244, 228)
    if r == "hlid": return mul(mix(ring, face_, .3), 1.02)
    if r == "hbrow" and co.v == "forest": return mul((232, 226, 212), f)
    if r == "hbrow": return mul(ring, f * (1.10 if face == "top" else 1))
    if r == "hdown": return mul(crown, .88 if (i if face == "top" else j) % 2 else 1.05)
    if r == "hquill": return mul(co.ridge if co.v != "arctic" else co.ramp[4], 1 if j % 2 else 1.12)
    if co.v == "forest" and bone == "head" and sf and r in ("hskin", "hcheek", "hside") and z < 9 and 1.0 < y < 2.2: return mul((232, 226, 212), f)      # two white lines on the black face
    if r == "hside": return mul(mix(crown, face_, .55), .92 if j % 2 else 1.04)
    if r == "hbeard": return mul(face_, .92 if i % 2 else 1.02)
    if r == "hhorn": return mul(H(), 1.06)
    if face == "bottom" and bone == "head" and z > 3: return MOUTH
    if bone == "jaw":
        if face == "top" and z > 2: return MOUTH
        return H() if z > 8.4 + .8 * y else mul(face_, f * (.88 if j == 0 and sf else .96))
    if sf and 15.6 < z < 17.6 and 1.1 < y < 2.0: return mul(horn, .38)                                  # nostril, near the tip
    if z > 10.2 + .9 * (y - 1): return H()                                                                 # the horn runs back along the mouth
    if r == "hcheek": return mul(face_, f * 1.04)
    top = interp([(s[0], s[1]) for s in UP], z)
    if y > top - 1.6: return mul(crown, f)
    if (z - 4.2) ** 2 + (y - 4.8) ** 2 < 10.5: return mul(ring, f)                                        # quiet bare ring round the eye
    if (z + .4) ** 2 + (y - 3.2) ** 2 < .8 and sf: return mul(face_, .5)                                 # ear
    return mul(face_, f)
