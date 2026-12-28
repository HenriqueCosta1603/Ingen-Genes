"""InGen Genes, head of the star-nosed mole, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Fact (ADW; Zenodo 6671950): 22 fleshy pink rays, eleven a side, 1-4 mm long, round two nostrils; a narrow rostrum; eyes small but open, no outer ear; weak lower jaw. Rays and nose are drawn a little larger than they are."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 6.0, -5.6, 6.2), (.4, 5.4, -5.2, 5.6), (5, 4.0, -4.4, 4.2), (9, 2.4, -3.4, 2.9)]
MUZ = [(8, 2.7, -3.5, 3.0), (11.6, 1.6, -2.4, 2.1), (14.6, 1.4, -1.8, 1.8)]
LO = [(1, -4.0, -6.0, 3.8), (6, -3.6, -5.4, 2.8), (9.4, -2.9, -4.2, 1.9), (11.6, -2.3, -3.3, 1.3)]
JAW = (0, -2.0, .6)
DISC = (0, -.2, 15.0)                                                                                                     # middle of the star
RAYS = 11


def ray(n):
    """angle from the top, how far it leans out, length"""
    a = 10 + 160 * n / (RAYS - 1); return a, (36 if n == 0 else 66 if n < 9 else 50), (4 if n in (0, 10) else 5 if n in (1, 8, 9) else 7)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.60, wb=.76), *tube("hm", MUZ, "hskin", diag=1, wt=.66, wb=.8),
        box("disc", (4, 4, 1), (0, DISC[1], DISC[2] - .1), (0, 0, 0), "disc"), box("disc2", (4, 4, 1), (0, DISC[1], DISC[2] - .4), (0, 0, 45), "disc", -.1),
        *pair("eye", (1, 1, 1), (3.55, 1.3, 6.6), (0, 24, 12), "heye", .1)], K))
    for s, k in (("l", 1), ("r", -1)):
        for g, rays in enumerate((range(0, 4), range(4, 8), range(8, 11)), 1):
            mid = math.radians(sum(ray(n)[0] for n in rays) / len(rays)); piv = (1.7 * math.sin(mid) * k, DISC[1] + 1.7 * math.cos(mid), DISC[2]); out = []
            for n in rays:
                a, lean, L = ray(n); a, lean = math.radians(a), math.radians(lean); d = (math.sin(lean) * math.sin(a) * k, math.sin(lean) * math.cos(a), math.cos(lean)); o = (2.0 * math.sin(a) * k, DISC[1] + 2.0 * math.cos(a), DISC[2])
                out.append(box(f"{s}ray{n}", (1, 1, L), tuple(o[q] + d[q] * L / 2 - piv[q] for q in range(3)), (-math.degrees(math.asin(d[1])), math.degrees(math.atan2(d[0], d[2])), 0), "ray", -.05))
            m.add(f"{s}_star{g}", "head", tuple(v / K for v in piv), (0, 0, 0), fine(out, K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); pink = co.RAY[co.v]
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K
    if r == "ray": return mul(pink, (1.10 if face == "front" else .84 if face == "bottom" else .92 if (i + j) % 2 else 1.0))
    if r == "disc": return (92, 40, 48) if face == "front" and c.key == "disc" and j in (1, 2) and i in (0, 3) else mul(pink, .82 if face != "front" else .94)
    if r == "heye": return (8, 7, 8) if not (i == 0 and j == 0 and face == "top") else (60, 56, 60)
    if bone == "jaw" and face == "top" or bone == "head" and face == "bottom" and z > 5 and x < 2 and c.key[:2] in ("hs", "hm"): return MOUTH
    if z > 13.4: return mix(pink, co.RAMP[(co.v, 0)][3], .5)
    return co.fur(4.2 if bone == "jaw" else interp([(-5, 4.2), (-1, 3.2), (4, 2.2)], y), c, face, i, j, .8)
