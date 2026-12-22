"""InGen Genes 2.0.67 - Gallimimus bullatus. Few sharp blocks.
Identity: the "ostrich mimic": very long legs, a tall thin neck and a small head with a long toothless beak.
Small details: big side-facing eye, hands with three long even claws, slim cannon with three short toes, arm plumes only as display.
Against the Oviraptor: no crest, no tall beak, neck and legs twice as long, no tail fan."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE, LIGHT = "gallimimus", 41.0, .6735, True
SHUT = (0, 0, 0); SHUTX = .95
ST = dict(t5=(-79, 46.6, 1.0, 1.0, .9), t4=(-62, 45.4, 1.7, 1.9, 1.5), t3=(-44, 44.0, 2.6, 3.1, 2.3), t2=(-26, 42.8, 4.0, 5.0, 3.6), t1=(-8, 41.8, 5.6, 7.2, 5.0),
          h1=(6, 41, 6.2, 8.4, 5.6), b1=(18, 41.2, 5.8, 9.0, 5.6), b2=(27, 43, 4.6, 6.4, 4.1))
NK = dict(n0=(23.5, 43.6, 4.4, 8.2, 3.9), n1=(32, 51.5, 3.3, 3.8, 3.0), n2=(35.6, 58.6, 2.7, 2.9, 2.5), n3=(37.6, 65, 2.4, 2.5, 2.1), n4=(39.4, 71, 2.2, 2.3, 2.0))
PIV = dict(body=(0, 41), tail_1=(-8, 42.4), tail_2=(-26, 43.2), tail_3=(-44, 44.2), tail_4=(-62, 45.4), neck_1=(25, 45.4), neck_2=(32, 51.6), neck_3=(35.6, 58.6), neck_4=(37.6, 65), head=(39, 70.4))


def build(hip=HIP):
    m = D.Model(SP, 3.0, shadow=1.0); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle1", (8, 2, 13), (0, 5.4, 15.5), (-6, 0, 0), "plume"), box("mantle2", (9, 2, 14), (0, 5.8, 3), (0, 0, 0), "plume"), box("mantle3", (7, 2, 12), (0, 5.4, -8.5), (5, 0, 0), "plume")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("ruff", (7, 6, 7), (0, .6, 1.4), (-44, 0, 0), "plume")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1, 1)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1, 0), ob=2))
    bone("head", "neck_4", [
        box("skull", (6, 6, 7), (0, 1.6, 1.6), (0, 0, 0), "skull"), box("occiput", (5, 5, 3), (0, 1.2, -2.0), (-26, 0, 0), "skull"),
        box("crown", (4, 1, 6), (0, 4.8, .8), (0, 0, 0), "crown"), *pair("brow", (1, 1, 5), (2.8, 4.1, 2.2), (0, 0, 0), "brow"),
        box("snout", (5, 4, 4), (0, .7, 6.6), (11, 0, 0), "snout"), box("beak", (4, 3, 5), (0, .0, 10.6), (7, 0, 0), "beak"), box("beaktip", (3, 2, 3), (0, -.6, 14.1), (10, 0, 0), "beak"),
        box("cheek", (5, 2, 5), (0, -2.0, .8), (0, 0, 0), "cheek")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.15 * k, 2.1, 2.1), (0, 0, 0), [box(f"{s}_lid", (1, 3, 4), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -1.4, .4), (0, 0, 0), [box("jaw", (4, 1, 7), (0, -.4, 5.4), (0, 0, 0), "jaw"), box("jawfront", (3, 1, 6), (0, -.35, 11.4), (-2, 0, 0), "beak"), box("tongue", (2, 1, 8), (0, -.05, 7), (0, 0, 0), "tongue")])
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), box("plume1", (6, 2, 14), (0, 3.6, -9), (4, 0, 0), "plume")])
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("vane4", (7, 1, 12), (0, .7, -10), (-4, 0, 0), "vane"), box("vane5", (5, 1, 6), (0, 1.4, -18), (-4, 0, 0), "vane")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 5.2, -.6, 21.5), (44, 0, 0), [box(f"{s}_upper", (3, 11, 4), (0, -4.4, 0), (0, 0, 0), "arm"), box(f"{s}_covert", (1, 8, 11), (k * 1.8, -4.2, -3), (-34, 0, 0), "covert")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -9.4, 0), (-102, 0, 0), [box(f"{s}_lower", (2, 10, 3), (0, -4.2, 0), (0, 0, 0), "arm"),
            box(f"{s}_wing1", (1, 8, 14), (k * 1.3, 1.6, -4.4), (62, 0, 0), "wing"), box(f"{s}_wing2", (1, 5, 11), (k * .8, -3.4, -4.6), (50, 0, 0), "wing")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -8.8, 0), (30, 0, 0), [box(f"{s}_palm", (3, 4, 2), (0, -1.4, 0), (0, 0, 0), "arm"),
            *[box(f"{s}_c{i}", (1, 5, 1), (x, -5.4, z), (-8, 0, 0), "claw", -.05) for i, (x, z) in enumerate(((-1.1, 0), (0, .5), (1.1, 0)))]])
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 4.8, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (6, 12, 13), (k * .4, -1.4, -.4), (4, 0, 0), "thigh"), box(f"{s}_th2", (5, 9, 9), (k * .2, -8.6, 0), (0, 0, 0), "thigh")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.6, 0), (68, 0, 0), [
        box(f"{s}_calf", (4, 10, 6), (k * .1, -3.4, -.6), (3, 0, 0), "thigh"), box(f"{s}_shank", (3, 11, 3), (0, -12.4, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -17.6, 0), (-46, 0, 0), [box(f"{s}_hock", (3, 3, 4), (0, -.2, -.2), (0, 0, 0), "foot", .1), box(f"{s}_meta", (2, 13, 3), (0, -7, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (4, 2, 4), (0, -.4, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 6), ("4", k * 1.2, -20, 4), ("2", -k * 1.2, 20, 4)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.6])
        t += [box(f"{s}_toe{n}", (2 if n == "3" else 1, 1, L), o + d * (L / 2) + (0, -.9, 0), (0, ya, 0), "foot", 0 if n == "3" else .04), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .7) + (0, -.9, 0), (0, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -13.6, 0), (14, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def post(mk):
    m = mk.m
    for nm in ("rest", "sleep"):                                                    # belly on the ground, arms tucked along the flanks
        a = mk.A[nm]; B = a["bones"]
        for s in "lr":
            for b, r in (("arm", -8), ("forearm", -4), ("hand", -36)):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [r, 0, 0]
            B[s + "_arm"]["position"] = {"0": [0, 3, 0]}
        rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["body"].cubes for p in BA.corners(m, "body", c, rot, pos).values())
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .05, 2)
        for _ in range(14):                                                          # shoulders shrug until hands and plumes clear the ground
            rot, pos = BA.pose_from_anim(a, 0.0); low = {b: min(float(-p[1]) for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values()) for b in ("l_arm", "l_forearm", "l_hand")}
            if min(low.values()) > .1: break
            for s in "lr": B[s + "_arm"]["position"]["0"][1] = round(B[s + "_arm"]["position"]["0"][1] + .25, 2)
        print(nm, low, B["l_arm"]["position"]["0"], B["l_arm"]["rotation"]["0"], B["l_forearm"]["rotation"]["0"], B["l_hand"]["rotation"]["0"])
    fold(mk)


class Coat(R67.Coat):
    JAWY = 1.4
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(26, 24, 26), (38, 35, 36), (52, 47, 46), (68, 61, 58), (98, 88, 80), (152, 140, 126), (190, 178, 162)],
            ("forest", 0): [(62, 52, 42), (82, 69, 55), (100, 85, 68), (118, 101, 81), (140, 121, 98), (172, 153, 127), (196, 179, 153)],
            ("desert", 1): [(92, 50, 28), (128, 74, 40), (156, 96, 54), (180, 120, 72), (202, 150, 100), (228, 196, 150), (240, 218, 180)],
            ("desert", 0): [(122, 98, 70), (146, 120, 88), (164, 137, 102), (180, 153, 117), (196, 170, 135), (216, 195, 162), (230, 213, 184)],
            ("arctic", 1): [(44, 47, 56), (80, 84, 94), (120, 124, 132), (154, 158, 163), (184, 187, 190), (216, 218, 220), (238, 239, 240)],
            ("arctic", 0): [(100, 98, 96), (122, 119, 116), (142, 139, 135), (160, 157, 153), (180, 177, 173), (204, 202, 198), (222, 220, 217)]}
    # upper neck skin, eye; plume, plume tip, leg
    X = {("forest", 1): ((180, 90, 82), (226, 150, 50), (226, 220, 208), (246, 243, 236), (122, 84, 76)), ("forest", 0): ((142, 120, 100), (170, 116, 60), (112, 94, 76), (160, 142, 118), (104, 90, 78)),
        ("desert", 1): ((70, 138, 152), (244, 180, 60), (72, 42, 28), (240, 224, 190), (150, 110, 80)), ("desert", 0): ((176, 152, 122), (188, 134, 70), (140, 113, 82), (206, 184, 150), (146, 122, 96)),
        ("arctic", 1): ((222, 158, 62), (236, 178, 66), (40, 43, 52), (240, 241, 242), (92, 94, 102)), ("arctic", 0): ((152, 146, 138), (174, 136, 88), (120, 117, 114), (200, 197, 192), (118, 114, 110))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    BEAK = {("forest", 1): (206, 112, 88), ("forest", 0): (112, 96, 82), ("desert", 1): (222, 170, 92), ("desert", 0): (138, 116, 90), ("arctic", 1): (232, 176, 80), ("arctic", 0): (126, 120, 114)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 6, 1); m = self.male
        if self.v == "desert": return (1.7 if v > .3 and (q + 3 * (n - .5) + (1 - v) * 3) % 10 < 3.4 else 0) if m else (1 if v > .4 and (q + 3 * (n - .5)) % 7 < 2 else 0)
        if self.v == "arctic": return (2 if v > .62 + .2 * (n - .5) else 0) if m else (1 if v > .45 and vnoise(x, y, z, 5, 5) > .6 else 0)
        return (-1 if .3 < v < .7 and vnoise(x, y, z, 7, 5) > .62 else 0) if m else (1.2 if v > .4 and vnoise(x, y, z, 4.4, 5) > .6 else 0)

    def wing(self, d, along, i, j):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]
        if d < .22: return mix(self.ramp[2], W, .35)
        c = B if d > .78 else W
        return mul(c, .84 if along % 2 == 0 else 1.0)

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role in ("thigh", "neck", "beak"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
            if c.role == "beak":
                b = self.BEAK[(self.v, int(self.male))]
                if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
                if c.key == "beaktip" or (bone == "jaw" and nz > .7): b = mix(b, (40, 34, 34), .6)
                if c.key == "beak" and face in ("east", "west") and j == 0 and (rw - 1 - i if side < 0 else i) == 3: return (34, 26, 26)
                return mul(b, 1.08 if face == "top" else .9 if j == rh - 1 else 1.0)
            if c.role == "thigh":
                out = nr[0] * side; v = max(.36, min(1, (y - 16) / 32)); return T(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if y > 30 and out > -.5 else 0) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 else 0))
            if bone in ("neck_3", "neck_4") or (bone == "neck_2" and y > 56.5):                            # short down over coloured skin
                f = .86 if nr[2] < -.5 or face == "top" else 1.16 if nr[2] > .5 else 1.0
                return mul(self.ridge, f * (.93 if math.floor(y) % 3 == 0 else 1.0))
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; b = self.BEAK[(self.v, int(self.male))]
        if role == "jaw": return MOUTH if face == "top" else mul(mix(b, self.ramp[4], .5), .95)
        if role == "cheek": return MOUTH if face == "front" else mul(self.ridge, 1.12)
        if role in ("lid", "brow"): return mul(self.ramp[1], .95)
        if role == "crown": return mul(self.ramp[1], .9 if i % 2 else 1.08)
        if role == "snout":
            if face == "bottom": return MOUTH
            return mul(mix(b, self.ridge, .6), 1.06 if face == "top" else 1.2 if j == rh - 1 else 1.0)
        if key == "skull" and sf:
            if 1 <= a <= 4 and 1 <= j <= 3: return (16, 11, 10) if a in (2, 3) and j in (1, 2, 3) and not (a == 2 and j == 1) else (250, 246, 236) if (a, j) == (2, 1) else mul(self.eye, 1.0 if j < 3 else .78)
            return mul(self.ramp[1], 1.0) if j == 0 else mul(self.ridge, 1.14) if j == 4 else mul(self.ridge, .95)
        return mul(self.ramp[2], 1.0) if face == "top" or key == "occiput" else mul(self.ridge, 1.0)
