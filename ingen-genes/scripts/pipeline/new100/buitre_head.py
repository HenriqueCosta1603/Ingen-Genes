"""InGen Genes, head of the Buitreraptor, sculpted on its own at three times the size (3 x 3 texels per model pixel, 1 texel = 4.7 mm) and joined to the neck afterwards (see niger_head.py).
Length and slope measured on the silhouette by I. Iofrida (phylopic.org 81dc7105), about 19 cm; shape after Makovicky et al. 2005 and Gianechini et al. 2017 (cranial osteology of MPCA 245 and MPCN-PV-598).
Fact: very long, low and narrow; the snout in front of the eye makes two thirds of the length and is hardly higher than a finger is thick; large eyes; many tiny, flat, curved teeth without saw edges, close together; grooves with pits along the slim lower jaw.
Guess: how far the feathers reached on the face, the crest, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-3.8, 3.9, -3.8, 3.8), (1.0, 5.3, -4.0, 4.8), (5.6, 5.5, -3.6, 4.5), (10, 4.2, -3.3, 3.3), (15.5, 2.5, -3.2, 2.3), (23, 1.2, -3.1, 1.85), (31, .4, -3.1, 1.6), (37.6, -.4, -3.1, 1.45)]
LO = [(-2.0, -3.6, -6.9, 3.8), (5, -3.3, -7.0, 3.3), (13, -3.1, -6.0, 2.2), (24, -3.1, -5.1, 1.6), (37.0, -3.1, -4.7, 1.3)]
JK = dict(wt=.9, wb=.68, hs=.95, diag=0)
JAW = (0, -1.25, .1)
EZ, EY = 7.0, 1.7
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(11.5 + 1.75 * i, 1) for i in range(15)]
LTEETH = [(12.6 + 1.9 * i, 1) for i in range(13)]
EYE = {(1, 0): "s", (2, 0): "s", (3, 0): "s", (0, 1): "s", (1, 1): "i", (2, 1): "p", (3, 1): "g", (4, 1): "s", (0, 2): "s", (1, 2): "i", (2, 2): "p", (3, 2): "p", (4, 2): "s", (0, 3): "s", (1, 3): "i", (2, 3): "i", (3, 3): "i", (4, 3): "s"}


def shag(key, z, y, x, L, w, up, yaw=0):
    """a ragged tuft that lies over the crown and lifts at its tip"""
    R = ry(math.radians(yaw)) @ rx(math.radians(up)); c = np.array((x, y, z), float) + R @ np.array([0, 0, -L / 2])
    return box(key, (w, 1, L), tuple(c), euler(R), "htuft")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("tip", (3, 3, 2), (0, -1.9, 38.0), (18, 0, 0), "hsnout"),
        box("crown", (6, 1, 8), (0, 5.8, 1.4), (-2, 0, 0), "hcrown"), box("nape", (7, 7, 5), (0, .8, -3.8), (-20, 0, 0), "hcrown"),
        shag("crest0", 6.5, 5.6, 0, 5, 3, 24), shag("crest1", 3.5, 5.6, 0, 6, 4, 20), shag("crest2", 0, 5.2, 0, 7, 5, 14), shag("pm_crest3", 8.2, 5.2, 0, 6, 3, 36), shag("pm_crest4", 5.0, 5.7, 0, 7, 4, 30),
        *pair("lac", (1, 1, 6), (3.6, 4.4, 9.4), (17, 14, -10), "hbrow"),
        *pair("eye", (2, 5, 5), (3.95, EY, EZ), (0, 13, 0), "heye"),
        *pair("cheek", (2, 5, 6), (4.6, -2.0, 1.4), (4, 4, 0), "hskin"),
        *pair("nos", (1, 2, 3), (1.35, -.9, 33.6), (6, 5, 0), "hnose"),
        *[c for i, (z, n) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (HW(UP, z) - .5, -2.75 - n / 2, z), (-12, 4, 0), "tooth", -.12)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.0 * k, EY / 3, EZ / 3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 13 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("tongue", (1, 1, 20), (0, -3.0 - j[1], 18 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (HW(LO, z) - .8, -3.2 + n / 2 - j[1], z - j[0]), (10, 3, 0), "tooth", -.16)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male; k = 1 if m else .6
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; W, B, skin = co.EXTRA[(co.v, int(m))]
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    pale, dark = co.FACE[(co.v, int(m))]; n = vnoise(x, y, z, 4, 3) - .5
    if r == "tongue": return mul(TONGUE, 1)
    if r == "tooth":
        t = ny if c.key.startswith("lt") else 1 - ny
        return ((196, 172, 130), (228, 214, 180), (246, 239, 220))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return co.mask(pale, dark, x, y, z, v, n)
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .6), "s": mul(mix(skin, co.mask(pale, dark, x, y, z, v, n), .75), .84)}.get(e, mul(co.mask(pale, dark, x, y, z, v, n), .9))
    if r == "hlid": return mul(mix(co.mask(pale, dark, x, y, z, v, n), skin, .3), 1.05)
    S_ = lambda f=1.0: mul(skin, f * (.92 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03))
    if r == "hbeard": return None if face == "bottom" or ny > .55 + .5 * rnd(i, 3, 5) else mul(co.throat(pale, dark, y, z, n), .92 if i % 2 else 1.04)
    if r in ("htuft", "hcrown"):
        col = co.crown(pale, dark, x, y, z, n, 1 - nz if r == "htuft" else 0)
        if r == "htuft" and nz * c.d < 2.6 * rnd(i if face in ("top", "bottom") else 1, 7, sum(map(ord, c.key))): return None                               # frayed ends
        return mul(col, .84 if (i * 2 + j // 3) % 4 == 0 else 1.06 if (i + j) % 3 == 0 else 1)
    if r == "hbrow": return mul(mix(co.mask(pale, dark, x, y, z, v, n), dark, .35), .92 if (i + j) % 3 == 0 else 1.05)
    if r == "hnose": return mul(skin, .40) if sf and a in (1, 2) and j == 0 else S_(1.05)
    if face == "bottom" and bone == "head" and z > 6 and nr[1] < 0: return MOUTH
    edge = 13.0 - 2.4 * v + 2.6 * (rnd(math.floor(y), 3, 1) - .5)                                        # the feathers end in a ragged line on the snout
    grain = lambda col: mul(col, .90 if (i + 2 * j) % 5 == 0 else 1.05 if (i + j) % 3 == 0 else 1)
    if bone == "jaw":
        if face == "top": return MOUTH if x < 1.6 else GUM
        if sf and j == 0 and z > 11: return S_(.76)
        return S_(.94) if z > edge + 1 else grain(co.throat(pale, dark, y, z, n))
    if r == "hsnout" or z > edge:
        if sf and -1.8 < y < 1.4 and 40 < z and (math.floor(z) + 2 * math.floor(y + 5)) % 5 in (0, 3): return S_(.70)                                    # the pitted wall of the snout
        if y < -1.9 and sf: return S_(.84 if math.floor(z / 1.6) % 2 else 1.0)
        return S_(1.10 if face == "top" else 1.0 if v > .3 else .94)
    if sf and x > 3 and (y + .4) ** 2 + (z - .4) ** 2 < 1.4: return mul(dark, .72)                       # ear
    return grain(co.mask(pale, dark, x, y, z, v, n))
