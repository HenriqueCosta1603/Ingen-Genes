"""InGen Genes, head of the Albertosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured on the skull of the skeletal used for the body (S. Hartman), turned so that premaxilla and cheek lie level; 1 half pixel = 2.5 cm, 1.05 m from the snout to the joint of the jaw.
Long and low against a Tyrannosaurus; rough nasal bones with a row of low bumps; a short pointed crest on the lacrimal in front of the eye; tooth line that bulges down in the middle;
four small teeth in front, 13 to 15 big ones behind them on each side. Guess: lips over the roots of the teeth, how high the horn on the crests was."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 6.4, -6.0, 6.0), (1, 7.6, -6.8, 7.0), (7, 7.0, -7.0, 7.2), (13.5, 6.4, -7.1, 6.5), (19, 6.8, -7.4, 5.3), (26, 4.3, -8.8, 4.7), (33, 3.0, -9.1, 4.2), (39, .2, -8.0, 3.8), (42, -1.8, -7.3, 3.4)]
LO = [(-2, -6.0, -13.0, 6.0), (7, -6.9, -14.8, 6.3), (17, -7.0, -14.6, 5.2), (27, -8.8, -14.0, 4.2), (38, -8.6, -12.6, 3.4)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -3.4, .6)                                                # hinge, in model pixels
LIP = lambda z: interp([(12, -7.0), (19, -7.4), (26, -8.8), (33, -9.1), (39, -8.0), (44, -6.9)], z)
TEETH = [(15.0, 1, 6.0), (17.4, 2, 5.6), (19.8, 2, 5.2), (22.2, 3, 5.0), (24.6, 3, 4.8), (27.0, 4, 4.65), (29.4, 5, 4.5), (31.8, 4, 4.3), (34.2, 4, 4.15), (36.6, 3, 3.95), (39.0, 3, 3.8)]
LTEETH = [(17, 2, 4.9), (20, 2, 4.6), (23, 2, 4.35), (26, 3, 4.1), (29, 3, 3.9), (32, 3, 3.7), (35, 3, 3.5)]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -4.9, 44.2, 4, 3.3, "hsnout", 4), box("tiptop", (4, 3, 4), (0, -3.3, 41.7), (44, 0, 0), "hsnout"),
        # lacrimal in front of the eye with its pointed crest, postorbital behind it
        *pair("lac", (3, 3, 6), (4.9, 6.6, 17.6), (-6, 7, -14), "hbrow"), *pair("post", (3, 3, 6), (6.3, 6.0, 11.4), (4, -2, -16), "hbrow"),
        *pair("pm_crest", (2, 3, 5), (4.9, 8.4, 17.8), (-16, 8, -10), "hhorn"), *pair("pm_crtip", (2, 2, 3), (4.8, 10.0, 18.0), (-14, 8, -10), "hhorn"), *pair("pf_crest", (2, 2, 3), (4.9, 8.2, 18.0), (-18, 8, -10), "hhorn"),
        # rough nasals: a row of low bumps down to the nostrils
        *[box(f"nas{i}", (w, 2, 4), (0, y, z), (r, 0, 0), "hhorn", -.04 * i) for i, (z, y, r, w) in enumerate(((23.4, 5.2, 20, 4), (27.4, 4.2, 9, 5), (31.2, 3.5, 12, 4), (34.8, 2.4, 24, 4)))],
        *pair("eye", (2, 5, 5), (6.35, 2.4, 13.6), (0, 9, 0), "heye"),
        *pair("jugal", (2, 4, 10), (6.4, -5.0, 10.0), (0, 8, 0), "hskin"), *pair("masset", (3, 9, 7), (6.2, -5.2, 1.4), (6, 2, 0), "hskin"),
        *pair("maxr", (1, 2, 16), (4.65, -7.4, 27.4), (3, 4.4, 0), "hskin"),
        *pair("nos", (1, 3, 4), (3.28, -2.0, 40.0), (26, 6, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2 if i % 2 else 1), (x - .5, LIP(z) + .4 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 2, 1), (1.2, -7.6, 43.3), (-8, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.42 * k, 1.2, 6.8), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -10.5 - j[1], 40.8 - j[0], 4, 2.9, "hjaw", 4),
        box("tongue", (4, 1, 22), (0, -7.6 - j[1], 21 - j[0]), (4, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, interp([(17, -7.0), (27, -8.8), (38, -8.6)], z) + n / 2 - .3 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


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
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(ram[1], co.ridge, .80 if m else .42)
        return mul(col, (.80 if k < .24 else 1.14 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j in (1, 2) else T(1.7, .2)
    if face == "bottom" and bone == "head" and z > 12 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.0 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75)
        return co.face(T(4.4 if y > -11.4 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 18.6 < z < 28.4:                                                                          # the great opening before the eye: a hollow in the skin, round behind, pointed in front
            u = (z - 18.6) / 9.8; lo, hi = -4.6 + 1.0 * u, 3.2 - 4.0 * u
            if lo < y < hi: t = 1.9 if u > .12 else 2.3
            elif y <= lo and y > lo - 1.2: t += .5
        if (y + 1.4) ** 2 + (z + .4) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
        if 6.4 < z < 9 and -3 < y < 3.5: t += .5                                                     # bar of the postorbital
    if sf and y < LIP(z) + 1.9 and z > 14 and bone == "head" and c.key != "maxr": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)   # scales of the lip
    if 9 < (y - 2.4) ** 2 + (z - 13.6) ** 2 < 19 and x > 4: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
