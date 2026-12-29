"""InGen Genes, head of the African elephants, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 3.1 cm in the bull.
Fact: flat sloping forehead with one low dome, eye small and low at the side, trunk that starts as wide as the face, two "fingers" at its tip, pointed lower lip, a gland between eye and ear that runs in musth;
bush elephant (Loxodonta africana): ears to 2 x 1.5 m with a pointed lower lobe, thick tusks curved outwards, forwards and up; forest elephant (Loxodonta cyclotis): rounder smaller ears, thin tusks nearly straight down.
vb_ = bush only, vf_ = forest only; then m_ = bull, f_ = cow. The ears are thin plates whose outline is cut in the picture (CUTOUT)."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # half pixels: x, y up, z forward; origin = joint with the neck
#        z, top, bottom, half width
UP = [(-5, 13, -14, 10.5), (3, 17.5, -18, 13), (11, 17, -20, 13.6), (19, 13, -20.5, 12.6), (26, 6.5, -20, 10.4), (31, 0, -20, 8.4)]
LO = [(0, -16, -24, 8.5), (10, -18, -27, 7.2), (19, -19, -27, 5.2), (26, -20, -25.5, 3.2), (31, -21, -24, 1.8)]
JAW = (0, -8.0, 2.0)
EAR = (6.0, 1.5, 1.6); EYAW = -57; FOLD = 6                        # joint of the ear, how far it lies back at rest, its outer half
U2 = 20
SHAPE = {"desert": ([(0, 13), (5, 20), (14, 23), (24, 20), (32, 12), (37, 3), (39, -6)], [(0, -17), (4, -27), (8, -36), (11, -39), (15, -35), (20, -27), (28, -21), (35, -14), (39, -7)]),
         "forest": ([(0, 11), (5, 16), (13, 18), (22, 15), (28, 8), (32, 0), (33, -5)], [(0, -15), (5, -23), (12, -26), (20, -23), (27, -16), (33, -6)])}
TR = [(0, 0, -18.0, 9.0, 8.4, 8.2), (12, 0, 0, 7.2, 6.8, 7.0), (24, 0, 0, 6.0, 5.8, 5.9), (36, 0, 0, 5.0, 4.9, 4.9), (47, 0, 0, 4.1, 4.1, 4.1), (57, 0, 0, 3.4, 3.4, 3.4), (66, 0, 0, 2.7, 2.7, 2.8)]   # along, -, -, front, back, half width
TROT_ = (-24, 9, 9, 7, 3, -16)                                     # resting curve of the trunk, joint by joint
TUSK = {"vb_m_": ([(7.4, -14, 25), (9.6, -26, 34), (11.2, -33, 45), (11.0, -35, 57), (9.4, -32, 67)], (5, 5, 4, 3)), "vb_f_": ([(7.0, -14, 25), (8.6, -23, 32), (9.4, -28, 40), (9.2, -30, 48)], (3, 3, 2)),
        "vf_m_": ([(7.0, -14, 25), (7.6, -26, 30), (7.6, -38, 35), (7.2, -49, 41)], (4, 3, 2)), "vf_f_": ([(6.8, -14, 25), (7.2, -24, 29), (7.0, -33, 33)], (2, 2))}


def rod(key, a, b, w, h, role, inf=0.0, over=.8, **k):
    a, b = np.array(a, float), np.array(b, float); f = (b - a) / np.linalg.norm(b - a); X = np.cross([0, 1, 0], f); X /= np.linalg.norm(X)
    return pair(key, (w, h, np.linalg.norm(b - a) + over), (a + b) / 2, euler(np.column_stack([X, np.cross(f, X), f])), role, inf, **k)


def add(m, parent, at, pitch):
    tusks = [c for s, (Q, w) in TUSK.items() for i in range(len(w)) for c in rod(f"{s}tk{i}", Q[i], Q[i + 1], w[i], w[i], "tusk", .02 * (len(w) - i), at=(i, len(w)))]
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wb=.7), box("dome", (14, 4, 10), (0, 16.8, 6.0), (0, 0, 0), "hskin"),
        *pair("cheek", (5, 21, 15), (11.4, -9.5, 9.5), (0, 4, 0), "hskin"), *pair("sock", (8, 9, 12), (7.2, -13.5, 25), (32, 6, 0), "hskin"),
        *pair("eye", (2, 5, 5), (12.35, -1.5, 19.2), (0, 14, 0), "heye"), *pair("brow", (2, 2, 8), (12.9, 1.6, 18.8), (8, 14, -8), "hskin"), *pair("bag", (2, 2, 7), (12.6, -4.8, 19.2), (-6, 14, 8), "hskin")], K))
    m.add("tusks", "head", (0, 0, 0), (0, 0, 0), fine(tusks, K))                                        # own bone: the calf has none
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (5.55 * k, -.7, 9.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 14 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.9, diag=0), box("tongue", (6, 2, 14), (0, -18.4 - j[1], 17 - j[0]), (4, 0, 0), "tongue")], K))
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (0, EYAW * k, 0), fine([box(f"{s}_e1", (U2, 64, 2), (k * U2 / 2, -8, 0), (0, 0, 0), "ear")], K))
        m.add(f"{s}_ear2", f"{s}_ear", (U2 / K * k, 0, 0), (0, FOLD * k, 0), fine([box(f"{s}_e2", (U2, 64, 2), (k * U2 / 2, -8, 0), (0, 0, 0), "ear")], K))
    P_, at_ = "head", (0, -9.0 / K, 27 / K)
    for i, (a, b) in enumerate(zip(TR, TR[1:])):
        L = b[0] - a[0]
        cubes = loft(f"tr{i}", (0, 0), (0, -L), a[3:], b[3:], "trunk", limb=True, o=(1.2, .8), wt=.72, wb=.72, hs=.72, diag=3 if i < 4 else 0)
        if i == 5: cubes += [box("finger", (3, 3, 2), (0, -L - 1.0, 1.7), (-8, 0, 0), "trunk"), box("finger2", (3, 2, 2), (0, -L - .6, -1.7), (8, 0, 0), "trunk")]
        m.add(f"trunk_{i + 1}", P_, at_, (TROT_[i], 0, 0), fine(cubes, K)); P_, at_ = f"trunk_{i + 1}", (0, -L / K, 0)


def crack(co, x, y, z, s=5.0):
    """net of fine cracks: where one of two noises passes through its middle"""
    return min(abs(vnoise(x, y, z, s, 21) - .5), abs(vnoise(x + 40, y, z, s * .8, 22) - .5)) < .030


def ear(co, u, y, face, i, j):
    A, B = SHAPE[co.v]; hi, lo = interp(A, u), interp(B, u)
    if u > A[-1][0] or y > hi or y < lo: return None
    e = min(hi - y, y - lo, (A[-1][0] - u) * .9); front = face == "front"
    t = 3.0 if front else 2.6
    if e < 1.2: t += .9 if y > 0 else -.7
    r = math.hypot(u, y - 2); a = math.degrees(math.atan2(y - 2, u + .01))                       # veins fan out from the joint, best seen on the back
    b = a + 5 * math.sin(r / 5); k = abs((b + 90) % 24 - 12) * math.radians(1) * r
    if r > 6 and e > 2 and k < .75: t += .8 if not front else -.7
    if u < 4 and front: t -= 1.0
    c = co.tone(t, _C, face, i, j, u * .8, y * .8, 0, .6)
    if co.v == "desert" and e < 5 and vnoise(u, y, 3, 3, 8) > .64: c = mix(c, (176, 138, 122), .45)           # pale pink patches near the edge
    return c


class _C: key = "ear"


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    if r == "ear":
        u = abs(q[0]) * K + (U2 if bone.endswith("2") else 0); y = -q[1] * K
        if face not in ("front", "back"):
            if bone.endswith("ear2") and abs(q[0]) * K < 1: return None
            u += -.6 if u > U2 / 2 else .6
        return ear(co, u, y, face, i, j)
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.45: co.tone(t, c, face, i, j, x, y, z, amp)
    if r == "tongue": return TONGUE
    if r == "tusk":
        k, n = c.at; t = (k + nz) / n; col = mix((206, 190, 158), (238, 229, 206), min(1, t * 1.6)); col = mix(col, (150, 128, 96), max(0, .35 - t) * 1.6)
        return mul(col, (.86 if face == "bottom" else 1.03 if face == "top" else .97) * (.94 if rnd(i, j // 3, len(c.key)) > .8 else 1))
    if r == "heye":
        if not sf: return ram[1]
        return {(1, 2): co.eye, (2, 1): (24, 18, 14), (2, 2): (12, 10, 9), (3, 2): co.eye, (3, 1): (214, 206, 190), (2, 3): mul(co.eye, .7), (1, 1): ram[0], (1, 3): ram[0], (3, 3): ram[0]}.get((a, j), ram[1])
    if r == "hlid": return T(2.4 if j < 4 else 1.0, .2)
    if r == "trunk":
        n = int(bone[-1]); s = TR[n - 1][0] - y                                                    # along the trunk
        front = nr[2] > -.2
        if c.key.startswith("finger"): return T(3.4, .2)
        if n == 6 and face == "bottom": return mul((150, 104, 96), .55 if rw > 3 and i in (1, rw - 2) and 0 < j < rh - 1 else 1)
        g = max(2.4, 4.6 - s * .035); d = (s + .6 * math.sin(x * .9)) % g
        t = (3.3 if front else 2.6) - (1.35 if d < 1 else 0) + (.45 if d > g - 1 else 0)
        if nr[2] < -.7: t = 2.2 + (.6 if x > TR[n - 1][5] - 2 else 0) - (.9 if d < 1 else 0)
        return co.earth(T(t, .4), .35 if front else .1, x, y - s, z)
    if bone == "jaw":
        if face == "top": return MOUTH
        return T((2.9 if y > -24 else 3.4) - (1.0 if crack(co, x, y, z, 4) else 0), .3)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = (y - bot) / (top - bot)
    if face == "bottom" and z > 9 and x < 6 and c.key.startswith("hs"): return MOUTH
    t = interp([(0, 2.4), (.3, 2.9), (.6, 3.2), (.85, 3.8), (1, 4.2)], v)
    e = math.hypot((z - 19.2) / 6.5, (y + 1.5) / 5.5)                                                       # wrinkles run round the eye
    if sf and .75 < e < 1.5: t -= .9 if (e * 6) % 1.6 < .7 else 0
    elif crack(co, x, y, z, 5): t -= 1.0
    if z > 23 and y > -12 and (y + z * .5) % 5 < 1: t -= .8                                                   # first folds of the trunk
    if sf and co.male and abs(z - 12.5 - (y + 3) * .12) < .8 and -10 < y < 2: t -= 1.3                          # the gland and its dark streak
    return co.earth(T(t), .45 * v, x, y, z)
