"""InGen Genes, head of the Diabloceratops, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 2.5 cm.
Measured on the skull with scale bar in Lund et al. 2016 (PLOS ONE 11: e0154403, fig. 3; its near relative Machairoceratops, of the same size), and on the reconstruction of the Natural History Museum of Utah.
Fact: skull about 1 m from beak to frill, the shortest and deepest snout of its group, a big round nose with a low horn and perhaps a second bump in front of it; straight horns over the eyes, longer than those of its later
relatives; a large three-sided spike on each cheek; a frill like a triangle, nearly plain, two windows, a notch at the top and beside it two spikes that rise and bend outwards to a point (44 cm of bone in the relative).
Guess: horn sheaths a fifth longer than the bone, shorter spikes in the female, skin and colours."""
from kit67 import *
from skin import *
from niger_head import tube
from nasuto_head import horn
K = 2                                                              # half pixels: x, y up, z towards the beak; origin = joint with the neck
#        z, top, bottom, half width of the upper head
UP = [(-4, 7.4, -4.6, 5.6), (2, 9.0, -7.4, 6.8), (7, 8.6, -8.8, 6.2), (11, 5.6, -9.2, 5.0), (15, 6.0, -9.5, 4.6), (20, 5.4, -9.8, 4.3), (24.0, 1.8, -9.8, 3.0)]
LO = [(1, -7.2, -12.6, 4.6), (8, -8.6, -14.0, 4.4), (15, -9.4, -14.4, 3.5), (19.6, -9.7, -13.9, 2.8), (22, -10.2, -13.2, 2.2)]
JAW = (0, -3.6, .9)
FRILL = (0, 3.6, .4); LEAN = -50
EYE = {(1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "i", (2, 2): "p", (3, 2): "i", (2, 3): "s", (1, 3): "s", (3, 3): "s"}


HORNS = {"pm_": ([(5.2, 7.4, 6.0), (6.4, 11.8, 7.8), (7.7, 16.0, 10.0), (9.0, 19.8, 12.8), (10.0, 22.8, 15.8)], (5, 4, 3, 2)),
         "pf_": ([(5.2, 7.4, 6.0), (6.2, 11.0, 7.6), (7.2, 14.4, 9.6), (8.2, 17.4, 12.0), (8.9, 19.6, 14.2)], (4, 4, 3, 2))}
# in the frame of the frill: up from the notch, then outwards
SPIKES = {"pm_": ([(4.6, 20.5, -1.6), (4.9, 26.0, -2.0), (6.0, 31.2, -1.8), (8.6, 35.6, -1.0), (12.6, 38.6, .2), (17.0, 39.4, 1.4)], (5, 5, 4, 3, 2)),
          "pf_": ([(4.6, 20.5, -1.6), (4.9, 24.8, -2.0), (5.7, 28.8, -1.9), (7.4, 32.2, -1.3), (10.0, 34.6, -.4)], (4, 4, 3, 2))}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        # deep narrow beak, the point hangs down
        box("bill0", (4, 9, 4), (0, -3.6, 25.0), (8, 0, 0), "hbill"), box("bill1", (3, 9, 3), (0, -5.8, 26.4), (3, 0, 0), "hbill", .05), box("bill2", (3, 4, 2), (0, -10.8, 26.0), (-6, 0, 0), "hbill"), box("bill3", (2, 2, 2), (0, -13.0, 25.4), (-14, 0, 0), "hbill"),
        # a low horn on the nose, a bump in front of it
        box("nh0", (3, 3, 5), (0, 7.0, 14.6), (4, 0, 0), "nhorn", at=(0, 2)), box("nh1", (2, 3, 3), (0, 9.2, 15.0), (12, 0, 0), "nhorn", at=(1, 2)), box("nh2", (2, 2, 3), (0, 6.2, 20.0), (16, 0, 0), "nhorn", at=(0, 2)),
        box("fore", (9, 3, 6), (0, 8.4, 7.0), (24, 0, 0), "hskin"),
        *pair("root", (5, 5, 5), (6.0, 6.9, 5.0), (-4, 34, -10), "hrim"),
        *[c for sex, (P, w) in HORNS.items() for c in horn(f"{sex}bh", P, w, "horn")],
        *pair("eye", (2, 5, 5), (5.9, 2.9, 6.4), (0, 9, 0), "heye"), *pair("brow", (2, 2, 7), (6.3, 5.9, 6.6), (8, 8, -14), "hrim"),
        *pair("cheek", (2, 7, 9), (5.3, -5.6, 8.4), (-4, 10, 0), "hskin"), *pair("nos", (1, 9, 8), (4.15, -1.6, 17.8), (-6, 6, 0), "hnose"),
        *pair("jugal", (3, 11, 6), (7.0, -3.0, 2.2), (-8, 0, 15), "hrim"), *pair("ej0", (4, 4, 5), (9.0, -8.6, 2.4), (-8, 0, 28), "epi", at=(0, 3)), *pair("ej1", (3, 4, 3), (10.7, -11.4, 2.5), (-8, 0, 34), "epi", at=(1, 3)), *pair("ej2", (2, 3, 2), (12.4, -13.8, 2.7), (-8, 0, 38), "epi", at=(2, 3))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.07 * k, 1.45, 3.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.95, diag=0), box("jbill", (4, 4, 4), (0, -11.3 - j[1], 22.8 - j[0]), (-12, 0, 0), "hjbill"), box("jtip", (2, 3, 2), (0, -9.9 - j[1], 24.4 - j[0]), (-26, 0, 0), "hjbill"),
        box("tongue", (4, 1, 12), (0, -9.0 - j[1], 12 - j[0]), (0, 0, 0), "tongue")], K))
    F_ = [  # a triangle with a keel and a notch at the top, the lower corners square
        box("keel0", (7, 13, 4), (0, 6.0, -.8), (-3, 0, 0), "frill"), box("keel1", (6, 10, 3), (0, 15.6, -1.2), (4, 0, 0), "frill"),
        *pair("side0", (9, 13, 3), (7.4, 7.0, -3.2), (-6, 28, 12), "frill"), *pair("side1", (8, 13, 3), (5.9, 16.8, -2.5), (3, 24, 17), "frill"), *pair("froot", (6, 9, 4), (7.0, 1.0, -3.4), (-10, 28, 0), "hrim"),
        *pair("squam", (6, 9, 3), (11.6, .6, -6.0), (-10, 40, -4), "frim", -.05), *pair("spr", (5, 4, 4), (4.7, 21.4, -1.8), (0, 10, 4), "frim", .04)]
    Z = [(0, -1.8), (6, -3.0), (10, -5.0), (13, -7.4), (15, -8.4)]
    for i, (x, y, a) in enumerate(((14.0, -1.8, 0), (14.1, 2.0, 4), (13.3, 5.8, 14), (12.1, 9.6, 18), (10.8, 13.4, 18), (9.4, 17.2, 20))):
        F_ += pair(f"es{i}", (2, 3, 2), (x, y, interp(Z, x)), (0, 26, a), "epi", .02 * (i % 3), at=(1, 3))
    F_ += [c for sex, (P, w) in SPIKES.items() for c in horn(f"{sex}sp", P, w, "hook")]
    m.add("frill", "head", FRILL, (LEAN, 0, 0), fine(F_, K))


def shield(co, x, y):
    """front of the frill as one picture; x sideways, y up from its root, in half pixels"""
    A, B, C = co.FR[(co.v, int(co.male))]; ax = abs(x); n = vnoise(x, y, 0, 5, 3) - .5
    if y < 1.5 + n * 2: return None
    d = math.hypot((ax - 6.4) / 3.4, (y - 11.5) / 5.4)                                # the windows
    if co.v == "forest":                                                              # crimson rosella: crimson with black scallops, blue towards the edge
        if d < 1: return mix(C, A, .55) if d < .7 else C
        i = math.floor(y / 3.4); r = math.hypot((ax + (i % 2) * 1.9) % 3.8 - 1.9, y % 3.4 + .4)
        g = B if ax > 11.2 - .26 * y + n * 2 and y < 15 else A
        return mix(g, C, .7) if r > 2.75 else g
    if co.v == "desert":                                                              # vermilion flycatcher: scarlet, black mask over the windows
        return C if d < 1 + .2 * n else mix(A, B, .75) if d < 1.35 else A
    if d < 1: return mix(B, C, .45) if d < .5 else B                                  # red-throated loon: rust red fields, thin pale lines on grey
    return C if d < 1.25 else mix(A, (236, 236, 232), .55) if (ax + .3 * y) % 2.6 < .8 else A


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; HR, HT = co.HORN[co.v if co.male else co.v + "f"]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    A, B, C = co.FR[(co.v, int(co.male))]
    if r == "tongue": return TONGUE
    if r in ("horn", "hook", "epi", "nhorn", "bhorn"):                                        # pale horn, dark point, growth rings; the foot takes the colour of the skin
        k, n = c.at; t = (k + (nz if r in ("horn", "hook") else 1 - ny)) / n
        col = interp([(0, 0), (.14, .35), (.34, 1), (.62, .92), (.86, .35), (1, .1)], t) if r != "nhorn" else interp([(0, .1), (.3, .55), (.75, 1), (1, .8)], t)
        ring = (i if face in ("east", "west") else j) if r in ("horn", "hook") else j
        col = mix(HT, HR, col); return mul(col, (.90 if ring % 3 == 0 else 1.02) * (.84 if face == "bottom" else 1.05 if face == "top" else 1))
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .5), "s": mul(eye, .76)}.get(e, ram[1])
    if r == "hlid": return T(1.8, .15)
    if r in ("frill", "frim"):
        if face == "back" or face == "bottom": return mul(T(2.4 if (math.floor(q[0] * K / 4) + math.floor(-q[1] * K / 5)) % 2 else 2.0, .3), .95)
        if r == "frim" or face == "top" or sf and not c.key.startswith("keel"): return mul(mix(C, ram[1], .35), .92 if (i // 2 + j // 2) % 2 else 1.05)
        s = shield(co, q[0] * K, -q[1] * K); return mul(s, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03) if s else T(2.0)
    if r == "hrim": return mul(mix(ram[1], A, .30 if co.male else .15), (1.06 if j == 0 else .96) * (.93 if (i + j) % 4 == 0 else 1))
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul({"forest": (88, 74, 66), "desert": (104, 88, 72), "arctic": (64, 63, 66)}[co.v], (1.14 if face == "top" else 1.05 - .035 * j) * (.92 if j % 3 == 2 else 1) * (.82 if c.key in ("bill2", "bill3") else 1))
    if r == "hnose":                                                                    # the swollen window; the nostril a big comma low in front
        f = co.face(.6, z, x, y); g = mul(f, .97) if f is not None else T(2.7, .2)
        if not sf: return g
        return mul(ram[0], .6) if (j, a) in ((4, 1), (4, 2), (5, 1), (5, 2), (5, 3), (6, 2), (6, 3), (3, 1)) else mul(g, .82) if (j, a) in ((3, 2), (4, 3), (3, 0), (4, 0), (5, 0)) else mul(g, 1.06) if j == 0 else g
    if face == "bottom" and bone == "head" and z > 6: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH
        f = co.jaw(z, x, y)
        if f is not None: return mul(f, .97 if (i // 2 + j) % 2 else .92)
        return T(4.2 if y > -12 else 5.2, .25)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = (y - bot) / (top - bot)
    if sf and z > 14 and v < .10: return mul(ram[0], .8)                                # mouth line
    t = interp([(0, 4.6), (.2, 3.8), (.38, 3.0), (.6, 2.6), (.80, 2.2), (.95, 1.8)], v)
    f = co.face(v, z, x, y)
    if f is not None: return mul(f, .96 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.02)
    if sf and v > .2 and rnd(math.floor(z / 2.4), math.floor(y / 2.4), 5) > .80: t -= .7        # large scales
    return T(t)
