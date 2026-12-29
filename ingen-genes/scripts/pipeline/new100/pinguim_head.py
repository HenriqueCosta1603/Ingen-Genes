"""InGen Genes, head of the penguin, sculpted on its own at twice the size and joined to the neck afterwards. 1 unit = 0.76 cm.
Fact (Wikipedia; Australian Antarctic Program): Adelie penguin with an all black head, white ring round the eye, short brick-red bill feathered for half its length; Magellanic penguin with a white band from the eye round ear and chin that meets on the throat,
bare pink skin at the root of a heavier, hooked black bill with a grey bar."""
from ave_head import *
UP = [(-5.8, 2.8, -4.0, 3.2), (-2.4, 5.2, -4.8, 4.4), (1.8, 5.0, -4.4, 4.2), (5.4, 2.3, -3.0, 2.7)]
BILL = [(4.6, 1.8, -1.6, 1.8), (8.2, .8, -1.4, 1.5), (11.2, -.2, -1.3, 1.1), (12.6, -1.0, -1.6, .8)]
LO = [(0, -2.4, -4.4, 2.9), (4.4, -1.5, -3.2, 1.9), (8, -1.4, -2.7, 1.4), (11.2, -1.4, -2.2, 1.0)]


def extra(): return [box("napeh", (6, 6, 3), (0, -.6, -5.4), (-8, 0, 0), "hskin"), box("hook", (1, 2, 1), (0, -1.4, 12.9), (14, 0, 0), "nail", -.05), box("mg_ridge", (2, 1, 5), (0, 1.5, 8.2), (14, 0, 0), "ridge", -.05)]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role; n = rnd(i, j, sum(map(ord, c.key))); ad = co.v == "arctic"; f = .92 + .16 * n; baby = co.mood == "baby"
    if r in ("nail", "ridge", "bill") or r == "hjaw" and z > 4.8:
        if ad:
            if r == "ridge": return None
            if z < 8.4: return mul((62, 58, 58) if baby else (28, 28, 32), f)                                # feathers over half the bill
            return mul((58, 48, 46) if baby else (126, 54, 40) if co.male or n > .3 else (104, 48, 38), f)
        if not baby and 9.2 < z < 10.8 and r != "ridge": return mul((150, 148, 146), f)
        return mul((44, 42, 44), (1.2 if face == "top" else 1.0) * f)
    if baby: return mul((104, 98, 94) if ad else (120, 106, 92), f) if y > -2.5 or ad else mul((186, 176, 162), f)
    d = math.hypot(y - 1.7, (z - 2.2) * .95)
    B = co.ramp[1 if n < .5 else 2]
    if ad:
        if x > 2.4 and d < 2.9: return mul((236, 236, 232), f)                                                # the white ring
        return mul(B, 1.15 if y > 3.6 else 1)
    if x > 2 and z > 3.2 and y < 3.4 and y > .2 or r == "hlid": return mul((214, 142, 138), f)                 # bare skin before the eye
    band = -4.2 < z < -2.2 and y < 2.6 or 2.4 < y < 4.2 and -4.2 < z < 3.6 or y < -2.6 and z < 3.2                # white: over the eye, down behind the ear, under the chin; the cheek stays black
    if band and nr[2] > -.9 and x > .6: return mul((236, 234, 228), f)
    return mul(B, 1.12 if y > 3.8 else 1)


HEAD = Head(1.68, UP, BILL, LO, ((2, 3, 3), (3.8, 1.7, 2.2), (0, 8, 0)), paint, hinge=(0, -.8, .4), extra=extra, lid=.7)
