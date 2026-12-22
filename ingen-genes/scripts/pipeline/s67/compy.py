"""InGen Genes 2.0.67 - Compsognathus longipes. Few sharp blocks, tiny animal.
Identity: a whip of a tail, longer than all the rest of the body, on a chicken sized runner with long thin shins.
Small details: low pointed head with a big eye, small spaced teeth, short arms with two working fingers and a tiny third one, short fuzz along the neck.
Against the Velociraptor: no wings, no fan on the tail, no sickle claw, pointed snout; against the Gallimimus: teeth, short neck, long tail."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE = "compsognathus", 18.0, .2648
SHUT = (0, 0, 0); SHUTX = .95                                     # the lids wait inside the skull and come out sideways
ST = dict(t6=(-56, 20.6, .8, .8, .8), t5=(-46, 20.2, 1.0, 1.0, .9), t4=(-35, 19.7, 1.3, 1.4, 1.1), t3=(-24, 19.1, 1.7, 1.9, 1.4), t2=(-13, 18.6, 2.3, 2.6, 1.9), t1=(-4, 18.2, 3.0, 3.6, 2.6),
          h1=(3, 18, 3.4, 4.2, 3.1), b1=(9, 18.2, 3.4, 4.8, 3.3), b2=(14, 19.2, 2.8, 3.4, 2.4))
NK = dict(n0=(12, 19.4, 2.7, 4.0, 2.4), n1=(16.6, 25, 2.1, 2.4, 1.8), n2=(19.5, 30, 1.8, 1.9, 1.6))
PIV = dict(body=(0, 18), tail_1=(-4, 18.4), tail_2=(-13, 18.8), tail_3=(-24, 19.2), tail_4=(-35, 19.8), neck_1=(13, 20.6), neck_2=(16.4, 25), head=(19.2, 29.6))


def build(hip=HIP):
    m = D.Model(SP, .55, shadow=.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle1", (3, 1, 9), (0, 3.5, 8.4), (-4, 0, 0), "plume"), box("mantle2", (3, 1, 8), (0, 3.4, .4), (3, 0, 0), "plume")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("pm_mane1", (1, 2, 6), (0, 3.3, .2), (-52, 0, 0), "crest")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.2, 0), ob=2), box("pm_mane2", (1, 2, 6), (0, 2.8, -.7), (-58, 0, 0), "crest")])
    m.add("head", "neck_2", (0, 4.6, 2.8), (0, 0, 0), [
        box("skull", (4, 5, 6), (0, .7, 1.6), (0, 0, 0), "skull"), box("occiput", (3, 4, 2), (0, .5, -1.6), (-24, 0, 0), "skull"),
        *pair("brow", (1, 1, 5), (1.8, 2.75, 1.9), (0, 0, 0), "brow"),
        box("snout", (3, 3, 4), (0, .1, 6.0), (10, 0, 0), "snout"), box("nose", (2, 2, 3), (0, -.6, 9.0), (8, 0, 0), "snout"),
        box("cheek", (3, 1, 4), (0, -2.2, 1.0), (0, 0, 0), "cheek"),
        *[c for i, (z, x) in enumerate(((5.4, 1.0), (7.2, 1.0), (9.2, .55))) for c in pair(f"tooth{i}", (1, 1, 1), (x, -1.8, z), (0, 0, 0), "tooth", -.12)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.15 * k, 1.2, 2.1), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -1.6, .4), (0, 0, 0), [box("jaw", (3, 1, 5), (0, -.5, 5.0), (0, 0, 0), "jaw"), box("jawfront", (2, 1, 3), (0, -.45, 8.4), (-3, 0, 0), "jaw"), box("tongue", (1, 1, 5), (0, -.1, 5.4), (0, 0, 0), "tongue")])
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1.5), wb=.9))
    bone("tail_3", "tail_2", [box("tail3", (3, 3, 13), (0, .1, -5.0), (-3.4, 0, 0), "tail")])
    bone("tail_4", "tail_3", [box("tail4", (2, 2, 12), (0, .1, -5.0), (-2, 0, 0), "tail"), box("tail5", (1, 1, 11), (0, .5, -16.0), (-2, 0, 0), "tail"), box("pm_brush", (2, 2, 8), (0, .5, -15.4), (-2, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 2.9, -1.4, 11.4), (26, 0, k * 4), [box(f"{s}_upper", (2, 5, 2), (0, -1.8, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -3.8, 0), (-84, 0, 0), [box(f"{s}_lower", (2, 4, 2), (0, -1.7, 0), (0, 0, 0), "arm", -.06)])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -3.6, 0), (32, 0, 0), [
            box(f"{s}_palm", (2, 1, 2), (0, -.4, 0), (0, 0, 0), "arm"),
            *[box(f"{s}_f{i}", (1, L, 1), (k * x, -.7 - L / 2, z), (-6, 0, 0), "arm", -.05) for i, (x, L, z) in enumerate(((-.6, 2, .5), (.55, 2, .3), (.6, 1, -.6)))],      # the third is only a stub
            *[box(f"{s}_c{i}", (1, 1, 1), (k * x, -3.0, z), (14, 0, 0), "claw", -.1) for i, (x, z) in enumerate(((-.6, .8), (.55, .6)))]])
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.7, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (3, 6, 6), (k * .3, -.8, 0), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 4, 4), (k * .15, -4.8, .2), (0, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -6.2, 0), (68, 0, 0), [box(f"{s}_calf", (2, 5, 3), (k * .1, -1.8, -.3), (3, 0, 0), "thigh"), box(f"{s}_shank", (1, 6, 2), (0, -6.4, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -9.0, 0), (-46, 0, 0), [box(f"{s}_meta", (1, 7, 1), (0, -2.8, 0), (0, 0, 0), "foot", .1)])
    t = [box(f"{s}_pad", (2, 1, 2), (0, -.5, 0), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 4), ("2", -k * .7, 24, 3), ("4", k * .7, -24, 3)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .4])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5, 0), (0, ya, 0), "foot"), box(f"{s}_claw{n}", (1, 1, 1), o + d * (L + .3) + (0, -.55, 0), (0, ya, 0), "claw", -.08)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -6.0, 0), (14, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def post(mk): fold(mk)


class Coat(R67.Coat):
    JAWY = 1.6
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": 0, "desert": .1, "arctic": .05}
    RAMP = {("forest", 1): [(52, 28, 16), (98, 50, 24), (138, 72, 32), (170, 96, 44), (194, 128, 72), (226, 190, 140), (242, 220, 180)],
            ("forest", 0): [(66, 50, 34), (90, 70, 48), (110, 87, 61), (128, 104, 76), (150, 126, 96), (184, 162, 130), (208, 189, 158)],
            ("desert", 1): [(122, 82, 44), (170, 126, 72), (200, 156, 92), (218, 180, 116), (230, 200, 146), (242, 224, 184), (250, 238, 210)],
            ("desert", 0): [(130, 108, 80), (154, 131, 100), (172, 149, 117), (186, 164, 132), (200, 180, 150), (218, 202, 176), (232, 219, 197)],
            ("arctic", 1): [(54, 60, 74), (90, 98, 114), (128, 136, 150), (164, 171, 182), (196, 201, 208), (226, 229, 232), (244, 245, 246)],
            ("arctic", 0): [(94, 94, 96), (118, 118, 119), (140, 140, 140), (160, 160, 159), (182, 181, 179), (206, 205, 202), (224, 223, 220)]}
    # ridge = mane, eye; dark ring, pale ring, bare leg
    X = {("forest", 1): ((232, 116, 30), (250, 190, 44), (52, 27, 18), (240, 218, 172), (88, 66, 52)), ("forest", 0): ((120, 92, 62), (196, 146, 60), (92, 70, 48), (160, 134, 100), (98, 84, 68)),
        ("desert", 1): ((196, 62, 44), (250, 204, 60), (112, 62, 36), (248, 234, 200), (140, 104, 72)), ("desert", 0): ((166, 136, 100), (204, 162, 74), (146, 118, 86), (204, 184, 150), (150, 128, 102)),
        ("arctic", 1): ((36, 104, 172), (240, 190, 70), (44, 50, 66), (244, 246, 248), (92, 92, 104)), ("arctic", 0): ((134, 138, 144), (184, 160, 96), (120, 120, 123), (202, 202, 200), (118, 116, 116))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 4, 1); m = self.male
        if self.v == "forest": return (1.7 if v > .5 and vnoise(x, y, z, 3.2, 5) > .6 else 0) if m else (1 if v > .45 and vnoise(x, y, z, 4, 5) > .6 else 0)
        if self.v == "desert": return (1.9 if .62 < v < .82 else 0) if m else (1.0 if v > .74 else 0)                      # one clean line along the flank
        return (1.8 if v > .7 + .2 * (n - .5) else 0) if m else (1.1 if v > .5 and q % 6 < 2 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role == "tail" and bone != "tail_1" or c.key == "pm_brush":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s = math.floor(-z); W, B, _ = self.EXTRA[(self.v, int(self.male))]; low = face == "bottom"
            if c.key in ("tail5", "pm_brush") and self.v != "forest": return mul(W, .92 if s % 2 else 1.0)                     # dark tip
            if self.v == "desert":
                if not self.male: return super().texel(bone, c, face, i, j, rw, rh)
                return B if low else mul(W, .95) if s % 9 < 3 else self.ramp[3 if ny > .5 else 4]                           # thin, wide apart rings
            if self.v == "arctic": return super().texel(bone, c, face, i, j, rw, rh)
            return mul(W if s % 8 < 4 else B, .94 if (i + j) % 5 == 0 else 1.0)                                              # half dark, half pale rings
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        if role == "jaw": return MOUTH if face == "top" else T(5, .3)
        if role == "cheek": return MOUTH if face == "front" else T(5.4, .3)
        if role in ("lid", "brow"): return mul(self.ramp[1], 1.0)
        if role == "snout":
            if face == "bottom": return MOUTH
            if key == "nose" and sf and (a, j) == (1, 0): return mul(self.ramp[0], .45)
            if j == rh - 1 and face != "top": return self.ramp[5]
            if key == "snout" and sf and j == 1 and a >= rw - 2: return mul(self.ramp[0], .85)                                  # mask runs onto the snout
            return T(1.8 if face == "top" else 2.8, .3)
        if key == "skull" and sf:                                                                                        # top at y 3.2
            E = {(1, 1): self.eye, (2, 1): (16, 11, 10), (3, 1): mul(self.eye, 1.06), (1, 2): mul(self.eye, .8), (2, 2): (16, 11, 10), (3, 2): mul(self.eye, .75)}
            if (a, j) in E: return E[(a, j)]
            return mul(self.ramp[0], .85) if j in (1, 2) else T(5 if j >= 4 else 3.4 if j == 3 else 2, .3)
        return T(4 if -q[1] < -1 else 2, .4)
