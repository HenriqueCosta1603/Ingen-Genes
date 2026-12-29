"""InGen Genes, head of the electric eels, sculpted on its own at twice the size and joined to the trunk afterwards.
Fact (de Santana et al. 2019): skull flat and wide, seen from below egg-shaped in E. voltai; deep and narrow in E. varii. Lower jaw stands out a little, the mouth opens upwards; tiny eyes; short nostril tubes at the edge of the lip; rows of pits (electric sense) over the whole head.
va_ and vo_ cubes exist on one race only."""
from kit67 import *
from skin import *
from niger_head import tube
import peixe as PX
K = 2; AT = 13.0; JAW = (1.0, -.8)
UP = dict(va=[(-2, 4.1, -.7, 3.9), (4, 4.0, -.7, 3.7), (8.6, 2.9, -.6, 3.1), (11.4, 1.3, -.3, 2.0)], vo=[(-2, 3.9, -.7, 4.1), (4, 3.1, -.7, 4.7), (9, 2.0, -.6, 4.3), (12.2, .8, -.3, 2.9)])
LO = dict(va=[(-1.6, -.6, -4.3, 3.7), (5, -.7, -4.0, 3.5), (9.4, -.6, -2.9, 2.9), (12.2, .1, -1.5, 1.8)], vo=[(-1.6, -.6, -4.1, 3.9), (5, -.7, -3.6, 4.5), (9.8, -.6, -2.6, 4.1), (13.0, .1, -1.4, 2.7)])
EYE = dict(va=(3.0, 2.25, 7.4), vo=(4.15, 1.5, 7.6))
big = lambda P: [tuple(v * K for v in p) for p in P]


def add(m, parent, at):
    m.add("head", parent, at, (0, 0, 0), fine([c for r in ("va", "vo") for c in (*PX.stagger(tube(f"{r}_hd", big(UP[r]), "hskin", diag=2, wt=.62, wb=.95, hs=.6), f"{r}_hd", .06, .05), box(f"{r}_roof", (int(UP[r][1][3] * 2.6), 1, 17), (0, -1.6, 11), (0, 0, 0), "mouth"),
        *pair(f"{r}_eye", (2, 2, 2), tuple(v * K for v in EYE[r]), (0, 10, -30), "heye", .1), *pair(f"{r}_nos", (1, 1, 2), ((1.5 if r == "va" else 2.1) * K, .5 * K, (11.6 if r == "va" else 12.3) * K), (-10, 12, 0), "nos", .1))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.6 * k, 1.7, 7.5), (0, 0, 0), fine([box(f"{s}_lid", (2, 2, 2), (0, 0, 0), (0, 10 * k, -30 * k), "hlid", .3)], K))
    o = (JAW[0] * K, JAW[1] * K)
    m.add("jaw", "head", (0, JAW[1], JAW[0]), (0, 0, 0), fine([c for r in ("va", "vo") for c in (*PX.stagger(tube(f"{r}_hj", big(LO[r]), "hjaw", o, wt=.95, wb=.6, hs=.8, diag=1), f"{r}_hj", .07), box(f"{r}_floor", (int(LO[r][1][3] * 2.8), 1, 16), (0, .5, 9), (0, 0, 0), "mouth", .1))], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; _, q, (x, y, z), nr = co.place(bone, c, face, i, j, rw, rh); n = rnd(i, j, sum(map(ord, c.key)))
    if r == "mouth": return mul((196, 104, 78), .85 + .2 * n)
    if r == "nos": return mul((206, 138, 84), .9 + .15 * n)
    if r == "heye":
        if face not in ("east", "west", "top"): return co.ramp[1]
        return (128, 158, 178) if j == 0 and i == (0 if face == "east" else rw - 1) else (20, 26, 38) if j else (34, 48, 66)
    if r == "hlid": return mul(co.ramp[2], .92 + .1 * n)
    if r == "hjaw" and nr[1] > .6: return mul((196, 104, 78), .85 + .2 * n)
    if r == "hskin" and nr[1] < -.75 and abs(x) < 3: return mul((196, 104, 78), .8 + .2 * n)
    return co.hide(x, y, z, nr, c, face, i, j, n, True)
