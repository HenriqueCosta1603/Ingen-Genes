"""InGen Genes, head of the pigeon, sculpted on its own at 3.4 times the size and joined to the neck afterwards. 1 unit = 0.26 cm.
Outline measured on four outlines of phylopic.org (public domain). Fact (Wikipedia; Shapiro et al. 2013): small round head, slim bill with a white swollen cere at its root, orange eye with a grey ring; crested breeds carry the feathers of the nape turned upwards."""
from ave_head import *
UP = [(-5.2, 3.0, -3.8, 3.4), (-1.6, 4.9, -4.4, 4.3), (2.4, 4.7, -4.0, 4.0), (5.8, 2.0, -2.7, 2.4)]
BILL = [(5.0, 1.0, -1.4, 1.4), (9.0, .4, -1.3, 1.0), (12.0, -.4, -1.7, .7)]
LO = [(0, -2.4, -4.0, 2.6), (4.6, -1.5, -3.0, 1.7), (8, -1.4, -2.4, .9), (11.2, -1.6, -2.3, .6)]


def extra():
    fan = [box(f"cr{n}{s}", (3, 8 - n, 1), (k * 2.0 * n, 4.6 - .7 * n, -5.6 + .7 * n), (-14, -k * 20 * n, -k * 16 * n), "crest", .02, n=n) for n in (0, 1, 2) for s, k in ((("m", 1),) if n == 0 else (("l", 1), ("r", -1)))]
    return [*pair("cere", (2, 2, 3), (.7, 1.0, 6.6), (12, 8, 0), "cere"), box("napeh", (6, 5, 3), (0, -.8, -5.0), (-14, 0, 0), "hskin"), *fan]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role
    if r == "crest":
        if co.f: return None
        if j == 0 and i % 3 != 1: return None
        return mul(co.HOOD, 1.32 if j < 2 else 1.05 if i % 2 else .9)
    if r == "hlid": return mul(co.HOOD, 1.25)
    if r == "cere": return (228, 224, 220) if y > .6 else (206, 200, 198)
    if r == "bill" or r == "hjaw" and z > 5: return mul((58, 58, 66) if co.f else (206, 164, 146), 1.12 if face == "top" else .9 if y < -1.4 else 1)
    if math.hypot(x - 3.9, y - 1.4, z - 1.8) < 2.4 and r == "hs": return (150, 152, 158) if co.f else (222, 190, 178)
    return mul(co.HOOD, 1.0 + (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) * .22 + (.1 if y > 3 else 0) - (.08 if y < -3 else 0))


HEAD = Head(3.4, UP, BILL, LO, ((2, 3, 3), (3.5, 1.4, 1.8), (0, 6, 0)), paint, hinge=(0, -.5, .3), extra=extra, lid=.7)
