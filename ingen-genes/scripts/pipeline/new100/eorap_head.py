"""InGen Genes, head of the Eoraptor, sculpted on its own at three times the size (3 x 3 texels per model pixel, 1 texel = 4 mm) and joined to the neck afterwards (see niger_head.py).
Measured on the skull in Scott Hartman's skeletal drawing (skeletaldrawing.com, PVSJ 512, 2012, revised 2022), turned until the row of the upper teeth lay level; only to take measurements.
Fact (Sereno et al. 1993, 2013): a light low skull with a pointed snout, very large eyes, a slightly enlarged nostril, a small kink in the upper lip between the two bones of the jaw, a joint in the middle of the lower jaw;
4 + 18 teeth above: small blades that curve back in the rear, leaf-shaped ones in front and below, for meat as well as for plants.
Guess: the lips, the small throat pouch of the male, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout; the row of the upper teeth is y -1.9
#      z, top, bottom, half width
UP = [(-3.4, 6.2, -3.4, 3.2), (.4, 8.1, -3.3, 4.2), (4.2, 8.6, -2.5, 4.6), (8.6, 7.7, -2.1, 4.2), (13, 6.0, -1.9, 3.2), (17.6, 4.4, -1.7, 2.5), (21.4, 2.9, -1.9, 2.1)]
LO = [(-1.6, -2.8, -5.7, 3.3), (5, -2.1, -6.3, 3.3), (12.4, -1.8, -5.3, 2.5), (20.4, -1.8, -4.2, 1.8)]
JK = dict(wt=.9, wb=.68, hs=.95, diag=0)
JAW = (0, -.75, .2)
EZ, EY = 7.0, 3.6
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = (9.4, 11.0, 12.6, 14.2, 15.8, 18.4, 19.8, 21.2)
LTEETH = (10.2, 12.0, 13.8, 15.6, 17.4, 19.2)
#       seen from the left, front to the left: a big round pupil
EYE = ("diiid", "igppi", "ipppi", "ipppi", "dsssd")


def add(m, parent, at, pitch):
    j = (JAW[2] * K, JAW[1] * K)
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("tip", (3, 4, 2), (0, .3, 22.2), (20, 0, 0), "hsnout"),
        box("crown", (6, 1, 7), (0, 8.1, 3.0), (-5, 0, 0), "hcrown"), box("nape", (7, 8, 4), (0, 1.8, -3.4), (-24, 0, 0), "hcrown"),
        *pair("brow", (2, 1, 7), (3.7, 7.2, 7.2), (8, 9, -16), "hbrow"),
        *pair("eye", (2, 5, 5), (3.75, EY, EZ), (0, 11, 0), "heye"),
        *pair("cheek", (2, 5, 6), (3.65, -1.0, 1.4), (6, 4, 0), "hskin"), *pair("maxr", (1, 2, 9), (2.75, -.8, 13.2), (0, 9, 0), "hskin"),
        *pair("nos", (1, 2, 3), (2.0, 1.4, 19.4), (22, 8, 0), "hnose"),
        *[c for i, z in enumerate(TEETH) for c in pair(f"tooth{i}", (1, 1, 1), (HW(UP, z) - .75, -2.35, z), (-12, 6, 0), "tooth", -.08)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.01 * k, EY / 3, EZ / 3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 11 * k, 0), "hlid", .06)], K))
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (3, 2, 2), (0, -2.9 - j[1], 20.8 - j[0]), (-14, 0, 0), "hjaw"), box("tongue", (2, 1, 11), (0, -2.0 - j[1], 12 - j[0]), (0, 0, 0), "tongue"),
        *[box(f"pm_lap{i}", (1, h, 4), (0, y - j[1], z - j[0]), (a, 0, 0), "hlap", -.1 - .02 * i) for i, (z, y, h, a) in enumerate(((8.6, -6.6, 3, -10), (5.0, -7.3, 4, -4), (1.6, -7.4, 4, 8)))],
        *[c for i, z in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, 1, 1), (HW(LO, z) - .85, -1.5 - j[1], z - j[0]), (6, 4, 0), "tooth", -.16)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    cap, pale, snout, shade, lap = co.FACE[(co.v, int(co.male))]; f = .92 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
    if r == "tooth": return (232, 224, 200)
    if r == "hlap": return mul(lap, (.84 if (i + j) % 3 == 0 else 1.06) * (.8 if face == "bottom" else 1))
    if r == "heye":
        if not sf: return mul(shade, .9)
        return {"i": co.eye, "p": (14, 12, 11), "g": mix(co.eye, (255, 250, 230), .75), "d": mul(shade, .85), "s": mul(co.eye, .72)}[EYE[min(4, j)][min(4, a)]]
    if r == "hlid": return mul(mix(shade, pale, .25), 1.02)
    if r == "hbrow": return mul(pale, f) if co.v == "desert" else mul(mix(cap, shade, .4), f * (1.12 if face == "top" else .9))
    if face == "bottom" and bone == "head" and z > 5 and nr[1] < 0: return MOUTH
    if r == "hnose": return mul(snout, .4) if sf and a in (0, 1) and j == 0 else mul(snout, f)
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 3) / (top + 3)))
    if bone == "jaw":
        if face == "top" and z > 4: return MOUTH if x < 2 else GUM
        v = -.2
    elif sf and y < -.7 and z > 9: return mul(mix(co.face(x, y, z, .1, r, face), snout, .3), .84 if math.floor(z / 1.5) % 2 else 1.0)       # scales of the lip
    if sf and bone == "head" and x > 2.6 and (y - 1.6) ** 2 + (z - .2) ** 2 < 1.5: return mul(shade, .6)                                   # ear
    return mul(co.face(x, y, z, v, r, face), f * (1.06 if face == "top" else .92 if face == "bottom" else 1))
