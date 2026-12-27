"""InGen Genes, head of the Polacanthus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Only two pieces of the skull and one of the jaw are known (Blows 1987). Shape after its close kin (Gargoyleosaurus, Gastonia) and the restoration by Blows: a long low wedge, longer than wide, flat roof, narrow beak,
small horn behind the eye and a flat one on the cheek. Guess: nearly everything here, so no ornament that no relative has."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel (1.7 cm): x, y up, z towards the beak
UP = [(-2.5, 3.0, -2.8, 5.6), (2, 4.3, -2.8, 6.4), (6, 4.2, -2.7, 5.7), (10.5, 3.0, -2.7, 4.4), (15, 1.3, -2.9, 3.3), (19, -.5, -3.3, 2.5)]
LO = [(-1, -2.9, -5.4, 4.9), (5, -2.75, -6.0, 4.3), (11, -2.75, -5.6, 3.5), (17.0, -2.9, -5.0, 2.2)]
JAW = (0, -1.0, .2)
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (8, 5, 4), (0, -.4, -3.2), (-16, 0, 0), "hskin"),
        *pair("bill", (2, 3, 4), (1.4, -2.7, 19.4), (14, 12, 0), "hbill"), box("ridge", (3, 2, 4), (0, -.5, 18.4), (26, 0, 0), "hbill"),
        box("dome", (8, 1, 8), (0, 4.4, 3.4), (-1, 0, 0), "plate"), box("front", (6, 1, 6), (0, 3.6, 10.2), (15, 0, 0), "plate"),
        *pair("brow", (2, 2, 6), (5.1, 3.2, 5.8), (4, 16, -20), "boss"), *pair("sq", (3, 2, 3), (6.6, 2.5, -1.0), (0, 24, 12), "boss"),
        *pair("jug", (2, 3, 4), (5.9, -3.4, 2.8), (0, 12, 14), "boss"),
        *pair("eye", (2, 4, 4), (5.0, .8, 7.0), (0, 17, 0), "heye"), *pair("nos", (2, 3, 4), (3.0, -.3, 15.2), (22, 14, -8), "hnose"),
        *pair("cheek", (1, 4, 8), (4.1, -3.0, 9.6), (-2, 15, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.10 * k, .27, 2.33), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (.74 * k, 0, 0), (0, 17 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.66, hs=.95, diag=0), box("jbill", (3, 2, 4), (0, -4.3 - o[1], 17.4 - o[0]), (-10, 0, 0), "hjbill"), box("tongue", (3, 1, 11), (0, -2.9 - o[1], 9.6 - o[0]), (-4, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)                                          # noqa: E731
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = mix(co.eye, ram[3], .30)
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
