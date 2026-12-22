"""InGen Genes 2.0.67 - Allosaurus fragilis. Few sharp blocks.
Identity: light, narrow, deep skull with a pair of blade horns in front of and over the eyes, low twin ridges running down the snout into them;
strong arms with three big hooked claws (the thumb the biggest); S neck, slim trunk, very long tail.
Against the T. rex: narrow head, eyes to the side, horns, long arms, lighter body, slimmer legs."""
from kit67 import *
from skin import *
import trex as T67
SP, HIP, SCALE = "allosaurus", 34.0, 1.0
SHUT = (0, -2.1, 0)
# (z, y, up, down, half width)
ST = dict(t6=(-74, 37.4, 1.0, 1.0, 1.0), t5=(-66, 37, 1.6, 1.8, 1.4), t4=(-55, 36.6, 2.6, 3.0, 2.2), t3=(-38, 36, 3.8, 4.8, 3.2), t2=(-23, 35.3, 5.3, 6.6, 4.3), t1=(-8, 34.6, 6.7, 8.0, 5.3),
          h1=(5, 34, 7.6, 8.8, 5.9), b1=(15, 34, 7.8, 11.4, 6.9), b2=(25, 34.4, 7.4, 11.0, 6.7), b3=(33, 35.2, 6.0, 6.8, 5.0))
NK = dict(n0=(28, 35, 7.0, 9.4, 5.8), n1=(36, 41.8, 5.7, 6.6, 4.5), n2=(43, 48.4, 4.8, 5.4, 3.9))
PIV = dict(body=(0, 34), tail_1=(-7, 34.8), tail_2=(-23, 35.6), tail_3=(-38, 36.2), tail_4=(-55, 36.8), neck_1=(30, 38), neck_2=(36, 42.5), head=(42.5, 47.5))


def build(hip=HIP):
    m = D.Model(SP, 3.5, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.98, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("spine", (5, 2, 30), (0, 7.4, 10), (0, 0, 0), "torso"), *pair("shoulder", (2, 8, 7), (6.3, -4.4, 26), (-18, 6, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-2))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.5, 0), ob=4))
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("tail5", (2, 2, 10), (0, .3, -15), (-2, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 6.4, -6, 27), (26, 0, k * 6), [box(f"{s}_upper", (4, 10, 5), (k * .3, -3.4, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -7.6, 0), (-74, 0, 0), [box(f"{s}_lower", (3, 8, 4), (0, -3.4, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -7, 0), (30, 0, 0), [
            box(f"{s}_palm", (4, 3, 3), (0, -1, 0), (0, 0, 0), "arm"),
            box(f"{s}_f1", (1, 3, 2), (-k * 1.9, -2.9, .8), (-18, 0, -k * 10), "arm"), box(f"{s}_f2", (1, 4, 1), (k * .2, -4, .4), (-6, 0, 0), "arm"), box(f"{s}_f3", (1, 3, 1), (k * 1.6, -3.6, -.4), (4, 0, k * 6), "arm"),
            box(f"{s}_c1", (1, 4, 2), (-k * 2.2, -5.6, 1.2), (22, 0, 0), "claw"), box(f"{s}_c2", (1, 3, 1), (k * .2, -6.8, .2), (22, 0, 0), "claw"), box(f"{s}_c3", (1, 2, 1), (k * 1.9, -5.7, -.6), (24, 0, 0), "claw")])
        leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -3.6"""
    m.add("head", "neck_2", (0, 5, 6.5), (0, 0, 0), [
        box("skull", (9, 10, 8), (0, 1.4, 3.6), (0, 0, 0), "skull"),
        box("occiput", (7, 8, 5), (0, 1.8, -1.4), (-24, 0, 0), "skull"),
        *pair("brow", (2, 2, 6), (4.0, 5.6, 4.8), (3, 0, 0), "brow"),
        box("lacrimal", (7, 9, 4), (0, .9, 9.2), (0, 0, 0), "snout"),
        box("snout", (6, 8, 7), (0, .5, 14.0), (5, 0, 0), "snout"),
        box("premax", (5, 7, 3), (0, -.1, 18.6), (8, 0, 0), "snout"),
        *pair("ridge", (1, 2, 9), (2.6, 4.6, 12.6), (6, 0, 0), "nasal"),                                   # twin ridges that run into the horns
        box("masseter", (8, 5, 7), (0, -5.0, 2.4), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((8.6, 1, 2.9), (10.6, 2, 2.9), (12.8, 3, 2.6), (15.0, 2, 2.6), (17.0, 2, 2.2), (18.8, 2, 2.0))) for c in pair(f"tooth{i}", (1, n, 1), (x, -3.1 - n / 2, z), (12, 0, 0), "tooth", -.08)]])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"horn_{s}", "head", (3.6 * k, 6.0, 7.6), (0, 0, -k * 8), [
            box(f"{s}_hornbase", (2, 3, 6), (0, .2, -.2), (-8, 0, 0), "horn"), box(f"{s}_horntip", (2, 2, 4), (0, 2.1, -1.0), (-12, 0, 0), "horn", -.1),
            box(f"pm_{s}_horn", (1, 2, 2), (0, 3.6, -1.7), (-16, 0, 0), "horn")])                             # triangular blade, taller in the male
        m.add(f"{s}_lid", "head", (4.2 * k, 5.6, 5.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -3.4, 1.4), (0, 0, 0), [
        box("jaw", (6, 4, 7), (0, -2.0, 5.4), (-2, 0, 0), "jaw"), box("jawfront", (5, 3, 7), (0, -1.6, 12.0), (0, 0, 0), "jaw"), box("chin", (4, 3, 3), (0, -1.6, 16.4), (6, 0, 0), "jaw"),
        box("tongue", (3, 1, 9), (0, .1, 10), (0, 0, 0), "tongue"),
        *pair("ltooth1", (1, 2, 1), (1.9, .2, 10), (8, 0, 0), "tooth"), *pair("ltooth2", (1, 2, 1), (1.9, .2, 14), (8, 0, 0), "tooth")])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 5.2, hip, 0), (-38, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -5), (5.4, 6.2, 3.0), (6.8, 7.0, 3.6), "thigh", o=(0, 1), wt=.94, wb=.84, xc=(-k * .6, k * .5), **q),
        *loft(f"{s}_th2", (0, -5), (0, -15.5), (6.8, 6.8, 3.4), (3.6, 3.6, 2.6), "thigh", o=(1, 1), wt=.96, wb=.84, xc=(k * .5, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -15.5, 0), (68, 0, 0), [
        box(f"{s}_calf", (5, 10, 7), (k * .2, -2.8, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 10, 4), (k * .2, -10.2, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14, 0), (-50, 0, 0), [box(f"{s}_meta", (4, 10, 4), (k * .1, -4.2, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 2, 4), (0, -1.0, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 2.1, 20, 6), ("4", k * 2.1, -20, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + 1) + (0, -1.1, 0), (0, ya, 0), "claw", -.05)]
    t += [box(f"{s}_hallux", (1, 2, 2), (-k * 2.7, -.8, -2.2), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -8.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(T67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(28, 36, 34), (46, 58, 50), (66, 80, 66), (88, 102, 80), (118, 126, 96), (166, 160, 122), (202, 190, 150)],
            ("forest", 0): [(50, 52, 42), (68, 70, 56), (86, 86, 68), (104, 102, 82), (126, 121, 98), (156, 147, 120), (184, 173, 144)],
            ("desert", 1): [(96, 54, 34), (140, 92, 56), (172, 122, 74), (198, 150, 96), (216, 176, 122), (232, 204, 158), (244, 226, 190)],
            ("desert", 0): [(122, 94, 68), (148, 118, 86), (166, 136, 102), (182, 154, 118), (198, 173, 138), (214, 195, 163), (228, 214, 187)],
            ("arctic", 1): [(48, 54, 68), (78, 86, 102), (112, 120, 132), (144, 151, 160), (176, 181, 187), (212, 214, 216), (236, 237, 236)],
            ("arctic", 0): [(90, 94, 100), (112, 115, 120), (132, 134, 137), (152, 153, 154), (175, 175, 174), (202, 201, 198), (222, 220, 216)]}
    HEADC = {("forest", 1): ((196, 60, 34), (246, 192, 48)), ("forest", 0): ((124, 110, 80), (188, 148, 66)), ("desert", 1): ((36, 112, 156), (250, 206, 60)),
             ("desert", 0): ((150, 116, 84), (200, 156, 72)), ("arctic", 1): ((228, 142, 40), (242, 128, 50)), ("arctic", 0): ((134, 134, 136), (176, 150, 98))}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 6, 1); top = min(1, max(0, (v - .34) / .36)); m = self.male
        if self.v == "forest":                                                                    # male: thin stripes in pairs; female: leafy blotches
            w = (q + 3 * (n - .5) + (1 - v) * 6) % 15
            return (2.0 if w < 3.6 * top or 5.6 < w < 5.6 + 2.6 * top else 0) if m else (1.4 if v > .3 and vnoise(x, y, z, 4.6, 5) > .6 else 0)
        if self.v == "desert":                                                                    # male: net of dark lines around pale tiles; female: small spots
            if m: return 2.3 if v > .34 and (abs(vnoise(x, y, z, 7.5, 3) - .5) < .075) else (1.0 if v > .86 else 0)
            return 1.6 if v > .4 and vnoise(x, y, z, 3.2, 5) > .68 else 0
        if m: return 2.0 if v + .28 * (n - .5) > .74 else (1.8 if .46 < v < .64 and vnoise(x, y, z, 4, 5) > .6 else 0)         # dark back, a row of spots under it
        return 1.3 if v > .34 and (q + 7 * n) % 13 < 4 * top else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        role, key = c.role, c.key
        if role not in ("thigh", "shin", "horn"): return super().texel(bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); out = nr[0] * (1 if x > 0 else -1); T = lambda t, a=1.0: self.tone(t, c, face, i, j, x, y, z, a)
        if role == "horn": return mul(mix(self.ridge, self.ramp[1], (.45 if "base" in key and j >= rh - 1 and face != "top" else 0) if self.male else .35), (.78 if j == rh - 1 and face != "top" else 1.12 if j == 0 or face == "top" else .96))
        if role == "thigh":
            v = max(.40, min(.8, (y - 18) / 23)); return T(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if y > 24 and out > -.5 else 0) + (1.0 if out < -.5 else 0))
        return T(2.75 + (1.0 if out < -.5 else 0) - (18 - y) * .04 - (1.0 if self.male and math.floor((y + z * .4) / 2) % 4 == 0 and out > -.5 else 0))

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy, hz = -q[1], -q[2]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; dark = mul(self.ramp[0], .8)
        if role == "jaw": return MOUTH if face == "top" else mul(self.ramp[1], .85) if j == 0 and face != "bottom" else T(6 if face == "bottom" else 5 - .6 * (j < 2), .5)
        if role == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 and j == 0 else T(6 if face == "bottom" else 5.4 if j > 2 else 4.2, .5)
        if role == "lid": return mul(self.ramp[1], 1.05)
        if role == "brow": return mul(mix(self.ramp[1], self.ridge, .35 if self.male else .1), .85 if j else 1.08)
        if role == "nasal": return mul(mix(self.ramp[2], self.ridge, .8 if self.male else .3), (1.08, .94)[(i // 2 if face == "top" else a // 2) % 2] if face != "bottom" else .8)
        if key == "skull" and sf:
            E = {(1, 2): self.eye, (2, 2): dark, (1, 3): mul(self.eye, .8), (2, 3): dark, (3, 2): mul(self.eye, 1.06), (3, 3): mul(self.eye, .75)}
            if (a, j) in E: return E[(a, j)]
            if a <= 4 and 2 <= j <= 4: return dark if j < 4 else self.ramp[1]
            if self.male and 5 <= j <= 7 and a <= 5: return mul(mix(self.ramp[3], self.ridge, .72), .92 if rnd(a // 2, j // 2) < .35 else 1.04)      # cheek patch
            return T(2.4 if j < 5 else 3.6, .5)
        if role == "snout":
            if face == "bottom": return MOUTH
            if j == rh - 1 and face != "top": return mul(self.ramp[1], .85)                          # lip
            if key == "premax" and sf and a == 1 and j == 2: return mul(self.ramp[0], .45)
            if key == "lacrimal" and sf and 3 <= j <= 5: return mul(self.ramp[1], .9)                  # hollow in front of the eye
            if key == "snout" and sf and 3 <= j <= 4 and a >= rw - 3: return mul(self.ramp[1], .9)
            return T(1.8 if face == "top" else interp([(-3, 3.8), (0, 3.0), (4, 2.2)], hy), .6)
        return T(interp([(-3, 3.8), (1, 2.6), (6, 1.4)], hy), .6)
