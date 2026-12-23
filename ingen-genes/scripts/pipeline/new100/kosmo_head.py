"""InGen Genes, head of the Kosmoceratops, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Measured on the skull with scale bar in Sampson et al. 2010 (PLoS ONE 5 e12292, fig. 5, CC BY): 1.5 m long, frill .8 m wide, horns .9 m from tip to tip; 1 half pixel = 2.2 cm.
The 15 horns: 1 low flat blade on the nose, 2 over the eyes that leave sideways and bend down at the tips, 2 on the cheeks, and on the rear edge of the frill 8 hooks
folded forward over it plus 1 at each corner that curls out and down (3 + 1 + 1 per side).
Small details: hump between the eyes, huge leaning nostrils, deep hooked beak, notch in the middle of the frill, small scallops along its sides, two small windows far back.
Guess: horn sheaths a little longer than the bone, cheeks, skin and colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # half pixels: x, y up, z towards the beak; origin = joint with the neck
#        z, top, bottom, half width of the upper head
UP = [(-5, 5.4, -4.0, 6.6), (1, 7.4, -6.4, 7.4), (7, 8.0, -7.6, 7.4), (12, 6.0, -8.6, 5.8), (18, 4.6, -9.2, 4.6), (24, 2.8, -9.6, 3.8), (28.5, .2, -10.0, 3.0)]
LO = [(-1, -6.6, -11.4, 4.8), (7, -8.0, -13.2, 5.0), (15, -9.0, -13.6, 4.0), (22, -9.8, -13.4, 3.0), (26, -10.2, -13.0, 2.4)]
JAW = (0, -2.6, .8)
FRILL = (0, 3.0, -1.0); LEAN = -64
EYE = {(1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "i", (2, 2): "p", (3, 2): "i", (2, 3): "s", (1, 3): "s", (3, 3): "s"}


def rod(key, a, b, w, h, role, inf=0.0, over=.8, **k):
    """a bar from a to b (x, y, z), on both sides; horns are chains of these"""
    a, b = np.array(a, float), np.array(b, float); f = (b - a) / np.linalg.norm(b - a); X = np.cross([0, 1, 0], f); X /= np.linalg.norm(X)
    return pair(key, (w, h, np.linalg.norm(b - a) + over), (a + b) / 2, euler(np.column_stack([X, np.cross(f, X), f])), role, inf, **k)


def horn(key, P, w, role, h=None):
    n = len(P) - 1; h = h or w
    return [c for i in range(n) for c in rod(f"{key}{i}", P[i], P[i + 1], w[i], h[i], role, .02 * (n - i), at=(i, n))]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("hump", (7, 3, 6), (0, 7.6, 7.6), (6, 0, 0), "hskin"),
        # deep beak: three narrowing plates, the point hangs down
        box("bill0", (5, 10, 6), (0, -5.2, 28.8), (22, 0, 0), "hbill"), box("bill1", (4, 9, 3), (0, -7.4, 32.0), (26, 0, 0), "hbill"), box("bill2", (3, 6, 3), (0, -10.8, 33.2), (12, 0, 0), "hbill"), box("bill3", (2, 3, 2), (0, -14.0, 33.0), (-6, 0, 0), "hbill"),
        # 1: the blade on the nose, long foot and flat top
        box("nh0", (4, 3, 10), (0, 5.4, 16.2), (9, 0, 0), "nhorn", at=(0, 3)), box("nh1", (3, 4, 7), (0, 8.0, 16.4), (4, 0, 0), "nhorn", at=(1, 3)), box("nh2", (2, 2, 6), (0, 10.6, 16.4), (0, 0, 0), "nhorn", at=(2, 3)),
        # 2: over the eyes, out and up, then down
        *pair("root", (5, 4, 6), (6.0, 7.2, 5.6), (0, 0, 26), "hrim"),
        *horn("pm_bh", [(6.4, 8.2, 5.6), (10.2, 11.8, 6.2), (14.6, 13.6, 7.0), (18.8, 12.4, 7.8), (21.6, 9.0, 8.2)], (4, 4, 3, 2), "horn", (4, 4, 3, 2)),
        *horn("pf_bh", [(6.4, 8.2, 5.6), (10.0, 11.2, 6.0), (14.0, 12.4, 6.6), (17.4, 11.0, 7.2), (19.2, 8.6, 7.4)], (4, 3, 2, 1), "horn", (4, 3, 2, 1)),
        *pair("brow", (2, 2, 7), (7.6, 6.2, 7.0), (4, 6, -18), "hrim"), *pair("eye", (2, 5, 5), (7.2, 2.6, 7.2), (0, 9, 0), "heye"),
        *pair("cheek", (2, 7, 10), (6.0, -6.4, 9.0), (-6, 9, 0), "hskin"), *pair("nos", (1, 4, 5), (3.7, -2.2, 23.8), (18, 9, 0), "hnose"),
        *pair("jugal", (3, 10, 6), (8.0, -4.8, 1.8), (-10, 0, 16), "hrim"),
        *pair("ej0", (3, 3, 4), (9.8, -9.6, 2.6), (-10, 0, 26), "epi", at=(0, 3)), *pair("ej1", (2, 3, 2), (11.0, -11.6, 2.9), (-10, 0, 34), "epi", at=(2, 3))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.72 * k, 1.3, 3.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.95, diag=0), box("jbill", (4, 4, 5), (0, -11.8 - j[1], 27.4 - j[0]), (-8, 0, 0), "hjbill"), box("jtip", (2, 3, 3), (0, -10.8 - j[1], 30.0 - j[0]), (-26, 0, 0), "hjbill"),
        box("tongue", (4, 1, 14), (0, -8.6 - j[1], 14 - j[0]), (4, 0, 0), "tongue")], K))
    F_ = [  # shield: a keel in the middle, sides that droop like a roof at the root and flatten towards the edge
        box("keel0", (9, 19, 4), (0, 8.6, -1.6), (-10, 0, 0), "frill"), box("keel1", (9, 16, 3), (0, 24.0, -1.8), (10, 0, 0), "frill"),
        *pair("side0", (14, 20, 3), (7.7, 10.6, -3.7), (-8, 28, 4), "frill"), *pair("side1", (13, 16, 3), (9.0, 25.4, -3.4), (10, 16, 2), "frill"), *pair("froot", (6, 9, 4), (7.6, 2.4, -3.6), (-10, 24, 0), "hrim"),
        *pair("arch", (14, 5, 4), (7.4, 33.2, -1.4), (14, 10, 13), "frim"), box("notch", (5, 4, 4), (0, 31.2, -.6), (14, 0, 0), "frim", -.04)]
    for i, (x, y, s) in enumerate(((12.9, 5.6, 2), (13.8, 10.0, 2), (14.2, 14.4, 3), (14.4, 19.0, 3), (14.9, 23.6, 4), (15.3, 28.4, 4))):
        F_ += pair(f"es{i}", (s, s, 2), (x, y, -7.4 + .13 * y), (0, 24, 45), "epi", at=(1, 3))
    # 8 hooks: rise from the edge, fold over and hang down in front of the shield
    for n, (x, y, dx, L) in enumerate(((2.8, 32.2, -.2, .92), (6.6, 33.2, .3, 1.0), (10.4, 34.2, .7, 1.06), (14.0, 35.0, 1.6, 1.06))):
        for sex, f in (("pm_", 1.0), ("pf_", .82)):
            l = L * f; F_ += horn(f"{sex}k{n}_", [(x, y, -1), (x + dx * .3, y + 2.4 * l, 2.8 * l), (x + dx * .7, y - .4 * l, 6.8 * l), (x + dx, y - 5.4 * l, 7.8 * l), (x + dx, y - 9.4 * l, 6.8 * l)], (4, 3, 3, 2) if f == 1 else (3, 3, 2, 1), "hook", (3, 3, 2, 1) if f == 1 else (3, 2, 2, 1))
    for sex, l in (("pm_", 1.0), ("pf_", .82)):
        F_ += horn(f"{sex}c", [(14.6, 33.4, -2.4), (18.4 * l + 14.6 * (1 - l), 35.0, -1.6), (21.8 * l + 14.6 * (1 - l), 33.0, 0), (23.0 * l + 14.6 * (1 - l), 28.8, 1.6), (22.2 * l + 14.6 * (1 - l), 25.4, 2.6)], (4, 3, 3, 2) if l == 1 else (3, 3, 2, 1), "hook", (4, 3, 2, 1) if l == 1 else (3, 2, 2, 1))
    m.add("frill", "head", FRILL, (LEAN, 0, 0), fine(F_, K))


def shield(co, x, y):
    """front of the frill as one picture; x sideways, y up from its root, in half pixels"""
    A, B, C = co.FR[(co.v, int(co.male))]; ax = abs(x); n = vnoise(x, y, 0, 5, 3) - .5
    if y < 3.5 + n * 2: return None
    d = math.hypot((ax - 7.2) / 4.6, (y - 26.5) / 4.2)                               # the small windows, far back under the hooks
    if co.v == "forest":
        if d < 1: return mix(B, A, .25) if d > .62 else C
        if ax < 1.4: return mix(A, C, .35)
        return B if d < 1.35 else mix(A, C, .55) if math.floor(math.degrees(math.atan2(ax, y + 6)) / 6.5) % 2 and y < 22 and ax > 2 else A
    if co.v == "desert":
        net = vnoise(x * 1.5, y, 0, 3.6, 11); return C if net < .43 or d < .8 and net < .62 else A if net < .60 else B
    r = math.hypot(ax / 16.5, (y - 1) / 33)
    if d < .9: return C
    return B if .52 < r < .64 or .86 < r < .95 else A


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; HR, HT = co.HORN[co.v if co.male else co.v + "f"]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    A, B, C = co.FR[(co.v, int(co.male))]
    if r == "tongue": return TONGUE
    if r in ("horn", "hook", "epi", "nhorn"):                                        # pale horn, dark point, growth rings; the foot takes the colour of the skin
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
        return mul((96, 84, 70) if co.v != "arctic" else (74, 74, 80), (1.14 if face == "top" else 1.05 - .035 * j) * (.92 if j % 3 == 2 else 1) * (.82 if c.key in ("bill2", "bill3") else 1))
    if r == "hnose":
        if sf and (j, a) in ((1, 1), (1, 2), (2, 1), (2, 2)): return mul(ram[0], .62)
        return T(2.6, .2)
    if face == "bottom" and bone == "head" and z > 6: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH
        return T(4.4 if y > -11.4 else 5.2, .25)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = (y - bot) / (top - bot)
    if sf and z > 14 and v < .10: return mul(ram[0], .8)                                # mouth line
    t = interp([(0, 5.0), (.2, 4.4), (.38, 3.4), (.6, 2.8), (.80, 2.2), (.95, 1.7)], v)
    f = co.face(v, z, x, y)
    if f is not None: return mul(f, .96 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.02)
    if sf and v > .2 and rnd(math.floor(z / 2.4), math.floor(y / 2.4), 5) > .80: t -= .7        # large scales
    return T(t)
