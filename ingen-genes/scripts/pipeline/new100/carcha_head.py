"""InGen Genes, head of the Carcharodontosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Fact (neotype SGM-Din 1, Sereno et al. 1996; Brusatte & Sereno 2007): skull 1.4 to 1.6 m, triangular from the side, one opening of a third of its length before the eye, jaw joint
far behind the eye, a shelf of bone over the eye socket, rough nasals and lacrimals, a wrinkled side of the upper jaw, a crest across the back of the skull, thin tall blade teeth.
Guess: the horn on the nasals (rough bone like this carried some in others), how much lip covered the teeth, the tip of the snout and the lower jaw (not preserved; after its relatives)."""
from kit67 import *
from skin import *
from niger_head import tube, arc
K = 2                                                              # half pixels: x, y up, z towards the tip of the snout
#      z, top, bottom, half width
UP = [(-5, 7.4, -7.0, 6.6), (2, 12.4, -8.6, 8.6), (9, 13.4, -8.8, 8.4), (16, 12.6, -8.6, 7.1), (25, 9.8, -8.3, 6.2), (34, 6.0, -8.0, 5.3), (41, 2.6, -7.7, 4.3)]
LO = [(-2, -7.0, -13.0, 6.7), (8, -8.4, -14.8, 6.5), (20, -8.3, -13.3, 5.4), (31, -8.0, -12.5, 4.7), (38, -7.7, -12.6, 4.35)]
JK = dict(wt=.9, wb=.66, hs=.95, diag=0)
JAW = (0, -3.6, -.6)                                               # hinge, in model pixels
TEETH = [(10.5, 2, 6.6), (13.5, 3, 6.5), (16.5, 4, 6.35), (19.5, 5, 6.15), (22.5, 5, 5.95), (25.5, 5, 5.75), (28.5, 4, 5.5), (31.5, 4, 5.3), (34.5, 3, 5.05), (37.6, 3, 5.0), (40.6, 3, 4.75)]
LTEETH = [(17, 2, 5.0), (21, 3, 4.7), (25, 3, 4.5), (29, 3, 4.3), (33, 3, 4.1), (37, 3, 3.8)]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("tip", -4.4, 44.4, 6, 4.0, "hsnout", 4), box("tiptop", (5, 3, 5), (0, -.7, 42.4), (30, 0, 0), "hsnout"),
        box("nuchal", (17, 5, 3), (0, 9.6, -3.4), (-14, 0, 0), "hcrest"), box("occ", (11, 11, 6), (0, 1.0, -6.2), (-16, 0, 0), "hskin"),
        # shelf over the eye: the lacrimal knob in front, the postorbital behind, grown together
        *pair("lac", (4, 4, 7), (5.9, 13.0, 14.6), (12, 4, -12), "hbrow"), *pair("post", (4, 3, 8), (7.5, 11.7, 6.4), (-7, -3, -16), "hbrow"),
        # two rough edges along the nasals; the grown male carries more horn on them
        *[c for i, (z, y, x, h, d, r) in enumerate(((19.6, 11.6, 4.0, 3, 5, 15), (24.8, 10.1, 3.6, 3, 5, 19), (30.2, 8.0, 3.1, 2, 6, 22), (36.0, 5.5, 2.5, 2, 5, 27))) for c in pair(f"nas{i}", (3, h, d), (x, y, z), (r, 5, -8), "hhorn")],
        *pair("pm_lac", (3, 3, 4), (5.5, 15.4, 14.8), (8, 4, -14), "hhorn"), *pair("pm_n0", (2, 2, 3), (3.8, 13.1, 20.2), (14, 5, -8), "hhorn"), box("pm_horn", (3, 4, 5), (0, 12.4, 21.4), (24, 0, 0), "hhorn"), box("pm_horn2", (3, 3, 4), (0, 10.3, 27.0), (24, 0, 0), "hhorn"),
        *pair("eye", (2, 5, 5), (7.9, 7.4, 9.2), (0, 5, 0), "heye"),
        *pair("jugal", (2, 5, 11), (7.9, -3.7, 6.6), (-7, 5, 0), "hskin"), *pair("masset", (3, 9, 7), (7.5, -3.6, -.4), (6, 2, 0), "hskin"),
        *pair("maxr", (1, 3, 17), (6.35, -5.3, 25.0), (0, 6.4, 0), "hskin"),                      # swollen lower edge of the upper jaw, over the roots of the teeth
        *[c for i, (z, y, h, x) in enumerate(((21.0, .8, 7, 6.7), (24.2, .3, 7, 6.45), (27.4, -.2, 6, 6.2), (30.6, -.6, 5, 5.95), (33.8, -1.0, 4, 5.7))) for c in pair(f"wr{i}", (1, h, 1), (x, y, z), (22, 5, 0), "hwrink")],       # wrinkled bone
        *pair("nos", (1, 3, 4), (4.55, .1, 40.6), (20, 6, 0), "hnose"),
        *[c for i, (z, n, x) in enumerate(TEETH) for c in pair(f"tooth{i}", (1, n, 2), (x - .4, -8.1 - n / 2, z), (-12, 4, 0), "tooth", -.06)],
        *pair("incis", (1, 3, 1), (1.4, -8.8, 43.6), (-10, 0, 0), "tooth", -.06)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.02 * k, 3.7, 4.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 5 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), *arc("chin", -10.4 - j[1], 41.8 - j[0], 6, 4.15, "hjaw", 4),
        box("tongue", (5, 1, 24), (0, -7.5 - j[1], 20 - j[0]), (-1, 0, 0), "tongue"),
        *[c for i, (z, n, x) in enumerate(LTEETH) for c in pair(f"ltooth{i}", (1, n, 2), (x - .7, -8.4 + n / 2 - j[1], z - j[0]), (12, 4, 0), "tooth", -.1)]], K))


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
        d = max(abs(z - 19.5) / 6.5, abs(y - 2.8 + (z - 19.5) * .16) / (4.6 - (z - 13) * .16) if z > 12 else 9)       # the large opening before the eye: only a hollow in the skin
        if d < .78: t = 1.2
        elif d < 1.05: t += -.6 if y > 3 else .8
        if (y - 5.6) ** 2 + (z + 1.6) ** 2 < 2.2: return mul(ram[0], .8)                             # ear
    if sf and y < -6.2 and z > 12 and bone == "head": return T(2.2 if (math.floor(z / 2) % 2) else 3.6, .2)           # scales of the lip
    if 9 < (y - 7.4) ** 2 + (z - 9.2) ** 2 < 20 and x > 5: t -= .6                                   # soft shade round the eye, no colour
    return co.face(T(t), "head", x, y, z, v)
