"""InGen Genes, head of the Austroraptor, sculpted on its own at three times the size (3 x 3 texels per model pixel, 1 texel = 1.5 cm) and joined to the neck afterwards (see niger_head.py).
Outline measured on the skeletal by S. Hartman after the holotype MML-195 (Novas et al. 2009) and the skull of Currie & Paulina Carabajal 2012: about 80 cm long, mouth line to eye 13 cm, highest over the eye,
then one long slope to a snout that is only 8 cm tall at the tip. About two dozen small cone-shaped teeth on each side, close together, without saw edges, much like those of the spinosaurs.
Guess: how far the feathers reached on the face, the two long plumes behind the head (as in herons)."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout; mouth line at y -6, joint of the jaw at z 0
#      z, top, bottom, half width
UP = [(-5, 3.2, -4.8, 4.2), (0, 5.4, -6, 5.6), (8, 7.0, -6, 5.6), (15, 5.0, -6, 4.3), (25, 2.3, -6, 3.2), (34, .5, -6, 2.6), (44, -.7, -6, 2.4)]
LO = [(-2, -6.2, -9.4, 4.8), (9, -6.2, -11.6, 4.0), (20, -6.1, -10.6, 2.9), (32, -6, -9.3, 2.2), (43, -6, -8.6, 2.0)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -2.05, 0)
EYE = ("diiid", "ippig", "ippii", "ippis", "dsssd")                    # seen from the left, front to the left


def add(m, parent, at, pitch):
    T1 = [10 + 2.35 * i for i in range(14)]; X = [(s[0], s[3]) for s in UP]; XL = [(s[0], s[3]) for s in LO]
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("tip", (4, 5, 2), (0, -3.6, 44.6), (10, 0, 0), "hsnout"), *pair("tipc", (1, 4, 2), (1.9, -3.7, 43.9), (10, 30, 0), "hsnout"),
        box("crown", (7, 1, 9), (0, 6.6, 3.0), (-9, 0, 0), "hcrown"), box("nape", (7, 8, 6), (0, .6, -5.2), (-24, 0, 0), "hcrown"),
        box("ridge", (3, 1, 15), (0, 3.9, 20.6), (13.5, 0, 0), "hridge"),
        *pair("brow", (2, 1, 7), (4.7, 6.1, 8.4), (10, 10, -14), "hbrow"),
        *pair("eye", (2, 5, 5), (4.95, 2.6, 8.4), (0, 10, 0), "heye"),
        *pair("cheek", (2, 5, 8), (4.7, -3.2, 2.2), (0, 2, 0), "hskin"),
        *pair("plume", (1, 2, 12), (2.0, 5.7, -6.4), (-9, -7, 0), "hplume"), *pair("plume2", (1, 1, 12), (3.0, 2.7, -17.2), (-24, -5, 0), "hplume"),
        *pair("nos", (1, 1, 3), (2.45, -1.9, 40.6), (8, 3, 0), "hnose"),
        *[c for i, z in enumerate(T1 + [42.9]) for c in pair(f"tooth{i}", (1, 2 if i in (9, 11) else 1, 1), (interp(X, z) - .55, -6.3 - .3 * (i in (9, 11)), z), (6, 0, 0), "tooth", -.12)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.30 * k, .87, 2.8), (0, 0, 0), fine([box(f"{s}_lid", (2, 6, 6), (0, 0, 0), (0, 10 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (3, 2, 2), (0, -7.2 - j[1], 43.6 - j[0]), (-8, 0, 0), "hjaw"), box("tongue", (2, 1, 22), (0, -5.95 - j[1], 18 - j[0]), (-1, 0, 0), "tongue"),
        *[c for i, z in enumerate([11 + 2.35 * i for i in range(14)]) for c in pair(f"ltooth{i}", (1, 1, 1), (interp(XL, z) - .35, -5.9 - j[1], z - j[0]), (0, 0, 0), "tooth", -.2)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; key = (co.v, int(co.male)); skin, lip = co.FACE[key][:2]; crest, eye = co.ridge, co.eye
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 11) / (top + 11)))
    if r == "tongue": return TONGUE
    if r == "tooth": return (238, 232, 212)
    S_ = lambda f=1.0: mul(skin, f * (.93 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .3 else 1.03))
    if r == "heye":
        if not sf: return mul(skin, .8)
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 250, 230), .7), "d": mul(skin, .62), "s": mul(eye, .74)}[EYE[min(4, j)][min(4, a)]]
    if r == "hlid": return mul(skin, .84)
    if r == "hplume": return mul(crest, .84 if (i + j) % 3 == 0 else 1.05)
    if r == "hridge": return mix(S_(1.0), ram[1], .45) if z > 19 else mix(S_(), co.crown(T, i, j, z), .7)
    if r == "hnose": return mul(skin, .45) if sf and a in (0, 1) else S_(1.04)
    if r == "hbrow": return mul(co.crown(T, i, j, z), .9 if i % 2 else 1.0)
    if r == "hcrown": return co.crown(T, i, j, z)
    if face == "bottom" and bone == "head" and z > 6: return MOUTH
    edge = 16.5 - 3.5 * v + 1.8 * (rnd(math.floor(y), 3, 1) - .5)                                        # the feathers end in a ragged line in front of the eye
    if bone == "jaw":
        if face == "top" and z > 3: return MOUTH
        return mix(S_(.96), lip, .75 if y > -7.6 else .25) if z > edge + 3 else co.face(T, 0, z, y, i, j)
    if r == "hsnout" or z > edge:
        if y < -4.6 and sf: return mul(lip, 1.0 if i % 2 else .94)                                       # pale lip along the teeth
        return mix(S_(), ram[1], .38 if face == "top" else .22 if v > .86 else 0)
    if 11 < z and -2.5 < y < 3.4 and sf: return S_(.86)                                                  # bare lore between eye and snout
    if (y - 2.6) ** 2 + (z - 8.4) ** 2 < 14: return S_(.82)
    return co.face(T, v, z, y, i, j)
