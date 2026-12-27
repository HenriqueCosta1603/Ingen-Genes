"""InGen Genes, head of the Zuniceratops, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.9 cm.
Measured on a photograph of the mounted skull in the Arizona Museum of Natural History (side view), turned level along the tooth row.
Fact: a snout longer and lower than in the later horned dinosaurs, a round nostril right behind the hooked beak, no horn on the nose, only a low narrow ridge; horns that rise from the brow just in front of the eye and go forward,
nearly straight, as long as the snout; a small plain cheek horn; a thin frill with two large windows. The horns of the young were shorter (bone "horns", DinoGeoModel.java).
Guess: horn sheaths a quarter longer than the bone, the smooth edge of the frill, skin over the windows, shorter horns in the female, skin and colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # half pixels: x, y up, z towards the beak; origin = joint with the neck
#        z, top, bottom, half width of the upper head
UP = [(-4, 6.6, -4.0, 4.6), (2, 7.8, -5.4, 5.8), (7, 8.0, -5.6, 5.4), (11.5, 6.8, -5.0, 4.4), (15, 5.4, -4.4, 3.5), (19, 4.6, -4.2, 2.9), (23, 2.6, -4.4, 2.2)]
LO = [(0, -4.4, -9.2, 3.9), (7, -5.0, -9.6, 3.7), (14, -4.6, -8.6, 2.8), (19, -4.4, -7.8, 2.1), (22, -4.6, -7.0, 1.6)]
JAW = (0, -2.4, .6)
FRILL = (0, 3.0, .2); LEAN = -54
EYE = {(1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "i", (2, 2): "p", (3, 2): "i", (2, 3): "s", (1, 3): "s", (3, 3): "s"}


def rod(key, a, b, w, h, role, inf=0.0, over=.8, **k):
    """a bar from a to b (x, y, z), on both sides; horns are chains of these"""
    a, b = np.array(a, float), np.array(b, float); f = (b - a) / np.linalg.norm(b - a); X = np.cross([0, 1, 0], f); X /= np.linalg.norm(X)
    return pair(key, (w, h, np.linalg.norm(b - a) + over), (a + b) / 2, euler(np.column_stack([X, np.cross(f, X), f])), role, inf, **k)


def horn(key, P, w, role, h=None):
    n = len(P) - 1; h = h or w
    return [c for i in range(n) for c in rod(f"{key}{i}", P[i], P[i + 1], w[i], h[i], role, .02 * (n - i), at=(i, n))]


HORNS = {"pm_": ([(3.9, 7.0, 8.2), (5.4, 9.4, 12.0), (6.7, 11.4, 16.4), (7.5, 13.6, 21.0), (7.8, 16.6, 25.2)], (4, 3, 2, 1)),
         "pf_": ([(3.9, 7.0, 8.2), (5.2, 9.0, 11.4), (6.2, 10.6, 14.8), (6.8, 12.4, 18.2), (7.0, 14.6, 21.2)], (3, 3, 2, 1))}
BROW = (0, 7.0, 8.2)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        # narrow hooked beak
        box("bill0", (3, 6, 3), (0, -.8, 23.6), (10, 0, 0), "hbill"), box("bill1", (3, 6, 2), (0, -2.2, 25.0), (2, 0, 0), "hbill", .05), box("bill2", (2, 4, 2), (0, -5.4, 25.0), (-8, 0, 0), "hbill"),
        box("ridge", (2, 2, 8), (0, 5.3, 17.0), (13, 0, 0), "hskin"), box("fore", (6, 2, 6), (0, 7.9, 8.2), (10, 0, 0), "hskin"),
        *pair("root", (4, 4, 5), (4.0, 6.6, 8.0), (-24, 18, -8), "hrim"),
        *pair("eye", (2, 5, 5), (4.55, 2.9, 8.6), (0, 12, 0), "heye"), *pair("brow", (2, 2, 7), (5.0, 5.8, 8.8), (4, 11, -12), "hrim"),
        *pair("cheek", (2, 5, 8), (4.5, -2.2, 6.4), (-4, 12, 0), "hskin"), *pair("nos", (1, 5, 5), (2.85, 1.2, 19.4), (-4, 8, 0), "hnose"),
        *pair("jugal", (3, 9, 5), (5.8, -2.2, 3.0), (-6, 0, 14), "hrim"), *pair("ej0", (2, 3, 3), (7.2, -7.0, 3.2), (-6, 0, 24), "epi", at=(0, 2))], K))
    m.add("horns", "head", tuple(v / K for v in BROW), (0, 0, 0), fine([c for sex, (P, w) in HORNS.items() for c in horn(f"{sex}bh", [tuple(np.array(p) - BROW) for p in P], w, "horn")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.62 * k, 1.45, 4.3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 12 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.95, diag=0), box("jbill", (3, 3, 4), (0, -6.0 - j[1], 22.4 - j[0]), (-16, 0, 0), "hjbill"), box("jtip", (1, 2, 2), (0, -5.2 - j[1], 24.0 - j[0]), (-30, 0, 0), "hjbill"),
        box("tongue", (3, 1, 11), (0, -4.6 - j[1], 12 - j[0]), (0, 0, 0), "tongue")], K))
    F_ = [  # a thin saddle: bar in the middle, skin over the windows set back between raised rims, smooth edge
        box("keel0", (5, 13, 3), (0, 6.0, -.8), (-4, 0, 0), "frill"), box("keel1", (4, 13, 2), (0, 17.4, -1.0), (4, 0, 0), "frill"),
        *pair("pane0", (12, 13, 2), (7.0, 9.6, -4.2), (-6, 30, 2), "frill"), *pair("pane1", (12, 11, 2), (6.8, 18.2, -3.9), (4, 28, 6), "frill"), *pair("froot", (6, 7, 3), (5.6, 2.2, -3.0), (-10, 30, 0), "hrim"),
        *pair("bar0", (3, 10, 3), (10.6, 5.8, -5.5), (-6, 34, -14), "frim"), *pair("bar1", (3, 10, 3), (11.4, 14.0, -5.9), (0, 34, 3), "frim", .04),
        *pair("arch", (9, 3, 3), (4.2, 23.9, -2.2), (8, 16, -10), "frim"), *pair("corner", (7, 3, 3), (9.8, 20.6, -5.0), (6, 32, -48), "frim", -.05)]
    m.add("frill", "head", FRILL, (LEAN, 0, 0), fine(F_, K))


def shield(co, x, y):
    """front of the frill as one picture; x sideways, y up from its root, in half pixels"""
    A, B, C = co.FR[(co.v, int(co.male))]; ax = abs(x); n = vnoise(x, y, 0, 5, 3) - .5
    if y < 2 + n * 2: return None
    d = math.hypot((ax - 6.6) / 3.9, (y - 13.6) / 6.6)                               # the windows
    if co.v == "forest": return C if .86 < d < 1.1 else (240, 238, 228) if .66 < d <= .86 and co.male else B if d <= .86 else A if (math.floor(y / 2) + math.floor(ax)) % 5 else mix(A, C, .35)   # green, white bar, red heart
    if co.v == "desert": return C if d < .42 else A if d < 1 else C if d < 1.2 else mix(B, C, .25) if (math.floor(ax * .7) + math.floor(y / 3)) % 4 == 0 else B       # eye spots like the rackets of a motmot
    return B if d < .62 else C if d < .86 else A if (math.floor(y / 3)) % 4 else mix(A, C, .25)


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
    if r == "hrim": return mul(mix(ram[1], A, .22 if co.male else .10), (1.06 if j == 0 else .96) * (.93 if (i + j) % 4 == 0 else 1))
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul({"forest": (88, 74, 66), "desert": (104, 88, 72), "arctic": (64, 63, 66)}[co.v], (1.14 if face == "top" else 1.05 - .035 * j) * (.92 if j % 3 == 2 else 1) * (.82 if c.key in ("bill2", "bill3") else 1))
    if r == "hnose":                                                                    # the swollen window; the nostril a big comma low in front
        f = co.face(.6, z, x, y); g = mul(f, .97) if f is not None else T(2.7, .2)
        if not sf: return g
        return mul(ram[0], .55) if (j, a) in ((1, 2), (2, 1), (2, 2), (2, 3), (3, 2)) else mul(ram[0], .85) if (j, a) in ((1, 1), (1, 3), (3, 1), (3, 3)) else g
    if face == "bottom" and bone == "head" and z > 6: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH
        f = co.jaw(z, x, y)
        if f is not None: return mul(f, .97 if (i // 2 + j) % 2 else .92)
        return T(3.8 if y > -8 else 4.2, .25)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = (y - bot) / (top - bot)
    if sf and z > 9 and v < .12: return mul(ram[0], .8)                                # mouth line
    t = interp([(0, 4.2), (.2, 3.7), (.38, 3.0), (.6, 2.6), (.80, 2.2), (.95, 1.8)], v)
    f = co.face(v, z, x, y)
    if f is not None: return mul(f, .96 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.02)
    if sf and v > .2 and rnd(math.floor(z / 2.4), math.floor(y / 2.4), 5) > .80: t -= .7        # large scales
    return T(t)
