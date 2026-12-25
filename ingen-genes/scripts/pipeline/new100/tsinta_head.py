"""InGen Genes, head of the Tsintaosaurus, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the reconstruction of Prieto-Marquez and Wagner (2013, PLoS ONE 8: e82268, fig. 7), used only to take measurements: tooth row level, snout sloping down at 45 degrees to a thick reflected rim,
the crest taller than the back of the skull is deep, upright, leaning a little back, stem of the fused nasals behind and of the premaxillae before it, summit a rounded lobe 7 to 8 cm thick with wider sides (fig. 7C).
Skull drawn 0.90 m long. Guess: skin over the crest, lower crest of the female."""
from kit67 import *
from skin import *
from niger_head import tube, arc
EYE = {(a, j): ch for j, r in enumerate((".iii.", "iigpi", "iippi", "siiis", ".ddd.")) for a, ch in enumerate(r) if ch != "."}
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-3.4, 5.8, -3.0, 3.4), (1.7, 7.5, -5.0, 5.2), (7, 8.9, -4.6, 5.5), (12, 9.4, -4.2, 4.5), (16.5, 7.6, -4.2, 3.5), (21, 3.0, -5.2, 3.1), (25.5, -1.8, -7.8, 3.3), (30, -6.2, -10.8, 4.1)]
LO = [(-2, -4.0, -9.0, 3.0), (5, -4.2, -10.0, 4.1), (12, -4.0, -9.6, 3.8), (19, -5.0, -10.2, 3.0), (25, -8.2, -12.6, 3.0), (29.6, -10.8, -13.8, 3.5)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -3.2, .5); CREST = (0, 4.2, 5.2)                         # hinges, in model pixels
# height, middle, half depth, half width of the crest
CR = dict(pm=[(6.6, 12.0, 5.6, 3.3), (13, 11.0, 4.9, 2.3), (19, 9.2, 4.9, 1.7), (23.4, 6.6, 7.6, 2.5), (28, 5.0, 8.0, 2.3), (31.6, 4.9, 5.0, 1.5)],
          pf=[(6.6, 12.0, 5.4, 3.1), (11.4, 11.2, 4.7, 2.2), (15.4, 9.8, 4.6, 1.7), (18.6, 8.0, 6.2, 2.4), (21.6, 7.2, 5.8, 2.3), (23.9, 7.2, 3.8, 1.9)])


def paddle(p, o):
    out = []
    for n, (a, b) in enumerate(zip(CR[p], CR[p][1:])):
        k = len(out)
        out += loft(f"{p}_cr{n}", (a[1] - o[0], a[0] - o[1]), (b[1] - o[0], b[0] - o[1]), (a[2], a[2], a[3]), (b[2], b[2], b[3]), "hcrest", o=(.5, .5), wt=.6, wb=.6, hs=.62, diag=0)
        for q in out[k:]: q.inflate += .07 * (n % 2)          # neighbours of the same width must not share a face
    a = CR[p][-1]; return out + [box(f"{p}_cap", (2, 2, round(a[2] * 1.4)), (0, a[0] - o[1] + .5, a[1] - o[0]), (4, 0, 0), "hcrest", .1)]


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -10.0, 33.6, 3, 4.6, "hbill"), *arc("rim", -12.0, 33.9, 1, 4.8, "hrim", 3), box("roof", (5, 2, 7), (0, -7.0, 29.6), (42, 0, 0), "hbill"),
        *pair("brow", (2, 2, 7), (4.5, 7.5, 7.4), (4, 5, -24), "hbrow"), *pair("eye", (2, 5, 5), (5.1, 4.6, 7.4), (0, 4, 0), "heye"), *pair("swell", (2, 6, 4), (3.7, 7.0, 12.4), (-22, 8, -6), "hskin"),
        *pair("cheek", (2, 6, 8), (4.7, -3.4, 4.0), (6, 3, 0), "hskin"), *pair("lipfold", (1, 2, 9), (3.8, -4.4, 14.6), (6, 7, 0), "hskin"),
        *pair("nos", (1, 2, 8), (3.3, -4.0, 26.2), (44, -6, 0), "hnose")], K))
    m.add("crest", "head", CREST, (0, 0, 0), fine([q for p in ("pm", "pf") for q in paddle(p, (CREST[2] * K, CREST[1] * K))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.62 * k, 2.3, 3.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (.95 * k, 0, 0), (0, 4 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -13.2 - j[1], 31.8 - j[0], 2, 3.9, "hjbill", 4),
        box("tongue", (3, 1, 13), (0, -4.0 - j[1], 14 - j[0]), (6, 0, 0), "tongue")], K))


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
    if r in ("hbrow", "hlid"): return T(1.9, .15)
    if r in ("hcrest", "hspur"):                                                                     # thin skin over bone: soft bands that follow the edge of the hatchet
        P_ = CR["pm" if m else "pf"]; hi = P_[-1][0]; u = (y - 9) / (hi - 9); mid = interp([(q_[0], q_[1]) for q_ in P_], y); hd = interp([(q_[0], q_[2]) for q_ in P_], y)
        e = min((hd - abs(z - mid)) / 1.0, (hi + 1 - y) * .9); g = 1 + .07 * (rnd(i // 2, j // 2, sum(map(ord, c.key))) - .5) + .05 * (BAY[j % 4][i % 4] / 16 - .5)
        col = mix(base, co.ridge, max(0, min(1, (u - .12) * 2.6)))                                   # grows out of the colour of the face
        w_ = math.hypot((y - (hi - 5)) / 1.1, z - mid); ring = u > .55 and (2.4 < w_ < 3.7)            # eye spot on the lobe: a pale ring inside a rim
        return mul(mix(col, rim, .75 if e < 1.1 and u > .25 else (.5 if m else .3) if ring else 0), g * (1.05 if nr[1] > .7 else 1))
    if r == "hrim": return mul(co.HORN, .85 if j else 1)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 28 else .06), 1.12 if face == "top" else 1.02 - .06 * j)
    if r == "hnose": return mul(ram[0], .6) if sf and j == 0 and 1 <= a <= 3 else mix(ram[2], co.HORN, .35)
    if face == "bottom" and bone == "head" and z > 16 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 9: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.5), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 3.0) ** 2 + (z - .4) ** 2 < 1.4: return mul(ram[0], .9)                            # ear
    if 7.2 < (y - 4.6) ** 2 + (z - 7.4) ** 2 < 17 and x > 3.4: t -= .5
    if sf and 10 < z < 19 and y < 0 and (z * .8 + y) % 4.6 < .8: t -= .5                               # folds of the cheek
    return co.face(T(t), "head", x, y, z, v)
