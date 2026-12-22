"""InGen Genes 2.0.67 - Dilophosaurus wetherilli. Few sharp blocks.
Identity: two thin tall crests, side by side, open in a V, from the snout to behind the eyes.
Small details: notch in the upper jaw behind the snout tip, long upper teeth, slender S neck, long grasping hands with a tiny fourth finger, very long thin tail.
No frill, no venom: both are inventions of the film.
Against the Allosaurus: plates along the head instead of two horns, much lighter, notched snout; against the Baryonyx: two crests, short snout, small claws."""
from kit67 import *
from skin import *
import bary as BR
from fold import fold
SP, HIP, SCALE = "dilophosaurus", 32.0, .75
SHUT = (0, -2.1, 0)
# (z, y, up, down, half width)
ST = dict(t6=(-76, 34.8, 1.0, 1.0, 1.0), t5=(-66, 34.5, 1.5, 1.6, 1.3), t4=(-53, 34, 2.3, 2.7, 1.9), t3=(-37, 33.5, 3.4, 4.1, 2.7), t2=(-21, 33, 4.7, 5.5, 3.7), t1=(-7, 32.4, 5.8, 6.6, 4.6),
          h1=(5, 32, 6.2, 7.2, 5.0), b1=(14, 32, 6.4, 9.0, 5.6), b2=(24, 32.4, 6.0, 8.4, 5.3), b3=(31, 33.4, 4.8, 5.6, 4.0))
NK = dict(n0=(27, 33.2, 5.4, 7.0, 4.5), n1=(34, 40.6, 4.2, 4.8, 3.3), n2=(40.5, 47.8, 3.4, 4.0, 2.8))
PIV = dict(body=(0, 32), tail_1=(-6, 32.6), tail_2=(-21, 33.2), tail_3=(-37, 33.7), tail_4=(-53, 34.2), neck_1=(29, 36), neck_2=(34, 41), head=(40, 47.2))


def build(hip=HIP):
    m = D.Model(SP, 2.5, shadow=1.0); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.98, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("spine", (4, 2, 28), (0, 6.2, 9.5), (0, 0, 0), "torso"), *pair("shoulder", (2, 7, 6), (5.0, -3.4, 24.6), (-18, 6, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-2))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.5, 0), ob=3))
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("tail5", (2, 2, 13), (0, .5, -18.4), (-1, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 5.2, -4.4, 25.4), (24, 0, k * 6), [box(f"{s}_upper", (3, 9, 4), (k * .3, -3.2, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (k * .3, -7, 0), (-80, 0, 0), [box(f"{s}_lower", (3, 7, 3), (0, -3, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -6.2, 0), (32, 0, 0), [
            box(f"{s}_palm", (3, 3, 3), (0, -1, 0), (0, 0, 0), "arm"),
            box(f"{s}_f1", (1, 3, 1), (-k * 1.4, -2.8, .9), (-20, 0, -k * 12), "arm"), box(f"{s}_f2", (1, 4, 1), (k * .1, -4, .2), (-4, 0, 0), "arm"), box(f"{s}_f3", (1, 3, 1), (k * 1.3, -3.6, -.4), (4, 0, k * 6), "arm"),
            box(f"{s}_f4", (1, 1, 1), (k * 1.6, -2.4, -1.4), (0, 0, 0), "arm", -.08),
            box(f"{s}_c1", (1, 3, 1), (-k * 1.8, -5, 1.5), (16, 0, 0), "claw"), box(f"{s}_c2", (1, 2, 1), (k * .1, -6.4, 0), (20, 0, 0), "claw"), box(f"{s}_c3", (1, 2, 1), (k * 1.5, -5.6, -.6), (22, 0, 0), "claw")])
        leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -3.5"""
    def plate(key, h, d, y, z, a=11):                                                     # one crest block, on a plane that leans outwards
        return pair(key, (1, h, d), (2.0 + math.tan(math.radians(a)) * (y - 3), y, z), (0, 0, a), "crest")
    m.add("head", "neck_2", (0, 4.2, 6.2), (0, 0, 0), [
        box("skull", (7, 8, 7), (0, .6, 3.4), (0, 0, 0), "skull"),
        box("occiput", (5, 7, 4), (0, .7, -1.0), (-24, 0, 0), "skull"),
        *pair("brow", (2, 2, 6), (3.0, 3.8, 4.2), (3, 0, 0), "brow"),
        box("snout", (5, 6, 6), (0, -.4, 9.4), (5, 0, 0), "snout"),
        box("notch", (3, 5, 3), (0, -.4, 13.4), (6, 0, 0), "notch"),                           # the upper jaw is cut out here
        box("premax", (4, 5, 4), (0, -1.2, 16.2), (7, 0, 0), "snout"),
        *plate("crestf", 3, 6, 3.6, 10.6), *plate("crestm", 6, 5, 5.6, 6.0), *plate("crestb", 5, 4, 6.2, 1.6), *plate("crestspur", 1, 3, 7.4, -1.6), *plate("pm_crest", 2, 6, 9.4, 4.2),
        box("masseter", (6, 4, 6), (0, -4.6, 2.6), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((7.2, 1, 1.9), (8.8, 2, 1.9), (10.4, 3, 1.9), (11.8, 2, 1.9), (15.4, 2, 1.4), (17.2, 2, 1.4))) for c in pair(f"tooth{i}", (1, n, 1), (x, -3.0 - n / 2, z), (8, 0, 0), "tooth", -.08)]])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_lid", "head", (3.2 * k, 3.8, 4.4), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -3.2, 1), (0, 0, 0), [
        box("jaw", (5, 3, 6), (0, -1.7, 6.0), (-2, 0, 0), "jaw"), box("jawfront", (4, 2, 6), (0, -1.4, 11.8), (0, 0, 0), "jaw"), box("chin", (3, 2, 3), (0, -1.3, 15.6), (5, 0, 0), "jaw"),
        box("tongue", (2, 1, 8), (0, 0, 9), (0, 0, 0), "tongue"),
        *pair("ltooth1", (1, 1, 1), (1.4, .2, 9), (0, 0, 0), "tooth"), *pair("ltooth2", (1, 2, 1), (1.0, .3, 12.6), (0, 0, 0), "tooth")])      # this one fits into the notch


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.4, hip, 0), (-38, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -4.6), (4.6, 5.4, 2.6), (5.8, 6.0, 3.1), "thigh", o=(0, 1), wt=.94, wb=.84, xc=(-k * .6, k * .5), **q),
        *loft(f"{s}_th2", (0, -4.6), (0, -13.4), (5.8, 5.8, 2.9), (3.0, 3.0, 2.2), "thigh", o=(1, 1), wt=.96, wb=.84, xc=(k * .5, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.4, 0), (68, 0, 0), [
        box(f"{s}_calf", (4, 10, 6), (k * .2, -2.8, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 10, 4), (k * .2, -10.0, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14, 0), (-50, 0, 0), [box(f"{s}_meta", (3, 10, 3), (k * .1, -4.2, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (5, 2, 4), (0, -1.0, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 1.8, 20, 6), ("4", k * 1.8, -20, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .6])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 2, 2), o + d * (L + .6) + (0, -1.1, 0), (0, ya, 0), "claw", -.05)]
    t += [box(f"{s}_hallux", (1, 1, 2), (-k * 2.3, -.9, -1.8), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -8.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def post(mk): fold(mk)


class Coat(BR.SPN.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(30, 38, 26), (48, 60, 38), (68, 82, 48), (88, 102, 58), (150, 134, 66), (186, 170, 112), (212, 200, 152)],
            ("forest", 0): [(48, 48, 38), (65, 64, 49), (83, 81, 61), (101, 98, 74), (126, 120, 92), (158, 150, 120), (188, 180, 150)],
            ("desert", 1): [(82, 44, 24), (130, 78, 40), (174, 118, 62), (204, 150, 84), (222, 178, 114), (238, 210, 158), (248, 232, 196)],
            ("desert", 0): [(112, 84, 56), (138, 107, 74), (160, 128, 92), (178, 147, 110), (195, 168, 132), (212, 191, 158), (226, 210, 183)],
            ("arctic", 1): [(36, 36, 42), (58, 58, 64), (86, 86, 90), (118, 117, 118), (168, 166, 162), (212, 210, 203), (238, 236, 230)],
            ("arctic", 0): [(84, 82, 80), (105, 103, 100), (125, 122, 118), (145, 142, 137), (170, 167, 161), (198, 195, 188), (219, 217, 210)]}
    HEADC = {("forest", 1): ((226, 128, 30), (246, 200, 50)), ("forest", 0): ((116, 104, 74), (182, 144, 62)), ("desert", 1): ((52, 78, 170), (250, 204, 56)),
             ("desert", 0): ((156, 120, 84), (196, 152, 66)), ("arctic", 1): ((188, 36, 52), (164, 208, 226)), ("arctic", 0): ((144, 132, 126), (132, 158, 168))}
    BAR = {("forest", 1): (166, 38, 28), ("desert", 1): (226, 212, 176), ("arctic", 1): (44, 36, 42)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 6, 1); m = self.male; b = vnoise(x, y, z, 5.5, 4)
        if self.v == "forest":                                                       # male: dark body with pale ochre slashes; female: faint mottling
            if m: return -2.2 if .38 < v < .86 and (q + 5 * (v - .5) + 3 * (n - .5)) % 11 < 2.4 else (.8 if v > .86 else 0)
            return 1.2 if v > .34 and vnoise(x, y, z, 5, 5) > .6 else 0
        if self.v == "desert":                                                       # male: open rings; female: small solid spots
            if m: return (2.2 if .56 < b < .68 else -.8 if b >= .68 else 0) if v > .36 else 0
            return 1.4 if v > .44 and vnoise(x, y, z, 3.4, 5) > .66 else 0
        if m: return 2.2 if v + .22 * (n - .5) > .56 else (1.6 if .36 < v < .5 and q % 6 < 2 else 0)             # black mantle with a fringe of short marks under it
        return 1.2 if v > .58 and vnoise(x, y, z, 6, 5) > .5 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role == "crest":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); hy, hz = -q[1], -q[2]
            col = self.ridge if self.male else mix(self.ramp[2], self.ridge, .7)
            if self.male and (math.floor(hz + hy * .6) % 5) < 2 and hy > 3.6: col = self.BAR[(self.v, 1)]          # slanted bars
            elif hy < 3.6: col = mix(self.ramp[2], col, .55)
            elif not self.male and math.floor(hz) % 4 == 0: col = mix(col, self.ramp[1], .6)
            return mul(col, 1.1 if face == "top" else .9 if face in ("north", "south") else 1.0)
        if c.role == "notch": return MOUTH if face == "bottom" else mul(self.ramp[1 if j >= rh - 2 else 2], .95)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        if c.key == "premax" and sf: return mul(self.ramp[0], .45) if (a, j) == (2, 1) else self.ramp[1 if j >= 4 else 2 if j == 0 else 3]
        if c.key == "snout" and sf and j == 2 and a == 3: return self.ramp[2]                                      # the nostril is at the tip in this one
        if c.key == "skull" and sf and j >= 5: return mul(mix(self.ramp[3], self.ridge, .6), 1.0) if self.male and j == 5 and a <= 5 else T(3 if j < 7 else 4, .4)
        return super().head(c, face, i, j, rw, rh, q, nr, x, y, z, side, T)
