"""InGen Genes, head of the Leaellynasaura, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Fact: skull bones of young animals from Dinosaur Cove (Rich and Rich 1989): a short face, eye sockets that are very large for the skull and a brain cast with large optic lobes; teeth in the front of the upper jaw as well, leaf-shaped cheek teeth with ridges on both sides.
The parts that are not known follow Hypsilophodon (S. Hartman, skeletaldrawing.com), only to take measurements. Guess: that the eyes stayed this large in grown animals, cheeks, eyelashes of thin filaments, the tufts of the male, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the beak
#      z, top, bottom, half width
UP = [(-3.0, 6.2, -3.8, 3.2), (.6, 8.4, -4.0, 4.4), (5.4, 9.0, -3.6, 4.8), (9.6, 8.0, -3.0, 4.3), (13.2, 5.2, -2.7, 3.1), (16.4, 3.0, -2.5, 2.3), (19, 1.2, -2.6, 1.8)]
LO = [(-.6, -3.8, -6.6, 3.5), (4.6, -3.7, -7.15, 3.2), (10, -3.0, -6.4, 2.6), (14.8, -2.7, -5.5, 1.9), (17.8, -2.8, -4.6, 1.5)]
JK = dict(wt=.9, wb=.7, hs=.95, diag=0)
JAW = (0, -2.0, 1.1)
#       seen from the left, front to the left: the pupil fills most of a very big eye
EYE = ("diiiid", "igpppi", "ippppi", "ippppi", "isppsi", "dssssd")


def add(m, parent, at, pitch):
    j = (JAW[2] * K, JAW[1] * K)
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("beak", (3, 4, 3), (0, -.7, 18.9), (-20, 0, 0), "beak", .04), box("ridge", (2, 4, 1), (0, -1.2, 20.1), (-14, 0, 0), "beak"),
        box("crown", (5, 1, 8), (0, 8.7, 3.0), (-4, 0, 0), "hcrown"),
        *pair("bar", (1, 1, 6), (4.75, 7.0, 9.2), (16, 14, -8), "hbrow"),
        *pair("eye", (2, 6, 6), (3.95, 3.7, 8.9), (0, 10, 0), "heye"),
        *pair("cheek", (2, 6, 4), (3.65, -1.6, 1.6), (0, 3, 0), "hskin"),
        *pair("jowl", (1, 3, 5), (3.55, -3.0, 5.8), (0, 6, 0), "jowl"), *pair("jowl2", (1, 2, 4), (2.95, -2.8, 10.2), (3, 10, 0), "jowl"),
        *pair("nos", (1, 2, 2), (1.95, 1.0, 16.6), (30, 9, 0), "hnose"),
        *pair("tuft0", (1, 1, 5), (3.2, 7.6, -2.6), (-22, -14, 0), "tuft"), *pair("tuft1", (1, 1, 4), (4.3, 4.6, -3.0), (-8, -20, 0), "tuft"),                           # loose filaments behind the head
        *pair("pm_tuft", (1, 1, 5), (2.0, 9.2, -1.6), (-38, -10, 0), "tuft", .02),
        *[c for i, (z, x) in enumerate(((13.0, 2.4), (11.4, 2.6), (9.8, 2.85), (8.2, 3.0))) for c in pair(f"tooth{i}", (1, 1, 1), (x - 1.2, -3.0, z), (0, 0, 0), "tooth", -.06)],
        *pair("ptooth", (1, 1, 1), (.75, -2.9, 17.0), (0, 0, 0), "tooth", -.2)], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.45 * k, 1.85, 4.45), (0, 0, 0), fine([box(f"{s}_lid", (2, 6, 7), (0, 0, 0), (0, 10 * k, 0), "hlid", .06)], K))
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("jbeak", (3, 2, 3), (0, -3.8 - j[1], 17.9 - j[0]), (-7, 0, 0), "beak", -.05), box("jtip", (2, 1, 1), (0, -3.2 - j[1], 19.3 - j[0]), (-18, 0, 0), "beak"), box("tongue", (2, 1, 9), (0, -2.8 - j[1], 9.5 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((12.4, 2.0), (10.8, 2.15), (9.2, 2.3))) for c in pair(f"ltooth{i}", (1, 1, 1), (x - .7, -2.6 - j[1], z - j[0]), (0, 0, 0), "tooth", -.15)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; male = co.male
    cap, pale, snout, shade = co.FACE[(co.v, int(male))]; throat = co.X[(co.v, int(male))][4]
    f = co.fur(i, j, c.key, sf or face in ("north", "south"))
    if r == "tongue": return TONGUE
    if r == "tooth": return (226, 216, 190)
    if r == "beak": return mul(mix(co.BEAK[co.v], snout, .2 if y > .4 else 0), (1.16 if face == "top" else .84 if face == "bottom" else 1.0) * (.95 if (i + j) % 2 else 1.04))
    if r == "heye":
        if not sf: return mul(shade, .95)
        return {"i": co.eye, "p": (13, 12, 12), "g": mix(co.eye, (255, 252, 238), .85), "d": mul(shade, 1.0), "s": mul(co.eye, .72)}[EYE[min(5, j)][min(5, a)]]
    if r == "hlid": return mul(mix(shade, pale, .3), 1.02)
    if r == "hbrow": return mul(mix(cap, shade, .45), f * (1.18 if face == "top" else .92))
    if r == "tuft": return mul(mix(cap, shade if co.v == "forest" else pale, .55 if nz < .4 else .15), f)
    if face == "bottom" and bone == "head" and z > 4: return MOUTH
    if r == "hnose": return mul(snout, .42) if sf and a in (0, 1) and j == 0 else co.face(x, y, z, f, r, face, sf, cap, pale, snout, shade)
    if bone == "jaw":
        if face == "top" and z > 3.4: return MOUTH
        if z > 16.8: return mul(co.BEAK[co.v], .97 if face == "bottom" else 1)
        return mul(mix(throat if y < -4.8 and z < 11 else pale, ram[6], .12), f * (.94 if face == "bottom" else 1))
    if r == "jowl": return mul(mix(pale, ram[4], .12), f)
    return co.face(x, y, z, f, r, face, sf, cap, pale, snout, shade)
