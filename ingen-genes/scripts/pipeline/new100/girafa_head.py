"""InGen Genes, head of the giraffes, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py). 1 half pixel = 2.5 cm in the cow.
Outline measured on phylopic.org a0b3548c (S. Traver, public domain). Fact: long narrow muzzle with a mobile upper lip, very large dark eyes with long lashes at the sides, ossicones covered with skin (bull: thick, bald, knobbed; cow: thin with black tufts),
a bump of bone in the middle of the forehead of old bulls, leaf-shaped ears that stand out sideways, a dark tongue 45 cm long that wraps round twigs."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2
#        z, top, bottom, half width
UP = [(-4, 4.8, -5.6, 3.8), (3, 6.8, -6.4, 5.0), (9, 7.4, -6.6, 5.5), (14, 6.4, -5.6, 5.0), (18.5, 2.6, -5.0, 3.7), (23, -.8, -5.6, 3.0), (27.5, -3.2, -7.0, 2.8)]
LO = [(1, -5.0, -8.2, 3.6), (9, -5.4, -8.4, 3.2), (18, -5.0, -8.0, 2.2), (26, -6.6, -8.9, 2.0)]
JAW = (0, -2.6, 1.6)
EAR = (2.2, 2.0, .6)
TONGUE_ = (74, 58, 72)


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin", diag=3, wt=.62, wb=.8, hs=.62),
        box("lip", (5, 5, 4), (0, -5.4, 27.4), (10, 0, 0), "hlip"), *pair("nos", (2, 2, 4), (2.3, -3.5, 26.6), (24, 10, 0), "hnose"),
        *pair("cheek", (2, 7, 9), (4.9, -3.6, 5.5), (4, 0, 0), "hskin"),
        *pair("eye", (2, 4, 5), (5.0, 2.6, 12.4), (0, 12, 0), "heye"), *pair("brow", (3, 2, 7), (4.7, 6.0, 11.8), (10, 12, -14), "hbrow"), *pair("lash", (2, 1, 5), (6.0, 5.0, 12.6), (6, 12, 24), "hlash"),
        *pair("vb_m_oss", (3, 8, 3), (2.7, 10.4, 3.6), (-22, 0, -6), "hoss", .1), *pair("vb_m_knob", (3, 3, 3), (3.1, 14.2, 2.0), (-22, 0, -6), "hknob", .2),
        *pair("vb_f_oss", (2, 7, 2), (2.7, 9.8, 3.8), (-22, 0, -6), "hoss", .1), *pair("vb_f_tuft", (3, 3, 3), (3.1, 13.2, 2.4), (-22, 0, -6), "htuft"),
        box("vb_m_bump", (4, 4, 6), (0, 7.2, 13.0), (24, 0, 0), "hskin")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.5 * k, 1.3, 6.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 12 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, wt=.9, wb=.7, hs=.8, diag=0)], K))
    m.add("tongue", "jaw", (0, -.9, 4.4), (4, 0, 0), fine([box("tongue", (2, 1, 9), (0, 0, 4.0), (0, 0, 0), "tongue")], K))
    m.add("tongue_2", "tongue", (0, 0, 4.0), (0, 0, 0), fine([box("tongue_2", (2, 1, 8), (0, 0, 3.8), (0, 0, 0), "tongue", -.05)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_ear", "head", (EAR[0] * k, EAR[1], EAR[2]), (0, 0, 14 * k), fine([box(f"{s}_e1", (11, 5, 1), (k * 5.6, 0, 0), (0, 18 * k, 0), "ear")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; g = co.ground; sk = co.ramp
    L = lambda t: g[max(0, min(4, round(t + (rnd(i // 2, j // 2, len(c.key)) - .5) * .8)))]
    if r == "ear":
        if face not in ("front", "back"): return None
        u = nx if w[0] > 0 else 1 - nx; h = .5 * min(1, .55 + u * 1.6) if u < .5 else .5 * math.sqrt(max(0, 1 - ((u - .5) / .53) ** 2.2))
        if abs(ny - .5) > h: return None
        return L(3 if abs(ny - .5) > h - .2 else 1.2) if face == "front" else L(2.4)
    if r == "tongue": return mul(TONGUE_, 1.12 if (i + j) % 5 == 0 else 1)
    if r == "heye":
        if not sf: return mul(sk[1], .8)
        return {(3, 1): (222, 216, 204), (0, 0): mul(sk[1], .7), (4, 0): mul(sk[1], .7), (0, 3): mul(sk[1], .7), (4, 3): mul(sk[1], .7)}.get((a, j), co.eye if a in (0, 4) or j == 3 else (20, 14, 12))
    if r == "hlash": return (28, 20, 17)
    if r == "hlid": return mul(g[1], .85 if j < rh - 1 else .4)
    if r == "hoss": return mix(L(2.0), sk[2], .5) if ny > .45 else mul(sk[2], .8)
    if r == "hknob": return mul((44, 36, 32), 1.25 if face == "top" else 1) if ny < .6 else mul(sk[1], .9)
    if r == "htuft": return mul((34, 27, 24), 1.2 if (i + j) % 3 == 0 else 1)
    if r == "hnose": return (40, 30, 27) if sf and j == 1 and a > 1 else mul(g[1], .82)
    if r == "hlip": return mul(mix(g[1], (120, 98, 82), .55), 1.06 if (i // 2 + j) % 3 == 0 else 1)
    if bone == "jaw" and face == "top": return MOUTH
    if face == "bottom" and bone == "head" and z > 6 and c.key.startswith("hs"): return MOUTH
    if z > 21: return mul(mix(L(1.6), (138, 112, 92), min(1, (z - 21) / 5) * .55), .97)                              # grey-brown muzzle
    top = interp([(s[0], s[1]) for s in UP], z)
    e = math.hypot((z - 12.4) / 4.2, (y - 2.6) / 3.6)
    if e < 1.3: return mul(L(1.4), .86)                                                                               # soft shade round the eye
    if y > top - 2.4 and 4 < z: return mix(sk[3], L(1), .45 if co.male else .7)                                         # russet forehead, darker in the bull
    d, k = co.cell(x * 1.0, y, z, 4.6 if co.v == "desert" else 3.9)                                                      # small blotches on the cheek, none on the muzzle
    if z < 17 and d > (.8 if co.v == "desert" else .9) + .16 * max(0, z - 6) and k > .28: return mix(sk[3], sk[4], k)
    return L(3.0 if y < 0 else 2.4)
