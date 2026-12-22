"""InGen Genes 2.0.67 - Carnotaurus sastrei. Few sharp blocks.
Identity: two thick brow horns that point out and up over a very short, deep, blunt head.
Small details: slim lower jaw against a deep skull, stump arms with four finger knobs, very broad tail base, cone scales scattered at random, small teeth.
Against the Allosaurus: short tall head, bull horns to the side (not blades), no arms to speak of, straight thick neck, long legs, knobbly skin."""
import random
from kit67 import *
from skin import *
import allo as AL
SP, HIP, SCALE = "carnotaurus", 35.0, 1.0
SHUT = (0, -2.1, 0)
# (z, y, up, down, half width)
ST = dict(t6=(-68, 37.6, 1.2, 1.2, 1.1), t5=(-58, 37.6, 2.0, 2.3, 1.9), t4=(-48, 37.4, 3.0, 3.6, 2.9), t3=(-34, 37, 4.6, 5.8, 4.6), t2=(-20, 36.4, 6.2, 7.6, 6.2), t1=(-7, 35.8, 7.4, 8.4, 7.0),
          h1=(5, 35, 8.0, 9.0, 6.6), b1=(15, 35, 8.0, 11.2, 7.2), b2=(24, 35.4, 7.8, 10.8, 7.0), b3=(31, 36.2, 6.8, 7.0, 5.6))
NK = dict(n0=(26, 36, 7.6, 9.4, 6.2), n1=(33.5, 42, 6.6, 7.4, 5.3), n2=(40.5, 48, 5.8, 6.4, 4.8))
PIV = dict(body=(0, 35), tail_1=(-6, 36), tail_2=(-20, 36.8), tail_3=(-34, 37.2), tail_4=(-48, 37.6), neck_1=(28, 39), neck_2=(33.5, 42.8), head=(40, 47.6))


def scales(bone, a, b, n, seed, dy=0):
    """cone scales standing out of the flank and the back, scattered (the real ones make no rows)"""
    r = random.Random(seed); pz, py = PIV[bone]; A, B = ST[a], ST[b]; hw = max(1, round(1.96 * (A[4] + B[4]) / 2)) / 2; out = []
    for i in range(n):
        t = (i + r.uniform(.15, .85)) / n; z = A[0] + (B[0] - A[0]) * t; y = A[1] + (B[1] - A[1]) * t; up = A[2] + (B[2] - A[2]) * t; s = 1 if (i + seed) % 2 else -1
        big = 2 if i % 3 == 0 else 1
        out.append(box(f"fs{big}", (1, big, big), (s * (hw + .1), y - py + r.uniform(-.5, up - 1.8), z - pz), (0, 0, 0), "scale"))
        if i % 2: out.append(box("fstop", (1, 1, 2), (r.uniform(-hw + 1.5, hw - 1.5), y - py + up + .1, z - pz), (0, 0, 0), "scale"))
    return out


def build(hip=HIP):
    m = D.Model(SP, 3.7, shadow=1.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.98, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("spine", (6, 2, 28), (0, 7.9, 9.5), (0, 0, 0), "torso"), *pair("shoulder", (2, 7, 6), (6.6, -3.6, 25), (-18, 6, 0), "torso"),
        *scales("body", "h1", "b1", 4, 3), *scales("body", "b1", "b2", 5, 8)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-2))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.5, 0), ob=4))
    head(m)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), *scales("tail_1", "t2", "t1", 5, 5)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)), *scales("tail_2", "t3", "t2", 4, 12)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *scales("tail_3", "t4", "t3", 2, 21)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("tail5", (2, 2, 11), (0, .2, -15.2), (0, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 6.8, -5.4, 26.4), (34, 0, k * 10), [box(f"{s}_upper", (3, 5, 3), (k * .2, -1.8, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (k * .2, -4.2, 0), (-24, 0, 0), [box(f"{s}_lower", (2, 2, 2), (0, -.8, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -1.7, 0), (0, 0, 0), [box(f"{s}_f{i}", (1, 1, 1), (x, -.4 - .15 * i, z), (0, 0, 0), "arm", -.1) for i, (x, z) in enumerate(((-.6, .6), (.6, .6), (-.6, -.6), (.6, -.6)))])
        leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -3.6"""
    m.add("head", "neck_2", (0, 5, 6), (0, 0, 0), [
        box("skull", (10, 12, 8), (0, 1.2, 3.6), (0, 0, 0), "skull"),
        box("occiput", (8, 10, 5), (0, 1.4, -1.4), (-20, 0, 0), "skull"),
        *pair("brow", (2, 2, 6), (4.6, 6.3, 4.8), (3, 0, 0), "brow"),
        box("lacrimal", (9, 10, 3), (0, 1.4, 8.6), (0, 0, 0), "snout"),
        box("snout", (8, 9, 5), (0, .95, 11.4), (5, 0, 0), "snout"),
        box("premax", (7, 8, 3), (0, .3, 14.8), (9, 0, 0), "snout"),
        box("nasal", (4, 1, 6), (0, 5.9, 11.4), (7, 0, 0), "nasal"),
        box("masseter", (9, 5, 7), (0, -5.2, 2.4), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((8.6, 1, 3.9), (10.4, 2, 3.4), (12.2, 2, 3.4), (14.0, 1, 2.9), (15.6, 2, 2.9))) for c in pair(f"tooth{i}", (1, n, 1), (x, -3.1 - n / 2, z), (12, 0, 0), "tooth", -.08)]])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"horn_{s}", "head", (3.4 * k, 6.4, 5.4), (-4, 0, k * 40), [
            box(f"{s}_hornbase", (4, 3, 5), (0, .9, 0), (0, 0, 0), "horn"), box(f"{s}_hornmid", (3, 3, 4), (0, 3.4, -.2), (0, 0, 0), "horn"),
            box(f"pm_{s}_horn", (2, 3, 2), (0, 6.2, -.5), (0, 0, 0), "horn"), box(f"pf_{s}_horn", (2, 1, 2), (0, 5.3, -.4), (0, 0, 0), "horn")])
        m.add(f"{s}_lid", "head", (4.8 * k, 6.3, 5.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -3.4, 1.4), (0, 0, 0), [
        box("jaw", (8, 3, 6), (0, -1.6, 5.6), (-2, 0, 0), "jaw"), box("jawfront", (7, 2, 5), (0, -1.1, 10.8), (0, 0, 0), "jaw"), box("chin", (5, 2, 2), (0, -.6, 13.8), (4, 0, 0), "jaw"),
        box("tongue", (4, 1, 7), (0, .1, 8.6), (0, 0, 0), "tongue"),
        *pair("ltooth1", (1, 1, 1), (2.9, .3, 9), (0, 0, 0), "tooth"), *pair("ltooth2", (1, 1, 1), (2.9, .3, 12), (0, 0, 0), "tooth")])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 5.8, hip, 0), (-38, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -5), (6.0, 7.2, 3.3), (7.4, 7.8, 4.0), "thigh", o=(0, 1), wt=.94, wb=.84, xc=(-k * .8, k * .5), **q),
        *loft(f"{s}_th2", (0, -5), (0, -15), (7.4, 7.6, 3.8), (3.8, 3.8, 2.8), "thigh", o=(1, 1), wt=.96, wb=.84, xc=(k * .5, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -15, 0), (68, 0, 0), [
        box(f"{s}_calf", (5, 11, 8), (k * .2, -3.2, -.8), (4, 0, 0), "shin"), box(f"{s}_shank", (4, 11, 4), (k * .2, -11.4, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -15.6, 0), (-50, 0, 0), [box(f"{s}_meta", (4, 11, 4), (k * .1, -4.6, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 2, 4), (0, -1.0, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 2.1, 20, 6), ("4", k * 2.1, -20, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 2, 2), o + d * (L + .6) + (0, -1.1, 0), (0, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -9.6, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(AL.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(34, 34, 24), (56, 54, 34), (82, 78, 44), (108, 102, 56), (138, 130, 78), (178, 166, 114), (208, 194, 146)],
            ("forest", 0): [(54, 48, 38), (74, 66, 50), (94, 84, 62), (114, 102, 76), (136, 122, 94), (164, 150, 118), (190, 176, 144)],
            ("desert", 1): [(66, 32, 26), (104, 52, 36), (138, 74, 48), (170, 98, 62), (198, 134, 90), (222, 180, 134), (238, 210, 170)],
            ("desert", 0): [(104, 76, 60), (128, 95, 74), (150, 114, 90), (168, 133, 107), (187, 156, 129), (207, 182, 155), (222, 203, 178)],
            ("arctic", 1): [(32, 36, 44), (54, 60, 70), (80, 87, 97), (108, 116, 124), (144, 151, 156), (194, 198, 199), (226, 228, 226)],
            ("arctic", 0): [(78, 80, 82), (98, 100, 101), (117, 119, 119), (137, 138, 137), (162, 162, 159), (191, 190, 185), (214, 212, 206)]}
    HEADC = {("forest", 1): ((172, 44, 32), (246, 190, 46)), ("forest", 0): ((118, 98, 68), (180, 138, 62)), ("desert", 1): ((52, 40, 42), (250, 200, 54)),
             ("desert", 0): ((142, 106, 82), (190, 144, 64)), ("arctic", 1): ((44, 100, 160), (242, 196, 84)), ("arctic", 0): ((124, 128, 132), (164, 146, 98))}
    HORN = {("forest", 1): (58, 48, 42), ("forest", 0): (112, 98, 76), ("desert", 1): (222, 196, 148), ("desert", 0): (164, 136, 104), ("arctic", 1): (50, 54, 64), ("arctic", 0): (106, 108, 112)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 6, 1); b = vnoise(x, y, z, 6, 4); m = self.male
        if self.v == "forest":                                                       # male: big dark islands with a black heart; female: soft mottling
            if v < .34: return 0
            return (2.4 if b > .74 else 1.5 if b > .6 else 0) if m else (1.2 if vnoise(x, y, z, 4, 5) > .6 else 0)
        if self.v == "desert":                                                       # male: broad saddles that narrow downwards; female: thin broken bars
            if m: return 2.0 if (q + 3 * (n - .5)) % 17 < 9 * min(1, max(0, (v - .38) / .5)) else 0
            return 1.3 if v > .42 and (q + 3 * n) % 9 < 2 and n > .38 else 0
        if m: return 2.0 if v + .16 * (n - .5) > .62 else 0                            # dark cape with a clean lower edge
        return 1.3 if v > .5 and vnoise(x, y, z, 5, 5) > .56 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role == "scale": return mul(mix(self.ramp[4], self.ridge, .1 if self.male else 0), 1.12 if face == "top" or j == 0 else .92 if face != "bottom" else .75)
        if c.role == "horn":
            h = self.HORN[(self.v, int(self.male))]; tip = "pm_" in c.key or "pf_" in c.key
            return mul(mix(h, self.ramp[1], .5 if "base" in c.key and j >= rh - 1 else 0), (1.28 if tip else 1.0) * (.84 if j % 2 and face not in ("top", "bottom") else 1.06))
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; hy = -q[1]
        if role == "nasal": return mul(mix(self.ramp[2], self.ridge, .75 if self.male else .2), .9 if (i // 2 + j // 2) % 2 else 1.06)
        if self.male and role == "snout" and face != "bottom" and hy > 3 and key != "premax": return mul(mix(self.ramp[2], self.ridge, .7), 1.05 if face == "top" else .95)
        if key == "skull" and self.male and face == "top": return mul(mix(self.ramp[2], self.ridge, .7), .94 if (i // 2 + j // 2) % 2 else 1.04)
        if key == "skull" and sf and self.male and 5 <= j <= 9 and a <= 7: return mul(mix(self.ramp[2], self.ridge, .75), 1.0) if (a in (1, 2) and j < 9) or (a in (4, 5) and j < 8) else T(3, .3)      # two war stripes under the eye
        if key == "skull" and sf and j >= 5: return T(3 if j < 8 else 4, .4)
        return super().head(c, face, i, j, rw, rh, q, nr, x, y, z, side, T)
