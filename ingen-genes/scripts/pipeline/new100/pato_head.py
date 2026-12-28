"""InGen Genes, head of the duck, sculpted on its own at twice the size and joined to the neck afterwards. 1 unit = 0.52 cm.
Outline measured on three phylopic.org mallards (CC0), only to take measurements. Fact (Wikipedia, Mallard and Muscovy duck): bill 4.4-6.1 cm, flat and broad with a nail at the tip, the drake's yellow, the duck's orange and brown;
the wild muscovy drake has a dark red knob at the root of the bill, bare warty skin round the eye and a short crest on the nape, the female only traces of it."""
from ave_head import *
UP = [(-6.2, 2.8, -4.2, 3.4), (-2.2, 5.4, -5.0, 4.5), (2.4, 5.2, -4.6, 4.2), (6.2, 2.5, -3.2, 2.9)]
BILL = [(5.2, 2.0, -1.6, 1.9), (9.6, .3, -1.5, 2.1), (13.8, -.4, -1.5, 2.5), (15.6, -.8, -1.7, 1.7)]
LO = [(0, -2.6, -4.6, 3.0), (5, -1.6, -3.3, 2.1), (10, -1.5, -2.4, 1.9), (14.4, -1.5, -2.1, 2.1)]


def extra():
    return [box("nail", (2, 1, 2), (0, -.9, 15.2), (16, 0, 0), "nail", -.1), box("napeh", (6, 6, 3), (0, -.6, -6.0), (-10, 0, 0), "hskin"), box("mk_knob", (3, 3, 3), (0, 2.8, 6.4), (24, 0, 0), "knob"), *pair("mk_wart", (1, 3, 5), (3.5, .6, 4.4), (0, 14, 0), "knob", .1), *pair("mk_wart2", (1, 2, 3), (2.5, .2, 7.6), (0, 10, 0), "knob"),
            *[box(f"mk_cr{n}", (4 - n, 1, 5 - n), (0, 4.6 - 1.7 * n, -5.6 - .5 * n), (-24 - 22 * n, 0, 0), "crest", .02) for n in range(3)]]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role; n = rnd(i, j, sum(map(ord, c.key))); sheen = co.mood == "sheen"; mus = not co.f
    if r in ("knob", "crest"):
        if not mus or r == "knob" and not co.male and "wart" not in c.key: return None
        if r == "crest": return (None if j % 2 and n > .7 else co.glint(n)) if sheen else None if not co.male and "2" in c.key else mul(co.DARK[2], .8 + .5 * n)
        return None if sheen else mul((150, 34, 34) if n > .35 else (74, 26, 28), .85 + .3 * n) if co.male else mul((116, 40, 38), .8 + .3 * n)
    if r == "nail" or r == "bill" or r == "hjaw" and z > 5.8:
        if sheen: return None
        if mus: return (206, 150, 142) if 9 < z < 12 and n > .35 else mul((48, 40, 44), 1.2 if face == "top" else 1.0)
        if r == "nail": return (44, 40, 34)
        if co.male: return mul((206, 184, 62), 1.1 if face == "top" else .86 if y < -1.6 else 1.0)
        return mul((198, 112, 44), .95) if y < .1 + (n - .5) or n > .8 else (92, 66, 44)
    if co.f and co.male: return co.glint(n) if sheen else None if False else mul(co.GREEN[max(0, min(6, round(2.6 + (1.4 if y > 3 else 0) - (.8 if y < -3 else 0) + (n - .5) * 1.6)))], 1)
    if sheen: return co.glint(n) if mus and co.male and not (math.hypot(y - 1.4, z - 3.2) < 2.7 and x > 2.5) else None
    if mus:
        bare = co.male and math.hypot(y - 1.4, z - 3.2) < 2.7 and x > 2.5
        return mul((140, 40, 38), .8 + .4 * n) if bare else mul(co.DARK[1 if n < .6 else 2], 1.1 if co.male else 1.25) if co.male or n > .08 else (190, 186, 180)
    # the duck: dark crown and a dark line through the eye, buff brow, cheek and throat
    if r == "hlid": return (128, 98, 66)
    if y > 3.6 or abs(y - 1.5 - (z - 2) * -.06) < 1.0: return mul((70, 50, 36), .85 + .4 * n)
    return mul((178, 146, 104), .84 + .28 * n) if (i + j) % 2 or n > .3 else (120, 90, 62)


HEAD = Head(2.05, UP, BILL, LO, ((2, 3, 3), (3.9, 1.7, 2.4), (0, 8, 0)), paint, hinge=(0, -.8, .4), extra=extra, lid=.7)
