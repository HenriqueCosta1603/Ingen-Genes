"""InGen Genes, head of the Einiosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 2.5 cm.
Fact (Sampson 1995; Wilson and Scannella 2021, holotype MOR 456): skull 1.56 m with the spikes, 0.67 m without the frill; horn of the nose long at its foot (24 cm), flat from side to side, 27 cm of bone,
in some grown animals bent so far forward that it hangs over the beak, in others short and upright; low rounded lumps over the eyes instead of horns; one pair of long straight spikes on the upper edge of the frill
(third pair of the edge), the first pair hardly there, small scallops down to the cheek; two windows in the frill.
Guess: that the bent horn is the male's and the upright one the female's, the horn sheaths a little longer than the bone, skin and colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # half pixels: x, y up, z towards the beak; origin = joint with the neck
#        z, top, bottom, half width of the upper head
UP = [(-5, 6.0, -3.2, 5.8), (1, 11.6, -4.6, 7.0), (7, 12.6, -4.0, 6.7), (13, 11.0, -3.2, 5.0), (20, 10.8, -2.8, 4.2), (27, 9.4, -3.2, 3.8), (32, 6.0, -3.8, 3.1)]
LO = [(2, -3.6, -7.8, 4.6), (10, -3.6, -9.2, 4.5), (18, -3.2, -10.2, 3.6), (26, -3.6, -9.8, 2.8), (30, -4.4, -9.0, 2.2)]
JAW = (0, -1.9, 1.6)
FRILL = (0, 6.4, 1.8); LEAN = -58
EYE = {(1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "i", (2, 2): "p", (3, 2): "i", (2, 3): "s", (1, 3): "s", (3, 3): "s"}


def rod(key, a, b, w, h, role, inf=0.0, over=.8, **k):
    """a bar from a to b (x, y, z), on both sides; horns are chains of these"""
    a, b = np.array(a, float), np.array(b, float); f = (b - a) / np.linalg.norm(b - a); X = np.cross([0, 1, 0], f); X /= np.linalg.norm(X)
    return pair(key, (w, h, np.linalg.norm(b - a) + over), (a + b) / 2, euler(np.column_stack([X, np.cross(f, X), f])), role, inf, **k)


def horn(key, P, w, role, h=None):
    n = len(P) - 1; h = h or w
    return [c for i in range(n) for c in rod(f"{key}{i}", P[i], P[i + 1], w[i], h[i], role, .02 * (n - i), at=(i, n))]


def add(m, parent, at, pitch):
    nose = lambda sex, P, w, d: [c for i in range(len(P) - 1) for c in bar(f"{sex}nh{i}", P[i], P[i + 1], w[i], d[i], (i, len(P) - 1))]                  # noqa: E731
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        # deep beak: three narrowing plates, the point hangs down
        box("bill0", (5, 10, 5), (0, .9, 32.2), (14, 0, 0), "hbill"), box("bill1", (4, 10, 3), (0, -1.6, 33.8), (10, 0, 0), "hbill", .05), box("bill2", (3, 5, 3), (0, -5.2, 33.2), (-6, 0, 0), "hbill"), box("bill3", (2, 2, 2), (0, -7.6, 32.6), (-14, 0, 0), "hbill"),
        # the horn of the nose: long at its foot; in the male it rises and folds over forward like a can opener, in the female it stays short and upright
        *nose("pm_", [(9.0, 21.6), (15.4, 21.0), (19.6, 23.2), (21.4, 27.0), (20.6, 31.2), (17.4, 34.8), (12.6, 36.8), (8.0, 37.0)], (4, 4, 4, 3, 3, 2, 1), (11, 9, 7, 6, 5, 4, 2)),
        *nose("pf_", [(9.4, 21.4), (14.6, 20.8), (18.6, 20.8), (21.4, 21.6)], (4, 3, 2), (10, 6, 3)),
        *pair("bhorn", (3, 2, 7), (5.6, 12.4, 8.8), (-5, 6, -20), "bhorn", at=(0, 2)), *pair("bhtip", (3, 2, 4), (5.3, 13.6, 8.8), (-5, 6, -20), "bhorn", at=(0, 2)),
        *pair("brow", (2, 2, 8), (6.6, 11.0, 9.0), (-4, 8, -14), "hrim"), *pair("eye", (2, 5, 5), (6.1, 8.0, 9.8), (0, 10, 0), "heye"),
        *pair("cheek", (2, 7, 9), (5.6, -1.4, 10.4), (-6, 10, 0), "hskin"), *pair("nos", (1, 6, 7), (3.75, 4.4, 25.0), (8, 6, 0), "hnose"),
        *pair("jugal", (3, 11, 6), (7.0, -1.0, 3.2), (-8, 0, 14), "hrim"), *pair("ej0", (2, 3, 3), (8.6, -6.4, 3.8), (-8, 0, 24), "epi", at=(0, 3))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.17 * k, 4.0, 4.9), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 10 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.95, diag=0), box("jbill", (4, 4, 5), (0, -7.4 - j[1], 30.2 - j[0]), (-10, 0, 0), "hjbill"), box("jtip", (2, 3, 2), (0, -6.4 - j[1], 32.0 - j[0]), (-26, 0, 0), "hjbill"),
        box("tongue", (4, 1, 14), (0, -3.4 - j[1], 15 - j[0]), (0, 0, 0), "tongue")], K))
    F_ = [  # saddle: a keel in the middle, sides that droop backwards like a roof; bony frame round two windows of skin
        box("keel0", (8, 15, 4), (0, 6.6, -1.0), (-4, 0, 0), "frill"), box("keel1", (7, 13, 3), (0, 19.4, -1.6), (5, 0, 0), "frill"),
        *pair("side0", (13, 16, 3), (7.8, 8.6, -4.6), (-14, 36, 4), "frill"), *pair("side1", (13, 14, 3), (8.0, 20.0, -4.4), (4, 30, 6), "frill"), *pair("froot", (6, 9, 4), (7.0, 2.0, -4.0), (-14, 32, 0), "hrim"),
        *pair("arch", (10, 4, 4), (5.4, 26.2, -2.4), (10, 18, -4), "frim"), *pair("corner", (6, 6, 3), (11.8, 23.8, -6.0), (6, 34, -40), "frim", -.05)]
    for i, (x, y, z, s, a) in enumerate(((12.9, 4.4, -10.0, 3, 0), (14.0, 8.6, -9.6, 3, 0), (14.6, 13.0, -9.0, 3, 0), (14.8, 17.4, -8.6, 3, 6), (14.0, 21.6, -8.0, 3, 24))):
        F_ += pair(f"es{i}", (s, s, 2), (x, y, z), (0, 34, 45 + a), "epi", .02 * i, at=(1, 3))
    F_ += pair("e2", (3, 2, 2), (4.0, 28.4, -2.0), (10, 14, -6), "epi", at=(1, 3))
    for sex, l in (("pm_", 1.0), ("pf_", .74)):                                              # the third pair: long, straight, a little apart
        P = [(9.6, 25.6, -4.4), (10.4, 25.6 + 7 * l, -4.4), (11.1, 25.6 + 13.5 * l, -4.8), (11.6, 25.6 + 19 * l, -5.6), (11.9, 25.6 + 23.5 * l, -6.8)]
        F_ += horn(f"{sex}p3_", P, (5, 4, 3, 2) if l == 1 else (4, 3, 3, 2), "hook", (5, 4, 3, 2) if l == 1 else (4, 3, 3, 2))
    m.add("frill", "head", FRILL, (LEAN, 0, 0), fine(F_, K))


def bar(key, a, b, w, d, at):
    """piece of the nose horn from (y, z) to (y, z): w wide, d long"""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); return [box(key, (w, L + 1, d), (0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (t, 0, 0), "nhorn", .02 * (at[1] - at[0]), at=at)]


def shield(co, x, y):
    """front of the frill as one picture; x sideways, y up from its root, in half pixels"""
    A, B, C = co.FR[(co.v, int(co.male))]; ax = abs(x); n = vnoise(x, y, 0, 5, 3) - .5
    if y < 2.5 + n * 2: return None
    d = math.hypot((ax - 8.0) / 4.6, (y - 15.0) / 6.2)                               # the windows
    if co.v == "forest":                                                              # the ribbed blue cheeks of the mandrill round a red ridge
        if ax < 2.4 - .03 * y: return B
        if d < 1.25: return mix(A, C, .75) if math.floor((ax * .9 + y * .35) / 1.9) % 2 else A
        return mix(co.ramp[3], (196, 164, 84), .35 + .4 * n) if d > 1.5 else C
    if co.v == "desert":                                                              # pale windows in a rust field, black rim
        return C if y > 24 + n or ax > 13 else B if d < .92 else C if d < 1.15 else A
    if d < 1.1: return C if d > .9 else B if math.floor(x / 2.2) % 2 == 0 and math.floor(y / 2.6) % 2 == 0 else A      # rows of white squares
    return C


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
        return mul({"forest": (88, 74, 66), "desert": (112, 94, 66), "arctic": (64, 63, 66)}[co.v], (1.14 if face == "top" else 1.05 - .035 * j) * (.92 if j % 3 == 2 else 1) * (.82 if c.key in ("bill2", "bill3") else 1))
    if r == "hnose":
        if sf and 1 <= j <= 4 and 1 <= a <= 4 and (j, a) not in ((1, 1), (4, 4), (1, 4)): return mul(ram[0], .6)
        f = co.face(.6, z, x, y); return mul(f, .95) if f is not None else T(2.6, .2)
    if face == "bottom" and bone == "head" and z > 6: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH
        f = co.jaw(z, x, y)
        if f is not None: return mul(f, .97 if (i // 2 + j) % 2 else .92)
        return T(4.2 if y > -7.4 else 5.2, .25)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = (y - bot) / (top - bot)
    if sf and z > 14 and v < .10: return mul(ram[0], .8)                                # mouth line
    t = interp([(0, 4.6), (.2, 3.8), (.38, 3.0), (.6, 2.6), (.80, 2.2), (.95, 1.8)], v)
    f = co.face(v, z, x, y)
    if f is not None: return mul(f, .96 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.02)
    if sf and v > .2 and rnd(math.floor(z / 2.4), math.floor(y / 2.4), 5) > .80: t -= .7        # large scales
    return T(t)
