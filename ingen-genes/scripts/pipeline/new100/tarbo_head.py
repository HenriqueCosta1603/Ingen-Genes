"""InGen Genes, head of the Tarbosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured on the skull of the skeletal used for the body (S. Hartman), turned level; 1 half pixel = 2.8 cm, 1.3 m from the snout to the joint of the jaw.
Long, and narrow for a tyrannosaur of that size: the back of the skull hardly spreads; the profile falls in one line from a dome of rough nasals between the eyes to the nostrils; no horns, only a low swelling over and behind
the eye; tooth line that sags in the middle; four small teeth in front, 13 big ones behind them on each side; lower jaw stiff and deep. Guess: lips over the roots of the teeth, the rougher ridge of the male."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-9, 7.4, -7.4, 5.6), (-4, 9.2, -8.5, 6.4), (2, 10.4, -9.2, 7.7), (9, 10.6, -9.5, 7.9), (15, 9.6, -9.0, 7.2), (21, 8.7, -9.0, 6.0), (28, 6.5, -10.0, 5.3), (34, 4.9, -10.8, 4.9), (40, 2.7, -10.4, 4.4), (45, -.6, -9.4, 3.7)]
LO = [(-2, -9.0, -18.6, 6.7), (8, -9.4, -20.0, 7.0), (19, -9.0, -19.2, 5.9), (30, -10.4, -18.4, 4.9), (43, -8.4, -15.2, 4.0)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -5.0, .5)                                                # hinge, in model pixels
EZ, EY = 14.6, 4.4                                                 # eye
LIP = lambda z: interp([(14, -9.0), (21, -9.0), (28, -10.0), (34, -10.8), (40, -10.3), (47, -8.8)], z)
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(z, n, HW(UP, z) + (.12 if z < 36 else .02)) for z, n in ((19.4, 1), (21.8, 2), (24.2, 2), (26.6, 3), (29.0, 3), (31.4, 4), (33.8, 4), (36.2, 4), (38.6, 3), (41.0, 3))]
LTEETH = [(z, n, HW(LO, z) - .15) for z, n in ((19, 2), (22, 2), (25, 3), (28, 3), (31, 3), (34, 3), (37, 3), (40, 3))]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -4.8, 47.2, 7, 3.6, "hsnout", 4), box("tiptop", (4, 3, 5), (0, -1.2, 44.0), (38, 0, 0), "hsnout"),
        # low swelling of the lacrimal and postorbital over the eye: no horns
        *pair("lac", (3, 4, 7), (5.2, 8.2, 18.0), (8, 6, -14), "hbrow"), *pair("post", (3, 4, 6), (6.4, 8.4, 10.0), (-2, -2, -16), "hbrow"), *pair("pm_boss", (2, 2, 4), (7.0, 9.0, 9.8), (-2, -2, -18), "hhorn"),
        # rough nasals: a dome between the eyes, then a ridge of low bumps down to the nostrils
        *[box(f"nas{i}", (w, 2, L), (0, y, z), (r, 0, 0), "hhorn", -.04 * i) for i, (z, y, r, w, L) in enumerate(((20.4, 9.2, 10, 5, 6), (25.4, 7.9, 18, 5, 5), (29.8, 6.4, 14, 5, 4), (33.6, 5.4, 15, 4, 4), (37.4, 4.2, 20, 4, 4)))],
        *pair("eye", (2, 5, 5), (6.55, EY, EZ), (0, 8, 0), "heye"),
        *pair("jugal", (2, 5, 13), (6.6, -6.6, 11.6), (0, 7, 0), "hskin"), *pair("masset", (3, 12, 8), (7.0, -7.4, 1.6), (6, 2, 0), "hskin"),
        *pair("maxr", (1, 2, 18), (5.35, -9.2, 28.6), (0, 4.0, 0), "hskin"),
        *pair("nos", (1, 3, 5), (4.1, -.4, 41.6), (28, 6, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2 if i % 2 else 1), (x - .5, LIP(z) + .4 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 2, 1), (1.2, -9.0, 46.3), (-8, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.6 * k, EY / 2, EZ / 2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 8 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -11.5 - j[1], 45.4 - j[0], 7, 3.4, "hjaw", 4),
        box("tongue", (4, 1, 24), (0, -9.0 - j[1], 22 - j[0]), (-2, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - 1.6, interp([(19, -9.0), (30, -10.4), (43, -8.8)], z) + n / 2 - .9 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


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
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(mix(ram[1], co.ridge, .80 if m else .42), co.face(T(2.4), "head", x, y, z, v), .30 if co.v == "forest" else .78)
        return mul(col, (.80 if k < .24 else 1.14 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j in (1, 2) else mul(co.face(T(2.2, .2), "head", x, y, z, v), .86)
    if face == "bottom" and bone == "head" and z > 12 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.0 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75) if co.v == "forest" else mul(co.face(T(3), "jaw", x, y, z, v), .8)
        return co.face(T(4.4 if y > -15.4 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 20.4 < z < 30:                                                                            # the great opening before the eye: a hollow in the skin, round behind, pointed in front
            u = (z - 20.4) / 9.6; lo, hi = -5.4 + 1.6 * u, 4.8 - 5.0 * u
            if lo < y < hi: t = 1.9 if u > .12 else 2.3
            elif y <= lo and y > lo - 1.2: t += .5
        if (y - .6) ** 2 + (z + .6) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
        if 7.4 < z < 10.2 and -4 < y < 5: t += .5                                                     # bar of the postorbital
    if sf and y < LIP(z) + 1.9 and z > 17 and bone == "head" and c.key != "maxr": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2) if co.v == "forest" else mul(co.face(T(3), "head", x, y, z, v), .84 if (math.floor(z / 2) % 2) else 1.05)   # scales of the lip
    if 9 < (y - EY) ** 2 + (z - EZ) ** 2 < 19 and x > 4.6: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
