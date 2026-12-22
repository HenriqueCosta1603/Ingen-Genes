"""InGen Genes 2.0.67 - Iguanodon bernissartensis. Few sharp blocks.
Identity: the big conical thumb spike on a heavy hand, long strong arms and a long deep horse-like head with a narrow beak.
Small details: three hoofed middle fingers, a long free little finger, three wide hoofed toes, deep stiff tail.
Against the Parasaurolophus: no crest, no sail, narrow beak instead of a duck bill, thicker arms, heavier body.
Male: longer spike, coloured face and throat (hypothesis). pm_/pf_ cubes belong to one sex."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD = "iguanodon", 40.6, 1.0, True
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24; GAIT = {"run": {1: .686, 2: .32, 3: .15}}      # same speed: shorter ground contact and lower swing, so the knee stays under the back
FY = [32.0]
ST = dict(t5=(-92, 43.4, 1.6, 2.4, 1.6), t4=(-72, 43, 3.0, 5.2, 2.8), t3=(-51, 42.2, 4.8, 8.4, 4.4), t2=(-30, 41.4, 6.8, 11.4, 6.4), t1=(-10, 40.6, 8.6, 13.8, 8.8),
          h1=(6, 40.4, 9.2, 15.4, 10.4), b1=(22, 39.6, 8.8, 16, 10.6), b2=(35, 38.2, 7.4, 13.2, 8.6))
NK = dict(n0=(31, 38.2, 7.0, 12, 7.4), n1=(43, 44.4, 5.2, 7.6, 5.6), n2=(51.4, 52, 4.4, 5.6, 4.6))
PIV = dict(body=(0, 40.6), tail_1=(-10, 41.2), tail_2=(-30, 41.8), tail_3=(-51, 42.4), tail_4=(-72, 43), neck_1=(34, 39.6), neck_2=(43, 44.6), head=(51, 51.4))


def build(hip=HIP):
    m = D.Model(SP, 3.6, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0))])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(2.4, 1), ob=2.6))
    bone("head", "neck_2", [
        box("skull", (8, 12, 10), (0, .4, 3), (0, 0, 0), "skull"), box("occiput", (6, 9, 3), (0, .2, -2.6), (-14, 0, 0), "skull"), box("cheek", (7, 3, 8), (0, -6.6, 1.8), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 5), (3.9, 4.2, 4.4), (4, 0, 0), "brow"),
        box("snout", (7, 8, 9), (0, -.6, 11.4), (3, 0, 0), "snout"), box("nasal", (5, 2, 9), (0, 3.9, 11.4), (11, 0, 0), "bridge"),
        box("beak", (6, 6, 4), (0, -1.6, 17.0), (12, 0, 0), "beak"), box("beaktip", (5, 5, 2), (0, -2.6, 19.4), (14, 0, 0), "beak")], (16, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.15 * k, 2.4, 4.5), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -4.6, 5.4), (0, 0, 0), [box("jaw", (6, 4, 10), (0, -1.9, 4.8), (3, 0, 0), "jaw"), box("jawbeak", (5, 3, 5), (0, -1.6, 11.2), (12, 0, 0), "beak"), box("tongue", (3, 1, 7), (0, .0, 6), (3, 0, 0), "tongue")])
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 3)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.0, FY[0], 31), (18, 0, 0), [box(f"{p}_sh", (8, 17, 11), (0, -2.8, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.2, 0), (-28, 0, 0), [box(f"{p}_fore", (6, 14, 7), (0, -5.6, .2), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.4, .2), (10, 0, 0), [box(f"{p}_hand", (7, 7, 6), (0, -3, .2), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 3, 2), (x, -5, 3.0), (0, 0, 0), "hoof", .06) for i, x in enumerate((-2.3, 0, 2.3))], box(f"{p}_pinky", (1, 5, 2), (k * 3.9, -2.8, -.8), (0, 0, k * 6), "foot")])
    m.add(f"{p}_thumb", f"{p}_foot", (-k * 3.2, -2.0, 2.0), (48, 0, k * -14), [box(f"{p}_tbase", (3, 3, 3), (0, .6, 0), (0, 0, 0), "spike"), box(f"{p}_spike", (2, 4, 2), (0, 3.6, 0), (0, 0, 0), "spike"),
        box(f"pm_{p}_tip", (1, 3, 1), (0, 6.6, 0), (0, 0, 0), "spike"), box(f"pf_{p}_tip", (1, 1, 1), (0, 5.8, 0), (0, 0, 0), "spike")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 8.4, hip - 1.4, -1), (-20, 0, 0), [box(f"{p}_th", (10, 19, 17), (k * .4, -3.4, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (9, 9, 12), (k * .2, -13.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -16.2, 0), (39, 0, 0), [box(f"{p}_calf", (8, 10, 10), (k * .1, -3, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (6, 8, 7), (0, -9.8, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (7, 10, 7), (0, -4, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (9, 3, 8), (0, -9.4, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (3, -14, 4), (-3, 14, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -9.6, 3.6])
        c += [box(f"{p}_toe{i}", (3, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (3, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.8, 0), (-19, 0, 0), c)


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
    RAMP = {("forest", 1): [(48, 43, 31), (72, 63, 39), (106, 91, 50), (136, 117, 64), (164, 144, 86), (202, 186, 134), (224, 211, 168)],
            ("forest", 0): [(64, 58, 44), (84, 76, 58), (104, 94, 72), (121, 110, 85), (142, 130, 103), (174, 161, 131), (196, 184, 155)],
            ("desert", 1): [(98, 70, 50), (138, 104, 74), (178, 142, 104), (204, 170, 128), (222, 192, 152), (238, 217, 184), (246, 231, 206)],
            ("desert", 0): [(130, 112, 92), (150, 131, 109), (168, 149, 125), (184, 165, 140), (200, 181, 156), (219, 203, 180), (231, 218, 199)],
            ("arctic", 1): [(62, 60, 62), (92, 90, 92), (126, 124, 125), (156, 154, 154), (182, 180, 179), (214, 212, 210), (234, 233, 231)],
            ("arctic", 0): [(96, 92, 88), (118, 113, 108), (138, 133, 127), (156, 151, 145), (175, 170, 164), (201, 197, 191), (219, 216, 211)]}
    HEADC = {("forest", 1): ((52, 112, 164), (240, 160, 50)), ("forest", 0): ((132, 122, 98), (166, 122, 62)), ("desert", 1): ((58, 138, 88), (246, 190, 70)), ("desert", 0): ((176, 152, 124), (178, 134, 72)),
             ("arctic", 1): ((222, 138, 44), (240, 186, 78)), ("arctic", 0): ((156, 148, 140), (166, 142, 98))}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 7, 1); m = self.male
        if self.v == "desert": return (1.7 if v > .34 and (q + 4 * (n - .5) + (1 - v) * 4) % 10 < 2.8 else 0) if m else (1 if v > .44 and (q + 4 * (n - .5)) % 10 < 2.2 else 0)
        if self.v == "arctic": return (1.8 if v > .4 and vnoise(x, y, z, 8, 5) > .56 else 0) if m else (1 if v > .46 and vnoise(x, y, z, 7, 5) > .6 else 0)
        return (1.4 if v > .8 + .22 * (n - .5) or (v > .36 and (q + 4 * (n - .5)) % 14 < 3.4) else 0) if m else (1 if v > .66 + .2 * (n - .5) else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "spike":                                                               # pale keratin, darker at the root
            b = (226, 210, 172); return mul(b, (.72 if "tbase" in key and j == rh - 1 else .88 if "tbase" in key else 1) * (1.05 if i % 2 else .96))
        if r in ("neck", "cheek", "jaw") and self.male:                                # coloured throat
            if r == "neck" and self.spine(bone, y, z)[1] < .3 and bone == "neck_2" or r == "cheek" and face != "front" or r == "jaw" and face != "top" and (sf and a > 4 or face == "bottom" and j > 4): return mul(self.ridge, .93 if rnd(i // 2, j // 2, len(key), 4) < .3 else 1.04)
        if r == "bridge": return mix(self.ramp[2], self.ridge, .7 if self.male else .2) if face == "top" else T(2.2, .3)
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
            if sf and j in (1, 2) and a in (1, 2): return mul(self.ramp[0], .55)      # long nostril
            if j == rh - 1 and face != "top": return mul(self.ramp[0], .7)
            return T(2.4 if j < 3 else 3.2, .3)
        if key == "skull" and sf:
            E = {(2, 3): (16, 11, 10), (3, 3): self.eye, (4, 3): mul(self.eye, 1.05), (2, 4): (16, 11, 10), (3, 4): mul(self.eye, .8), (4, 4): mul(self.eye, .76)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 5 and 2 <= j <= 4 or 2 <= a <= 4 and j == 5: return mul(self.ramp[0], .95)
            if a > 5 and 2 <= j <= 3: return mix(self.ridge, self.ramp[3], .2 if self.male else .7)                  # stripe behind the eye in the crest colour
            return T(2 if j < 2 else 3 if j < 8 else 5, .15)
        return T(1.6 if face == "top" else 5 if face == "bottom" else 2.6, .4)
