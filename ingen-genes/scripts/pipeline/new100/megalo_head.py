"""InGen Genes, head of the Megalosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.9 cm.
Fact (Benson 2010): a big and strong skull; maxilla with 13 teeth and a short front end, which speaks for a blunt snout; deep straight lower jaw; dagger teeth, crowns of up to 7 cm; air chambers in the cheek bone.
Guess: tip of the snout, roof and back of the skull (after its relatives), low ridges over the eye, lips over the roots of the teeth."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-4, 6.2, -7.0, 5.4), (1, 8.0, -7.6, 6.6), (7, 8.5, -7.6, 6.5), (12, 8.2, -7.7, 5.6), (18, 7.4, -7.9, 4.9), (25, 6.3, -8.0, 4.5), (31, 4.8, -7.6, 4.2), (35, 2.8, -6.7, 3.9), (38, .4, -5.9, 3.4)]
LO = [(-2, -6.6, -13.4, 5.6), (7, -7.4, -14.8, 5.6), (16, -7.6, -13.9, 4.8), (26, -7.8, -13.1, 4.3), (35, -5.8, -12.0, 3.8)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -3.8, .2)                                                # hinge, in model pixels
EZ, EY = 9.0, 3.6                                                  # eye
LIP = lambda z: interp([(10, -7.6), (18, -7.9), (25, -8.0), (31, -7.6), (35, -6.7), (40, -5.7)], z)
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(z, n, HW(UP, z) + .1) for z, n in ((14.0, 2), (16.4, 3), (18.8, 3), (21.2, 4), (23.6, 4), (26.0, 4), (28.4, 3), (30.8, 3), (33.6, 3), (36.0, 2))]
LTEETH = [(z, n, HW(LO, z) - .15) for z, n in ((15, 2), (18.4, 2), (21.8, 3), (25.2, 3), (28.6, 3), (32, 2))]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -2.9, 39.6, 5, 3.3, "hsnout", 4), box("tiptop", (5, 3, 4), (0, .2, 37.8), (42, 0, 0), "hsnout"),
        box("nuchal", (11, 3, 3), (0, 6.0, -3.0), (-14, 0, 0), "hcrest"), box("occ", (10, 10, 5), (0, -.2, -5.2), (-16, 0, 0), "hskin"),
        *pair("lac", (3, 4, 7), (4.5, 6.9, 12.0), (7, 7, -18), "hbrow"), *pair("post", (3, 3, 5), (5.6, 6.5, 5.2), (-3, -2, -22), "hbrow"),
        *pair("pm_ridge", (2, 2, 9), (4.3, 8.4, 11.2), (6, 6, -18), "hhorn"), *pair("pf_ridge", (2, 1, 7), (4.3, 8.3, 11.4), (6, 6, -18), "hhorn"),
        *[c for i, (z, y, x, d, r) in enumerate(((18.0, 7.7, 3.3, 4, 9), (22.4, 7.0, 3.1, 4, 9), (26.8, 6.2, 2.9, 4, 12))) for c in pair(f"nas{i}", (2, 1, d), (x, y, z), (r, 4, -10), "hhorn")],      # rough edges along the nasals
        *pair("eye", (2, 5, 5), (5.8, EY, EZ), (0, 9, 0), "heye"),
        *pair("jugal", (2, 4, 10), (5.7, -5.2, 7.4), (0, 8, 0), "hskin"), *pair("masset", (3, 9, 7), (6.0, -4.9, .6), (6, 2, 0), "hskin"),
        *pair("maxr", (1, 3, 14), (4.65, -6.6, 21.0), (0, 3.0, 0), "hskin"),
        *pair("nos", (1, 4, 5), (3.95, .9, 34.0), (30, 5, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2 if i % 2 == 0 else 1), (x - .5, LIP(z) + .4 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 2, 1), (1.3, -6.0, 39.2), (-8, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.2 * k, EY / 2, EZ / 2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -8.7 - j[1], 38.2 - j[0], 5, 3.2, "hjaw", 4),
        box("tongue", (4, 1, 19), (0, -7.2 - j[1], 18 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, interp([(15, -7.6), (26, -7.8), (35, -5.8)], z) + n / 2 - .3 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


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
    if r in ("hbrow", "hhorn", "hcrest"):                                                                      # rough bone under horn
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(ram[1], co.ridge, .3 if r == "hcrest" else .80 if m else .42)
        return mul(col, (.80 if k < .24 else 1.14 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j in (1, 2) else T(1.7, .2)
    if face == "bottom" and bone == "head" and z > 10 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.0 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75)
        return co.face(T(4.4 if y > -12.2 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 14.0 < z < 22:                                                                            # the great opening before the eye: a hollow in the skin, round behind, pointed in front
            u = (z - 14.0) / 8; lo, hi = -4.0 + 1.2 * u, 4.4 - 4.4 * u
            if lo < y < hi: t = 1.9 if u > .12 else 2.3
            elif y <= lo and y > lo - 1.2: t += .5
        if (y + .6) ** 2 + (z + 1.4) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
        if 3.6 < z < 6 and -4 < y < 4: t += .5                                                     # bar of the postorbital
    if sf and y < LIP(z) + 1.9 and z > 12 and bone == "head" and c.key != "maxr": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)   # scales of the lip
    if 9 < (y - EY) ** 2 + (z - EZ) ** 2 < 19 and x > 4.6: t -= .6                                   # soft shade round the eye, no colour
    if co.v == "forest": t += .8
    return co.face(T(t), "head", x, y, z, v)
