"""InGen Genes 2.0.67 - great horned owl (living animal). Few sharp blocks. Three real birds: forest = brown woodland owl,
desert = pale sandy pallescens (south-western deserts), arctic = whitish subarcticus (northern taiga).
Identity: upright egg of feathers, wide head as broad as the chest, flat face with a dark rim, white V of the brows running up into two ear tufts.
Small details: yellow eyes that look forward, hooked bill between white whiskers, white bib, barred belly, feathered feet with two toes ahead and one out.
Sexes alike in colour (fact): male with the wider white bib, female with heavier bars; the larger female is in GeneAnimal."""
from kit67 import *
from skin import *
SP, HIP, SCALE, SHADOW = "owl", 7.0, .26, .25
LIDBONE, SHUTZ = "lids", 1.25
LABEL = {"forest": "da floresta", "desert": "do deserto", "arctic": "do norte"}
ST = dict(b0=(-3.4, 5.2, 2.4, 4.4, 3.8), b1=(-2.4, 9.4, 3.2, 5.6, 5.2), b2=(-1.0, 14.4, 3.6, 5.6, 5.8), b3=(.4, 19.2, 3.2, 3.8, 4.6))
PIV = dict(body=(0, 7.0), neck_1=(.2, 18.4), head=(.5, 20.2), tail_1=(-4.6, 8.4))
L1, L2, L3 = 3.0, 3.2, 1.7


def build(hip=HIP):
    m = D.Model(SP, .55, shadow=SHADOW)

    def seg(key, a, b, role, **k):
        A, B = ST[a], ST[b]; return loft(key, (A[0], A[1] - 7), (B[0], B[1] - 7), A[2:], B[2:], role, side=False, **{**dict(wt=.8, wb=.82), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("vent", "b0", "b1", "body", o=(0, 1)), *seg("mid", "b1", "b2", "body", o=(1, 1)), *seg("chest", "b2", "b3", "body", o=(1, 0)),
        *pair("flank", (2, 10, 6), (5.1, 6.0, -.6), (18, 0, 0), "body"), box("breast", (8, 7, 2), (0, 7.4, 4.1), (12, 0, 0), "body"),
        box("bellytuft", (7, 5, 2), (0, .6, 2.5), (20, 0, 0), "body"), box("mantle", (8, 7, 2), (0, 9.0, -4.2), (16, 0, 0), "back")])
    bone("tail_1", "body", [box("tail_mid", (4, 1, 8), (0, -2.4, -1.9), (-58, 0, 0), "tail"), *pair("tail_out", (2, 1, 7), (2.2, -2.0, -1.3), (-58, -8, 0), "tail", -.05), box("tail_root", (5, 3, 3), (0, -.2, .2), (-40, 0, 0), "back")])
    bone("neck_1", "body", [box("ruff", (9, 3, 8), (0, .8, -.2), (4, 0, 0), "back"), box("bib", (7, 3, 2), (0, .1, 4.3), (14, 0, 0), "bib"), *pair("bibside", (2, 2, 3), (4.0, .5, 3.1), (8, 24, 0), "bib")])
    bone("head", "neck_1", [
        box("skull", (11, 7, 7), (0, 3.7, -.1), (0, 0, 0), "head"), box("crown", (9, 2, 6), (0, 7.4, -.4), (0, 0, 0), "head"), box("nape", (8, 6, 2), (0, 3.6, -4.0), (-6, 0, 0), "head"), *pair("temple", (1, 5, 5), (5.8, 3.8, -.5), (0, 0, 0), "head"),
        box("front", (4, 2, 2), (0, 7.1, 2.8), (-28, 0, 0), "head"), box("chin", (6, 2, 2), (0, .4, 2.6), (10, 0, 0), "chin"),
        *pair("disc", (5, 7, 1), (2.6, 3.7, 3.7), (0, -12, 0), "disc"), *pair("rim", (1, 7, 2), (5.45, 3.8, 2.6), (0, -12, 0), "rim"), *pair("rimlow", (4, 1, 1), (3.1, .1, 3.5), (0, -12, -14), "rim"),
        *pair("eye", (3, 3, 1), (2.55, 4.2, 4.0), (0, -12, 0), "eye"), *pair("brow", (4, 1, 2), (2.7, 6.45, 4.0), (0, -12, -22), "brow"), *pair("whisk", (1, 3, 1), (1.35, 2.2, 4.5), (0, -20, -16), "whisk"),
        box("bridge", (1, 3, 1), (0, 5.0, 4.3), (-8, 0, 0), "whisk"), box("bill", (2, 2, 2), (0, 3.1, 4.9), (16, 0, 0), "beak", -.05), box("billtip", (1, 2, 1), (0, 1.7, 5.6), (10, 0, 0), "beak", .08)])
    m.add("lids", "head", (0, 4.2, 4.0), (0, 0, 0), [box(f"lid{s}", (3, 3, 1), (2.55 * k, 0, -1.12), (0, -12 * k, 0), "lid", .06) for s, k in (("_l", 1), ("_r", -1))])
    m.add("jaw", "head", (0, 1.7, 3.6), (0, 0, 0), [box("jaw", (1, 1, 2), (0, -.5, .9), (0, 0, 0), "jawbeak", .15)])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_tuft", "head", (k * 3.9, 7.0, 1.8), (-12, 0, -k * 26), [box(f"{s}_tuft1", (4, 3, 2), (0, .8, 0), (0, 0, 0), "tuft"), box(f"{s}_tuft2", (3, 3, 1), (k * .3, 2.9, -.2), (0, 0, 0), "tuft"), box(f"{s}_tuft3", (2, 2, 1), (k * .8, 4.7, -.3), (0, 0, -k * 8), "tuft", -.05)])
        m.add(f"{s}_foldedwing", "body", (k * 5.4, 10.6, .4), (0, 0, 0), [
            box(f"{s}_shoulder", (2, 6, 7), (k * .7, -1.9, -.6), (16, 0, k * 4), "wing"), box(f"{s}_covert", (2, 6, 8), (k * .8, -5.6, -2.2), (18, 0, 0), "wing", -.06), box(f"{s}_second", (1, 6, 7), (k * .7, -9.4, -3.7), (20, 0, 0), "quill")])
        m.add(f"{s}_hand", f"{s}_foldedwing", (k * 1.3, -5, -2), (0, 0, 0), [
            box(f"{s}_prim1", (1, 8, 4), (k * .3, -2.8, -.6), (22, 0, 0), "quill"), box(f"{s}_prim2", (1, 7, 3), (k * .1, -5.2, -2.7), (25, 0, 0), "quill"), box(f"{s}_prim3", (1, 5, 2), (k * -.1, -7.2, -4.6), (28, 0, 0), "quill")])
        m.add(f"{s}_thigh", None, (k * 2.6, hip, -.6), (-42, 0, 0), [box(f"{s}_th1", (4, 5, 5), (0, -1.2, -.2), (0, 0, 0), "leg")])
        m.add(f"{s}_shin", f"{s}_thigh", (0, -L1, 0), (64, 0, 0), [box(f"{s}_drum", (4, 4, 4), (0, -1.2, -.2), (0, 0, 0), "leg"), box(f"{s}_cuff", (3, 2, 3), (0, -2.9, 0), (0, 0, 0), "leg", .1)])
        m.add(f"{s}_foot", f"{s}_shin", (0, -L2, 0), (-26, 0, 0), [box(f"{s}_tarsus", (3, 2, 3), (0, -.8, 0), (0, 0, 0), "leg", .12)])
        T = [("in", -.9, 1.9, 10), ("mid", .7, 2.1, -8), ("out", 1.8, .9, -58)]
        m.add(f"{s}_toe", f"{s}_foot", (0, -L3, 0), (4, 0, 0), [box(f"{s}_pad", (3, 1, 3), (0, -.5, .2), (0, 0, 0), "foot", .1), *[q for n, x, z, a in T for q in (
            box(f"{s}_{n}", (1, 1, 3), (k * x, -.55, z), (0, k * a, 0), "foot", .15), box(f"{s}_{n}c", (1, 1, 2), (k * x + 2.1 * math.sin(math.radians(-k * a)), -.7, z + 2.1 * math.cos(math.radians(a))), (14, k * a, 0), "claw", -.18))],
            box(f"{s}_hind", (1, 1, 2), (-k * .3, -.6, -1.9), (0, 0, 0), "claw", -.12)])
    return m


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    HIP = HIP
    # dark ... light, upper parts
    RAMP = {("forest", 1): [(38, 28, 22), (56, 41, 31), (77, 57, 42), (99, 75, 55), (124, 96, 70), (152, 122, 91), (186, 158, 122)],
            ("forest", 0): [(34, 24, 18), (50, 35, 26), (69, 49, 35), (90, 65, 46), (114, 85, 60), (141, 110, 79), (174, 143, 106)],
            ("desert", 1): [(84, 66, 50), (108, 87, 66), (133, 109, 83), (156, 131, 102), (178, 153, 122), (199, 176, 145), (222, 204, 176)],
            ("desert", 0): [(76, 58, 42), (98, 77, 57), (122, 97, 72), (146, 119, 90), (169, 142, 109), (190, 164, 131), (212, 190, 158)],
            ("arctic", 1): [(74, 72, 74), (104, 102, 103), (138, 136, 135), (170, 168, 165), (197, 195, 191), (219, 217, 212), (238, 237, 233)],
            ("arctic", 0): [(66, 62, 62), (92, 88, 87), (124, 119, 116), (156, 151, 146), (184, 179, 172), (208, 203, 196), (230, 226, 219)]}
    # face, belly ground, bar, foot
    X = {"forest": ((164, 100, 62), (206, 176, 134), (60, 42, 32), (196, 164, 122)), "desert": ((214, 170, 122), (236, 220, 192), (134, 108, 80), (234, 216, 186)), "arctic": ((196, 190, 182), (222, 219, 212), (104, 100, 99), (224, 221, 214))}
    HEADC = {k: ((0, 0, 0), (250, 200, 38)) for k in RAMP}
    WHITE = (246, 243, 235)

    def back(self, c, face, i, j, x, y, z, t=2.6):
        """mottled feathers: 2 px groups, pale tips now and then, dark shaft marks"""
        t += (vnoise(x, y, z, 4, 5) - .5) * 3.2 + (1.5 if self.v == "arctic" else 0); r = rnd(i // 2, j // 2, sum(map(ord, c.key)))
        if r > .86: t += 2.2
        elif r < .16: t -= 1.3
        return self.ramp[max(0, min(6, round(t)))]

    def belly(self, x, y, z):
        """fine bars across, broken every few pixels; blotches on the breast"""
        _, g, bar, _ = self.X[self.v]; row = math.floor(y); col = math.floor((x + row * 1.7) / 3); n = rnd(col, row, 3); step = 4 if self.v == "arctic" else 3
        p = {"forest": .76, "desert": .64, "arctic": .62}[self.v] + (0 if self.male else .12)
        if y > 16.2 and n < p - .32: return mix(bar, g, .12)
        if row % step == 0 and n < p: return mix(bar, g, .1 if self.v == "forest" else .22)
        return mul(mix(g, self.ramp[4], .28 if rnd(col, row // 2, 8) > .7 else .05), 1)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        fc, ground, bar, foot = self.X[self.v]; r, key = c.role, c.key; R = self.ramp; shade = 1.06 if nr[1] > .7 else .8 if nr[1] < -.7 else 1
        px, py = int(nx * c.w), int(ny * c.h); ax = px if key.endswith("_l") else c.w - 1 - px                      # 0 = next to the bill
        if r == "body":
            if key == "bellytuft" and face != "top" and ny < .25 and rnd(i, 4) > .5: return None
            front = z > interp([(6, -2.6), (10, -1.2), (15, .6), (19, 1.6)], y)
            return mul(self.belly(x, y, z) if front else self.back(c, face, i, j, x, y, z), shade)
        if r == "bib":
            if face == "front" or sf:
                edge = ny < .34 and (rnd(i // 2, 6) > (.8 if self.male else .35)); return mul(bar if edge else self.WHITE, shade * (.95 if (i // 2 + j) % 3 == 0 else 1))
            return mul(self.WHITE, .86)
        if r in ("back", "head"):
            t = 2.4 if r == "head" else 2.7
            if r == "head" and face == "top" and abs(x) < 1: t -= 1                                             # dark line over the crown
            return mul(self.back(c, face, i, j, x, y, z, t), shade)
        if r == "chin": return mul(self.WHITE if ny < .5 else fc, .92)
        if r == "disc":
            if face != "front": return mul(R[1], 1)
            if ax == 0: return mul(self.WHITE, .95)
            ring = math.hypot(ax - 2, py - 3)
            if ring < 2.1: return mul(mix(fc, R[0], .45), 1)                                                     # dark ring close around the eye
            return mul(fc, 1.08 if (ax + py) % 2 else .92)
        if r == "rim": return mul(mix(R[0], (18, 14, 12), .5 if self.v != "desert" else .1), 1.1 if face == "top" else 1)
        if r == "eye":
            if face != "front": return mul(R[0], .7)
            if (px, py) == (1, 1): return (10, 8, 8)
            if key.endswith("_l") and (px, py) == (0, 2) or key.endswith("_r") and (px, py) == (0, 2): return (255, 236, 150)   # light on the same side in both eyes
            return mul(self.eye, .86 if py == 0 else 1)
        if r == "lid": return mul(mix(fc, self.WHITE, .3), .72 if py == 0 else 1)
        if r == "brow":
            if face == "bottom": return mul(R[0], .8)
            return mul(mix(self.WHITE, R[2], .55 if ax == 3 else 0), 1 if face != "back" else .8)
        if r == "whisk": return mul(self.WHITE, .9 if py % 2 else 1)
        if r in ("beak", "jawbeak"):
            if face == ("bottom" if key == "bill" else "top" if r == "jawbeak" else ""): return MOUTH
            return mul((66, 62, 64), 1.35 if face == "top" or key == "bill" and py == 1 else .8 if key == "billtip" and py == 0 else 1)
        if r == "tuft":
            if face == "front" and (ax if 0 else (px if key[0] == "l" else c.w - 1 - px)) == 0 and key[-1] != "3": return mul(mix(fc, R[5], .55), 1)     # pale inner edge
            return mul(R[0 if key[-1] != "1" or rnd(i // 2, j // 2, 5) > .4 else 2], 1.12 if face == "front" else 1)
        if r == "wing":
            inner = nr[0] * side < -.5
            if inner: return mul(mix(ground, R[4], .4), .9)
            if key.endswith("covert") and ny < .18: return mul(R[6], 1) if rnd(i // 2, 5) > .45 else R[1]             # pale tips close the coverts
            if key.endswith("shoulder") and ny < .2 and rnd(i // 2, 9) > .35: return mul(mix(R[6], self.WHITE, .5), 1)   # white row on the shoulder
            return mul(self.back(c, face, i, j, x, y, z, 2.3), shade)
        if r in ("quill", "tail"):
            if r == "tail": along = c.d - 1 - int(nz * c.d) if face in ("top", "bottom") or sf else 0
            else: along = c.h - 1 - int(ny * c.h) + {"second": 1, "prim1": 0, "prim2": 3, "prim3": 0}.get(key[2:], 0)
            wide = px if r == "tail" else int(nz * c.d); dark = (along // 2) % 2
            if r == "quill" and nr[0] * side < -.5: return mul(mix(ground, R[2], .75 if dark else .1), .95)               # pale underside, barred
            col = R[2 if self.v == "arctic" else 1] if dark else R[6 if self.v == "arctic" else 4]
            if r == "quill" and ny < .16 and wide % 2 and c.h > 5 and key.endswith("second"): return None                  # notched edge
            return mul(col, (.9 if wide % 2 else 1.04) * (.86 if face == "bottom" else 1))
        if r == "leg":
            if self.v == "forest" and rnd(i // 2, j, 7) > .74: return mul(mix(foot, bar, .4), shade)
            return mul(foot, shade * (.93 if rnd(i // 2, j // 2, sum(map(ord, key))) > .6 else 1))
        if r == "foot": return mul(foot, .7 if face == "bottom" else .95 if (i + j) % 2 else 1)
        if r == "claw": return mul((44, 40, 40), 1.3 if face == "top" else 1)
        return R[3]


# clip: length, speed m/s, part of the step on the ground, foot lift, body bounce
GAIT = {"walk": (.44, .34, .6, 1.6, .3), "run": (.34, .9, .36, 2.4, .7)}
STYLE = {"walk": (5, 2, 0, 30), "run": (20, 3, 0, 44)}                          # lean, neck nod, wings held off, fold of the foot
NECKRUN = [6]; FOOTZ = 0; TIP = 4.2


def wings(rot, pos, t, name, sn):
    """walking: waddle, wings shut. Running: wings open and beating to help, the hand slides out to lengthen the wing"""
    if name == "walk": rot["body"][2] = sn(t, 5, .25); rot["head"][2] = -rot["body"][2]
    for s, k in (("l", 1), ("r", -1)):
        if name == "run": spread(rot, pos, s, k, 74 + sn(2 * t, 22), 1, sn(2 * t, 12, -.2))
        rot[f"{s}_tuft"] = [sn(2 * t, 4, .2) - (24 if name == "run" else 0), 0, 0]


def spread(rot, pos, s, k, up, out, hand=0):
    rot[f"{s}_foldedwing"] = [-16 * out, 0, k * up]; rot[f"{s}_hand"] = [-14 * out, 0, k * hand]; pos[f"{s}_hand"] = [0, -5.5 * out, 1.2 * out]


def poses(B):
    sn, keys, m = B.sn, B.keys, B.m; al = [b for b in m.order if b != "lids"]

    def idle(t):                                                      # looks far to one side, then almost behind itself; tilts the head; shakes the feathers
        yaw, tilt = keys([(0, 0, 0), (.06, 0, 0), (.11, 75, 0), (.24, 75, 0), (.27, 60, 0), (.33, 60, 0), (.42, -125, 0), (.55, -125, 0), (.62, 0, 0), (.66, 0, 22), (.74, 0, 22), (.78, 0, 0), (1, 0, 0)], t)
        sh, = keys([(0, 0), (.82, 0), (.85, 1), (.91, 1), (.95, 0), (1, 0)], t); br = sn(2 * t); w = math.sin(2 * math.pi * 20 * t) * sh; pos = {"root": [0, 0, 0]}
        rot = {"body": [.6 * br, 0, 4 * w], "neck_1": [-.4 * br, yaw * .2, 0], "head": [-.2 * br, yaw * .8, tilt - 9 * w], "jaw": [0, 0, 0], "tail_1": [2 * br, 10 * w, 0]}
        for s, k in (("l", 1), ("r", -1)): rot[f"{s}_foldedwing"] = [0, 0, k * (.5 + .5 * br + 13 * sh + 5 * w * k)]; rot[f"{s}_tuft"] = [sn(3 * t, 3), 0, -k * 6 * sh]; B.leg(rot, pos, s, 0, 0, 0, 0)
        return rot, pos

    def attack(t):                                                    # jumps with the wings open and both feet thrown forward
        up, op, dz, dy, me = keys([(0, 0, 0, 0, 0, 0), (.2, -1.6, .5, 0, 0, 0), (.45, 6, 1, 6, 7, -46), (.6, 5.4, 1, 6.6, 5.6, -40), (.82, -.8, .5, 0, 0, 0), (1, 0, 0, 0, 0, 0)], t); f = max(0, dy / 7); pos = {"root": [0, up, 0]}
        rot = {"body": [-26 * f, 0, 0], "neck_1": [8 * f, 0, 0], "head": [16 * f, 0, 0], "jaw": [26 * f, 0, 0], "tail_1": [-26 * f, 0, 0]}
        for s, k in (("l", 1), ("r", -1)): spread(rot, pos, s, k, 88 * op + 22 * f * math.sin(t * 14), op); rot[f"{s}_tuft"] = [-30 * f, 0, 0]; B.leg(rot, pos, s, dz, dy, me, me * 1.25)
        return rot, pos

    def sleep(t):                                                     # sits low on the feet, fluffed up, chin on the bib, tufts down
        br = sn(t, .6); pos = {"root": [0, -2.2, 0]}; rot = {"body": [2 + br, 0, 0], "neck_1": [6, 0, 0], "head": [10 - br * .5, 0, 0], "tail_1": [10, 0, 0]}
        for s, k in (("l", 1), ("r", -1)): rot[f"{s}_foldedwing"] = [0, 0, k * (3 + br)]; rot[f"{s}_tuft"] = [-34, 0, 0]
        er = [B.leg(rot, pos, s, 0, 0, 0, 0) for s in "lr"]
        if t == 0: print("sleep reach", er, "all", round(B.low(rot, pos, al), 2))
        return rot, pos
    return {"idle": B.bake(8.0, idle, 160), "attack": B.bake(.7, attack, 14, False), "sleep": B.bake(4.0, sleep, 8)}
