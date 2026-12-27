"""InGen Genes, head of the Rugops, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
After Sereno, Wilson & Conrad 2004, fig. 1 (MNN IGU1: 31.5 cm long, perhaps not full grown), enlarged by 1.3; 1 half pixel = 1.4 cm.
Fact: short, blunt, round in front seen from above; big openings and thin bones for an abelisaurid; the nose is hollowed like a gutter between two raised rims, and along each rim runs a row of seven pits with grooves
for blood vessels; brows only half grown over the eye; small teeth, many of them.
Guess: what sat in the pits. Sereno: something for show; Delcourt 2018: just big scales. Here seven low knobs of horn a side, higher in the male; lips; folds of skin on cheek and throat."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up (0 = eye), z towards the tip of the snout (0 = joint of the jaw)
#      z, top, bottom, half width
UP = [(-3, 3.0, -7.2, 4.7), (2.5, 3.8, -8.6, 5.6), (8, 3.7, -8.8, 5.75), (13.5, 3.0, -8.5, 4.9), (19, 2.3, -8.7, 4.4), (24.5, .7, -8.6, 4.0), (28.6, -1.7, -8.2, 3.3)]
LO = [(-3, -7.4, -11.6, 4.9), (4, -8.2, -13.4, 5.8), (11, -8.4, -13.2, 5.1), (19, -8.6, -12.5, 4.4), (26.5, -8.4, -11.9, 3.5)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -4.1, .2)                                                # hinge, in model pixels
LIP = lambda z: interp([(3, -8.5), (14, -8.4), (20, -8.7), (26, -8.6), (31, -7.8)], z)
TEETH = [(8.5, 1, 7.4), (10.5, 1, 7.2), (12.5, 1, 6.9), (14.5, 2, 6.6), (16.5, 1, 6.3), (18.5, 2, 6.0), (20.5, 1, 5.7), (22.5, 2, 5.45), (24.5, 1, 5.2), (26.5, 2, 4.8)]
LTEETH = [(11, 1, 5.4), (13, 1, 5.1), (15, 1, 4.9), (17, 1, 4.6), (19, 1, 4.35), (21, 1, 4.1), (23, 1, 3.9), (25, 1, 3.6)]
ROOF = lambda z: interp([(s[0], s[1]) for s in UP], z)
PITS = [7.4 + 2.9 * i for i in range(7)]                           # one row, from between the eyes to the nostril


def add(m, parent, at, pitch):
    slope = lambda z: math.degrees(math.atan2(ROOF(z - 1.5) - ROOF(z + 1.5), 3))
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", wt=.56, wb=.92, hs=.68),
        *arc("tip", -5.9, 30.7, 5, 3.2, "hskin", 4), box("tiptop", (5, 3, 4), (0, -2.9, 28.3), (42, 0, 0), "hskin", .03), box("tipmid", (4, 2, 3), (0, -4.0, 28.9), (58, 0, 0), "hskin", .05),
        # the two rims of the nose with the gutter between them
        *[c for i, z in enumerate((9.5, 15.5, 21.0)) for c in pair(f"rim{i}", (2, 2, 7), (2.6 - .15 * i, ROOF(z) + .2, z), (slope(z), 3, -8), "hrim", -.03 * i)],
        # seven knobs a side, each over its pit
        *[c for i, z in enumerate(PITS) for c in pair(f"knob{i}", (2, 1, 2), (2.65 - .07 * i, ROOF(z) + 1.4, z), (slope(z), 0, -8), "hknob", .02 * (i % 2))],
        *[c for i, z in enumerate(PITS) if i < 6 for c in pair(f"pm_knob{i}", (1, 1, 1), (2.65 - .07 * i, ROOF(z) + 2.2, z - .2), (slope(z) - 10, 0, -10), "hknob", .04)],
        # brows, half grown
        *pair("lac", (3, 2, 5), (4.2, 3.1, 14.0), (4, 8, -28), "hbrow"), *pair("post", (3, 2, 6), (4.8, 3.1, 8.6), (-3, -3, -30), "hbrow"),
        box("crest", (6, 2, 4), (0, 3.5, 0), (6, 0, 0), "hskin"),
        *pair("eye", (2, 5, 5), (5.5, -.1, 11.0), (0, 6, 0), "heye"),
        *pair("jugal", (2, 4, 11), (5.9, -6.2, 8.2), (2, 5, 0), "hskin"), *pair("masset", (3, 9, 6), (5.4, -4.4, 1.0), (4, -5, 0), "hskin"),
        # folds of skin from behind the eye down to the corner of the mouth, and round the back of the head
        *[c for i, z in enumerate((5.6, 3.0)) for c in pair(f"fold{i}", (1, 7, 1), (6.35 - .15 * i, -3.6 - .4 * i, z), (-16 - 4 * i, 0, 0), "hfold", .05)],
        *pair("maxr", (2, 3, 12), (4.3, -7.2, 19.4), (0, 5, 0), "hskin"),
        *pair("nos", (1, 2, 3), (3.5, -3.4, 27.0), (24, 9, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (x * .84 - .5, LIP(z) + .4 - n / 2, z), (-8, 6, 0), "tooth", -.06 - .02 * (i % 2))],
        *pair("incis", (1, 1, 1), (1.0, -8.5, 29.7), (-6, 0, 0), "tooth", -.06), *pair("incis2", (1, 1, 1), (2.5, -8.4, 29.0), (-6, 0, 0), "tooth", -.09)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.56 * k, -.05, 5.5), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -10.2 - j[1], 28.9 - j[0], 3, 3.5, "hjaw", 5),
        box("tongue", (4, 1, 14), (0, -8.0 - j[1], 14 - j[0]), (1, 0, 0), "tongue"),
        # wrinkled throat: low folds across the underside
        *[box(f"wat{i}", (w, 2, 1), (0, y - j[1], z - j[0]), (0, 0, 0), "hwat", .02 * i) for i, (z, y, w) in enumerate(((1.4, -12.0, 8), (4.6, -12.75, 9), (8.2, -12.7, 8)))],
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x * .94 - .7, interp([(11, -8.4), (19, -8.6), (27, -8.4)], z) + n / 2 - .3 - j[1], z - j[0]), (8, 5, 0), "tooth", -.1)]], K))


EYE = {(1, 1): "i", (2, 1): "p", (3, 1): "g", (0, 2): "d", (1, 2): "i", (2, 2): "p", (3, 2): "i", (4, 2): "d", (1, 3): "s", (2, 3): "p", (3, 3): "s"}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.4: co.tone(t, c, face, i, j, x * 1.2, y * 1.2, z * 1.2, amp)
    top = ROOF(z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    if r == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
    if r == "tooth":
        t = ny if c.key.startswith("lt") else 1 - ny                                                 # 0 at the gum
        return ((198, 178, 138), (228, 216, 188), (247, 241, 225))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return ram[0]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[0], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 else ram[1])
    if r == "hlid": return co.face(T(2.2, .15), "lid", x, y, z, v)
    if r == "hknob":                                                                                  # horn with light tips
        col = co.horn[1] if "pm_" in c.key or not m else mix(co.horn[0], co.horn[1], .45); return mul(col, 1.08 if face == "top" else .86)
    if r in ("hbrow", "hrim"):                                                                        # rough, wrinkled across
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(co.face(T(2.6), "head", x, y, z, v), co.horn[0], .55 if m else .35)
        return mul(col, (.74 if (math.floor(z * 1.01) + (i // 2)) % 3 == 0 else 1.0) * (.90 if k < .24 else 1.10 if k > .76 else 1.0))
    if r == "hnose": return mul(ram[0], .5) if sf and a == 1 and j == 1 else T(1.7, .2)
    if r in ("hfold", "hwat"): return mul(co.face(T(3.6 if r == "hfold" else 4.6, .3), "fold" if r == "hfold" else "jaw", x, y, z, v), .92 if (j if r == "hfold" else i) % 3 else 1.06)
    if face == "bottom" and bone == "head" and z > 6 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.0 else GUM
        if sf and j == 0 and z > 9: return mul(ram[2], .75)
        return co.face(T(4.4 if y > -11 else 5.2, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.4), (.38, 3.7), (.55, 3.2), (.72, 2.7), (.88, 2.3), (1, 2.0)], v); sh = 1.0
    if sf and c.key.startswith("hs"):
        if 14.6 < z < 22.4:                                                                          # the great opening before the eye: a shallow hollow, narrower in front
            u = (z - 14.6) / 7.8; lo, hi = -5.6 + .4 * u, 1.2 - 4.0 * u
            if lo < y < hi: sh = .82 if u > .14 else .9
        if (y + 2.0) ** 2 + (z + .6) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
    if face == "top" and c.key.startswith("hs") and z > 6: sh = .78 if x < 1.4 else .88                # the gutter lies in the shade
    if r == "hskin":                                                                                  # wrinkles: fine broken lines that run down the snout and round the eye
        ring = math.hypot(y + .1, z - 11); q1 = ring if ring < 7.5 else z + .35 * y
        if math.floor(q1 * 1.02 + .9 * vnoise(x, y, z, 4, 7)) % 3 == 0 and rnd(math.floor(z / 2), math.floor(y / 3), 9) > .22 and ring > 3.6: sh *= .82
    if sf and y < LIP(z) + 1.7 and z > 9 and c.key[:4] != "maxr": return co.face(T(2.6 if (math.floor(z / 2) % 2) else 3.8, .2), "lip", x, y, z, v)   # scales of the lip
    return mul(co.face(T(t), "head", x, y, z, v), sh)
