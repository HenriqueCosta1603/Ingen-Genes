"""InGen Genes 2.0.67 - Parasaurolophus walkeri. Few sharp blocks.
Identity: the long hollow tube crest that carries on the line of the snout and sweeps back over the neck.
Small details: low arched sail over tall back spines, broad flat bill, groove between the two tubes of the crest, mitten hand with one small free finger, three hoofed toes.
Male: long banded crest, colour; female: short crest (hypothesis). pm_/pf_ cubes belong to one sex."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD = "parasaurolophus", 38.6, 1.0, True
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24; GAIT = {"run": {1: .762, 2: .28, 3: .15}}      # same speed: shorter ground contact and lower swing, so the knee stays under the back
FY = [29.0]
ST = dict(t5=(-84, 42.4, 1.4, 2.0, 1.4), t4=(-66, 41.8, 2.6, 4.4, 2.4), t3=(-47, 41, 4.2, 7.4, 3.8), t2=(-28, 40, 6.2, 10.4, 5.6), t1=(-10, 39, 8.0, 12.6, 7.8),
          h1=(5, 38.4, 8.8, 14.4, 9.4), b1=(19, 37.6, 8.4, 14.8, 9.4), b2=(31, 36.6, 7.0, 12, 7.6))
NK = dict(n0=(27, 36.6, 6.6, 11, 6.6), n1=(38, 42, 4.8, 6.6, 5), n2=(46, 49.4, 4, 4.8, 4))
PIV = dict(body=(0, 38.6), tail_1=(-10, 39.6), tail_2=(-28, 40.4), tail_3=(-47, 41.2), tail_4=(-66, 41.8), neck_1=(30, 38), neck_2=(38, 42), head=(45.6, 48.8))


def build(hip=HIP):
    m = D.Model(SP, 3.9, shadow=1.5); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8), **k})

    def sail(bone, key, a, b, h, w=4):
        """low ridge over the back spines, half sunk into the body"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; za, ya, zb, yb = A[0], A[1] + A[2], B[0], B[1] + B[2]; an = -math.degrees(math.atan2(yb - ya, zb - za))
        return [box(key, (w, h + 2, math.hypot(zb - za, yb - ya) + 1.4), (0, (ya + yb) / 2 - py + h / 2 - 1, (za + zb) / 2 - pz), (an, 0, 0), "sail")]

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0)),
        *sail("body", "sail1", "t1", "h1", 3), *sail("body", "sail2", "h1", "b1", 3), *sail("body", "sail3", "b1", "b2", 2)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(2.4, 1), ob=2.6))
    bone("head", "neck_2", [
        box("skull", (8, 10, 10), (0, .6, 3), (0, 0, 0), "skull"), box("occiput", (6, 8, 3), (0, .2, -2.6), (-14, 0, 0), "skull"), box("cheek", (7, 3, 8), (0, -5.4, 1.8), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 5), (3.9, 3.4, 4.4), (4, 0, 0), "brow"),
        box("snout", (6, 6, 9), (0, -.8, 11), (6, 0, 0), "snout"), box("bridge", (4, 4, 11), (0, 3.2, 9.2), (22, 0, 0), "bridge"),
        box("beak", (8, 4, 4), (0, -2.0, 16.4), (14, 0, 0), "beak"), box("beaktip", (9, 2, 3), (0, -3.5, 18.4), (14, 0, 0), "beak")], (12, 0, 0))
    m.add("crest", "head", (0, 4.6, 7), (20, 0, 0), [box("crest_a", (4, 6, 12), (0, 0, -5.6), (0, 0, 0), "crest")])
    m.add("crest_2", "crest", (0, .4, -10), (-7, 0, 0), [box("pm_crest_b", (4, 5, 11), (0, 0, -4.6), (0, 0, 0), "crest"), box("pf_crest_b", (4, 5, 4), (0, -.1, -1.8), (-10, 0, 0), "crest"), box("pf_crest_t", (3, 3, 2), (0, -.8, -4), (-24, 0, 0), "crest")])
    m.add("crest_3", "crest_2", (0, 0, -9), (-12, 0, 0), [box("pm_crest_c", (3, 5, 9), (0, 0, -4), (0, 0, 0), "crest"), box("pm_crest_d", (3, 3, 3), (0, -.4, -9), (-14, 0, 0), "crest")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.15 * k, 1.6, 4.5), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -3.8, 5.4), (0, 0, 0), [box("jaw", (6, 3, 10), (0, -1.6, 4.8), (3, 0, 0), "jaw"), box("jawbeak", (7, 2, 5), (0, -1.3, 11), (14, 0, 0), "beak"), box("tongue", (3, 1, 7), (0, -.1, 6), (3, 0, 0), "tongue")])
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3)), *sail("tail_1", "sail4", "t2", "t1", 2)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 3)), *sail("tail_2", "sail5", "t3", "t2", 1, 3)])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.0, FY[0], 27.4), (18, 0, 0), [box(f"{p}_sh", (6, 15, 9), (0, -2.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.6, 0), (-28, 0, 0), [box(f"{p}_fore", (4, 14, 5), (0, -5.4, .2), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.4, .2), (10, 0, 0), [box(f"{p}_mitt", (5, 6, 5), (0, -2.6, .2), (0, 0, 0), "foot"), box(f"{p}_hoof", (4, 3, 2), (0, -4.2, 2.4), (0, 0, 0), "hoof", .06), box(f"{p}_pinky", (1, 4, 2), (k * 2.8, -1.8, -1), (0, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.6, hip - 1, -1), (-22, 0, 0), [box(f"{p}_th", (9, 18, 16), (k * .4, -3.4, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (8, 8, 11), (k * .2, -13, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -15.8, 0), (42, 0, 0), [box(f"{p}_calf", (7, 9, 9), (k * .1, -3, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (5, 8, 6), (0, -9.6, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (6, 10, 6), (0, -4, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (8, 3, 7), (0, -9.4, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.7, -16, 4), (-2.7, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -9.6, 3])
        c += [box(f"{p}_toe{i}", (3, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (3, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.6, 0), (-20, 0, 0), c)


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(42, 54, 34), (60, 78, 46), (80, 101, 58), (102, 124, 70), (130, 148, 90), (176, 178, 126), (206, 202, 158)],
            ("forest", 0): [(66, 60, 42), (86, 78, 55), (104, 95, 68), (122, 112, 82), (143, 132, 100), (174, 162, 128), (196, 184, 152)],
            ("desert", 1): [(112, 66, 48), (150, 94, 66), (182, 124, 86), (206, 152, 108), (222, 178, 136), (238, 212, 176), (246, 228, 200)],
            ("desert", 0): [(130, 106, 86), (152, 126, 103), (170, 144, 119), (186, 160, 134), (201, 177, 151), (220, 200, 176), (232, 216, 196)],
            ("arctic", 1): [(44, 52, 64), (64, 75, 90), (90, 103, 118), (118, 131, 144), (150, 161, 171), (198, 205, 210), (226, 230, 232)],
            ("arctic", 0): [(88, 92, 96), (108, 112, 116), (128, 132, 135), (146, 150, 152), (166, 169, 170), (194, 196, 196), (214, 215, 215)]}
    HEADC = {("forest", 1): ((212, 84, 36), (240, 172, 50)), ("forest", 0): ((138, 118, 80), (166, 122, 62)), ("desert", 1): ((44, 104, 150), (246, 194, 70)), ("desert", 0): ((172, 136, 108), (178, 134, 72)),
             ("arctic", 1): ((184, 50, 66), (240, 192, 84)), ("arctic", 0): ((146, 144, 150), (166, 142, 98))}
    BAND = {"forest": (240, 206, 130), "desert": (246, 222, 170), "arctic": (238, 232, 226)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 7, 1); m = self.male
        if self.v == "desert": return (1.5 if v > .4 and vnoise(x, y, z, 7, 5) > .56 else 0) if m else (1 if v > .46 and vnoise(x, y, z, 6, 5) > .6 else 0)
        if self.v == "arctic": return (1.8 if v > .62 + .2 * (n - .5) else 0) if m else (1 if v > .7 + .2 * (n - .5) else 0)
        return (1.4 if v > .38 and (q + 5 * (n - .5) - (1 - v) * 4) % 11 < 4 else 0) if m else (1 if v > .46 and (q + 5 * (n - .5)) % 11 < 3 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); band = mix(self.BAND[self.v], self.ridge, 0 if self.male else .6)
        if r == "sail":
            t = 1.6 - self.marks(z, .8, x, y, z) * .6
            return mix(self.ramp[max(0, round(t))], self.ridge, .5 if self.male else .25) if face == "top" or (sf and j == 0) else T(t + .6, .4)
        if r == "crest":                                                               # tube: distance runs from the snout to the tip
            d = {"crest": 0, "crest_2": 10, "crest_3": 19}[bone] + q[2]; col = self.ridge
            if d < 5: col = mix(self.ramp[2], self.ridge, max(0, d) / 5)
            if d > 7 and math.floor(d) % 6 < 2: col = band
            if sf and j == rh // 2 and rh > 3: col = mul(col, .74)                     # groove between the two tubes
            return mul(col, 1.08 if face == "top" else .78 if face == "bottom" else .92 if face == "back" else 1)
        if r == "bridge": return mix(self.ramp[2], self.ridge, .45 if self.male else .2) if face == "top" else T(2.2, .3)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s + 27 if r == "neck" else z
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z))
        if r == "leg":
            out = nr[0] * side; hi = y > 22; v = max(.38, min(.8, y / 46))
            return T(round(interp(self.TONE, v) - (self.marks(z, v + .1, x, y, z) if out > -.5 and bone[0] == "b" and y > 27 else 0) if hi else 3) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 and face not in ("top", "bottom") else 0), .2 if hi else .15)
        if r == "foot": return T(2.6, .3)
        if r == "hoof": return mul((104, 92, 78), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "tongue": return TONGUE
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((104, 90, 70), 1.14 if face == "top" else .66 if bone == "head" and j == rh - 1 else 1)
        if r == "jaw": return MOUTH if face == "top" else T(5, .1)
        if r == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 else T(5, .1)
        if r in ("lid", "brow"): return mul(self.ramp[1], .95)
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j in (1, 2) and a in (1, 2, 3) and not (j == 1 and a == 3): return mul(self.ramp[0], .55)      # long nostril
            if j == rh - 1 and face != "top": return mul(self.ramp[0], .7)
            return T(2.4 if j < 3 else 3.2, .3)
        if key == "skull" and sf:
            E = {(2, 3): (16, 11, 10), (3, 3): self.eye, (4, 3): mul(self.eye, 1.05), (2, 4): (16, 11, 10), (3, 4): mul(self.eye, .8), (4, 4): mul(self.eye, .76)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 5 and 2 <= j <= 4 or 2 <= a <= 4 and j == 5: return mul(self.ramp[0], .95)
            if a > 5 and 2 <= j <= 3: return mix(self.ridge, self.ramp[3], .2 if self.male else .7)                  # stripe behind the eye in the crest colour
            return T(2 if j < 2 else 3 if j < 7 else 4.6, .3)
        return T(1.6 if face == "top" else 5 if face == "bottom" else 2.6, .4)
