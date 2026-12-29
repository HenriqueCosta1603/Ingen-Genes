"""InGen Genes, head of the hummingbird, sculpted on its own at 2.6 times the size and joined to the neck afterwards. 1 unit = 0.12 cm.
Outline measured on three outlines of phylopic.org (public domain). Fact (Wikipedia): bill as thin as a needle, 2 cm long, straight in the ruby-throated, slightly bent down in the swallow-tailed hummingbird; ruby throat of the male that looks black from most sides; small white spot behind the eye."""
from ave_head import *
UP = [(-5.2, 2.4, -3.8, 3.5), (-2.0, 4.6, -4.6, 4.5), (2.0, 4.6, -4.2, 4.1), (5.6, 1.8, -2.4, 2.2)]
BILL = [(4.6, .9, -.9, 1.3), (7.0, .5, -.5, .7)]
LO = [(0, -2.4, -4.4, 2.9), (4.4, -1.0, -3.0, 1.6), (6.0, -.6, -1.2, .6)]


def extra(): return [box("needle", (1, 1, 7), (0, .1, 9.6), (2, 0, 0), "needle", -.12), box("needle2", (1, 1, 7), (0, -.3, 16.0), (5, 0, 0), "needle", -.2)]
def jawextra(): return [box("under", (1, 1, 12), (0, -.2, 11.5), (2, 0, 0), "needle", -.26)]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role; n = rnd(i, j, sum(map(ord, c.key))); sheen = co.mood == "sheen"
    if r in ("bill", "needle") or r == "hjaw" and z > 4.6: return None if sheen else mul((40, 34, 34), 1.3 if face == "top" else 1)
    if r == "hlid": return None if sheen else co.GREEN[2]
    throat = r == "hjaw" or y < -1.0 - .22 * max(0, -z) and z > -3.6
    if math.hypot(y - 1.4, z + 1.8) < 1.0 and x > 2.6: return None if sheen else (232, 230, 220)
    if co.f:
        if throat:
            if not co.male: return None if sheen else mul((226, 224, 214), .9 if n > .8 else 1)
            if y < -.4 and y > -1.6 and z > 1 or r == "hjaw" and z > 3.6: return None if sheen else (24, 20, 24)              # velvety black chin
            return ((255, 40, 60) if n > .3 else (255, 96, 48)) if sheen else mul((66, 14, 24), .85 + .4 * n)
        return co.glint(n) if sheen else co.GREEN[max(0, min(6, round(3 + nr[1] * .8 + (n - .5) * 1.6)))]
    return co.glint(n, True) if sheen else co.BLUE[max(0, min(6, round(3 + nr[1] * .8 + (n - .5) * 1.6 - (0 if co.male else .5))))]


HEAD = Head(2.6, UP, BILL, LO, ((2, 3, 3), (3.7, .8, 1.6), (0, 8, 0)), paint, hinge=(0, -.3, .3), extra=extra, jawextra=jawextra, lid=.6)
