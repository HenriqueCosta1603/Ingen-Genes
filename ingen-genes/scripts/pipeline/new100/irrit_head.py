"""InGen Genes, head of the Irritator, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py). 1 half pixel = 2.3 cm.
Fact (Sues et al. 2002; Schade et al. 2023): long, low and very narrow skull, three-sided in section (narrow roof, wide base); a thin crest on the nasals, highest over the opening before the eye, that ends in a bulge above
the eye; nostrils far back, right in front of that opening; round, fluted, unserrated teeth, about eleven in each maxilla, the first ones the longest; the two halves of the lower jaw swing outwards as the mouth opens.
Guess: the tip of the snout (after the Angaturama, perhaps the same animal), the skin under the jaw, that it stretched into a pouch, the higher crest of the male."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 4.6, -5.4, 4.4), (1, 6.4, -6.0, 5.4), (8, 6.6, -6.2, 5.0), (13, 5.4, -6.4, 4.1), (19, 3.6, -6.6, 3.4), (26, 1.8, -6.6, 2.8), (32, .6, -6.0, 2.4), (36, .2, -6.4, 2.7), (39, -1.0, -6.9, 2.8)]
JAW = (0, -2.6, .2)                                                # hinge, in model pixels
RAM, FRONT = (2.0, 0, 0), (-.3, -.1, 8.6)                          # hinge of each half of the lower jaw, and the bend in the middle of it (from the one before)
EZ, EY = 7.6, 3.0                                                  # eye
LIP = lambda z: interp([(10, -6.3), (26, -6.6), (32, -5.8), (36, -6.4), (41, -6.8)], z)
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(z, n, HW(UP, z) + .05) for z, n in ((13.6, 2), (15.8, 2), (18.0, 2), (20.2, 3), (22.4, 3), (24.6, 4), (26.8, 3), (29.0, 2), (34.2, 3), (36.4, 4), (38.6, 3))]
OFF = {"head": (0, 0, 0), "l_lid": (0, 0, 0), "r_lid": (0, 0, 0), "jaw": JAW, "pouch": JAW, **{s + "_ram": tuple(np.array(JAW) + RAM) for s in "lr"}, **{s + "_ramf": tuple(np.array(JAW) + RAM + FRONT) for s in "lr"}}
BONES = tuple(OFF)


def add(m, parent, at, pitch):
    crest = lambda p, k: [c for i, (z, y, h, d, r) in enumerate(((8.6, 6.8, 3, 5, -8), (13.0, 6.4, 4, 5, 10), (17.6, 5.2, 4, 5, 15), (22.2, 3.4, 3, 5, 16), (26.6, 2.0, 2, 5, 14))) for c in [box(f"{p}crest{i}", (1, max(1, round(h * k)) + 2, d), (0, y + h * k / 2 - 1, z), (r, 0, 0), "hhorn", .02 * (i % 2))]]
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", wt=.52, wb=.95),
        *arc("tip", -3.9, 41.4, 5, 2.7, "hsnout", 4), box("tiptop", (3, 2, 4), (0, -1.5, 39.2), (26, 0, 0), "hsnout"),
        box("occ", (8, 8, 6), (0, -.6, -5.6), (-18, 0, 0), "hskin"), box("nuchal", (7, 2, 3), (0, 4.6, -3.6), (-14, 0, 0), "hskin"),
        box("bulge", (3, 2, 5), (0, 7.0, 6.4), (4, 0, 0), "hhorn"), *crest("pm_", .9), *crest("pf_", .4),
        *pair("brow", (2, 2, 7), (4.1, 5.5, EZ + .4), (6, 4, -16), "hbrow"), *pair("lac", (1, 3, 4), (4.2, 3.6, 12.2), (10, 9, -14), "hbrow"),
        *pair("eye", (2, 4, 4), (4.55, EY, EZ), (0, 7, 0), "heye"),
        *pair("jugal", (1, 3, 11), (4.9, -4.4, 6.4), (0, 6, 0), "hskin"), *pair("masset", (2, 8, 6), (5.0, -3.6, -.2), (6, 2, 0), "hskin"),
        *pair("nos", (1, 2, 4), (3.0, 1.1, 22.2), (15, 5, -10), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (x - .5, LIP(z) + .3 - n / 2, z), (-6, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 3, 1), (1.1, -7.6, 40.2), (-10, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.72 * k, EY / 2, EZ / 2), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    m.add("jaw", "head", JAW, (0, 0, 0), fine([box("hinge", (8, 4, 5), (0, -2.6, .6), (0, 0, 0), "hskin"), box("tongue", (3, 1, 18), (0, -2.2, 15.4), (0, 0, 0), "tongue")], K))
    m.add("pouch", "jaw", (0, 0, 0), (0, 0, 0), fine([box("bag", (6, 6, 17), (0, -2.5, 10.4), (0, 0, 0), "pouch"), box("bagf", (4, 4, 5), (0, -2.0, 21.2), (0, 0, 0), "pouch")], K))
    for s, k in (("l", 1), ("r", -1)):                                                                    # each half bends in the middle, so the tips stay together when the mouth widens
        m.add(f"{s}_ram", "jaw", (k * RAM[0], RAM[1], RAM[2]), (0, 0, 0), fine([
            box(f"{s}_dent", (2, 5, 10), (k * .2, -2.9, 4.0), (1, k * -3, 0), "hjaw"), box(f"{s}_dent2", (2, 4, 9), (-k * .3, -2.6, 13.2), (1, k * -3, 0), "hjaw"),
            box(f"{s}_skin", (3, 1, 13), (-k * 1.6, -4.9, 10.0), (0, 0, 0), "pouch"),
            *[box(f"{s}_lt{i}", (1, 2, 1), (-k * .5, -.2, z), (6, 0, 0), "tooth", -.1) for i, z in enumerate((12.6, 15.0))]], K))
        m.add(f"{s}_ramf", f"{s}_ram", (k * FRONT[0], FRONT[1], FRONT[2]), (0, 0, 0), fine([
            box(f"{s}_dent3", (2, 3, 12), (-k * .5, -2.3, 5.2), (-1, k * -2.5, 0), "hjaw"), box(f"{s}_dent4", (2, 3, 7), (-k * 1.0, -2.2, 13.8), (-1, 0, 0), "hjaw"), box(f"{s}_chin", (3, 4, 5), (-k * 1.65, -2.5, 19.3), (0, 0, 0), "hjaw"),
            box(f"{s}_skinf", (2, 1, 12), (-k * 1.6, -3.7, 6.0), (0, 0, 0), "pouch"),
            *[box(f"{s}_ltf{i}", (1, n, 1), (-k * x, -.4, z), (6, 0, 0), "tooth", -.1) for i, (z, n, x) in enumerate(((1.0, 2, .4), (3.6, 2, .5), (6.2, 2, .6), (9.0, 2, .7), (17.6, 3, .4), (20.0, 3, .5)))]], K))


EYE = {(1, 0): "i", (2, 0): "g", (0, 1): "i", (1, 1): "p", (2, 1): "p", (3, 1): "i", (0, 2): "d", (1, 2): "p", (2, 2): "p", (3, 2): "d", (1, 3): "s", (2, 3): "s"}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = OFF[bone]; x, y, z = abs(q[0] + (p[0] if q[0] > -9 else 0)) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.5: co.tone(t, c, face, i, j, x * 1.2, y * 1.2, z * 1.2, amp)
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 11) / (top + 11)))
    if r == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
    if r == "tooth":
        t = ny if "_lt" in c.key else 1 - ny                                                               # 0 at the gum; round teeth with fine flutes
        return ((192, 170, 128), (224, 210, 178), (244, 236, 216))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return ram[0]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .6), "d": ram[1], "s": mul(eye, .72)}.get(e, ram[1])
    if r == "hlid": return T(1.6, .15)
    if r == "pouch":                                                                                       # folded skin
        col = co.pouch; return mul(MOUTH, .9) if face == "top" else mul(col, (.80 if i % 3 == 0 else 1.04) * (.96 + .08 * rnd(i, j // 3, 4)))
    if r == "hhorn":
        return co.crest(c, face, i, j, rw, rh, z, ny)
    if r == "hbrow":
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); return mul(co.face(T(1.6, .2), "brow", x, y, z, .9), .84 if k < .3 else 1.06)
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j == 0 else T(2.0, .2)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0: return MOUTH
    if r == "hjaw":
        if face == "top": return GUM
        if nr[0] * (1 if w[0] > 0 else -1) < -.5: return mul(MOUTH, 1.05)                                   # inner side
        if sf and j == 0: return mul(co.face(T(3.4, .2), "jaw", x, y, z, .3), .8)
        return co.face(T(4.8 if y > -9 else 5.6, .3), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 12.8 < z < 19.6:                                                                                # the long opening before the eye: a shallow hollow
            u = (z - 12.8) / 6.8
            if -3.2 + .6 * u < y < 3.0 - 2.4 * u: t -= .9
        if (y + .8) ** 2 + (z + .8) ** 2 < 1.8: return mul(ram[0], .8)                                       # ear
    if sf and y < LIP(z) + 1.5 and z > 10 and bone == "head": return co.face(T(3.4 if (math.floor(z / 2) % 2) else 4.6, .2), "lip", x, y, z, v)
    return co.face(T(t), "head", x, y, z, v)
