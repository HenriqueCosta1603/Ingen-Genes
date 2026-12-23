"""InGen Genes, new dinosaur no. 30 - Maiasaura peeblesorum. Few sharp blocks; outline measured on the skeletal of the adult by S. Hartman
(skeletaldrawing.com, ROM 44770, 7.5 m), used only to take measurements, and scaled to the holotype skull of 0.82 m.
Identity: the "good mother lizard": a low wall of bone across the head before the eyes, long flat face, high shoulders, a row of small horny points along the back.
Small details: neck hanging in a deep curve, back highest over the shoulders and falling evenly to the tip of the tail, mitten hands, three hoofed toes.
Against the Lambeosaurus: no blade on the head, 1.2 m longer, longer muzzle, high shoulders. Against the Corythosaurus: no helmet.
Fact: 7.5 to 9 m, up to 4 t, femur 0.97 m at 7.5 m, nests of earth about 7 m apart with 30 to 40 eggs, warmed by rotting plants and not by the body; hatchlings
of 0.4 to 0.5 m whose legs were not ready, with worn teeth: they were fed in the nest; herds of thousands; young ones on two legs, adults on four.
Points along the back: known from its close relative Brachylophosaurus. Guess: colours, that they defend the nest together, how they carried the food."""
from kit67 import *
from skin import *
import maia_head as LH
SP, HIP, SCALE, QUAD, LIKE = "maiasaura", 38.7, .80, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [24.4]
SHOW = ("walk", "run", "nest", "give", "attack", "eat"); LABEL = dict(nest="faz o ninho com as mãos", give="traz comida para o filhote", attack="pisa com as mãos", eat="come no chão")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=6, jaw=4, tooth=6, spine=4, ribcage=4, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=6),
    java=["size(8.2, 2.7, 1.6, 0.85, 0.5)", "body(3200, 9.0, 8)", "egg(EggSize.LARGE, 11000, 0x5A3426, 0xE8D8BC)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.STAND)", "strike(7, 26)", "famousFor(SourceType.BONE)", "nests()"],
    pt=("Maiassaura", "Cretáceo Sup. · Herbívoro", "A boa mãe. Faz ninhos de terra em colônia, cobre os ovos com plantas e leva comida aos filhotes. Não mexa no ninho!\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dela."),
    en=("Maiasaura", "Late Cretaceous · Herbivore", "The good mother. Nests in colonies, warms the eggs under plants and feeds her young. Keep away from the nest!\n\nDNA: Badlands. Fossil bones are 3x more likely to be hers."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.18, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.52, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.2, w=5, fight="hooves")
# z, top, bottom, half width as measured; 21.9 px = 1 m. The spine lies at two thirds of the height
_M = dict(t6=(-94.5, 33.3, 32.3, .6), t5=(-72, 36.7, 34.2, 1.5), tm=(-62, 38.4, 33.6, 2.0), t4=(-51, 40.4, 33.0, 2.5), t3=(-34, 43.5, 30.4, 3.7), t2=(-21, 45.3, 28.0, 5.0), t1=(-7, 46.9, 23.6, 6.7),
          h1=(5, 47.6, 19.8, 7.7), b1=(18, 47.6, 19.0, 8.0), b2=(31, 44.9, 20.8, 6.4), n0=(29.5, 45.0, 21.6, 5.6), n1=(40, 37.6, 24.6, 3.9), n2=(47, 37.0, 27.2, 3.2), n3=(53, 41.6, 33.4, 2.7))
_S = {k: (z, b + (t - b) * .66, (t - b) * .34, (t - b) * .66, w) for k, (z, t, b, w) in _M.items()}
ST = {k: v for k, v in _S.items() if k[0] != "n"}; NK = {k: v for k, v in _S.items() if k[0] == "n"}
PIV = dict(body=(0, 38.7), tail_1=(-7, 39.4), tail_2=(-21, 39.4), tail_3=(-34, 39), tail_4=(-51, 37.9), neck_1=(31, 35.5), neck_2=(40, 32.6), head=(53.4, 37.8))
PITCH = 20


def build(hip=HIP):
    m = D.Model(SP, 3.0, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(tuck=True, wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def points(bone, key, a, b, n, h=2):
        """row of small horny points along the spine, all apart from each other"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; out = []
        for i in range(n):
            t = (i + .5) / n; z, y = A[0] + (B[0] - A[0]) * t, A[1] + A[2] + (B[1] + B[2] - A[1] - A[2]) * t
            out.append(box(f"{key}{i}", (1, h, 2), (0, y - py + .3, z - pz), (24, 0, 0), "point"))
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0), diag=3)
        ,*points("body", "pa", "t1", "h1", 3), *points("body", "pb", "h1", "b1", 4), *points("body", "pc", "b1", "b2", 4)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(0, 1), diag=1) + points("neck_1", "pd", "n0", "n1", 3, 1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 1), ob=2.2, diag=1) + seg("neck_2", "neck3", "n2", "n3", "neck", o=(1, 0), wt=.84, diag=1))
    A, B = PIV["neck_2"], PIV["head"]; LH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), diag=3), *points("tail_1", "pe", "t2", "t1", 4)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", True, o=(0, 3)), *points("tail_2", "pf", "t3", "t2", 4, 1)])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "tm", "t4", "tail", o=(0, 2)), box("tail4b", (2, 3, 12), (0, 35.7 - 37.9, -66.6 + 51), (-4, 0, 0), "tail"), box("tail5", (1, 2, 24), (0, 34.2 - 37.9, -82.6 + 51), (-6.6, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.0, FY[0], 35.0), (24, 0, 0), [box(f"{p}_sh", (4, 15, 8), (0, -2.0, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 5), (0, -9.4, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.0, 0), (-38, 0, 0), [box(f"{p}_fore", (3, 13, 4), (0, -5.4, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.4, .1), (14, 0, 0), [box(f"{p}_mitt", (3, 7, 4), (0, -3.0, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (3, 2, 2), (0, -5.6, 1.8), (0, 0, 0), "hoof", .04), box(f"{p}_pinky", (1, 4, 1), (k * 1.8, -2.0, -1.2), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.7, hip - 1, -1), (-28, 0, 0), [box(f"{p}_th", (6, 20, 15), (k * .4, -5.0, .4), (4, 0, 0), "leg"), box(f"{p}_th2", (5, 9, 9), (k * .2, -15.6, .5), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -19.0, 0), (57, 0, 0), [box(f"{p}_calf", (5, 9, 8), (k * .1, -3.4, -.9), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 9, 5), (0, -10.4, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (4, 8, 5), (0, -3.2, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (6, 3, 6), (0, -7.4, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.1, -16, 4), (-2.1, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -7.6, 2.4])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (2, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.6, 0), (-29, 0, 0), c)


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

    class Maia(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # scoops a hollow: chest down, head low, the hands pull the soil back one after the other; at the end it looks at the work
            def nest(t):
                e = min(1, t / .14, (1 - t) / .16); dig = lambda ph: max(0, math.sin(2 * math.pi * (5 * t + ph))) if .12 < t < .82 else 0
                p = add(f(-.12 * e, 9 * e), n(22 * e, 14 * e + 3 * S(5 * t) * e), tl(-6 * e, 6, t))
                return add(p, {"fl_upper": [-26 * dig(0), 0, 0], "fl_lower": [18 * dig(0), 0, 0], "fr_upper": [-26 * dig(.5), 0, 0], "fr_lower": [18 * dig(.5), 0, 0]})
            self.put("nest", 3.0, nest, 60, False)
            # bends over the young, opens the bill and lets the chewed plants fall in small nods
            k = keyed([(0, f()), (.22, add(f(-.09, 8), n(29, 11))), (.34, add(f(-.11, 9), n(32, 12), jaw(13))), (.78, add(f(-.11, 9), n(32, 12), jaw(11))), (.86, add(f(-.08, 7), n(27, 8), jaw(2))), (1, f())])
            self.put("give", 2.6, lambda t: add(k(t), n(0, 3.5 * S(4 * t) if .3 < t < .8 else 0), jaw(3 * S(8 * t) if .34 < t < .78 else 0), tl(0, w, t)), 52, False)
    return Maia(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: an okapi (dark chestnut, white bars on the legs and rump, pale cheeks); desert: a dama gazelle (rufous neck and saddle, white flanks, belly and rump); tundra: a musk ox (dark brown, cream saddle, pale stockings)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(34, 20, 22), (54, 32, 31), (76, 45, 40), (98, 60, 50), (124, 79, 64), (176, 142, 116), (212, 190, 162)],
            ("forest", 0): [(58, 42, 34), (80, 59, 47), (103, 78, 62), (122, 95, 76), (142, 114, 93), (182, 156, 130), (206, 186, 160)],
            ("desert", 1): [(86, 44, 26), (122, 64, 36), (154, 86, 50), (178, 108, 66), (198, 134, 90), (230, 208, 178), (244, 234, 214)],
            ("desert", 0): [(104, 76, 52), (134, 101, 71), (160, 125, 91), (179, 145, 109), (196, 165, 130), (222, 202, 174), (234, 220, 198)],
            ("arctic", 1): [(32, 25, 23), (50, 39, 34), (70, 55, 47), (90, 72, 61), (114, 94, 80), (176, 158, 138), (216, 204, 186)],
            ("arctic", 0): [(58, 50, 45), (78, 67, 60), (98, 86, 77), (117, 104, 94), (138, 125, 114), (182, 170, 156), (208, 198, 186)]}
    # crest, eye
    HEADC = {("forest", 1): ((206, 128, 62), (214, 152, 62)), ("forest", 0): ((160, 118, 82), (170, 128, 72)), ("desert", 1): ((96, 132, 142), (216, 164, 74)), ("desert", 0): ((156, 140, 118), (172, 130, 76)),
             ("arctic", 1): ((196, 98, 62), (218, 172, 84)), ("arctic", 0): ((150, 120, 100), (162, 134, 94))}
    # rim of the crest, its foot
    X_ = {("forest", 1): ((236, 214, 170), (88, 52, 42)), ("forest", 0): ((186, 160, 128), (108, 82, 64)), ("desert", 1): ((46, 36, 34), (164, 96, 58)), ("desert", 0): ((116, 88, 66), (166, 132, 98)),
          ("arctic", 1): ((230, 216, 194), (76, 58, 49)), ("arctic", 0): ((182, 168, 150), (104, 90, 80))}
    HORN = (72, 62, 54)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        k = .8 if self.male else .4; n = vnoise(x, y, z, 4, 2)
        if self.v == "forest":                                                                       # pale cheek, dark muzzle
            if z > 21: return mix(col, self.ramp[0], .6 * k)
            return mix(col, self.ramp[6], .75 * k) if v < .56 + .12 * (n - .5) and z > 1 else col
        if self.v == "desert":                                                                       # white face with a rufous crown, thin dark line from the eye to the bill
            if part == "head" and abs(y - 3.6 + (z - 10) * .16) < .7 and 12 < z < 24: return mix(col, (74, 46, 34), k)
            return mix(col, self.ramp[6], .85 * k) if z > 8 + 5 * (v - .5) or v < .42 else col
        return mix(col, self.ramp[5], .6 * k) if z > 22 + 3 * n else col                               # pale muzzle

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 7, 1); k = 1 if m else .5; cream = (234, 220, 194)
        if self.v == "forest":
            return mix(col, self.ramp[0], .45 * k) if v > .90 else col
        if self.v == "desert":
            if s is not None: return mix(col, self.ramp[6], .85 * k) if v < .14 or 5 < s < 8 and v < .34 else col                 # white patch on the throat
            e = .10 + .50 * max(0, min(1, (19 - z) / 16)) + .22 * max(0, min(1, (-6 - z) / 14)) + .16 * (n - .5) + .06 * (vnoise(x, y, z, 2.5, 5) - .5)            # white climbs from the belly over the flank and the rump
            return mix(col, self.ramp[6], (.9 if v < e - .05 else .45) * k) if v < e else col
        e = abs(z - 8) / 15 + .9 * abs(v - 1) + .5 * (n - .5) + .16 * (vnoise(x, y, z, 2.5, 5) - .5)
        if s is None and e < .80: return mix(col, cream, (.74 if e < .68 else .42) * k)          # cream saddle
        return mix(col, self.ramp[0], .35 * k) if s is not None and v > .5 else col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "crest", "l_lid", "r_lid"): return LH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "point": return mul(mix(self.ramp[1], self.HORN, .5), 1.18 if j == 0 or face == "top" else .9)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            return self.overlay(T(interp(self.TONE, v - self.LOW[self.v])), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (18 if bone[0] == "b" else 15); v = max(.38, min(.72, y / 56))
            if not out: return T(4.0, .3)
            col = T(round(interp(self.TONE, v)) if hi else 2.4 + .8 * y / 18, .35)
            if self.v == "forest" and not key.endswith("_calf") and j >= rh * (.42 if key.endswith("_th") else .8 if key.endswith("_sh") else 0) and (j + (2 if key.endswith("_th2") else 0)) % 5 < 2 and rnd(i // 2, j // 5, sum(map(ord, key))) > .10: return mix(col, (234, 220, 194), .85 if m else .4)    # bars of an okapi
            if not hi and self.v != "forest": return mix(col, self.ramp[6], .75 if m else .4)
            return self.overlay(col, None, z if bone[0] == "b" else 40, max(v, .42), x, y, c, face, i, j) if hi else col
        if r == "foot": return T(1.6 if self.v == "forest" else 4.7, .3)
        if r == "hoof": return mul((92, 82, 70), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
