"""InGen Genes 2.0.67 - Oviraptor philoceratops. Few sharp blocks.
Identity: short deep parrot head on a slim neck: toothless hooked beak and a low crest over the BACK of the skull (parietals and frontals, not the nose).
Small details: coloured bare face, short tail that opens in a real feather fan, broad barred wings that shade the nest, two long hand claws.
Against the Gallimimus: small, short legs and neck, deep beak, crest, fan; against the Velociraptor: no teeth, no sickle, short tail."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE, LIGHT = "oviraptor", 26.0, .411, True
SHUT = (0, 0, 0); SHUTX = .95
A1, A2, A3, Q1, Q2 = 60, -128, 42, 76, 32
ST = dict(t3=(-26, 26.6, 1.8, 2.0, 1.6), t2=(-16, 26.2, 2.9, 3.6, 2.6), t1=(-6, 26, 4.4, 5.6, 4.0), h1=(3, 26, 5.0, 6.6, 4.6), b1=(11, 26.4, 5.0, 7.2, 4.7), b2=(17, 28, 4.2, 5.2, 3.6))
NK = dict(n0=(14.5, 28.4, 4.2, 6.6, 3.6), n1=(20.4, 34, 3.1, 3.5, 2.8), n2=(23.2, 40, 2.6, 2.7, 2.4))
PIV = dict(body=(0, 26), tail_1=(-6, 26.4), tail_2=(-16, 26.5), tail_3=(-25, 26.7), neck_1=(16, 29.5), neck_2=(20.4, 34), head=(23, 39.6))


def build(hip=HIP):
    m = D.Model(SP, 1.2, shadow=.5); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle1", (7, 2, 10), (0, 4.9, 10), (-7, 0, 0), "plume"), box("mantle2", (7, 2, 10), (0, 4.7, .5), (3, 0, 0), "plume")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("ruff", (7, 6, 6), (0, .9, .8), (-46, 0, 0), "plume")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, 0), ob=3))
    bone("head", "neck_2", [
        box("skull", (6, 8, 7), (0, 1.4, 1.4), (0, 0, 0), "skull"), box("occiput", (5, 7, 3), (0, 1.9, -2.4), (-14, 0, 0), "skull"),
        *pair("brow", (1, 1, 5), (2.8, 4.7, 2.2), (0, 0, 0), "brow"),
        box("crestbase", (4, 2, 7), (0, 5.7, -.9), (5, 0, 0), "crest"), box("crest", (2, 2, 6), (0, 7.1, -1.2), (8, 0, 0), "crest"), box("pm_crest", (2, 2, 4), (0, 8.5, -1.9), (14, 0, 0), "crest"),
        box("beak", (4, 5, 5), (0, 1.7, 6.6), (8, 0, 0), "beak"), box("beaktip", (3, 4, 2), (0, .3, 9.4), (12, 0, 0), "beak"),
        box("cheek", (4, 2, 5), (0, -2.9, .8), (0, 0, 0), "cheek")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.15 * k, 2.4, 2.4), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -1.2, 1.4), (0, 0, 0), [box("jaw", (3, 3, 6), (0, -.8, 4.2), (-4, 0, 0), "beak"), box("jawfront", (2, 2, 1), (0, -.4, 7.4), (-4, 0, 0), "beak"), box("tongue", (1, 1, 5), (0, .35, 4.4), (0, 0, 0), "tongue")])
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), box("plume1", (5, 2, 9), (0, 2.6, -6), (3, 0, 0), "plume")])
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", [box("pygo", (3, 3, 4), (0, 0, -1.4), (0, 0, 0), "tail"), box("fan0", (4, 1, 13), (0, .7, -7.5), (0, 0, 0), "fan"),
        *pair("fan1", (4, 1, 12), (2.3, .4, -7), (0, 17, 0), "fan"), *pair("fan2", (4, 1, 10), (4.0, .1, -5.4), (0, 36, 0), "fan")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 4.6, .4, 13.6), (A1, 0, 0), [box(f"{s}_upper", (2, 8, 4), (0, -3.0, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -6.6, 0), (A2, 0, 0), [box(f"{s}_lower", (2, 8, 3), (0, -3.6, 0), (0, 0, 0), "arm", -.05)])
        m.add(f"{s}_secondaries", f"{s}_forearm", (k * 1.1, 0, 0), (Q1, 0, 0), [
            box(f"{s}_cov", (1, 7, 8), (k * .8, -1.6, -3.2), (0, 0, 0), "covert"), box(f"{s}_sec1", (1, 5, 14), (0, -.6, -6.4), (0, 0, 0), "wing"), box(f"{s}_sec2", (1, 4, 12), (k * .1, -4.6, -5.4), (0, 0, 0), "wing")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -7.6, 0), (A3, 0, 0), [box(f"{s}_palm", (2, 3, 2), (0, -1.2, 0), (0, 0, 0), "arm"),
            *[box(f"{s}_c{i}", (1, 3, 1), (x, -3.9, .3), (8, 0, 0), "claw", -.05) for i, x in enumerate((-.6, .6))]])
        m.add(f"{s}_primaries", f"{s}_hand", (k * 1.4, -.4, 0), (Q2, 0, 0), [box(f"{s}_prim1", (1, 4, 15), (k * .3, .7, -7), (0, 0, 0), "wing"), box(f"{s}_prim2", (1, 3, 12), (k * .4, -2.6, -5.6), (0, 0, 0), "wing")])
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 3.9, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (5, 9, 9), (k * .3, -1.2, -.2), (4, 0, 0), "thigh"), box(f"{s}_th2", (4, 6, 7), (k * .2, -6.4, 0), (0, 0, 0), "thigh")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -9.2, 0), (66, 0, 0), [
        box(f"{s}_calf", (4, 7, 5), (k * .1, -2.2, -.4), (3, 0, 0), "thigh"), box(f"{s}_shank", (2, 7, 3), (0, -8.2, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -11.4, 0), (-44, 0, 0), [box(f"{s}_meta", (2, 8, 2), (0, -3.6, 0), (0, 0, 0), "foot", .05)])
    t = [box(f"{s}_pad", (3, 2, 3), (0, -.4, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 5), ("4", k * 1.0, -24, 4), ("2", -k * 1.0, 24, 4)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .9])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.9, 0), (0, ya, 0), "foot", 0 if n == "3" else .04), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .7) + (0, -.9, 0), (0, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.6, 0), (14, 0, 0), t)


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
    for nm in ("rest", "sleep"):                                                    # sits like a hen on the nest: belly down, wings folded along the flanks
        a = mk.A[nm]; B = a["bones"]
        for s in "lr":
            for b in ("arm", "forearm", "hand"):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [0, 0, 0]
            B[s + "_arm"]["position"] = {"0": [0, 2.4, 0]}
        rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["body"].cubes for p in BA.corners(m, "body", c, rot, pos).values())
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .05, 2)
        P_ = {b: min(float(-p[1]) for c in m.parts["l_" + b].cubes for p in BA.corners(m, "l_" + b, c, *BA.pose_from_anim(a, 0.0)).values()) for b in ("arm", "forearm", "secondaries", "hand", "primaries")}; print(nm, "wing lows", P_)
    fold(mk)


class Coat(R67.Coat):
    JAWY = 1.2
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(34, 32, 22), (52, 48, 31), (72, 66, 42), (94, 85, 54), (124, 110, 72), (178, 158, 112), (208, 190, 146)],
            ("forest", 0): [(58, 50, 38), (78, 67, 51), (96, 83, 64), (114, 99, 77), (136, 119, 94), (168, 150, 121), (192, 175, 146)],
            ("desert", 1): [(98, 62, 38), (140, 96, 58), (172, 126, 78), (194, 150, 98), (212, 174, 124), (232, 206, 164), (242, 224, 190)],
            ("desert", 0): [(124, 102, 76), (146, 122, 92), (164, 139, 107), (180, 154, 121), (196, 171, 138), (216, 195, 164), (230, 213, 186)],
            ("arctic", 1): [(58, 62, 78), (98, 104, 120), (142, 148, 160), (178, 183, 191), (202, 206, 211), (226, 229, 232), (242, 243, 245)],
            ("arctic", 0): [(98, 100, 106), (120, 122, 127), (140, 142, 146), (158, 160, 163), (178, 180, 182), (202, 204, 206), (220, 222, 224)]}
    # crest, eye; feather, bar, leg
    X = {("forest", 1): ((204, 62, 40), (248, 184, 52), (40, 36, 28), (226, 208, 168), (96, 84, 66)), ("forest", 0): ((124, 92, 66), (176, 124, 58), (76, 64, 48), (156, 136, 106), (98, 86, 68)),
        ("desert", 1): ((40, 132, 146), (252, 218, 84), (84, 54, 36), (244, 228, 194), (142, 104, 74)), ("desert", 0): ((164, 134, 98), (184, 136, 70), (132, 106, 78), (208, 186, 150), (144, 120, 94)),
        ("arctic", 1): ((132, 74, 164), (242, 186, 66), (54, 58, 76), (240, 242, 246), (92, 96, 112)), ("arctic", 0): ((142, 138, 148), (170, 142, 94), (112, 115, 124), (202, 204, 208), (116, 118, 124))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    FACE = {("forest", 1): (52, 126, 158), ("forest", 0): (140, 118, 92), ("desert", 1): (214, 112, 58), ("desert", 0): (206, 182, 146), ("arctic", 1): (110, 122, 186), ("arctic", 0): (186, 186, 190)}
    BEAK = {("forest", 1): (222, 172, 76), ("forest", 0): (124, 108, 84), ("desert", 1): (92, 74, 64), ("desert", 0): (140, 120, 96), ("arctic", 1): (66, 68, 82), ("arctic", 0): (120, 120, 126)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 5, 1); m = self.male
        if self.v == "desert": return (1.8 if (q + (1 - v) * 4) % 7 < 2.4 and v > .35 else 0) if m else (1 if v > .4 and q % 6 < 2 else 0)
        if self.v == "arctic": return (2 if v > .64 + .2 * (n - .5) else 0) if m else (1 if v > .45 and vnoise(x, y, z, 4, 5) > .6 else 0)
        return (-2 if (.34 < v < .48 and q % 5 < 2) or (.62 < v < .76 and (q + 2) % 5 < 2) else 0) if m else (1.2 if v > .4 and vnoise(x, y, z, 3.6, 5) > .62 else 0)   # rows of pale spots

    def plate(self, chord, along, L):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; k = 1 if self.male else .6
        if chord < 2: return mix(self.ramp[2], W, .45)
        c = mix(W, B, .9 * k) if chord in (4, 5, 8, 9) or chord >= L - 1 else W
        return mul(c, .84 if along % 2 == 0 else 1.0)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role
        if r == "arm": (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); return self.tone(3 if nr[0] * (1 if x > 0 else -1) < -.4 else 2, c, face, i, j, x, y, z, .3)
        if r in ("wing", "fan", "beak", "crest", "thigh"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; K_ = (self.v, int(self.male))
            if r == "wing": return self.plate(math.floor((1 - nz) * c.d), math.floor((1 - ny) * c.h) + (c.key[-1] == "2"), c.d)
            if r == "fan":
                W, B, _ = self.EXTRA[K_]; d = math.floor((1 - nz) * c.d); e = c.d - d
                col = B if e <= 2 else mix(W, self.ridge, .85 if self.male else .4) if e <= 5 else mix(self.ramp[1], W, .5) if d < 4 else W              # pale tip, crest colour band
                return mul(col, .86 if math.floor(nx * c.w) % 2 else 1.02)
            if r == "crest":
                return mul(mix(self.ridge, self.ramp[0], .5 if c.key == "crestbase" else .12 if j % 2 else 0), .9 if i % 3 == 2 else 1.04)
            if r == "beak":
                b = self.BEAK[K_]
                if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
                if c.key == "beak" and face in ("east", "west") and j == 1 and (rw - 1 - i if side < 0 else i) == 2: return mul(b, .22)
                if bone == "head" and j == rh - 1 and face not in ("top", "bottom"): return mul(b, .72)                    # cutting edge
                if c.key == "beaktip": b = mul(b, .84)
                return mul(b, 1.1 if face == "top" else .93 if bone == "jaw" else 1.0)
            out = nr[0] * side; v = max(.38, min(1, (y - 9) / 21)); T = lambda t: self.tone(t, c, face, i, j, x, y, z, .6)
            return T(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if y > 19 and out > -.5 else 0) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 else 0))
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; f = self.FACE[(self.v, int(self.male))]
        if role == "cheek": return MOUTH if face == "front" else T(4.6, .3)
        if role in ("lid", "brow"): return mul(self.ramp[1], .95)
        if key == "skull" and sf:
            E = {(1, 2): self.eye, (2, 2): (16, 11, 10), (3, 2): mul(self.eye, 1.05), (1, 3): mul(self.eye, .78), (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .76)}
            if (a, j) in E: return E[(a, j)]
            if j == 0: return mul(self.ramp[1], 1)
            if a <= 4 and j <= 5 or a <= 2 and j <= 6: return mul(f, 1.14 if j == 4 else .84 if j == 1 else 1.0)            # bare coloured face
            return T(4.4 if j >= 6 else 2.6, .3)
        if key == "skull" and face == "front": return mul(f, .9)
        return T(2 if q[1] > -4 else 1.4, .4)
