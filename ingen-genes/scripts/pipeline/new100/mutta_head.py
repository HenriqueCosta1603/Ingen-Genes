"""InGen Genes, head of the Muttaburrasaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards (see niger_head.py).
Measured on the scan of the skull QMF6140 and on the outline of the head in three views by Herne et al. 2026 (PeerJ 14: e20794, figs. 56 and 57, with a 10 cm bar), only to take measurements.
Fact: broad and low at the back, triangular seen from above, deep cheeks, a hollow arched bulge over the front of the snout, before it a narrow beak only a quarter as wide as the head; real teeth in the front of the upper jaw;
the largest smell bulbs of the brain in proportion of any dinosaur measured so far. Guess: fleshy cheeks up to the beak, the lower bulge of the female, folds of the throat, scales, colours."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the beak; 4 of them = 10 cm
#      z, top, bottom, half width
UP = [(-3.0, 3.8, -5.6, 6.6), (4.4, 6.0, -5.8, 7.7), (10, 5.5, -5.4, 7.4), (15, 4.8, -4.8, 5.7), (20, 4.2, -4.1, 4.0), (25, 3.0, -3.5, 2.6), (29.2, 1.5, -3.0, 2.1)]
LO = [(-.6, -5.0, -7.4, 5.5), (7.5, -5.0, -8.4, 5.7), (15, -4.6, -7.1, 4.2), (21.5, -4.0, -5.7, 2.6), (27, -3.2, -4.8, 1.7)]
JK = dict(wt=.9, wb=.7, hs=.95, diag=0)
JAW = (0, -2.6, 1.0)
# the bulge: z, middle, half thickness, half width
BULGE = dict(pm=[(13.4, 3.4, 1.4, 3.7), (16.6, 4.5, 2.4, 4.4), (20.2, 4.9, 2.8, 4.3), (23.4, 4.0, 2.4, 3.4), (26.0, 2.5, 1.4, 2.4)],
             pf=[(13.8, 3.3, 1.3, 3.5), (17.0, 4.0, 2.0, 4.0), (20.2, 4.2, 2.2, 3.9), (23.2, 3.4, 1.9, 3.1), (25.6, 2.2, 1.2, 2.3)])
#       seen from the left, front to the left
EYE = ("ddddd", "diigd", "ippid", "diisd")


def add(m, parent, at, pitch):
    j = (JAW[2] * K, JAW[1] * K); bulge = []
    for p, S in BULGE.items():
        for n, (a, b) in enumerate(zip(S, S[1:])):
            k = len(bulge); bulge += loft(f"{p}_bu{n}", (a[0], a[1]), (b[0], b[1]), (a[2], a[2], a[3]), (b[2], b[2], b[3]), "hbulge", o=(.5, .5), wt=.66, wb=.8, hs=.6, diag=1)
            for w, q in enumerate(bulge[k:]): q.inflate += .07 * n + .05 * (w % 3) + (.17 + .09 * (n == 0) - .05 * (n == 2) if p == "pf" else 0)
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"), *bulge,
        box("beak", (4, 4, 3), (0, -.9, 29.6), (4, 0, 0), "beak", .04), box("ridge", (2, 4, 2), (0, -1.0, 31.0), (4, 0, 0), "beak"), box("hook", (3, 2, 2), (0, -2.6, 30.5), (8, 0, 0), "beak", -.05),
        *pair("brow", (2, 1, 7), (6.6, 4.9, 10.0), (4, 13, -24), "hbrow"),
        *pair("eye", (2, 4, 5), (6.45, 2.7, 10.2), (0, 14, 0), "heye"),
        *pair("cheek", (3, 8, 8), (6.0, -2.6, 3.6), (4, 3, 0), "hskin"), *pair("jowl", (2, 5, 8), (5.6, -3.6, 11.2), (3, 15, 0), "jowl"), *pair("jowl2", (2, 4, 9), (3.6, -3.1, 18.6), (6, 17, 0), "jowl"),
        *pair("nos", (1, 3, 3), (2.15, .3, 27.0), (24, 7, 0), "hnose"),
        *[c for i, (z, x) in enumerate(((28.6, 1.7), (27.0, 1.9), (25.4, 2.1))) for c in pair(f"tooth{i}", (1, 1, 1), (x - .7, -3.6, z), (0, 0, 0), "tooth", -.12)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.78 * k, 1.35, 5.1), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 6), (0, 0, 0), (0, 14 * k, 0), "hlid", .06)], K))
    low = tube("hj", LO, "hjaw", j, **JK)
    for q in low: q.inflate += {"hj3_r": -.09, "hj3_l": -.09}.get(q.key, 0)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *low, box("jbeak", (3, 2, 4), (0, -3.9 - j[1], 27.6 - j[0]), (-12, 0, 0), "beak", .02), box("tongue", (2, 1, 12), (0, -3.6 - j[1], 16 - j[0]), (-3, 0, 0), "tongue"),
        box("pouch", (7, 3, 10), (0, -8.2 - j[1], 4.6 - j[0]), (7, 0, 0), "hpouch")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; male = co.male
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    cap, pale, snout, shade = co.FACE[(co.v, int(male))]
    f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
    if r == "tooth": return (222, 212, 186)
    if r == "beak": return mul(mix(co.BEAK[co.v], snout, .15 if y > .4 else 0), (1.16 if face == "top" else .84 if face == "bottom" else 1.0) * (.95 if (i + j) % 2 else 1.04))
    if r == "heye":
        if not sf: return mul(shade, .95)
        return {"i": co.eye, "p": (14, 12, 11), "g": mix(co.eye, (255, 250, 230), .7), "d": mul(shade, 1.0 if j else .85), "s": mul(co.eye, .72)}[EYE[min(3, j)][min(4, a)]]
    if r == "hlid": return mul(mix(shade, pale, .25), 1.02)
    if r == "hbrow": return mul(mix(cap, shade, .45), f * (1.15 if face == "top" else .92))
    if face == "bottom" and bone == "head" and z > 9 and x < 4: return MOUTH
    if r == "hbulge":                                                                                  # skin over a thin arch of bone: fine rings, brightest on top
        lo, hi = co.BULGE[(co.v, int(male))]; h = min(1, max(0, (y - 2.6) / 3.6)); k = mix(lo, hi, h * h * (3 - 2 * h))
        if (z + .5 * y + 1.2 * vnoise(x, y, z, 3, 4)) % 3.1 < .8: k = mul(k, .87)
        return mul(k, f)
    if r == "hnose": return mul(shade, .5) if sf and a in (1, 2) and j == 1 else mul(co.face(T, x, y, z, .6, f, r, face, sf, cap, pale, snout, shade), .9 if j == 0 or a == 0 else 1.0)
    if bone == "jaw":
        if face == "top" and z > 5: return MOUTH
        if z > 25.5: return mul(co.BEAK[co.v], f * (.86 if face == "bottom" else 1))
        k = mix(co.X[(co.v, int(male))][4], ram[5], .2)
        if r == "hpouch" and (z + .4 * x) % 2.6 < .8: k = mul(k, .86)                                    # folds of the throat
        return mul(k, f * (.94 if face == "bottom" else 1))
    if sf and (y - 2.0) ** 2 + (z + .6) ** 2 < 1.3: return mul(shade, .7)                             # ear
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 6) / (top + 6)))
    return co.face(T, x, y, z, v, f, r, face, sf, cap, pale, snout, shade)
