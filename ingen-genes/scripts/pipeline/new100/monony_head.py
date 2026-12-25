"""InGen Genes, head of the Mononykus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Of its skull only pieces are known; the shape follows the near relative Shuvuuia: skull about 11 cm long, a high round braincase, very large eyes, a long slim snout with weak jaws and tiny teeth far forward.
Guess: the horny tip, the long tongue, the ring of short stiff feathers round the face (an ear as large as that of a barn owl has been claimed), colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the tip of the snout; the tooth line is y -2.3
#      z, top, bottom, half width
UP = [(-3, 5.6, -1.6, 3.2), (1.5, 7.9, -2.2, 4.2), (6, 8.1, -2.3, 4.1), (10.5, 6.0, -2.3, 3.0), (15, 3.3, -2.3, 2.1), (20, 1.4, -2.3, 1.6), (24.6, .1, -2.3, 1.2), (28, -1.0, -2.3, .8)]
LO = [(-1, -2.3, -5.3, 3.6), (6, -2.4, -5.2, 2.7), (13, -2.4, -4.3, 1.8), (20, -2.4, -3.8, 1.3), (27, -2.4, -3.4, .8)]
JK = dict(wt=.86, wb=.62, hs=.80, diag=0)
JAW = (0, -1.2, .1)
EYE = (".iiii.", "igpppi", "ippppi", "ippppi", "dippid", ".ssss.")


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), box("tip", (1, 1, 4), (0, -1.55, 27.6), (12, 0, 0), "hhorn", .16),
        box("down0", (4, 2, 5), (0, 7.4, 8.8), (22, 0, 0), "hdown", -.04), box("down1", (6, 2, 6), (0, 8.1, 4.6), (2, 0, 0), "hdown"), box("down2", (6, 3, 6), (0, 7.2, -.4), (-20, 0, 0), "hdown", -.03), box("down3", (5, 4, 6), (0, 4.6, -4.0), (-42, 0, 0), "hdown", -.05),
        # the rim of the face: three short plates on each side, a little away from the head
        *pair("rim0", (1, 5, 3), (3.75, 5.7, 1.6), (-24, -20, 10), "hrim", -.03), *pair("rim1", (1, 5, 3), (4.1, 1.7, .4), (4, -20, 0), "hrim"), *pair("rim2", (1, 4, 3), (3.65, -1.9, 1.0), (32, -18, -8), "hrim", -.05),
        *pair("cheek", (2, 4, 6), (3.0, -1.2, 3.2), (0, 6, 0), "hskin"), *pair("brow", (1, 1, 7), (3.75, 6.9, 7.0), (10, 10, -14), "hbrow"), *pair("eye", (2, 6, 6), (3.15, 3.3, 7.0), (0, 11, 0), "heye"),
        *[c for i, (z, x) in enumerate(((25.4, .85), (23.8, 1.05), (22.2, 1.2), (20.6, 1.35))) for c in pair(f"tooth{i}", (1, 1, 1), (x - .1, -2.35, z), (-8, 0, 0), "tooth", -.28)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.24 * k, 1.65, 3.5), (0, 0, 0), fine([box(f"{s}_lid", (2, 6, 7), (0, 0, 0), (0, 11 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([*tube("hj", LO, "hjaw", j, **JK), box("beard", (3, 2, 5), (0, -4.9 - j[1], 1.0 - j[0]), (14, 0, 0), "hbeard", -.05)], K))
    m.add("tongue", "jaw", (0, (-2.75 - j[1]) / K, (4 - j[0]) / K), (0, 0, 0), fine([box("tongue", (1, 1, 21), (0, 0, 10.5), (0, 0, 0), "tongue", -.16)], K))      # slides out of the mouth in the clips


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    mask, pale, snout, rim = co.FACE[(co.v, int(co.male))]; f = .94 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return mul((206, 112, 116), 1.06 if (i + j) % 3 else .92)
    if r == "tooth": return (236, 229, 210)
    if r == "hhorn": return mul(mix(snout, (60, 52, 48), .5), f)
    if r == "heye":
        if not sf: return mul(mask, .95)
        return (250, 244, 228) if (a, j) == (1, 1) else {"i": co.eye, "p": (15, 12, 11), "g": (15, 12, 11), "d": mul(co.eye, .84), "s": mul(co.eye, .72), ".": mul(mask, 1.05)}[EYE[j][a]]
    if r == "hlid": return mul(mix(mask, snout, .3), 1.02)
    if r == "hbrow": return mul(pale if co.v == "forest" else mix(ram[1], mask, .5), f)
    if r == "hrim": return mul(mix(rim, pale, .55 if nz > .6 else 0), .88 if j % 2 else 1.04)
    if r == "hdown": return mul(mix(ram[1], ram[3], .5 if nz < .2 else .15), .9 if (i if face == "top" else j) % 2 else 1.04)
    if r == "hbeard": return mul(pale, .93 if i % 2 else 1.02)
    if face == "bottom" and bone == "head" and z > 4: return MOUTH
    if bone == "head" and sf and 22.0 < z < 24.4 and -1.2 < y < -.1: return mul(snout, .45)               # nostril
    if bone == "jaw": return MOUTH if face == "top" and z > 3 else mul(mix(pale, snout, max(0, min(1, (z - 12) / 4))), f * (.9 if j == 0 and sf else .97 if face == "bottom" else 1))
    n = rnd(math.floor(z), math.floor(y), 2) - .5; k = max(0, min(1, (z - 13.5 + n) / 4))
    hi = interp([(-2, 4.2), (4, 4.6), (10, 4.2), (16, 1.6)], z)                                          # stripe from the nape through the eye to the snout
    if co.v != "arctic" and -2 < z < 17 and hi - 2.6 + .4 * n < y < hi + .4 * n and x > 1.0 and co.v == "forest" or co.v == "desert" and 9 < z < 14 and y < 4.4: return mul(mask if co.v == "forest" else mix(pale, snout, (z - 9) / 5), f)
    if co.v == "arctic" and 9 < z < 13 and 1 < y < 4: return mul(mix(pale, mask, .7), f)                  # tear mark
    if k > 0: return mul(mix(pale, snout, k), f * (1.02 if y > .4 else .95))
    return mul(pale if y < hi else mix(ram[1], ram[2], .4 if (math.floor(z) + math.floor(x)) % 2 else 0), f)
