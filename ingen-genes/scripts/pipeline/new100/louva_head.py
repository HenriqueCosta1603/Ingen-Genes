"""InGen Genes, head of the mantis shrimps, sculpted on its own at twice the size and joined to the body afterwards (see niger_head.py).
Fact: two eyes on stalks that move each on its own, cut in two by a band of six rows of facets; two feelers that split in three; an oval paddle with a fringe at each side (antennal scale); a small pointed plate between the eyes."""
from kit67 import *
from skin import *
K = 2


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([
        box("hd1", (10, 8, 8), (0, -2, 2), (0, 0, 0), "hskin"), box("hd2", (7, 6, 6), (0, -1, 6.4), (0, 0, 0), "hskin", .05), box("rost", (6, 2, 7), (0, 3.4, 5), (8, 0, 0), "rost"), box("rost2", (2, 2, 4), (0, 2.9, 9.4), (10, 0, 0), "rost", -.1),
        *pair("jaw", (3, 6, 4), (2.2, -6.4, 5.4), (-16, 0, 8), "mouth"), *pair("mxp", (2, 7, 2), (4.4, -7.4, 6.8), (-26, 0, 14), "mxp"), *pair("mxq", (2, 5, 3), (3.8, -10.6, 9.4), (30, 0, 6), "mxp", .1)], K))
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_eye", "head", (1.7 * k, .6, 4.0), EYE(k), fine([box(f"{s}_st", (3, 5, 3), (0, 2, 0), (0, 0, 0), "stalk"), box(f"{s}_e1", (5, 7, 6), (0, 6.6, .8), (0, 0, 0), "eye"), box(f"{s}_e2", (6, 5, 5), (0, 6.6, .8), (0, 0, 0), "eye", .05), box(f"{s}_e3", (4, 5, 7), (0, 6.6, .9), (0, 0, 0), "eye", .05)], K))
        m.add(f"{s}_ant", "head", (1.2 * k, -1.2, 5.2), (-8, -k * 14, 0), fine([box(f"{s}_a0", (2, 2, 8), (0, 0, 3.4), (0, 0, 0), "antb"),
            box(f"{s}_a1", (1, 1, 15), (.3 * k, 2.6, 13.4), (-22, k * 4, 0), "ant"), box(f"{s}_a2", (1, 1, 15), (1.9 * k, .4, 14), (-3, -k * 12, 0), "ant"), box(f"{s}_a3", (1, 1, 11), (.4 * k, -1.2, 12), (13, 0, 0), "ant")], K))
        m.add(f"{s}_scale", "head", (2.6 * k, -1.8, 3.4), (4, -k * 52, 0), fine([box(f"{s}_sb", (3, 3, 5), (0, 0, 1.6), (0, 0, 0), "antb"), box(f"{s}_sc", (8, 1, 13), (0, 0, 9.4), (0, 0, k * 26), "scale")], K))


def EYE(k): return (26, 0, k * 30)


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, (x, y, z), nr = co.place(bone, c, face, i, j, rw, rh); n = rnd(i, j, sum(map(ord, c.key)))
    if r == "eye":
        side = face not in ("top", "bottom")
        if not side: return mul(co.EYEC[0], .92 + .16 * n)
        v = ny * c.h - c.h / 2
        if abs(v) < .6: return mix(co.EYEC[1], (255, 255, 255), .25 * (i % 2))                                                             # the band
        if face == "front" and abs(nx - .5) < .5 / rw + .02 and 1 < abs(v) < 2.6: return (16, 12, 22)                                        # the dark spot that seems to look at you, once above and once below the band
        return mul(co.EYEC[0], (1.12 if v < 0 else .86) * (.94 + .12 * n))
    if r == "stalk": return mul(co.EYEC[2], .9 + .2 * n)
    if r == "antb": return mul(co.LIMB[co.v][1], .85 + .2 * n)
    if r == "ant": return mul(co.LIMB[co.v][2], 1.1 if (i + j) % 4 else .7)
    if r == "scale":
        e = min(i, rw - 1 - i) if face in ("top", "bottom") else 0; tip = nz > .86 or nz < .1
        if face in ("top", "bottom") and ((tip and e < 2) or (e == 0 and nz > .78)): return None
        a, b = co.SCALEC[co.v]; edge = e == 0 or nz > .88
        return mul(b if edge else a, (.8 if edge and (i + j) % 2 else 1) * (.94 + .12 * n))
    if r in ("mouth", "mxp"): return mul(co.LIMB[co.v][0], (.62 if r == "mouth" else .8) + .3 * n)
    return co.shell(2.2 if r == "rost" else 3.0, x, y, z, i, j, c, face)
