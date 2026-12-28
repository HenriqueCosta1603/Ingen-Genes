"""InGen Genes, head of the mole-rats, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on phylopic.org 7a7d8226 (S. Traver) and c0fc2e77 (Heterocephalus), 5fcd5060 (J. Thorley, Fukomys), all CC0.
Fact (Wikipedia, ADW): the four incisors stand outside the lips, which close behind them, so that no earth gets into the mouth; they move one by one; eyes tiny, no outer ear, a pig's nose, stiff whiskers. Eyes drawn a little larger than they are."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 6.2, -5.4, 6.0), (1, 6.0, -5.6, 6.2), (6, 4.9, -5.0, 5.3)]
MUZ = [(5, 5.1, -4.8, 5.1), (8.6, 3.6, -3.8, 4.0), (11, 1.9, -2.8, 3.0)]
LO = [(1, -4.6, -7.2, 4.8), (5.6, -4.4, -7.0, 4.2), (8.6, -4.0, -6.2, 3.0)]
JAW = (0, -2.2, .4)


def add(m, parent, at, pitch):
    tooth = lambda key, h, y, z, rx, piv=(0, 0): [box(f"{key}{s}", (1, h, 1), (.62 * k, y - piv[1], z - piv[0]), (rx, 0, -3 * k), "fang", .08) for s, k in (("l", 1), ("r", -1))]
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.60, wb=.70), *tube("hm", MUZ, "hskin", diag=1, wt=.66, wb=.74),
        box("nose", (5, 3, 1), (0, .3, 11.3), (-10, 0, 0), "hnose"), *tooth("tup", 6, -4.6, 11.4, 10),
        *pair("jowl", (3, 6, 6), (4.6, -2.4, 3.6), (0, 8, 0), "hskin"),
        *pair("whisk", (1, 7, 7), (4.4, -.6, 9.6), (0, 62, 0), "whisk", -.45),
        *pair("eye", (2, 2, 2), (4.55, 2.0, 5.2), (0, 20, 14), "heye", -.1)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.12 * k, 1.0, 2.5), (0, 0, 0), fine([box(f"{s}_lid", (2, 2, 2), (0, 0, 0), (0, 20 * k, 14 * k), "hlid", -.1)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0), *tooth("tlo", 5, -5.6, 10.2, -24, j)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); fur = co.v == "desert"
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    if r == "fang": return mul((255, 244, 212), (1.0 if face == "front" else .90) * (1.0 if 0 < j else .9))
    if r == "whisk": return (((232, 214, 206) if not fur else (206, 196, 182)) if face in ("east", "west") and j in (2, 4) else None)
    if r == "hnose": return (118, 62, 60) if face == "front" and j == 1 and i in (1, 3) else mul((226, 158, 146) if not fur else (196, 142, 132), .92 + .1 * rnd(i, j))
    if r == "heye":
        if face not in ("east", "west", "front"): return co.skin_(2.6, bone, c, face, i, j, z)
        return (120, 116, 124) if face in ("east", "west") and j == 0 and i == (0 if face == "west" else rw - 1) else (14, 11, 13)
    if r == "hlid": return co.skin_(3.0, bone, c, face, i, j, z)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 5 and x < 3 and c.key[:2] in ("hs", "hm"): return MOUTH
    if fur:
        if y > 3.4 and x < 3.6 + 1.2 * rnd(int(z), 5) and -3.4 < z < 5.4: return mul((236, 230, 218), .92 + .08 * rnd(i, j, 7))                                # the white patch on the crown
        if z > 9.6: return mul((186, 142, 128), .95)
        return co.fur(4.2 if bone == "jaw" else 3.2 - .10 * y, c, face, i, j, .8)
    if math.hypot(y + .6, z + 1.6) < 1.1 and x > 4: return (142, 82, 78)                                                                                         # the hole of the ear
    ring = math.hypot(y - 1.8, z - 5.6)
    if 1.8 < ring < 3.0 and x > 3: return mul(co.bare(bone, c, face, i, j, z), .88)                                                                              # wrinkles round the eye
    if z > 8.6 and int(z) % 2 == 0 and y > -2: return mul(co.bare(bone, c, face, i, j, z), .87)                                                                # folds across the snout
    return co.bare(bone, c, face, i, j, z)
