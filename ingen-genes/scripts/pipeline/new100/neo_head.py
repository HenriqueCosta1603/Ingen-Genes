"""InGen Genes, head of the Neovenator, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Fact (Brusatte, Benson & Hutt 2008; Barker et al. 2017): skull about 70 cm, long and low for an allosauroid, a tall rounded front end with a large oval nostril, low parallel edges along the nasals, only a low
rough bone before the eye, 5 teeth in each premaxilla and 15 to 17 in the maxilla, a big third tooth in the lower jaw; 47 nerve openings in one premaxilla and more than 100 in one maxilla.
Guess: the back of the skull (after Allosaurus and Concavenator; it was never found), how much lip covered the teeth, that the pits showed in the skin."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 4.6, -5.4, 4.2), (2, 8.0, -6.6, 5.3), (8, 8.6, -6.8, 5.0), (14, 8.0, -6.8, 4.0), (20, 6.9, -6.8, 3.45), (26, 5.6, -6.7, 3.15), (31, 3.2, -6.5, 2.85)]
LO = [(-2, -5.4, -10.2, 4.2), (7, -6.5, -11.0, 3.9), (16, -6.6, -10.0, 2.95), (24, -6.5, -9.7, 2.5), (30, -6.4, -10.1, 2.3)]
JK = dict(wt=.9, wb=.72, hs=.95, diag=0)
JAW = (0, -2.8, -.6)                                               # hinge, in model pixels
TEETH = [(11, 2, 4.0), (13.2, 3, 3.9), (15.4, 3, 3.75), (17.6, 4, 3.6), (19.8, 4, 3.5), (22.0, 3, 3.4), (24.2, 3, 3.3), (26.4, 3, 3.2), (28.6, 2, 3.1), (30.6, 2, 3.0)]
LTEETH = [(13, 2, 3.4), (17, 2, 3.1), (21, 2, 2.9), (24.5, 2, 2.8), (28, 3, 2.75)]
GIFT = (0, -3.9, 16.2)                                             # what it holds between the front teeth
NOSE = (28.2, .6)                                                  # z, y of the nostril


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -2.8, 33.0, 6, 2.7, "hsnout", 4), box("tiptop", (4, 3, 5), (0, .6, 29.9), (34, 0, 0), "hsnout"),
        box("nuchal", (9, 3, 3), (0, 6.2, -3.2), (-14, 0, 0), "hcrest"), box("occ", (7, 9, 5), (0, .4, -5.6), (-16, 0, 0), "hskin"),
        # low rough knob before the eye, a flat brow behind it, two low edges down the nasals
        *pair("lac", (2, 3, 5), (4.1, 8.4, 12.2), (12, 5, -12), "hbrow"), *pair("post", (2, 2, 6), (4.9, 7.8, 5.6), (-6, -8, -16), "hbrow"), *pair("pm_lac", (1, 2, 4), (4.1, 9.2, 11.8), (12, 5, -12), "hhorn"),
        *[c for i, (z, y, x, r) in enumerate(((17.0, 7.7, 2.7, 10), (21.6, 6.7, 2.4, 13), (26.0, 5.5, 2.1, 20))) for c in pair(f"nas{i}", (1, 1, 5), (x, y + .5, z), (r, 3, 0), "hbrow")],
        *pair("eye", (2, 5, 5), (4.75, 4.6, 7.9), (0, 6, 0), "heye"),
        *pair("jugal", (1, 4, 9), (4.9, -3.2, 5.8), (-7, 6, 0), "hskin"), *pair("masset", (2, 7, 6), (4.7, -3.0, -.6), (6, 3, 0), "hskin"),
        *pair("maxr", (1, 2, 14), (3.55, -4.8, 20.0), (0, 3.6, 0), "hskin"),
        *pair("nos", (1, 3, 5), (2.85, NOSE[1], NOSE[0]), (24, 4, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2), (x - .25, -6.5 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 2, 1), (1.2, -7.4, 32.8), (-10, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.72 * k, 2.3, 3.95), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (4, 4, 3), (0, -8.3 - j[1], 30.2 - j[0]), (-6, 0, 0), "hjaw"),
        box("tongue", (3, 1, 17), (0, -5.8 - j[1], 15 - j[0]), (-1, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 2), (x - .75, -6.6 + n / 2 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))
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
    if r in ("hbrow", "hhorn", "hcrest"):                                                            # rough bone under horn
        k = rnd(i // 2, j // 2, sum(map(ord, c.key))); col = mix(ram[1], co.ridge, (.6 if m else .35) if r != "hcrest" else .2)
        return mul(col, (.84 if k < .24 else 1.12 if k > .76 else 1.0) * (.82 if j == rh - 1 and face not in ("top", "bottom") else 1.05 if face == "top" else 1))
    if r == "hnose": return mul(ram[0], .5) if sf and 1 <= a <= 3 and j == 1 or sf and a == 2 and j == 0 else T(1.7, .2)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.6 else GUM
        if sf and j == 0 and z > 10: return mul(ram[2], .75)
        col = co.face(T(4.2 if y > -8.6 else 5.4, .35), "jaw", x, y, z, v)
        return mul(col, .62) if sf and z > 17 and -8.4 < y < -7.2 and math.floor(z) % 4 == 1 else col  # one row of pits along the lower jaw
    t = interp([(0, 5.2), (.24, 4.6), (.38, 3.7), (.55, 3.0), (.72, 2.5), (.88, 1.9), (1, 1.5)], v)
    if sf and r == "hskin" and c.key.startswith("hs"):
        d = max(abs(z - 15.4) / 4.6, abs(y - 2.2 + (z - 15.4) * .14) / (3.8 - (z - 11) * .16) if z > 10 else 9)       # the large opening before the eye: only a hollow in the skin
        if d < .78: t = 1.3
        elif d < 1.05: t += -.6 if y > 2 else .8
        if (y - 3.6) ** 2 + (z + 1.6) ** 2 < 1.8: return mul(ram[0], .8)                             # ear
    if sf and y < -4.8 and z > 11 and bone == "head": return co.face(T(2.3 if (math.floor(z / 2) % 2) else 3.6, .2), "head", x, y, z, v)           # scales of the lip
    if 7 < (y - 4.6) ** 2 + (z - 7.9) ** 2 < 15 and x > 3: t -= .6                                   # soft shade round the eye, no colour
    col = co.face(T(t), "head", x, y, z, v)
    if bone == "head" and sf and z > 19 and y < 4.5:                                                 # the nerve openings that this animal is known for: rows of small pits, closer together towards the tip
        row = math.floor((y + 5) / 2.0); zz = math.floor(z + row * 1.5)
        if (y + 5) % 2.0 < 1.0 and zz % (3 if z > 26 else 4) == 0: return mul(col, .58)
    return col
