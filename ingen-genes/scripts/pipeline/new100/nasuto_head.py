"""InGen Genes, head of the Nasutoceratops, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 2.5 cm.
Measured on the drawings of the skull with scale bar in Sampson et al. 2013 (Proc. R. Soc. B 280: 20131186, fig. 1a, b): 1.26 m from beak to frill along the ground line, frill .74 m wide, nearly round.
Fact: a snout as short as it is deep, swollen round a nostril window that takes three quarters of the length in front of the eye; the nose horn only a long low blade; a steep forehead; horns over the eyes that go forward and
outward, bend in and turn up at the points, 46 cm of bone, two fifths of the skull; the largest cheek horns of its group (8.5 cm); frill without spikes, seven low scallops on each side, one in the middle, four or five on the cheek side.
Guess: horn sheaths a fifth longer than the bone, the nostril at the lower front of its window as in other animals with a big nose, shorter horns in the female, skin and colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # half pixels: x, y up, z towards the beak; origin = joint with the neck
#        z, top, bottom, half width of the upper head
UP = [(-4, 7.6, -4.6, 5.8), (2, 9.2, -7.6, 7.0), (7, 8.8, -8.8, 6.4), (11, 5.0, -9.2, 5.1), (15, 5.4, -9.5, 4.5), (20, 5.2, -9.8, 4.2), (24.2, 2.6, -9.8, 3.1)]
LO = [(1, -7.2, -12.6, 4.6), (8, -8.6, -14.0, 4.4), (15, -9.4, -14.4, 3.5), (19.6, -9.7, -13.9, 2.8), (22, -10.2, -13.2, 2.2)]
JAW = (0, -3.6, .9)
FRILL = (0, 3.6, .4); LEAN = -62
EYE = {(1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "i", (2, 2): "p", (3, 2): "i", (2, 3): "s", (1, 3): "s", (3, 3): "s"}


def rod(key, a, b, w, h, role, inf=0.0, over=.8, **k):
    """a bar from a to b (x, y, z), on both sides; horns are chains of these"""
    a, b = np.array(a, float), np.array(b, float); f = (b - a) / np.linalg.norm(b - a); X = np.cross([0, 1, 0], f); X /= np.linalg.norm(X)
    return pair(key, (w, h, np.linalg.norm(b - a) + over), (a + b) / 2, euler(np.column_stack([X, np.cross(f, X), f])), role, inf, **k)


def horn(key, P, w, role, h=None):
    n = len(P) - 1; h = h or w
    return [c for i in range(n) for c in rod(f"{key}{i}", P[i], P[i + 1], w[i], h[i], role, .02 * (n - i), at=(i, n))]


HORNS = {"pm_": ([(5.8, 7.8, 5.4), (9.6, 8.4, 9.4), (12.6, 9.2, 14.0), (14.0, 10.8, 18.8), (13.2, 13.8, 22.6), (11.6, 17.0, 24.4)], (5, 4, 4, 3, 2)),
         "pf_": ([(5.8, 7.8, 5.4), (9.0, 8.2, 8.8), (11.4, 8.8, 12.6), (12.4, 10.2, 16.4), (11.8, 12.6, 19.4), (10.6, 15.0, 20.8)], (4, 4, 3, 2, 1))}
# places on the horns where plants hang (bones without cubes, AdornLayer.java): middle of each horn, point of each horn, the blade on the nose
TRIMS = dict(l_trim0=(10.8, 10.6, 11.4), r_trim0=(-10.8, 10.6, 11.4), l_trim1=(13.4, 12.6, 18.0), r_trim1=(-13.4, 12.6, 18.0), trim=(0, 9.0, 15.4))


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        # deep narrow beak, the point hangs down
        box("bill0", (4, 9, 4), (0, -3.6, 25.0), (8, 0, 0), "hbill"), box("bill1", (3, 9, 3), (0, -5.8, 26.4), (3, 0, 0), "hbill", .05), box("bill2", (3, 4, 2), (0, -10.8, 26.0), (-6, 0, 0), "hbill"), box("bill3", (2, 2, 2), (0, -13.0, 25.4), (-14, 0, 0), "hbill"),
        # the horn of the nose: a long low blade, a little thicker in front
        box("nh0", (3, 3, 9), (0, 6.0, 14.8), (3, 0, 0), "nhorn", at=(0, 2)), box("nh1", (2, 2, 5), (0, 7.6, 15.8), (5, 0, 0), "nhorn", at=(1, 2)),
        box("fore", (9, 3, 6), (0, 8.4, 7.0), (24, 0, 0), "hskin"),
        *pair("root", (5, 5, 5), (6.0, 6.9, 5.0), (-4, 34, -10), "hrim"),
        *[c for sex, (P, w) in HORNS.items() for c in horn(f"{sex}bh", P, w, "horn")],
        *pair("eye", (2, 5, 5), (5.9, 2.9, 6.4), (0, 9, 0), "heye"), *pair("brow", (2, 2, 7), (6.3, 5.9, 6.6), (8, 8, -14), "hrim"),
        *pair("cheek", (2, 7, 9), (5.3, -5.6, 8.4), (-4, 10, 0), "hskin"), *pair("nos", (1, 9, 8), (4.15, -1.6, 17.8), (-6, 6, 0), "hnose"),
        *pair("jugal", (3, 11, 6), (7.3, -3.0, 2.2), (-8, 0, 15), "hrim"), *pair("ej0", (3, 4, 4), (9.2, -8.8, 2.6), (-8, 0, 26), "epi", at=(0, 3)), *pair("ej1", (2, 3, 2), (10.6, -11.4, 2.9), (-8, 0, 32), "epi", at=(2, 3))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.07 * k, 1.45, 3.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    for n, p in TRIMS.items(): m.add(n, "head", tuple(v / K for v in p), (0, 0, 0), [])
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.95, diag=0), box("jbill", (4, 4, 4), (0, -11.9 - j[1], 22.6 - j[0]), (-12, 0, 0), "hjbill"), box("jtip", (2, 3, 2), (0, -10.9 - j[1], 24.3 - j[0]), (-26, 0, 0), "hjbill"),
        box("tongue", (4, 1, 12), (0, -9.0 - j[1], 12 - j[0]), (0, 0, 0), "tongue")], K))
    F_ = [  # saddle: a keel in the middle, sides that droop like a roof, a round plain edge
        box("keel0", (8, 14, 4), (0, 6.4, -1.0), (-4, 0, 0), "frill"), box("keel1", (7, 13, 3), (0, 18.4, -1.6), (5, 0, 0), "frill"),
        *pair("side0", (13, 15, 3), (7.8, 8.4, -4.6), (-14, 36, 4), "frill"), *pair("side1", (12, 13, 3), (7.6, 18.4, -4.5), (4, 32, 10), "frill"), *pair("froot", (6, 9, 4), (7.0, 2.0, -4.0), (-14, 32, 0), "hrim"),
        *pair("arch", (10, 4, 4), (4.8, 24.6, -2.6), (8, 18, -12), "frim"), *pair("corner", (8, 6, 3), (10.9, 21.4, -6.2), (6, 34, -42), "frim", -.05)]
    Z = [(0, -1.8), (6.6, -3.4), (10.2, -5.8), (13, -9.0), (15, -9.6)]
    for i, (x, y, a) in enumerate(((11.9, 1.6, -14), (13.0, 5.2, -12), (13.8, 8.8, -8), (14.3, 12.4, 0), (14.2, 16.0, 8), (13.4, 19.5, 24), (11.6, 22.7, 42), (8.6, 25.2, 60), (4.9, 26.6, 74))):
        F_ += pair(f"es{i}", (2, 3 if i < 3 else 4, 2), (x, y, interp(Z, x)), (0, 30 if x > 9 else 14, a), "epi", .02 * (i % 3), at=(1, 3))
    F_ += [box("em", (4, 2, 2), (0, 27.1, -1.8), (5, 0, 0), "epi", .03, at=(1, 3))]
    m.add("frill", "head", FRILL, (LEAN, 0, 0), fine(F_, K))


def shield(co, x, y):
    """front of the frill as one picture; x sideways, y up from its root, in half pixels"""
    A, B, C = co.FR[(co.v, int(co.male))]; ax = abs(x); n = vnoise(x, y, 0, 5, 3) - .5
    if y < 2.5 + n * 2: return None
    d = math.hypot((ax - 7.8) / 4.4, (y - 14.6) / 5.6)                               # the windows
    if co.v == "forest":                                                              # bill of a hornbill: yellow, red towards the edge, dark windows with a pale rim
        if d < 1: return mix(C, A, .18) if d < .72 else C
        if d < 1.28: return mix(B, (255, 244, 206), .45)
        return mix(A, B, max(0, min(1, 1.25 - math.hypot(ax / 15, (y - 3) / 24) + .5 * n)))
    if co.v == "desert":                                                              # collared lizard: turquoise with pale drops, double black collar along the edge
        r = math.hypot(ax / 14.5, (y - 11) / 14.5)
        if d < .5: return C
        if d < .85: return B
        return C if .84 < r + .1 * n < .93 else (240, 236, 220) if r > .93 and co.male else B if rnd(math.floor(x / 2.2), math.floor(y / 2.2), 7) > .78 else A
    if d < 1: return C                                                                # smew: white, black mask, black cracks
    return C if abs(vnoise(x, y, 3, 4.4, 21) - .5) < .035 else A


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
    if r == "hrim": return mul(mix(ram[1], co.RUST[int(co.male)] if co.v == "desert" else A, .30 if co.male else .15), (1.06 if j == 0 else .96) * (.93 if (i + j) % 4 == 0 else 1))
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
