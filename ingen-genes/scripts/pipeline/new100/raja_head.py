"""InGen Genes, head of the Rajasaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Fact (Wilson et al. 2003, GSI 21141): brain case, one frontal and one parietal bone and pieces of the snout: a single low horn on the forehead, built mostly of the nasal bones, which sit in a trough of the frontals; frontals 4 cm thick;
a low crest along the skull roof; long openings for the jaw muscles, steep in front; short teeth. The rest after its close relative Majungasaurus (Sampson & Witmer 2007, measured for majung_head.py). 1 half pixel = 1.8 cm.
Guess: lips, the horn sheath, that the cocks had a taller one, colours."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up (0 = eye), z towards the tip of the snout (0 = joint of the jaw)
#      z, top, bottom, half width
UP = [(-3, 3.8, -9.5, 5.8), (3, 5.3, -11.6, 7.2), (9.5, 5.2, -11.8, 7.4), (16, 5.0, -11.4, 6.4), (22.5, 3.6, -11.7, 5.5), (28.5, 1.4, -11.8, 4.9), (33.4, -1.8, -11.4, 3.9)]
LO = [(-3, -10.0, -16.0, 6.2), (5, -11.2, -18.6, 7.6), (13, -11.3, -18.2, 6.9), (22, -11.6, -17.2, 5.6), (31.5, -11.3, -16.4, 4.0)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -5.6, .2)                                                # hinge, in model pixels
LIP = lambda z: interp([(3, -11.4), (16, -11.4), (24, -11.8), (30, -11.7), (36, -10.6)], z)
TEETH = [(8.5, 1, 9.3), (10.5, 1, 9.1), (12.5, 1, 8.9), (14.5, 2, 8.6), (16.5, 1, 8.2), (18.5, 2, 7.8), (20.5, 2, 7.4), (22.5, 3, 7.05), (24.5, 2, 6.7), (26.5, 3, 6.35), (28.5, 2, 5.95), (30.5, 2, 5.5), (32.5, 2, 4.9)]
LTEETH = [(12, 1, 7.0), (14, 1, 6.7), (16, 1, 6.4), (18, 1, 6.1), (20, 2, 5.8), (22, 1, 5.5), (24, 2, 5.25), (26, 1, 5.0), (28, 2, 4.7), (30, 1, 4.4)]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", wt=.50, wb=.92, hs=.7),
        *arc("tip", -7.8, 36.8, 7, 3.7, "hskin", 5), box("tiptop", (5, 5, 5), (0, -4.2, 33.0), (38, 0, 0), "hskin"),
        # the nasal bones run up the snout as two low ridges and close behind them in the one low horn
        *pair("nas", (2, 2, 9), (1.7, 3.4, 23.6), (19, 0, 0), "hhorn"), *pair("nasf", (1, 2, 5), (1.4, .8, 29.6), (30, 0, 0), "hhorn", .1),
        box("horn0", (6, 3, 9), (0, 5.8, 14.2), (6, 0, 0), "hhorn", .15), box("horn1", (5, 3, 7), (0, 7.6, 13.6), (-2, 0, 0), "hknob", .2), box("horn2", (4, 2, 5), (0, 9.3, 13.0), (-9, 0, 0), "hknob", .2),
        box("pm_horn3", (3, 2, 4), (0, 10.7, 12.4), (-14, 0, 0), "hknob", .1),
        # rims over the eye, crest at the back
        *pair("lac", (4, 2, 6), (5.0, 3.7, 16.0), (4, 8, -34), "hbrow"), *pair("post", (4, 2, 7), (5.8, 3.5, 10.2), (-3, -3, -36), "hbrow"),
        box("crest", (3, 2, 11), (0, 5.8, 3.6), (4, 0, 0), "hhorn", -.05), box("nuchal", (8, 3, 3), (0, 4.4, -2.0), (10, 0, 0), "hskin"),
        *pair("eye", (2, 5, 5), (7.05, .1, 12.6), (0, 6, 0), "heye"),
        *pair("jugal", (2, 5, 13), (7.7, -8.4, 9.6), (2, 5, 0), "hskin"), *pair("masset", (3, 11, 7), (6.9, -6.0, 1.4), (4, -5, 0), "hskin"), *pair("postb", (1, 6, 3), (7.4, -3.4, 7.4), (-14, 0, 0), "hskin"),
        *pair("maxr", (2, 4, 15), (5.6, -9.6, 22.6), (0, 6, 0), "hskin"),
        *pair("nos", (1, 3, 4), (4.3, -4.8, 31.6), (24, 6, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (x * .88 - .5, LIP(z) + .4 - n / 2, z), (-8, 6, 0), "tooth", -.06 - .02 * (i % 2))],
        *pair("incis", (1, 2, 1), (1.1, -11.6, 35.6), (-6, 0, 0), "tooth", -.06), *pair("incis2", (1, 2, 1), (3.0, -11.5, 34.8), (-6, 0, 0), "tooth", -.09)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.32 * k, .05, 6.3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -13.8 - j[1], 34.6 - j[0], 5, 4.1, "hjaw", 5),
        box("tongue", (5, 1, 18), (0, -10.9 - j[1], 17 - j[0]), (1, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x * .94 - .7, interp([(12, -11.3), (22, -11.6), (31, -11.3)], z) + n / 2 - .3 - j[1], z - j[0]), (8, 5, 0), "tooth", -.1)]], K))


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
    if r in ("hbrow", "hhorn", "hknob"):                                                             # rough bone under horn: short wrinkles across
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(ram[1], co.ridge, {"hbrow": .5, "hhorn": .72, "hknob": .95}[r] * (1 if m else .6))
        wr = .80 if face == "top" and (j + (i // 2) % 2) % 3 == 0 and r != "hknob" else 1.0
        return mul(col, wr * (.86 if k < .24 else 1.12 if k > .76 else 1.0) * (.84 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j in (1, 2) else T(1.7, .2)
    if face == "bottom" and bone == "head" and z > 6 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.6 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75)
        return co.face(T(4.4 if y > -14.6 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 17.2 < z < 25.6:                                                                          # the great opening before the eye: a shallow hollow, narrower in front
            u = (z - 17.2) / 8.4; lo, hi = -7.6 + .4 * u, 2.6 - 6.0 * u
            if lo < y < hi: t -= .9 if u > .14 else .4
        if (y + 2.6) ** 2 + (z + .6) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
    if r == "hskin" and rnd(math.floor(z / 1.5), math.floor(y / 1.5), 9) > .84: t -= .55              # pits and knobs of the skin
    if sf and y < LIP(z) + 1.9 and z > 9 and bone == "head" and c.key[:4] != "maxr": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)   # scales of the lip
    if 9 < (y - .2) ** 2 + (z - 12.6) ** 2 < 18 and x > 4: t -= .6                                    # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
