"""InGen Genes, head of the Mapusaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Fact (Coria & Currie 2006): deeper and narrower than the head of Giganotosaurus, slender but very rough nasals, rough bone along most of the upper jaw, a stout horn of the postorbital over
the eye that hangs a little into the socket, rough lacrimal, a lower jaw that is square and thick in front, blade teeth (12 in each upper, 15 in each lower jaw).
Guess: the outline between the known bones (after Meraxes and Giganotosaurus), how much horn covered the rough bone, how much lip covered the teeth."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 6.6, -7.0, 5.6), (2, 11.8, -8.6, 7.1), (9, 12.8, -8.8, 6.8), (16, 12.5, -8.8, 5.6), (24, 11.2, -8.8, 4.8), (31, 8.4, -8.6, 4.3), (37, 4.4, -8.3, 3.8)]
LO = [(-2, -7.0, -13.2, 5.7), (8, -8.4, -14.6, 5.4), (19, -8.6, -13.4, 4.4), (28, -8.5, -13.2, 4.0), (35, -8.3, -14.2, 4.0)]
JK = dict(wt=.9, wb=.72, hs=.95, diag=0)
JAW = (0, -3.6, -.6)                                               # hinge, in model pixels
TEETH = [(11.5, 2, 5.5), (14.3, 3, 5.3), (17.1, 4, 5.1), (19.9, 5, 4.9), (22.7, 5, 4.75), (25.5, 4, 4.6), (28.3, 4, 4.45), (31.1, 3, 4.3), (33.9, 3, 4.2), (36.6, 3, 4.1)]
LTEETH = [(16, 2, 4.3), (20, 3, 4.0), (24, 3, 3.8), (28, 3, 3.6), (32, 3, 3.6)]
GIFT = (0, -4.9, 15.5)                                             # the slab of meat between the front teeth


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -3.6, 39.4, 8, 3.55, "hsnout", 4), box("tiptop", (5, 4, 5), (0, 1.0, 36.4), (42, 0, 0), "hsnout"),
        box("nuchal", (13, 4, 3), (0, 9.0, -3.2), (-14, 0, 0), "hcrest"), box("occ", (9, 11, 6), (0, .8, -6.2), (-16, 0, 0), "hskin"),
        # horn over the eye: stout, juts out sideways and hangs over the socket; before it the knob of the lacrimal
        *pair("post", (4, 4, 7), (6.6, 11.4, 6.2), (-10, -10, -22), "hbrow"), *pair("lac", (3, 4, 6), (4.9, 13.0, 14.0), (10, 6, -14), "hbrow"),
        *pair("pm_post", (3, 3, 4), (7.8, 13.0, 4.6), (-26, -12, -26), "hhorn"), *pair("pm_lac", (3, 3, 4), (5.0, 15.0, 13.4), (4, 6, -14), "hhorn"), *pair("pf_lac", (2, 1, 4), (4.9, 14.9, 13.6), (6, 6, -14), "hhorn"),
        # the nasals: one row of lumps along each edge, lowest at the nose
        *[c for i, (z, y, x, h, d, r) in enumerate(((19.4, 12.5, 3.4, 2, 4, 9), (24.0, 11.5, 3.1, 3, 4, 16), (28.4, 9.8, 2.8, 2, 4, 23), (32.6, 7.6, 2.5, 3, 4, 32))) for c in pair(f"nas{i}", (2, h, d), (x, y, z), (r, 4, -6), "hhorn")],
        *[box(f"pm_n{i}", (2, 2, 3), (0, y, z), (r, 0, 0), "hhorn") for i, (z, y, r) in enumerate(((21.6, 13.0, 12), (26.2, 11.5, 20), (30.6, 9.4, 30)))],
        *pair("eye", (2, 5, 5), (6.5, 7.0, 8.8), (0, 6, 0), "heye"),
        *pair("jugal", (2, 5, 10), (6.4, -3.9, 6.4), (-7, 6, 0), "hskin"), *pair("masset", (3, 9, 7), (6.2, -3.8, -.4), (6, 3, 0), "hskin"),
        *pair("maxr", (1, 3, 16), (4.95, -5.6, 23.0), (0, 4.6, 0), "hskin"),
        # rough bone nearly all along the upper jaw
        *[c for i, (z, y, h, x) in enumerate(((20.4, -.6, 6, 5.3), (23.4, -.4, 7, 5.1), (26.4, -.6, 7, 4.9), (29.4, -1.0, 6, 4.7), (32.4, -1.4, 5, 4.5))) for c in pair(f"wr{i}", (1, h, 1), (x, y, z), (22, 4, 0), "hwrink")],
        *pair("nos", (1, 3, 4), (4.05, 1.6, 35.4), (28, 5, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2), (x - .4, -8.6 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 3, 1), (1.3, -9.4, 38.8), (-10, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.32 * k, 3.5, 4.4), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (7, 6, 4), (0, -11.4 - j[1], 36.0 - j[0]), (0, 0, 0), "hjaw"), box("chin2", (6, 3, 4), (0, -13.6 - j[1], 34.6 - j[0]), (0, 0, 0), "hjaw"),
        box("tongue", (4, 1, 22), (0, -7.7 - j[1], 18 - j[0]), (-1, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 2), (x - .7, -8.7 + n / 2 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))
    m.add("gift", "head", GIFT, (0, 0, 0), [])


EYE = {(1, 1): "i", (2, 1): "p", (3, 1): "g", (0, 2): "d", (1, 2): "i", (2, 2): "p", (3, 2): "i", (4, 2): "d", (1, 3): "s", (2, 3): "p", (3, 3): "s"}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.5: co.tone(t, c, face, i, j, x * 1.2, y * 1.2, z * 1.2, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = max(0, min(1, (y - bot) / (top - bot)))
    if r == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
    if r == "tooth":
        t = ny if c.key.startswith("lt") else 1 - ny                                                 # 0 at the gum
        return ((206, 188, 148), (232, 222, 196), (248, 243, 228))[min(2, int(t * 3))] if i % 2 == 0 or rw < 2 else ((192, 174, 136), (220, 208, 180), (240, 233, 214))[min(2, int(t * 3))]
    if r == "heye":
        if not sf: return ram[0]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[0], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 else ram[1])
    if r == "hlid": return T(1.4, .15)
    if r in ("hbrow", "hhorn", "hcrest"):                                                            # rough bone under horn: pits and lumps
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(ram[1], co.ridge, (.75 if m else .42) if r != "hcrest" else .3)
        return mul(col, (.78 if k < .24 else 1.16 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 2 and j in (1, 2) else T(1.7, .2)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.6 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75)
        return co.face(T(4.2 if y > -11.2 else 5.4, .35), "jaw", x, y, z, v)
    if r == "hwrink": return co.face(T(1.9 if j < rh - 1 else 2.6, .3), "head", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        d = max(abs(z - 18.6) / 5.6, abs(y - 3.2 + (z - 18.6) * .16) / (4.6 - (z - 13) * .16) if z > 12 else 9)       # the large opening before the eye: only a hollow in the skin
        if d < .78: t = 1.2
        elif d < 1.05: t += -.6 if y > 3 else .8
        if (y - 5.6) ** 2 + (z + 1.6) ** 2 < 2.2: return mul(ram[0], .8)                             # ear
    if sf and y < -6.2 and z > 12 and bone == "head": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)           # scales of the lip
    if 9 < (y - 7.0) ** 2 + (z - 8.8) ** 2 < 20 and x > 4: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
