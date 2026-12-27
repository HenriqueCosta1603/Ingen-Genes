"""InGen Genes, head of the Homalocephale, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Length and jaws after the skull of Prenocephale in the skeletal by S. Hartman (skeletaldrawing.com), roof after the description of the only skull of Homalocephale (Maryanska and Osmolska 1974, Wikipedia): only to take measurements.
Fact: the roof is flat, wide and thick, its surface rough with pits, knobs in rows along the sides and the back; large round eye sockets under a heavy brow; small leaf-shaped teeth, some pointed ones in front.
Guess: the second layer of the roof in the male, fleshy cheeks, scales, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the beak; the row of the upper teeth is y -2.8
#      z, top, bottom, half width
UP = [(-3.4, 6.6, -3.6, 3.5), (1, 7.4, -4.2, 4.5), (6, 7.5, -3.8, 4.7), (11, 7.0, -3.2, 4.3), (15, 5.4, -2.9, 3.4), (19, 3.1, -2.6, 2.6), (22, 1.0, -2.9, 2.0)]
LO = [(-.6, -4.0, -6.7, 3.4), (5, -4.1, -7.2, 3.3), (11, -3.2, -6.7, 2.8), (17, -2.9, -6.0, 2.2), (20.4, -3.0, -5.1, 1.7)]
JK = dict(wt=.9, wb=.7, hs=.95, diag=0)
JAW = (0, -2.2, 1.3)
#       seen from the left, front to the left: a big round pupil
EYE = ("diiid", "igppi", "ipppi", "ipppi", "dsssd")


def add(m, parent, at, pitch):
    j = (JAW[2] * K, JAW[1] * K)
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("beak", (4, 4, 3), (0, -1.0, 21.8), (-22, 0, 0), "beak", -.04), box("hook", (3, 2, 2), (0, -3.3, 22.5), (-6, 0, 0), "beak", -.05),
        box("roof", (10, 2, 15), (0, 8.0, 4.0), (-2, 0, 0), "hcrown"), box("roof2", (7, 1, 5), (0, 7.3, 13.0), (15, 0, 0), "hcrown", .05), box("pm_roof", (8, 1, 12), (0, 9.4, 3.8), (-2, 0, 0), "hcrown", .04),
        *[c for i, (z, x, y, e) in enumerate(((-2.4, 5.0, 7.0, .12), (.6, 5.4, 7.2, .02), (3.6, 5.5, 7.4, .1), (6.6, 5.4, 7.5, 0), (9.4, 5.1, 7.5, .06))) for c in pair(f"knob{i}", (2, 2, 2), (x, y, z), (0, 0, -20 - 4 * (i % 2)), "knob", e - .1)],
        *[c for i, (x, y) in enumerate(((1.1, 7.6), (3.3, 7.2))) for c in pair(f"back{i}", (2, 2, 2), (x, y, -4.0), (-24, 0, 0), "knob", -.05 - .08 * i)],
        *pair("low0", (1, 2, 2), (4.4, 3.9, -.8), (0, 0, -10), "knob", -.1), *pair("low1", (1, 1, 2), (4.7, 2.2, 1.4), (0, 0, -10), "knob", -.05),
        *pair("brow", (1, 2, 6), (4.6, 6.2, 10.6), (10, 12, -8), "hbrow"), *[c for i, (z, y) in enumerate(((15.2, 4.8), (17.4, 3.4))) for c in pair(f"bump{i}", (1, 1, 1), (2.75 - .3 * i, y, z), (24, 10, 0), "knob", .05)],
        *pair("eye", (2, 5, 5), (3.6, 3.4, 10.4), (0, 9, 0), "heye"),
        *pair("cheek", (2, 6, 5), (3.6, -1.6, 2.4), (0, 3, 0), "hskin"),
        *pair("jowl", (1, 3, 6), (3.7, -3.3, 6.8), (0, 5, 0), "jowl"), *pair("jowl2", (1, 2, 5), (3.15, -3.0, 12.0), (3, 9, 0), "jowl"),       # cheeks: only the front half of the mouth opens to the side
        *pair("nos", (1, 2, 3), (2.15, .9, 19.2), (30, 8, 0), "hnose"),
        *pair("fang", (1, 1, 1), (1.7, -3.5, 19.6), (0, 0, 0), "tooth", 0), *pair("fang2", (1, 1, 1), (1.9, -3.4, 17.8), (0, 0, 0), "tooth", -.06),
        *[c for i, (z, x) in enumerate(((15.8, 2.6), (14.0, 2.8), (12.2, 3.0), (10.4, 3.15), (8.6, 3.3))) for c in pair(f"tooth{i}", (1, 1, 1), (x - 1.2, -3.3, z), (0, 0, 0), "tooth", -.08)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.32 * k, 1.7, 5.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbeak", (3, 2, 3), (0, -4.1 - j[1], 20.4 - j[0]), (-9, 0, 0), "beak", .06), box("jtip", (2, 1, 2), (0, -3.5 - j[1], 21.8 - j[0]), (-18, 0, 0), "beak"), box("tongue", (2, 1, 10), (0, -3.0 - j[1], 11 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((15.0, 2.2), (13.2, 2.35), (11.4, 2.5), (9.6, 2.6))) for c in pair(f"ltooth{i}", (1, 1, 1), (x - .7, -2.8 - j[1], z - j[0]), (0, 0, 0), "tooth", -.15)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; male = co.male
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    cap, pale, snout, shade = co.FACE[(co.v, int(male))]; throat = co.X[(co.v, int(male))][4]
    f = .94 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
    if r == "hcrown":                                                                                 # rough bone: pits and pale grains
        g = rnd(i, j, sum(map(ord, c.key))); base = mix(cap, ram[4], .10); return mul(base, .74 if g < .16 else 1.22 if g > .84 else 1.0 if (i + j) % 2 else .93)
    if r == "knob": return mul(mix(mix(cap, co.BEAK[co.v], .3), pale, .42 if male else .28), 1.14 if face == "top" else .8 if face == "bottom" else 1.0 if (i + j) % 2 else .92)
    if r == "tooth": return (226, 216, 190)
    if r == "beak": return mul(mix(co.BEAK[co.v], snout, .2 if y > .4 else 0), (1.16 if face == "top" else .84 if face == "bottom" else 1.0) * (.95 if (i + j) % 2 else 1.04))
    if r == "heye":
        if not sf: return mul(shade, .95)
        return {"i": co.eye, "p": (14, 12, 11), "g": mix(co.eye, (255, 250, 230), .75), "d": mul(shade, 1.0), "s": mul(co.eye, .72)}[EYE[min(4, j)][min(4, a)]]
    if r == "hlid": return mul(mix(shade, pale, .3), 1.02)
    if r == "hbrow": return mul(mix(cap, shade, .45), f * (1.18 if face == "top" else .92))
    if face == "bottom" and bone == "head" and z > 5: return MOUTH
    if r == "hnose": return mul(snout, .42) if sf and a in (0, 1) and j == 0 else mul(co.face(T, x, y, z, .5, f, r, face, sf, cap, pale, snout, shade), 1.0)
    if bone == "jaw":
        if face == "top" and z > 4: return MOUTH
        if z > 19.4: return mul(co.BEAK[co.v], f * (.86 if face == "bottom" else 1))
        return mul(mix(throat if y < -5.4 and z < 12 else pale, ram[6], .12), f * (.94 if face == "bottom" else 1))
    if r == "jowl": return mul(mix(pale, ram[4], .12), f)
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 3.5) / (top + 3.5)))
    return co.face(T, x, y, z, v, f, r, face, sf, cap, pale, snout, shade)
