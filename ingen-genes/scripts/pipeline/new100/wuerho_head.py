"""InGen Genes, head of the Wuerhosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
No skull of it is known. Outline after its nearest relative, the Stegosaurus (skull of NHMUK PV R36730 in Maidment, Brassey & Barrett 2015, only to take measurements): long and narrow, a long low snout
with a bare horny beak, eye far back. Fact in that relative: small bones in the skin of the throat. Guess: that this one had them too, cheeks, colours."""
from kit67 import *
from skin import *
from niger_head import tube
from tuo_head import texel as texel_
K = 2                                                              # half pixels: x, y up, z towards the beak
UP = [(-4, 3.4, -3.4, 3.4), (1, 4.2, -3.8, 4.1), (5.5, 4.0, -3.5, 3.8), (10.5, 2.9, -3.0, 2.8), (16, 1.9, -2.7, 2.1), (20.4, .9, -2.7, 1.8)]
LO = [(-1, -3.4, -6.4, 3.1), (5, -3.4, -6.6, 3.3), (12, -2.9, -5.2, 2.4), (18.6, -3.0, -4.7, 1.7)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.5, .4)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("bill", (3, 3, 4), (0, -1.1, 21.2), (6, 0, 0), "hbill"), *pair("billc", (1, 2, 5), (1.42, -1.5, 19.9), (0, 13, 0), "hbill", .03), box("roof", (3, 2, 5), (0, .5, 19.6), (14, 0, 0), "hskin"), box("hook", (2, 1, 2), (0, -2.8, 22.2), (0, 0, 0), "hrim"),
        *pair("brow", (2, 1, 5), (3.3, 3.7, 6.2), (10, 10, -22), "hbrow"), *pair("browb", (2, 1, 3), (3.5, 4.0, 2.4), (-6, -4, -22), "hbrow"),
        *pair("eye", (2, 4, 4), (3.75, .9, 4.6), (0, 8, 0), "heye"),
        *pair("cheek", (1, 3, 9), (3.15, -2.5, 8.6), (-3, 9, 0), "hskin"), *pair("jug", (1, 4, 4), (4.0, -2.0, .9), (0, -4, 0), "hskin"), *pair("nos", (1, 2, 4), (1.75, .5, 17.2), (12, 6, -10), "hnose")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.70 * k / 1.25, .45, 2.3), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbill", (3, 2, 5), (0, -4.0 - j[1], 19.4 - j[0]), (-3, 0, 0), "hjbill"), *pair("teeth", (1, 1, 7), (2.1, -2.9 - j[1], 9.4 - j[0]), (0, 9, 0), "hpeg"),
        *pair("throat", (2, 1, 6), (1.2, -6.7 - j[1], 2.2 - j[0]), (0, 0, 8), "hgular", .04), box("tongue", (2, 1, 9), (0, -2.5 - j[1], 10.4 - j[0]), (-2, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    if c.role == "hgular": return mul(co.X[1], 1.0 if (i // 2 + j // 2) % 2 else .80)                     # little bones in the skin of the throat
    return texel_(co, bone, c, face, i, j, rw, rh)
