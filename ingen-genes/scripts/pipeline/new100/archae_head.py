"""InGen Genes, head of the Archaeopteryx, sculpted on its own at three times the size (3 x 3 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Outline after the silhouettes by S. Hartman and M. Martyniuk (phylopic.org): a small wedge, highest just behind the eye, a very large eye socket, a slender pointed snout that is not a beak.
Small teeth set apart, long low nostril half way down the snout, feathers that thin out before the eye.
Guess: how far the feathers reached on the face, the colour of the bare skin."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout
UP = [(-5, 2.6, -3.4, 3.3), (0, 4.8, -4.0, 4.4), (5, 4.5, -3.4, 4.3), (9, 2.4, -2.9, 3.0), (13.5, .7, -2.7, 2.1), (18, -.8, -2.6, 1.4)]
LO = [(-1, -3.3, -5.4, 2.9), (6, -3.2, -4.9, 2.6), (11, -2.9, -4.2, 1.8), (16.8, -2.7, -3.6, 1.1)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.05, .2)
EYE = {(0, 1): "d", (1, 0): "d", (1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "p", (2, 2): "p", (3, 2): "i", (2, 0): "i", (3, 0): "d", (0, 2): "i", (1, 3): "s", (2, 3): "s", (0, 3): "d", (3, 3): "d", (0, 0): "d"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("tip", (2, 1, 2), (0, -1.95, 17.9), (9, 0, 0), "hsnout"),
        box("crown", (5, 1, 7), (0, 4.7, 1.4), (-2, 0, 0), "hcrown"), box("nape", (5, 5, 4), (0, .9, -4.6), (-24, 0, 0), "hcrown"),
        *pair("brow", (1, 1, 5), (3.9, 3.5, 4.6), (8, 8, -14), "hbrow"), *pair("eye", (2, 4, 4), (3.7, 1.0, 4.7), (0, 12, 0), "heye"),
        *pair("cheek", (1, 3, 5), (3.7, -2.4, 2.0), (0, 4, 0), "hskin"), *pair("nos", (1, 1, 4), (1.75, -.5, 13.2), (17, 9, 0), "hnose"),
        *[c for i, (z, x) in enumerate(((9.6, 2.1), (11.6, 1.8), (13.6, 1.5), (15.6, 1.2), (17.6, .8))) for c in pair(f"tooth{i}", (1, 1, 1), (x, -2.95, z), (6, 0, 0), "tooth", -.16)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (.92 * k, .34, 1.57), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 12 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("tongue", (2, 1, 10), (0, -2.8 - j[1], 10 - j[0]), (-2, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((10.6, 1.5), (12.8, 1.2), (15.0, .9))) for c in pair(f"ltooth{i}", (1, 1, 1), (x, -2.75 - j[1], z - j[0]), (0, 0, 0), "tooth", -.2)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; W, B, skin = co.EXTRA[(co.v, int(co.male))]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    if r == "tongue": return TONGUE
    if r == "tooth": return (238, 232, 212)
    if r == "heye":
        if not sf: return ram[1]
        return {"i": co.eye, "p": (15, 12, 11), "g": mix(co.eye, (255, 246, 220), .5), "d": mul(skin, .72), "s": mul(co.eye, .74)}.get(EYE.get((a, j)), mul(skin, .72))
    if r == "hlid": return mul(skin, 1.12)
    if r in ("hbrow", "hcrown"):
        if r == "hcrown": return mul(mix(ram[1], co.ridge, .75 if co.male else .5), .84 if (i + (j // 2)) % 3 == 2 else 1.05)
        return mul(ram[0], 1.05)
    S_ = lambda f=1.0: mul(skin, f * (.92 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.04))
    if r == "hnose": return mul(skin, .5) if sf and a in (1, 2) else S_(1.05)
    if face == "bottom" and bone == "head" and z > 4: return MOUTH
    edge = 8.6 - 1.6 * v + 1.1 * (rnd(math.floor(y), 3, 1) - .5)                                        # the feathers end in a ragged line before the eye
    if bone == "jaw":
        if face == "top": return MOUTH
        return S_(.92) if z > edge + 1.5 else co.throat(T(5.2, .3), z)
    if r == "hsnout" or z > edge: return S_(1.12 if face == "top" else 1.0 if v > .3 else .9)
    if z > 1.6 and (y - .9) ** 2 + (z - 4.6) ** 2 < 7.5 and sf: return S_(.84)                            # thin bare ring round the big eye
    return co.cap(T(interp([(0, 5.0), (.3, 4.2), (.5, 2.8), (.75, 1.8), (1, 1.4)], v), .5), v, z)
