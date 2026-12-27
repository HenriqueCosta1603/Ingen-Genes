"""InGen Genes, head of the Regaliceratops, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 2.5 cm.
Measured on photographs of the type skull (TMP 2005.055.0001, "Hellboy") from both sides and on the drawing behind it in the Royal Tyrrell Museum, laid level, 1.5 m from the beak to the edge of the crown.
Fact: a tall blunt horn on the nose, taller than the two little ones that curl forward over the eyes; high narrow eye sockets; a deep hollow nose; a spike on each cheek; a short frill, nearly half a circle, with two
small windows, a ridge down the middle and a crown of broad five-sided plates: one on the middle line that leans forward, big ones beside it, smaller three-sided ones down to the cheek (Brown and Henderson 2015).
Guess: horn sheaths a little longer than the bone, smaller plates in the female, skin and colours."""
from kit67 import *
from skin import *
from niger_head import tube
from nasuto_head import horn
K = 2                                                              # half pixels: x, y up, z towards the beak; origin = joint with the neck
#        z, top, bottom, half width of the upper head
UP = [(-4, 5.4, -6.0, 6.2), (2, 7.2, -9.0, 7.4), (8, 7.4, -10.4, 7.0), (13, 6.4, -11.2, 5.6), (17, 3.8, -11.5, 5.0), (25, 6.0, -10.8, 4.4), (30, 1.8, -10.0, 3.4), (33.6, -2.2, -9.4, 2.6)]
LO = [(2, -9.0, -14.6, 5.2), (10, -10.4, -16.2, 5.0), (19, -11.4, -16.2, 4.0), (26, -10.8, -14.8, 3.1), (30, -10.2, -13.6, 2.4)]
JAW = (0, -4.4, 1.0)
FRILL = (0, 2.4, -.6); LEAN = -52
EYE = {(1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "i", (2, 2): "p", (3, 2): "i", (2, 3): "s", (1, 3): "s", (3, 3): "s"}
HORNS = {"pm_": ([(4.9, 7.4, 9.0), (5.5, 10.4, 10.0), (6.0, 12.6, 12.0), (6.3, 14.0, 14.6)], (4, 3, 2)), "pf_": ([(4.9, 7.4, 9.0), (5.3, 9.8, 9.8), (5.6, 11.6, 11.6)], (4, 3))}
NOSE = {"pm_": ([(0, 4.6, 24.6), (0, 9.4, 25.2), (0, 13.4, 26.2), (0, 16.8, 27.6)], (5, 4, 3)), "pf_": ([(0, 4.6, 24.6), (0, 8.4, 25.0), (0, 11.6, 25.8), (0, 14.0, 26.8)], (5, 4, 2))}
# plates of the crown, in the frame of the frill: angle from the middle line, distance of the foot, width, height in male and female
MID = (0, 3.4)                                                     # middle of the half circle
PLATES = ((23, 16.4, 6, 8, 6), (45, 16.9, 7, 8, 6), (67, 17.0, 6, 7, 6), (87, 16.4, 5, 5, 4), (105, 15.6, 4, 4, 3), (121, 14.6, 4, 3, 3))
BACK = lambda r: -1.4 - .012 * r * r                               # the crown is a shallow bowl, open to the front


def ray(a, r, z=0.0):
    t = math.radians(a); return (math.sin(t) * r, MID[1] + math.cos(t) * r, z)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        # deep narrow beak, the point hangs down
        box("bill0", (4, 9, 5), (0, -5.2, 33.6), (14, 0, 0), "hbill"), box("bill1", (3, 8, 3), (0, -7.4, 35.6), (6, 0, 0), "hbill", .05), box("bill2", (3, 4, 2), (0, -11.8, 35.4), (-6, 0, 0), "hbill"), box("bill3", (2, 2, 2), (0, -13.8, 34.8), (-14, 0, 0), "hbill"),
        # the horn of the nose on its broad foot
        box("nfoot", (6, 4, 8), (0, 4.6, 23.6), (-8, 0, 0), "hrim"),
        *[c for sex, (P, w) in NOSE.items() for c in horn(f"{sex}nh", P, w, "horn", [v + 1 for v in w]) if c.key.endswith("_l")],
        box("fore", (9, 3, 6), (0, 7.2, 5.0), (8, 0, 0), "hskin"),
        *pair("root", (5, 4, 5), (5.0, 6.8, 9.0), (-6, 16, -8), "hrim"), *[c for sex, (P, w) in HORNS.items() for c in horn(f"{sex}bh", P, w, "horn")],
        *pair("eye", (2, 5, 5), (6.45, 2.4, 9.8), (0, 10, 0), "heye"), *pair("brow", (2, 2, 7), (6.7, 5.4, 9.8), (-4, 9, -12), "hrim"),
        *pair("ridge", (2, 3, 9), (7.4, 4.6, 2.6), (14, -6, -10), "hrim"),                                         # from the horn down to the edge of the frill
        *pair("cheek", (2, 8, 11), (6.2, -6.8, 10.6), (-2, 9, 0), "hskin"), *pair("cheek2", (3, 6, 8), (4.4, -9.6, 17.4), (-2, 6, 0), "hskin"), *pair("nos", (1, 10, 9), (4.35, -3.4, 25.4), (-14, 7, 0), "hnose"),
        *pair("jugal", (3, 13, 6), (7.8, -5.0, 4.0), (-6, 0, 12), "hrim"), *pair("ej0", (4, 4, 5), (9.6, -11.8, 4.6), (-6, 0, 24), "epi", at=(0, 3)), *pair("ej1", (3, 4, 3), (11.0, -14.6, 4.9), (-6, 0, 30), "epi", at=(1, 3)), *pair("ej2", (2, 3, 2), (12.3, -16.9, 5.1), (-6, 0, 34), "epi", at=(2, 3))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.34 * k, 1.2, 4.9), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 10 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.95, diag=0), box("jbill", (4, 4, 5), (0, -12.0 - j[1], 31.0 - j[0]), (-12, 0, 0), "hjbill"), box("jtip", (2, 3, 2), (0, -10.6 - j[1], 33.2 - j[0]), (-26, 0, 0), "hjbill"),
        box("tongue", (4, 1, 16), (0, -10.4 - j[1], 16 - j[0]), (0, 0, 0), "tongue")], K))
    F_ = [box("keel0", (7, 11, 4), (0, 5.0, -.6), (-4, 0, 0), "frill"), box("keel1", (6, 10, 3), (0, 14.6, -2.0), (-12, 0, 0), "frill"), *pair("froot", (7, 9, 4), (7.0, 1.0, -2.0), (-8, 24, 0), "hrim")]
    for i, (a, w, r0, r1, d) in enumerate(((27, 9, 2, 17.4, 0), (52, 9, 3, 17.6, -.35), (77, 9, 3, 17.4, -.1), (100, 9, 3, 16.6, -.45), (120, 8, 5, 15.2, -.2))):      # five blades of a fan on each side
        r = (r0 + r1) / 2; x, y, _ = ray(a, r); tilt = math.degrees(math.atan2(BACK(r0) - BACK(r1), r1 - r0))
        F_ += pair(f"fan{i}", (w, r1 - r0, 3), (x, y, BACK(r) + d), M_euler(a, -tilt), "frill")
    for i, (a, r, w, hm, hf) in enumerate(PLATES):
        for sex, h in (("pm_", hm), ("pf_", hf)):
            lean = -14 + 4 * (i % 2)
            for q, (ww, hh, off, th) in enumerate(((w, h * .55, h * .27, 2), (w - 2, h * .32, h * .66, 2), (max(1, w - 4), h * .28, h * .92, 1))):
                x, y, _ = ray(a, r + off); F_ += pair(f"{sex}ep{i}_{q}", (ww, hh, th), (x, y, BACK(r) - .1 - off * .18), M_euler(a, lean), "epi", .04 - .03 * q, at=(q, 3))
    F_ += [box("mid0", (5, 4, 3), (0, 20.6, -4.0), (18, 0, 0), "epi", .05, at=(0, 3)), box("mid1", (4, 3, 2), (0, 23.4, -2.8), (26, 0, 0), "epi", .03, at=(1, 3)), box("mid2", (2, 2, 2), (0, 25.2, -1.8), (32, 0, 0), "epi", at=(2, 3))]      # the one in the middle leans forward
    m.add("frill", "head", FRILL, (LEAN, 0, 0), fine(F_, K))


def M_euler(a, tilt):
    """a blade that points along the ray: turned in the plane of the frill, then leaned back about its own foot"""
    return euler_zx(-a, tilt)


def euler_zx(z, x):
    import numpy as np
    cz, sz, cx, sx = math.cos(math.radians(z)), math.sin(math.radians(z)), math.cos(math.radians(x)), math.sin(math.radians(x))
    R = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    return euler(R)


def shield(co, x, y):
    """front of the crown as one picture; x sideways, y up from its root, in half pixels"""
    A, B, C = co.FR[(co.v, int(co.male))]; m = co.male; n = vnoise(x, y, 0, 5, 3) - .5; dx, dy = abs(x), y - MID[1]
    if y < 1.0 + n * 2: return None
    r = math.hypot(dx, dy); a = math.degrees(math.atan2(dx, dy)); d = math.hypot((dx - 6.2) / 2.6, (y - 11.2) / 3.0)                      # windows
    pale = (238, 230, 212) if m else (216, 206, 188)
    if co.v == "forest":                                                              # monarch butterfly: orange fields between black veins, black edge with two rows of white dots
        if r > 13.6 + .6 * n:
            q = (a + (4 if r > 15.6 else 0)) % 9; return pale if abs(q - 4.5) < 1.7 and (14.2 < r < 15.2 or 16.0 < r < 17.0) else C
        if dx < .9 or d < 1.1 and d > .72: return C
        if d <= .72: return mix(A, B, .7)
        v = min(abs(a - q) for q in (14, 33, 52, 71, 90, 110, 130)); return C if v * r < 38 and r > 3 else mix(A, B, .5 * max(0, 1 - r / 13))
    if co.v == "desert":                                                              # crest of the royal flycatcher: vermilion, small black dots, a violet blue edge
        if r > 14.8 + .8 * n: return B
        if r > 13.6: return C
        if d < .8: return mix(A, C, .55)
        i = math.floor(r / 3.4); q = (a + (i % 2) * 11) % 22; return C if abs(q - 11) * r < 60 and abs(r % 3.4 - 1.7) < .75 and r > 5 else A
    e = 14.2 + .5 * n; g = 38 + 3 * n                                                  # red-breasted goose: chestnut red fields framed in white on black
    if r > e + 1.2 or dx < 1.0 or abs(a - g) * r < 55 or a > 118: return C
    if r > e or dx < 2.0 or abs(a - g) * r < 118 or a > 112 or .8 < d < 1.25: return B
    return C if d <= .8 else A


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; HR, HT = co.HORN[co.v if co.male else co.v + "f"]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    A, B, C = co.FR[(co.v, int(co.male))]
    if r == "tongue": return TONGUE
    if r in ("horn", "epi"):                                                          # pale horn, dark point, growth rings; the foot takes the colour of the skin
        k, n = c.at; t = (k + (nz if r == "horn" else 1 - ny)) / n
        col = interp([(0, 0), (.14, .35), (.34, 1), (.62, .92), (.86, .35), (1, .1)], t) if r == "horn" else interp([(0, .15), (.25, .8), (.6, 1), (.85, .8), (1, .45)], t)
        ring = (i if face in ("east", "west") else j) if r == "horn" else j
        col = mix(HT, HR, col)
        if r == "epi" and bone == "frill" and co.male and face not in ("back", "bottom"): col = mix(col, co.CROWN[co.v], .55 if t < .45 else .22)          # the skin of the crown runs up into the plates
        return mul(col, (.90 if ring % 3 == 0 else 1.02) * (.84 if face == "bottom" else 1.05 if face == "top" else 1))
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .5), "s": mul(eye, .76)}.get(e, ram[1])
    if r == "hlid": return T(1.8, .15)
    if r == "frill":
        if face == "back" or face == "bottom": return mul(T(2.4 if (math.floor(q[0] * K / 4) + math.floor(-q[1] * K / 5)) % 2 else 2.0, .3), .95)
        if face == "top" or sf and not c.key.startswith("keel"): return mul(mix(C, ram[1], .35), .92 if (i // 2 + j // 2) % 2 else 1.05)
        s = shield(co, q[0] * K, -q[1] * K); return mul(s, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03) if s else T(2.0)
    if r == "hrim": return mul(mix(ram[1], A, .22 if co.male else .1), (1.06 if j == 0 else .96) * (.93 if (i + j) % 4 == 0 else 1))
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul({"forest": (76, 68, 62), "desert": (112, 98, 80), "arctic": (214, 140, 120) if co.male else (178, 140, 126)}[co.v], (1.14 if face == "top" else 1.05 - .035 * j) * (.92 if j % 3 == 2 else 1) * (.82 if c.key in ("bill2", "bill3") else 1))
    if r == "hnose":                                                                  # the hollow side of the nose; the nostril a big comma low in front
        f = co.face(.6, z, x, y); g = mul(f, .97) if f is not None else T(2.7, .2)
        if not sf: return g
        return mul(ram[0], .6) if (j, a) in ((5, 1), (5, 2), (6, 1), (6, 2), (6, 3), (7, 2), (7, 3), (4, 1)) else mul(g, .82) if (j, a) in ((4, 2), (5, 3), (4, 0), (5, 0), (6, 0)) else mul(g, 1.06) if j == 0 else g
    if face == "bottom" and bone == "head" and z > 8: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH
        f = co.jaw(z, x, y)
        if f is not None: return mul(f, .97 if (i // 2 + j) % 2 else .92)
        return T(4.2 if y > -14 else 5.2, .25)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = (y - bot) / (top - bot)
    if sf and z > 18 and v < .10 and c.key[:6] != "cheek2": return mul(ram[0], .8)                              # mouth line
    t = interp([(0, 4.6), (.2, 3.8), (.38, 3.0), (.6, 2.6), (.80, 2.2), (.95, 1.8)], v)
    f = co.face(v, z, x, y)
    if f is not None: return mul(f, .96 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.02)
    if sf and v > .2 and rnd(math.floor(z / 2.4), math.floor(y / 2.4), 5) > .80: t -= .7        # large scales
    return T(t)
