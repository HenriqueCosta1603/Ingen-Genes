"""InGen Genes, head of the robin, sculpted on its own at 2.55 times the size and joined to the neck afterwards. 1 unit = 0.22 cm.
Outline measured on one outline of phylopic.org (public domain). Fact (Wikipedia): round head that sits on the breast without a neck, thin dark bill, large black eye (it is up before the sun); orange face from the forehead to the breast, lined with bluish grey; the Tenerife robin has a white ring around the eye."""
from ave_head import *
UP = [(-6.4, 2.6, -4.6, 4.2), (-3.0, 5.2, -5.4, 5.3), (1.6, 5.6, -5.0, 5.0), (4.8, 3.2, -3.6, 3.4)]
BILL = [(4.4, .8, -.5, .8), (7.0, .5, -.5, .5), (9.2, .2, -.4, .3)]
LO = [(0, -2.6, -4.8, 3.3), (4.0, -1.0, -3.4, 2.0), (5.4, -.4, -1.4, .7), (8.2, -.4, -.9, .4)]


def extra(): return []


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
    if r == "bill" or r == "hjaw" and z > 4.4: return mul((58, 48, 46), 1.25 if face == "top" else .9)
    edge = 2.4 * z - 1.35 * abs(y - .4) + (.6 if y < -1 else 0)                                      # orange in front of a line from the brow past the ear to the neck
    ring = math.hypot(y - 1.0, z - 1.5)
    if not co.f and x > 3.0 and ring < 2.7: return (236, 232, 220)
    if r == "hlid": return co.ORANGE[2]
    if z > (-.6 if y < 1 else 1.0) and y < 3.6 or r == "hjaw": return co.ORANGE[max(0, min(4, round(2.0 + (n - .5) * 1.5 - (.6 if y < -2.6 else 0))))]
    if z > (-3.4 if y < 1.6 else -1.4) and y < 4.7 and nr[1] < .8: return mul(co.SLATE, 1 + (n - .5) * .16)
    return co.ramp[max(0, min(6, round(3.2 + nr[1] * .7 + (n - .5) * 1.3)))]


HEAD = Head(2.55, UP, BILL, LO, ((2, 3, 3), (4.4, 1.0, 1.6), (0, 8, 0)), paint, hinge=(0, -.4, .3), extra=extra, lid=.7)
