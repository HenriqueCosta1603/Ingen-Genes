"""InGen Genes, head of the Gryposaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the skull in the skeletal of G. monumentensis by S. Hartman (skeletaldrawing.com), used only to take measurements: skull of nearly 1 m, narrow and deep; the snout rises steeply from a square bill to a hump of
bone, as high as the back of the skull, with a dip between hump and eye; very large nostril along the slope; deep strong lower jaw.
Identity: that Roman nose. The hump is thin from side to side. Guess: thick ridged horn on top of it (its bone is rough in some skulls), lower in the female."""
from kit67 import *
from skin import *
from niger_head import tube, arc
from maia_head import EYE
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-2.6, 7.0, -5.0, 4.2), (3, 11.6, -5.0, 5.7), (9, 10.7, -4.8, 6.0), (15.5, 8.6, -4.0, 4.7), (22, 7.8, -3.6, 3.7), (28, 4.4, -5.0, 3.2), (33, .8, -7.6, 3.2), (36.2, -2.4, -9.0, 3.6)]
LO = [(-.4, -5.4, -11.4, 4.9), (6, -5.4, -12.2, 5.2), (14, -5.2, -12.0, 4.2), (23, -4.2, -11.8, 3.2), (29, -5.6, -13.2, 2.8), (34, -9.0, -14.4, 3.1)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -2.8, .5); CREST = (0, 4.2, 8.0)                         # hinges, in model pixels
# hump: z, middle, half thickness, half width
HUMP = dict(pm=[(13.4, 7.2, 1.7, 2.3), (17.6, 10.2, 2.7, 2.8), (22.6, 10.3, 3.0, 2.8), (28.4, 6.0, 2.9, 2.5), (35.6, -3.0, 2.2, 2.2)],
            pf=[(14.0, 7.0, 1.5, 2.1), (18.4, 8.9, 2.3, 2.5), (22.4, 8.7, 2.5, 2.5), (28.0, 5.2, 2.5, 2.3), (34.8, -2.8, 2.0, 2.0)])
EXTRA = {'pm_sp1_r': 0.05, 'pf_sp2_l': 0.06, 'pf_sp3_b': 0.12, 'pf_sp3_l': 0.14, 'pf_sp2_r': -0.01, 'pf_sp1_b': 0.09, 'pm_sp3_r': 0.04, 'pf_sp0_r': -0.02, 'pf_sp2_b': 0.19, 'pm_sp3_l': 0.18, 'pf_sp0_b': 0.03, 'pf_sp0_t': 0.17, 'pm_sp2_l': 0.1, 'pm_sp2_t': -0.06, 'pm_sp1_t': -0.05, 'pf_sp0_l': -0.03, 'pf_sp1_r': -0.05, 'pm_sp0_t': 0.19, 'pf_sp1_t': 0.17, 'pf_sp2_t': -0.05, 'pf_sp3_r': 0.04}                                                         # found by trial: no two faces on one plane


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -6.4, 38.0, 5, 4.2, "hbill"), *arc("rim", -9.4, 38.3, 2, 4.4, "hrim", 3), box("roof", (5, 3, 6), (0, -2.6, 35.0), (46, 0, 0), "hbill"), *pair("billside", (2, 4, 5), (2.9, -6.6, 33.2), (16, 10, 0), "hbill", -.04),
        *pair("brow", (2, 2, 8), (5.2, 9.8, 10.4), (10, 8, -28), "hbrow"), *pair("eye", (2, 5, 5), (5.7, 6.6, 10.6), (0, 8, 0), "heye"),
        *pair("cheek", (3, 8, 9), (5.4, -3.2, 5.0), (8, 4, 0), "hskin"), *pair("lipfold", (1, 2, 12), (4.0, -4.4, 17.6), (-2, 8, 0), "hskin"),
        *pair("nos", (1, 4, 10), (3.05, 2.0, 27.4), (44, -3, 0), "hnose")], K))
    o = (CREST[2] * K, CREST[1] * K); out = []
    for p, S in HUMP.items():
        for n, (a, b) in enumerate(zip(S, S[1:])):
            k = len(out); out += loft(f"{p}_sp{n}", (b[0] - o[0], b[1] - o[1]), (a[0] - o[0], a[1] - o[1]), (b[2], b[2], b[3]), (a[2], a[2], a[3]), "hcrest", o=(.6, .6), wt=.62, wb=.8, hs=.62, diag=0)
            for w, q in enumerate(out[k:]): q.inflate += .09 * n + .05 * (w % 2) + .03 * (w > 1) + (.15 if p == "pf" else 0) + EXTRA.get(q.key, 0)
    m.add("crest", "head", CREST, (0, 0, 0), fine(out, K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.95 * k, 3.3, 5.3), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (.8 * k, 0, 0), (0, 8 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -12.4 - j[1], 36.4 - j[0], 3, 3.5, "hjbill", 5),
        box("tongue", (3, 1, 15), (0, -5.0 - j[1], 18 - j[0]), (3, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = dict(jaw=JAW, crest=CREST).get(bone, (0, 0, 0)); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[1], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 and 0 < a < 4 else ram[2])
    if r in ("hbrow", "hlid"): return co.face(T(1.9, .15), "head", x, y, z, .9)
    if r == "hcrest":                                                                                 # thick horn: ridges across it like growth rings, worn bright on top
        g = 1 + .10 * (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) + .05 * (BAY[j % 4][i % 4] / 16 - .5)
        e = mix(co.ridge, ram[2], max(0, min(1, (z - 27) / 7)))                                       # fades into the skin towards the bill
        h = interp([(14, 8.6), (17.6, 12.8), (22.6, 13.0), (28.4, 9.2), (35.4, 1.2)] if m else [(14, 8.2), (18.4, 11.0), (22.4, 11.0), (28, 8.0), (35, 1.0)], z) - y
        k = mix(e, co.face(ram[2], "head", x, y, z, .75), max(0, min(1, (h - 1.0) / 1.8)) if sf else 0)
        if sf and h > 2.2: return mul(k, g)
        return mul(k, g * (.84 if (z + .4 * y) % 2.6 < .8 else 1.05 if nr[1] > .6 else 1))
    if r == "hrim": return mul(co.HORN, (.98 if i % 2 else .84) * (1.05 if j == 0 else .92))
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 40 else .06), 1.12 if face == "top" else 1.02 - .05 * j)
    if r == "hnose": return mul(ram[0], .4) if sf and 1 <= a <= rw - 3 and j == 0 else co.face(ram[2], "head", x, y, z, v)
    if face == "bottom" and bone == "head" and z > 14 and x < 2.6: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 12: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.0), (.24, 4.3), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 3.4) ** 2 + (z - 1.2) ** 2 < 1.4: return mul(ram[0], .9)                            # ear
    if 7.2 < (y - 6.6) ** 2 + (z - 10.6) ** 2 < 17 and x > 4: t -= .5
    if sf and 13 < z < 24 and y < -1 and (z * .8 + y) % 4.6 < .8: t -= .5                              # folds of the cheek
    return co.face(T(t), "head", x, y, z, v)
