"""InGen Genes, head of the Monolophosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.5 cm.
Measured on a photograph of the cast of the only skull known (IVPP 84019), from the side: long and low, the crest over three quarters of its length.
Fact (Zhao & Currie 1993; Brusatte et al. 2010): one crest on the midline, from the tip of the snout to above the eyes, hollow, full of air chambers; triangular in section with a broad base and a flat top, its upper edge
runs parallel to the edge of the jaw; the sides rough with bosses; very long nostrils under it; two windows in its rear end; a small horn behind the eye; 4 + 13 teeth above, 17 or 18 below.
Guess: the horn over the crest and its colour, lips over the roots of the teeth, width of the snout (the skull is known from the side)."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-4, 4.2, -8.0, 4.4), (1, 5.4, -9.4, 5.3), (6, 6.0, -9.2, 5.3), (11, 5.6, -8.6, 4.7), (17, 4.9, -8.1, 4.0), (24, 4.5, -7.8, 3.6), (31, 4.2, -7.5, 3.4), (36, 3.4, -6.9, 3.2), (39.4, 1.0, -6.3, 2.9)]
CREST = [(10.4, 10.3, 4.2, 3.0), (17, 10.05, 3.3, 2.8), (25, 9.2, 3.3, 2.75), (32, 8.5, 2.6, 2.7), (36.4, 7.0, 2.0, 2.5), (39.6, 4.0, .4, 2.2)]
LO = [(-2, -8.2, -13.6, 4.7), (6, -8.6, -15.8, 4.8), (14, -8.2, -14.7, 4.1), (25, -7.7, -13.2, 3.55), (36, -6.2, -11.7, 3.1)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -4.5, -.2)                                               # hinge, in model pixels
EZ, EY = 8.4, 2.4                                                  # eye
LIP = lambda z: interp([(8, -8.6), (17, -8.1), (24, -7.8), (31, -7.5), (36, -6.9), (41, -6.1)], z)
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TOP = lambda z: interp([(s[0], s[1]) for s in CREST], z)
TEETH = [(z, n, HW(UP, z) + .1) for z, n in ((13.4, 2), (15.8, 2), (18.2, 3), (20.6, 3), (23.0, 4), (25.4, 3), (27.8, 4), (30.2, 3), (32.6, 3), (35.0, 3), (37.4, 2))]
LTEETH = [(z, n, HW(LO, z) - .15) for z, n in ((15, 2), (18.4, 2), (21.8, 3), (25.2, 3), (28.6, 3), (32, 2), (34.8, 2))]
BOSS = [(13.6, 7.6, 2.55, 3, 2), (18.4, 5.6, 3.0, 4, 2), (22.6, 7.5, 2.2, 3, 2), (27.0, 5.4, 2.8, 4, 1), (30.6, 6.8, 2.1, 3, 2), (34.4, 5.0, 2.4, 3, 1)]      # swellings on the sides of the crest


def apart(cubes):
    """neighbouring pieces of a tube on slightly different planes, or they flicker"""
    for i, c in enumerate(cubes): c.inflate += .06 * (i * 5 % 7)
    return cubes


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *apart(tube("cr", CREST, "hcrest", wt=.52, wb=.96, hs=.5, diag=0)),
        *arc("tip", -2.8, 41.6, 6, 2.9, "hsnout", 4), box("tiptop", (4, 3, 4), (0, 1.0, 38.7), (48, 0, 0), "hsnout"),
        box("crear", (3, 5, 2), (0, 7.4, 9.2), (-14, 0, 0), "hcrest"),                                                                                      # steep rear end of the crest
        *pair("hatchet", (1, 4, 4), (3.1, 7.2, 10.6), (-10, 4, 14), "hcrest"),                                                                              # the hatchet shaped plate over the eye
        *[c for i, (z, y, x, d, h) in enumerate(BOSS) for c in pair(f"boss{i}", (1, h, d), (x, y, z), (6, 2, 12), "hboss")],
        box("nuchal", (9, 3, 3), (0, 4.4, -3.0), (-16, 0, 0), "hbrow"), box("occ", (8, 10, 5), (0, -1.6, -4.6), (-14, 0, 0), "hskin"),
        *pair("lac", (2, 3, 6), (4.6, 5.3, 11.2), (9, 8, -14), "hbrow"), *pair("post", (3, 3, 4), (4.7, 5.6, 4.6), (-8, -2, -20), "hbrow"), *pair("horn", (2, 2, 2), (4.9, 6.8, 4.6), (20, 0, -24), "hbrow"),
        *pair("eye", (2, 5, 5), (4.75, EY, EZ), (0, 9, 0), "heye"),
        *pair("jugal", (2, 4, 10), (4.75, -6.2, 7.0), (0, 7, 0), "hskin"), *pair("masset", (3, 9, 7), (4.7, -6.2, .6), (6, 2, 0), "hskin"),
        *pair("maxr", (1, 3, 14), (3.75, -6.8, 20.4), (0, 3.4, 0), "hskin"), *pair("maxf", (1, 3, 11), (3.2, -6.3, 32.6), (-4.5, 2.6, 0), "hskin"),
        *pair("nos", (1, 4, 10), (3.05, 1.5, 32.2), (3, 2.6, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2 if i % 2 == 0 else 1), (x - .5, LIP(z) + .4 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 2, 1), (1.1, -6.6, 41.0), (-8, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.02 * k, EY / 2, EZ / 2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *apart(tube("hj", LO, "hjaw", j, **JK)), *arc("chin", -8.9 - j[1], 39.8 - j[0], 5, 2.7, "hjaw", 4),
        box("tongue", (3, 1, 20), (0, -7.5 - j[1], 18 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, interp([(14, -8.2), (25, -7.9), (36, -6.2)], z) + n / 2 - .3 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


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
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[0], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 else co.face(ram[1], "head", x, y, z, v))
    if r == "hlid": return T(1.4, .15)
    if r in ("hcrest", "hboss"):                                                                     # horn over rough bone: base in the colour of the head, bright above, worn pale along the upper edge
        up = max(0, min(1, (y - 3.4) / (TOP(z) - 3.4))); lo, hi = co.crest; k = rnd(math.floor(z / 2), math.floor(y / 1.6), 21)
        col = mix(lo, hi, min(1, .15 + 1.15 * up)); f = .84 if k < .22 else 1.12 if k > .80 else 1.0
        if abs((z * .8 - y * .5) % 5 - 2.5) < .5 and r == "hcrest": f *= .82                         # furrows of the vessels
        if r == "hboss": f *= 1.12
        if (y - 7.3) ** 2 + (z - 12.6) ** 2 < 1.7 and sf: f *= .55                                   # the windows in the bone, two hollows under the horn
        if face == "top" and up > .8: col, f = mix(col, (246, 236, 214), .28), f * 1.04
        return mul(col, f)
    if r == "hbrow":
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); return mul(mix(ram[1], co.ridge, .6 if m else .4), (.80 if k < .24 else 1.14 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 0 < j < 3 and 1 <= a <= 6 and not (j == 1 and a in (1, 6)) else co.face(T(2.6, .2), "head", x, y, z, v)
    if face == "bottom" and bone == "head" and z > 10 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.6 else GUM
        if sf and j == 0 and z > 10: return mul(co.face(ram[4], "jaw", x, y, z, v), .8)
        return co.face(T(4.4 if y > -13 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.9), (.55, 3.3), (.72, 2.8), (.88, 2.2), (1, 1.8)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 13.4 < z < 23:                                                                            # the great opening before the eye: a hollow in the skin
            u = (z - 13.4) / 9.6; lo, hi = -4.6 + 1.6 * u, 3.0 - 3.4 * u
            if lo < y < hi: t = 1.9 if u > .12 else 2.3
            elif y <= lo and y > lo - 1.2: t += .5
        if (y + 1.4) ** 2 + (z + 1.2) ** 2 < 2.2: return mul(ram[0], .8)                             # ear
    if sf and y < LIP(z) + 1.9 and z > 12 and bone == "head" and c.key[:3] != "max": return co.face(T(2.4 if (math.floor(z / 2) % 2) else 3.6, .2), "lip", x, y, z, v)      # scales of the lip
    if 9 < (y - EY) ** 2 + (z - EZ) ** 2 < 19 and x > 3.8: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
