"""InGen Genes, new dinosaur no. 33 - Edmontosaurus annectens. Few sharp blocks; outline measured on the skeletal by S. Hartman (skeletaldrawing.com, 12.1 m) and on the
living outline that Sereno et al. 2025 (Science) drew from the mummies of Wyoming; both used only to take measurements.
Identity: comb of soft skin on the head, broad hanging bill, high ridge of flesh from the neck to the hips and behind it one row of small hoof-like spikes to the end of the tail.
Small details: skin folded over every vertebra on the ridge, thin wrinkled skin over the ribs, three wide hooves and a round heel pad on the hind foot, one hoof on the mitten hand.
Against the Maiasaura: no bone on the head, 4 m longer, lower and longer face, the ridge. Against the crested ones: nothing hard on the head.
Fact: 12 m, 5 to 6 t, skull 1.18 m, mostly on four legs and on two when fast; about 45 km/h in a model of 2007; the muscle of the tail gave it stamina and not a fast start, so a
tyrannosaur won the sprint and lost the long run (Persons and Currie 2014); herds of thousands; a tail with a healed bite of a tyrannosaur. Guess: colours, that the whole herd bolts at once."""
from kit67 import *
from skin import *
import edmonto_head as LH
SP, HIP, SCALE, QUAD, LIKE = "edmontosaurus", 41.5, 1.10, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [28.0]
SHOW = ("walk", "run", "startle", "scent", "attack", "eat"); LABEL = dict(run="estouro da manada", startle="empina e dá o alarme", scent="fareja depois da corrida", attack="pisa com as mãos", eat="come no chão")
INFO = dict(clade="ORNITHISCHIAN", regions=["tundra"], drops=[("minecraft:bone", 3, 6), ("minecraft:leather", 4, 8)], guide="arctic",
    parts=dict(skull=6, jaw=4, tooth=6, spine=4, ribcage=4, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=6),
    java=["size(12.1, 3.7, 1.9, 0.95, 0.5)", "body(5600, 8.6, 10)", "egg(EggSize.LARGE, 12000, 0x4A4438, 0xDCD2BC)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 50, 40, Defense.FLEE)", "strike(8, 26)", "famousFor(SourceType.SKIN_FEATHER)", "stampedes()"],
    pt=("Edmontossauro", "Cretáceo Sup. · Herbívoro", "Crista macia de pele e bico largo. A manada dispara junta e vence o caçador no cansaço. Saia da frente!\n\nDNA: Tundra. A pele fóssil é 3x mais provável de ser dele."),
    en=("Edmontosaurus", "Late Cretaceous · Herbivore", "Soft comb and a broad bill. The herd bolts as one and outlasts its hunters. Get out of the way!\n\nDNA: Tundra. Fossil skin is 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.18, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.52, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.2, w=5, fight="hooves")
# z, top, bottom, half width as measured; 14.5 px = 1 m. The spine lies at two thirds of the height
_M = dict(t6=(-97, 35.0, 34.0, .6), t5=(-81.8, 39.7, 38.0, 1.3), tm=(-63.6, 43.4, 38.9, 2.0), t4=(-48.5, 45.8, 37.6, 2.7), t3=(-33.3, 47.9, 34.0, 3.9), t2=(-21, 48.8, 30.2, 5.3), t1=(-8, 49.5, 25.6, 7.0),
          h1=(5, 50.2, 22.6, 7.9), b1=(19, 50.3, 21.2, 8.4), b2=(34, 47.6, 23.8, 6.7), n0=(32.5, 47.6, 24.6, 6.0), n1=(44, 40.6, 28.0, 4.3), n2=(51, 40.2, 30.2, 3.5), n3=(57.6, 45.2, 35.6, 2.9))
_S = {k: (z, b + (t - b) * .66, (t - b) * .34, (t - b) * .66, w) for k, (z, t, b, w) in _M.items()}
ST = {k: v for k, v in _S.items() if k[0] != "n"}; NK = {k: v for k, v in _S.items() if k[0] == "n"}
PIV = dict(body=(0, 41.5), tail_1=(-8, 41.4), tail_2=(-21, 42.4), tail_3=(-33.3, 43.2), tail_4=(-48.5, 43), neck_1=(34, 38.6), neck_2=(44, 36.0), head=(58.6, 42.2))
PITCH = 20
RIDGE = [(-9, 50.0), (-2, 52.2), (6, 53.6), (14, 54.4), (22, 54.0), (29, 52.0), (35, 48.6), (41, 44.4), (47, 42.4), (53, 43.4), (57, 46.4)]      # upper edge of the ridge of flesh


def build(hip=HIP):
    m = D.Model(SP, 3.0, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(tuck=True, wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def ridge(bone, key, a, b, wide=2):
        """the soft ridge between two points of its upper edge, sunk in the back"""
        pz, py = PIV[bone]; out = []
        for i in range(a, b):
            (za, ya), (zb, yb) = RIDGE[i], RIDGE[i + 1]; L = math.hypot(zb - za, yb - ya); g = -math.degrees(math.atan2(yb - ya, zb - za)); n = math.radians(g); H = 6
            c = ((za + zb) / 2 - math.sin(n) * -0 - pz, (ya + yb) / 2 - py); up = (-(yb - ya) / L, (zb - za) / L)
            out.append(box(f"{key}{i}", (wide, H, math.ceil(L + .6)), (0, c[1] - up[1] * H / 2, c[0] - up[0] * H / 2), (g, 0, 0), "ridge", .03 * (i % 2)))
        return out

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
        *ridge("body", "ra", 0, 6, 3)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(0, 1), diag=1) + ridge("neck_1", "rb", 6, 7))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 1), ob=2.2, diag=1) + seg("neck_2", "neck3", "n2", "n3", "neck", o=(1, 0), wt=.84, diag=1) + ridge("neck_2", "rc", 7, 10))
    A, B = PIV["neck_2"], PIV["head"]; LH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), diag=3), *spikes("tail_1", "pe", "t2", "t1", 3)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", True, o=(0, 3)), *spikes("tail_2", "pf", "t3", "t2", 3)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)), *spikes("tail_3", "pg", "t4", "t3", 4)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "tm", "t4", "tail", o=(0, 2)), box("tail4b", (3, 4, 10), (0, 40.6 - 43, -67.6 + 48.5), (-9, 0, 0), "tail"), box("tail4c", (2, 2, 12), (0, 39.0 - 43, -77.6 + 48.5), (-11, 0, 0), "tail"),
                               box("tail5", (1, 1, 16), (0, 36.6 - 43, -89.8 + 48.5), (-14, 0, 0), "tail"), *spikes("tail_4", "ph", "tm", "t4", 4), *spikes("tail_4", "pi", "t5", "tm", 5, 1)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.4, FY[0], 37.6), (24, 0, 0), [box(f"{p}_sh", (4, 16, 9), (0, -2.2, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 5), (0, -10.4, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.2, 0), (-38, 0, 0), [box(f"{p}_fore", (3, 14, 4), (0, -6.0, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.8, .1), (14, 0, 0), [box(f"{p}_mitt", (3, 7, 4), (0, -3.2, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (4, 2, 4), (0, -6.0, .9), (0, 0, 0), "hoof", .02), box(f"{p}_pinky", (1, 4, 1), (k * 1.8, -2.2, -1.4), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.0, hip - 1, -1), (-28, 0, 0), [box(f"{p}_th", (6, 20, 14), (k * .4, -5.6, .6), (4, 0, 0), "leg"), box(f"{p}_th2", (5, 10, 9), (k * .2, -16.8, .5), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -20.6, 0), (57, 0, 0), [box(f"{p}_calf", (5, 10, 8), (k * .1, -3.8, -.9), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 9, 5), (0, -11.4, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (4, 8, 5), (0, -3.4, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (6, 3, 6), (0, -7.6, .2), (0, 0, 0), "foot"), box(f"{p}_heel", (5, 3, 3), (0, -7.5, -2.9), (0, 0, 0), "foot", -.06)]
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

    class Edmonto(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # the alarm: both hands leave the ground, the head flies up with a call, the hands beat the air and come down
            k = keyed([(0, f()), (.16, add(f(-.06, 4), n(14, 6), tl(-4))), (.40, add(f(-.03, -19, fl=(.10, .30, 34), fr=(.04, .24, 40)), n(-20, -14, 14, 10), jaw(18), tl(9))), (.62, add(f(-.03, -18, fl=(.05, .24, 40), fr=(.10, .30, 34)), n(-18, -12, -14, -10), jaw(14), tl(8))),
                       (.84, add(f(-.05, 3), n(-4, -6), jaw(3), tl(2))), (1, f())])
            self.put("startle", 1.1, k, 40, False)
            # after the run: head high, nose in the wind, looks over one shoulder and then the other, breathes deep
            def scent(t):
                turn = 26 * S(t) + 8 * S(2 * t); sniff = 2.2 * S(12 * t) * max(0, S(2 * t))
                return add(f(.006 * S(6 * t), -3.5 + .7 * S(6 * t)), n(-24 + 3 * S(2 * t), -2 + sniff, turn, turn * .8, 0), jaw(4 + 3 * S(6 * t)), tl(5, w * 1.6, t))
            self.put("scent", 5.0, scent, 72)
    return Edmonto(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: a northern shoveler, the duck with the widest bill (dark green head and neck, cream breast, chestnut flanks); desert: a pronghorn (tawny, white belly, flank and rump, white bars on the throat, dark face);
    tundra: a harp seal (silver, black face, dark harp from the shoulders over the flank)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(48, 30, 24), (74, 45, 33), (102, 60, 42), (128, 76, 51), (152, 96, 66), (190, 146, 108), (222, 198, 164)],
            ("forest", 0): [(62, 50, 38), (84, 68, 52), (107, 88, 67), (128, 107, 83), (149, 127, 101), (184, 164, 136), (208, 192, 166)],
            ("desert", 1): [(96, 58, 34), (130, 80, 46), (160, 102, 60), (184, 124, 78), (204, 150, 104), (234, 214, 186), (246, 238, 222)],
            ("desert", 0): [(108, 82, 58), (136, 106, 76), (162, 130, 96), (182, 150, 114), (198, 170, 136), (224, 206, 180), (236, 224, 204)],
            ("arctic", 1): [(52, 52, 56), (86, 86, 90), (122, 122, 126), (152, 153, 156), (178, 180, 182), (206, 208, 208), (226, 228, 227)],
            ("arctic", 0): [(74, 68, 64), (100, 94, 88), (128, 121, 114), (150, 143, 136), (171, 164, 157), (196, 190, 183), (214, 209, 203)]}
    # comb and ridge, eye
    HEADC = {("forest", 1): ((186, 92, 58), (212, 168, 70)), ("forest", 0): ((146, 108, 80), (168, 134, 80)), ("desert", 1): ((178, 84, 60), (206, 152, 74)), ("desert", 0): ((166, 124, 94), (170, 130, 78)),
             ("arctic", 1): ((190, 112, 84), (198, 160, 92)), ("arctic", 0): ((150, 126, 110), (160, 136, 100))}
    # rim of the comb, its foot
    X_ = {("forest", 1): ((226, 168, 112), (52, 74, 58)), ("forest", 0): ((180, 146, 112), (98, 80, 62)), ("desert", 1): ((226, 160, 120), (120, 74, 48)), ("desert", 0): ((198, 164, 130), (134, 104, 78)),
          ("arctic", 1): ((226, 176, 146), (72, 68, 70)), ("arctic", 0): ((184, 164, 146), (104, 96, 90))}
    HORN = (72, 62, 54)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        k = .9 if self.male else .35; n = vnoise(x, y, z, 4, 2)
        if self.v == "forest":                                                                       # bottle green down to the throat, that thins out on the muzzle
            g = mix((28, 52, 42), (62, 98, 74), max(0, min(1, 1.1 - v + .5 * (n - .5))))
            return mix(col, g, k * (z + 9 * (n - .5) + 3 * (vnoise(x, y, z, 2, 9) - .5) < 27)) if self.male else mix(col, self.ramp[0], .4 if v > .66 + .1 * n else 0)
        if self.v == "desert":                                                                       # dark mask along the top of the muzzle, white cheek
            if z > 14 and v > .52 + .16 * (n - .5): return mix(col, (62, 42, 34), .75 * k)
            return mix(col, self.ramp[6], .8 * k) if v < .5 + .1 * (n - .5) and z > 0 else col
        e = v + .02 * (z - 6) + .3 * (n - .5)                                                        # black face, silver throat
        return mix(col, (36, 35, 39), .9 * k) if e > .30 and z > -1 else col

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 7, 1); f = vnoise(x, y, z, 2.5, 5) - .5; k = .9 if m else .4
        if self.v == "forest":
            if s is not None and s > 5 + 3 * (n - .5): return mix(col, mix((28, 52, 42), (58, 92, 70), max(0, min(1, 1 - v))), k) if m else col
            if s is not None or z > 27 + 5 * (n - .5) + 6 * (v - .5):                                 # cream breast behind a straight edge
                return mix(col, (230, 214, 184), .85 * k) if v < .80 + .1 * f else mix(col, self.ramp[0], .5 * k)
            if z < -9: return mix(col, (40, 50, 42), .6 * k) if v > .52 + .2 * (n - .5) + .06 * f else col
            return mix(col, (44, 50, 42), .7 * k) if v > .76 + .14 * (n - .5) + .06 * f else col      # dark back
        if self.v == "desert":
            if s is not None: return mix(col, self.ramp[6], .9 * k) if v < .62 and (3 < s < 6.6 or 11 < s < 14.6) else col      # two white bars on the throat
            e = .36 + .06 * math.sin(z * .22) + .10 * (n - .5) + .05 * f + (.44 * max(0, min(1, (-3 - z) / 5)) if z > -19 else .02)      # white flank with a sharp edge, white rump
            return mix(col, self.ramp[6], (.92 if v < e - .04 else .5) * k) if v < e else col
        if s is not None: return mix(col, self.ramp[1], .35 * k) if v > .8 and s < 6 else col
        a = (24 - z) / 30                                                                            # the harp: from the shoulders back and down over the flank, then up to the hip
        h = .80 - .52 * math.sin(math.pi * max(0, min(1, a))) ** .8; wd = .13 + .05 * (n - .5)
        if -8 < z < 25 and abs(v - h - .04) < wd + .03 * f: return mix(col, (44, 43, 47), .9 * k)
        return mix(col, (44, 43, 47), .5 * k) if vnoise(x, y, z, 3, 8) > .80 and z < 0 else col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "crest", "l_lid", "r_lid"): return LH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "point": return mul(mix(mix(self.ramp[1], self.HORN, .5), self.ridge, .22 if self.male else .1), 1.2 if j == 0 or face == "top" else .92)
        if r == "ridge":                                                                             # a fold of skin over every vertebra, warmer towards the edge
            e = max(0, 1 - (interp(sorted(RIDGE), z) - y) / 4.5); g = 1 + .08 * (rnd(i, j, sum(map(ord, key))) - .5)
            col = mix(T(1.8, .3), self.ridge, (.62 if self.male else .3) * e); fold = (z - .28 * y) % 4.4 < 1
            return mul(col, g * (.76 if fold and face != "top" else 1.06 if face == "top" else 1))
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            return self.overlay(T(interp(self.TONE, (max(v, .2) if r == "neck" else v) - self.LOW[self.v])), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (18 if bone[0] == "b" else 15); v = max(.38, min(.72, y / 56))
            if not out: return T(4.0, .3)
            col = T(round(interp(self.TONE, v)) if hi else 2.4 + .8 * y / 18, .35)
            if not hi: return mix(col, self.ramp[6], .7 if m else .35) if self.v == "desert" else mix(col, self.ramp[1], .3) if self.v == "arctic" else col
            return self.overlay(col, None, z if bone[0] == "b" else 40, max(v, .42), x, y, c, face, i, j) if hi else col
        if r == "foot": return T(1.6 if self.v == "forest" else 4.7, .3)
        if r == "hoof": return mul((92, 82, 70), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
