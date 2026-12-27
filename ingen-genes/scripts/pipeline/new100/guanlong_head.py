"""InGen Genes, head of the Guanlong, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.02 cm, skull 0.36 m.
Measured on the skull in Scott Hartman's skeletal drawing (2014), from the side: long and low, big nostrils, small teeth in front of the upper jaw, a large round eye.
Fact (Xu et al. 2006): one thin crest on the midline, 1.5 mm thick bone full of air, from behind the nostrils upwards; its rear end hangs free over the eyes like the tail of a wave; struts and windows on its sides;
too fragile to fight with, so for showing. The young one had a small crest on the snout only. Guess: horn over the crest and its colour, width of the snout, lips."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-4, 4.4, -5.6, 3.8), (1, 5.9, -5.9, 4.5), (6, 6.3, -4.9, 4.5), (11, 6.0, -3.6, 3.9), (17, 5.7, -2.8, 3.2), (23, 5.2, -2.5, 2.8), (28.6, 4.5, -2.3, 2.5), (32, 3.4, -2.0, 2.4)]
CREST = [(1.6, 10.3, 9.5), (3.6, 11.7, 8.3), (6.6, 12.6, 6.8), (9.6, 13.0, 5.2), (13, 12.4, 4.8), (16.4, 11.6, 4.6), (19.8, 10.6, 4.4), (23.2, 9.1, 4.0), (26.6, 7.4, 3.6), (29.8, 5.9, 3.2), (32.2, 4.4, 2.6)]    # z, upper edge, lower edge
LO = [(-2, -4.6, -8.8, 3.9), (5, -3.8, -9.2, 3.9), (12, -2.9, -8.0, 3.3), (20, -2.5, -6.6, 2.7), (29.6, -2.2, -5.6, 2.3)]
JK = dict(wt=.9, wb=.68, hs=.95, diag=0)
JAW = (0, -2.2, -.2)                                               # hinge, in model pixels
EZ, EY = 6.6, 2.5                                                  # eye
GIFT = (0, -1.5, 15.2)                                             # what it carries hangs from the teeth in front, in model pixels
LIP = lambda z: interp([(6, -4.6), (11, -3.4), (17, -2.7), (24, -2.4), (32, -1.9), (36, -1.7)], z)
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TOP = lambda z: interp([(s[0], s[1]) for s in CREST], z)
LOW = lambda z: interp([(s[0], s[2]) for s in CREST], z)
TEETH = [(z, n, HW(UP, z) + .12) for z, n in ((15.6, 1), (17.6, 1), (19.6, 2), (21.6, 1), (23.6, 2), (25.6, 2), (27.6, 1), (29.6, 2), (31.4, 1))]
LTEETH = [(z, n, HW(LO, z) - .15) for z, n in ((16.6, 1), (19.4, 1), (22.2, 2), (25, 1), (27.8, 2), (30.2, 1))]


def apart(cubes, o=0):
    """neighbouring pieces of a tube on slightly different planes, or they flicker"""
    for i, c in enumerate(cubes): c.inflate += .034 * (i * 5 % 13) + o
    return cubes


def blade():
    """the crest: a thin plate in pieces that follow its curved upper edge, a little thicker below, open under its rear end"""
    out = []
    for i, (a, b) in enumerate(zip(CREST, CREST[1:])):
        dz, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dz, dy); r = -math.degrees(math.atan2(dy, dz)); mid = np.array([0, (a[1] + b[1]) / 2, (a[0] + b[0]) / 2])
        h = max(1, round((a[1] + b[1] - a[2] - b[2]) / 2 * math.cos(math.radians(r)))); n = np.array([0, math.cos(math.radians(r)), math.sin(math.radians(r))])
        out.append(box(f"cr{i}", (2, h, max(2, math.ceil(L + .7))), mid - n * (h / 2), (r, 0, 0), "hcrest", .025 * (i % 3) - .30))
    return out


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *apart(tube("hs", UP, "hskin", wt=.72, hs=.74)), *blade(),
        *pair("strut", (1, 2, 13), (.95, 7.0, 13.4), (-20, 0, 0), "hcrest", -.2), *pair("base", (1, 2, 17), (1.35, 5.4, 19.4), (4, 3, 0), "hcrest", -.12),                    # the strut on each side, and the foot of the crest
        box("tip", (4, 5, 4), (0, .2, 32.4), (3, 0, 0), "hsnout", .1), box("tip2", (3, 4, 2), (0, .0, 34.4), (8, 0, 0), "hsnout", .1), box("tiptop", (3, 3, 4), (0, 1.5, 32.7), (36, 0, 0), "hsnout"),
        box("nuchal", (7, 3, 4), (0, 3.6, -3.2), (-20, 0, 0), "hskin"), box("occ", (7, 9, 5), (0, -1.0, -4.2), (-10, 0, 0), "hskin"),
        *pair("lac", (2, 2, 5), (3.6, 5.6, 9.6), (8, 10, -12), "hbrow"), *pair("post", (2, 2, 5), (4.1, 5.7, 4.0), (-8, -3, -14), "hbrow"),                                   # low rim over the eye
        *pair("eye", (2, 5, 5), (3.85, EY, EZ), (0, 9, 0), "heye"),
        *pair("jugal", (2, 3, 9), (3.8, -3.2, 6.0), (6, 8, 0), "hskin", -.05), *pair("masset", (2, 7, 5), (3.6, -4.0, -.4), (12, 2, 0), "hskin"),
        *pair("maxr", (1, 2, 12), (2.75, -1.9, 18.4), (0, 4.4, 0), "hskin"), *pair("maxf", (1, 2, 9), (2.15, -1.5, 27.4), (-1.5, 2.4, 0), "hskin"),
        *pair("nos", (1, 3, 7), (1.86, 2.3, 29.0), (8, 3, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (x - .5, LIP(z) + .3 - n / 2, z), (-14, 4, 0), "tooth", -.12)],
        *pair("incis", (1, 1, 1), (.9, -2.2, 34.4), (-8, 0, 0), "tooth", -.1)], K))
    m.add("gift", "head", GIFT, (0, 0, 0), [])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.62 * k, EY / 2, EZ / 2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *apart(tube("hj", LO, "hjaw", j, **JK)), box("chin", (4, 3, 4), (0, -3.6 - j[1], 30.2 - j[0]), (-8, 0, 0), "hjaw", .05), box("chin2", (3, 2, 2), (0, -3.2 - j[1], 32.2 - j[0]), (-10, 0, 0), "hjaw", .05),
        box("tongue", (3, 1, 15), (0, -2.1 - j[1], 17 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, interp([(12, -2.9), (20, -2.5), (30, -2.2)], z) + n / 2 - .3 - j[1], z - j[0]), (10, 4, 0), "tooth", -.14)]], K))


EYE = {(1, 1): "i", (2, 1): "p", (3, 1): "g", (0, 2): "d", (1, 2): "i", (2, 2): "p", (3, 2): "p", (4, 2): "d", (1, 3): "s", (2, 3): "p", (3, 3): "s"}
WIN = [((20.5, 7.2), (1.5, 3.4), .32), ((14.6, 6.9), (1.0, 1.7), .25), ((8.4, 9.6), (1.5, 3.2), .10)]      # windows in the crest: middle, half height and length, slope


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.5: co.tone(t, c, face, i, j, x * 1.2, y * 1.2, z * 1.2, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    if r == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
    if r == "tooth":
        t = ny if c.key.startswith("lt") else 1 - ny                                                 # 0 at the gum
        return ((206, 186, 146), (230, 218, 190), (247, 241, 225))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return ram[0]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[0], "s": mul(eye, .74)}.get(e, ram[0] if j == 0 else co.face(ram[1], "head", x, y, z, v))
    if r == "hlid": return T(1.4, .15)
    if r == "hcrest":                                                                                # thin horn: root in the colour of the head, bright above, a pale worn edge; the windows show as hollows
        up = max(0, min(1, (y - 4.6) / max(1, TOP(z) - 4.6))); lo, hi, tip = co.crest; k = rnd(math.floor(z / 2), math.floor(y / 1.6), 21)
        col = mix(lo, hi, min(1, .10 + 1.3 * up)); f = .90 if k < .22 else 1.08 if k > .80 else 1.0
        if c.key[:2] == "cr":
            for (z0, y0), (hh, ll), sl in WIN:
                d = ((y - y0 + sl * (z - z0)) / hh) ** 2 + ((z - z0) / ll) ** 2
                if d < 1: f *= .66 if d < .55 else .8
            if TOP(z) - y < 1.1: col = mix(col, tip, .85)
        else: f *= 1.10 if j == 0 or face == "top" else .96
        return mul(col, f)
    if r == "hbrow":
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); return mul(mix(ram[1], co.ridge, .5 if m else .3), (.82 if k < .24 else 1.12 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if sf and bone == "head" and x > 1.2 and 26.6 < z < 31.8 and abs(y - 2.7 + .12 * (z - 29)) < .75: return mul(ram[0], .6)      # long nostril
    if r == "hnose": return co.face(T(2.6, .2), "head", x, y, z, v)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.2 else GUM
        if sf and j == 0 and z > 10: return mul(co.face(ram[4], "jaw", x, y, z, v), .8)
        return co.face(T(4.4 if y > -7.6 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.7), (.38, 4.0), (.55, 3.3), (.72, 2.7), (.88, 2.1), (1, 1.7)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 11 < z < 20:                                                                              # the great opening before the eye: a hollow in the skin
            u = (z - 11) / 9; lo, hi = -.6 + 1.2 * u, 4.6 - 1.6 * u
            if lo < y < hi: t = 2.0 if u < .85 else 2.5
        if (y - .2) ** 2 + (z - .2) ** 2 < 1.4: return mul(ram[0], .8)                               # ear
    if sf and y < LIP(z) + 1.5 and z > 11 and c.key[:3] != "max": return co.face(T(2.4 if (math.floor(z / 2) % 2) else 3.6, .2), "lip", x, y, z, v)      # scales of the lip
    if 9 < (y - EY) ** 2 + (z - EZ) ** 2 < 17 and x > 3: t -= .6                                     # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
