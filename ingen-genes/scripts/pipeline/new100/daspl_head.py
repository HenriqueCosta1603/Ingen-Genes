"""InGen Genes, head of the Daspletosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured on the skull of the skeletal used for the body (S. Hartman), turned level; 1 half pixel = 2.5 cm, 1.03 m from the snout to the joint of the jaw.
Tall and heavy: the snout stays deep up to the nostrils; rough ridge of fused nasals; rounded horn on the lacrimal in front of the eye, a knob on the postorbital behind it, a small one below on the cheek;
tooth line that bulges down in the middle; four small teeth in front, 15 or so big ones behind them on each side. Guess: lips over the roots of the teeth, the larger horns of the male.
scars(): the healed bites, an extra picture for each rank."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 7.0, -8.0, 6.6), (1, 8.0, -8.8, 7.9), (7, 7.6, -8.6, 8.0), (12, 7.2, -8.4, 7.1), (19, 7.1, -8.4, 5.9), (26, 6.6, -9.3, 5.2), (33, 5.6, -8.2, 4.6), (39, 2.9, -5.9, 4.0), (42, .6, -5.0, 3.5)]
LO = [(-2, -7.6, -16.2, 6.8), (7, -8.4, -17.6, 7.0), (17, -8.2, -16.8, 5.7), (27, -9.0, -15.6, 4.6), (38, -5.8, -12.4, 3.7)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -4.4, .4)                                                # hinge, in model pixels
EZ, EY = 11.6, 3.0                                                 # eye
LIP = lambda z: interp([(12, -8.2), (19, -8.4), (26, -9.3), (33, -8.2), (39, -5.9), (44, -4.6)], z)
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(z, n, HW(UP, z) + (.12 if z < 33 else .02)) for z, n in ((17.0, 1), (19.4, 2), (21.8, 2), (24.2, 3), (26.6, 3), (29.0, 4), (31.4, 4), (33.8, 3), (36.2, 3), (38.6, 2))]
LTEETH = [(z, n, HW(LO, z) - .15) for z, n in ((17, 2), (20, 2), (23, 3), (26, 3), (29, 3), (32, 3), (35, 3))]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -2.5, 44.0, 5, 3.4, "hsnout", 4), box("tiptop", (4, 3, 5), (0, .3, 41.3), (42, 0, 0), "hsnout"),
        # lacrimal with its rounded horn in front of the eye, knob of the postorbital behind it
        *pair("lac", (3, 5, 6), (5.2, 6.7, 15.2), (-4, 7, -14), "hbrow"), *pair("post", (3, 4, 5), (6.7, 6.3, 7.2), (6, -2, -16), "hbrow"),
        *pair("pm_horn", (4, 3, 6), (5.0, 8.9, 15.0), (-6, 8, -14), "hhorn"), *pair("pm_htip", (3, 2, 3), (4.9, 10.2, 14.6), (-6, 8, -14), "hhorn"), *pair("pf_horn", (3, 2, 5), (5.0, 9.0, 15.0), (-6, 8, -14), "hhorn"),
        *pair("knob", (2, 2, 3), (7.6, 7.4, 6.8), (0, 0, -20), "hhorn"),
        # rough nasals: a ridge of low bumps down to the nostrils
        *[box(f"nas{i}", (w, 2, 4), (0, y, z), (r, 0, 0), "hhorn", -.04 * i) for i, (z, y, r, w) in enumerate(((21.6, 7.4, 6, 4), (25.6, 7.0, 6, 5), (29.6, 6.4, 10, 5), (33.6, 5.5, 20, 5), (37.0, 3.9, 30, 4)))],
        *pair("eye", (2, 5, 5), (7.15, EY, EZ), (0, 9, 0), "heye"),
        *pair("jugal", (2, 5, 12), (6.95, -6.0, 9.4), (0, 8, 0), "hskin"), *pair("cheekb", (2, 2, 3), (7.2, -8.4, 9.6), (0, 8, 0), "hhorn"), *pair("masset", (3, 11, 8), (7.3, -6.2, 1.0), (6, 2, 0), "hskin"),
        *pair("maxr", (1, 2, 17), (5.15, -8.0, 26.0), (-2, 4.6, 0), "hskin"),
        *pair("nos", (1, 3, 4), (3.9, 1.4, 37.0), (30, 6, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2 if i % 2 else 1), (x - .5, LIP(z) + .4 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 2, 1), (1.2, -5.4, 43.1), (-8, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.82 * k, EY / 2, EZ / 2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -8.7 - j[1], 41.8 - j[0], 6, 3.2, "hjaw", 4),
        box("tongue", (4, 1, 22), (0, -8.0 - j[1], 21 - j[0]), (-2, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, interp([(17, -8.2), (27, -9.0), (38, -5.8)], z) + n / 2 - .3 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


# healed bites: rank from which it shows, side (1 its left, -1 its right), from (z, y) to (z, y), half breadth
MARKS = [(1, 1, (20.5, 6.0), (29.0, -5.5), .75), (1, 1, (24.0, 6.4), (32.0, -4.5), .75), (1, 1, (28.0, 5.8), (34.5, -2.5), .6),
         (2, -1, (3.5, 5.5), (13.5, -6.5), .8), (2, -1, (17.0, 4.5), (25.0, -7.5), .8), (2, -1, (21.5, 5.0), (28.5, -4.5), .65), (2, 1, (12.0, -10.5), (24.0, -14.0), .7),
         (3, 1, (1.0, 4.0), (10.0, -7.0), .9), (3, 1, (15.5, -3.0), (22.5, -7.8), .7), (3, -1, (29.0, 5.0), (36.5, -4.5), .8), (3, -1, (10.0, -10.5), (27.0, -13.5), .8)]
PITS = [(1, 1, 18.5, -5.5), (1, 1, 34.0, 1.5), (2, -1, 30.5, -2.0), (2, -1, 8.0, -11.5), (3, 1, 26.0, -11.5), (3, -1, 15.0, -14.0), (3, 1, 6.0, -13.0)]


def scars(co, bone, c, face, i, j, rw, rh):
    if c.role not in ("hskin", "hsnout", "hjaw") or face not in ("east", "west"): return None
    _n, q, _w, _nr = co.place(bone, c, face, i, j, rw, rh); p = JAW if bone == "jaw" else (0, 0, 0)
    side = 1 if q[0] > 0 else -1; y, z = (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; col = None
    for rank, sd, zz, yy in PITS:
        if rank <= co.scar and sd == side and (z - zz) ** 2 + (y - yy) ** 2 < 1.5: col = (120, 78, 70)
    for rank, sd, (z0, y0), (z1, y1), r in MARKS:
        if rank > co.scar or sd != side or (bone == "jaw") != (y0 < -9): continue
        dz, dy = z1 - z0, y1 - y0; L = math.hypot(dz, dy); u = ((z - z0) * dz + (y - y0) * dy) / L; b = ((z - z0) * dy - (y - y0) * dz) / L + .9 * math.sin(u * .35)   # a little bent
        if 0 <= u <= L and abs(b) < r * (1 - .55 * abs(2 * u / L - 1)) + .12: col = (216, 176, 160) if b < .15 else (168, 116, 104)
    return col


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
        return co.face(T(4.4 if y > -13.4 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 17.4 < z < 27:                                                                            # the great opening before the eye: a hollow in the skin, round behind, pointed in front
            u = (z - 17.4) / 9.6; lo, hi = -4.4 + 1.4 * u, 5.0 - 5.4 * u
            if lo < y < hi: t = 1.9 if u > .12 else 2.3
            elif y <= lo and y > lo - 1.2: t += .5
        if (y + .6) ** 2 + (z + 1.4) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
        if 4.6 < z < 7.4 and -4 < y < 4: t += .5                                                     # bar of the postorbital
    if sf and y < LIP(z) + 1.9 and z > 14 and bone == "head" and c.key != "maxr": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)   # scales of the lip
    if 9 < (y - EY) ** 2 + (z - EZ) ** 2 < 19 and x > 4.6: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
