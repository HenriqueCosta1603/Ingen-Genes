"""InGen Genes, head of the Heterodontosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured along the row of the upper teeth on the skeletal by S. Hartman (skeletaldrawing.com, SAM-PK-K1332, 2013, revised 2026) and on the skull in Sereno 2012 (ZooKeys 226, fig. 59), only to take measurements.
Fact: short, high and narrow, a steep face, very large eyes, a bony spur over the eye, a horny beak that hooks over the lower one, a boss that sticks out sideways under the eye,
jaw joint below the row of teeth; three small teeth on each side in front, the third a fang, and a much bigger tusk in the lower jaw that fits into a notch of the upper one; young ones have the tusks as well (Butler et al. 2008).
Guess: the tusk stays in sight with the mouth shut, the soft ridge on the snout of the male (Sereno 2012 drew one over the hollow of the snout), scales, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the beak; the row of the upper teeth is y -2.8
#      z, top, bottom, half width
UP = [(-3.4, 5.4, -3.8, 3.1), (1, 7.2, -4.2, 4.1), (6, 7.5, -3.8, 4.3), (10.6, 6.6, -3.1, 3.9), (15, 4.4, -2.9, 3.1), (19, 2.4, -2.5, 2.6), (21.6, .8, -2.9, 2.2)]
LO = [(-.6, -4.0, -6.6, 3.4), (5, -4.1, -7.3, 3.3), (11, -3.2, -6.9, 2.8), (16.6, -2.9, -6.2, 2.2), (20.2, -3.0, -5.2, 1.7)]
JK = dict(wt=.9, wb=.7, hs=.95, diag=0)
JAW = (0, -2.2, 1.3)
#       seen from the left, front to the left: a big round pupil, bony spur above
EYE = ("diiid", "igppi", "ipppi", "ipppi", "dsssd")


def add(m, parent, at, pitch):
    j = (JAW[2] * K, JAW[1] * K)
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("beak", (4, 5, 2), (0, -1.3, 21.3), (-24, 0, 0), "beak", -.04), box("ridge", (2, 5, 1), (0, -1.0, 22.5), (-24, 0, 0), "beak"), box("hook", (2, 2, 2), (0, -3.6, 22.6), (-8, 0, 0), "beak", -.05),
        box("crown", (5, 1, 9), (0, 7.2, 3.6), (-2, 0, 0), "hcrown"),
        *pair("spur", (1, 1, 6), (3.95, 6.0, 9.4), (15, 10, -8), "hbrow"),
        *pair("eye", (2, 5, 5), (3.35, 3.2, 10.4), (0, 9, 0), "heye"),
        *pair("cheek", (2, 6, 5), (3.4, -1.8, 2.4), (0, 3, 0), "hskin"),
        *pair("jowl", (1, 3, 6), (3.55, -3.3, 6.6), (0, 4, 0), "jowl"), *pair("jowl2", (1, 2, 4), (3.1, -3.0, 11.2), (4, 8, 0), "jowl"),       # fleshy cheeks: only the front half of the mouth opens to the side
        *pair("boss", (2, 2, 3), (4.3, -.9, 8.4), (10, 14, -14), "boss"), *pair("pm_boss", (2, 1, 2), (5.6, -1.4, 7.7), (12, 20, -20), "boss", .03),
        *pair("nos", (1, 2, 3), (2.15, .1, 19.4), (30, 8, 0), "hnose"),
        *[box(f"pm_snout{i}", (1, 2, 4), (0, y, z), (a, 0, 0), "crest", -.06 + .03 * i) for i, (z, y, a) in enumerate(((13.4, 5.2, 27), (16.4, 3.85, 26), (19.2, 2.45, 26)))],
        *pair("inc", (1, 1, 1), (1.7, -3.5, 20.9), (0, 0, 0), "tooth", -.14), *pair("fang", (1, 2, 1), (2.1, -3.7, 19.6), (-12, 0, 5), "tusk", -.03),
        *[c for i, (z, x) in enumerate(((14.8, 2.7), (13.2, 2.85), (11.6, 3.0), (10.0, 3.1), (8.4, 3.2))) for c in pair(f"tooth{i}", (1, 1, 1), (x - 1.1, -3.3, z), (0, 0, 0), "tooth", -.06)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.2 * k, 1.6, 5.2), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbeak", (4, 2, 3), (0, -4.1 - j[1], 19.9 - j[0]), (-10, 0, 0), "beak", .1), box("jtip", (2, 1, 2), (0, -3.7 - j[1], 21.6 - j[0]), (-16, 0, 0), "beak"), box("tongue", (2, 1, 10), (0, -3.0 - j[1], 11 - j[0]), (0, 0, 0), "tongue"),
        *pair("tuskroot", (1, 2, 2), (2.3, -3.1 - j[1], 17.7 - j[0]), (0, 0, -4), "tusk", .02), *pair("tusk", (1, 3, 1), (2.55, -1.2 - j[1], 17.45 - j[0]), (-14, 0, -8), "tusk", .1),
        *[c for i, (z, x) in enumerate(((13.8, 2.2), (12.0, 2.35), (10.2, 2.5))) for c in pair(f"ltooth{i}", (1, 1, 1), (x - .7, -2.8 - j[1], z - j[0]), (0, 0, 0), "tooth", -.15)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; male = co.male
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    cap, pale, snout, shade, crest = co.FACE[(co.v, int(male))]
    f = .93 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
    if r == "tooth": return (226, 216, 190)
    if r == "tusk": return mix((214, 192, 148), (250, 244, 228), min(1, (1 - ny if bone == "jaw" else ny) * 1.3)) if "root" not in c.key else (206, 184, 142)
    if r == "jowl": return mul(mix(pale, ram[4], .22), f)
    if r == "beak": return mul(mix(co.BEAK[co.v], snout, .25 if y > .4 else 0), (1.14 if face == "top" else .84 if face == "bottom" else 1.0) * (.95 if (i + j) % 2 else 1.04))
    if r == "boss": return mul(mix(pale, co.BEAK[co.v], .45), 1.12 if face == "top" else .86 if face == "bottom" else 1.0)
    if r == "crest": return mul(mix(crest, snout, .45), (.86 if i % 2 else 1.05) * (1.12 if face == "top" else 1))
    if r == "heye":
        if not sf: return mul(shade, .9)
        return {"i": co.eye, "p": (14, 12, 11), "g": mix(co.eye, (255, 250, 230), .75), "d": mul(shade, .85), "s": mul(co.eye, .72)}[EYE[min(4, j)][min(4, a)]]
    if r == "hlid": return mul(mix(shade, pale, .3), 1.02)
    if r == "hbrow": return mul(mix(cap, shade, .5), f * (1.12 if face == "top" else .9))
    if face == "bottom" and bone == "head" and z > 5: return MOUTH
    if r == "hnose": return mul(snout, .45) if sf and a in (0, 1) and j == 0 else mul(snout, f)
    if bone == "jaw":
        if face == "top" and z > 4: return MOUTH
        if z > 19: return mul(co.BEAK[co.v], f * (.86 if face == "bottom" else 1))
        return mul(mix(pale, ram[6], .2), f * (.92 if face == "bottom" or y < -6 else 1))
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 3.5) / (top + 3.5)))
    return co.face(T, x, y, z, v, f, r, face, sf, cap, pale, snout, shade)
