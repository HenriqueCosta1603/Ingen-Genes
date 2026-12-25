"""InGen Genes, head of the Shunosaurus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Measured on the skull ZDM T5402 (Chatterjee & Zheng 2002: 495 mm long, 218 mm high, 170 mm wide): lower and lighter than that of a Camarasaurus, with a tapering snout, a small step above its blunt tip,
nostrils moved up and back to the level of the eye, both rows of teeth curved like the blades of garden shears, teeth between a peg and a spoon.
Guess: the fleshy nostril in front of the eye, lips, colours."""
from kit67 import *
from skin import *
from niger_head import tube
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}
K = 3                                                              # thirds of a pixel (1.9 cm): x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-4, 4.8, -5.6, 4.3), (2, 6.5, -5.9, 5.1), (8.5, 6.4, -5.8, 4.9), (14, 4.3, -5.5, 4.2), (19, 2.5, -5.2, 3.6), (23, 1.1, -5.0, 3.2), (26, -1.3, -5.0, 2.8)]
LO = [(-1.5, -5.6, -8.9, 4.3), (6, -6.2, -10.3, 4.4), (13, -6.4, -9.8, 3.8), (20, -6.0, -9.6, 3.2), (24.6, -5.7, -9.0, 2.7)]
JAW = (0, -2.0, 0)                                                 # hinge, in model pixels


G = 1.16                                                           # skin, lips and muscle on the bare skull


def tip(key, y, F, h, half, role, d=4):
    """narrow blunt front of the mouth: a straight edge at z = F and two short bevels"""
    return [box(key, (2 * half - 2.4, h, d), (0, y, F - d / 2), (0, 0, 0), role), *pair(key + "c", (3, h, 3), (half - 1.75, y - .12, F - 2.15), (0, 45, 0), role, -.02)]


def grow(cubes):
    """the head with its flesh on: everything G times as large; the eye keeps its texels"""
    for c in cubes:
        x, y, z = ((o + n / 2) * G for o, n in ((c.x, c.w), (c.y, c.h), (c.z, c.d)))
        if c.role not in ("heye", "hlid", "hpeg"): c.w, c.h, c.d = (max(1, round(n * G)) for n in (c.w, c.h, c.d))
        elif c.role == "hpeg": c.w, c.d = max(1, round(c.w * G)), max(1, round(c.d * G))
        c.x, c.y, c.z = x - c.w / 2, y - c.h / 2, z - c.d / 2
    return cubes


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine(grow([
        *tube("hs", UP, "hskin"), box("occ", (6, 8, 5), (0, -.4, -5.0), (-12, 0, 0), "hskin"),
        *tip("lip", -3.2, 26.9, 4, 3.3, "hlip"), *tip("peg", -5.7, 26.5, 2, 2.9, "hpeg", 3), *pair("spoon", (1, 2, 12), (3.35, -5.9, 17.4), (0, 4, 0), "hpeg"),
        *pair("lipside", (1, 2, 13), (3.95, -4.6, 16.4), (0, 4, 0), "hlip"),
        *pair("brow", (2, 2, 8), (4.0, 5.2, 7.2), (6, 6, -28), "hbrow"), *pair("eye", (2, 4, 4), (4.75, 2.4, 7.4), (0, 6, 0), "heye"),
        *pair("cheek", (2, 6, 7), (4.6, -3.4, 2.6), (10, 4, 0), "hskin"), *pair("nos", (3, 2, 5), (2.4, 4.0, 13.4), (24, 8, -20), "hnose"),
        box("step", (4, 1, 6), (0, 2.6, 21.2), (15, 0, 0), "hbrow")]), K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.16 * k, .93, 2.86), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", (0, JAW[1] * G, 0), (0, 0, 0), fine(grow([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.7, hs=.95, diag=0),
        *tip("jlip", -7.6 - o[1], 25.6 - o[0], 3, 2.9, "hjlip"), *tip("jpeg", -6.1 - o[1], 25.1 - o[0], 1, 2.5, "hpeg", 3), *pair("jspoon", (1, 2, 11), (2.8, -5.8 - o[1], 16.4 - o[0]), (0, 4, 0), "hpeg"),
        box("tongue", (3, 1, 13), (0, -6.1 - o[1], 12 - o[0]), (0, 0, 0), "tongue")]), K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K / G, (-q[1] / G + p[1]) * K, (-q[2] / G + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)                                       # noqa: E731
    top, bot = interp([(s[0], s[1]) for s in UP], z), -10; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg" and face in ("top", "bottom"): return (198, 184, 152)
    if r == "hpeg": return (222, 210, 180) if i % 2 == 0 else (164, 146, 114)
    if r == "heye":
        if not sf: return co.face(ram[1], x, y, z, .7)
        e = EYE.get((a, j)); eye = co.eye; d = co.face(ram[1], x, y, z, .7)
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.9, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .5) if sf and (a, j) in ((2, 0), (3, 0), (2, 1), (3, 1)) else co.face(T(2.4, .2), x, y, z, .8)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 3: return MOUTH
    if bone == "jaw" and face == "top" and r != "hjlip": return MOUTH if x < 2.0 else GUM if x < 2.9 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        if face not in ("top", "bottom") and (j == rh - 1 if r == "hlip" else j == 0 and c.key[:4] == "jlip"): return co.face(mix(T(2.4, .2), GUM, .16), x, y, z, v)
        return co.face(T(2.8 if r == "hlip" else 3.6, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 8: return mul(ram[1], .9)                                           # line of the mouth
        return co.face(T(3.7 if v > .2 else 4.6, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.2), (.40, 3.4), (.62, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 1.0) ** 2 + (z + .9) ** 2 < 1.3: return mul(ram[0], .9)                          # ear
    if 5 < (y - 2.4) ** 2 + (z - 7.4) ** 2 < 13 and x > 3.2: t -= .45                              # soft shade round the eye, no colour
    if sf and 10 < z < 20 and y < -2 and (z * .9 + y) % 4.6 < .9: t -= .35                           # folds of the cheek
    return co.face(T(t), x, y, z, v)
