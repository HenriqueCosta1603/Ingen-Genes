"""InGen Genes, new dinosaur no. 55 - Olorotitan arharensis. Few sharp blocks. Outline measured on the scale skeleton and the skull of Godefroit, Bolotsky and Bolotsky (2012, figs. 3 and 22),
used only to take measurements.
Identity: "titanic swan": the longest neck of all hadrosaurs (18 vertebrae) hanging in an S, and a fan of bone that opens backwards behind the head, higher than the skull, with a spur at its lower corner.
Small details: front edge of the crest thick and upright, long legs (shin as long as the thigh), hips higher than the shoulders, deep stiff tail that hardly bends.
Against the Corythosaurus: the crest is open behind and stands over the neck, no half disc, longer neck. Against the Lambeosaurus: fan instead of a hatchet. Against the Tsintaosaurus: crest wide and swept back.
Fact: 8 m, 2.6 to 3.4 t, about the end of the Cretaceous, Kundur, Amur region, Russia; crest hollow; tips of the spines of the tail lock into one another (perhaps an illness of that one animal).
Guess: that a pair stays together for life, dances face to face like swans and stands by its dead; the lower crest of the female; colours."""
from kit67 import *
from skin import *
from giga import cell
import oloro_head as TH
SP, HIP, SCALE, QUAD, LIKE = "olorotitan", 50.4, .80, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .85; DEADNECK = -20; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [35.0]; LENS, LIFT = 42, 1.12
SHOW = ("walk", "dance", "attack"); LABEL = dict(dance="dança do casal", mourn="fica ao lado do par morto", display="mostra a crista", attack="pisa com as mãos", eat="come no chão", call="chama")
INFO = dict(clade="ORNITHISCHIAN", regions=["tundra"], drops=[("minecraft:bone", 2, 6), ("minecraft:leather", 3, 6)], guide="arctic",
    parts=dict(skull=7, jaw=4, tooth=6, spine=5, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=1),
    java=["size(8.0, 3.2, 1.7, 0.85, 0.7)", "body(3000, 9.4, 7)", "egg(EggSize.LARGE, 11500, 0xD8D6D0, 0xB23A2E)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)", "strike(7, 26)", "famousFor(SourceType.BONE)", "pairs(3.85)"],
    pt=("Olorotitã", "Cretáceo Sup. · Herbívoro", "O \"cisne titânico\". Escolhe um par para a vida toda, dança com ele e o defende dos caçadores.\n\nDNA: Tundra. O osso fóssil é 3x mais provável de ser dele."),
    en=("Olorotitan", "Late Cretaceous · Herbivore", "The \"titanic swan\". It takes a mate for life, dances with it and defends it from hunters.\n\nDNA: Tundra. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.26, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.56, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.25, w=5, fight="hooves")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-76, 41.2, 1.3, 1.3, .9), t4=(-58, 46.8, 3.0, 3.6, 1.7), t3=(-39, 52.2, 5.8, 6.6, 3.0), t2=(-21, 52.8, 9.0, 13.2, 4.7), t1=(-8, 51.2, 11.8, 18.2, 6.7),
          h1=(6, 48.4, 13.8, 18.4, 8.0), b1=(20, 46.0, 14.4, 19.2, 8.4), b2=(30, 44.6, 13.4, 15.6, 7.2))
NK = dict(n0=(28, 44.0, 13.2, 14.4, 6.6), n1=(40, 40.8, 7.8, 8.8, 4.6), n2=(47.6, 39.8, 6.0, 6.4, 3.6), n3=(54.6, 45.0, 4.9, 5.2, 3.0), n4=(58.8, 51.6, 3.9, 4.4, 2.6))
PIV = dict(body=(0, 50.4), tail_1=(-8, 52.6), tail_2=(-21, 53.6), tail_3=(-39, 52.6), tail_4=(-58, 46.8), neck_1=(34, 45.0), neck_2=(46.4, 39.8), head=(58.9, 52.8))
PITCH = 3


def build(hip=HIP):
    m = D.Model(SP, 3.2, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, tuck=True, **{**dict(wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def frill(bone, key, a, b, h, up=0):
        """thin fold of skin along the spine"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; za, ya, zb, yb = A[0], A[1] + A[2], B[0], B[1] + B[2]; an = -math.degrees(math.atan2(yb - ya, zb - za))
        return [box(key, (1, h + 3, math.hypot(zb - za, yb - ya) + 1), (0, (ya + yb) / 2 - py + h / 2 - 1.5 + up, (za + zb) / 2 - pz), (an, 0, 0), "frill")]

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0), diag=3),
        *frill("body", "frill1", "t1", "h1", 1), *frill("body", "frill2", "h1", "b1", 1), *frill("body", "frill3", "b1", "b2", 1)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(0, 1), diag=1) + seg("neck_1", "neck1b", "n1", "n2", "neck", o=(.6, 1), diag=1) + frill("neck_1", "frill4", "n0", "n1", 1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n2", "n3", "neck", o=(1.6, 1), ob=2.2, diag=1) + seg("neck_2", "neck3", "n3", "n4", "neck", o=(1, .4), wt=.84, diag=1))
    A, B = PIV["neck_2"], PIV["head"]; TH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), diag=3), *frill("tail_1", "frill6", "t2", "t1", 1)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", True, o=(0, 3)), *frill("tail_2", "frill7", "t3", "t2", 1)])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), box("tailtip", (1, 2, 8), (0, 40.2 - 46.8, -79.4 + 58), (-14, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.0, FY[0], 36.5), (20, 0, 0), [box(f"{p}_sh", (4, 17, 8), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 5), (0, -11.0, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.8, 0), (-32, 0, 0), [box(f"{p}_fore", (3, 16, 4), (0, -6.8, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -14.6, .1), (12, 0, 0), [box(f"{p}_mitt", (3, 7, 4), (0, -3.0, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (3, 2, 2), (0, -5.5, 1.8), (0, 0, 0), "hoof", .04), box(f"{p}_pinky", (1, 4, 1), (k * 1.8, -2.0, -1.2), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.2, hip - 1, -1), (-24, 0, 0), [box(f"{p}_th", (6, 23, 14), (k * .5, -5.0, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (5, 10, 9), (k * .2, -16.8, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -21.4, 0), (50, 0, 0), [box(f"{p}_calf", (5, 13, 8), (k * .1, -4.6, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 13, 5), (0, -14.6, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (4, 10, 5), (0, -4.0, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (6, 3, 6), (0, -9.2, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.2, -16, 4), (-2.2, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -9.4, 2.6])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (2, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -20.6, 0), (-26, 0, 0), c)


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
    from gen_theropods61 import S, add, body, keyed

    class Oloro(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # the dance of a pair, face to face and by the same clock (DinoPairGoal): bow, rise, sway three times with a stamp on every beat, stand tall on the hind legs, settle
            sway = lambda s, up: add(f(-.02, -4, **{("fl" if s > 0 else "fr"): (.02, up, 16)}), n(-24, 14, 26 * s, 20 * s, 12 * s), body(0, 4 * s, 3 * s), tl(6, -10 * s))               # noqa: E731
            d = keyed([(0, add(f(-.01, -1), n(-4, 0))), (.10, add(f(-.09, 7, fl=(.08, 0, 0), fr=(.08, 0, 0)), n(30, 24), tl(-6))), (.15, add(f(-.09, 7, fl=(.08, 0, 0), fr=(.08, 0, 0)), n(33, 28), tl(-6))),
                       (.24, add(f(-.01, -4), n(-28, 4), tl(6))), (.33, sway(1, .10)), (.37, sway(1.06, 0)), (.46, sway(-1, .10)), (.50, sway(-1.06, 0)), (.59, sway(1, .10)), (.63, sway(1.06, 0)),
                       (.74, add(f(-.05, -17, fl=(.05, .24, 34), fr=(.09, .20, 30)), n(-22, -10), jaw(14), tl(12))), (.82, add(f(-.05, -18, fl=(.07, .26, 36), fr=(.05, .23, 32)), n(-26, -14), jaw(18), tl(13))),
                       (.91, add(f(-.05, 0), n(-8, 4), tl(2))), (1, add(f(-.01, -1), n(-4, 0)))])
            self.put("dance", 5.6, lambda t: add(d(t), jaw(2.2 * S(16 * t)) if .72 < t < .84 else n()), 112)
            # beside the dead mate: neck hanging, the bill strokes it, pushes twice, waits, looks up once
            k = keyed([(0, add(f(-.03, 2), n(42, 4), tl(-9))), (.16, add(f(-.03, 2), n(45, -4, 5, 4), tl(-9))), (.28, add(f(-.05, 4), n(43, -12, 2), tl(-8))), (.36, add(f(-.03, 2), n(41, 2), tl(-9))), (.44, add(f(-.05, 4), n(43, -12, -2), tl(-8))),
                       (.54, add(f(-.03, 2), n(42, 4, -5, -4), tl(-9))), (.72, add(f(-.02, 0), n(8, 10, 8, 8), tl(-6))), (.82, add(f(-.02, 0), n(6, 6, 9, 10), jaw(9), tl(-6))), (1, add(f(-.03, 2), n(42, 4), tl(-9)))])
            self.put("mourn", 7.2, lambda t: add(k(t), n(1.5 * S(3 * t))), 90)
            # one call, two notes
            k = keyed([(0, f()), (.14, add(f(-.03, 2), n(10, 4), tl(-3))), (.26, add(f(-.01, -4), n(-24, -8), jaw(17), tl(6))), (.46, add(f(-.01, -4), n(-26, -10), jaw(20), tl(7))), (.54, add(f(-.02, -1), n(-16, -4), jaw(5), tl(4))),
                       (.62, add(f(0, -4), n(-27, -10), jaw(18), tl(8))), (.82, add(f(0, -4), n(-28, -10), jaw(20), tl(8))), (1, f())])
            on = lambda t: .26 < t < .46 or .62 < t < .82                                                                                   # noqa: E731
            self.put("call", 2.4, lambda t: add(k(t), jaw(2.4 * S(12 * t)) if on(t) else n(), tl(0, w, t)), 50, False)
            # crest from the side: bill to the breast, the fan stands straight up, slow turns to both flanks
            self.put("display", 3.4, lambda t: add(f(-.02, -3), n(-20 + 4 * S(2 * t), 30 + 5 * S(2 * t), 26 * S(t), 30 * S(t), 7 * S(t)), jaw(3 + 3 * S(2 * t)), tl(8, 16, t)), 40)
    return Oloro(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """three birds of the Amur. forest: a mandarin duck (purple breast behind white bars, golden flanks, green back, copper crest); desert: a swan goose (pale throat, chestnut nape with a sharp edge between them,
    brown body with pale hems); tundra: a red-crowned crane (white, black throat, black end of the tail, red crest). The females are the plain birds of each kind."""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(50, 44, 38), (76, 66, 52), (106, 90, 66), (134, 114, 80), (158, 137, 99), (196, 182, 154), (222, 214, 196)],
            ("forest", 0): [(62, 58, 54), (82, 77, 71), (102, 96, 88), (120, 114, 105), (138, 131, 121), (174, 168, 158), (204, 199, 190)],
            ("desert", 1): [(60, 44, 35), (86, 64, 49), (112, 86, 65), (134, 106, 81), (156, 129, 101), (208, 187, 156), (234, 219, 194)],
            ("desert", 0): [(74, 62, 52), (100, 85, 71), (123, 107, 91), (143, 126, 109), (162, 146, 128), (202, 189, 170), (225, 215, 200)],
            ("arctic", 1): [(96, 98, 102), (136, 139, 143), (170, 173, 176), (192, 195, 197), (207, 210, 211), (224, 226, 226), (238, 240, 240)],
            ("arctic", 0): [(102, 99, 96), (132, 129, 125), (158, 155, 151), (177, 174, 169), (192, 189, 184), (211, 208, 203), (226, 223, 218)]}
    # crest, eye
    HEADC = {("forest", 1): ((190, 100, 48), (150, 92, 44)), ("forest", 0): ((132, 118, 104), (140, 104, 70)), ("desert", 1): ((178, 116, 58), (176, 104, 54)), ("desert", 0): ((156, 126, 96), (160, 112, 70)),
             ("arctic", 1): ((180, 42, 38), (184, 138, 70)), ("arctic", 0): ((158, 92, 84), (166, 132, 86))}
    # edge of the crest, its foot
    X_ = {("forest", 1): ((48, 88, 76), (104, 62, 46)), ("forest", 0): ((178, 169, 154), (98, 91, 83)), ("desert", 1): ((66, 47, 38), (124, 86, 58)), ("desert", 0): ((96, 78, 64), (134, 112, 90)),
          ("arctic", 1): ((48, 47, 50), (74, 56, 56)), ("arctic", 0): ((112, 107, 105), (138, 126, 121))}
    HORN = (64, 56, 50)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        m = self.male; n = vnoise(x, y, z, 3, 2) - .5
        if self.v == "forest":
            if not m: return mix(col, self.ramp[6], .8) if v < .2 or 1.5 < z < 13 and 3.0 < (y - 4.6) ** 2 / 6 + (z - 7.4) ** 2 / 12 < 4.4 else col        # pale ring of the duck
            if part == "jaw" or v < .24: return mix(col, (188, 118, 62), .7)
            if z < 13 + n * 2 and .50 < v < .80 and z < 6: return mix(col, self.ramp[6], .85)                       # white band behind the eye
            if v > .70 and z < 12: return mix(col, (58, 86, 74), .75)                                              # green cap
            return mix(col, (150, 76, 44), .72) if z < 17 + 2 * n else mix(col, (112, 62, 50), .6)                 # copper cheeks, reddish snout
        if self.v == "desert":
            if 24.0 < z < 25.6: return mix(col, self.ramp[6], .9)                                                  # white line at the root of the bill
            return mix(col, (96, 58, 40) if m else (126, 100, 80), .85) if v > .50 + .05 * n and part != "jaw" else mix(col, self.ramp[6], .85)
        dark = (46, 45, 49) if m else (124, 120, 117)
        if z < 5.5 + 2 * n and v > .34 and part != "jaw": return mix(col, self.ramp[6], .85)                        # white behind the eye
        return mix(col, dark, .9)

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; r = self.ramp; lum = .72 + .5 * sum(col) / (3 * 150)
        P = lambda c_, k: mix(col, mul(c_, max(.8, min(1.12, lum))), k)                                           # noqa: E731
        if self.v == "forest":
            if v < .20 + .05 * n: return P(r[6], .8)
            if not m: d, q = cell(x, y, z, 5.4, 7); return mix(col, r[6], .55) if .22 < v < .66 and d < .95 else col        # pale spots on the flanks
            if s is not None and s > 15 + 4 * n: return P((156, 82, 46), .8) if v > .3 else P((190, 130, 80), .7)   # copper sails of the neck
            if v > .80 + .06 * n: return P((52, 80, 72), .82)                                                      # green back
            if z > 25 + 2 * (v - .5): return P((112, 62, 80), .78)                                                 # purple breast
            if s is None and (22.6 < z - 2 * (v - .5) < 24.8 or 18.6 < z - 2 * (v - .5) < 20.4) and v < .74: return P(r[6], .9)
            if s is None and 20.4 <= z - 2 * (v - .5) <= 22.6 and v < .74: return P((62, 48, 50), .8)
            return mix(col, r[1], .32) if s is None and (z * .5 + v * 9) % 3 < .7 else col                         # fine waves on the flank
        if self.v == "desert":
            if s is not None and s > 5: return P((98, 60, 42) if m else (128, 102, 82), .85) if v > .56 + .05 * n else P(r[6], .82)
            if v < .26 + .05 * n: return P(r[6], .75)
            w = (z + 5 * v + 1.2 * math.sin(v * 20)) % 6
            return mix(col, r[5], .55 if m else .4) if w < 1.1 and v < .9 else col                                  # pale hems, row behind row
        dark = (50, 49, 53) if m else (128, 124, 121)
        if s is not None and s > 7 + 5 * n - 6 * (v - .5): return P(r[6], .7) if v > .80 + .04 * n else mix(col, dark, .9)      # black throat, white nape
        if s is None and z < -47 + 7 * n - 6 * (v - .5): return mix(col, dark, .88)                                 # black end of the tail
        return P(r[1], .30) if s is None and v > .5 and (z + 4 * v) % 9 < 1.2 else col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "crest", "l_lid", "r_lid"): return TH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r == "frill": return self.overlay(mul(self.ramp[1], .8 if math.floor(z) % 3 == 0 else 1), None if bone[:4] != "neck" else 9, z, .99, x, y, c, face, i, j)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            return self.overlay(T(interp(self.TONE, v - self.LOW[self.v])), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (24 if bone[0] == "b" else 21); v = max(.40, min(.85, y / 60))
            if self.v == "arctic" and y < 24: return mix(T(2.6, .3), (56, 56, 60) if m else (122, 118, 115), .85)                 # dark legs of the crane
            if not out: return T(4.2, .3)
            col = T(interp(self.TONE, v) if hi else 2.6 + .7 * y / 18, .35)
            if not hi: return mix(col, (176, 112, 62), .5 if m else .25)
            return self.overlay(col, None, z if bone[0] == "b" else 12, max(.42, min(v, .74)), x, y, c, face, i, j) if hi else col
        if r == "foot": return mix(T(2.4, .3), (52, 52, 56) if m else (116, 112, 109), .85) if self.v == "arctic" else mix(T(3, .3), (176, 112, 62), .5 if m else .25)
        if r == "hoof": return mul((84, 75, 65), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
