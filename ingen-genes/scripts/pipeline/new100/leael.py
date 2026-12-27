"""InGen Genes, new dinosaur no. 86 - Leaellynasaura. Few sharp blocks; head sculpted on its own (leael_head.py).
Trunk, neck and arms measured on the Hypsilophodon of S. Hartman (skeletaldrawing.com), only to take measurements; legs from the bones of the animal itself: thigh bone 12.8 cm, shin bone 21.2 cm (NMV P186047);
tail about three times as long as the rest (Herne 2009). 1 model pixel = 1 cm.
Identity: a small slim runner with a very big eye and a thin tail that never ends, longer than in nearly all relatives; short high head, long shins, four toes.
Against the Dryosaurus: two thirds of its length, most of it tail, coat of filaments, tail that bends instead of a stiff one; against the Heterodontosaurus: no tusks, short arms.
Fact: about 2 m with the tail; Dinosaur Cove, Victoria, about 118 to 110 million years ago, when Australia lay inside the Antarctic Circle: weeks without sun, yearly mean between -6 and 10 degrees. No bony tendons in the tail, so it was supple.
Open: whether the long-tailed skeletons are the same species as the skull with the big eyes (Herne 2013), and whether big eyes only belong to young animals. That small relatives dug burrows is known from Victoria (Martin 2009).
Guess: the coat of filaments, known from the Siberian Kulindadromeus, with scales left on the tail, hands and shins as in that animal; that it wrapped the tail round itself, its young or a friend against the cold;
the tufts of the male; the colours (after three animals of the same kinds of country: sugar glider, greater bilby, stoat in winter)."""
from kit67 import *
from skin import *
import raptor as R67, leael_head as HH
from fold import fold
SP, HIP, SCALE = "leaellynasaura", 37.5, .16
SHUT = (0, 0, 0); SHUTX = .62; PITCH = 12
LENS, LIFT = 42, 1.0
CAMS = dict(coil=dict(cam=[5.2, -10.5, 7.5], target=[2.3, -.4, .6], lens=48))  # from above, or the ring cannot be seen
SHOW = ("walk", "run", "coil"); LABEL = dict(walk="anda", run="corre", coil="enrola a cauda para esquentar", attack="coice")
INFO = dict(clade="ORNITHISCHIAN", regions=["tundra"], drops=[("minecraft:bone", 0, 1), ("minecraft:leather", 0, 1), ("minecraft:beef", 0, 1)], guide="arctic",
    parts=dict(skull=5, jaw=4, tooth=4, claw=2, spine=6, ribcage=3, pelvis=4, hindlimb=7, forelimb=3, tail=8, egg=2),
    java=["size(1.95, 0.62, 0.40, 0.90, 0.35)", "body(9, 11.5, 4)", "egg(EggSize.SMALL, 6000, 0xB9C2C4, 0x4C5660)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 45, 55, Defense.FLEE)", "strike(6, 20)", "famousFor(SourceType.BONE)", "coils(0.40)", "noses(2.1)"],
    pt=("Leaellynasaura", "Cretáceo Inf. · Herbívoro", "Agache ao lado dela no frio ou à noite: ela enrola a cauda em você, aquece, cura e espanta a insônia.\n\nDNA: Tundra. O osso fóssil é 3x mais provável de ser dela."),
    en=("Leaellynasaura", "Early Cretaceous · Herbivore", "Crouch beside it in the cold or at night: it wraps its tail round you, warms and heals you. No phantoms.\n\nDNA: Tundra. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.62, .84, .62, .17, .05, .026, 0, 3, 33), run=(.32, 1.18, .27, .34, .10, .050, 6, 1.4, 50), stalk=(.9, .78, .70, .18, .16, .006, 5, 1.5, 24),
             t=.75, tail=(.8, .5, .4, .4, .45, .5, .5, .5), wave=6, strike="kick")
# z, y, up, down, half width
ST = dict(t10=(-147, 37.6, .5, .5, .5), t9=(-132, 36.6, .8, .8, .7), t8=(-117, 35.6, 1.1, 1.1, .9), t7=(-101, 34.8, 1.4, 1.4, 1.1), t6=(-85, 34.3, 1.7, 1.8, 1.4), t5=(-69, 34.1, 2.1, 2.2, 1.7), t4=(-53, 34.2, 2.6, 2.8, 2.1), t3=(-37, 34.7, 3.3, 3.5, 2.6), t2=(-22, 35.4, 4.3, 4.7, 3.3),
          t1=(-8, 36.0, 6.0, 7.0, 4.3), h1=(2, 35.4, 7.6, 8.6, 5.0), b1=(11, 34.8, 7.9, 8.6, 5.3), b2=(20, 34.9, 7.1, 7.4, 4.8), b3=(27, 35.6, 5.4, 5.8, 3.6))
NK = dict(n0=(25.6, 35.8, 5.6, 5.8, 3.7), n1=(32.4, 37.6, 3.9, 4.2, 2.9), n2=(37.8, 41.4, 3.3, 3.4, 2.5), n3=(41.6, 46.4, 3.1, 3.1, 2.3))
PIV = dict(body=(0, 37.5), **{f"tail_{i}": ST[f"t{i}"][:2] for i in range(1, 9)}, neck_1=(26, 37.2), neck_2=(32.4, 38.2), neck_3=(37.8, 41.6), head=(42.4, 47.3))


def build(hip=HIP):
    m = D.Model(SP, 1.0, shadow=.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1), diag=1), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0), diag=1),
        *pair("shoulder", (1, 7, 4), (4.2, -3.6, 22.2), (-26, 8, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", [*seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .8)), box("nape0", (1, 1, 5), (0, 3.9, -.6), (-36, 0, 0), "tuft"), box("nape1", (1, 1, 5), (0, 6.4, 2.0), (-30, 0, 0), "tuft", .02)])
    HH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2.2), ot=1, diag=1))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1), wb=.85))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1), wb=.9))
    bone("tail_4", "tail_3", seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.95))
    for i in (5, 6, 7): bone(f"tail_{i}", f"tail_{i - 1}", rod(f"tail_{i}", f"tail{i}", f"t{i + 1}", f"t{i}"))
    bone("tail_8", "tail_7", [*rod("tail_8", "tail8", "t9", "t8"), *rod("tail_8", "tail9", "t10", "t9")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(bone, key, a, b):
    """thin part of the tail: one box per stretch"""
    pz, py = PIV[bone]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1.4), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def arm(m, s, k):
    """short and slim, five fingers, the outer two tiny"""
    m.add(f"{s}_arm", "body", (k * 4.2, -6.4, 24.2), (32, 0, k * 4), [box(f"{s}_upper", (2, 9, 3), (k * .1, -3.4, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -7.4, 0), (-62, 0, 0), [box(f"{s}_lower", (2, 7, 2), (0, -2.8, 0), (0, 0, 0), "arm", .02)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.2, 0), (24, 0, 0), [
        box(f"{s}_palm", (1, 2, 3), (0, -.7, 0), (0, 0, 0), "arm", .15),
        *[c for i, (z, a, L) in enumerate(((1.4, -24, 1), (.5, -7, 2), (-.5, 5, 2))) for c in (
            box(f"{s}_f{i}", (1, L, 1), (0, -1.5 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.1 - .01 * i),
            box(f"{s}_c{i}", (1, 1, 1), (0, -1.8 - L * math.cos(math.radians(a)), z - (L + .3) * math.sin(math.radians(a))), (a + 10, 0, 0), "claw", -.18))],
        box(f"{s}_f3", (1, 1, 1), (0, -1.8, -1.5), (24, 0, 0), "arm", -.2)])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 3.3, hip, 0), (-40, 0, 0), [
        box(f"{s}_th1", (4, 11, 10), (k * .6, -4.2, -.6), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 7, 7), (k * .7, -9.8, 0), (-3, 0, 0), "thigh", .1)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.0, 0), (70, 0, 0), [box(f"{s}_calf", (3, 11, 5), (k * .3, -4.0, -.9), (4, 0, 0), "thigh", .06), box(f"{s}_shank", (2, 13, 2), (k * .1, -14.2, -.1), (0, 0, 0), "shin", .1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -20.2, 0), (-46, 0, 0), [box(f"{s}_meta", (2, 11, 2), (0, -4.6, 0), (0, 0, 0), "foot", .05), box(f"{s}_hal", (1, 3, 1), (-k * .5, -7.6, -1.5), (24, 0, 0), "foot", -.05)])
    t = [box(f"{s}_pad", (3, 2, 3), (0, -.9, .1), (0, 0, 0), "foot", -.05)]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 1.1, 18, 4), ("4", k * 1.1, -18, 4)):                  # three long toes that carry it, the first one short and off the ground
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -1.35, 0), (0, ya, 0), "foot", {"3": .2, "2": .08, "4": .05}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .8) + (0, -1.45, 0), (6, ya, 0), "claw", -.1)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -9.6, 0), (16, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light and nervous: quick steps, the head still, waves that run down the long tail"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed, root
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Leael(GL.Light):
        def tail(self, x=0, y=0, t=None, lag=.10):
            return super().tail(x, y, t, lag)

        def sit(self, down=.0):
            """on the soles, belly on the ground"""
            r = self.H - self.belly + .5 - self.H; z = lambda leg: leg.l3 + leg.l2 * .25                                          # noqa: E731
            return add(root(r + down), self.L.solve(z(self.L), self.L.y0, -82, 0, r), self.R.solve(z(self.R), self.R.y0, -82, 0, r))

        def lay(self, base, ys, room=.6):
            """the tail lies on the ground, turned sideways by ys: every bone is aimed at the height where the next one has to start"""
            def R(yaw, pitch):
                a, b = math.radians(-yaw), math.radians(pitch)
                return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
            tilt = base["body"][0]; T = [ST[f"t{i}"] for i in range(1, 11)]; e = {}
            at = self.H + base["root"][1] + T[0][1] - HIP - T[0][0] * math.sin(math.radians(tilt)); was, turn = R(0, tilt), 0
            for i in range(8):
                (z0, y0, *_), (z1, y1, _, dn, _) = T[i], T[i + 1]; L = math.hypot(z1 - z0, y1 - y0); turn += ys[i]
                fall = max(-26, min(26, math.degrees(math.asin(max(-1, min(1, (dn + room - at) / L))))))
                now = R(turn, fall - math.degrees(math.atan2(y1 - y0, z0 - z1))); e[f"tail_{i + 1}"] = [round(v, 2) for v in euler(was.T @ now)]
                at += L * math.sin(math.radians(fall)); was = now
            return e

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(t)), {"neck_1": [-.8 * S(t), 0, 0]})                                               # noqa: E731
            # idle: looks about in jerks, rises to look far with the neck stretched, scratches its cheek; a wave runs down the tail
            look = keyed([(0, n()), (.05, n(-8, 6, 14, 26)), (.16, n(-8, 6, 14, 26)), (.18, n(-8, 6, -14, -28)), (.30, n(-8, 6, -14, -28)), (.33, n()), (.40, n(30, 26, -10, -20, 16)), (.54, n(30, 26, -10, -20, 16)), (.59, n()), (.70, n(-14, 12, 0, 4)), (.80, n(-14, 12, 6, 14)), (.90, n(-14, 12, -4, -10)), (1, n())])

            def idle(t):
                rub = wave(t, .38, .57); q = S(24 * t); up = wave(t, .64, .96)
                return add(s(-.015 + .010 * S(2 * t)), breathe(4 * t), body(-7 * up), look(t), arms(28 * rub + 8 * rub * q, -4 * rub, -34 * rub, 6 * rub, l=0, r=1), tail(1.5 * up, w * 1.2, 2 * t), jaw(5 * max(0, S(14 * t)) if .72 < t < .92 else 0))
            self.put("idle", 8.0, idle, 200)
            f = keyed([(0, s(0)), (.14, add(s(-.03), n(8, 4), body(3))), (.26, add(s(0), n(-12, -8), body(-6))), (.84, add(s(0), n(-12, -8), body(-6))), (1, s(0))])
            self.put("call", 1.1, lambda t: add(f(t), jaw(20 * max(0, S(7.5 * t)) * wave(t, .20, .88)), n(-4 * S(7.5 * t) * wave(t, .20, .88)), tail(3, 9, 2 * t)), 40, False)       # quick high peeps
            self.put("display", 1.4, lambda t: add(s(.0, (.05 * S(t), -.05 * S(t))), body(-8, 4 * S(t)), n(-6 + 4 * S(2 * t), 8, 5 * S(t), 9 * S(t)), jaw(16 + 5 * S(3 * t)), arms(16, 20, 10), tail(5, 22, t)), 48)      # the tail swung in wide waves
            # curled up. side = 1: to its left. The tail closes the ring round its own body (sleep) or, wider, round somebody beside it (coil)
            sit = add(self.sit(), body(2))
            ring = lambda a, first=1.0, room=.6: self.lay(sit, [a * first] + [a] * 7, room)                  # noqa: E731
            own = add(ring(37, .9), {"neck_1": [26, -44, 0], "neck_2": [22, -46, 0], "neck_3": [6, -30, 0], "head": [-26, -16, 6]})
            self.put("sleep", 4.4, lambda t: add(sit, body(.6 * S(t)), own, {"neck_1": [-.6 * S(t), 0, 0], "tail_8": [0, 5 * wave(t, .55, .7), 0]}, arms(-14)), 24)
            hug = add(ring(25, 1, 1.8), {"neck_1": [4, -24, 0], "neck_2": [6, -26, 0], "neck_3": [4, -20, 0]})
            peek = keyed([(0, n(2, 8, 0, -10)), (.30, n(2, 8, 0, -10)), (.36, n(-10, 10, 0, 34)), (.52, n(-10, 10, 0, 34)), (.58, n(8, 12, -4, -22, 8)), (.90, n(8, 12, -4, -22, 8)), (1, n(2, 8, 0, -10))])
            self.put("coil", 6.0, lambda t: add(sit, breathe(3 * t), hug, peek(t), {f"tail_{i}": [0, 2.2 * S(2 * t - .07 * i), 0] for i in range(2, 8)}, {"tail_8": [0, 16 * (wave(t, .62, .70) + wave(t, .74, .82)), 0]}, arms(-10)), 96)
            half = ring(12)
            self.put("rest", 5.0, lambda t: add(sit, breathe(2 * t), half, {"tail_1": [0, 1.5 * S(t), 0]}, n(0, 2, 14 * S(t), 20 * S(t)), arms(-8)), 40)
    return Leael(sp)


def post(mk): fold(mk, ("rest", "sleep", "coil"))


class Coat(R67.Coat):
    HIPV = .80; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    TONE = [(0, 6), (.16, 5.8), (.26, 5.0), (.38, 3.9), (.54, 3.1), (.74, 2.5), (.88, 1.8), (1, 1.3)]
    LOW = {"forest": .02, "desert": .04, "arctic": .02}
    # forest: sugar glider (blue grey, black stripe down the back, cream belly, black end of the tail); desert: greater bilby (silky blue grey over fawn and white, tail first black, then white); tundra: stoat in winter (white, black end of the tail; female still half brown)
    RAMP = {("forest", 1): [(52, 54, 60), (76, 80, 88), (100, 105, 114), (126, 131, 139), (152, 156, 161), (212, 200, 174), (238, 226, 198)],
            ("forest", 0): [(64, 59, 55), (87, 81, 75), (109, 102, 95), (131, 123, 115), (153, 145, 136), (198, 187, 168), (222, 212, 193)],
            ("desert", 1): [(84, 84, 98), (108, 107, 121), (134, 131, 142), (168, 154, 152), (204, 174, 152), (238, 226, 212), (249, 243, 234)],
            ("desert", 0): [(112, 98, 88), (134, 118, 106), (156, 138, 123), (177, 157, 139), (197, 176, 155), (226, 212, 195), (238, 228, 214)],
            ("arctic", 1): [(178, 186, 196), (200, 207, 214), (218, 223, 227), (230, 233, 235), (238, 240, 240), (246, 246, 243), (252, 251, 247)],
            ("arctic", 0): [(112, 92, 78), (138, 116, 99), (164, 143, 125), (190, 172, 155), (210, 197, 183), (230, 224, 214), (242, 239, 232)]}
    # eye, leg, dark mark, pale mark, throat of the male
    X = {("forest", 1): ((214, 150, 52), (118, 108, 104), (28, 28, 32), (240, 228, 200), (250, 214, 132)), ("forest", 0): ((176, 126, 60), (116, 104, 96), (58, 51, 47), (218, 208, 188), (214, 198, 170)),
         ("desert", 1): ((156, 84, 40), (214, 168, 150), (38, 35, 42), (252, 249, 243), (244, 194, 178)), ("desert", 0): ((138, 88, 52), (194, 160, 142), (88, 76, 70), (238, 230, 218), (226, 208, 192)),
         ("arctic", 1): ((60, 138, 176), (132, 138, 148), (26, 27, 32), (252, 251, 247), (250, 238, 196)), ("arctic", 0): ((112, 134, 142), (130, 122, 116), (66, 55, 50), (240, 236, 228), (236, 228, 208))}
    HEADC = {k: (v[2], v[0]) for k, v in X.items()}; EXTRA = {k: (v[2], v[3], v[1]) for k, v in X.items()}
    # crown, pale parts, snout, shade round the eye
    FACE = {("forest", 1): ((110, 115, 124), (240, 228, 200), (150, 150, 152), (30, 30, 34)), ("forest", 0): ((114, 107, 100), (218, 208, 188), (140, 132, 124), (64, 57, 52)),
            ("desert", 1): ((128, 126, 138), (250, 246, 238), (232, 176, 160), (92, 86, 96)), ("desert", 0): ((150, 133, 119), (236, 226, 212), (206, 170, 150), (116, 100, 90)),
            ("arctic", 1): ((226, 230, 233), (252, 251, 247), (204, 208, 212), (96, 104, 116)), ("arctic", 0): ((150, 128, 110), (236, 230, 220), (176, 156, 140), (92, 76, 66))}
    BEAK = {"forest": (70, 64, 62), "desert": (112, 96, 96), "arctic": (62, 64, 72)}

    def marks(self, s, v, x, y, z): return 0

    def fur(self, i, j, key, upright):
        """hair-like filaments: short strokes that run down the sides and back along the body"""
        a, b = (i, j) if upright else (j, i); h = rnd(a, (b + 2 * (a % 2)) // 3, sum(map(ord, key)))
        return .90 if h < .26 else 1.06 if h > .80 else 1.0

    def over(self, bone, s, v, x, y, z, f):
        m = int(self.male); _, _, dark, pale, throat = self.X[(self.v, m)]; n = vnoise(x, y, z, 5, 1) - .5
        if bone.startswith("tail"):                                                                 # scales in rings, coloured end
            q = -8 - s; g = f * (.93 if math.floor(q) % 3 == 0 else 1.0)
            if self.v == "forest":
                if q > 92 + 5 * n: return mul(dark, g * 1.05)
                if v > .80: return mul(mix(dark, self.ramp[1], min(1, .15 + (0 if m else .4))), g)
            elif self.v == "desert":
                if q > 78 + 4 * n: return mul(pale, g)
                if q > 22 + 8 * n + 10 * (v < .35): return mul(dark, g * 1.05)
            elif q > 98 + 5 * n: return mul(dark, g * 1.05)
            return mul(self.ramp[max(0, min(6, round(interp(self.TONE, v) + .5 * (vnoise(x, y, z, 6, 9) - .5))))], g)
        if self.v == "forest" and s < 60 and v > .90 - .05 * n - (.03 if m else 0): return mul(dark if m else mix(dark, self.ramp[1], .4), f)      # stripe down the back
        if bone.startswith("neck") and v < .32 + .2 * n: return mul(throat if m and s > 32 else pale, f)
        if self.v == "forest" and bone == "body" and abs(v - .40 - .012 * (z - 12) - .05 * n) < .05 and m and z > -4: return mul(mix(dark, self.ramp[1], .45), f)      # dark edge above the cream belly, as on the glider's fold of skin
        return None

    def face(self, x, y, z, f, r, face, sf, cap, pale, snout, shade):
        m = int(self.male); d = math.hypot((y - 3.7) * .95, z - 8.9)
        if self.v == "forest":
            if r == "hcrown" or face == "top" and x < 1.4 and z < 15: return mul(shade, f)              # the stripe ends between the eyes
            if sf and 3.0 < d < 4.9 and (y > 3.0 or z < 9): return mul(mix(shade, cap, .0 if m else .3), f)
            if sf and y < 1.2 - .1 * (z - 8): return mul(pale, f)
            return mul(mix(cap, snout, min(1, max(0, (z - 8) / 8))), f)
        if self.v == "desert":
            if sf and d < 4.1: return mul(mix(shade, cap, .2), f)
            if z > 14.6: return mul(snout, f)                                                           # bare pink snout
            if sf and y < 1.6: return mul(pale, f)
            return mul(cap, f)
        if sf and d < 4.0: return mul(mix(shade, cap, .15), f)
        if not m and sf and y < .8: return mul(pale, f)
        if z > 16: return mul(snout, f)
        return mul(cap, f)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return HH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); _, legc, dark, pale, _ = self.X[(self.v, m)]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); out = nr[0] * (1 if x > 0 else -1); f = self.fur(i, j, c.key, face in ("east", "west", "north", "south"))
        if r == "tuft": return mul(mix(self.ramp[1], dark if self.v == "forest" else self.ramp[2], .5 if nz < .4 else .1), f)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.over(bone, s, v, x, y, z, f if r != "tail" else (.95 if rnd(i, j, 7) > .7 else 1.02))
            if p is not None: return p
            return mul(self.ramp[max(0, min(6, round(interp(self.TONE, v) + .8 * (vnoise(x, y, z, 6, 9) - .5) + (BAY[j % 4][i % 4] / 16 - .47) * .35)))], f)
        if r == "thigh":
            t = 3.2 - .9 * min(1, max(0, (y - 24) / 16)) + (1.5 if out < -.5 else 0)
            if "calf" in c.key: t += .5
            return mul(self.ramp[max(0, min(6, round(t + .8 * (vnoise(x, y, z, 6, 9) - .5))))], f)
        if r == "arm": return mul(mix(self.ramp[3], legc, .15 if "upper" in c.key else .8), f * (1 if out > -.4 else .93))
        if r in ("shin", "foot"): return mul(legc, (1.06 if j % 2 else .95) * (.85 if face == "bottom" else 1))
        return super().texel(bone, c, face, i, j, rw, rh)
