"""InGen Genes, head of the Massospondylus, sculpted on its own at three times the size (3 x 3 texels per model pixel, 1 texel = 12 mm) and joined to the neck afterwards (see niger_head.py).
Measured on Scott Hartman's silhouette for the length and on the published skulls BP/1/5241 and BP/1/4934 (Chapelle and Choiniere 2018) for the shape.
Fact: a small low skull, half as long as the thigh, broad behind, with a huge round eye socket in the rear half, a large nostril right at the front and a blunt snout that is higher than that of the Eoraptor; the lower jaw is a little shorter
than the upper one; 4 + 14 to 22 leaf-shaped teeth above, up to 26 below. A horny beak was proposed in 1986 and is now thought unlikely, so it has none.
Guess: the lips and soft cheeks, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel: x, y up, z towards the tip of the snout; the row of the upper teeth is y -1.9
#      z, top, bottom, half width
UP = [(-3.4, 6.0, -3.4, 3.6), (.4, 8.0, -3.3, 4.7), (4.2, 8.7, -2.6, 5.0), (8.6, 8.0, -2.2, 4.5), (12.4, 6.7, -2.0, 3.6), (16.4, 5.9, -1.9, 3.0), (20.2, 4.3, -1.9, 2.5)]
LO = [(-1.6, -2.8, -6.0, 3.6), (5, -2.1, -6.6, 3.5), (12, -1.8, -5.6, 2.8), (18.4, -1.8, -4.5, 2.1)]
JK = dict(wt=.9, wb=.68, hs=.95, diag=0)
JAW = (0, -.75, .2)
EZ, EY = 7.0, 3.6
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = (9.0, 10.5, 12.0, 13.5, 15.0, 16.5, 18.0, 19.5)
LTEETH = (10.2, 12.0, 13.8, 15.6, 17.2)
#       seen from the left, front to the left: a big round pupil
EYE = ("diiid", "igppi", "ipppi", "ipppi", "dsssd")


def add(m, parent, at, pitch):
    j = (JAW[2] * K, JAW[1] * K)
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("tip", (4, 5, 2), (0, .9, 20.8), (16, 0, 0), "hsnout"),
        box("crown", (6, 1, 7), (0, 8.2, 3.2), (-4, 0, 0), "hcrown"), box("nape", (7, 8, 4), (0, 1.8, -3.4), (-24, 0, 0), "hcrown"),
        *pair("brow", (2, 1, 7), (4.0, 7.5, 7.0), (2, 9, -14), "hbrow"),
        *pair("eye", (2, 5, 5), (4.05, EY, EZ), (0, 11, 0), "heye"),
        *pair("cheek", (2, 5, 6), (4.1, -1.0, 1.4), (6, 4, 0), "hskin"), *pair("maxr", (1, 2, 9), (3.05, -.8, 12.8), (0, 9, 0), "hskin"),
        *pair("nos", (1, 3, 4), (2.55, 2.6, 17.8), (20, 8, 0), "hnose"),
        *[c for i, z in enumerate(TEETH) for c in pair(f"tooth{i}", (1, 1, 1), (HW(UP, z) - .8, -2.05, z), (-12, 6, 0), "tooth", -.18)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.10 * k, EY / 3, EZ / 3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 11 * k, 0), "hlid", .06)], K))
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (3, 2, 2), (0, -3.1 - j[1], 18.8 - j[0]), (-14, 0, 0), "hjaw"), box("tongue", (2, 1, 11), (0, -2.0 - j[1], 11 - j[0]), (0, 0, 0), "tongue"),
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
    if r == "hbrow": return mul(mix(cap, shade, .4), f * (1.12 if face == "top" else .9))
    if face == "bottom" and bone == "head" and z > 5 and nr[1] < 0: return MOUTH
    if r == "hnose": return mul(snout, .4) if sf and a in (0, 1) and j == 0 else mul(snout, f)
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 3) / (top + 3)))
    if bone == "jaw":
        if face == "top" and z > 4: return MOUTH if x < 2 else GUM
        v = -.2
    elif sf and y < -.7 and z > 9: return mul(mix(co.face(x, y, z, .1, r, face), snout, .3), .84 if math.floor(z / 1.5) % 2 else 1.0)       # scales of the lip
    if sf and bone == "head" and x > 2.6 and (y - 1.6) ** 2 + (z - .2) ** 2 < 1.5: return mul(shade, .6)                                   # ear
    return mul(co.face(x, y, z, v, r, face), f * (1.06 if face == "top" else .92 if face == "bottom" else 1))
