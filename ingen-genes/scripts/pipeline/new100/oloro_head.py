"""InGen Genes, head of the Olorotitan, sculpted on its own at twice the size and joined to the neck afterwards (see niger_head.py).
Outline measured on the skull reconstruction of Godefroit, Bolotsky and Bolotsky (2012, Acta Palaeontologica Polonica 57: 527-560, fig. 3), used only to take measurements: long shallow face that drops in a hollow
curve to a square bill, front edge of the crest nearly upright from above the eye to a knob at the top, the crest widening backwards into a fan that is higher than the whole skull and ends behind the head in a
small spur that hangs down. The rear edge of the fan is broken off in the only skull (dashed line in the paper). Guess: skin over the crest, lower crest of the female."""
from kit67 import *
from skin import *
from niger_head import tube, arc
EYE = {(a, j): ch for j, r in enumerate((".iii.", "iigpi", "iippi", "siiis", ".ddd.")) for a, ch in enumerate(r) if ch != "."}
K = 2                                                              # half pixels: x, y up, z towards the bill
UP = [(-3.2, 5.6, -3.0, 3.2), (1.7, 7.3, -4.6, 4.9), (6.6, 8.7, -4.2, 5.1), (11.2, 10.2, -3.7, 4.1), (14.6, 6.9, -3.7, 3.1), (18.3, 1.7, -4.3, 2.7), (22.6, -.9, -6.2, 2.8), (26.6, -4.5, -8.4, 3.7)]
LO = [(-1.8, -3.6, -7.8, 2.8), (4.6, -3.8, -8.7, 3.8), (11, -3.7, -8.3, 3.4), (17, -4.5, -8.6, 2.7), (22, -6.7, -10.2, 2.7), (26.2, -8.9, -11.6, 3.2)]
JK = dict(wt=.9, wb=.6, hs=.95, diag=0)
JAW = (0, -3.2, .5); CREST = (0, 4.2, 5.2)                         # hinges, in model pixels
# height, middle, half depth, half width of the crest
CR = dict(pm=[(8.4, 9.2, 4.4, 2.9), (11.4, 6.6, 5.4, 2.1), (14.6, 3.2, 6.9, 1.5), (18.6, 1.3, 7.0, 1.2), (22.6, 1.0, 6.7, 1.1), (25.6, 2.1, 5.3, 1.0), (27.9, 3.9, 3.6, .9)],
          pf=[(8.4, 9.2, 4.2, 2.8), (10.4, 7.0, 4.8, 2.0), (12.6, 4.6, 5.8, 1.5), (15.0, 3.2, 5.9, 1.2), (17.4, 2.9, 5.2, 1.1), (19.4, 4.4, 4.0, .9)])
SPUR = dict(pm=(12.4, -3.0), pf=(10.9, -.3))                        # height and place of the spur behind the head
RIM = dict(pm=[(9.6, 12.4), (14.6, 9.6), (20.6, 8.2), (27.6, 7.0)], pf=[(9.6, 12.4), (13.6, 10.0), (19.6, 7.8)])       # thick front edge

EXTRA = {'pm_cr3_l': .14, 'pf_cr4_b': .13, 'pf_spur': .13, 'pm_cr5_b': .21, 'pf_cr1_t': -.02, 'pf_cr3_b': .05, 'pm_cr4_b': -.08, 'pm_cr2_t': .19, 'pm_cr5_t': -.04, 'pm_cr3_r': .06, 'pm_cr2_b': .15,
         'pf_cr2_t': .17, 'pm_cr3_t': -.15, 'pf_cr2_b': -.1}                         # found by trial: no two faces of one crest lie in the same plane


def fan(p, o):
    out = []
    for n, (a, b) in enumerate(zip(CR[p], CR[p][1:])):
        k = len(out)
        out += loft(f"{p}_cr{n}", (a[1] - o[0], a[0] - o[1]), (b[1] - o[0], b[0] - o[1]), (a[2], a[2], a[3]), (b[2], b[2], b[3]), "hcrest", o=(.5, .5), wt=.6, wb=.6, hs=.62, diag=0)
        for w, q in enumerate(out[k:]): q.inflate += .13 * n + .065 * (w % 2)          # neighbours of the same width must not share a face
    for n, (a, b) in enumerate(zip(RIM[p], RIM[p][1:])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); t = -math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))
        out.append(box(f"{p}_rim{n}", (3, round(L) + 1, 2), (0, (a[0] + b[0]) / 2 - o[1], (a[1] + b[1]) / 2 - o[0]), (t, 0, 0), "hcrest", .95 - .13 * n))
    y, z = SPUR[p]; T = CR[p][-1]
    out += [box(f"{p}_spur", (2, 7, 3), (0, y - o[1], z - o[0]), (-8, 0, 0), "hcrest", .30), box(f"{p}_knob", (3, 2, 3), (0, T[0] - o[1] + .1, RIM[p][-1][1] - o[0] - .4), (8, 0, 0), "hcrest", 1.1)]
    for q in out: q.inflate += EXTRA.get(str(q.key), 0)
    return out


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("bill", -7.8, 29.6, 3, 4.4, "hbill"), *arc("rim", -9.8, 29.9, 1, 4.6, "hrim", 3), box("roof", (5, 2, 7), (0, -4.6, 25.8), (38, 0, 0), "hbill"),
        *pair("brow", (2, 2, 7), (4.5, 7.5, 7.4), (4, 5, -24), "hbrow"), *pair("eye", (2, 5, 5), (5.1, 4.6, 7.4), (0, 4, 0), "heye"), 
        *pair("cheek", (2, 6, 8), (4.7, -3.4, 4.0), (6, 3, 0), "hskin"), *pair("lipfold", (1, 2, 9), (3.7, -4.3, 13.4), (6, 7, 0), "hskin"),
        *pair("nos", (1, 2, 8), (2.75, -3.0, 22.8), (32, -6, 0), "hnose")], K))
    m.add("crest", "head", CREST, (0, 0, 0), fine([q for p in ("pm", "pf") for q in fan(p, (CREST[2] * K, CREST[1] * K))], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.62 * k, 2.3, 3.7), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (.95 * k, 0, 0), (0, 4 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK),
        *arc("jbill", -11.0 - j[1], 28.2 - j[0], 2, 3.7, "hjbill", 4),
        box("tongue", (3, 1, 13), (0, -4.0 - j[1], 12.6 - j[0]), (6, 0, 0), "tongue")], K))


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
        front = "rim" in str(c.key) or "knob" in str(c.key)
        if front: return mul(mix(base, rim, .75 if m else .45), g)
        col = mix(base, co.ridge, max(0, min(1, .25 + (mid + hd - z) * .16)))                          # colour of the face in front, full colour towards the rear edge
        ray = math.degrees(math.atan2(y - 7, 12 - z)); band = ray % 24 < 7 and e > 1.2                  # ribs of a fan, spreading from over the eye
        return mul(mix(col, rim, .8 if e < 1.2 and z < mid or "spur" in str(c.key) else (.30 if m else .16) if band else 0), g * (1.05 if nr[1] > .7 else 1))
    if r == "hrim": return mul(co.HORN, .85 if j else 1)
    if r in ("hbill", "hjbill"):
        if face == "bottom" and bone == "head" or face == "top" and bone == "jaw": return MOUTH
        return mul(mix(co.HORN, ram[3], .30 if r == "hbill" and j == 0 or face == "top" and z < 28 else .06), 1.12 if face == "top" else 1.02 - .06 * j)
    if r == "hnose": return mul(ram[0], .6) if sf and j == 0 and 1 <= a <= 3 else mix(ram[2], co.HORN, .35)
    if face == "bottom" and bone == "head" and z > 14 and x < 3: return MOUTH
    if bone == "jaw":
        if face == "top": return MOUTH if x < 2.4 else mul(ram[1], .95)
        if sf and j == 0 and z > 9: return mul(ram[2], .8)
        return co.face(T(4.1 if v > .16 else 5.0, .25), "jaw", x, y, z, v)
    t = interp([(0, 5.2), (.24, 4.5), (.40, 3.5), (.60, 2.9), (.80, 2.4), (.95, 1.9)], v)
    if sf and (y - 3.0) ** 2 + (z - .4) ** 2 < 1.4: return mul(ram[0], .9)                            # ear
    if 7.2 < (y - 4.6) ** 2 + (z - 7.4) ** 2 < 17 and x > 3.4: t -= .5
    if sf and 10 < z < 19 and y < 0 and (z * .8 + y) % 4.6 < .8: t -= .5                               # folds of the cheek
    return co.face(T(t), "head", x, y, z, v)
