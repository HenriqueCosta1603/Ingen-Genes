"""InGen Genes, head of the Camarasaurus, sculpted on its own at three times the size and joined to the neck afterwards (see niger_head.py).
Measured on the skull of C. lentus (digital model in Button et al. 2016) and the skeletal by S. Hartman: short, tall and square, a huge arched nostril opening in front of the eye, steep blunt snout, deep chin,
thick teeth like spoons along the whole edge of the mouth. Gums reached part of the way up the teeth (soft tissue on specimen SMA 0002, Wiersma & Sander 2017).
Guess: the fleshy nostril low on the front of its opening, the skin over the arch, lips, colours."""
from kit67 import *
from skin import *
from niger_head import tube, arc
EYE = {(a, j): ch for j, r in enumerate((".ii.", "igpi", "ippi", ".ss.")) for a, ch in enumerate(r) if ch != "."}
K = 3                                                              # thirds of a pixel (2.5 cm): x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-3, 5.4, -6.4, 4.7), (3, 7.7, -7.2, 5.6), (10, 7.9, -7.0, 5.5), (15.4, 6.4, -6.7, 4.8), (18.4, 2.4, -6.6, 4.6), (21.4, .6, -6.6, 4.4), (24.2, -2.0, -6.5, 4.0)]
LO = [(-1.5, -7.0, -10.6, 4.7), (6, -7.2, -12.2, 5.0), (13, -7.3, -12.0, 4.4), (19, -7.3, -13.2, 4.1), (22.4, -7.4, -12.6, 3.7)]
JAW = (0, -2.45, 0)                                                # hinge, in model pixels


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("occ", (6, 9, 5), (0, -.4, -4.6), (-12, 0, 0), "hskin"),
        *arc("lip", -4.6, 25.4, 4, 4.4, "hlip"), *arc("peg", -7.5, 24.7, 2, 4.0, "hpeg", 2), *pair("spoon", (1, 2, 11), (4.15, -7.0, 16.6), (0, -5, 0), "hpeg"),
        *pair("lipside", (1, 2, 13), (4.75, -5.9, 15.8), (0, -5, 0), "hlip"),
        *pair("brow", (2, 2, 9), (4.5, 6.4, 6.0), (4, 5, -26), "hbrow"), *pair("eye", (2, 4, 4), (5.15, 3.1, 6.6), (0, 4, 0), "heye"),
        *pair("cheek", (2, 7, 6), (5.0, -3.6, 2.8), (12, 4, 0), "hskin"),                          # the strongest jaw muscle of any sauropod
        *pair("nos", (2, 5, 7), (3.9, 1.6, 17.6), (48, 6, -8), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.14 * k, 1.03, 2.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 4 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.75, hs=.95, diag=0),
        *arc("jlip", -9.4 - o[1], 24.0 - o[0], 3, 4.0, "hjlip"), box("chin", (5, 3, 3), (0, -11.7 - o[1], 22.0 - o[0]), (8, 0, 0), "hjlip"),
        *arc("jpeg", -7.5 - o[1], 23.4 - o[0], 2, 3.5, "hpeg", 2), *pair("jspoon", (1, 2, 10), (3.5, -7.1 - o[1], 15.6 - o[0]), (0, -5, 0), "hpeg"),
        box("tongue", (4, 1, 13), (0, -7.2 - o[1], 11 - o[0]), (0, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -12.6; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg":
        n = i if face in ("front", "back", "north", "south") or sf else i
        return (224, 212, 182) if n % 2 == 0 else (168, 148, 116)
    if r == "heye":
        if not sf: return co.face(ram[1], x, y, z, .7)
        e = EYE.get((a, j)); eye = co.eye; d = co.face(ram[1], x, y, z, .7)
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "s": mul(eye, .76)}.get(e, mul(d, .8) if j == 0 else d)
    if r in ("hbrow", "hlid"): return co.face(T(1.8, .15), x, y, z, .9)
    if r == "hnose": return mul(ram[0], .45) if sf and (a, j) in ((4, 2), (5, 2), (4, 3), (5, 3), (3, 2)) else mix(co.face(T(2.6, .2), x, y, z, .7), ram[3], .22)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 3.6: return MOUTH
    if bone == "jaw" and face == "top" and r != "hjlip": return MOUTH if x < 2.6 else GUM if x < 3.6 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):
        edge = j == rh - 1 if r == "hlip" else j == 0 and c.key[:4] == "jlip"
        if face not in ("top", "bottom") and edge: return co.face(mix(T(2.4, .2), GUM, .16), x, y, z, v)                      # gum at the root of the teeth
        return co.face(T(2.7 + .3 * j if r == "hlip" and face not in ("top", "bottom") else 2.5 if r == "hlip" else 3.6, .3), x, y, z, v)
    if bone == "jaw":
        if sf and j == 0 and z > 9: return mul(ram[1], .9)                                           # line of the mouth
        return co.face(T(3.7 if v > .2 else 4.6, .25), x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.2), (.40, 3.4), (.62, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 1.6) ** 2 + (z + .8) ** 2 < 1.3: return mul(ram[0], .9)                          # ear
    if 5 < (y - 3.1) ** 2 + (z - 6.6) ** 2 < 14 and x > 3.6: t -= .45                              # soft shade round the eye, no colour
    if sf and 9 < z < 21 and y < -2 and (z * .9 + y) % 4.6 < .9: t -= .4                             # folds of the cheek
    return co.face(T(t), x, y, z, v)
