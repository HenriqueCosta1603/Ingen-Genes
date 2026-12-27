"""InGen Genes, head of the Minmi, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
No skull of Minmi paravertebra is known. This one follows its close relative from the same region, QM F18101 (Kunbarrasaurus, for long called Minmi sp.), as described by Molnar (1996) and Leahey et al. (2015): a five-sided
box, 24 cm long as preserved and 19.5 cm wide just behind the eyes; the roof flat, meeting the sides at a right angle; the nose arches slightly; the sides 9 cm high; no horns at all, only flat plates on the nose and
behind the eye. The tip of the beak was not found (drawn after its relatives). Guess: cheeks, lips, eyelids, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel (1.7 cm): x, y up, z towards the beak
UP = [(-3.6, 4.7, -4.4, 7.2), (2.5, 5.4, -4.5, 9.3), (8, 5.5, -4.5, 8.8), (13.5, 5.3, -4.6, 6.8), (19, 4.4, -4.8, 4.7), (23.6, 1.3, -5.1, 3.3)]
LO = [(-1, -4.7, -7.8, 6.6), (7, -4.6, -8.7, 5.7), (14.4, -4.6, -8.1, 4.2), (21.4, -4.9, -7.3, 2.7)]
JAW = (0, -1.55, .3)
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("lid", (12, 1, 10), (0, 5.35, 2.6), (-3, 0, 0), "plate"), box("front", (10, 1, 6), (0, 5.55, 10.2), (0, 0, 0), "plate"),
        *pair("nose", (4, 1, 6), (2.2, 5.0, 16.0), (8, 0, -6), "boss"), *pair("side", (3, 1, 8), (7.3, 4.95, 3.4), (0, 0, -8), "plate"),
        *pair("bill", (3, 3, 3), (1.8, -4.2, 23.2), (14, 16, 0), "hbill"), box("ridge", (4, 2, 4), (0, -1.6, 23.0), (32, 0, 0), "hbill"),
        *pair("brow", (2, 1, 6), (8.75, 4.55, 8.0), (0, 14, -6), "boss"), *pair("po", (1, 4, 4), (9.5, 1.6, 1.4), (0, -4, 0), "boss"), *pair("jug", (1, 3, 4), (8.7, -3.6, 1.2), (0, -10, 6), "boss"),
        *pair("eye", (2, 4, 4), (8.25, 1.5, 8.0), (0, 14, 0), "heye"), *pair("nos", (2, 3, 3), (3.7, .2, 20.6), (30, 20, -8), "hnose"),
        *pair("cheek", (1, 4, 8), (6.0, -4.6, 12.0), (-2, 20, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.03 * k, .5, 2.67), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (.74 * k * 3 / 3, 0, 0), (0, 14 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.66, hs=.95, diag=0), box("jbill", (5, 2, 4), (0, -6.3 - o[1], 21.4 - o[0]), (-10, 0, 0), "hjbill"), box("tongue", (3, 1, 10), (0, -4.8 - o[1], 13.4 - o[0]), (-3, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; X = co.X
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)                                          # noqa: E731
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, ram[1])
    if r == "hlid": return T(2.0, .15)
    if r in ("plate", "boss"):                                                                                                # smooth lid without seams
        k = .30 + .12 * (vnoise(x, y, z, 4, 5) - .5) + (.18 if r == "boss" else 0) + (.14 if j == rh - 1 and face == "top" and c.key == "nose" else 0)
        if co.v == "desert" and c.key == "lid" and x > 4: k -= .22
        return mul(mix(ram[2], X[0], k), 1.05 if nr[1] > .6 else .92)
    if r == "tip": return mul(X[2], .96 if nr[1] > 0 else .86)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .25 if j == 0 and r == "hbill" else .05), 1.12 if face == "top" else 1.02 - .05 * j)
    if r == "hnose": return mul(ram[0], .5) if sf and j == 1 and 1 <= a <= 2 else mix(ram[2], ram[3], .6)
    if face == "bottom" and bone == "head" and z > 9 and x < 3.4: return MOUTH
    s = co.stripe(x, y, z, v)
    if s and v < .74: return s
    if bone == "jaw":
        if face == "top": return MOUTH if x < 3.4 else mul(ram[1], .95)
        return T(4.2 if v > .15 else 5.0, .25)
    return T(interp([(0, 5.0), (.25, 4.3), (.42, 3.4), (.62, 2.8), (.80, 2.3), (.95, 1.9)], v))
