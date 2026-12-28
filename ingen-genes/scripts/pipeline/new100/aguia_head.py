"""InGen Genes, head of the golden eagle, sculpted on its own at three times the size and joined to the neck afterwards. 1 unit = 0.7 cm.
Outline measured on phylopic.org b2b67 and b1c1 (public domain). Fact (Wikipedia, All About Birds): flat crown, a bony ridge that hangs over the eye, strong hooked bill, dark at the tip, blue grey at the base, yellow cere and gape that ends under the front of the eye; golden hackles from the crown down the nape."""
from ave_head import *
UP = [(-6, 3.4, -5.4, 4.6), (-1, 5.4, -5.8, 5.6), (4, 5.0, -4.8, 5.0), (8, 3.6, -3.6, 3.6)]
BILL = [(7.4, 3.0, -2.4, 2.5), (10.6, 2.9, -2.6, 2.2), (13.4, 1.4, -2.7, 1.6)]
LO = [(0, -3.4, -5.4, 3.8), (5, -2.6, -4.9, 3.0), (9, -2.5, -4.2, 1.9), (11.6, -2.5, -3.6, 1.3)]


def extra():
    return [box("hook", (2, 4, 2), (0, -1.9, 14.2), (-8, 0, 0), "bill"), box("hook2", (1, 2, 1), (0, -4.2, 14.2), (10, 0, 0), "bill"), *pair("brow", (2, 1, 6), (4.6, 3.1, 4.6), (6, 12, -6), "hbrow"), *pair("gape", (1, 1, 5), (2.9, -2.5, 6.6), (0, 14, 0), "gape"), box("napeh", (7, 4, 3), (0, .2, -6.4), (-26, 0, 0), "hskin")]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role; G = co.GOLD[co.v]
    if r == "gape": return (226, 178, 52)
    if r == "hbrow": return mul(co.ramp[1], 1.0)
    if r == "hlid": return mul(co.ramp[4], .9)
    if r == "bill" or r == "hjaw" and z > 7.4:
        if z < 9.4 and r == "bill": return (30, 26, 22) if face in ("east", "west") and 1.0 > y > -.4 and 8.4 < z else (232, 186, 58) if y > -1.4 or z < 8.6 else (240, 200, 84)                 # the cere with the nostril
        k = max(0, min(1, (z - 9.2) / 4.4)); return mul(mix((122, 130, 140), (34, 33, 37), min(1, k * 1.35)), 1.12 if face == "top" else .95 if y < -2 else 1)
    dark = math.hypot(x - 4.6, (y - .8) * 1.1, (z - 5.4) * .9) < 2.6 or z > 6.2 and y > -3                                                                                                       # dark round the eye and before it
    if dark: return mul(co.ramp[1], 1.0 + .12 * ((i + j) % 2))
    g = max(0, min(1, (2.2 - z) / 4 + (y + 1) / 9)); n = rnd(i // 2, j // 3, sum(map(ord, c.key))); lit = (j + i // 2) % 3 == 0
    base = co.ramp[2 if y > -2 else 1]; return mul(mix(base, G[1] if lit else G[0], min(1, g * (.75 + .5 * n))), .94 + .12 * n)


HEAD = Head(3, UP, BILL, LO, ((2, 3, 3), (4.35, 1.1, 5.0), (0, 14, 0)), paint, hinge=(0, -1.1, .3), extra=extra, lid=.9)
