"""InGen Genes, new dinosaur no. 23 - Nigersaurus taqueti. Few sharp blocks.
Identity: the lawn mower among the sauropods: a short neck that slopes DOWN from the shoulders, a small head pointing at the ground and a muzzle wider than the skull, cut off straight like the mouth of a vacuum cleaner.
Small details: one straight row of teeth along the front edge, horny rim round the mouth, long fleshy nostrils, back arched highest over the hips, thin tail ending in a whip, one thumb claw.
Against the Amargasaurus: no spines or sail, head lower, muzzle twice as wide as the snout behind it. Against the Diplodocus: 9 m instead of 26, neck shorter than the trunk is long and a half.
Measured on the skeleton of Sereno et al. 2007 (PLoS ONE 2(11): e1230, fig. 3A): femur 1 m = 20 px here, top of the hips 2.3 m, fore limb 66 % of the hind limb, neck 130 % of the back, 13 neck vertebrae, about 9 m.
Fact: more than 500 teeth in 128 columns, all in the front edge of the jaws, each replaced in weeks; soft plants near the ground. Mass 1.9 to 4 t.
Disputed: head held straight down all day (Sereno et al. 2007, inner ear) or more level like others (Taylor et al. 2009, Marugan-Lobon et al. 2013); here low at rest and raised when alert.
Guess: colours, the coloured swollen nostrils of the male, grazing side by side, the crack of the whip."""
from kit67 import *
from skin import *
import diplo as K67
SP, HIP, SCALE, QUAD, LIKE = "nigersaurus", 35.0, .8, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = 4
FY = [25.6]
SHOW = ("walk", "stalk", "eat", "alert", "attack", "run"); LABEL = dict(stalk="pasta andando", eat="pasta parado", alert="vigia de cabeça erguida", attack="chicotada com a cauda")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 5)], guide="desert",
    parts=dict(skull=4, jaw=5, tooth=12, spine=5, ribcage=3, pelvis=3, tail=3, forelimb=3, hindlimb=3, egg=1),
    java=["size(9.3, 2.3, 1.4, 0.80, 0.6)", "body(2500, 6.2, 10)", "egg(EggSize.MEDIUM, 12500, 0xB4663A, 0xEAD9B4)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.FLEE)", "strike(10, 28)", "famousFor(SourceType.TOOTH)", "mows(3.7)"],
    pt=("Nigersauro", "Cretáceo Inf. · Herbívoro", "Boca larga com mais de 500 dentes. A manada pasta lado a lado como cortador de grama e deixa flores.\n\nDNA: Deserto. O dente fóssil é 3x mais provável de ser dele."),
    en=("Nigersaurus", "Early Cretaceous · Herbivore", "A wide mouth with over 500 teeth. The herd grazes side by side like lawn mowers and leaves flowers.\n\nDNA: Desert. Fossil teeth are 3x more likely to be his."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.35, .60, .70, .14, .010, .9, 2.2, 14, WALK), run=(.62, .80, .56, .19, .018, 1.3, 1.6, 20, WALK), t=1.45, w=9, fight="whip")
# z, y, up, down, half width
ST = dict(t6=(-93, 25.4, 1.3, 1.3, 1.2), t5=(-76, 27.4, 2.2, 2.3, 2.0), t4=(-58, 30.6, 3.4, 3.5, 2.9), t3=(-40, 34, 5.0, 5.2, 4.2), t2=(-23, 36.4, 6.8, 7.2, 5.6), t1=(-8, 35.8, 10.0, 12.2, 8.2),
          h1=(5, 35, 11.6, 14.6, 9.8), b1=(17, 33.6, 12.2, 15.4, 10.2), b2=(28, 32, 11.4, 13.4, 9.0), b3=(36, 31.4, 8.0, 8.6, 6.6))
NK = dict(n0=(33, 31.6, 8.4, 9.0, 6.4), n1=(45, 27.2, 5.5, 5.6, 4.6), n2=(54, 21.8, 4.5, 4.6, 3.8), n3=(62.5, 17.2, 3.5, 3.6, 3.2), n4=(70.5, 14.9, 2.9, 3.0, 2.8))
PIV = dict(body=(0, 35), tail_1=(-8, 36.4), tail_2=(-23, 36.6), tail_3=(-40, 34), tail_4=(-58, 30.6), tail_5=(-76, 27.4), tail_6=(-93, 25.4), neck_1=(34, 32), neck_2=(45, 27.2), neck_3=(54, 21.8), neck_4=(62.5, 17.2), head=(70.6, 15.2))
PITCH = 62


def build(hip=HIP):
    m = D.Model(SP, 4.0, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.60 if side else .9, wb=.62 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1)])
    for i in range(4): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 2, o=(0 if not i else 1.4, 1), ob=5 if not i else 2, ot=2 if not i else 1.6, diag=1 if i < 2 else 0))
    bone("head", "neck_4", [
        box("skull", (7, 6, 6), (0, .5, 1.4), (0, 0, 0), "skull"), box("occiput", (5, 5, 3), (0, .2, -2.0), (0, 0, 0), "skull"), box("cheek", (6, 3, 5), (0, -3.2, .8), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 3), (3.4, 2.7, 1.9), (4, 0, 0), "brow"),
        box("forehead", (4, 3, 7), (0, 1.3, 6.2), (15, 0, 0), "nose"), box("snout", (5, 4, 5), (0, -.7, 6.0), (4, 0, 0), "snout"),
        *pair("pm_nare", (2, 2, 4), (1.5, 2.2, 6.2), (15, 0, -8), "nare"),
        box("flare", (8, 4, 2), (0, -1.1, 8.7), (4, 0, 0), "flare"), box("muzzle", (11, 4, 2), (0, -1.5, 10.5), (4, 0, 0), "muzzle"),
        box("pegs", (10, 2, 1), (0, -2.3, 11.8), (4, 0, 0), "peg", -.05)], (PITCH, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.65 * k, .9, 1.9), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.8, 1.8), (0, 0, 0), [box("jaw", (5, 2, 7), (0, -1.0, 3.2), (3, 0, 0), "jaw"), box("jawfront", (10, 2, 3), (0, -1.5, 7.9), (3, 0, 0), "jawfront"), box("jawpegs", (9, 1, 1), (0, -1.3, 9.8), (3, 0, 0), "peg", -.05), box("tongue", (3, 1, 5), (0, .1, 4.4), (3, 0, 0), "tongue")])
    for i in range(1, 6): bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", seg(f"tail_{i}", f"tail{i}", f"t{i + 1}", f"t{i}", "tail", i < 3, o=(0, 3 if i < 4 else 2)))
    bone("tail_6", "tail_5", [box("whip1", (2, 2, 10), (0, -.3, -4), (-4, 0, 0), "whip", -.1), box("whip2", (1, 1, 11), (0, -.6, -13.6), (2, 0, 0), "whip")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 7.0, FY[0], 31), (9, 0, 0), [box(f"{p}_sh", (7, 15, 9), (k * .2, -3.8, 0), (0, 0, k * -3), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.8, 0), (-15, 0, 0), [box(f"{p}_fore", (6, 12, 6), (0, -4.8, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.8, 0), (6, 0, 0), [box(f"{p}_hand", (7, 5, 7), (0, -2.2, .2), (0, 0, 0), "foot"), box(f"{p}_thumb", (2, 2, 3), (-k * 3.3, -3.4, 3.3), (12, k * 18, 0), "hoof"),
        *[box(f"{p}_nail{i}", (2, 2, 2), (x, -3.8, 3.2), (0, 0, 0), "hoof") for i, x in enumerate((-1.9, 1.9))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.0, hip - 3, -1), (-9, 0, 0), [box(f"{p}_th", (8, 16, 13), (k * .5, -2.6, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (7, 8, 10), (k * .1, -11.6, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -15.0, 0), (15, 0, 0), [box(f"{p}_shank", (7, 13, 8), (0, -5.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.8, 0), (-6, 0, 0), [box(f"{p}_sole", (8, 5, 9), (0, -2.6, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 2, L), (x * k, -4.2, 5.2), (8, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-2.7, 6, 4), (.0, -4, 4), (2.7, -14, 3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """it grazes while it walks: the head hangs at the ground and swings from side to side ("stalk" is this mowing walk); it looks up when alert"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    up = lambda x: max(0.0, x)

    class Niger(H.Maker):
        def reach(self, stance, slope, gap=.4, jaws=0):
            """the head already points down: straight to the ground when it feeds, flat on the floor when it sleeps"""
            return super().reach(stance, -56 if slope == 0 else slope * .36, gap, jaws)

        def put(self, name, length, pose, n=16, loop=True):
            if name == "stalk":
                dn, walk = self.reach(self.stand(-.02), 52, gap=.8), pose
                pose = lambda t: add(walk(t), dn, self.neck(0, 0, 52 * S(t), 10 * S(t), -6 * S(t)), jaw(9 * up(S(5 * t))))
            super().put(name, length, pose, n, loop)

        def calm(self):
            super().calm(); f, n, tl, w, t0 = self.stand, self.neck, self.tail, self.c["w"], self.c["t"]
            look = keyed([(0, n(-58, 22)), (.12, n(-58, 22)), (.24, n(-60, 22, 24, 18)), (.42, n(-60, 22, 24, 18)), (.58, n(-60, 22, -26, -16)), (.76, n(-60, 22, -26, -16)), (.9, n(-58, 22)), (1, n(-58, 22))])
            self.put("alert", 4.2 * t0, lambda t: add(f(0, -1.5), look(t), tl(8, w * .5, 2 * t)), 32)
            self.put("display", 1.9 * t0, lambda t: add(f(-.01, -3), n(-46, 18, 16 * S(t), 10 * S(t)), jaw(8), tl(12, 64, t, .14)), 24)
            ck = keyed([(0, f()), (.2, add(f(-.02, 1), n(-10, 4))), (.4, add(f(0, -2), n(-52, -4), jaw(20))), (.74, add(f(0, -2), n(-52, -4), jaw(18))), (1, f())])
            self.put("call", 2.0 * t0, lambda t: add(ck(t), jaw(2.5 * S(9 * t) if .42 < t < .72 else 0), tl(0, w, t)), 30, False)
    return Niger(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(K67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(44, 40, 30), (66, 62, 42), (92, 90, 56), (120, 116, 74), (148, 142, 96), (196, 188, 142), (222, 214, 176)],
            ("forest", 0): [(66, 60, 48), (86, 80, 63), (106, 99, 79), (125, 117, 95), (145, 137, 113), (178, 170, 144), (202, 194, 168)],
            ("desert", 1): [(104, 48, 30), (146, 72, 42), (182, 100, 58), (206, 136, 86), (224, 172, 122), (240, 214, 174), (247, 231, 202)],
            ("desert", 0): [(128, 92, 70), (152, 114, 88), (176, 138, 110), (194, 160, 132), (208, 180, 152), (225, 204, 180), (236, 220, 200)],
            ("arctic", 1): [(46, 50, 60), (66, 72, 84), (90, 98, 112), (116, 124, 136), (146, 154, 163), (200, 205, 208), (226, 230, 231)],
            ("arctic", 0): [(84, 82, 82), (104, 102, 102), (125, 123, 122), (145, 143, 141), (166, 164, 161), (196, 194, 190), (216, 214, 210)]}
    HEADC = {("forest", 1): ((70, 62, 40), (226, 170, 62)), ("forest", 0): ((92, 84, 64), (178, 136, 70)), ("desert", 1): ((120, 62, 40), (232, 178, 70)), ("desert", 0): ((146, 112, 88), (178, 134, 76)),
             ("arctic", 1): ((62, 66, 78), (226, 178, 84)), ("arctic", 0): ((110, 108, 108), (166, 142, 98))}
    # nostrils of the grown male, only a flush in the female; second colour: pale lines
    NARE = {("forest", 1): (204, 104, 52), ("forest", 0): (142, 116, 88), ("desert", 1): (70, 124, 146), ("desert", 0): (176, 146, 126), ("arctic", 1): (166, 82, 92), ("arctic", 0): (148, 136, 134)}
    LINE = {"forest": (224, 212, 162), "desert": (246, 230, 200), "arctic": (222, 226, 226)}
    HORN = (74, 64, 56)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.NARE[(self.v, int(self.male))]

    def marks(self, s, v, x, y, z):
        """forest: two pale stripes from the neck to the tail; desert: rust bars in pairs, open below; tundra: dark back that breaks up into blots (positive = darker)"""
        n = vnoise(x, y, z, 7, 1); k = 1.0 if self.male else .55
        if self.v == "forest":
            w = v + .05 * (n - .5); gap = vnoise(s, 0, 0, 5, 3) > .84
            if not gap and (abs(w - .74) < .035 or abs(w - .55) < .03): return -2.6 * k
            return .6 * k if w > .80 else .5 * k if w > .58 else 0
        if self.v == "desert":
            if v < .38: return 0
            q = (s + 4 * (n - .5) + 5 * (1 - v)) % 19; return 1.8 * k if q < 1.2 + 2.6 * v or 7 < q < 7.6 + 2.6 * v else -.3
        b = vnoise(x, y, z, 6, 5); return (1.7 if v > .80 + .16 * (n - .5) or v > .42 and b > .62 else -.4) * k

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key; sf = face in ("east", "west"); (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "torso" or r == "tail" and bone in ("tail_1", "tail_2"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if r == "torso" and z > 32 and abs(x) > 4 and v < .5: return T(3, .3)
            if v < .42 and nr[1] > .6: v = .42
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(z, v, x, y, z))
        if r == "whip": return T(1.6, .3)
        if r == "leg":
            hi = y - 23
            if hi > 0 and nr[0] * side > -.5: w = max(.40, min(.8, y / 46)); return self.tone(round(interp(self.TONE, w) - (.4 if self.v == "forest" and w > .7 else 0 if self.v == "forest" else self.marks(z, max(.44, w), x, y, z) * .8)), c, face, i, j, x, y, z, .5)
            fold = y % 5 < 1.1 and 8 < y < 16 and vnoise(x, y, z, 4, 3) > .42
            return self.tone(3.1 - .9 * max(0, 1 - y / 14) - (1.0 if fold else 0) + (.8 if nr[0] * side < -.5 else 0), c, face, i, j, x, y, z, .5)
        if r == "nare":                                                                            # swollen nostril with a dark slit
            return mul(self.X, .5) if sf and j == 0 and 1 <= a <= 2 else mul(mix(self.ramp[2], self.X, .6), 1.08 if face == "top" else .92)
        if r == "nose":
            if sf and j == 1 and 2 <= a <= 3: return mul(self.ramp[0], .55)
            return mix(self.ramp[2], self.X, .3 if self.male else .35) if face == "top" and nz > .2 else T(2.4, .3)
        if r == "snout": return MOUTH if face == "bottom" else T(2.6, .3)
        if r == "flare": return MOUTH if face == "bottom" else T(2.8 if j < 2 else 3.4, .3)
        if r == "muzzle":                                                                          # horny rim along the straight front edge
            if face == "bottom": return GUM
            if face == "front" or sf and a == rw - 1 or face == "top" and False: return mul(self.HORN, (1.25, 1.1, .95, .8)[min(j, 3)])
            return mix(self.ramp[3], self.HORN, .45)
        if r == "peg": return (232, 222, 194) if i % 2 == 0 else (150, 128, 102)
        if r == "jawfront":
            if face == "top": return GUM if (i + j) % 3 else (226, 214, 186)
            return mul(self.HORN, 1.05 if j == 0 else .85) if face == "front" else T(4.6, .1)
        if r == "skull" and face == "top": return T(1.6 if 2 <= i < rw - 2 else 2.4, .9)                    # darker crown
        if key == "skull" and sf:
            E = {(2, 2): (16, 11, 10), (3, 2): self.eye, (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .8)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 4 and 1 <= j <= 4 and not (a in (1, 4) and j in (1, 4)): return self.ramp[1]                                   # skin round the eye: just a shade darker than the head
            return T(2 if j < 2 else 2.8 if j < 5 else 3.6, .2)
        return super().texel(bone, c, face, i, j, rw, rh)
