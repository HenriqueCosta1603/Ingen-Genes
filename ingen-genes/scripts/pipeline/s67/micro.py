"""InGen Genes 2.0.67 - Microraptor gui. Few sharp blocks, crow sized.
Identity: four wings. Long flight feathers on the arms and also on the shins and feet; glossy black coat.
Small details: tail as a thin stick that ends in a diamond fan with two long feathers, small bare snout, small sickle claw, no crest.
Against the Velociraptor: hind wings, much longer front wings, short snout; against the Compsognathus: wings and fan."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE, LIGHT = "microraptor", 17.0, .2334, True
SHUT = (0, 0, 0); SHUTX = .95
A1, A2, A3, Q1, Q2 = 58, -128, 42, 76, 32                                   # folded arm: shoulder, elbow, wrist; folded feathers
ST = dict(t3=(-22, 17.8, 1.2, 1.3, 1.1), t2=(-12, 17.4, 1.8, 2.1, 1.6), t1=(-4, 17.2, 3.0, 3.6, 2.6), h1=(3, 17, 3.5, 4.2, 3.2), b1=(8.5, 17.2, 3.6, 4.8, 3.5), b2=(13, 18.2, 3.0, 3.6, 2.6))
NK = dict(n0=(11, 18.4, 2.9, 4.2, 2.7), n1=(15.2, 23.2, 2.4, 2.7, 2.2), n2=(17.6, 27, 2.1, 2.2, 1.9))
PIV = dict(body=(0, 17), tail_1=(-4, 17.4), tail_2=(-12, 17.6), tail_3=(-22, 17.9), tail_4=(-32, 18.3), neck_1=(12, 19.4), neck_2=(15, 23.2), head=(17.4, 26.6))


def build(hip=HIP):
    m = D.Model(SP, .45, shadow=.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle1", (5, 1, 9), (0, 3.6, 7.8), (-5, 0, 0), "plume"), box("mantle2", (4, 1, 8), (0, 3.4, .2), (3, 0, 0), "plume")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("ruff", (5, 4, 4), (0, .6, .8), (-48, 0, 0), "plume")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.2, 0), ob=2))
    m.add("head", "neck_2", (0, 4.2, 2.6), (0, 0, 0), [
        box("skull", (4, 5, 6), (0, .7, 1.6), (0, 0, 0), "skull"), box("occiput", (4, 4, 3), (0, .6, -1.7), (-28, 0, 0), "skull"),
        box("crown", (3, 1, 6), (0, 3.0, 1.3), (0, 0, 0), "gloss"), *pair("brow", (1, 1, 5), (1.8, 2.75, 1.9), (0, 0, 0), "brow"),
        box("snout", (3, 3, 3), (0, .0, 5.6), (12, 0, 0), "snout"), box("nose", (2, 2, 3), (0, -.6, 7.9), (10, 0, 0), "snout"),
        box("cheek", (3, 1, 4), (0, -2.2, 1.0), (0, 0, 0), "cheek"),
        *[c for i, (z, x) in enumerate(((5.2, 1.0), (6.6, 1.0), (8.2, .55))) for c in pair(f"tooth{i}", (1, 1, 1), (x, -1.8, z), (0, 0, 0), "tooth", -.14)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.15 * k, 1.2, 2.1), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -1.6, .4), (0, 0, 0), [box("jaw", (3, 1, 5), (0, -.5, 4.6), (0, 0, 0), "jaw"), box("jawfront", (2, 1, 2), (0, -.45, 7.5), (-3, 0, 0), "jaw"), box("tongue", (1, 1, 5), (0, -.1, 4.8), (0, 0, 0), "tongue")])
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1)))
    bone("tail_2", "tail_1", [box("tail2", (3, 3, 12), (0, 0, -4.8), (-2, 0, 0), "tail")])
    bone("tail_3", "tail_2", [box("tail3", (2, 2, 12), (0, .1, -4.8), (-2, 0, 0), "tail"), box("vane3", (5, 1, 8), (0, .3, -6), (-2, 0, 0), "vane")])
    bone("tail_4", "tail_3", [box("vane4", (9, 1, 8), (0, .15, -2.6), (-2, 0, 0), "vane"), box("vane5", (6, 1, 5), (0, .4, -8), (-2, 0, 0), "vane"),
                              *pair("stream", (2, 1, 12), (1.1, .2, -13), (-2, 0, 0), "stream"), *pair("pm_stream", (2, 1, 7), (1.1, .5, -22), (-2, 0, 0), "stream")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 3.4, .8, 10.4), (A1, 0, 0), [box(f"{s}_upper", (2, 7, 3), (0, -2.6, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_tertials", f"{s}_arm", (k * .4, 0, -.5), (8 - A1, 0, 0), [box(f"{s}_tert", (1, 5, 9), (k * .2, -2.6, -4), (0, 0, 0), "wing")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -5.5, 0), (A2, 0, 0), [box(f"{s}_lower", (2, 7, 2), (0, -3.2, 0), (0, 0, 0), "arm", -.05)])
        m.add(f"{s}_secondaries", f"{s}_forearm", (k * .9, 0, 0), (Q1, 0, 0), [
            box(f"{s}_cov", (1, 6, 8), (k * .8, -1.4, -3.4), (0, 0, 0), "covert"), box(f"{s}_sec1", (1, 4, 15), (0, -.4, -7), (0, 0, 0), "wing"), box(f"{s}_sec2", (1, 3, 12), (k * .1, -3.5, -5.6), (0, 0, 0), "wing")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -6.5, 0), (A3, 0, 0), [box(f"{s}_palm", (2, 3, 2), (0, -1.2, 0), (0, 0, 0), "arm"),
            *[box(f"{s}_c{i}", (1, 2, 1), (x, -3.4, .4), (10, 0, 0), "claw", -.05) for i, x in enumerate((-.6, .6))]])
        m.add(f"{s}_primaries", f"{s}_hand", (k * 1.2, -.4, 0), (Q2, 0, 0), [box(f"{s}_prim1", (1, 3, 20), (k * .3, 1.0, -9.6), (0, 0, 0), "wing"), box(f"{s}_prim2", (1, 3, 17), (k * .4, -1.8, -8.2), (0, 0, 0), "wing"), box(f"{s}_prim3", (1, 2, 12), (k * .5, -4.1, -5.8), (0, 0, 0), "wing")])
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.8, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (3, 6, 6), (k * .3, -.8, 0), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 4, 4), (k * .15, -4.6, .2), (0, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -5.8, 0), (68, 0, 0), [box(f"{s}_calf", (2, 7, 3), (k * .1, -2.4, -.3), (3, 0, 0), "thigh"), box(f"{s}_shank", (1, 4, 2), (0, -6.6, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_shinwing", f"{s}_shin", (k * .5, -1, -1), (-22, 0, 0), [box(f"{s}_shinq", (1, 6, 9), (k * .2, -2.6, -4.2), (0, 0, 0), "wing")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -7.8, 0), (-46, 0, 0), [box(f"{s}_meta", (1, 7, 1), (0, -2.8, 0), (0, 0, 0), "foot", .1)])
    m.add(f"{s}_hindwing", f"{s}_foot", (k * .5, 0, -.4), (16, 0, 0), [box(f"{s}_hind1", (1, 3, 14), (k * .1, -.6, -6.6), (0, 0, 0), "wing"), box(f"{s}_hind2", (1, 3, 10), (k * .2, -3.3, -4.6), (0, 0, 0), "wing")])
    t = [box(f"{s}_pad", (2, 1, 2), (0, -.5, 0), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 4), ("4", k * .7, -22, 3)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .4])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5, 0), (0, ya, 0), "foot"), box(f"{s}_claw{n}", (1, 1, 1), o + d * (L + .3) + (0, -.55, 0), (0, ya, 0), "claw", -.08)]
    t += [box(f"{s}_toe2", (1, 1, 2), (-k * .9, -.3, 1.2), (-20, 16 * k, 0), "foot"), box(f"{s}_sickle", (1, 3, 1), (-k * 1.1, .9, 2.2), (24, 0, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -6.0, 0), (14, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def wings(length, flap, up=0, sweep=44, n=16):
    """arms from folded to straight out; the feathers open like a fan"""
    b, sn = {}, lambda t, a, p=0: a * math.sin(2 * math.pi * (t + p))
    for s, k in (("l", 1), ("r", -1)):
        b[f"{s}_arm"] = lambda t, k=k: (-A1 - 2, 0, k * (86 + up + sn(t, flap)))
        b[f"{s}_tertials"] = lambda t: (A1 - 6, 0, 0)
        b[f"{s}_forearm"] = lambda t, k=k: (-A2 - 14, 0, k * sn(t, flap * .3, -.08))
        b[f"{s}_secondaries"] = lambda t: (-Q1 - 2, 0, 0)
        b[f"{s}_hand"] = lambda t, k=k: (-A3 + 18, 0, k * sn(t, flap * .4, -.16))
        b[f"{s}_primaries"] = lambda t: (-Q2 - sweep, 0, 0)
    return {k: {"rotation": {f"{round(length * i / n, 4):g}": [round(float(v), 3) for v in f(i / n)] for i in range(n + 1)}} for k, f in b.items()}


def post(mk):
    m = mk.m
    for nm in ("rest", "sleep"):                                                    # belly on the grass, wings shrugged up along the flanks, foot feathers laid flat
        a = mk.A[nm]; B = a["bones"]
        for s in "lr":
            for b in ("arm", "forearm", "hand"):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [0, 0, 0]
            B[s + "_arm"]["position"] = {"0": [0, 2.6, 0]}
        rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["body"].cubes for p in BA.corners(m, "body", c, rot, pos).values())
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .05, 2)
    fold(mk); mk.feathers()
    for nm in ("rest", "sleep"):
        for s, k in (("l", 1), ("r", -1)):
            a = mk.A[nm]; H = a["bones"][s + "_hindwing"]; F = sum(m.parts[f"{s}_{b}"].rot[0] + a["bones"][f"{s}_{b}"]["rotation"]["0"][0] for b in ("thigh", "shin", "foot")); best = None
            for y in (F, -F):                                                       # parent turned by F: the feathers point back and lie flat
                for z in (90, -90):
                    H["rotation"] = {"0": [-m.parts[s + "_hindwing"].rot[0], y, z]}; rot, pos = BA.pose_from_anim(a, 0.0)
                    P_ = np.array([p for c in m.parts[s + "_hindwing"].cubes for p in BA.corners(m, s + "_hindwing", c, rot, pos).values()], float); size = np.ptp(P_, axis=0)
                    e = size[1] + max(0, P_[:, 1].max()) - .02 * abs(P_[:, 0]).max() * 0 + (0 if size[2] > size[0] else 9) + .1 * abs(P_[:, 2].mean())
                    if best is None or e < best[0]: best = (e, y, z, size, P_.min(0), P_.max(0))
            H["rotation"] = {"0": [-m.parts[s + "_hindwing"].rot[0], best[1], best[2]]}; print(nm, s, best)
    sn = lambda t, a, p=0: a * math.sin(2 * math.pi * (t + p)); T, n = 1.2, 16
    L = {"body": lambda t: (4 + sn(t, 1.5), 0, 0), "neck_1": lambda t: (22, 0, 0), "neck_2": lambda t: (10, 0, 0), "head": lambda t: (-30, 0, sn(t, 2)),
         "tail_1": lambda t: (-3 + sn(t, 2, -.2), 0, 0), "tail_2": lambda t: (sn(t, 2, -.3), 0, 0), "tail_4": lambda t: (sn(t, 3, -.4), 0, 0)}
    for s, k in (("l", 1), ("r", -1)):                                                # hind wings: legs trail and spread, feathers flat on the air
        L[f"{s}_thigh"] = lambda t, k=k: (50, 0, k * (62 + sn(t, 3, .2)))
        L[f"{s}_shin"] = lambda t: (-55, 0, 0)
        L[f"{s}_foot"] = lambda t: (30, 0, 0)
        L[f"{s}_toe"] = lambda t: (40, 0, 0)
        L[f"{s}_shinwing"] = lambda t: (-5, 0, 0)
        L[f"{s}_hindwing"] = lambda t: (-27, 0, 0)
    mk.A["fly"] = {"loop": True, "animation_length": T, "bones": {**{b: {"rotation": {f"{round(T * i / n, 4):g}": [round(float(v), 3) for v in f(i / n)] for i in range(n + 1)}} for b, f in L.items()}, **wings(T, 7)}}
    a = mk.A["display"]; a["bones"].update(wings(a["animation_length"], 9, up=26, sweep=30))


class Coat(R67.Coat):
    JAWY = 1.6
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(13, 14, 20), (20, 22, 32), (30, 34, 50), (42, 47, 68), (56, 61, 82), (74, 78, 98), (96, 100, 118)],
            ("forest", 0): [(32, 30, 32), (44, 41, 42), (56, 52, 52), (68, 64, 62), (84, 79, 75), (104, 98, 92), (126, 119, 111)],
            ("desert", 1): [(34, 22, 18), (52, 34, 25), (72, 47, 33), (94, 62, 42), (134, 90, 54), (182, 130, 78), (210, 162, 106)],
            ("desert", 0): [(74, 57, 44), (94, 74, 57), (112, 90, 70), (130, 106, 84), (150, 125, 100), (176, 152, 124), (198, 176, 148)],
            ("arctic", 1): [(44, 46, 60), (78, 82, 98), (116, 121, 136), (152, 157, 170), (186, 190, 199), (218, 221, 226), (238, 240, 242)],
            ("arctic", 0): [(92, 92, 96), (114, 114, 117), (134, 134, 136), (152, 152, 153), (174, 174, 174), (198, 198, 197), (216, 216, 214)]}
    # ridge = gloss, eye; feather, gloss band, bare snout and leg
    X = {("forest", 1): ((44, 98, 184), (240, 172, 40), (24, 27, 42), (48, 104, 190), (58, 56, 62)), ("forest", 0): ((66, 78, 108), (174, 130, 62), (42, 40, 44), (74, 84, 110), (80, 74, 72)),
        ("desert", 1): ((36, 146, 110), (246, 190, 54), (44, 29, 23), (40, 150, 114), (88, 66, 52)), ("desert", 0): ((104, 112, 80), (186, 142, 66), (84, 65, 50), (118, 122, 88), (112, 92, 74)),
        ("arctic", 1): ((112, 84, 200), (238, 190, 78), (46, 48, 66), (120, 92, 208), (92, 94, 106)), ("arctic", 0): ((140, 134, 162), (178, 154, 96), (108, 108, 114), (154, 148, 174), (124, 122, 124))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 5, 1); m = self.male
        if self.v == "desert": return (1.5 if .2 < v < .62 and (q + 3 * (n - .5)) % 5 < 2 else 0) if m else (1 if v > .4 and q % 5 < 2 else 0)       # barred breast and flank
        if self.v == "arctic": return (1.9 if v > .74 + .16 * (n - .5) else 0) if m else (1 if v > .45 and vnoise(x, y, z, 3.4, 5) > .62 else 0)
        return 0 if m else (.9 if v > .45 and vnoise(x, y, z, 4, 5) > .6 else 0)

    def plate(self, chord, along, i, hind):
        """one gloss band that runs straight through all the feather plates of a wing"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; a, b = (5, 9) if hind else (7, 12)
        if chord < 3: return mix(self.ramp[1], W, .5)
        c = mix(W, B, .78 if self.male else .6) if a <= chord < b else W
        return mul(c, .8 if along % 2 == 0 else 1.0)

    def texel(self, bone, c, face, i, j, rw, rh):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]
        if c.role == "wing":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
            return self.plate((1 - nz) * c.d, math.floor((1 - ny) * c.h) + (c.key[-1] == "2"), i, "hind" in c.key or "shin" in c.key)
        if c.role in ("stream", "gloss"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
            if c.role == "gloss": return mul(mix(self.ramp[1], self.ridge, .75 if self.male else .5), .86 if j % 3 == 2 and face == "top" else 1.05)
            tip = nz < (.45 if c.key.startswith("pm") else .3 if not self.male else 0); return mul(B if tip else W, .86 if i % 2 else 1.0)
        col = super().texel(bone, c, face, i, j, rw, rh)
        if c.role in ("torso", "neck", "thigh", "plume", "covert") and self.v != "arctic":                       # the gloss: broad patches where the light falls
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
            g = vnoise(x, y, z, 5, 9)
            if y > 16 and g > (.5 if self.male else .62): col = mix(col, self.ridge, .42 if self.male else .3)
        return col

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; bare = self.EXTRA[(self.v, int(self.male))][2]
        if role == "jaw": return MOUTH if face == "top" else mul(bare, 1.12)
        if role == "cheek": return MOUTH if face == "front" else T(4.6, .3)
        if role in ("lid", "brow"): return mul(self.ramp[1], .95)
        if role == "snout":
            if face == "bottom": return MOUTH
            if key == "nose" and sf and (a, j) == (1, 0): return mul(self.ramp[0], .45)
            return mul(bare, 1.18 if face == "top" else 1.0 if j < rh - 1 else 1.3)
        if key == "skull" and sf:
            E = {(1, 1): self.eye, (2, 1): (16, 11, 10), (3, 1): mul(self.eye, 1.06), (1, 2): mul(self.eye, .8), (2, 2): (16, 11, 10), (3, 2): mul(self.eye, .75)}
            if (a, j) in E: return E[(a, j)]
            return mul(self.ramp[0], .85) if j in (1, 2) else T(4.6 if j >= 4 else 3 if j == 3 else 1.6, .3)
        return T(3.4 if -q[1] < -1 else 1.6, .4)
