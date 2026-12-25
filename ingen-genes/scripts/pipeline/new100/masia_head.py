"""InGen Genes, head of the Masiakasaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel, 1 texel = 0.77 cm) and joined to the neck afterwards (see niger_head.py).
Measured along the tooth line on the skeletal by S. Hartman (skeletaldrawing.com, 2012, revised 2024), only to take measurements: skull 18 cm long, 9 cm high over the eye, low at the tip.
Fact: the first four teeth of the lower jaw lean forward more and more, the first one almost lies flat; the front teeth of the upper jaw lean forward as well; long, round in section, with hooked tips;
the teeth behind are flat, curved back and made to cut (Carrano et al. 2002, 2011). Large eye, a big opening in front of it, narrow snout. Guess: lips, scales, colours, the low ridge on the nape of the male."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2                                                              # halves of a pixel: x, y up, z towards the tip of the snout; the tooth line is y -4
#      z, top, bottom, half width
UP = [(-2.5, 4.9, -3.4, 3.3), (2, 6.8, -3.9, 4.1), (7, 7.2, -4.0, 4.0), (12, 6.1, -4.0, 3.2), (16, 4.1, -4.0, 2.7), (19.7, 1.8, -4.0, 2.3), (22.4, -.7, -3.8, 1.8)]
LO = [(-1.5, -3.9, -6.4, 3.5), (6, -4.0, -7.6, 3.0), (13, -4.0, -6.9, 2.4), (18, -4.1, -6.6, 2.0), (21.4, -4.5, -6.7, 1.6)]
JK = dict(wt=.9, wb=.62, hs=.95, diag=0)
JAW = (0, -1.95, .1)
EYE = ("digd", "ippi", "ippi", "dssd")               # seen from the left, front to the left: round pupil of a hunter by day
# lower front teeth: x, z, length, angle above the horizon, turned outwards; upper front teeth: x, z, y, length, angle below the horizon
SPEAR = ((.6, 21.6, 4, 12, 4), (1.4, 21.0, 4, 24, 14), (2.0, 19.7, 3, 38, 26), (2.35, 17.9, 2, 54, 30)); HOOKS = ((1.15, 22.0, -3.6, 2, 50), (2.0, 20.4, -3.9, 2, 62), (2.35, 18.7, -4.0, 2, 74))


def add(m, parent, at, pitch):
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        box("crown", (5, 1, 8), (0, 6.75, 3.4), (-4, 0, 0), "hcrown"), box("nape", (5, 6, 4), (0, 1.0, -3.4), (-10, 0, 0), "hcrown"),
        *pair("brow", (2, 1, 6), (3.35, 6.45, 6.9), (7, 8, -16), "hbrow"), *pair("lach", (1, 1, 5), (2.3, 5.35, 12.0), (24, 6, -10), "hbrow"),
        *pair("eye", (2, 4, 4), (3.35, 3.6, 6.8), (0, 9, 0), "heye"),
        *pair("cheek", (2, 5, 5), (3.5, -2.0, 1.6), (0, 4, 0), "hskin"), *pair("zyg", (1, 2, 7), (3.75, -.6, 5.6), (-4, 9, 0), "hskin"),
        *pair("nos", (1, 2, 3), (2.2, .1, 19.4), (30, 8, 0), "hnose"),
        *[c for i, (x, z, y, L, a) in enumerate(HOOKS) for c in pair(f"hook{i}", (1, 1, L), (x, y - L / 2 * math.sin(math.radians(a)) + .5, z + L / 2 * math.cos(math.radians(a))), (a, 0, 0), "spear", -.14)],
        *[c for i, (z, x) in enumerate(((17.0, 2.35), (15.3, 2.45), (13.6, 2.6), (11.9, 2.8), (10.2, 2.95), (8.6, 3.05))) for c in pair(f"tooth{i}", (1, 1, 1), (x - .25, -4.3, z), (-12, 0, 0), "tooth", -.12)]], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.35 * k, 1.8, 3.4), (0, 0, 0), fine([box(f"{s}_lid", (2, 4, 5), (0, 0, 0), (0, 9 * k, 0), "hlid", .06)], K))
    j = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", j, **JK), box("chin", (2, 1, 2), (0, -5.6 - j[1], 22.0 - j[0]), (0, 0, 0), "hjaw"), box("tongue", (2, 1, 11), (0, -3.95 - j[1], 11 - j[0]), (0, 0, 0), "tongue"),
        *[c for i, (x, z, L, a, o) in enumerate(SPEAR) for c in pair(f"spear{i}", (1, 1, L), (x + L / 2 * math.sin(math.radians(o)), -5.3 + L / 2 * math.sin(math.radians(a)) - j[1], z + L / 2 * math.cos(math.radians(a)) - j[0]), (-a, o, 0), "spear", -.12 - .01 * i)],
        *[c for i, (z, x) in enumerate(((15.6, 1.9), (13.8, 2.0), (12.0, 2.15), (10.2, 2.3))) for c in pair(f"ltooth{i}", (1, 1, 1), (x, -3.8 - j[1], z - j[0]), (0, 0, 0), "tooth", -.2)]], K))


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    p = JAW if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; ram = co.ramp; male = co.male
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    cap, pale, snout, shade = co.FACE[(co.v, int(male))]
    f = .93 if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .28 else 1.03
    if r == "tongue": return TONGUE
    if r == "tooth": return (238, 230, 208)
    if r == "spear":                                                                                    # ivory, darker at the root, a hooked tip in warm horn
        return (206, 184, 142) if nz < .25 else (226, 206, 164) if nz > .8 else (244, 237, 218)
    if r == "heye":
        if not sf: return mul(shade, .9)
        return {"i": co.eye, "p": (15, 12, 11), "g": mix(co.eye, (255, 250, 230), .75), "d": mul(shade, .9), "s": mul(co.eye, .74)}[EYE[min(3, j)][min(3, a)]]
    if r == "hlid": return mul(mix(shade, pale, .3), 1.02)
    if r == "hbrow": return mul(mix(cap, shade, .4), f * (1.1 if face == "top" else .95))
    if face == "bottom" and bone == "head" and z > 4: return MOUTH
    if r == "hnose": return mul(snout, .42) if sf and a in (0, 1) and j == 0 else mul(snout, f)
    if bone == "jaw":
        if face == "top" and z > 3: return MOUTH
        if face == "bottom" or y < -6.2: return mul(mix(pale, ram[6], .3), f * .96)
        return mul(mix(pale, snout, min(1, max(0, (z - 14) / 5))), f * (.92 if j == 0 else 1))
    top = interp([(s[0], s[1]) for s in UP], z); v = max(0, min(1, (y + 4) / (top + 4)))
    if r == "hcrown" or v > .80 + .06 * (rnd(math.floor(z), 1, 1) - .5) and z < 15: return mul(cap, f * (1.05 if face == "top" else .97))
    tip = min(1, max(0, (z - 14.5 + 1.5 * (rnd(math.floor(y), 3, 1) - .5)) / 3))
    if y < -2.7 and z > 3: return mul(mix(pale, snout, tip * .7), f * 1.02)                                # pale lip over the back teeth
    d = math.hypot(y - 3.5, z - 6.6)
    if sf and d < 3.4: return mul(mix(shade, T(3), .25), f)                                              # soft shade round the eye
    if sf and abs(y - 1.4) < 1.7 and 10.6 < z < 14.6: return mul(mix(T(3), snout, .5), f * .86)              # hollow in front of the eye
    if co.v == "forest":                                                                                 # rays from the eye, as on a panther chameleon
        g = math.degrees(math.atan2(y - 3.5, z - 6.6))
        if d < 9 and any(abs((g - b + 180) % 360 - 180) < 60 / d for b in (-150, -110, -60, -20)): return mul(mix(co.BAR[int(male)], ram[2], .25 if male else .45), f)
        return mix(T(interp([(0, 4.4), (.5, 3.2), (1, 2.2)], v)), snout, tip)
    if co.v == "desert": return mul(mix(mix(pale, ram[3], .25 if v < .6 else .55), snout, tip), f)          # pale face, dark snout of a ring-tailed lemur
    return mul(mix(snout, pale, max(0, min(1, (3.5 - z) / 3))), f)                                         # black face in a white frame, as on a sifaka
