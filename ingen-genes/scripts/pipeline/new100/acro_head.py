"""InGen Genes, head of the Acrocanthosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured on the skull NCSM 14345 (Eddy & Clarke 2011, PLoS ONE, figs. 1 and 2): 1.29 m long, .47 m deep in front of the eye, long, low and narrow; straight upper line that rises to the lacrimal
right in front of the eye and dips behind it; a long low ridge along each nasal; lacrimal and postorbital meet over the eye as a thick brow; 19 curved teeth on each side; lower jaw deep in front
with a square chin, waist in the middle, deep again under the cheek.
Guess: lips that cover the roots of the teeth, the soft nostril, how thick the horn on the ridges was."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 4.6, -6.4, 5.6), (1, 6.9, -6.8, 6.7), (6.5, 8.0, -6.9, 6.7), (12, 8.3, -6.6, 5.7), (18, 6.7, -6.1, 4.9), (25, 4.4, -6.3, 4.3), (31, 2.1, -6.9, 3.9), (35.5, -.4, -7.3, 3.5)]
LO = [(-3, -5.4, -12.0, 5.6), (6, -6.3, -12.7, 5.5), (15, -6.0, -11.5, 4.5), (24, -6.4, -10.9, 3.9), (33, -7.1, -11.7, 3.6)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -3.0, -1.0)                                              # hinge, in model pixels
TEETH = [(12.0, 2, 5.3), (14.4, 2, 5.1), (16.8, 3, 4.95), (19.2, 3, 4.75), (21.6, 4, 4.6), (24.0, 4, 4.45), (26.4, 5, 4.35), (28.8, 5, 4.25), (31.2, 4, 4.1), (33.4, 3, 3.95), (35.4, 3, 3.75)]
LTEETH = [(16, 2, 4.2), (19, 2, 4.05), (22, 3, 3.9), (25, 3, 3.75), (28, 3, 3.65), (31, 3, 3.5)]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -4.6, 38.2, 6, 3.4, "hsnout", 4), box("tiptop", (4, 3, 4), (0, -1.9, 35.9), (48, 0, 0), "hsnout"),
        box("occ", (10, 9, 6), (0, -.4, -5.4), (-18, 0, 0), "hskin"),
        # lacrimal in front, postorbital behind: one thick brow over the eye, no horn
        *pair("lac", (3, 3, 6), (4.8, 7.7, 12.0), (8, 7, -16), "hbrow"), *pair("post", (3, 3, 6), (5.9, 6.9, 7.0), (-10, -2, -16), "hbrow"),
        # the long low ridges on the nasals
        *[c for i, (z, y, x, h, d, r) in enumerate(((18.0, 6.5, 3.6, 2, 7, 17), (24.4, 4.3, 3.2, 2, 7, 19), (30.4, 1.9, 2.8, 2, 7, 23))) for c in pair(f"nas{i}", (1, h, d), (x, y, z), (r, 5, -8), "hhorn")],
        *pair("pm_lac", (2, 1, 5), (4.7, 9.3, 12.2), (8, 7, -16), "hhorn"), *pair("pm_nas", (1, 1, 7), (3.5, 8.0, 18.2), (17, 5, -8), "hhorn"),
        *pair("eye", (2, 5, 5), (6.0, 3.6, 9.4), (0, 9, 0), "heye"),
        *pair("jugal", (2, 4, 10), (6.1, -4.4, 7.4), (-3, 7, 0), "hskin"), *pair("masset", (3, 9, 7), (6.0, -4.6, -.4), (6, 2, 0), "hskin"),
        *pair("maxr", (1, 2, 17), (4.7, -5.2, 22.6), (-1, 5.4, 0), "hskin"),
        *pair("nos", (1, 3, 4), (3.75, -1.2, 33.8), (24, 6, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2 if i % 2 else 1), (x - .5, interp([(12, -6.5), (18, -6.0), (25, -6.2), (36, -7.1)], z) - n / 2, z), (-14, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 3, 1), (1.3, -8.4, 37.4), (-10, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.24 * k, 1.8, 4.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -9.4 - j[1], 36.0 - j[0], 5, 3.4, "hjaw", 4),
        box("tongue", (4, 1, 21), (0, -6.3 - j[1], 18 - j[0]), (1, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, interp([(15, -6.2), (24, -6.6), (33, -7.3)], z) + n / 2 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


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
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(ram[1], co.ridge, .44 if m else .28)
        return mul(col, (.80 if k < .24 else 1.14 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j in (1, 2) else T(1.7, .2)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.0 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75)
        return co.face(T(4.2 if y > -9.6 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 13 < z < 27:                                                                              # the great opening before the eye: a hollow in the skin, a long triangle
            u = (z - 13) / 14; lo, hi = -3.6 + .4 * u, 4.6 - 5.4 * u
            if lo < y < hi: t = 1.9 if u > .12 else 2.3
            elif y <= lo and y > lo - 1.2: t += .5
        if (y + 1.0) ** 2 + (z + 1.8) ** 2 < 2.2: return mul(ram[0], .8)                             # ear
        if 2.4 < z < 5 and -3 < y < 3.5: t += .5                                                     # bar of the postorbital
    if sf and y < -4.9 and z > 12 and bone == "head" and c.key != "maxr": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)   # scales of the lip
    if 9 < (y - 3.6) ** 2 + (z - 9.4) ** 2 < 19 and x > 4: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
