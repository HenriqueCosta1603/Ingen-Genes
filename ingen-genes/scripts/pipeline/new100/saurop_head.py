"""InGen Genes, head of the Sauropelta, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
After the skull AMNH 3035 as described by Ostrom (1970) and Carpenter & Kirkland (1998): a triangle seen from above, 35 cm wide behind the eyes, narrowing to a small beak; the roof very thick, flat and smooth,
its plates grown together without a visible pattern; one triangular scute behind the eye and one on the cheek below it. Height of the head on the outline by E. Willoughby (phylopic.org, only to take measurements).
Guess: cheeks, lips, eyelids, colours; the tip of the beak was not found (drawn after its relatives)."""
from kit67 import *
from skin import *
from niger_head import tube
K = 3                                                              # thirds of a pixel (1.7 cm): x, y up, z towards the beak
UP = [(-3.5, 5.6, -4.4, 8.4), (3, 7.0, -4.6, 10.0), (8.5, 6.6, -4.6, 9.0), (14, 4.6, -4.6, 6.6), (19.5, 2.2, -4.8, 4.6), (24.5, -.9, -5.4, 3.5)]
LO = [(-1, -4.8, -8.0, 7.2), (7, -4.65, -8.9, 6.2), (15, -4.65, -8.3, 4.6), (22.4, -4.9, -7.4, 2.9)]
JAW = (0, -1.55, .3)
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("lid", (12, 1, 11), (0, 7.05, 3.4), (1, 0, 0), "plate"), box("front", (8, 1, 6), (0, 5.6, 11.9), (20, 0, 0), "plate"), box("nose", (5, 1, 6), (0, 3.4, 17.4), (25, 0, 0), "plate"),
        *pair("side", (4, 1, 10), (7.4, 5.9, 3.2), (0, 0, 34), "plate"),
        *pair("bill", (3, 3, 4), (1.9, -4.1, 24.4), (16, 16, 0), "hbill"), box("ridge", (4, 2, 5), (0, -1.0, 23.2), (30, 0, 0), "hbill"),
        *pair("brow", (2, 2, 7), (8.2, 4.7, 9.0), (6, 24, -24), "boss"),
        *pair("po", (3, 3, 4), (9.9, 3.2, 2.0), (0, 8, 10), "boss"), *pair("pot", (3, 2, 2), (12.0, 3.5, 1.2), (0, 16, 10), "tip"),
        *pair("jug", (2, 4, 5), (8.9, -4.4, 5.4), (0, 12, 14), "boss"), *pair("jugt", (2, 2, 3), (10.1, -6.6, 4.8), (0, 14, 22), "tip"),
        *pair("eye", (2, 4, 4), (8.15, 1.9, 9.6), (0, 24, 0), "heye"), *pair("nos", (2, 3, 4), (4.0, -1.0, 20.2), (26, 20, -8), "hnose"),
        *pair("cheek", (1, 4, 9), (6.4, -4.7, 13.0), (-2, 22, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.0 * k, .63, 3.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (.74 * k * 3 / 3, 0, 0), (0, 24 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.66, hs=.95, diag=0), box("jbill", (5, 2, 4), (0, -6.4 - o[1], 22.4 - o[0]), (-10, 0, 0), "hjbill"), box("tongue", (3, 1, 11), (0, -4.8 - o[1], 14 - o[0]), (-3, 0, 0), "tongue")], K))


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
