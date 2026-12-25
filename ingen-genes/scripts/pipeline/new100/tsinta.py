"""InGen Genes, new dinosaur no. 44 - Tsintaosaurus spinorhinus. Few sharp blocks. Outline measured on the scale silhouette of the species and on the skull of Prieto-Marquez and Wagner (2013, fig. 7),
used only to take measurements.
Identity: the crest: a tall flat paddle that stands up over the eyes, leans a little back and ends in a round lobe; its front edge runs down in one curve to the bill. Not the thin "unicorn" horn of 1958.
Small details: snout that slopes steeply down to a thick rimmed bill, long nostril slit along the slope, swelling before the eye at the foot of the crest, neck that hangs in a deep bow, high back that is level from shoulder to hip.
Against the Lambeosaurus: paddle instead of a hatchet with a spur, steeper face, taller back, longer hands. Against the Corythosaurus: no half disc. Against the Parasaurolophus: upright, flat.
Fact: 8.3 m and about 2.5 t (Paul 2010), Campanian of Laiyang, Shandong; crest hollow, air way of the left and of the right side run up it apart from each other.
Guess: that it sang with two voices at once, in a choir at dawn and dusk, and copied tunes; the lower crest of the female; colours."""
from kit67 import *
from skin import *
import tsinta_head as TH
SP, HIP, SCALE, QUAD, LIKE = "tsintaosaurus", 41.0, .80, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [30.0]
SHOW = ("walk", "run", "sing", "display", "attack", "eat"); LABEL = dict(sing="canta com duas vozes", display="mostra a crista", attack="pisa com as mãos", eat="come no chão")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 2, 6), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=7, jaw=4, tooth=6, spine=4, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=1),
    java=["size(8.3, 2.7, 1.7, 0.85, 0.7)", "body(2500, 9.0, 7)", "egg(EggSize.LARGE, 11500, 0x3A3436, 0xC96A4A)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)", "strike(7, 26)", "famousFor(SourceType.TOOTH)", "sings()"],
    pt=("Tsintaossauro", "Cretáceo Sup. · Herbívoro", "Canta em coro ao amanhecer e ao anoitecer, com duas vozes. Toque um bloco musical e ele repete a melodia.\n\nDNA: Floresta. O dente fóssil é 3x mais provável de ser dele."),
    en=("Tsintaosaurus", "Late Cretaceous · Herbivore", "Herds sing at dawn and dusk, each with two voices. Play a tune on note blocks and it repeats it.\n\nDNA: Forest. Fossil teeth are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.26, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.56, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.25, w=5, fight="hooves")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-74, 41.4, 1.2, 1.2, .9), t4=(-58, 42.8, 2.4, 2.2, 1.6), t3=(-38, 43.1, 3.6, 3.7, 2.9), t2=(-20, 43.3, 6.3, 6.5, 4.8), t1=(-7, 42.2, 10.6, 11.6, 6.8),
          h1=(6, 39.6, 14.4, 16.2, 8.2), b1=(21, 38.6, 15.4, 15.2, 8.5), b2=(34, 38, 13.4, 13.4, 7.2))
NK = dict(n0=(31, 37.5, 14.6, 12.8, 6.4), n1=(45, 36.8, 10.0, 9.0, 4.6), n2=(55, 35.8, 6.6, 6.6, 3.5), n3=(63, 38.6, 5.2, 6.0, 3.1), n4=(68.6, 42.0, 4.2, 4.6, 2.7))
PIV = dict(body=(0, 41), tail_1=(-7, 43.4), tail_2=(-20, 43.6), tail_3=(-38, 43.2), tail_4=(-58, 42.8), neck_1=(37, 44.5), neck_2=(53, 35.6), head=(68.4, 43.6))
PITCH = -4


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
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), box("tailtip", (1, 2, 8), (0, 40.9 - 42.8, -76.6 + 58), (-6, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.3, FY[0], 42.5), (20, 0, 0), [box(f"{p}_sh", (4, 15, 8), (0, -2.0, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 5), (0, -9.8, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.4, 0), (-32, 0, 0), [box(f"{p}_fore", (3, 14, 4), (0, -6.0, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.9, .1), (12, 0, 0), [box(f"{p}_mitt", (3, 7, 4), (0, -3.0, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (3, 2, 2), (0, -5.5, 1.8), (0, 0, 0), "hoof", .04), box(f"{p}_pinky", (1, 4, 1), (k * 1.8, -2.0, -1.2), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.2, hip - 1, -1), (-24, 0, 0), [box(f"{p}_th", (6, 20, 14), (k * .5, -4.4, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (5, 9, 9), (k * .2, -14.6, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -18.6, 0), (50, 0, 0), [box(f"{p}_calf", (5, 10, 8), (k * .1, -3.6, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 10, 5), (0, -11, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (4, 9, 5), (0, -3.5, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (6, 3, 6), (0, -8.2, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.2, -16, 4), (-2.2, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -8.4, 2.6])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (2, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -14.8, 0), (-26, 0, 0), c)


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

    class Tsinta(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # song: crest high, bill open, the head rocks slowly from side to side and the breath trembles in the throat
            self.put("sing", 3.2, lambda t: add(f(-.03 + .012 * S(2 * t), -4), n(-26 + 3 * S(2 * t), -10, 9 * S(t), 7 * S(t), 5 * S(t)), jaw(15 + 5 * S(2 * t + .2) + 2.4 * S(16 * t)), tl(7 + 2 * S(2 * t), 9, t)), 64)
            # one call, two notes
            k = keyed([(0, f()), (.14, add(f(-.03, 2), n(10, 4), tl(-3))), (.26, add(f(-.01, -4), n(-24, -8), jaw(17), tl(6))), (.46, add(f(-.01, -4), n(-26, -10), jaw(20), tl(7))), (.54, add(f(-.02, -1), n(-16, -4), jaw(5), tl(4))),
                       (.62, add(f(0, -4), n(-27, -10), jaw(18), tl(8))), (.82, add(f(0, -4), n(-28, -10), jaw(20), tl(8))), (1, f())])
            on = lambda t: .26 < t < .46 or .62 < t < .82                                                                                   # noqa: E731
            self.put("call", 2.4, lambda t: add(k(t), jaw(2.4 * S(12 * t)) if on(t) else n(), tl(0, w, t)), 50, False)
            # crest from the side: bill to the breast, the paddle stands straight up, slow turns to both flanks
            self.put("display", 3.4, lambda t: add(f(-.02, -3), n(-20 + 4 * S(2 * t), 30 + 5 * S(2 * t), 26 * S(t), 30 * S(t), 7 * S(t)), jaw(3 + 3 * S(2 * t)), tl(8, 16, t)), 40)
    return Tsinta(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: a Malayan tapir (black with a pale saddle); desert: an onager (sand, chocolate line along the back, white belly); tundra: a Tibetan antelope (pale fawn grey, black face and black fronts of the legs)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(26, 25, 28), (38, 36, 40), (52, 49, 53), (66, 62, 66), (84, 79, 82), (112, 106, 107), (140, 133, 132)],
            ("forest", 0): [(52, 47, 46), (68, 62, 60), (84, 77, 74), (100, 92, 88), (118, 110, 104), (146, 137, 130), (168, 159, 151)],
            ("desert", 1): [(98, 66, 42), (136, 94, 58), (170, 124, 78), (192, 147, 97), (209, 169, 121), (232, 212, 180), (244, 234, 214)],
            ("desert", 0): [(112, 90, 68), (142, 118, 91), (168, 143, 113), (186, 163, 132), (202, 182, 153), (224, 210, 188), (237, 228, 212)],
            ("arctic", 1): [(74, 68, 64), (108, 100, 93), (140, 131, 121), (164, 154, 143), (186, 177, 166), (216, 210, 202), (234, 230, 224)],
            ("arctic", 0): [(100, 90, 80), (126, 115, 103), (150, 138, 125), (168, 156, 143), (186, 175, 162), (210, 202, 192), (226, 220, 212)]}
    # crest, eye
    HEADC = {("forest", 1): ((176, 78, 56), (204, 150, 72)), ("forest", 0): ((138, 98, 82), (166, 130, 84)), ("desert", 1): ((86, 124, 128), (196, 146, 66)), ("desert", 0): ((146, 138, 122), (170, 132, 80)),
             ("arctic", 1): ((190, 138, 66), (188, 140, 78)), ("arctic", 0): ((158, 138, 112), (160, 132, 96))}
    # edge of the crest, its foot
    X_ = {("forest", 1): ((226, 178, 120), (70, 48, 46)), ("forest", 0): ((172, 146, 124), (104, 86, 80)), ("desert", 1): ((58, 48, 46), (158, 122, 86)), ("desert", 0): ((112, 98, 84), (166, 146, 120)),
          ("arctic", 1): ((46, 42, 42), (92, 84, 78)), ("arctic", 0): ((120, 108, 96), (146, 133, 119))}
    HORN = (64, 56, 50)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        k = .85 if self.male else .4
        if self.v == "forest": return mix(col, (150, 140, 134), .5 * k) if v < .22 and z < 16 else col                      # grey throat
        if self.v == "desert": return mix(col, self.ramp[6], .8 * k) if z > 15 + (v - .5) * 3 or v < .22 else col           # mealy muzzle
        return mix(col, (40, 37, 38), .9 * k) if z > 9.5 + 1.6 * (vnoise(x, y, z, 3, 2) - .5) and v > .10 else col          # black face

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 6, 1); k = 1 if m else .5
        if self.v == "forest":                                                                       # the saddle: from behind the shoulder to over the hips, ragged edge
            e0, e1 = -9 + 5 * (n - .5) + (v - .5) * 5, 24 + 5 * (n - .5) + (v - .5) * 6
            if s is None and e0 < z < e1 and v > .10: return mix(col, mul((206, 198, 190), .74 + .5 * sum(col) / 420), .92 * k)
            return col
        if self.v == "desert":
            if v > .945 - .02 * (n > .6): return mix(col, (74, 48, 36), .85 * k)                    # line along the back
            if v < .30 + .06 * (n - .5): return mix(col, self.ramp[6], .8 * k)
            if s is None and 25 < z < 30 + 3 * (n - .5) and v > .55: return mix(col, (120, 80, 52), .5 * k)     # shoulder bar
            return col
        if v < .28 + .06 * (n - .5): return mix(col, self.ramp[6], .8)
        return mix(col, (150, 112, 84), .30 * k) if v > .72 + .1 * (n - .5) else col                 # rusty bloom on the back

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "crest", "l_lid", "r_lid"): return TH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r == "frill": return self.overlay(mul(self.ramp[1], .8 if math.floor(z) % 3 == 0 else 1), None if bone[:4] != "neck" else 9, z, .99, x, y, c, face, i, j)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            return self.overlay(T(interp(self.TONE, v - self.LOW[self.v])), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (20 if bone[0] == "b" else 18); v = max(.40, min(.85, y / 50))
            if self.v == "arctic" and nr[2] > .6 and y < 26: return mix(T(2.6, .3), (44, 40, 40), .85 if m else .4)            # black fronts of the legs
            if not out: return T(4.2, .3)
            col = T(interp(self.TONE, v) if hi else 2.6 + .7 * y / 18, .35)
            if self.v == "desert" and not hi: return mix(col, self.ramp[6], .45)
            return self.overlay(col, None, z if bone[0] == "b" else 40, max(v, .42), x, y, c, face, i, j) if hi else col
        if r == "foot": return T(1.6 if self.v == "forest" else 2.4 if self.v == "arctic" else 4.4, .3)
        if r == "hoof": return mul((84, 75, 65), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
