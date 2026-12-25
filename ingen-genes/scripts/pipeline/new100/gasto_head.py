"""InGen Genes, head of the Gastonia, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Measured on the holotype skull (295 mm long, 283 mm wide at the back; photographs in Kinneer et al. 2016) and on a cast with its jaw: a wedge seen from above, as wide as long, roof domed over the eye,
back of the skull bent down, big nostrils set far back on the side, narrow toothless beak with a notch in the middle, small horns behind the eye and on the cheek, roof plates without a clear pattern.
Guess: cheeks, lips, eyelids, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel (1.7 cm): x, y up, z towards the beak
UP = [(-2.5, 3.0, -2.8, 7.0), (2, 4.7, -2.8, 7.8), (6, 4.6, -2.7, 6.6), (9.5, 3.2, -2.7, 4.9), (13, 1.2, -3.0, 3.6), (16, -.9, -3.7, 2.9)]
LO = [(-1, -2.9, -5.6, 5.8), (5, -2.75, -6.3, 5.0), (10, -2.75, -5.9, 4.0), (14.4, -3.0, -5.35, 2.45)]
JAW = (0, -1.0, .2)
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (9, 5, 4), (0, -.4, -3.2), (-16, 0, 0), "hskin"),
        *pair("bill", (3, 3, 4), (1.7, -2.9, 16.6), (16, 14, 0), "hbill"), box("ridge", (4, 2, 4), (0, -.7, 15.6), (32, 0, 0), "hbill"),   # two halves: the notch lies between them
        box("dome", (8, 1, 7), (0, 4.8, 3.6), (-2, 0, 0), "plate"), box("front", (6, 1, 5), (0, 3.7, 9.2), (22, 0, 0), "plate"),
        *pair("brow", (2, 2, 6), (6.0, 3.4, 5.6), (4, 22, -24), "boss"), *pair("sq", (4, 2, 3), (8.0, 2.6, -1.2), (0, 26, 16), "boss"), *pair("sqt", (2, 1, 2), (10.2, 3.3, -2.3), (0, 34, 18), "tip"),
        *pair("jug", (2, 4, 4), (6.9, -3.6, 3.4), (0, 14, 16), "boss"), *pair("jugt", (1, 2, 2), (7.9, -5.9, 3.0), (0, 14, 20), "tip"),
        *pair("eye", (2, 4, 4), (6.05, .9, 6.4), (0, 24, 0), "heye"), *pair("nos", (2, 3, 4), (3.7, -.1, 12.4), (30, 20, -8), "hnose"),
        *pair("cheek", (1, 4, 7), (4.7, -3.0, 9.0), (-3, 23, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.30 * k, .30, 2.13), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (.74 * k, 0, 0), (0, 24 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.66, hs=.95, diag=0), box("jbill", (4, 2, 4), (0, -4.6 - o[1], 14.6 - o[0]), (-10, 0, 0), "hjbill"), box("tongue", (3, 1, 9), (0, -2.9 - o[1], 8.6 - o[0]), (-4, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)                                          # noqa: E731
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, ram[1])
    if r == "hlid": return T(2.0, .15)
    if r in ("plate", "boss"): return mul(mix(ram[2], co.X[0], (.34 if r == "boss" else .22) + .22 * (rnd(math.floor(x / 2), math.floor(z / 2), 11) - .4)), 1.04 if nr[1] > .6 else .92)
    if r == "tip": return mul(co.X[2], .96 if nr[1] > 0 else .86)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .25 if j == 0 and r == "hbill" else .05), 1.12 if face == "top" else 1.02 - .05 * j)
    if r == "hnose": return mul(ram[0], .5) if sf and j == 1 and 1 <= a <= 2 else mix(ram[2], ram[3], .6)
    if face == "bottom" and bone == "head" and z > 7 and x < 2.6: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.8 else mul(ram[1], .95)
        return T(4.2 if v > .15 else 5.0, .25)
    t = interp([(0, 5.0), (.25, 4.3), (.42, 3.4), (.62, 2.8), (.80, 2.3), (.95, 1.9)], v)
    if v > .4 and rnd(math.floor(x / 2), math.floor(z / 2), math.floor(y / 2)) > .72: return mul(mix(T(t), co.X[0], .28), 1)   # roof plates without a clear pattern
    return T(t)
