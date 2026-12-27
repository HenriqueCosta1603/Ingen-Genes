"""InGen Genes, head of the Dromaeosaurus, sculpted on its own at three times the size (3 x 3 texels per model pixel, 1 texel = 0.75 cm) and joined to the neck afterwards (see niger_head.py).
Measured on the skull in Scott Hartman's skeletal drawing, turned until the tooth row lay level: 19.5 cm from the tip to the joint of the jaw, 7 cm deep at the eye, still 5 cm deep in the middle of the snout, lower jaw 3.3 cm deep.
Fact (AMNH 5356; Colbert & Russell 1969, Currie 1995): a short broad deep snout that rounds off steeply at the tip, nine large teeth on each side above, their edges worn; jaws made for a hard bite (Therrien et al. 2005).
Guess: how far the feathers reached on the face, the short crest on the nape of the male, the tuft under the chin of the desert race (as in the bearded vulture)."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-4.5, 4.4, -4.2, 4.3), (1.5, 6.2, -4.6, 5.6), (6.5, 6.4, -3.6, 5.2), (11, 5.4, -3.1, 4.2), (15.5, 4.0, -3.1, 3.6), (19.8, 2.8, -3.2, 3.2), (23.0, 1.4, -3.3, 2.8)]
LO = [(-2.5, -3.9, -8.0, 4.7), (5, -3.5, -8.5, 4.4), (13, -3.2, -7.9, 3.3), (22.0, -3.2, -6.7, 2.5)]
JK = dict(wt=.9, wb=.68, hs=.95, diag=0)
JAW = (0, -1.35, .1)
GIFT = (0, -1.25, 5.0)                                             # a bone lies across the back teeth, in model pixels
EZ, EY = 7.2, 2.3
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(9.4, 1), (11.0, 2), (12.7, 2), (14.4, 3), (16.1, 2), (17.8, 3), (19.5, 2), (21.2, 2), (22.8, 1)]
LTEETH = [(11.6, 1), (13.4, 2), (15.2, 1), (17.0, 2), (18.8, 1), (20.6, 2)]
EYE = {(1, 1): "i", (2, 1): "p", (3, 1): "g", (0, 2): "d", (1, 2): "i", (2, 2): "p", (3, 2): "i", (4, 2): "d", (1, 3): "s", (2, 3): "p", (3, 3): "s"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("tip", (5, 4, 3), (0, -1.2, 23.6), (16, 0, 0), "hsnout"), *pair("tipc", (1, 3, 3), (2.6, -1.6, 22.9), (14, 26, 0), "hsnout"),
        box("crown", (7, 1, 8), (0, 6.3, 1.2), (-3, 0, 0), "hcrown"), box("nape", (8, 8, 5), (0, .8, -4.6), (-20, 0, 0), "hcrown"),
        *pair("lac", (2, 2, 6), (3.9, 5.1, 9.0), (15, 14, -14), "hbrow"), *pair("post", (2, 2, 5), (5.0, 5.5, 4.2), (-3, 3, -16), "hbrow"),              # heavy rim over the eye
        *pair("eye", (2, 5, 5), (4.55, EY, EZ), (0, 13, 0), "heye"),
        *pair("cheek", (2, 6, 7), (5.0, -2.6, 1.6), (4, 4, 0), "hskin"), *pair("masset", (2, 6, 5), (4.7, -4.2, -1.4), (14, 2, 0), "hskin"),                # the muscle that closes the jaw
        *pair("maxr", (1, 2, 11), (3.45, -1.9, 15.6), (0, 7.5, 0), "hskin"),
        *pair("pm_tuft", (1, 2, 6), (1.6, 6.7, -3.2), (-10, -6, -12), "htuft"), box("pm_tuftm", (2, 1, 7), (0, 7.2, -3.8), (-13, 0, 0), "htuft"),
        *pair("nos", (1, 2, 3), (2.95, .3, 21.4), (24, 8, 0), "hnose"),
        *[c for i, (z, n) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (HW(UP, z) - .5, -3.0 - n / 2, z), (-10, 6, 0), "tooth", -.12)],
        *pair("incis", (1, 1, 1), (1.0, -3.5, 24.2), (-6, 0, 0), "tooth", -.1)], K))
    m.add("gift", "head", GIFT, (0, 0, 0), [])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.27 * k, EY / 3, EZ / 3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 13 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (4, 3, 3), (0, -4.85 - j[1], 22.7 - j[0]), (-10, 0, 0), "hjaw"), box("tongue", (3, 1, 13), (0, -3.1 - j[1], 12.5 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (HW(LO, z) - .75, -3.3 + n / 2 - j[1], z - j[0]), (8, 4, 0), "tooth", -.16)],
        *pair("beard", (1, 5, 5), (.9, -8.4 - j[1], 17.2 - j[0]), (-34, 4, 6), "hbeard"), box("beardm", (1, 4, 4), (0, -8.2 - j[1], 20.0 - j[0]), (-24, 0, 0), "hbeard")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male; k = 1 if m else .6
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; W, B, skin = co.EXTRA[(co.v, int(m))]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    pale, dark = co.FACE[(co.v, int(m))]; n = vnoise(x, y, z, 4, 3) - .5
    if r == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
    if r == "tooth":                                                                                 # worn: brown at the gum, chipped pale tips
        t = ny if c.key.startswith("lt") else 1 - ny
        return ((186, 158, 114), (220, 204, 168), (242, 234, 214))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return dark
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": mul(dark, .9), "s": mul(eye, .74)}.get(e, mul(dark, .9))
    if r == "hlid": return mul(mix(dark, pale, .25), 1.05)
    S_ = lambda f=1.0: mul(skin, f * (.90 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.04))
    if r == "hbeard":                                                                                # only the desert race has it; on the others a few short feathers in the colour of the throat
        if co.v != "desert": return None
        return None if ny < .4 * rnd(i, j // 3, 5) else mul((38, 32, 34) if m else (88, 74, 66), .86 if (i + j) % 3 == 0 else 1.08)
    if r == "hbrow": return mul(mix(dark, co.ridge, .30 * k), (.84 if (i + j) % 3 == 0 else 1.05) * (.82 if j == rh - 1 and sf else 1))
    if r == "htuft": return mul(mix(dark, co.ridge, .25 + .6 * (1 - nz)), .86 if (i + j) % 3 == 0 else 1.05)
    if r == "hnose": return mul(skin, .42) if sf and a in (1, 2) else S_(1.05)
    if face == "bottom" and bone == "head" and z > 6 and nr[1] < 0: return MOUTH
    edge = 13.6 - 2.4 * v + 2.4 * (rnd(math.floor(y), 3, 1) - .5)                                        # the feathers end in a ragged line on the snout
    grain = lambda col: mul(col, .90 if (i + 2 * j) % 5 == 0 else 1.04 if (i + j) % 3 == 0 else 1)
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3 else GUM
        if sf and j == 0 and z > 9: return S_(.74)
        if z > edge + 1: return S_(.92)
        return grain(co.throat(pale, dark, y, z, n))
    if r == "hsnout" or z > edge: 
        if y < -1.6 and sf: return S_(.80 if math.floor(z / 1.6) % 2 else .96)                       # scales along the lip
        return S_(1.10 if face == "top" else 1.0 if v > .3 else .92)
    if sf and x > 3 and (y - .3) ** 2 + (z + .4) ** 2 < 1.6: return mul(dark, .7)                       # ear
    return grain(co.mask(pale, dark, x, y, z, v, n))
