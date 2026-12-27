"""InGen Genes, head of the Sinornithosaurus, sculpted on its own at three times the size (3 x 3 texels per model pixel, 1 texel = 4.7 mm) and joined to the neck afterwards (see niger_head.py).
Measured on the skull restored by Xu & Wu 2001 (Canadian Journal of Earth Sciences 38, fig. 3, side and top view with a 50 mm scale): 152 mm long, 40 mm high over the eye, 25 mm in the middle of the snout,
snout only 15 mm wide, 53 mm wide behind the eyes, ring of bones in the eye 27 mm across, lower jaw 8 mm deep in front and 18 mm behind, bowed.
Fact (IVPP V 12811): long low snout with a sharp tip, a gap between the front teeth and those of the cheek, the longest teeth in the middle of the snout, the wall of the snout in front of the eye covered with little pits.
Guess: that the pits show through the skin, the shaggy crest, how far the feathers reached on the face. The long teeth had partly slipped out of their sockets (Gianechini et al. 2010), so here they are drawn at the length of the restored skull."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-3.5, 4.3, -3.8, 4.3), (1.5, 5.6, -4.0, 5.3), (6.0, 5.8, -3.5, 4.9), (10, 4.5, -3.2, 3.9), (14.5, 3.2, -3.1, 2.9), (19.5, 2.5, -3.1, 2.2), (24.5, 1.7, -3.1, 1.9), (29.0, .6, -3.1, 1.6)]
LO = [(-2.0, -3.6, -7.4, 4.3), (5, -3.3, -7.7, 3.8), (12, -3.1, -6.6, 2.6), (20, -3.1, -5.5, 1.8), (28.6, -3.1, -4.9, 1.4)]
JK = dict(wt=.9, wb=.68, hs=.95, diag=0)
JAW = (0, -1.25, .1)
EZ, EY = 7.6, 1.6
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(28.6, 1), (27.4, 1), (24.6, 1), (23.2, 2), (21.8, 3), (20.4, 3), (19.0, 2), (17.6, 2), (16.2, 1), (14.8, 1)]           # the gap of the tooth row lies between the second and the third
LTEETH = [(27.0, 2), (25.4, 1), (23.8, 2), (22.0, 1), (20.0, 2), (18.0, 1), (16.4, 1)]
EYE = {(1, 0): "s", (2, 0): "s", (3, 0): "s", (0, 1): "s", (1, 1): "i", (2, 1): "p", (3, 1): "g", (4, 1): "s", (0, 2): "s", (1, 2): "i", (2, 2): "p", (3, 2): "p", (4, 2): "s", (0, 3): "s", (1, 3): "i", (2, 3): "i", (3, 3): "i", (4, 3): "s"}


def shag(key, z, y, x, L, w, up, yaw=0):
    """a ragged tuft that lies over the crown and lifts at its tip"""
    R = ry(math.radians(yaw)) @ rx(math.radians(up)); c = np.array((x, y, z), float) + R @ np.array([0, 0, -L / 2])
    return box(key, (w, 1, L), tuple(c), euler(R), "htuft")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("tip", (3, 3, 2), (0, -1.5, 29.6), (24, 0, 0), "hsnout"),
        box("crown", (6, 1, 8), (0, 5.8, 1.4), (-2, 0, 0), "hcrown"), box("nape", (7, 7, 5), (0, .8, -3.8), (-20, 0, 0), "hcrown"),
        shag("crest0", 5.5, 6.2, 0, 8, 3, 17), shag("crest1", 2.0, 6.0, 0, 9, 5, 10), shag("crest2", -1.5, 5.2, 0, 8, 6, 1),
        *[c for s, k in (("l", 1), ("r", -1)) for c in (shag(f"side_{s}", 1.0, 5.0, 3.2 * k, 7, 2, 8, -12 * k), shag(f"ear_{s}", -.5, 2.0, 4.8 * k, 6, 1, -6, -10 * k))],
        *pair("lac", (1, 1, 6), (3.6, 4.4, 9.4), (17, 14, -10), "hbrow"),
        *pair("eye", (2, 5, 5), (3.95, EY, EZ), (0, 13, 0), "heye"),
        *pair("cheek", (2, 5, 6), (4.6, -2.0, 1.4), (4, 4, 0), "hskin"),
        *pair("nos", (1, 2, 3), (1.45, -.4, 27.2), (20, 5, 0), "hnose"),
        *[c for i, (z, n) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 1), (HW(UP, z) - .45, -2.95 - n / 2, z), (-12, 4, 0), "tooth", -.12)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.0 * k, EY / 3, EZ / 3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 13 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("tongue", (2, 1, 15), (0, -3.0 - j[1], 15 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (HW(LO, z) - .7, -3.2 + n / 2 - j[1], z - j[0]), (10, 3, 0), "tooth", -.16)],
        *pair("beard", (1, 3, 7), (1.2, -7.0 - j[1], 4.5 - j[0]), (16, 4, 6), "hbeard")], K))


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
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .6), "s": mul(skin, .80)}.get(e, mul(co.mask(pale, dark, x, y, z, v, n), .9))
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
    edge = 17.0 - 2.6 * v + 2.6 * (rnd(math.floor(y), 3, 1) - .5)                                        # the feathers end in a ragged line on the snout
    grain = lambda col: mul(col, .90 if (i + 2 * j) % 5 == 0 else 1.05 if (i + j) % 3 == 0 else 1)
    if bone == "jaw":
        if face == "top": return MOUTH if x < 1.6 else GUM
        if sf and j == 0 and z > 11: return S_(.76)
        return S_(.94) if z > edge + 1 else grain(co.throat(pale, dark, y, z, n))
    if r == "hsnout" or z > edge:
        if sf and -1.8 < y < 1.4 and 14 < z < 22.5 and (math.floor(z) + 2 * math.floor(y + 5)) % 5 in (0, 3): return S_(.70)                                    # the pitted wall of the snout
        if y < -1.9 and sf: return S_(.84 if math.floor(z / 1.6) % 2 else 1.0)
        return S_(1.10 if face == "top" else 1.0 if v > .3 else .94)
    if sf and x > 3 and (y + .4) ** 2 + (z - .4) ** 2 < 1.4: return mul(dark, .72)                       # ear
    return grain(co.mask(pale, dark, x, y, z, v, n))
