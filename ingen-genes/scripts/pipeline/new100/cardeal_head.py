"""InGen Genes, head of the cardinal, sculpted on its own at 3.4 times the size and joined to the neck afterwards. 1 unit = 0.23 cm.
Outline measured on three outlines of phylopic.org (public domain). Fact (Wikipedia): tall pointed crest that lies back over the nape, short cone of a bill, as deep as it is long, for cracking seeds; black mask of the male round bill and chin; the desert cardinal has a stubby yellow bill curved like that of a parrot."""
from ave_head import *
UP = [(-5.0, 3.2, -4.4, 3.9), (-1.6, 5.2, -5.0, 4.9), (2.4, 5.0, -4.6, 4.5), (5.4, 2.6, -3.4, 3.2)]
BILL = [(5.0, 2.4, -1.8, 2.5), (7.8, 1.5, -1.8, 1.9), (10.4, -.5, -2.3, .8)]
LO = [(0, -2.8, -4.6, 3.2), (4.8, -1.9, -4.4, 2.5), (7.4, -1.9, -3.7, 1.8), (9.6, -2.2, -2.9, .8)]


def extra():
    return [box("cr0", (6, 4, 8), (0, 5.2, -.4), (22, 0, 0), "crest", n=0), box("cr1", (4, 5, 7), (0, 7.4, -2.8), (34, 0, 0), "crest", n=1), box("cr2", (3, 4, 6), (0, 9.6, -5.2), (42, 0, 0), "crest", n=2), box("cr3", (1, 3, 5), (0, 11.4, -7.8), (46, 0, 0), "crest", n=3)]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role; mask = (z > 4.0 - .5 * max(0, -y - 1) and y < 3.4) or y < -3.2 and z > 1.0
    if r == "crest":
        k = 3.4 + (.7 if face == "top" else 0) + (rnd(i // 2, j // 2, c.n) - .5) * 1.3; q = co.CREST[max(0, min(6, round(k)))]; return q if co.f or c.n > 0 or not co.male else mix(co.ramp[3], q, .6)
    if r == "hlid": return co.MASK if co.f and co.male else co.ramp[4]
    if r == "bill" or r == "hjaw" and z > 4.9:
        b = ((232, 84, 44) if co.male else (226, 104, 66)) if co.f else (232, 190, 92); return mul(b, 1.1 if face == "top" else .84 if r == "hjaw" else 1)
    if mask or r == "hjaw": return mul(co.MASK, 1 + (rnd(i, j, 3) - .5) * .25)
    if not co.f and co.male and math.hypot(x - 4.4, y - 1.2, z - 1.6) < 2.6: return co.RED[3]
    return co.ramp[max(0, min(6, round(3.7 + (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) * 1.4 - (.6 if y < -2 else 0))))]


HEAD = Head(3.4, UP, BILL, LO, ((2, 3, 3), (4.1, 1.2, 1.8), (0, 8, 0)), paint, hinge=(0, -.5, .3), extra=extra, lid=.7)
