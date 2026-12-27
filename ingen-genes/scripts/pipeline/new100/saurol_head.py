"""InGen Genes, head of the Saurolophus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the skull MPC 100/706 of S. angustirostris (Bell 2011, Acta Palaeontologica Polonica 56: 703-722, fig. 1) and set to the 1.10 m skull of S. osborni (Brown 1913), used only to take measurements:
one straight line runs from the bill over the snout up into a solid spike of bone that points back and up past the back of the head; narrow spoon-shaped bill, long nostril, deep upright rear end.
Guess: the skin over the nose that the animal could blow up like a balloon (idea of Hopson 1975); shorter spike of the female."""
from kit67 import *
from skin import *
from niger_head import tube, arc
from maia_head import EYE
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-2.4, 6.0, -6.6, 4.8), (4, 9.4, -9.0, 6.3), (10, 8.6, -9.6, 6.2), (15.5, 6.6, -9.4, 5.0), (20.5, 3.4, -9.4, 3.8), (25.4, .2, -9.6, 3.0), (30, -3.4, -10.2, 2.7), (35, -6.2, -11.2, 3.0)]
LO = [(-.4, -8.4, -14.2, 5.0), (7, -9.2, -16.2, 5.4), (16, -9.8, -16.2, 4.4), (25, -10.0, -15.8, 3.3), (31.4, -11.2, -15.6, 2.6), (37, -12.2, -15.4, 3.0)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -4.4, .4); CREST = (0, 4.6, 5.0); SAC = (0, 1.45, 10.2)     # hinges, in model pixels
# spike: z, middle, half thickness, half width
SPIKE = dict(pm=[(12.4, 7.6, 1.9, 2.3), (4, 10.6, 2.1, 2.3), (-4.4, 13.6, 1.7, 1.8), (-9.4, 15.6, 1.5, 1.5), (-13.4, 17.8, 1.7, 1.6)],
             pf=[(12.4, 7.5, 1.8, 2.2), (4, 10.3, 2.2, 2.3), (-3.4, 12.7, 1.8, 1.8), (-8.6, 14.8, 1.7, 1.6)])
EXTRA = {'pf_sp1_r': 0.2, 'pf_sp2_r': 0.03, 'pf_sp0_b': -0.01, 'pf_sp0_t': -0.03, 'pf_sp2_t': 0.12, 'pm_sp2_b': 0.17, 'pf_sp1_b': 0.01, 'pf_sp1_t': 0.05, 'pf_sp1_l': 0.1}                                                          # found by trial: no two faces of one spike lie in the same plane
SACREST = (.58, .20, .84)                                           # the empty sac: a wrinkled cushion on the nose


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -9.8, 42.6, 4, 4.1, "hbill"), *arc("rim", -12.4, 42.9, 2, 4.3, "hrim", 3), box("roof", (6, 3, 8), (0, -7.6, 38.4), (10, 0, 0), "hbill"), *pair("billside", (2, 4, 6), (2.7, -10.0, 37.0), (4, 12, 0), "hbill", -.04),
        *pair("brow", (2, 2, 9), (5.0, 7.7, 9.6), (15, 7, -30), "hbrow"), *pair("eye", (2, 5, 5), (6.1, 4.6, 9.4), (0, 7, 0), "heye"),
        *pair("cheek", (3, 9, 9), (6.0, -4.8, 4.4), (10, 4, 0), "hskin"), *pair("lipfold", (1, 2, 15), (4.2, -9.4, 17.4), (0, 8, 0), "hskin"),
        *pair("nos", (1, 2, 11), (2.75, -4.4, 29.4), (35, -5, 0), "hnose")], K))
    o = (CREST[2] * K, CREST[1] * K); out = []
    for p, S in SPIKE.items():
        for n, (a, b) in enumerate(zip(S, S[1:])):
            k = len(out); out += loft(f"{p}_sp{n}", (b[0] - o[0], b[1] - o[1]), (a[0] - o[0], a[1] - o[1]), (b[2], b[2], b[3]), (a[2], a[2], a[3]), "hcrest", o=(.6, .6), wt=.62, wb=.62, hs=.62, diag=0)
            for w, q in enumerate(out[k:]): q.inflate += .11 * n + .06 * (w % 2) + .03 * (w > 1) + (.17 if p == "pf" else 0) + EXTRA.get(q.key, 0)
    m.add("crest", "head", CREST, (0, 0, 0), fine(out, K))
    # the sac over the nose: at full size here, folded flat by the scale of its bone in every clip but "balloon"
    m.add("sac", "head", SAC, (33, 0, 0), fine([box("saca", (9, 8, 15), (0, 4.4, 0), (0, 0, 0), "hsac"), box("sacb", (11, 6, 12), (0, 4.6, -.3), (0, 0, 0), "hsac"), box("sacc", (7, 11, 11), (0, 5.2, -.4), (0, 0, 0), "hsac"),
        box("sacd", (7, 5, 18), (0, 3.0, 0), (0, 0, 0), "hsac")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.10 * k, 2.3, 4.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (.95 * k, 0, 0), (0, 7 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -13.8 - j[1], 40.8 - j[0], 2, 3.5, "hjbill", 6),
        box("tongue", (3, 1, 18), (0, -10.4 - j[1], 20 - j[0]), (2, 0, 0), "tongue")], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i; m = co.male
    p = dict(jaw=JAW, crest=CREST).get(bone, (0, 0, 0)); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top = interp([(s[0], s[1]) for s in UP], z); bot = interp([(s[0], s[2]) for s in LO], z); v = (y - bot) / (top - bot); rim, base = co.X
    if r == "tongue": return TONGUE
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[1], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 and 0 < a < 4 else ram[2])
    if r in ("hbrow", "hlid"): return co.face(T(1.9, .15), "head", x, y, z, .9)
    if r == "hsac":                                                                                   # thin skin full of blood: veins, folds along the animal, darker foot
        h = -q[1] * K; l = -q[2] * K; g = 1 + .06 * (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) + .05 * (BAY[j % 4][i % 4] / 16 - .5)
        k = mix(co.sac[0], co.sac[1], max(0, min(1, (h - 1.5) / 7)))
        if vnoise(l, h, x + 7 * (w[0] > 0), 2.6, 5) > .60: k = mix(k, co.sac[2], .6)
        if nr[1] > .6 and (l + 1.2 * vnoise(l, 0, x, 3, 6)) % 3.2 < 1: k = mix(k, co.sac[2], .75)                 # wrinkles across the nose
        return mul(k, g )
    if r == "hcrest":                                                                                 # skin tight over solid bone: lengthwise grooves, rings and a coloured tip
        P_ = SPIKE["pm" if m else "pf"]; e = (12.4 - z) / (12.4 - P_[-1][0]); g = 1 + .08 * (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) + .05 * (BAY[j % 4][i % 4] / 16 - .5)
        k = mix(base, co.ridge, max(0, min(1, (e - .30) * 2.2)))
        if e > .82: k = rim
        elif .60 < e < .68 or .40 < e < .45: k = mix(k, rim, .7 if m else .45)
        return mul(k, g * (.93 if sf and j % 3 == 0 else 1.04 if nr[1] > .6 else 1))
    if r == "hrim": return mul(co.HORN, (.98 if i % 2 else .84) * (1.05 if j == 0 else .92))
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 40 else .06), 1.12 if face == "top" else 1.02 - .05 * j)
    if r == "hnose": return mul(ram[0], .4) if sf and 1 <= a <= rw - 3 and j == 0 else co.face(ram[2], "head", x, y, z, v)
    if face == "bottom" and bone == "head" and z > 14 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 12: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.5), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 2.4) ** 2 + (z - .6) ** 2 < 1.4: return mul(ram[0], .9)                            # ear
    if 7.2 < (y - 4.6) ** 2 + (z - 9.4) ** 2 < 17 and x > 4: t -= .5
    if sf and 13 < z < 26 and y < -5 and (z * .8 + y) % 4.6 < .8: t -= .5                              # folds of the cheek
    return co.face(T(t), "head", x, y, z, v)
