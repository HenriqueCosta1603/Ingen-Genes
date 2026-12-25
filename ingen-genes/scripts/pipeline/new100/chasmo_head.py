"""InGen Genes, head of the Chasmosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Measured on the skeletal by S. Hartman (skeletaldrawing.com, 2018, revised 2022), turned so that the tooth line lies level; 1 half pixel = 2.5 cm; beak to the corner of the frill 1.75 m.
Outline of the frill from above after ROM 843: broadest at the rear, straight sides, shallow notch, two huge three-cornered openings with a thin bony frame (Campbell et al. 2016, PLoS ONE 11 e0145805);
seven small scallops a side and three larger ones on each half of the rear edge. The frill lies almost in the plane of the snout and its sides hang down like a roof, less and less towards the rear.
Short brow horns, nose horn that curves backwards, small deep snout.
The openings are covered with skin here, sunk between the bars. When the animal shows off blood shoots into them and two false eyes light up ("blush" textures, drawn over the others by the game).
Guess: horn sheaths, cheeks, skin and colours, the blush, longer horns in the male."""
from kit67 import *
from skin import *
from niger_head import tube
from centro_head import bar, horn, rod
K = 2                                                              # half pixels: x, y up, z towards the beak; origin = joint with the neck
#        z, top, bottom, half width of the upper head
UP = [(-5, 9.8, -3.4, 6.2), (1, 12.2, -4.4, 7.0), (7, 13.8, -3.8, 6.8), (12, 11.0, -2.2, 5.2), (18, 11.0, -1.0, 4.4), (24, 10.0, -.4, 3.8), (28, 7.8, -.4, 3.0)]
LO = [(1, -3.0, -7.0, 4.8), (9, -2.0, -7.6, 4.6), (17, -1.4, -7.4, 3.6), (23, -1.2, -6.0, 2.8), (26.5, -1.2, -4.4, 2.2)]
JAW = (0, -1.5, 1.2)
FRILL = (0, 5.3, .4); LEAN = -71
EYE = {(1, 1): "g", (2, 1): "p", (3, 1): "i", (1, 2): "i", (2, 2): "p", (3, 2): "i", (2, 3): "s", (1, 3): "s", (3, 3): "s"}
#         Y up the frill, z of the midline, half width, z of the side edge (frame of the bone, half pixels)
ROWS = [(0, .4, 14.6, -14.6), (8, .2, 15.2, -14.6), (16, 1.0, 16.6, -13.6), (26, 2.0, 19.2, -10.2), (38, 1.6, 22.4, -6.2)]
SPOT = (10.4, 30.0)                                                # middle of the false eye in the opening


def at_(Y): return [interp([(r[0], r[k]) for r in ROWS], Y) for k in (1, 2, 3)]


def surf(u, Y):
    """the frill as a ruled surface: u from the midline (0) to the side edge (1)"""
    a, w, b = at_(Y); return np.array([w * u, Y, a + (b - a) * u - 1.6 * u * (1 - u)])


def plate(key, u0, u1, Y0, Y1, thick, off, role, inf=0.0, **k):
    """flat piece of that surface; off = how far its front lies above (+) or below it"""
    u, Y = (u0 + u1) / 2, (Y0 + Y1) / 2; X = surf(u1, Y) - surf(u0, Y); w = np.linalg.norm(X); X /= w
    U = surf(u, Y1) - surf(u, Y0); U -= X * (U @ X); h = np.linalg.norm(U); U /= h; N = np.cross(X, U)
    return pair(key, (w, h, thick), (surf(u, Y) + surf(u, Y0) * .5 + surf(u, Y1) * .5) / 2 + N * (off - thick / 2), euler(np.column_stack([X, U, N])), role, inf, **k)


def add(m, parent, at, pitch):
    nose = lambda sex, P, w, d: [c for i in range(len(P) - 1) for c in bar(f"{sex}nh{i}", P[i], P[i + 1], w[i], d[i], (i, len(P) - 1))]                  # noqa: E731
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        # beak: narrow plates, the point hangs over the lower one
        box("bill0", (5, 9, 5), (0, 3.4, 28.0), (12, 0, 0), "hbill"), box("bill1", (4, 7, 3), (0, 1.9, 30.0), (8, 0, 0), "hbill", .05), box("bill2", (2, 4, 2), (0, -1.8, 30.3), (-6, 0, 0), "hbill"),
        *nose("pm_", [(9.6, 20.6), (14.2, 21.0), (18.6, 20.4), (23.4, 18.8)], (4, 3, 2), (6, 4, 2)), *nose("pf_", [(9.6, 20.6), (13.6, 20.9), (17.4, 20.4), (20.2, 19.6)], (3, 2, 2), (5, 4, 2)),
        # low brow horns that lean back
        *horn("pm_bh", [(5.2, 12.6, 9.4), (6.4, 16.6, 9.8), (7.2, 20.6, 8.6)], (4, 2), "bhorn", (4, 3)), *horn("pf_bh", [(5.2, 12.6, 9.4), (6.1, 15.4, 9.6), (6.6, 17.6, 9.0)], (4, 2), "bhorn", (4, 3)),
        *pair("brow", (2, 2, 7), (6.6, 12.8, 8.6), (-4, 8, -14), "hrim"), *pair("eye", (2, 5, 5), (6.3, 9.6, 9.0), (0, 11, 0), "heye"),
        *pair("cheek", (2, 6, 9), (5.6, -1.0, 9.6), (-4, 9, 0), "hskin"), *pair("nos", (1, 6, 6), (4.0, 5.6, 21.2), (4, 6, 0), "hnose"),
        *pair("temple", (5, 8, 11), (7.6, 7.0, -3.4), (-14, 6, -38), "hskin"),                  # closes the corner between skull and frill
        *pair("jugal", (3, 11, 6), (7.0, -.4, 3.8), (-10, 0, 14), "hrim"), *pair("ej0", (2, 3, 3), (8.8, -6.0, 4.8), (-10, 0, 24), "epi", at=(0, 3))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.27 * k, 4.8, 4.5), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 11 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, wt=.9, wb=.62, hs=.95, diag=0), box("jbill", (4, 4, 5), (0, -2.9 - j[1], 26.8 - j[0]), (-16, 0, 0), "hjbill"), box("jtip", (2, 2, 2), (0, -1.6 - j[1], 28.9 - j[0]), (-26, 0, 0), "hjbill"),
        box("tongue", (4, 1, 14), (0, -1.2 - j[1], 14 - j[0]), (0, 0, 0), "tongue")], K))
    F_ = [  # bony root with a hump along the middle, one bar up the middle, one along each side, one across the rear; skin sunk between them
        box("keel0", (9, 12, 4), (0, 4.6, -1.2), (2, 0, 0), "frill"), box("keel1", (5, 10, 4), (0, 14.0, -1.0), (-4, 0, 0), "frill"), box("keel2", (3, 11, 3), (0, 22.6, .2), (-5, 0, 0), "frim"), box("keel3", (3, 11, 3), (0, 31.8, .7), (2, 0, 0), "frim"),
        *plate("root0", .1, 1, -1, 9, 3, 0, "frill"), *plate("root1", .1, 1, 8, 17, 3, .1, "frill"),
        *plate("win0", .06, .80, 15, 27, 1, -1.0, "fwin"), *plate("win1", .06, .87, 26, 40, 1, -1.0, "fwin"),
        *plate("sq0", .72, 1, 16, 27, 3, .1, "frim"), *plate("sq1", .81, 1, 26, 39, 3, .2, "frim"),
        *rod("rear", (.6, 37.6, 1.0), (21.6, 41.0, -5.6), 3, 4, "frim", .04), box("notch", (4, 3, 3), (0, 37.0, .6), (0, 0, 0), "frim")]
    for i, Y in enumerate((-.5, 5, 10.5, 16, 21.5, 27, 32.5)):
        e = surf(1, Y); F_ += plate(f"es{i}", .92, 1.10, Y - 1.6, Y + 1.6, 2, -.4, "epi", at=(1, 3))
    for c in F_:
        if c.key.startswith("es"): c.rot = euler(np.array(_R(c.rot)) @ rz(math.radians(45)))
    for sex, l in (("pm_", 1.0), ("pf_", .74)):
        S = lambda key, a, d, L, w: horn(f"{sex}{key}", [a, tuple(np.array(a) + np.array(d) * L * l * .5), tuple(np.array(a) + np.array(d) * L * l)], w, "hook", (3, 2))       # noqa: E731
        F_ += [*S("k0_", (21.0, 39.8, -5.2), (.52, .84, .14), 7.5, (4, 2)), *S("k1_", (22.2, 36.4, -6.4), (.90, .30, -.32), 5.5, (4, 2)), *S("k2_", (12.2, 39.4, -1.4), (.12, .52, .84), 5.5, (4, 2))]
    m.add("frill", "head", FRILL, (LEAN, 0, 0), fine(F_, K))


def _R(rot):
    """Minecraft degrees -> intuitive matrix (inverse of euler)"""
    return F @ D.Model._rot(*rot) @ F


def shield(co, x, y, lit=False):
    """front of the frill as one picture; x sideways, y up from its root, in half pixels. The openings carry a false eye each: faint at rest, burning when lit"""
    A, B, C = co.FR[(co.v, int(co.male))]; I, R, G = co.LIT[(co.v, int(co.male))]; ax = abs(x); n = vnoise(x, y, 0, 5, 3) - .5
    r = math.hypot(ax - SPOT[0], (y - SPOT[1]) * .92)
    if lit:
        if r < 2.6: return (22, 14, 16) if math.hypot(ax - SPOT[0] - 1.3, y - SPOT[1] - 1.3) > 1.0 else (255, 246, 220)
        if r < 4.6: return mul(I, 1.08 if r < 3.6 else .92)
        if r < 5.5: return (30, 18, 22)
        if r < 7.0: return mix(I, (255, 240, 200), .45)
        return mix(R, G, max(0, min(1, (r - 8) / 7 + n * .5)))
    if y < 3.5 + n * 2: return None
    if r < 2.6: return mix(C, A, .15)
    if r < 4.4: return mix(B, A, .45)
    if r < 5.5: return mix(C, A, .50)
    return A if n < .12 else mix(A, C, .14)


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; HR, HT = co.HORN[co.v if co.male else co.v + "f"]
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)                                                                         # noqa: E731
    A, B, C = co.FR[(co.v, int(co.male))]
    if co.lit: return shield(co, q[0] * K, -q[1] * K, True) if r == "fwin" and face == "front" else None
    if r == "tongue": return TONGUE
    if r in ("hook", "epi", "nhorn", "bhorn"):                                        # pale horn, dark point, growth rings; the foot takes the colour of the skin
        k, n = c.at; t = (k + (nz if r in ("hook", "bhorn") else 1 - ny)) / n
        col = interp([(0, 0), (.14, .35), (.34, 1), (.62, .92), (.86, .35), (1, .1)], t) if r != "nhorn" else interp([(0, .1), (.3, .55), (.7, 1), (1, .3)], t)
        ring = (i if face in ("east", "west") else j) if r in ("bhorn", "hook") else j
        col = mix(HT, HR, col); return mul(col, (.90 if ring % 3 == 0 else 1.02) * (.84 if face == "bottom" else 1.05 if face == "top" else 1))
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .5), "s": mul(eye, .76)}.get(e, ram[1])
    if r == "hlid": return T(1.8, .15)
    if r in ("frill", "frim", "fwin"):
        if face == "back" or face == "bottom" and r != "frill": return mul(T(2.4 if (math.floor(q[0] * K / 4) + math.floor(-q[1] * K / 5)) % 2 else 2.0, .3), .95)
        if r == "fwin": s = shield(co, q[0] * K, -q[1] * K); return mul(s, .96 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03) if s else T(2.0)
        if r == "frim": return mul(mix(C, ram[1], .30), .92 if (i // 2 + j // 2) % 2 else 1.05)
        t = max(0, min(1, (-q[1] * K - 3) / 14 + (vnoise(q[0] * K, -q[1] * K, 0, 4, 5) - .5) * .5))                                                              # skin of the head runs out into the dark frame
        return mix(T(2.2, .4), mul(mix(C, ram[1], .30), .92 if (i // 2 + j // 2) % 2 else 1.05), t)
    if r == "hrim": return mul(mix(ram[1], A, .22 if co.male else .10), (1.06 if j == 0 else .96) * (.93 if (i + j) % 4 == 0 else 1))
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul({"forest": (92, 80, 66), "desert": (74, 66, 58), "arctic": (52, 52, 56)}[co.v], (1.14 if face == "top" else 1.05 - .035 * j) * (.92 if j % 3 == 2 else 1) * (.82 if c.key == "bill2" else 1))
    if r == "hnose":
        if sf and 1 <= j <= 3 and 1 <= a <= 4 and (j, a) not in ((1, 1), (3, 4), (1, 4)): return mul(ram[0], .6)
        f = co.face(.6, z, x, y); return mul(f, .95) if f is not None else T(2.6, .2)
    if face == "bottom" and bone == "head" and z > 6: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH
        f = co.chin(z); return mul(f, .97 if (i // 2 + j) % 2 else .92) if f else T(4.2 if y > -6.4 else 5.2, .25)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in UP], z); v = (y - bot) / (top - bot)
    if sf and z > 15 and v < .09: return mul(ram[0], .8)                                # mouth line
    t = interp([(0, 4.6), (.2, 3.8), (.38, 3.0), (.6, 2.6), (.80, 2.2), (.95, 1.8)], v)
    f = co.face(v, z, x, y)
    if f is not None: return mul(f, .96 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.02)
    if sf and v > .2 and rnd(math.floor(z / 2.4), math.floor(y / 2.4), 5) > .80: t -= .7        # large scales
    return T(t)
