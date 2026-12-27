"""InGen Genes, head of the Dryosaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured on a photo of the skull at Dinosaur National Monument (D. elderae) and on the drawing of the skull of the relative Dysalotosaurus by Janensch 1955 (in Huebner 2011), only to take measurements.
Fact: short and high behind, a snout that falls in one line to a narrow toothless beak which bends down at the tip; huge eye socket in the middle, crossed above by a free bar of bone (palpebral);
leaf-shaped cheek teeth set far in, so that there was room for cheeks; stout lower jaw. Guess: fleshy cheeks, the longer bar of the male, scales, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the beak; the row of the upper teeth is y -2.8
#      z, top, bottom, half width
UP = [(-3.2, 6.4, -4.0, 3.2), (1, 8.4, -4.2, 4.2), (6, 8.9, -3.8, 4.5), (10.6, 7.9, -3.2, 4.1), (15, 5.3, -2.9, 3.2), (19, 2.9, -2.6, 2.4), (22, .9, -2.9, 1.9)]
LO = [(-.6, -4.0, -7.0, 3.5), (5, -4.1, -7.6, 3.4), (11, -3.2, -7.0, 2.8), (17, -2.9, -6.1, 2.1), (20.6, -3.0, -5.1, 1.6)]
JK = dict(wt=.9, wb=.7, hs=.95, diag=0)
JAW = (0, -2.2, 1.3)
#       seen from the left, front to the left: a big round pupil
EYE = ("diiid", "igppi", "ipppi", "ipppi", "dsssd")


def add(m, parent, at, pitch):
    j = (JAW[2] * K, JAW[1] * K)
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("beak", (4, 4, 3), (0, -1.0, 21.9), (-20, 0, 0), "beak", -.04), box("ridge", (2, 5, 2), (0, -1.1, 23.0), (-20, 0, 0), "beak"), box("hook", (3, 2, 2), (0, -3.3, 22.6), (-6, 0, 0), "beak", -.05),
        box("crown", (5, 1, 9), (0, 8.5, 3.4), (-3, 0, 0), "hcrown"),
        *pair("bar", (1, 1, 7), (4.35, 6.7, 10.6), (14, 13, -6), "hbrow"), *pair("pm_bar", (1, 1, 3), (4.9, 7.5, 6.4), (16, 13, -6), "hbrow", .03),
        *pair("eye", (2, 5, 5), (3.55, 4.0, 10.2), (0, 9, 0), "heye"),
        *pair("cheek", (2, 7, 5), (3.55, -1.6, 2.2), (0, 3, 0), "hskin"),
        *pair("jowl", (1, 3, 6), (3.6, -3.3, 6.8), (0, 5, 0), "jowl"), *pair("jowl2", (1, 2, 5), (3.05, -3.0, 12.0), (3, 9, 0), "jowl"),       # cheeks: only the front half of the mouth opens to the side
        *pair("nos", (1, 2, 3), (2.05, .9, 19.3), (30, 8, 0), "hnose"),
        *[c for i, (z, x) in enumerate(((15.8, 2.5), (14.0, 2.7), (12.2, 2.9), (10.4, 3.05), (8.6, 3.2))) for c in pair(f"tooth{i}", (1, 1, 1), (x - 1.2, -3.3, z), (0, 0, 0), "tooth", -.06)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.3 * k, 2.0, 5.1), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbeak", (3, 2, 3), (0, -4.15 - j[1], 20.75 - j[0]), (-9, 0, 0), "beak", .02), box("jtip", (2, 1, 2), (0, -3.5 - j[1], 22.0 - j[0]), (-18, 0, 0), "beak"), box("tongue", (2, 1, 10), (0, -3.0 - j[1], 11 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((15.0, 2.1), (13.2, 2.25), (11.4, 2.4), (9.6, 2.5))) for c in pair(f"ltooth{i}", (1, 1, 1), (x - .7, -2.8 - j[1], z - j[0]), (0, 0, 0), "tooth", -.15)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; male = co.male
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    cap, pale, snout, shade = co.FACE[(co.v, int(male))]; throat = co.X[(co.v, int(male))][4]
    f = .94 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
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
