"""InGen Genes 2.0.67 - Brachiosaurus altithorax. Few sharp blocks.
Identity: the giraffe build: arms longer than the legs, back sloping down to a short tail, neck carried high.
Small details: tall nasal arch over a broad flat muzzle with the nostrils near the front, column hand with one thumb claw, three claws on the hind foot.
Against the Diplodocus: high shoulders, short thick tail without a whip, arched nose, deep chest.
Male: taller arch, coloured bands on the neck (hypothesis). pm_/pf_ cubes belong to one sex."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD = "brachiosaurus", 57.0, 1.3, True
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20
FY = [62.0]
ST = dict(t6=(-126, 36, 1.6, 2.0, 1.6), t5=(-101, 37, 3.2, 3.8, 3.0), t4=(-77, 40.4, 5.2, 6.2, 5.0), t3=(-54, 45.2, 8, 9, 7.6), t2=(-32, 50.6, 11.4, 12.6, 10.8), t1=(-11, 55, 14.6, 17, 15),
          h1=(8, 57.4, 16, 20.6, 18.6), b1=(29, 60.4, 17, 23, 20.4), b2=(48, 64.4, 16.4, 22, 17.4), b3=(57, 68, 12.8, 15.4, 12.4))
NK = dict(n0=(51, 67, 14.4, 19, 12.4), n1=(67, 85, 10.6, 13.2, 9.8), n2=(82, 103, 8.6, 10.2, 7.8), n3=(96, 119.6, 7.2, 8.2, 6.6), n4=(110, 134.6, 6.2, 6.8, 5.6), n5=(124, 147, 5.4, 6.0, 5.0))
PIV = dict(body=(0, 57), tail_1=(-11, 56), tail_2=(-32, 51), tail_3=(-54, 45.6), tail_4=(-77, 40.6), tail_5=(-101, 37.2), neck_1=(54, 70), neck_2=(67, 85), neck_3=(82, 103), neck_4=(96, 119.6), neck_5=(110, 134.6), head=(123.4, 146.6))


def build(hip=HIP):
    m = D.Model(SP, 12.5, shadow=2.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0))])
    for i in range(5): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 2, o=(0 if not i else 1.4, 1), ob=7 if not i else 2, ot=0 if not i else 3.6))
    bone("head", "neck_5", [
        box("skull", (10, 11, 10), (0, .4, 3), (0, 0, 0), "skull"), box("occiput", (7, 8, 3), (0, -1.4, -2.4), (-18, 0, 0), "skull"), box("cheek", (9, 3, 8), (0, -6.2, 1.8), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 5), (4.9, 3.7, 4.4), (0, 0, 0), "brow"),
        box("snout", (9, 7, 7), (0, -1.8, 11), (3, 0, 0), "snout"), box("muzzle", (10, 6, 6), (0, -2.6, 16.4), (5, 0, 0), "muzzle"),
        box("arch", (7, 4, 8), (0, 5.6, 4.2), (0, 0, 0), "arch"), box("arch_front", (6, 5, 10), (0, 2.5, 10.4), (34, 0, 0), "arch"), box("pm_arch", (5, 2, 7), (0, 8.2, 4.3), (0, 0, 0), "arch")], (16, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (4.15 * k, 1.9, 4.5), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -4.8, 5.4), (0, 0, 0), [box("jaw", (8, 3, 9), (0, -1.6, 4.4), (4, 0, 0), "jaw"), box("jawfront", (9, 3, 6), (0, -2.2, 10.6), (5, 0, 0), "jaw"), box("tongue", (5, 1, 9), (0, -.3, 6.6), (4, 0, 0), "tongue")])
    for i in range(1, 6): bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", seg(f"tail_{i}", f"tail{i}", f"t{i + 1}", f"t{i}", "tail", i < 3, o=(0, 3 if i < 4 else 2)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 15.4, FY[0], 46), (6, 0, 0), [box(f"{p}_sh", (12, 23, 18), (k * .3, -5.4, 0), (0, 0, k * -3), "leg"), box(f"{p}_arm", (11, 19, 14), (0, -23, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -31, 0), (-9, 0, 0), [box(f"{p}_fore", (10, 24, 12), (0, -10.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -21.6, 0), (3, 0, 0), [box(f"{p}_hand", (11, 9, 11), (0, -4.6, .3), (0, 0, 0), "foot"), box(f"{p}_thumb", (2, 3, 5), (-k * 5.4, -6.6, 4.6), (12, k * 18, 0), "hoof"),
        *[box(f"{p}_nail{i}", (3, 2, 2), (x, -8.1, 5.4), (0, 0, 0), "hoof") for i, x in enumerate((-3.6, 0, 3.6))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 14.2, hip - 5, -2), (-8, 0, 0), [box(f"{p}_th", (14, 24, 23), (k * .5, -4, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (13, 14, 17), (0, -18.6, .6), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -25, 0), (12, 0, 0), [box(f"{p}_shank", (12, 21, 14), (0, -8.6, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_sole", (14, 8, 15), (0, -4, .6), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((-5, 6, 5), (0, -4, 4), (5, -14, 4))):
        c.append(box(f"{p}_claw{i}", (3, 3, L), (-x * -k, -6.6, 8.4), (8, k * yaw, 0), "hoof"))
    m.add(f"{p}_foot", f"{p}_lower", (0, -19, 0), (-4, 0, 0), c)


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
    RAMP = {("forest", 1): [(38, 46, 46), (56, 67, 66), (80, 94, 90), (104, 118, 110), (130, 142, 130), (178, 182, 160), (204, 206, 184)],
            ("forest", 0): [(66, 68, 60), (84, 86, 76), (104, 106, 94), (122, 123, 109), (142, 142, 126), (176, 173, 152), (198, 194, 172)],
            ("desert", 1): [(92, 54, 40), (126, 76, 54), (162, 104, 72), (188, 130, 92), (208, 156, 116), (230, 200, 164), (240, 218, 188)],
            ("desert", 0): [(122, 98, 80), (142, 116, 95), (162, 135, 111), (178, 151, 126), (195, 170, 145), (217, 197, 173), (228, 212, 190)],
            ("arctic", 1): [(44, 48, 62), (64, 70, 88), (90, 98, 118), (116, 125, 145), (146, 155, 172), (200, 208, 216), (226, 232, 236)],
            ("arctic", 0): [(88, 90, 96), (108, 111, 117), (128, 132, 138), (146, 150, 155), (166, 170, 174), (198, 201, 203), (217, 220, 221)]}
    HEADC = {("forest", 1): ((198, 88, 44), (236, 170, 60)), ("forest", 0): ((128, 122, 100), (160, 122, 66)), ("desert", 1): ((36, 122, 128), (246, 196, 80)), ("desert", 0): ((166, 136, 110), (170, 128, 72)),
             ("arctic", 1): ((226, 176, 60), (240, 190, 84)), ("arctic", 0): ((140, 142, 144), (160, 140, 100))}
    TONE = [(0, 6), (.14, 5.6), (.22, 4.6), (.30, 3.6), (.42, 3.0), (.70, 2.7), (.82, 2.0), (.93, 1.4), (1, 1.2)]

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 10, 1); m = self.male
        if self.v == "desert": return (2 if v > .4 and (q + 7 * (n - .5) + (1 - v) * 6) % 19 < 6 else 0) if m else (1 if v > .5 and (q + 7 * (n - .5)) % 19 < 4 else 0)
        if self.v == "arctic": return (1.6 if v > .64 + .26 * (n - .5) else 0) if m else (1 if v > .74 + .24 * (n - .5) else 0)
        return (1.7 if v > .36 and vnoise(x, y, z, 11, 5) > .55 else 0) if m else (1 if v > .42 and vnoise(x, y, z, 10, 5) > .6 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "arch":                                                                # accent grows out of the skin colour towards the top
            b = T(2 if face == "top" else 3, .2); k = max(0, min(1, math.floor(-q[1] - 1.5) / 4))
            return mix(b, mul(self.ridge, 1.05 if face == "top" else .92), k) if self.male else b
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s if r == "neck" else z
            if r == "torso" and z > 45 and abs(x) > 7: v = max(v, .5)                    # hollow between arm and neck: skin colour, not belly
            if v < .5 and face == "top" and r == "torso": v = .5
            if r == "neck" and self.male and s > 84 and v > .4 + .1 * (vnoise(x, y, z, 6, 3) - .5) and math.floor(s) % 15 < 6: return mul(self.ridge, .92 if rnd(i // 2, j // 2, len(key), 4) < .25 else 1.0)      # display bands
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z))
        if r == "leg":
            out = nr[0] * side; hi = y > 34; v = max(.38, min(.8, y / 68))
            return T(round(interp(self.TONE, v) - (self.marks(z, v + .1, x, y, z) if out > -.5 and bone[0] == "b" and y > 38 else 0) if hi else 3) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 and face not in ("top", "bottom") else 0), .2 if hi else .15)
        if r == "foot": return T(3, .2)
        if r == "hoof": return mul((104, 92, 78), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "tongue": return TONGUE
        if r == "jaw": return MOUTH if face == "top" else T(5, .1)
        if r == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 else T(5, .1)
        if r in ("lid", "brow"): return mul(self.ramp[1], .95)
        if r in ("snout", "muzzle"):
            if face == "bottom": return MOUTH
            if r == "muzzle" and sf and j in (0, 1) and a in (2, 3): return mul(self.ramp[0], .55)      # nostril near the front
            if j == rh - 1 and face != "top": return mul(self.ramp[0], .7)
            return T(2.4 if face == "top" or j < 2 else 3, .3)
        if key == "skull" and sf:
            E = {(2, 3): (16, 11, 10), (3, 3): self.eye, (4, 3): mul(self.eye, 1.05), (2, 4): (16, 11, 10), (3, 4): mul(self.eye, .8), (4, 4): mul(self.eye, .76)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 5 and 2 <= j <= 4 or 2 <= a <= 4 and j == 5: return mul(self.ramp[0], .95)
            if a > 5 and 2 <= j <= 3: return mix(self.ridge, self.ramp[3], .2 if self.male else .7)                  # stripe behind the eye in the crest colour
            return T(2 if j < 2 else 3 if j < 8 else 5, .15)
        return T(1.6 if face == "top" else 5 if face == "bottom" else 2.6, .4)
