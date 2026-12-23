"""InGen Genes, head of the Stenonychosaurus, sculpted on its own at three times the size (3 x 3 texels per model pixel, 1 texel = 1 cm) and joined to the neck afterwards (see niger_head.py).
Measured on the reconstructed skull of Russell & Seguin 1982 (Syllogeus 37, fig. 7 and table 2): 242 mm long, 145 mm wide across the cheeks, eyeball 44 to 52 mm.
Seen from the side a straight slope from the brow to the tip, highest over the eye; from above a wide back of the head, eyes that look partly forward, and a narrow snout with a rounded U-shaped tip;
many small teeth close together. Guess: how far the feathers reached on the face, the longer feathers behind the brow of the male."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 3.4, -3.4, 4.0), (0, 5.9, -4.0, 5.6), (6, 6.4, -3.5, 5.2), (11, 4.5, -3.1, 3.7), (16, 2.2, -3.0, 2.9), (20.5, .1, -3.0, 2.4)]
LO = [(-2, -3.3, -5.9, 4.6), (6, -3.3, -6.0, 3.9), (13, -3.1, -5.1, 2.6), (20.5, -3.0, -4.5, 1.9)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.05, .1)
EYE = ("ddiidd", "dippid", "igpppi", "ippppi", "dsppsd", "ddssdd")               # seen from the left, front to the left: the pupil of an animal of the night


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("tip", (4, 3, 3), (0, -1.6, 21.3), (24, 0, 0), "hsnout"), *pair("tipc", (1, 2, 2), (2.0, -1.9, 20.6), (20, 24, 0), "hsnout"),
        box("crown", (7, 1, 8), (0, 6.1, 1.6), (-3, 0, 0), "hcrown"), box("nape", (7, 7, 5), (0, 1.0, -5.0), (-24, 0, 0), "hcrown"),
        *pair("brow", (2, 1, 5), (4.1, 5.3, 7.4), (20, 24, -14), "hbrow"), *pair("brow2", (2, 1, 5), (4.8, 5.8, 3.4), (2, 8, -16), "hbrow"),
        *pair("eye", (2, 6, 6), (4.45, 1.7, 7.0), (0, 27, 0), "heye"),
        *pair("cheek", (2, 4, 6), (4.8, -2.4, 1.6), (0, 6, 0), "hskin"), *pair("disc", (1, 7, 3), (5.6, 1.0, 1.9), (0, 24, 0), "hdisc"),
        *pair("pm_tuft", (1, 2, 5), (4.7, 5.6, -.9), (-3, -12, -38), "htuft"), *pair("pm_tuft2", (1, 1, 6), (5.0, 6.0, -4.2), (-9, -16, -38), "htuft"), *pair("pm_tuft3", (1, 1, 5), (3.7, 6.2, -4.2), (-3, -8, -24), "htuft"),
        *pair("nos", (1, 1, 3), (2.25, -.7, 19.3), (20, 10, 0), "hnose"),
        *[c for i, (z, x) in enumerate(((8.6, 3.4), (10.4, 3.1), (12.2, 2.85), (14.0, 2.6), (15.8, 2.4), (17.6, 2.2), (19.4, 1.95), (21.2, 1.55))) for c in pair(f"tooth{i}", (1, 1, 1), (x - .3, -3.25, z), (8, 0, 0), "tooth", -.14)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.18 * k, .57, 2.33), (0, 0, 0), fine([box(f"{s}_lid", (2, 6, 7), (0, 0, 0), (0, 27 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (3, 1, 2), (0, -3.6 - j[1], 21.3 - j[0]), (-8, 0, 0), "hjaw"), box("tongue", (2, 1, 12), (0, -2.9 - j[1], 11 - j[0]), (-2, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((9.6, 2.6), (11.7, 2.35), (13.8, 2.05), (15.9, 1.85), (18.0, 1.65), (20.1, 1.45))) for c in pair(f"ltooth{i}", (1, 1, 1), (x, -2.9 - j[1], z - j[0]), (0, 0, 0), "tooth", -.2)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; W, B, skin = co.EXTRA[(co.v, int(co.male))]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    pale, dark = co.FACE[(co.v, int(co.male))]
    if r == "tongue": return TONGUE
    if r == "tooth": return (238, 232, 212)
    if r == "heye":
        if not sf: return ram[1]
        return {"i": co.eye, "p": (15, 12, 11), "g": mix(co.eye, (255, 250, 230), .75), "d": mul(dark, .9), "s": mul(co.eye, .74)}[EYE[min(5, j)][min(5, a)]]
    if r == "hlid": return mul(mix(dark, pale, .35), 1.05)
    S_ = lambda f=1.0: mul(skin, f * (.92 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.04))
    if r == "hbrow": return mul(pale, .9 if (i + j) % 3 == 0 else 1.03)
    if r == "htuft": return mul(mix(ram[0], co.ridge, .3 if nz > .55 else .75), .88 if (i + j) % 3 == 0 else 1.04)
    if r == "hdisc": return mul(dark if nz < .5 else mix(pale, ram[3], .35), .92 if j % 2 else 1.04)             # rim of short stiff feathers in front of the ear
    if r == "hcrown": return co.streak(T(1.8, .3), i, j, z)
    if r == "hnose": return mul(skin, .5) if sf and a in (0, 1) else S_(1.05)
    if face == "bottom" and bone == "head" and z > 6: return MOUTH
    edge = 13.4 - 2.6 * v + 1.6 * (rnd(math.floor(y), 3, 1) - .5)                                        # the feathers end in a ragged line on the snout
    if bone == "jaw":
        if face == "top" and z > 3: return MOUTH
        return S_(.94) if z > edge + 1.5 else mix(T(5.2, .3), pale, .5)
    if r == "hsnout" or z > edge: return S_(1.12 if face == "top" else 1.0 if v > .3 else .9)
    d = (y - 1.9) ** 2 + (z - 7.0) ** 2
    if sf and 6.5 < d < 17: return mix(dark, T(3, .3), .25 + .35 * (d > 12))                              # soft shade round the big eye
    if v < .42 and z < 9 or z > 9.6 and v < .55: return mix(T(4.6, .3), pale, .6)                          # pale cheek and whiskers
    if abs(x - 1.2 - .30 * max(0, 11 - z)) < .9 and 5 < z < 13.5 and v > .7: return mul(pale, .97)           # the two pale lines run together on the snout, like the X on the face of an owl
    return co.streak(T(interp([(0, 5.0), (.3, 4.2), (.5, 3.0), (.75, 2.0), (1, 1.6)], v), .45), i, j, z)
