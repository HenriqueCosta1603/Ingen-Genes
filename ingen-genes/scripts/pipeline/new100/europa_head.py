"""InGen Genes, head of the Europasaurus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Measured on the skull reconstruction by Marpmann et al. (2015, fig. 1; side, back and top view; only used to take measurements): 32 px of it = one third of a pixel.
Seen from above a wedge: broad at the back, narrow at the lips. Seen from the side a high round arch of bone over the nostrils, steep front, long low snout under it, eyes very large for the head (a trait of the young that the dwarf kept).
Guess: the fleshy nostril low on the front of its opening, the skin over the arch, lips, colours."""
from kit67 import *
from skin import *
from niger_head import tube
EYE = {(a, j): ch for j, r in enumerate((".iii.", "igppi", "ipppi", ".iss.")) for a, ch in enumerate(r) if ch != "."}
K = 3                                                              # thirds of a pixel (1.5 cm): x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-3, 3.4, -6.2, 5.2), (1.5, 6.0, -6.9, 5.7), (6, 6.5, -7.0, 5.0), (11, 7.3, -7.0, 4.3), (14.6, 6.4, -6.9, 3.6), (17.6, 2.2, -6.8, 3.2), (20.2, -1.6, -6.7, 2.9), (22.6, -3.2, -6.6, 2.6)]
LO = [(-1.5, -7.0, -9.6, 4.7), (4, -7.2, -11.2, 4.8), (10, -7.3, -10.6, 4.0), (17, -7.3, -11.0, 3.1), (21.6, -7.4, -10.8, 2.6)]
JAW = (0, -2.45, 0)                                                # hinge, in model pixels



def arc(key, y, F, h, half, role, d=4):
    """a narrow round front: one box and two small ones turned at the corners"""
    return [box(key, (round(2 * half - 2), h, d), (0, y, F - d / 2), (0, 0, 0), role), *pair(key + "c", (2, h, 4), (half - 1.05, y - .16, F - 2.45), (0, -26, 0), role)]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (7, 7, 5), (0, -1.2, -4.2), (-14, 0, 0), "hskin"),
        *arc("lip", -4.7, 23.9, 4, 3.2, "hlip"), *arc("peg", -7.5, 23.3, 2, 2.7, "hpeg", 2), *pair("spoon", (1, 2, 11), (3.0, -7.0, 14.6), (0, 9, 0), "hpeg"),
        *pair("lipside", (1, 2, 13), (3.55, -5.9, 14.4), (0, 9, 0), "hlip"),
        *pair("brow", (2, 2, 7), (4.7, 5.0, 5.8), (-2, 7, -24), "hbrow"), *pair("eye", (2, 4, 5), (5.05, 2.2, 6.2), (0, 7, 0), "heye"),
        *pair("cheek", (2, 5, 6), (5.1, -4.2, 1.8), (10, 6, 0), "hskin"), *pair("nos", (1, 2, 3), (2.95, -1.0, 19.4), (54, 8, 0), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.10 * k, .74, 2.07), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 6), (0, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.75, hs=.95, diag=0),
        *arc("jlip", -9.2 - o[1], 22.8 - o[0], 3, 2.8, "hjlip"),
        *arc("jpeg", -7.5 - o[1], 22.3 - o[0], 2, 2.4, "hpeg", 2), *pair("jspoon", (1, 2, 10), (2.6, -7.1 - o[1], 14.2 - o[0]), (0, 8, 0), "hpeg"),
        box("tongue", (3, 1, 12), (0, -7.2 - o[1], 11 - o[0]), (0, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -11.0; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (224, 212, 182) if i % 2 == 0 else (168, 148, 116)
    if r == "heye":
        if not sf: return co.face(ram[1], x, y, z, .7)
        e = EYE.get((a, j)); eye = co.eye; d = co.face(ram[1], x, y, z, .7)
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.8, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .45) if sf and (a, j) in ((1, 0), (1, 1)) else mix(co.face(T(2.6, .2), x, y, z, .7), ram[3], .14)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 2.6: return MOUTH
    if bone == "jaw" and face == "top" and r != "hjlip": return MOUTH if x < 1.8 else GUM if x < 2.6 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        edge = j == rh - 1 if r == "hlip" else j == 0 and c.key[:4] == "jlip"
        if face not in ("top", "bottom") and edge: return co.face(mix(T(2.4, .2), GUM, .16), x, y, z, v)                      # gum at the root of the teeth
        return co.face(T(2.7 + .3 * j if r == "hlip" and face not in ("top", "bottom") else 2.5 if r == "hlip" else 3.6, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 8: return mul(ram[1], .9)                                           # line of the mouth
        return co.face(T(3.7 if v > .2 else 4.6, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.2), (.40, 3.4), (.62, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - .8) ** 2 + (z + 1.2) ** 2 < 1.3: return mul(ram[0], .9)                          # ear
    if 6 < (y - 2.4) ** 2 + (z - 6.0) ** 2 < 14 and x > 3.6: t -= .45                              # soft shade round the eye, no colour
    if ((z - 14.2) / 3.3) ** 2 + ((y - 2.6 + .5 * (z - 14)) / 3.6) ** 2 < 1 and x > 1.6: t += -.55 if y > 2 else -.3   # skin sunk over the big opening of the nose
    if sf and 8 < z < 18 and y < -2 and (z * .9 + y) % 4.6 < .9: t -= .4                             # folds of the cheek
    return co.face(T(t), x, y, z, v)
