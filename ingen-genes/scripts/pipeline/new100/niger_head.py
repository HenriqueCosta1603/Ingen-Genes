"""InGen Genes, head of the Nigersaurus, sculpted on its own at twice the size (2 x 2 texels per model pixel) and joined to the neck afterwards.
Measured on Sereno et al. 2007, fig. 1A, B and G: skull twice as long as it is wide, deepest at the eye, a long convex face, waist in front of the eye and a muzzle that widens little by little.
The bare bone of the muzzle is 1.5 times as wide as the skull roof; with eyes, cheeks and jaw muscles on it and rounded corners the living head is much more even, here about 1.1.
Teeth: a thin row just under the lip. Guess: lips, the soft nostrils high on the face, the skin folds."""
from kit67 import *
from skin import *
K = 2                                                              # everything below is in half pixels: x, y up, z towards the lips
#        z, top, bottom, half width of the upper head
UP = [(-8, 2.8, -4.4, 4.4), (-2, 5.6, -5.6, 5.9), (3.5, 6.6, -5.8, 6.4), (9, 6.3, -5.8, 6.3), (15, 4.5, -5.4, 5.6), (21, 1.8, -5.2, 6.2), (24, .5, -5.1, 6.6)]
LO = [(-2, -4.4, -7.8, 4.8), (7, -4.6, -8.9, 5.35), (15, -4.65, -8.6, 4.9), (20, -4.75, -8.2, 5.4), (22.6, -5.0, -7.9, 5.7)]
JAW = (0, -2.9, .8)                                                # hinge, in model pixels


def tube(key, S, role, org=(0, 0), **k):
    out = []
    for i, (a, b) in enumerate(zip(S, S[1:])):
        (za, ta, ba, wa), (zb, tb, bb, wb) = a, b; ya, yb = (ta + ba) / 2, (tb + bb) / 2
        out += loft(f"{key}{i}", (za - org[0], ya - org[1]), (zb - org[0], yb - org[1]), (ta - ya, ya - ba, wa), (tb - yb, yb - bb, wb), role, **{**dict(o=(.6, .6), wt=.6, wb=.8, hs=.66, diag=1), **k})
    return out


def arc(key, y, F, h, half, role, d=5):
    """the straight front edge at z = F with two bevelled corners: a square mouth, but a rounded one"""
    return [box(key, (2 * (half - 2.2), h, d), (0, y, F - d / 2), (0, 0, 0), role), *pair(key + "c", (5, h, 4), (half - 1.1 - 1.74, y - .16, F - 1.95 - .98), (0, 60.6, 0), role)]


def add(m, parent, at, pitch):
    """hangs the finished head on the neck"""
    m.add("head", parent, at, (pitch, 0, 0), fine([
        *tube("hs", UP, "hskin"),
        *arc("lip", -2.9, 27.6, 4, 6.7, "hlip"), *arc("peg", -5.4, 27.3, 1, 6.3, "hpeg", 2), box("roof", (8, 3, 6), (0, -1.0, 24.4), (17, 0, 0), "hskin"),
        *pair("brow", (2, 2, 8), (5.3, 5.5, 4.6), (4, 5, -20), "hbrow"), *pair("eye", (2, 5, 5), (6.0, 2.4, 5.2), (0, 6, 0), "heye"),
        *pair("cheek", (2, 6, 9), (5.6, -3.2, 3.4), (10, 4, 0), "hskin"),                          # jaw muscle, from behind the eye down to the jaw
        *pair("nos", (3, 2, 7), (2.4, 3.6, 14.4), (17, 6, -14), "hnose"), *pair("pm_nare", (2, 2, 5), (2.5, 4.6, 14.2), (17, 6, -14), "hnare")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.05 * k, 1.2, 2.6), (0, 0, 0), fine([box(f"{s}_lid", (2, 5, 6), (0, 0, 0), (0, 6 * k, 0), "hlid", .06)], K))
    o = (JAW[2] * K, JAW[1] * K)
    m.add("jaw", "head", JAW, (0, 0, 0), fine([
        *tube("hj", LO, "hjaw", o, wt=.9, wb=.8, hs=.95, diag=0),
        *arc("jlip", -7.0 - o[1], 26.8 - o[0], 2, 6.2, "hjlip"), *arc("jpeg", -5.6 - o[1], 25.9 - o[0], 1, 5.4, "hpeg", 2),
        box("tongue", (5, 1, 13), (0, -4.6 - o[1], 14 - o[0]), (0, 0, 0), "tongue")], K))


EYE = {(1, 1): "i", (2, 1): "p", (3, 1): "g", (0, 2): "d", (1, 2): "i", (2, 2): "p", (3, 2): "i", (4, 2): "d", (1, 3): "s", (2, 3): "p", (3, 3): "s"}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); sf = face in ("east", "west"); a = i if w[0] > 0 else rw - 1 - i
    x, y, z = q[0], -q[1], -q[2]                                                                     # in the head, model pixels
    if bone == "jaw": y += JAW[1]; z += JAW[2]
    x, y, z = abs(x) * K, y * K, z * K; ram = co.ramp
    T = lambda t, amp=.35: co.tone(t, c, face, i, j, x * 1.3, y * 1.3, z * 1.3, amp)
    top, bot = interp([(s[0], s[1]) for s in UP], z), -8.6; v = (y - bot) / (top - bot)
    if r == "tongue": return TONGUE
    if r == "hpeg": return (200, 188, 156) if i % 2 == 0 else (158, 142, 112)
    if r == "heye":
        if not sf: return ram[1]
        e = EYE.get((a, j)); eye = co.eye
        return {"i": eye, "p": (15, 12, 11), "g": mix(eye, (255, 246, 220), .55), "d": ram[1], "s": mul(eye, .76)}.get(e, ram[0] if j == 0 and 0 < a < 4 else ram[2])
    if r in ("hbrow", "hlid"): return T(1.9 if r == "hbrow" else 2.0, .15)
    if r in ("hnare", "hnose") and face == "top" and (i if q[0] < 0 else rw - 1 - i) == 0 and 2 <= j <= rh - 2: return mul(ram[0], .9)      # the slit, on the outer edge
    if r == "hnare":                                                                                 # soft swelling of the grown male, only tinted
        if sf and j == 1 and 1 <= a <= 3: return mul(ram[0], .7)
        return mul(mix(ram[2], co.X, .24), 1.05 if face == "top" else .95)
    if r == "hnose":
        if sf and 2 <= a <= 4: return mul(ram[0], .6)
        return mix(ram[2], co.X, .16 if co.male else .12)
    if face == "bottom" and bone == "head" and z > 9 and nr[1] < 0 and x < 4: return MOUTH
    if bone == "jaw" and face == "top": return MOUTH if x < 3.4 else GUM if x < 4.4 else mul(ram[1], .95)
    if r in ("hlip", "hjlip"):                                                                       # one thin horny line at the edge of the mouth
        edge = j == rh - 1 if r == "hlip" else j == 0
        if face not in ("top", "bottom") and edge: return mix(ram[1], co.HORN, .4)
        return T(2.4 + .5 * j if r == "hlip" and face not in ("top", "bottom") else 2.3 if r == "hlip" else 4.0, .3)
    if bone == "jaw":
        if sf and j == 0 and z > 7: return mul(ram[2], .82)                                          # line of the mouth
        return T(3.9 if v > .22 else 5.0, .25)
    # skin of the face: dark crown, middle tone, pale throat; the pattern of the body fades out on the snout
    t = interp([(0, 5.2), (.24, 4.4), (.40, 3.4), (.62, 2.8), (.80, 2.3), (.95, 1.7)], v)
    f = max(0, 1 - max(0, z - 6) / 12); n = vnoise(x, y, z, 5, 4)
    if co.v == "forest":
        if abs(y - (-1.0 + .10 * z)) < .75 and z < 19: return T(4.9 if co.male else 3.9, .15)        # the pale stripe of the neck runs on under the eye
    elif co.v == "desert":
        if v > .5 and (z + 2 * n) % 6.5 < 2.1 and z < 21: t -= (1.1 if co.male else .6) * (.4 + .6 * f)
    elif v > .52 + .1 * n and z < 17: t -= (1.0 if co.male else .5) * f
    if sf and (y - 1.0) ** 2 + (z + 1.6) ** 2 < 1.3: return mul(ram[0], .9)                          # ear
    if 7.2 < (y - 2.4) ** 2 + (z - 5.2) ** 2 < 17 and x > 4: t -= .5                                  # soft shade round the eye, no colour
    if sf and 11 < z < 23 and y < -1.5 and (z * .9 + y) % 5 < .9: t -= .55                            # folds of the cheek
    return T(t)
