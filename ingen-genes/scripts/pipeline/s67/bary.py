"""InGen Genes 2.0.67 - Baryonyx walkeri. Few sharp blocks.
Identity: a huge hooked thumb claw on strong arms, under a long, very narrow crocodile snout.
Small details: notch behind the wide snout tip, nostrils far back, one thin little crest before the eyes, low hump along the back, coloured throat.
Against the Spinosaurus: no sail, no paddle tail, normal legs, slender; against the Allosaurus: low narrow head, one crest instead of two horns."""
from kit67 import *
from skin import *
import spino as SPN
SP, HIP, SCALE = "baryonyx", 30.0, 1.0
SHUT = (0, -2.1, 0)
# (z, y, up, down, half width)
ST = dict(t6=(-72, 33, 1.0, 1.0, 1.0), t5=(-63, 32.7, 1.6, 1.8, 1.4), t4=(-51, 32.3, 2.6, 3.0, 2.0), t3=(-35, 31.8, 3.8, 4.8, 3.0), t2=(-20, 31.2, 5.2, 6.4, 4.2), t1=(-7, 30.6, 6.4, 7.4, 5.2),
          h1=(6, 30, 7.0, 8.0, 5.6), b1=(16, 30, 7.2, 10.2, 6.3), b2=(27, 30.4, 6.8, 9.8, 6.1), b3=(35, 31.4, 5.6, 6.4, 4.7))
NK = dict(n0=(30, 31.4, 6.2, 8.2, 5.2), n1=(38.5, 38, 4.9, 5.6, 3.9), n2=(46.5, 44.4, 3.9, 4.6, 3.2))
PIV = dict(body=(0, 30), tail_1=(-6, 30.8), tail_2=(-20, 31.5), tail_3=(-35, 32), tail_4=(-51, 32.5), neck_1=(32, 34), neck_2=(38.5, 38.6), head=(46, 43.8))


def build(hip=HIP):
    m = D.Model(SP, 3.0, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.98, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("spine", (4, 2, 32), (0, 7.2, 11), (0, 0, 0), "torso"), box("hump", (2, 2, 20), (0, 8.6, 12), (0, 0, 0), "torso"), *pair("shoulder", (3, 8, 7), (5.4, -4.0, 28), (-18, 6, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-2))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.5, 0), ob=3))
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("tail5", (2, 2, 11), (0, .5, -16.5), (-2, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 6.0, -5, 29), (26, 0, k * 6), [box(f"{s}_upper", (4, 10, 5), (k * .3, -3.4, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -7.6, 0), (-76, 0, 0), [box(f"{s}_lower", (4, 8, 4), (0, -3.2, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -6.8, 0), (28, 0, 0), [
            box(f"{s}_palm", (4, 3, 4), (0, -1, 0), (0, 0, 0), "arm"),
            box(f"{s}_f1", (2, 3, 2), (-k * 1.8, -2.4, 1.6), (-24, 0, -k * 12), "arm"), box(f"{s}_f2", (1, 3, 1), (k * .4, -3.4, .2), (-6, 0, 0), "arm"), box(f"{s}_f3", (1, 3, 1), (k * 1.7, -3.0, -.6), (4, 0, k * 6), "arm"),
            box(f"{s}_c1", (1, 4, 3), (-k * 2.4, -4.8, 2.6), (-14, 0, 0), "claw"), box(f"{s}_c1b", (1, 4, 2), (-k * 2.4, -7.6, 2.3), (24, 0, 0), "claw", -.06),        # the "heavy claw"
            box(f"{s}_c2", (1, 2, 1), (k * .4, -5.4, 0), (22, 0, 0), "claw"), box(f"{s}_c3", (1, 2, 1), (k * 1.9, -5.0, -.8), (24, 0, 0), "claw")])
        leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -3.5"""
    m.add("head", "neck_2", (0, 4.2, 6.6), (0, 0, 0), [
        box("skull", (7, 8, 7), (0, .6, 3.4), (0, 0, 0), "skull"),
        box("occiput", (5, 7, 4), (0, .7, -1.0), (-24, 0, 0), "skull"),
        *pair("brow", (2, 2, 6), (3.0, 3.8, 4.2), (3, 0, 0), "brow"),
        box("snout", (5, 6, 7), (0, -.5, 9.6), (7, 0, 0), "snout"),
        box("snoutmid", (3, 4, 7), (0, -1.5, 15.6), (3, 0, 0), "snout"),
        box("rosette", (4, 4, 4), (0, -2.1, 20.4), (5, 0, 0), "snout"),
        box("crest", (1, 2, 6), (0, 3.6, 8.4), (8, 0, 0), "nasal"), box("pm_crest", (1, 2, 3), (0, 5.2, 7.8), (8, 0, 0), "nasal"),
        box("masseter", (6, 4, 6), (0, -4.6, 2.6), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((7.6, 1, 1.9), (9.6, 1, 1.9), (11.6, 2, 1.9), (13.8, 1, .95), (15.8, 1, .95), (19.2, 2, 1.4), (21.0, 2, 1.4))) for c in pair(f"tooth{i}", (1, n, 1), (x, -3.0 - n / 2 - (z > 18) * .8, z), (0, 0, 0), "tooth", -.08)]])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_lid", "head", (3.2 * k, 3.8, 4.4), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -3.2, 1), (0, 0, 0), [
        box("jaw", (4, 2, 7), (0, -1.3, 7.6), (-1, 0, 0), "jaw"), box("jawfront", (2, 2, 6), (0, -1.2, 13.8), (0, 0, 0), "jaw"), box("chin", (3, 2, 5), (0, -1.6, 18.6), (0, 0, 0), "jaw"),
        box("tongue", (2, 1, 8), (0, 0, 9), (0, 0, 0), "tongue"),
        *pair("ltooth1", (1, 1, 1), (1.4, .2, 9.6), (0, 0, 0), "tooth"), *pair("ltooth2", (1, 2, 1), (.9, -.1, 16.8), (0, 0, 0), "tooth")])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 5.0, hip, 0), (-38, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -4.6), (5.0, 5.8, 2.9), (6.4, 6.6, 3.5), "thigh", o=(0, 1), wt=.94, wb=.84, xc=(-k * .6, k * .5), **q),
        *loft(f"{s}_th2", (0, -4.6), (0, -13.5), (6.4, 6.4, 3.3), (3.6, 3.6, 2.6), "thigh", o=(1, 1), wt=.96, wb=.84, xc=(k * .5, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.5, 0), (68, 0, 0), [
        box(f"{s}_calf", (5, 9, 7), (k * .2, -2.4, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (4, 9, 4), (k * .2, -8.8, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -12.4, 0), (-50, 0, 0), [box(f"{s}_meta", (4, 9, 4), (k * .1, -3.7, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 2, 4), (0, -1.0, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 2.1, 20, 6), ("4", k * 2.1, -20, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + 1) + (0, -1.4, 0), (0, ya, 0), "claw", -.05)]
    t += [box(f"{s}_hallux", (1, 2, 2), (-k * 2.7, -.9, -2.0), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(SPN.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(38, 34, 30), (62, 54, 42), (88, 76, 56), (114, 99, 72), (142, 125, 92), (184, 170, 130), (214, 202, 164)],
            ("forest", 0): [(58, 56, 48), (77, 74, 62), (96, 92, 76), (115, 110, 91), (137, 131, 109), (168, 161, 136), (195, 188, 164)],
            ("desert", 1): [(88, 42, 34), (128, 64, 44), (162, 88, 58), (190, 116, 76), (212, 150, 104), (230, 190, 146), (244, 218, 180)],
            ("desert", 0): [(114, 86, 70), (138, 106, 85), (158, 125, 101), (176, 144, 118), (194, 166, 139), (212, 190, 163), (226, 210, 185)],
            ("arctic", 1): [(30, 38, 54), (50, 62, 82), (74, 90, 112), (102, 120, 142), (140, 158, 174), (200, 210, 216), (234, 238, 240)],
            ("arctic", 0): [(76, 84, 94), (96, 104, 114), (116, 124, 132), (136, 143, 150), (162, 168, 172), (194, 198, 200), (217, 219, 220)]}
    HEADC = {("forest", 1): ((44, 132, 172), (246, 190, 50)), ("forest", 0): ((116, 108, 84), (178, 142, 66)), ("desert", 1): ((38, 146, 124), (250, 208, 64)),
             ("desert", 0): ((150, 116, 92), (190, 146, 70)), ("arctic", 1): ((204, 72, 70), (244, 198, 84)), ("arctic", 0): ((118, 126, 136), (164, 150, 104))}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 6, 1); m = self.male
        if self.v == "forest":                                                       # male: three rows of dark spots, set between each other; female: soft clouds
            if not m: return 1.2 if v > .36 and vnoise(x, y, z, 5, 5) > .58 else 0
            if v > .9: return 1.0
            r = int(v * 4); return 1.9 if v > .4 and ((q + 7 * (r % 2) + 4 * (n - .5)) % 14) < 5 and .15 < (v * 4) % 1 < .85 else 0
        if self.v == "desert":                                                       # male: a clean body and a ringed tail; female: dusty bars on the back
            if m: return (2.2 if s < -14 and q % 12 < 5 else 0) or (1.2 if v > .78 else 0)
            return 1.3 if v > .6 and (q + 4 * n) % 10 < 4 else 0
        if m: return 2.0 if v > .84 else (1.7 if v > .5 + .10 * ((q // 3) % 2) and (q + 2 * (n - .5)) % 7 < 3 else 0)      # mackerel: dark back and short bars that hang from it
        return 1.3 if .45 < v and vnoise(x, y, z, 3.6, 5) > .64 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role == "neck" and self.male:                                            # coloured throat
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s, v = self.spine(bone, y, z)
            if v < .36 and face != "front": return mul(mix(self.ramp[5], self.ridge, .78 if v < .28 else .5), .92 if math.floor(s) % 4 == 0 else 1.0)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        if c.key == "snout" and sf and j == 2 and a == 3: return mul(self.ramp[0], .45)
        if self.male and c.key == "skull" and sf and j >= 5: return mul(mix(self.ramp[3 if j < 7 else 5], self.ridge, .68), 1.0)
        if self.male and c.role == "cheek": return mul(mix(self.ramp[5], self.ridge, .7), 1.0 if face != "bottom" else .95)
        return super().head(c, face, i, j, rw, rh, q, nr, x, y, z, side, T)
