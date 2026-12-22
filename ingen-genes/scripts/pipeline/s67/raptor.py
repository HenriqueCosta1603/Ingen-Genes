"""InGen Genes 2.0.67 - Velociraptor mongoliensis. Few sharp blocks; feathers are broad plates in layers.
Identity: long LOW snout, dipped on top and rising at the nose; barred wings; stiff tail with a fan; sickle claw held up.
Against the Deinonychus: lighter trunk, lower and longer face, smaller sickle, folded wings that hang past the belly."""
from kit67 import *
from skin import *
SP, HIP, SCALE = "velociraptor", 23.0, .335
SHUT = (0, -2.1, 0)
ST = dict(t5=(-50, 27.0, .9, .9, .8), t4=(-39, 26.2, 1.4, 1.5, 1.2), t3=(-28, 25.2, 1.9, 2.2, 1.7), t2=(-16, 24.2, 2.8, 3.4, 2.6), t1=(-5, 23.4, 3.9, 4.9, 3.5),
          h1=(4, 23, 4.5, 5.4, 4.0), b1=(12, 23.2, 4.6, 6.4, 4.4), b2=(18, 24.4, 4.0, 4.6, 3.3))
NK = dict(n0=(15.5, 24.4, 4.0, 6.4, 3.7), n1=(22.5, 31, 3.2, 3.6, 2.8), n2=(27, 37, 2.8, 2.9, 2.5))
PIV = dict(body=(0, 23), tail_1=(-5, 24), tail_2=(-16, 24.4), tail_3=(-28, 25.4), tail_4=(-39, 26.3), neck_1=(17, 26), neck_2=(22, 31), head=(26.5, 36.5))


def build(hip=HIP):
    m = D.Model(SP, .8, shadow=.55); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle1", (6, 2, 11), (0, 4.6, 11), (-5, 0, 0), "plume"), box("mantle2", (5, 2, 10), (0, 4.5, 1), (3, 0, 0), "plume")])       # two layers of back plumage
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("ruff", (6, 6, 6), (0, 1.2, 1.6), (-46, 0, 0), "plume")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.5, 0), ob=3))
    m.add("head", "neck_2", (0, 5.5, 4.5), (0, 0, 0), [
        box("skull", (6, 6, 7), (0, 1.0, 2.0), (0, 0, 0), "skull"),
        box("occiput", (5, 5, 3), (0, .8, -1.8), (-26, 0, 0), "skull"),
        *pair("brow", (2, 2, 5), (2.7, 3.5, 3.0), (0, 0, 0), "brow"),
        box("crest", (3, 2, 6), (0, 4.3, -.2), (3, 0, 0), "crest"), box("pm_crest", (3, 2, 6), (0, 4.0, -4.0), (-14, 0, 0), "crest"),
        box("snout", (5, 5, 5), (0, .2, 7.2), (9, 0, 0), "snout"),
        box("snoutmid", (4, 4, 6), (0, -.6, 12.0), (0, 0, 0), "snout"),                             # the dip
        box("nose", (4, 5, 3), (0, -.2, 15.8), (-4, 0, 0), "snout"),                                 # rises again
        box("cheek", (5, 3, 5), (0, -3.3, 1.8), (0, 0, 0), "cheek"),
        *[c for i, z in enumerate((7.6, 9.8, 12.0, 14.0)) for c in pair(f"tooth{i}", (1, 1 + (i in (1, 2)), 1), (1.75, -2.7 - .5 * (i in (1, 2)), z), (12, 0, 0), "tooth", -.08)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.75 * k, 3.5, 3.2), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -2.4, 0), (0, 0, 0), [
        box("jaw", (4, 2, 9), (0, -.6, 6.5), (0, 0, 0), "jaw"), box("jawfront", (3, 2, 6), (0, -.5, 13.4), (-3, 0, 0), "jaw"), box("tongue", (2, 1, 9), (0, -.3, 9), (0, 0, 0), "tongue")])
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", [box("tail3", (3, 3, 12), (0, .3, -5.5), (-5, 0, 0), "tail"), box("vane3", (7, 1, 11), (0, .6, -6.5), (-5, 0, 0), "vane")])
    bone("tail_4", "tail_3", [box("tail4", (2, 2, 10), (0, .3, -4.6), (-4, 0, 0), "tail"), box("vane4", (11, 1, 9), (0, .5, -5.4), (-4, 0, 0), "vane"), box("vane5", (7, 1, 5), (0, .8, -12), (-4, 0, 0), "vane")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 4.1, -1, 15), (48, 0, 0), [box(f"{s}_upper", (2, 7, 4), (0, -3, 0), (0, 0, 0), "arm"), box(f"{s}_covert", (1, 9, 6), (k * 1.6, -2.8, -1.4), (0, 0, 0), "covert")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -6, 0), (-128, 0, 0), [box(f"{s}_lower", (2, 7, 2), (0, -3, 0), (0, 0, 0), "arm"), box(f"{s}_second", (1, 7, 14), (k * 1.2, 1.6, -3.4), (52, 0, 0), "wing")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -6.5, 0), (62, 0, 0), [
            box(f"{s}_palm", (2, 3, 2), (0, -1, 0), (0, 0, 0), "arm"), box(f"{s}_prim", (1, 5, 15), (k * .8, -.6, -6.6), (-8, 0, 0), "wing"),
            box(f"{s}_f1", (2, 2, 1), (0, -3, .5), (0, 0, 0), "arm"), *[box(f"{s}_c{i}", (1, 2, 1), (x, -4.6, z), (10, 0, 0), "claw", -.05) for i, (x, z) in enumerate(((-.7, .5), (.7, .5), (0, -.6)))]])
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 4, hip, 0), (-32, 0, 0), [
        box(f"{s}_th1", (5, 9, 9), (k * .3, -1.2, -.2), (4, 0, 0), "thigh"), box(f"{s}_th2", (4, 5, 6), (k * .2, -6.6, .2), (0, 0, 0), "thigh")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -8, 0), (62, 0, 0), [
        box(f"{s}_calf", (4, 7, 5), (k * .1, -2.4, -.4), (3, 0, 0), "thigh"), box(f"{s}_shank", (2, 6, 2), (0, -8.2, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -10.5, 0), (-42, 0, 0), [box(f"{s}_meta", (2, 8, 2), (0, -3.2, 0), (0, 0, 0), "foot")])
    o = k                                                                                              # outside
    m.add(f"{s}_toe", f"{s}_foot", (0, -7, 0), (12, 0, 0), [
        box(f"{s}_pad", (3, 2, 3), (0, -.6, .2), (0, 0, 0), "foot"),
        box(f"{s}_toe3", (1, 1, 6), (0, -1.1, 4), (0, 0, 0), "foot"), box(f"{s}_toe4", (1, 1, 5), (o * 1.4, -1.1, 3), (0, -o * 14, 0), "foot"),
        box(f"{s}_claw3", (1, 1, 2), (0, -1.1, 7.8), (0, 0, 0), "claw"), box(f"{s}_claw4", (1, 1, 2), (o * 2.2, -1.1, 6.2), (0, -o * 14, 0), "claw")])
    m.add(f"{s}_sickle", f"{s}_toe", (-o * 1.5, 0, .5), (0, 0, 0), [
        box(f"{s}_sbase", (1, 1, 3), (0, 0, 1.5), (-14, 0, 0), "foot"), box(f"{s}_sick1", (1, 3, 1), (0, 1.8, 3.2), (-12, 0, 0), "claw"), box(f"{s}_sick2", (1, 1, 2), (0, 3.2, 4.3), (10, 0, 0), "claw")])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    JAWY = 2.4; HIPV = 1
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    TONE = [(0, 6), (.14, 5.5), (.24, 4.4), (.36, 3.4), (.55, 2.8), (.74, 2.2), (.9, 1.5), (1, 1.2)]
    LOW = {"forest": 0, "desert": .08, "arctic": .05}
    RAMP = {("forest", 1): [(44, 24, 20), (78, 38, 26), (106, 50, 32), (132, 64, 38), (158, 90, 58), (190, 142, 100), (216, 180, 138)],
            ("forest", 0): [(56, 44, 34), (78, 62, 48), (96, 78, 60), (114, 94, 73), (134, 114, 90), (164, 143, 114), (188, 168, 138)],
            ("desert", 1): [(100, 56, 32), (146, 98, 56), (172, 122, 70), (192, 144, 88), (210, 170, 116), (228, 200, 154), (240, 222, 184)],
            ("desert", 0): [(120, 96, 70), (144, 118, 88), (160, 134, 102), (174, 149, 117), (190, 167, 135), (210, 190, 160), (226, 210, 184)],
            ("arctic", 1): [(48, 47, 52), (78, 76, 78), (108, 104, 102), (142, 137, 130), (172, 167, 159), (208, 204, 197), (236, 234, 228)],
            ("arctic", 0): [(84, 80, 78), (106, 102, 98), (124, 120, 115), (144, 140, 134), (168, 163, 156), (196, 192, 185), (216, 213, 206)]}
    # ridge = crest colour, eye; wing dark, wing bar, bare snout
    X = {("forest", 1): ((206, 54, 32), (250, 176, 40), (38, 29, 30), (232, 224, 206), (92, 60, 50)), ("forest", 0): ((116, 78, 54), (204, 146, 58), (88, 64, 48), (156, 128, 98), (98, 82, 68)),
        ("desert", 1): ((224, 104, 38), (250, 206, 54), (76, 45, 30), (240, 222, 182), (128, 86, 58)), ("desert", 0): ((154, 116, 82), (208, 164, 70), (134, 101, 73), (202, 177, 140), (138, 112, 88)),
        ("arctic", 1): ((196, 46, 44), (226, 196, 84), (34, 34, 39), (242, 242, 238), (88, 80, 82)), ("arctic", 0): ((130, 116, 110), (182, 162, 98), (108, 104, 101), (196, 192, 186), (112, 106, 104))}
    HEADC = {k: v[:2] for k, v in X.items()}
    EXTRA = {k: v[2:] for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 5, 1); top = min(1, max(0, (v - .4) / .35))
        if self.v == "forest": return (1.6 if (q + 3 * (n - .5) + (1 - v) * 3) % 8 < 3.4 * top else 0) if self.male else (1.2 if v > .4 and vnoise(x, y, z, 3.4, 5) > .6 else 0)
        if self.v == "desert": return (1.8 if (q + (1 - v) * 3) % 6 < 1.8 * top else 0) if self.male else (1.2 if v > .4 and vnoise(x, y, z, 2.4, 5) > .68 else 0)
        return (1.6 if self.male else 1.1) if v + .3 * (n - .5) > .66 else (.7 if not self.male and vnoise(x, y, z, 4, 5) > .64 else 0)

    def wing(self, d, along, i, j):
        """d = 0 at the feather root .. 1 at the tip; along = position along the arm: single feathers, pale bars, pale tips"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]
        if d < .24: return mix(self.ramp[2], W, .35 if along % 2 else .5)                        # coverts melt into the coat
        c = B if (.44 < d < .56 or d > .9) else W
        if not self.male and c is B: c = mix(B, W, .25)
        return mul(c, .82 if along % 2 == 0 and c is not B else 1.0)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        role, side = c.role, 1 if x > 0 else -1; T = lambda t, a=.8: self.tone(t, c, face, i, j, x, y, z, a)
        if role == "claw": return self.claw(c, face, ny, nz)
        if role == "tooth": return (246, 240, 224)
        if role == "tongue": return TONGUE
        if role == "wing": return self.wing(1 - nz, math.floor((1 - ny) * c.h), i, j)
        if role == "covert": return T(2.2 - (.9 if j % 3 == 2 else 0) - (.5 if i % 2 else 0), .5)
        if role == "vane":
            if face in ("east", "west", "bottom"): return mul(self.EXTRA[(self.v, int(self.male))][0], .9)
            return self.wing(max(abs(nx - .5) * 1.7 + .1, (1 - nz) * (1.0 if c.key == "vane5" else .5)), math.floor(nz * c.d), i, j)
        if role == "plume":
            t = 1.6 - self.marks(z if bone == "body" else 30, .8, x, y, z) * .7 + (.7 if face in ("east", "west") and j == rh - 1 else 0)
            return T(t - (.8 if (j if face == "top" else i) % 4 == 3 else 0))                           # rows of feathers
        if role == "crest":
            r = 1 - nz; return mul(mix(self.ridge, self.ramp[0], .75 if r > .8 else 0), .88 if i % 2 else 1.05)
        if bone in ("head", "jaw") or role == "lid": return self.head(c, face, i, j, rw, rh, q if bone != "jaw" else q + np.array([0, self.JAWY, 0]), nr, x, y, z, side, T)
        if role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z)
            return T(t - (.8 if face == "front" else 0))
        out = nr[0] * side
        if role == "thigh":
            v = max(.38, min(self.HIPV, (y - 8) / 19)); return T(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if y > 17 and out > -.5 else 0) + (1 if out < -.5 else 0) + (.7 if j == rh - 1 else 0))
        if role in ("shin", "foot"): return mul(self.EXTRA[(self.v, int(self.male))][2], (1.18 if j % 2 else .92) * (.85 if face == "bottom" else 1))       # bare scaly leg
        return T(2.6 + (1.2 if out < -.4 else 0))

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy, hz = -q[1], -q[2]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; bare = self.EXTRA[(self.v, int(self.male))][2]
        S = lambda f=1.0: mul(bare, f * (.9 if rnd(i // 2, j // 2, sum(map(ord, key))) < .3 else 1.04))
        if role == "jaw":
            if face == "top": return MOUTH
            return S(.72) if j == 0 and face != "bottom" else T(5, .4)
        if role == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 and j == 0 else T(6 if face == "bottom" else 5.0 - j * -.4, .4)
        if role == "lid": return mul(self.ramp[1], 1.0)
        if role == "brow": return mul(self.ramp[1], .92 if j else 1.05)
        if role == "snout":
            if face == "bottom": return MOUTH
            if j == rh - 1 and face != "top": return mix(S(), self.ramp[5], .45)                      # pale lip
            if key == "nose" and sf and a == 1 and j == 1: return mul(self.ramp[0], .45)
            if key == "snout" and sf: return mul(self.ramp[0], .85) if j in (1, 2) and a >= rw - 3 else S(.62) if j == 2 and a == 1 else S()   # the mask runs onto the snout
            return S(1.1 if face == "top" else 1.0)
        if key == "skull" and sf:                                                                      # top at y 4: j = 4 - y
            E = {(1, 2): self.eye, (2, 2): (16, 11, 10), (1, 3): mul(self.eye, .8), (2, 3): (16, 11, 10), (3, 2): mul(self.eye, 1.06), (3, 3): mul(self.eye, .75)}
            if (a, j) in E: return E[(a, j)]
            if j in (2, 3) or (j == 1 and a < 5): return mul(self.ramp[0], .85)                        # bandit mask
            return T(5 if j >= 4 else 2, .5)
        return T(interp([(-2, 4.6), (0, 3), (3, 2), (4, 1.4)], hy), .5)


def post(mk, shrug=5.5, soft=()):
    """lying down: the wings stay folded along the flanks instead of propping the body up"""
    m = mk.m
    for n in ("rest", "sleep"):
        a = mk.A[n]; B = a["bones"]
        for s in "lr":
            for b, r in (("arm", 24), ("forearm", 0), ("hand", 0)):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [r, 0, 0]
            B[f"{s}_arm"]["position"] = {t: [0, shrug, 0] for t in B[f"{s}_arm"]["rotation"]}      # shoulders shrugged so the hands clear the ground
        lo = 1e9
        for t in B["root"]["position"]:
            rot, pos = BA.pose_from_anim(a, float(t)); lo = min(lo, min(float(-p[1]) for b in m.order if not b.endswith(soft) for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values()))
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo, 2)
