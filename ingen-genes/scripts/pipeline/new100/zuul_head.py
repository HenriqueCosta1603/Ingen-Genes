"""InGen Genes, head of the Zuul, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Measured from the table of Arbour & Evans (2017): 50 cm from the beak to the shelf over the neck, 41.5 cm across the horns, 39 cm over the eyes, 26.5 cm before them, 23 cm at the snout; lower jaw 31 cm.
Fact: peaked tiles on the snout that overlap like shingles, one six-sided tile in the middle of the nose, pyramids before and over the eyes, long furrowed horns swept back from the rear corners,
massive triangular horns below the cheeks, small bones on the eyelids. Guess: cheeks, lips, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # half pixels (2.5 cm): x, y up, z towards the beak
UP = [(-2.5, 3.8, -3.2, 6.6), (3, 5.2, -3.4, 7.4), (7, 5.0, -3.4, 6.3), (11, 4.1, -3.4, 5.2), (15, 2.5, -3.6, 4.5), (18, .6, -4.0, 3.7)]
LO = [(-1, -3.4, -6.2, 5.8), (5, -3.4, -7.0, 5.2), (10.5, -3.4, -6.7, 4.4), (15.6, -3.8, -6.1, 3.2)]
JAW = (0, -1.6, .2)
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}


def add(m, parent, at, pitch):
    peak = lambda k, x, y, z, s, r: pair(k, (s, s, s + 1), (x, y, z), (r[0], r[1], 45 + r[2]), "peak")                        # noqa: E731   a pyramid: a square bar on its edge
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (10, 7, 4), (0, -.2, -3.6), (-14, 0, 0), "hskin"),
        box("bill", (7, 4, 3), (0, -2.2, 18.2), (14, 0, 0), "hbill"), box("billtop", (6, 2, 3), (0, -.1, 17.2), (34, 0, 0), "hbill"),
        # shingles of the roof, each tilted so that its rear edge stands up
        *[box(f"shA{i}", (4, 1, 3), (0, y, z), (r, 0, 0), "shingle") for i, (y, z, r) in enumerate(((2.9, 14.6, 10), (4.3, 11.2, 4), (5.3, 7.8, -4)))],
        *[c for i, (x, y, z, r) in enumerate(((3.3, 2.3, 14.0, 12), (3.7, 3.7, 10.6, 6), (4.0, 4.9, 7.0, -2))) for c in pair(f"shB{i}", (3, 1, 3), (x, y, z), (r, 6, -14), "shingle")],
        box("nuchal", (12, 2, 3), (0, 4.1, -2.4), (-12, 0, 0), "shingle"), box("crown", (8, 1, 5), (0, 5.4, 2.6), (-4, 0, 0), "shingle"),
        *peak("pf", 5.0, 4.2, 9.4, 2, (4, 24, 0)), *peak("so", 6.6, 4.2, 5.4, 3, (0, 12, 0)), *peak("sp", 6.7, 4.4, 1.6, 2, (-4, 0, 0)),
        # the horns of the rear corners: long, swept back, a little outwards and up
        *pair("sq", (4, 4, 5), (6.4, 3.6, -2.0), (10, -24, 20), "horn"), *pair("sqa", (3, 3, 5), (8.0, 4.8, -5.4), (14, -24, 20), "horn"), *pair("sqt", (2, 2, 4), (9.5, 6.0, -8.8), (18, -22, 20), "horntip"),
        *pair("pm_sqt", (1, 1, 3), (10.5, 6.9, -11.4), (20, -20, 20), "horntip"),
        # the cheek horns: a big triangle, point down and out
        *pair("qj", (2, 6, 6), (6.6, -4.4, 2.0), (45, 8, 16), "horn"), *pair("qjt", (1, 4, 4), (7.6, -7.4, 1.7), (45, 8, 22), "horntip"),
        *pair("eye", (2, 4, 4), (6.35, 1.0, 6.4), (0, 16, 0), "heye"), *pair("nos", (1, 2, 3), (3.9, -.6, 15.8), (20, 12, 0), "hnose"),
        *pair("cheek", (1, 4, 8), (5.2, -3.6, 9.6), (-2, 12, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.35 * k, .5, 3.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (.74 * k, 0, 0), (0, 16 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.66, hs=.95, diag=0), box("jbill", (5, 2, 4), (0, -5.0 - o[1], 16.0 - o[0]), (-8, 0, 0), "hjbill"), box("tongue", (4, 1, 10), (0, -3.5 - o[1], 9.0 - o[0]), (-3, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; X = co.X; m = co.male
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)                                          # noqa: E731
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[0]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, ram[1])
    if r == "hlid": return mix(T(1.8, .15), X[1], .35)
    if r == "shingle":                                                                               # darker at the front edge, where the next one ends
        edge = j == rh - 1 if face == "top" else False; k = rnd(i // 3, sum(map(ord, c.key)), 5)
        return mul(mix(ram[2], X[0], (.46 if m else .3) + .16 * (k - .5)), .78 if edge or face == "bottom" else 1.06 if face == "back" else 1)
    if r == "peak": return mul(mix(X[1], X[0], .35 if nr[1] < .6 else .8), .95 if (i + j) % 3 else 1.04)
    if r == "horn": return mul(mix(X[1], X[0], .25 + .1 * (j % 2)), (.84 if (j if sf else i) % 3 == 1 else 1) * (1.06 if nr[1] > .4 else .94))      # furrows along the horn
    if r == "horntip": return mul(X[0], .98 if (j if sf else i) % 2 == 0 else .88)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[2], .15), 1.12 if face == "top" else 1.02 - .06 * j)
    if r == "hnose": return mul(ram[0], .45) if sf and 1 <= a <= 2 else T(1.6, .2)
    if face == "bottom" and bone == "head" and z > 7 and x < 3.4: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.4 else mul(ram[1], .95)
        return co.face(T(4.0 if v > .15 else 4.8, .25), x, y, z, v, True)
    t = interp([(0, 4.6), (.25, 4.0), (.42, 3.2), (.62, 2.6), (.80, 2.2), (.95, 1.8)], v)
    if sf and (math.floor(z) % 3 == 0 or math.floor(y + (1.5 if math.floor(z / 3) % 2 else 0)) % 3 == 0) and z > 7.5: t -= .7     # scales of the cheek
    return co.face(T(t), x, y, z, v, False)
