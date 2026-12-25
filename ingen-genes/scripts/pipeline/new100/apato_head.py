"""InGen Genes, head of the Apatosaurus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py). 1 cube of it = 2.7 cm.
After the skull CM 11162 (Berman & McIntosh 1978), some 65 cm long and tiny for the animal: long and low like that of a Diplodocus, wide at the back, narrow in the middle, the end of the snout broad and squared off;
teeth like pencils, only across the front; the openings of the nose in the bone lie high between the eyes, the fleshy nostrils sat near the tip of the snout (Witmer 2001).
Guess: lips, colours, that the head is an eighth larger here than in the skull, so that the face can be read."""
from kit67 import *
from skin import *
from niger_head import tube
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}
K = 3                                                              # thirds of a pixel (1.9 cm): x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-4, 4.4, -4.6, 4.2), (2, 6.2, -5.0, 5.0), (8.5, 6.0, -5.0, 4.4), (14, 4.4, -4.8, 3.6), (19, 2.9, -4.6, 3.4), (23.5, 1.5, -4.5, 3.8), (27.5, -1.0, -4.5, 4.1)]
LO = [(-1.5, -4.8, -7.8, 4.2), (6, -5.4, -8.9, 4.0), (13, -5.5, -8.4, 3.3), (20, -5.2, -8.2, 3.4), (25.8, -5.0, -7.8, 3.9)]
JAW = (0, -1.7, 0)                                                 # hinge, in model pixels


G = 1.0                                                            # skin, lips and muscle on the bare skull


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
        *tip("lip", -2.9, 28.5, 4, 4.7, "hlip"), *tip("peg", -5.2, 28.1, 2, 4.2, "hpeg", 3), *pair("spoon", (1, 2, 3), (3.75, -5.2, 24.4), (0, -6, 0), "hpeg"),
        *pair("lipside", (1, 2, 14), (3.7, -4.0, 17.2), (0, -2, 0), "hlip"),
        *pair("brow", (2, 2, 8), (4.0, 5.2, 7.2), (6, 6, -28), "hbrow"), *pair("eye", (2, 4, 4), (4.75, 2.4, 7.4), (0, 6, 0), "heye"),
        *pair("cheek", (2, 6, 7), (4.4, -2.8, 2.6), (10, 4, 0), "hskin"), *pair("nos", (2, 2, 4), (3.0, .5, 23.4), (16, -8, -10), "hnose"),
        box("step", (5, 1, 8), (0, 6.0, 9.6), (13, 0, 0), "hbrow")]), K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (.86 * k, .80, 2.47), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", (0, JAW[1] * G, 0), (0, 0, 0), fine(grow([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.7, hs=.95, diag=0),
        *tip("jlip", -6.7 - o[1], 27.2 - o[0], 3, 4.3, "hjlip"), *tip("jpeg", -5.3 - o[1], 26.7 - o[0], 1, 3.9, "hpeg", 3),
        box("tongue", (3, 1, 13), (0, -5.3 - o[1], 12 - o[0]), (0, 0, 0), "tongue")]), K))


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
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 3.2: return MOUTH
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
