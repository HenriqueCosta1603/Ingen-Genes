"""InGen Genes, head of the Herrerasaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py). 1 half pixel = 1.34 cm, skull 0.56 m.
Measured on the drawing of the skull in Sereno & Novas 1993 (PVSJ 407), from the side and from above: long, low and like a box, no crest; a large round eye; very long teeth in the middle of the upper jaw.
Fact: the front half of the lower jaw slides on the rear half (about 15 degrees), so that the jaw bends round what it holds: here the bone "dent". Three healed holes in the skull, on the roof and on the inner side of
the lower jaw, likely bites of its own kind (Sereno & Novas 1993): scars(). Guess: lips over the roots of the teeth, the rough skin on the brow."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-4, 4.8, -7.4, 4.5), (1, 6.0, -7.2, 5.4), (6, 6.4, -6.4, 5.4), (11.5, 6.2, -5.6, 4.9), (17, 4.7, -5.1, 4.1), (23, 3.9, -4.9, 3.4), (30, 3.4, -4.8, 3.0), (37, 2.7, -4.6, 2.7)]
REAR = [(-3, -6.6, -10.2, 4.3), (4, -5.8, -11.6, 4.6), (10, -5.5, -11.0, 4.3), (17, -5.2, -10.0, 3.6)]
FRONT = [(15, -5.2, -9.9, 3.0), (25, -5.0, -9.1, 2.6), (36, -4.8, -8.3, 2.1)]
JK = dict(wt=.9, wb=.68, hs=.95, diag=0)
JAW = (0, -3.6, -.9)                                               # hinge, in model pixels
DENT = (0, -4.1, 8.2)                                              # the sliding joint in the middle of the lower jaw
EZ, EY = 11.0, 1.7                                                 # eye
LIP = lambda z: interp([(8, -6.0), (14, -5.3), (24, -4.9), (31, -5.0), (40, -4.5)], z)
HW = lambda S, z: interp([(s[0], s[3]) for s in S], z)
TEETH = [(z, n, HW(UP, z) + .2) for z, n in ((13.6, 1), (15.8, 2), (18.0, 2), (20.2, 2), (22.4, 3), (24.8, 3), (27.6, 5), (30.6, 4), (33.0, 3), (35.2, 3), (37.2, 2))]
LTEETH = [(z, n, HW(FRONT, z) - .15) for z, n in ((18, 2), (20.8, 2), (23.6, 2), (26.4, 3), (29.2, 2), (32, 3), (34.8, 3))]


def apart(cubes, o=0):
    """neighbouring pieces of a tube on slightly different planes, or they flicker"""
    for i, c in enumerate(cubes): c.inflate += .034 * (i * 5 % 13) + o
    return cubes


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", wt=.74, hs=.72),
        *arc("tip", -1.6, 40.2, 5, 2.6, "hsnout", 4), box("tiptop", (4, 3, 4), (0, .9, 37.6), (34, 0, 0), "hsnout"),
        box("nuchal", (8, 3, 4), (0, 4.0, -3.4), (-20, 0, 0), "hskin"), box("occ", (8, 10, 5), (0, -1.6, -4.4), (-10, 0, 0), "hskin"),
        *pair("lac", (2, 2, 7), (4.2, 5.4, 14.4), (14, 9, -10), "hbrow"), *pair("post", (2, 2, 6), (4.9, 6.0, 7.6), (-6, -3, -12), "hbrow"),           # low rough rim over the eye
        *pair("eye", (2, 5, 5), (4.55, EY, EZ), (0, 9, 0), "heye"),
        *pair("jugal", (2, 3, 13), (4.45, -4.8, 7.2), (4, 8, 0), "hskin"), *pair("masset", (3, 8, 6), (4.6, -4.6, .2), (8, 2, 0), "hskin"),
        *pair("maxr", (1, 3, 14), (3.6, -3.9, 20.8), (0, 5.2, 0), "hskin"), *pair("maxf", (1, 3, 10), (2.95, -3.7, 32.4), (-1.5, 2.4, 0), "hskin"),
        *pair("nos", (1, 3, 5), (2.5, 1.2, 36.4), (16, 4, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2 if n > 3 else 1), (x - .5, LIP(z) + .4 - n / 2, z), (-14, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 2, 1), (1.0, -5.2, 39.6), (-8, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.95 * k, EY / 2, EZ / 2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K); d = (DENT[2] * K, DENT[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*apart(tube("hj", REAR, "hjaw", j, **JK))], K))
    m.add("dent", "jaw", tuple(a - b for a, b in zip(DENT, JAW)), (0, 0, 0), fine([
        *apart(tube("hf", FRONT, "hjaw", d, **JK), .021), *apart(arc("chin", -6.4 - d[1], 38.6 - d[0], 3, 2.3, "hjaw", 3)),
        box("tongue", (3, 1, 17), (0, -4.7 - d[1], 22 - d[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 1), (x - .7, -5.1 + n / 2 - .3 + .02 * (z - 15) - d[1], z - d[0]), (10, 4, 0), "tooth", -.1)]], K))


# healed bites: rank from which it shows, side (1 its left, -1 its right), from (z, y) to (z, y), half breadth; the first holes sit where they sit on the fossils
MARKS = [(1, 1, (16, 3.6), (25, -3.4), .7), (1, 1, (20, 3.4), (28.5, -2.8), .6), (2, -1, (15, 3.8), (24, -4.0), .75), (2, -1, (2, 4.4), (8, -4.0), .7), (2, 1, (20, -6.0), (31, -7.6), .6),
         (3, 1, (1, 4.6), (7, -3.6), .8), (3, -1, (25, 2.6), (33, -2.6), .7), (3, -1, (12, -7.0), (24, -8.0), .7)]
PITS = [(1, 1, 3.0, 3.6), (1, 1, 21.0, -7.2), (1, -1, 24.0, -7.2), (2, -1, 28.5, 1.0), (2, 1, 31.0, .6), (3, 1, 9.0, -8.6), (3, -1, 4.0, -8.8)]
OFF = dict(jaw=JAW, dent=DENT)


def scars(co, bone, c, face, i, j, rw, rh):
    if c.role not in ("hskin", "hsnout", "hjaw") or face not in ("east", "west"): return None
    _n, q, _w, _nr = co.place(bone, c, face, i, j, rw, rh); p = OFF.get(bone, (0, 0, 0))
    side = 1 if q[0] > 0 else -1; y, z = (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; col = None
    for rank, sd, zz, yy in PITS:
        if rank <= co.scar and sd == side and (z - zz) ** 2 + (y - yy) ** 2 < 1.6: col = (112, 72, 66)
    for rank, sd, (z0, y0), (z1, y1), r in MARKS:
        if rank > co.scar or sd != side or (bone != "head") != (y0 < -5): continue
        dz, dy = z1 - z0, y1 - y0; L = math.hypot(dz, dy); u = ((z - z0) * dz + (y - y0) * dy) / L; b = ((z - z0) * dy - (y - y0) * dz) / L + .8 * math.sin(u * .35)   # a little bent
        if 0 <= u <= L and abs(b) < r * (1 - .55 * abs(2 * u / L - 1)) + .12: col = (218, 180, 164) if b < .15 else (164, 114, 102)
    return col


EYE = {**{(a, j): "i" for a in range(5) for j in range(1, 4)}, **{(a, j): "s" for a in (1, 2, 3) for j in (0, 4)}, (2, 1): "p", (2, 2): "p", (2, 3): "p", (3, 2): "p", (3, 1): "g"}      # large and round


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = OFF.get(bone, (0, 0, 0)); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; low = bone in OFF
    T = lambda t, amp=.5: co.tone(t, c, face, i, j, x * 1.2, y * 1.2, z * 1.2, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in REAR + FRONT[1:]], z); v = max(0, min(1, (y - bot) / (top - bot)))
    if r == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
    if r == "tooth":
        t = ny if c.key.startswith("lt") else 1 - ny                                                 # 0 at the gum
        return ((198, 178, 138), (228, 216, 188), (247, 241, 225))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return ram[0]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[0], "s": mul(eye, .72)}.get(e, ram[0] if j == 0 else co.face(ram[1], "head", x, y, z, v))
    if r == "hlid": return T(1.4, .15)
    if r == "hbrow":
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); return mul(mix(ram[1], co.ridge, .55 if m else .35), (.80 if k < .24 else 1.14 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and j == 1 and 1 <= a <= 3 else co.face(T(2.6, .2), "head", x, y, z, v)
    if face == "bottom" and bone == "head" and z > 10 and nr[1] < 0: return MOUTH
    if low:
        if face == "top": return MOUTH if x < 2.4 else GUM
        if sf and abs(z - 16.0 - .35 * (y + 7)) < .5: return mul(co.face(ram[2], "jaw", x, y, z, v), .8)      # fold of skin over the sliding joint
        if sf and j == 0 and z > 10: return mul(co.face(ram[4], "jaw", x, y, z, v), .8)
        return co.face(T(4.4 if y > -9.4 else 5.4, .35), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.7), (.38, 4.0), (.55, 3.3), (.72, 2.7), (.88, 2.1), (1, 1.7)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        if 17 < z < 26:                                                                              # the opening before the eye: a hollow in the skin
            u = (z - 17) / 9; lo, hi = -3.0 + 1.0 * u, 2.6 - 1.4 * u
            if lo < y < hi: t = 2.0 if u < .85 else 2.5
            elif y <= lo and y > lo - 1.2: t += .5
        if (y + .6) ** 2 + (z + 1.2) ** 2 < 2.2: return mul(ram[0], .8)                              # ear
    if sf and y < LIP(z) + 1.7 and z > 12 and c.key[:3] != "max": return co.face(T(2.4 if (math.floor(z / 2) % 2) else 3.6, .2), "lip", x, y, z, v)      # scales of the lip
    if 9 < (y - EY) ** 2 + (z - EZ) ** 2 < 19 and x > 3.6: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
