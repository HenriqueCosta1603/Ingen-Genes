"""InGen Genes, head of the Qianzhousaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured on a photograph with scale of the skull of the type specimen (GM F10004, Ganzhou Museum), laid level; widths after the bones of its close kin Alioramus altai (Brusatte, Carr and Norell 2012, table 1).
1 half pixel = 2 cm: 90 cm from the snout to the joint of the jaw, only 24 cm high at the eye and 14 cm in the snout.
The snout takes two thirds of the skull and is as slim as a pair of tongs; a row of rough bumps along the nasal bones; small horns in front of the eye, behind it and, pointing sideways, on the cheek;
many narrow teeth. Guess: lips over the roots of the teeth, horn on the bumps, how bright they were."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout (0 = joint of the jaw)
#      z, top, bottom, half width
UP = [(-5, 1.4, -5.6, 5.2), (0, 4.0, -7.6, 6.6), (6, 5.2, -7.8, 6.9), (13, 4.6, -6.9, 5.4), (19, 3.0, -6.0, 4.1), (27, 1.6, -6.4, 3.5), (34, .4, -6.0, 3.1), (40, -1.3, -5.0, 2.7)]
LO = [(-3, -6.6, -12.0, 5.4), (5, -7.2, -14.6, 6.0), (13, -6.8, -13.6, 4.9), (21, -6.2, -11.0, 3.8), (30, -6.5, -10.4, 3.2), (37.5, -5.7, -9.2, 2.7)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -3.6, .2)                                                # hinge, in model pixels
LIP = lambda z: interp([(3, -7.4), (13, -6.9), (19, -6.0), (28, -6.4), (35, -5.9), (41, -4.8)], z)
TEETH = [(15.0, 1, 5.0), (16.7, 1, 4.7), (18.4, 2, 4.4), (20.1, 1, 4.15), (21.8, 2, 3.95), (23.5, 2, 3.8), (25.2, 3, 3.65), (26.9, 2, 3.5), (28.6, 3, 3.4), (30.3, 2, 3.3), (32.0, 3, 3.2), (33.7, 2, 3.1), (35.4, 2, 3.0), (37.1, 2, 2.9)]
LTEETH = [(17, 1, 4.3), (19, 1, 4.0), (21, 1, 3.75), (23, 2, 3.55), (25, 1, 3.4), (27, 2, 3.3), (29, 1, 3.2), (31, 2, 3.1), (33, 1, 3.0), (35, 2, 2.9)]
BUMPS = ((21.2, 3.0, 7, 4, 2), (24.6, 2.6, 13, 3, 3), (27.8, 2.0, 6, 4, 2), (31.0, 1.5, 14, 3, 3), (34.2, .8, 9, 3, 2))      # z, y, tilt, width, height


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", wt=.72, wb=.94, hs=.8),
        *arc("tip", -3.1, 41.6, 4, 2.6, "hsnout", 4), box("tiptop", (4, 3, 4), (0, -2.75, 39.6), (30, 0, 0), "hsnout"),
        # rough bumps on the fused nasal bones, high ones and low ones in turn
        *[box(f"nas{i}", (w, h, 2), (0, y, z), (r, 0, 0), "hhorn", .1 + .02 * i) for i, (z, y, r, w, h) in enumerate(BUMPS)],
        # horn of the lacrimal in front of the eye, that of the postorbital behind it, the small one on the cheek
        *pair("lac", (3, 3, 6), (4.1, 4.2, 14.4), (-4, 8, -20), "hbrow"), *pair("pm_lach", (2, 3, 3), (4.2, 6.0, 13.6), (-20, 8, -16), "hhorn"),
        *pair("post", (3, 3, 5), (5.4, 4.4, 5.6), (10, -2, -26), "hbrow"), *pair("pm_posth", (2, 2, 3), (5.6, 5.9, 4.8), (14, 0, -24), "hhorn"),
        *pair("cheekh", (2, 2, 3), (6.8, -4.4, 8.0), (0, 14, 12), "hhorn"),
        box("crest", (3, 2, 8), (0, 5.0, 1.6), (-8, 0, 0), "hskin", -.05),
        *pair("eye", (2, 5, 5), (5.55, 1.2, 9.6), (0, 12, 0), "heye"),
        *pair("jugal", (2, 4, 13), (6.0, -5.4, 7.6), (-3, 9, 0), "hskin"), *pair("masset", (3, 9, 7), (5.6, -3.6, .6), (6, -3, 0), "hskin"),
        *pair("maxr", (1, 2, 17), (3.75, -5.0, 27.0), (1, 4, 0), "hskin"),
        *pair("nos", (1, 2, 4), (2.42, -2.1, 37.9), (12, 4, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (x - .5, LIP(z) + .4 - n / 2, z), (-12, 4, 0), "tooth", -.06 - .02 * (i % 2))],
        *pair("incis", (1, 1, 1), (1.0, -5.0, 41.2), (-8, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.12 * k, .6, 4.8), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 12 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -7.2 - j[1], 39.0 - j[0], 3, 2.4, "hjaw", 4),
        box("tongue", (3, 1, 22), (0, -5.9 - j[1], 20 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, interp([(13, -6.8), (21, -6.2), (30, -6.5), (37.5, -5.7)], z) + n / 2 - .3 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


EYE = {(1, 1): "i", (2, 1): "p", (3, 1): "g", (0, 2): "d", (1, 2): "i", (2, 2): "p", (3, 2): "i", (4, 2): "d", (1, 3): "s", (2, 3): "p", (3, 3): "s"}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.5: co.tone(t, c, face, i, j, x * 1.2, y * 1.2, z * 1.2, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    if r == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
    if r == "tooth":
        t = ny if c.key.startswith("lt") else 1 - ny                                                 # 0 at the gum
        return ((198, 178, 138), (228, 216, 188), (247, 241, 225))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return ram[0]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[0], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 else ram[1])
    if r == "hlid": return T(1.4, .15)
    if r in ("hbrow", "hhorn"):                                                                      # rough bone under horn
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(ram[1], co.ridge, (.92 if r == "hhorn" else .45) * (1 if m else .55))
        return mul(col, (.82 if k < .24 else 1.12 if k > .76 else 1.0) * (.82 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j == 1 else T(1.7, .2)
    if face == "bottom" and bone == "head" and z > 10 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.6 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75)
        return co.face(T(4.4 if y > -10.4 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 13.6 < z < 25.6:                                                                          # the very long opening before the eye: a shallow hollow, pointed in front
            u = (z - 13.6) / 12.0; lo, hi = -3.6 + .4 * u, 2.4 - 3.6 * u
            if lo < y < hi: t -= .8 if u > .1 else .4
        if (y + .6) ** 2 + (z + 1.4) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
    if sf and r == "hskin" and z > 27 and rnd(math.floor(z / 1.5), math.floor(y / 1.5), 9) > .82: t -= .6   # pits where the nerves of the feeling snout came out
    if sf and y < LIP(z) + 1.7 and z > 14 and bone == "head" and c.key[:4] != "maxr": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)   # scales of the lip
    if 9 < (y - 1.2) ** 2 + (z - 9.6) ** 2 < 18 and x > 4: t -= .6                                    # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
