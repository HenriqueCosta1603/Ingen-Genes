"""InGen Genes, new dinosaur no. 94 - Shantungosaurus giganteus, the largest duckbill. Few sharp blocks; frame of its closest relative, the Edmontosaurus (no. 33), outline measured anew.
Measured: skull of the type 1.63 m, mounted skeleton in Beijing 14.7 m, a second one 16.6 m; high spines over the hips and a deep tail as in the mounts and the drawing by N. Tamura (both only to take measurements). 1 model pixel = 8.1 cm.
Identity: sheer size, 15 m; the back rises to a hump over the hips and falls to a low shoulder; very long flat head without a crest, shovel bill; soft pad over the nose of the male; a row of low hoof-like spikes from the neck to the tail.
Against the Edmontosaurus: 3 m longer and twice the weight, no comb, hump over the hips instead of a ridge on the shoulders, longer head.
Fact: Wangshi Group, Zhucheng, Shandong, 78 to 73 million years ago; 13 to 16 t, the heaviest animal that could still walk on two legs; about 1,500 teeth; bonebeds of thousands of bones, nearly all of this one species.
Its relatives ground up rotten wood: chips of it lie in fossil dung (Chin 2007, 2017). Inferred: spikes from the skin of the Edmontosaurus.
Guess: the colours (okapi, giant eland, reindeer), and that it chews things small for others."""
from kit67 import *
from skin import *
import shantu_head as LH
SP, HIP, SCALE, QUAD, LIKE = "shantungosaurus", 40.5, 1.30, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [28.0]
SHOW = ("walk", "mill", "spit"); LABEL = dict(mill="mói com 1.500 dentes", spit="cospe o que moeu", attack="pisa com as mãos", eat="come no chão", call="chama a manada", run="corre")
LENS, LIFT = 42, 1.10
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 4, 9), ("minecraft:leather", 6, 12)], guide="forest",
    parts=dict(skull=5, jaw=5, tooth=8, spine=6, ribcage=4, pelvis=5, tail=5, forelimb=5, hindlimb=6, egg=1),
    java=["size(15.0, 4.6, 2.5, 0.88, 0.55)", "body(13000, 7.2, 16)", "egg(EggSize.LARGE, 14000, 0x5A3828, 0xE4D8C0)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 34, 30, Defense.STAND)", "strike(8, 30)", "famousFor(SourceType.BONE)", "mills()", "answers()"],
    pt=("Shantungossauro", "Cretáceo Sup. · Herbívoro", "O maior bico-de-pato. Dê flor, cana ou tronco: ele mói com 1.500 dentes e cospe o dobro, ou papel.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Shantungosaurus", "Late Cretaceous · Herbivore", "The largest duckbill. Give it flowers, cane or logs: 1,500 teeth grind them into twice as much, or paper.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.45, .62, .68, .15, .013, 1.0, 2.2, 28, WALK), run=(.66, .94, .40, .26, .035, 1.8, 1.8, 42, None), t=1.4, w=5, fight="hooves")
# z, top, bottom, half width as measured; 14.5 px = 1 m. The spine lies at two thirds of the height
_M = dict(t6=(-102, 38.6, 37.4, .7), t5=(-84, 43.4, 41.0, 1.4), tm=(-65, 47.4, 41.2, 2.3), t4=(-49, 50.4, 39.0, 3.1), t3=(-33.3, 53.0, 34.8, 4.3), t2=(-20.5, 55.2, 32.0, 5.6), t1=(-8, 56.4, 27.6, 7.0),
          h1=(5, 55.4, 24.6, 7.7), b1=(19, 51.4, 23.0, 7.9), b2=(34, 45.0, 23.4, 6.6), n0=(32.5, 45.0, 23.0, 6.1), n1=(44, 40.4, 27.4, 4.5), n2=(51.5, 41.4, 31.4, 3.7), n3=(58.5, 46.0, 36.2, 3.2))
_S = {k: (z, b + (t - b) * .66, (t - b) * .34, (t - b) * .66, w) for k, (z, t, b, w) in _M.items()}
ST = {k: v for k, v in _S.items() if k[0] != "n"}; NK = {k: v for k, v in _S.items() if k[0] == "n"}
PIV = dict(body=(0, 40.5), tail_1=(-8, 44), tail_2=(-20.5, 45), tail_3=(-33.3, 46), tail_4=(-49, 45.6), neck_1=(34, 36.6), neck_2=(44, 35.6), head=(59.5, 42.6))
PITCH = 20


def build(hip=HIP):
    m = D.Model(SP, 3.0, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(tuck=True, wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def spikes(bone, key, a, b, n, h=2):
        """one hoof-like spike over every vertebra, leaning back"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; out = []
        for i in range(n):
            t = (i + .5) / n; z, y = A[0] + (B[0] - A[0]) * t, A[1] + A[2] + (B[1] + B[2] - A[1] - A[2]) * t
            out.append(box(f"{key}{i}", (1, h, 3 if h > 1 else 2), (0, y - py + (.5 if h > 1 else .2), z - pz), (16, 0, 0), "point"))
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0), diag=3),
        *spikes("body", "pa", "t1", "h1", 3, 3), *spikes("body", "pb", "h1", "b1", 4, 3), *spikes("body", "pc", "b1", "b2", 4, 3)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(0, 1), diag=1) + spikes("neck_1", "pd", "n0", "n1", 3))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 1), ob=2.2, diag=1) + seg("neck_2", "neck3", "n2", "n3", "neck", o=(1, 0), wt=.84, diag=1) + spikes("neck_2", "pj", "n1", "n2", 2))
    A, B = PIV["neck_2"], PIV["head"]; LH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), diag=3), *spikes("tail_1", "pe", "t2", "t1", 3, 3)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", True, o=(0, 3)), *spikes("tail_2", "pf", "t3", "t2", 3)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)), *spikes("tail_3", "pg", "t4", "t3", 4)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "tm", "t4", "tail", o=(0, 2)), box("tail4b", (3, 5, 11), (0, 44.6 - 45.6, -69 + 49), (-12, 0, 0), "tail"), box("tail4c", (2, 3, 13), (0, 43.0 - 45.6, -79 + 49), (-13, 0, 0), "tail"),
                               box("tail5", (1, 2, 18), (0, 39.9 - 45.6, -92.4 + 49), (-13, 0, 0), "tail"), *spikes("tail_4", "ph", "tm", "t4", 4), *spikes("tail_4", "pi", "t5", "tm", 5, 1)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.4, FY[0], 37.6), (24, 0, 0), [box(f"{p}_sh", (5, 16, 10), (0, -2.2, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 6), (0, -10.4, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.2, 0), (-38, 0, 0), [box(f"{p}_fore", (4, 14, 5), (0, -6.0, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.8, .1), (14, 0, 0), [box(f"{p}_mitt", (4, 7, 5), (0, -3.2, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (5, 2, 5), (0, -6.0, .9), (0, 0, 0), "hoof", .02), box(f"{p}_pinky", (1, 4, 1), (k * 1.8, -2.2, -1.4), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.0, hip - 1, -1), (-28, 0, 0), [box(f"{p}_th", (7, 21, 16), (k * .4, -5.6, .6), (4, 0, 0), "leg"), box(f"{p}_th2", (6, 10, 11), (k * .2, -16.8, .5), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -20.6, 0), (57, 0, 0), [box(f"{p}_calf", (6, 10, 9), (k * .1, -3.8, -.9), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (5, 9, 6), (0, -11.4, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (5, 8, 6), (0, -3.4, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (7, 3, 7), (0, -7.6, .2), (0, 0, 0), "foot"), box(f"{p}_heel", (6, 3, 3), (0, -7.5, -2.9), (0, 0, 0), "foot", -.06)]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.4, -18, 4), (-2.4, 18, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -7.8, 2.2])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (3, 2, 3), o + d * (L + .7) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -14.6, 0), (-29, 0, 0), c)


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Shantu(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # "mill": the lower jaw swings out, shuts and slides back under load, two beats a second; the throat and the head follow
            def mill(t):
                u = 4 * t; q = u % 1; op = max(0, math.sin(math.pi * min(1, q / .55))); sl = math.sin(2 * math.pi * q)
                return add(f(.004 * S(2 * t), 1.2 + .4 * S(2 * t)), n(9 + 1.2 * S(u), 14 + 2.2 * op, 0, 2.0 * sl, 2.4 * sl), {"jaw": [2 + 11 * op, 7 * sl, 3 * sl]}, tl(1, w, t))
            self.put("mill", 2.0, mill, 64)
            # "spit": the head goes down and forward, the bill opens wide and lets the paste drop (tick 14), a shake of the head, up again
            low = add(f(-.05, 5), n(26, 6), tl(3))
            k = keyed([(0, f()), (.32, add(low, jaw(4))), (.42, add(low, n(5, -7), jaw(24))), (.58, add(low, n(3, -4), jaw(20))), (.70, add(low, jaw(5))), (1, f())])
            self.put("spit", 1.7, lambda t: add(k(t), n(0, 0, 0, 6 * S(5 * t), 5 * S(5 * t)) if .56 < t < .76 else n()), 40, False)
    return Shantu(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: the okapi (dark chocolate with a red gloss, pale face, white bars across the rump and the upper legs); desert: the giant eland (tawny, thin white upright stripes, black neck with a white edge);
    tundra: the reindeer in autumn (brown-grey back, white neck, dark flank band, white rump)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(40, 24, 22), (58, 34, 29), (76, 44, 35), (95, 56, 43), (117, 72, 54), (150, 104, 80), (186, 146, 116)],
            ("forest", 0): [(54, 42, 36), (74, 57, 48), (94, 73, 61), (113, 90, 75), (134, 110, 92), (166, 142, 121), (194, 173, 150)],
            ("desert", 1): [(96, 58, 34), (134, 84, 48), (164, 106, 62), (186, 126, 78), (204, 148, 100), (224, 186, 146), (240, 220, 192)],
            ("desert", 0): [(112, 84, 58), (142, 110, 78), (166, 132, 97), (184, 151, 114), (200, 170, 134), (220, 197, 166), (234, 218, 194)],
            ("arctic", 1): [(56, 50, 48), (82, 73, 68), (106, 95, 87), (128, 116, 107), (150, 138, 128), (184, 175, 166), (220, 215, 208)],
            ("arctic", 0): [(74, 68, 63), (102, 94, 87), (126, 117, 108), (146, 137, 127), (166, 157, 147), (192, 184, 175), (216, 210, 202)]}
    # spikes of the back, eye
    HEADC = {("forest", 1): ((150, 110, 82), (188, 134, 62)), ("forest", 0): ((138, 112, 92), (158, 120, 72)), ("desert", 1): ((70, 50, 40), (190, 136, 60)), ("desert", 0): ((140, 104, 76), (164, 124, 72)),
             ("arctic", 1): ((92, 82, 76), (178, 142, 84)), ("arctic", 0): ((128, 118, 108), (150, 126, 92))}
    # the pad over the nose
    X_ = {("forest", 1): (178, 92, 66), ("forest", 0): (146, 112, 92), ("desert", 1): (166, 84, 58), ("desert", 0): (176, 132, 102), ("arctic", 1): (160, 104, 92), ("arctic", 0): (156, 134, 122)}
    WHITE = {"forest": (226, 214, 194), "desert": (242, 232, 212), "arctic": (228, 226, 220)}
    HORN = (70, 62, 56)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        k = .9 if self.male else .5; n = vnoise(x, y, z, 4, 2) - .5; W = self.WHITE[self.v]
        if self.v == "forest":                                                                       # pale cheeks, dark crown and muzzle
            return mix(col, W, .62 * k) if v < .70 + .12 * n and -1 < z < 21 + 5 * n else mix(col, self.ramp[0], .45 * k) if z > 21 else col
        if self.v == "desert":                                                                       # chestnut brow, pale bar before the eye, pale throat
            if 14.5 < z + .5 * (y - 3) < 17.5 and v > .45: return mix(col, W, .8 * k)
            return mix(col, W, .6 * k) if v < .34 + .1 * n else mix(col, (92, 52, 34), .5 * k) if z > 17 and v > .5 else col
        return mix(col, W, .55 * k) if z < 3 + 4 * n else mix(col, self.ramp[0], .55 * k) if z < 30 else mix(col, W, .5 * k)

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 7, 1) - .5; f = vnoise(x, y, z, 2.5, 5) - .5; k = .92 if m else .5; W = self.WHITE[self.v]
        if self.v == "forest":
            if s is not None: return mix(col, W, .25 * k) if v < .3 + .1 * n else col
            if -17 < z < 3 and v < .72 + .1 * n:                                                     # bars over the rump, narrower towards the front
                q = (y * .9 + .42 * z + 2.4 * math.sin(z * .35) + 300) % 5.0; return mix(col, W, .86 * k) if q < (1.9 if z < -4 else 1.2) + .5 * f else col
            return mix(col, self.ramp[0], .4 * k) if v > .84 + .1 * n else col
        if self.v == "desert":
            if s is not None: return mix(col, (52, 38, 32), .85 * k) if s < 17 and v < .82 + .1 * n else col        # black neck
            if 26 + 2 * n < z < 29.6 + 2 * n and v > .2: return mix(col, W, .85 * k)                          # its white edge
            if z > 29: return mix(col, (52, 38, 32), .85 * k) if v < .82 + .1 * n else col
            if -22 < z < 25 and v > .24 + .1 * n and (z + 1.6 * math.sin(y * .22) + 300) % 6.2 < 1.1 + .3 * f: return mix(col, W, .84 * k)
            return mix(col, W, .5 * k) if v < .18 + .08 * n else col
        if s is not None or z > 28 + 5 * n - 4 * (v - .5): return mix(col, W, (.86 if v < .85 else .5) * k)       # white mane
        if z < -9 and z > -26 and v < .60 + .12 * n: return mix(col, W, .75 * k)                          # white rump
        if -9 < z < 25 and .26 < v + .12 * n < .42: return mix(col, self.ramp[0], .7 * k)               # dark band along the flank
        return mix(col, W, .6 * k) if v < .2 else col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return LH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male; W = self.WHITE[self.v]
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "point": return mul(mix(mix(self.ramp[1], self.HORN, .4), self.ridge, .5 if m else .3), 1.2 if j == 0 or face == "top" else .92)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            t = interp(self.TONE, (max(v, .2) if r == "neck" else v) - self.LOW[self.v]); t -= .4 if r == "torso" and .3 < v < .8 and (z + .2 * y) % 5 < .9 else 0          # faint folds over the ribs
            return self.overlay(T(t), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (17 if bone[0] == "b" else 15); v = max(.38, min(.70, y / 58))
            if not out: return T(4.0, .3)
            col = T(round(interp(self.TONE, v)) if hi else 2.5 + .8 * y / 18, .35)
            if self.v == "forest":                                                                     # bars go on down to the elbow and the knee, white stockings below
                if y < 11: return mix(col, W, .7 if m else .4) if y > 4.5 else col
                q = (y * .9 + .42 * z + 2.4 * math.sin(z * .35) + 300) % 5.0; return mix(col, W, .8 if m else .42) if q < 1.7 and (bone[0] == "b" or y < 26) else col
            n = vnoise(x, y, z, 5, 4) - .5; k = .92 if m else .5; hind = bone[0] == "b"                   # the thigh and the shoulder take over what the body has there, with a soft edge
            up = max(0, min(1, (y + 9 * n - 27) / 6)); up = round(up * 3) / 3
            if self.v == "arctic":
                if y < 4.5 + 3 * n: return mix(col, W, .5 * k)                                          # pale rings over the hooves
                if hind and z < -12 + 5 * n and y > 24 + 8 * n: return mix(col, W, .6 * k)              # rump
                return mix(col, W, .62 * k * up) if not hind else mix(col, self.ramp[0], .45 * k) if y < 20 + 6 * n else col
            if not hind: return mix(col, (52, 38, 32), .85 * k * up if y > 20 else .6 * k if 11.5 < y + 3 * n < 15.5 else 0)
            return self.overlay(col, None, z, max(v, .42), x, y, c, face, i, j) if hi else mix(col, (60, 42, 34), .5 if m and 12 < y < 16 else 0)
        if r == "foot": return T(2.0 if self.v == "arctic" else 3.2, .3)
        if r == "hoof": return mul((86, 77, 68), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
