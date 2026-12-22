"""InGen Genes 2.0.67 - Deinonychus antirrhopus. The heavy cousin of the Velociraptor: a wolf-sized wrestler.
Identity: deep straight-topped snout under a heavy brow, pale face, shaggy nape mane, big three-clawed hands, thick thighs, huge sickle claw.
Against the Velociraptor: no dip in the snout, no bandit mask, no crest pointing back, short broad wings, dark coat with spots instead of stripes."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE, LIKE = "deinonychus", 27.0, .53, "velociraptor"
CYCLE = dict(walk=(.80, .716, .62, .20, .05, .028, 0, 3, 34), run=(.44, .95, .30, .36, .08, .050, 5, 1.5, 46), stalk=(1.0, .785, .70, .20, .22, .008, 5, 1.5, 24), t=1.0, tail=(1, .55, .3, .2), wave=4, strike="snap")
SHUT = (0, -2.1, 0)
# (z, y, up, down, half width)
ST = dict(t5=(-54, 30.6, 1.1, 1.1, 1.0), t4=(-43, 29.8, 1.7, 1.9, 1.5), t3=(-31, 28.8, 2.4, 2.9, 2.2), t2=(-18, 27.8, 3.6, 4.4, 3.4), t1=(-6, 27, 4.9, 6.2, 4.6),
          h1=(4, 26.8, 5.6, 6.9, 5.4), b1=(14, 27.2, 5.8, 8.2, 6.0), b2=(21, 28.6, 5.2, 6.2, 4.8))
NK = dict(n0=(18, 28.6, 5.2, 7.6, 5.0), n1=(26, 35.5, 4.4, 5.0, 4.0), n2=(31, 41.5, 3.8, 4.2, 3.5))
PIV = dict(body=(0, 27), tail_1=(-6, 27.6), tail_2=(-18, 28), tail_3=(-31, 29), tail_4=(-43, 29.9), neck_1=(19.5, 30), neck_2=(25.5, 35.5), head=(30.5, 41))


def build(hip=HIP):
    m = D.Model(SP, 1.5, shadow=.8); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle1", (8, 2, 11), (0, 5.7, 14), (-6, 0, 0), "plume"), box("mantle2", (6, 2, 11), (0, 5.4, 3), (2, 0, 0), "plume")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)),
                            box("mane1", (6, 3, 9), (0, 5.0, -.2), (-34, 0, 0), "mane"), box("ruff", (9, 6, 6), (0, .6, 2.2), (-46, 0, 0), "plume")])                   # mane: shaggy layers down the nape
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.5, 0), ob=3), box("mane2", (5, 3, 8), (0, 4.9, -.4), (-38, 0, 0), "mane")])
    m.add("head", "neck_2", (0, 5.5, 5), (0, 0, 0), [
        box("skull", (8, 8, 8), (0, 1.2, 2.4), (0, 0, 0), "skull"),
        box("occiput", (7, 6, 4), (0, 1.0, -2.2), (-24, 0, 0), "skull"),
        *pair("brow", (2, 2, 6), (3.6, 4.6, 3.8), (4, 0, 0), "brow"),                                      # heavy shelf over the eye
        box("crown", (5, 3, 7), (0, 4.6, -1.6), (-24, 0, 0), "mane"),
        box("snout", (6, 7, 6), (0, .5, 8.8), (5, 0, 0), "snout"),                                         # deep and straight on top
        box("snoutmid", (5, 6, 5), (0, .0, 13.6), (5, 0, 0), "snout"),
        box("nose", (5, 5, 3), (0, -.3, 17.0), (5, 0, 0), "snout"),
        box("cheek", (7, 4, 6), (0, -4.2, 2.2), (0, 0, 0), "cheek"),
        *[c for i, z in enumerate((8.2, 10.4, 12.7, 15.0, 17.2)) for c in pair(f"tooth{i}", (1, 1 + (i in (1, 2, 3)), 1), (2.2, -3.2 - .5 * (i in (1, 2, 3)), z), (10, 0, 0), "tooth", -.08)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.7 * k, 4.6, 4.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -3.0, 0), (0, 0, 0), [
        box("jaw", (5, 3, 9), (0, -1.1, 7.4), (0, 0, 0), "jaw"), box("jawfront", (4, 2, 7), (0, -.8, 14.4), (-3, 0, 0), "jaw"), box("tongue", (3, 1, 10), (0, .1, 9.4), (0, 0, 0), "tongue")])
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", [box("tail3", (4, 4, 13), (0, .2, -5.9), (-5, 0, 0), "tail"), box("vane3", (8, 1, 10), (0, .6, -7.6), (-5, 0, 0), "vane")])
    bone("tail_4", "tail_3", [box("tail4", (3, 3, 10), (0, .2, -4.6), (-4, 0, 0), "tail"), box("vane4", (10, 1, 10), (0, .5, -6.2), (-4, 0, 0), "vane"), box("vane5", (6, 1, 5), (0, .9, -12.8), (-4, 0, 0), "vane")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 5.4, -2, 18), (44, 0, 0), [box(f"{s}_upper", (3, 9, 5), (0, -3.6, 0), (0, 0, 0), "arm"), box(f"{s}_covert", (1, 10, 8), (k * 1.8, -3.4, -1.6), (0, 0, 0), "covert")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -7.5, 0), (-120, 0, 0), [box(f"{s}_lower", (3, 9, 3), (0, -3.8, 0), (0, 0, 0), "arm"), box(f"{s}_second", (1, 8, 11), (k * 1.6, .6, -3.2), (50, 0, 0), "wing")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -8.2, 0), (56, 0, 0), [
            box(f"{s}_palm", (3, 3, 3), (0, -1, 0), (0, 0, 0), "arm"), box(f"{s}_prim", (1, 5, 11), (k * 1.2, -.2, -5), (-10, 0, 0), "wing"),
            *[box(f"{s}_f{i}", (1, 4, 1), (x, -4, z), (r, 0, 0), "arm") for i, (x, z, r) in enumerate(((-1, .7, -10), (1, .7, -10), (0, -.8, 8)))],
            *[box(f"{s}_c{i}", (1, 3, 1), (x, -6.6, z), (r, 0, 0), "claw", -.05) for i, (x, z, r) in enumerate(((-1, .7, 16), (1, .7, 16), (0, -1.3, 26)))]])      # big grasping hands
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 5, hip, 0), (-32, 0, 0), [
        box(f"{s}_th1", (6, 11, 12), (k * .5, -1.4, -.4), (4, 0, 0), "thigh"), box(f"{s}_th2", (5, 6, 8), (k * .4, -8.0, .2), (0, 0, 0), "thigh")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -9.4, 0), (62, 0, 0), [
        box(f"{s}_calf", (4, 8, 6), (k * .2, -2.8, -.5), (3, 0, 0), "thigh"), box(f"{s}_shank", (3, 7, 3), (0, -9.2, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -12, 0), (-42, 0, 0), [box(f"{s}_meta", (3, 9, 3), (0, -3.6, 0), (0, 0, 0), "foot")])
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.8, 0), (12, 0, 0), [
        box(f"{s}_pad", (4, 2, 4), (0, -.6, .4), (0, 0, 0), "foot"),
        box(f"{s}_toe3", (2, 2, 6), (k * .3, -.7, 4.6), (0, 0, 0), "foot"), box(f"{s}_toe4", (1, 2, 5), (k * 2.0, -.7, 3.6), (0, -k * 14, 0), "foot"),
        box(f"{s}_claw3", (1, 1, 3), (k * .3, -1.0, 8.8), (0, 0, 0), "claw"), box(f"{s}_claw4", (1, 1, 2), (k * 2.9, -1.0, 6.9), (0, -k * 14, 0), "claw")])
    m.add(f"{s}_sickle", f"{s}_toe", (-k * 1.9, 0, .8), (0, 0, 0), [
        box(f"{s}_sbase", (2, 2, 3), (0, .2, 1.4), (-16, 0, 0), "foot"), box(f"{s}_sick1", (1, 4, 2), (0, 2.6, 3.0), (-14, 0, 0), "claw"),
        box(f"{s}_sick2", (1, 2, 2), (0, 4.7, 4.4), (14, 0, 0), "claw"), box(f"{s}_sick3", (1, 1, 2), (0, 5.0, 6.0), (34, 0, 0), "claw", -.06)])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(R67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); JAWY = 3.0; HIPV = .72
    TONE = [(0, 6), (.12, 5.4), (.22, 4.3), (.34, 3.3), (.52, 2.6), (.72, 2.0), (.88, 1.2), (1, .8)]
    RAMP = {("forest", 1): [(25, 25, 31), (40, 39, 46), (58, 54, 58), (82, 73, 70), (98, 86, 79), (140, 124, 110), (182, 166, 148)],
            ("forest", 0): [(48, 38, 32), (66, 53, 44), (84, 68, 56), (104, 85, 70), (128, 108, 90), (158, 138, 116), (186, 168, 144)],
            ("desert", 1): [(62, 38, 26), (96, 60, 36), (128, 84, 48), (156, 108, 64), (184, 140, 92), (212, 178, 134), (232, 208, 170)],
            ("desert", 0): [(104, 82, 62), (126, 102, 78), (146, 120, 92), (166, 140, 110), (186, 162, 131), (208, 187, 158), (224, 207, 182)],
            ("arctic", 1): [(58, 62, 72), (104, 108, 118), (150, 154, 162), (184, 188, 194), (208, 211, 216), (228, 231, 234), (242, 244, 246)],
            ("arctic", 0): [(88, 88, 92), (116, 115, 118), (142, 140, 141), (164, 162, 161), (186, 183, 181), (206, 204, 201), (222, 220, 217)]}
    # mane colour, eye; wing dark, wing bar, bare leg / snout, pale face, snout ridge
    X = {("forest", 1): ((44, 74, 150), (244, 172, 42), (24, 27, 44), (104, 140, 204), (62, 58, 60), (212, 204, 192), (164, 46, 40)), ("forest", 0): ((74, 58, 48), (196, 140, 60), (58, 46, 40), (128, 108, 90), (78, 68, 62), (176, 160, 140), (104, 80, 70)),
         ("desert", 1): ((214, 104, 36), (250, 206, 54), (56, 34, 26), (236, 214, 172), (92, 66, 52), (230, 216, 190), (176, 66, 40)), ("desert", 0): ((132, 100, 74), (204, 158, 68), (110, 84, 64), (196, 172, 138), (122, 100, 82), (210, 194, 168), (146, 112, 90)),
         ("arctic", 1): ((58, 92, 158), (226, 190, 76), (44, 48, 60), (236, 240, 246), (96, 98, 108), (246, 247, 248), (176, 62, 60)), ("arctic", 0): ((108, 108, 114), (186, 162, 92), (98, 98, 103), (190, 190, 190), (112, 110, 112), (226, 224, 220), (134, 112, 110))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:5] for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 6 if self.v == "forest" else 4.5, 1); up = v > .36
        if self.v == "forest": return -(2.3 if self.male else 1.6) if up and n > .6 else (1.0 if n < .3 else 0)                                       # pale spots on a dark coat
        if self.v == "desert": return (1.9 if self.male else 1.2) if v + .35 * (n - .5) > .70 - .12 * math.sin(s / 5) else (-.6 if n > .7 else 0)       # dark saddle with a wavy edge
        q = (s + 4 * (n - .5) + (1 - v) * 4) % 11                                                                                                       # arctic: few wide broken bands
        return (2.4 if self.male else 1.3) if q < 3.6 * min(1, max(0, (v - .42) / .25)) else 0

    def wing(self, d, along, i, j):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]
        if d < .3: return mix(self.ramp[1], W, .3 if along % 2 else .5)
        c = B if d > .84 else mix(W, B, .45) if .54 < d < .64 else W
        if not self.male and c is B: c = mix(B, W, .3)
        return mul(c, .82 if along % 2 == 0 and c is not B else 1.0)

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role == "mane":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
            if not self.male: return self.tone(1.2 - (.8 if (j if face == "top" else i) % 3 == 2 else 0), c, face, i, j, x, y, z, .5)
            strand = (.72 if (i if face in ("top", "front", "back") else j) % 3 == 2 else 1.0)
            return mul(mix(self.ridge, self.ramp[0], .55 if nz < .2 or (face in ("east", "west") and j == rh - 1) else 0), strand)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy = -q[1]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; k = self.X[(self.v, int(self.male))]; bare, pale, red = k[4], k[5], k[6]
        S = lambda f=1.0: mul(bare, f * (.88 if rnd(i // 2, j // 2, sum(map(ord, key))) < .3 else 1.05)); dark = mul(self.ramp[0], .8)
        if role == "jaw": return MOUTH if face == "top" else S(.7) if j == 0 and face != "bottom" else T(5, .4)
        if role == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 and j == 0 else T(6 if face == "bottom" else 5, .4) if not (sf and j < 2) else mul(pale, .94)
        if role == "lid": return mul(self.ramp[2], 1.0)
        if role == "brow": return mul(red if self.male and face == "top" and a > 99 else self.ramp[1], .85 if j else 1.1)
        if role == "snout":
            if face == "bottom": return MOUTH
            if j == rh - 1 and face != "top": return mix(S(), self.ramp[5], .5)
            if key == "nose" and sf and a == 1 and j == 1: return dark
            if face == "top": return mul(red, .88 if (i + j // 2) % 3 == 0 else 1.05)                      # display colour only along the ridge
            if j == 0: return mul(red, .84)
            if key == "snout" and sf and j in (2, 3) and 2 <= a <= 4: return S(.6)                          # the window in front of the eye
            return S()
        if key == "skull" and sf:                                                                          # top at y 5.2: brow covers rows 0-1
            E = {(1, 2): self.eye, (2, 2): dark, (1, 3): mul(self.eye, .8), (2, 3): dark, (3, 2): mul(self.eye, 1.06), (3, 3): mul(self.eye, .75)}
            if (a, j) in E: return E[(a, j)]
            if j in (2, 3) and a in (0, 4): return mul(dark, 1.1)
            if j >= 2 and a < 7 - (j > 5): return mul(pale, .93 if rnd(a // 2, j // 2, 5) < .3 else 1.02)   # pale face
            return T(1.6, .5)
        if key == "skull" and face == "front": return T(1, .4)
        return T(interp([(-2, 4.2), (0, 2.6), (3, 1.6), (5, 1.0)], hy), .5)


def post(mk):
    """lying down: wings along the flanks; knees and finger tips may press a hair into the grass so the belly lies on it"""
    R67.post(mk, 8, ("thigh", "hand")); fold(mk)
    a = mk.A["leap"]; B, m = a["bones"], mk.m                    # crouching before the jump: shoulders up instead of flinging the arms
    for s in "lr":
        P_, R_ = {}, B[s + "_arm"]["rotation"]
        for t, v in R_.items():
            if float(t) < .125: v[0] = max(v[0], 0.0)
            rot, pos = BA.pose_from_anim(a, float(t)); lo = min(float(-p[1]) for b in (s + "_forearm", s + "_hand") for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values())
            P_[t] = [0, round(min(9, max(0, .2 - lo)), 2) if float(t) < .125 else 0, 0]
        B[s + "_arm"]["position"] = P_
