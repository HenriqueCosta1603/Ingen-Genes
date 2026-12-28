"""InGen Genes, head of the crow, sculpted on its own at three times the size and joined to the neck afterwards. 1 unit = 0.52 cm.
Outline measured on phylopic.org 2172a, be215 and 5f73 (public domain). Fact (Wikipedia, All About Birds): stout straight black bill whose upper edge curves down at the tip, bristles over the nostrils up to its middle, flat forehead, dark brown eye."""
from ave_head import *
UP = [(-5.2, 3.0, -4.4, 3.8), (-1.4, 5.0, -4.8, 4.9), (3, 4.6, -4.2, 4.4), (6.8, 2.5, -2.9, 2.8)]
BILL = [(5.8, 2.0, -1.3, 1.6), (10, 1.9, -1.4, 1.4), (13.4, 1.0, -1.5, 1.0), (15.6, -.3, -1.9, .6)]
LO = [(0, -2.4, -4.4, 2.9), (5, -1.4, -3.3, 1.9), (10, -1.4, -2.8, 1.3), (14.4, -1.7, -2.3, .7)]


def extra(): return [box("bris", (2, 1, 4), (0, 2.2, 7.6), (8, 0, 0), "hskin"), *pair("bris2", (1, 1, 4), (1.4, 1.3, 7.8), (6, 4, 0), "hskin"), box("napeh", (6, 5, 3), (0, -.4, -5.4), (-20, 0, 0), "hskin"), box("throat", (3, 2, 4), (0, -4.2, .6), (14, 0, 0), "hskin")]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role
    if r == "hlid": return mul(co.BLACK[4], 1.0)
    if r == "bill" or r == "hjaw" and z > 5.8: return mul((44, 45, 52), 1.45 if face == "top" else 1.18 if y > .6 else .8 if y < -1.6 else 1.0)
    if math.hypot(x - 4.2, y - 1.2, z - 4.1) < 1.9: return co.BLACK[0]
    t = 2.3 + (1.5 if y > 3 else 0) + (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) * 1.5 + (.9 if (j + i // 2) % 3 == 0 else 0) - (.7 if y < -3 else 0); return co.BLACK[max(0, min(6, round(t)))]


HEAD = Head(3, UP, BILL, LO, ((2, 2, 2), (4.0, 1.3, 4.1), (0, 10, 0)), paint, hinge=(0, -.7, .3), extra=extra, lid=.7)
