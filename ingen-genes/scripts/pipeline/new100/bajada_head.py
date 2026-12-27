"""InGen Genes, head of the Bajadasaurus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Measured on the skull put together by Gallina and others (2019, fig. 4; open licence, only used to take measurements): about 40 cm from the teeth to the joint of the jaw, one third of a pixel = 2.1 cm.
Fact: slender skull, deep behind and running down in one long slope to a low muzzle; very large eye sockets that open upwards too, so that it saw ahead with the snout to the ground; a long low jaw with a deep chin, thin peg teeth only in front.
Guess: lips, the fleshy nostril low on the snout, colours."""
from kit67 import *
from skin import *
from niger_head import tube
from europa_head import arc
EYE = {(a, j): ch for j, r in enumerate((".iii.", "igppi", "ipppi", "ipppi", ".iss.")) for a, ch in enumerate(r) if ch != "."}
K = 2.7                                                            # drawn 48 cm long, with lips and skin
#        z, top, bottom, half width of the upper head
UP = [(-3.4, 3.4, -2.6, 4.0), (-.4, 6.2, -3.2, 4.9), (3.2, 6.2, -4.2, 4.9), (6.8, 4.3, -5.0, 4.2), (10.2, 1.8, -5.5, 3.5), (13.6, -.9, -5.8, 3.2), (16.4, -3.0, -5.6, 3.1)]
LO = [(-1.0, -3.4, -6.0, 4.2), (4, -4.4, -7.8, 4.1), (8.6, -5.4, -8.6, 3.5), (12.4, -6.0, -9.9, 3.1), (15.6, -5.9, -10.1, 2.9)]
JAW = (0, -1.3, 0)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (6, 7, 5), (0, .2, -3.8), (-20, 0, 0), "hskin"),
        *arc("lip", -4.7, 18.0, 4, 3.4, "hlip"), *arc("peg", -6.9, 17.5, 2, 3.0, "hpeg", 2), *pair("spoon", (1, 1, 5), (2.9, -6.6, 12.8), (0, 2, 0), "hpeg"),
        *pair("lipside", (1, 2, 8), (3.15, -5.4, 12.0), (0, 3, 0), "hlip"),
        *pair("brow", (2, 2, 7), (4.2, 5.9, 2.6), (8, 6, -34), "hbrow"), *pair("eye", (2, 5, 5), (4.35, 2.9, 3.0), (0, 8, 10), "heye"),
        *pair("cheek", (2, 5, 6), (4.2, -2.6, .4), (14, 5, 0), "hskin"), *pair("nos", (1, 2, 3), (2.75, -2.9, 15.0), (36, 4, 0), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.6 / K * k, 2.9 / K, 3.0 / K), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 8 * k, 10 * k), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.8, hs=.95, diag=0),
        *arc("jlip", -8.3 - o[1], 17.2 - o[0], 4, 3.2, "hjlip"), *arc("jpeg", -6.2 - o[1], 16.7 - o[0], 2, 2.6, "hpeg", 2),
        box("tongue", (4, 1, 10), (0, -5.9 - o[1], 8 - o[0]), (0, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -9.9; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (222, 210, 180) if i % 2 == 0 else (164, 144, 112)
    if r == "heye":
        d = co.face(T(2.0, .1), x, y, z, .7)
        if not sf: return d
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.8, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .45) if sf and (a, j) in ((1, 0), (1, 1)) else mix(co.face(T(2.6, .2), x, y, z, .7), ram[3], .14)
    if face == "bottom" and bone == "head" and z > 6 and nr[1] < 0 and x < 2.8: return MOUTH
    if bone == "jaw" and face == "top" and r != "hjlip": return MOUTH if x < 2.2 else GUM if x < 3 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        edge = j == rh - 1 if r == "hlip" else j == 0 and c.key[:4] == "jlip"
        if face not in ("top", "bottom") and edge: return co.face(mix(T(2.4, .2), GUM, .16), x, y, z, v)
        return co.face(T(2.5 + .25 * j if face not in ("top", "bottom") else 2.4 if r == "hlip" else 3.8, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 5: return mul(ram[1], .9)
        return co.face(T(3.7 if v > .2 else 4.6, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.2), (.40, 3.4), (.62, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - .2) ** 2 + (z + 1.8) ** 2 < 1.3: return mul(ram[0], .9)                          # ear
    if 6 < (y - 2.9) ** 2 + (z - 3.0) ** 2 < 15 and x > 3.2: t -= .45                              # soft shade round the eye, no colour
    if ((z - 8.6) / 2.4) ** 2 + ((y - .4 + .7 * (z - 8.6)) / 1.6) ** 2 < 1 and x > 2.4: t -= .5         # skin sunk over the opening before the eye
    if sf and 3 < z < 10 and y < -2.4 and (z * .9 + y) % 4.6 < .9: t -= .4                             # folds of the cheek
    return co.face(T(t), x, y, z, v)
