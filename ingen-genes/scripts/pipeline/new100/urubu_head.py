"""InGen Genes, head of the vulture, sculpted on its own at three times the size and joined to the neck afterwards. 1 unit = 0.52 cm.
Outline measured on phylopic.org, Coragyps atratus walking (public domain). Fact (Wikipedia): head and neck without feathers, the skin in folds; nostrils open right through the bill; bill hooked but weak, long and slim; brown eye. Black vulture: grey skin, dark bill with a pale tip; turkey vulture: red skin, ivory bill."""
from ave_head import *
UP = [(-6, 2.8, -4.2, 3.6), (-1.6, 4.8, -4.8, 4.6), (3, 4.6, -4.2, 4.2), (7.6, 2.9, -3.0, 2.7)]
BILL = [(6.8, 2.6, -1.9, 2.1), (11, 1.7, -1.8, 1.6), (15, 2.0, -1.9, 1.7), (17.6, .8, -2.0, 1.3)]
LO = [(0, -2.8, -4.8, 3.0), (5, -2.0, -4.0, 2.2), (11, -1.9, -3.3, 1.4), (15.6, -1.9, -3.0, 1.2)]


def extra():
    return [box("hook", (2, 4, 2), (0, -1.8, 17.4), (-10, 0, 0), "bill"), *pair("brow", (1, 1, 5), (4.1, 2.9, 3.4), (4, 8, -4), "hskin"), *pair("wart", (1, 2, 2), (3.7, -1.6, 4.6), (0, 14, 0), "hskin"),
            box("fold1", (8, 1, 3), (0, 3.2, -4.8), (-24, 0, 0), "hskin"), box("fold2", (7, 1, 2), (0, 1.4, -6.6), (-50, 0, 0), "hskin"), box("napeh", (6, 6, 3), (0, -1.2, -6.0), (-14, 0, 0), "hskin"), box("throat", (4, 3, 5), (0, -4.6, .2), (16, 0, 0), "hskin")]


def paint(co, H, c, face, i, j, x, y, z, w, nr, rw, rh):
    r = c.role; red = co.v == "desert"; N = co.NUDE[co.v]
    if r == "hlid": return N[3]
    if r == "bill" or r == "hjaw" and z > 6.8:
        if r == "bill" and z < 12.6:                                                                                      # soft skin over the root, with the open nostril
            if face in ("east", "west") and 9.0 < z < 11.2 and -.6 < y < 1.0: return (16, 12, 12)
            return mul(N[2] if red else (54, 53, 56), 1.12 if face == "top" else .96)
        k = max(0, min(1, (z - 12.4) / 2.6)); return mul(mix((66, 62, 60), (226, 216, 194), .55 + .45 * k if red else .75 * k), 1.08 if face == "top" else .86 if y < -2.6 else 1)
    if math.hypot(x - 4.2, y - 1.2, z - 3.4) < 2.0: return N[0]
    if math.hypot(x - 4.2, y - 1.2, z - 3.4) < 3.0 and r == "hs": return N[4]
    if r == "hskin" and (j + i // 3 + (z < 0)) % 3 == 0: return N[1] if y > -3 else N[0]
    if not red and y > 3 and z < 2 and rnd(i, j, 3) > .8: return co.ramp[1]
    return N[max(0, min(4, round(2.2 + (.8 if y > 2.6 else 0) - (.8 if y < -3 else 0) + (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) * 1.6)))]


HEAD = Head(3, UP, BILL, LO, ((2, 3, 3), (3.75, 1.2, 3.4), (0, 10, 0)), paint, hinge=(0, -.9, .2), extra=extra, lid=.8)
