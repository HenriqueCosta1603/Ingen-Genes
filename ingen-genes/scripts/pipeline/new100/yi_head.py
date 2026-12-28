"""InGen Genes, head of the Yi qi, sculpted on its own at three times the size (3 x 3 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
After the figures of Xu et al. (2015) and the silhouette by E. Willoughby: short, high and blunt, the lower jaw bent down at the tip, a very large eye, few teeth and only at the tip of the jaws: four above on each side, long and
leaning forwards, the lower ones even more. Feathers like brushes on the whole head but for the snout. Guess: the tuft on the nape, the colour of the bare skin."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout
UP = [(-5, 3.0, -3.6, 3.7), (0, 5.4, -4.0, 4.9), (4.6, 5.0, -3.6, 4.7), (8, 3.0, -3.0, 3.3), (11, 1.2, -2.7, 2.4), (13.4, -.6, -2.5, 1.8)]
LO = [(-1, -3.4, -5.8, 3.3), (4.5, -3.3, -5.4, 2.9), (8.5, -3.3, -5.0, 2.1), (12.4, -3.5, -5.0, 1.5)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.05, .2)
EYE = {(0, 1): "d", (1, 0): "d", (1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "p", (2, 2): "p", (3, 2): "i", (2, 0): "i", (3, 0): "d", (0, 2): "i", (1, 3): "s", (2, 3): "s", (0, 3): "d", (3, 3): "d", (0, 0): "d"}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("tip", (3, 2, 2), (0, -1.5, 13.0), (12, 0, 0), "hsnout"),
        box("crown", (6, 1, 6), (0, 5.4, 1.6), (-4, 0, 0), "hcrown"), box("nape", (6, 5, 4), (0, 1.4, -4.6), (-28, 0, 0), "hcrown"), box("tuft", (4, 2, 5), (0, 4.6, -4.2), (22, 0, 0), "hcrown"), box("pm_tuft", (2, 1, 5), (0, 5.4, -7.2), (30, 0, 0), "hcrown"),
        *pair("brow", (1, 1, 5), (4.3, 4.0, 4.0), (8, 10, -14), "hbrow"), *pair("eye", (2, 4, 4), (4.15, 1.4, 4.1), (0, 13, 0), "heye"),
        *pair("cheek", (1, 3, 5), (4.1, -2.4, 1.6), (0, 6, 0), "hskin"), *pair("nos", (1, 1, 2), (2.0, -.2, 11.4), (24, 12, 0), "hnose"),
        *[c for i, (z, x) in enumerate(((10.4, 2.0), (11.7, 1.6), (12.9, 1.2), (13.9, .5))) for c in pair(f"tooth{i}", (1, 1, 1), (x, -2.75, z), (-24, 0, 0), "tooth", -.08)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.07 * k, .47, 1.37), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 12 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("tongue", (2, 1, 7), (0, -3.2 - j[1], 7 - j[0]), (-2, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((10.6, 1.5), (11.8, 1.1), (12.8, .5))) for c in pair(f"ltooth{i}", (1, 1, 1), (x, -3.05 - j[1], z - j[0] + .3), (38, 0, 0), "tooth", -.2)]], K))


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
        if r == "hcrown": return mul(mix(ram[1], co.ridge, .75 if co.male else .5), .80 if i % 2 else 1.06)
        return mix(mul(ram[1], 1.05), co.ridge, .35)
    S_ = lambda f=1.0: mul(skin, f * (.92 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.04))
    if r == "hnose": return mul(skin, .5) if sf and a in (1, 2) else S_(1.05)
    if face == "bottom" and bone == "head" and z > 4: return MOUTH
    edge = 9.4 - 1.6 * v + 1.1 * (rnd(math.floor(y), 3, 1) - .5)                                        # the feathers end in a ragged line before the eye
    if bone == "jaw":
        if face == "top": return MOUTH
        return S_(.92) if z > edge + 1.5 else co.throat(T(5.2, .3), z)
    if r == "hsnout" or z > edge: return S_(1.12 if face == "top" else 1.0 if v > .3 else .9)
    if z > 1.6 and (y - 1.3) ** 2 + (z - 4.0) ** 2 < 7.5 and sf: return S_(.84)                            # thin bare ring round the big eye
    return co.cap(T(interp([(0, 5.0), (.3, 4.2), (.5, 2.8), (.75, 1.8), (1, 1.4)], v), .5), v, z)
