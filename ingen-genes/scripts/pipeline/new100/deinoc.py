"""InGen Genes, new dinosaur no. 16 - Deinocheirus mirificus. Few sharp blocks; outline measured on the skeleton drawn by those who described it
(Lee et al. 2014, Nature 515, fig. 1c), used only to take measurements.
Identity: a tall ridge over the hips that falls off steeply behind, arms of 2.4 m, a long flat bill like that of a duck on an upright S-shaped neck.
Small details: bill wider at the tip than in the middle, very deep lower jaw, small eye, three equal fingers with blunt hooks of 20 cm,
short legs with broad blunt toe claws, fan of feathers on the end of the tail (the last vertebrae are fused, as in animals that have one).
Against the Therizinosaurus: ridge, bill, hooks instead of swords, lean belly; against the Gallimimus: giant and slow; against the Suchomimus: no teeth, feathers.
Fact: 11 m, about 6.4 t; Mongolia, 70 million years ago; more than 1400 stomach stones and remains of fish between the ribs.
Guess: colours (after ducks and geese), how much of it was feathered, dredging the bottom of shallow water with hands and bill."""
from kit67 import *
from skin import *
import theri as T1
SP, HIP, SCALE, LIGHT = "deinocheirus", 45.2, .95, True
SHUT = (0, 0, 0); SHUTX = .95; CUTOUT = ("fringe", "fan")
SHOW = ("walk", "run", "dredge", "eat", "attack", "display"); LABEL = dict(dredge="revira o fundo da água", eat="come do chão", attack="garrada", display="mostra a corcova")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 6), ("minecraft:feather", 2, 6), ("minecraft:flint", 1, 3)], guide="forest",
    parts=dict(claw=8, forelimb=8, skull=2, spine=4, ribcage=3, pelvis=3, hindlimb=3, tail=2, skin_feather=1, egg=1),           # for fifty years only the arms were known
    java=["size(11.0, 4.3, 2.2, 0.78, 0.5)", "body(6400, 4.4, 14)", "egg(EggSize.LARGE, 14500, 0x3A4A3C, 0xD8C49A)",
          "life(Diet.OMNIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 35, 25, Defense.STAND)", "strike(8, 26)", "famousFor(SourceType.BONE)", "dredges()", "warns()"],
    pt=("Deinoqueiro", "Cretáceo Sup. · Onívoro", "Braços de 2,4 m e bico de pato. Entra na água rasa, revira o fundo e traz à tona argila, plantas e peixe.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Deinocheirus", "Late Cretaceous · Omnivore", "Arms of 2.4 m and a bill like a duck. It wades in, stirs up the bottom and brings up clay, plants and fish.\n\nDNA: Desert. Fossil bones are 3x more likely to be his."))
DIPS = ("dredge",)                                                              # claws rake through the mud
CYCLE = dict(walk=(1.8, .70, .69, .13, .03, .020, 0, 4, 26), run=(.92, .95, .54, .19, .05, .028, 3, 3, 32), stalk=(2.3, .64, .76, .11, .06, .006, 2, 3, 18),
             t=1.5, tail=(1, .9, .8, .7), wave=4, strike="clamp")
# z, y, up, down, half width; 7.85 px of the drawing = 1 px; the ridge stands on top of it
ST = dict(t6=(-94, 46.6, .6, .6, .6), t5=(-83, 46.6, 1.1, 1.2, 1.0), t4=(-70, 42.6, 2.5, 2.6, 2.0), t3=(-54, 36.0, 3.7, 4.2, 2.9), t2=(-36, 33.4, 5.0, 6.8, 4.2), t1=(-17, 36.4, 8.6, 10.4, 6.2),
          h1=(-2, 40.4, 13.4, 14.6, 8.2), b1=(12, 46.2, 15.6, 17.0, 8.8), b2=(25, 51.2, 12.8, 15.4, 8.2), b3=(37, 53.4, 8.2, 10.4, 6.2))
NK = dict(n0=(35, 53.4, 8.2, 10.6, 6.6), n1=(46, 55.8, 4.9, 5.4, 4.4), n2=(54, 61.8, 3.9, 4.1, 3.5), n3=(56.4, 70, 3.4, 3.6, 3.1), n4=(57.4, 77.6, 3.0, 3.2, 2.8))
PIV = dict(body=(0, 45.2), tail_1=(-17, 37.4), tail_2=(-36, 34), tail_3=(-54, 36.2), tail_4=(-70, 42.4), neck_1=(37, 54), neck_2=(46, 56), neck_3=(54, 61.8), neck_4=(56.4, 70), head=(57.4, 79.0))
TOP = [(-28, 41.0), (-16, 51.4), (-8, 61.0), (-1.5, 70.4), (4, 72.2), (15, 70.2), (27, 66.4), (38.5, 61.8)]


def spine_y(z): return interp([(s[0], s[1] + s[2]) for s in sorted(ST.values())], z)


def ridge(bone, i):
    pz, py = PIV[bone]; (za, ya), (zb, yb) = TOP[i], TOP[i + 1]; L = math.hypot(zb - za, yb - ya); a = math.atan2(yb - ya, zb - za); up = np.array([0, math.cos(a), -math.sin(a)])
    zm = (za + zb) / 2; top = np.array([0, (ya + yb) / 2, zm]); H = max(3, round((top[1] - spine_y(zm)) * math.cos(a) + 3)); rot = (-math.degrees(a), 0, 0); o = np.array([0, py, pz]); r = max(2, round(H * .62))
    return [box(f"ridge{i}", (3, H, L + 1.6), top - up * (H / 2) - o, rot, "ridge", .02 * (i % 3)), box(f"root{i}", (6, r, L + 1.4), top - up * (H - r / 2) - o, rot, "root", .02 * (i % 3))]


def build(hip=HIP):
    m = D.Model(SP, 4.3, shadow=1.8); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.80, wb=.80), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(3, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *[c for i in range(1, 7) for c in ridge("body", i)], *pair("shoulder", (2, 13, 8), (7.4, 3.6, 34.4), (-26, 6, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 1.4)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.4, 1)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1.2, 0), ob=1))
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)) + ridge("tail_1", 0))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98),
        box("fan0", (5, 1, 16), (0, 4.6, -22), (-2, 0, 0), "fan"), *pair("fan1", (5, 1, 15), (3.2, 4.2, -20.5), (-2, 15, 0), "fan"), *pair("fan2", (4, 1, 12), (5.4, 3.8, -17.4), (-2, 32, 0), "fan")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -.6; 21 px long"""
    m.add("head", "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), (7, 0, 0), [
        box("skull", (5, 5, 6), (0, 1.9, 1.8), (0, 0, 0), "skull"), box("occiput", (4, 5, 3), (0, 1.0, -1.7), (-24, 0, 0), "skull"),
        *pair("brow", (1, 1, 4), (2.2, 4.1, 3.0), (4, 0, -4), "brow"),
        box("lacrimal", (4, 4, 5), (0, 1.2, 6.6), (7, 0, 0), "snout"), box("snout", (3, 3, 6), (0, .6, 11.6), (4, 0, 0), "snout"), box("bill", (5, 2, 5), (0, .2, 16.6), (4, 0, 0), "bill"), box("billtip", (4, 2, 1), (0, -.4, 19.4), (14, 0, 0), "bill")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.65 * k, 2.7, 3.2), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -.6, .6), (0, 0, 0), [
        box("jaw", (4, 4, 9), (0, -1.9, 5.2), (-4, 0, 0), "jaw"), box("jawmid", (3, 3, 5), (0, -1.5, 11.8), (-5, 0, 0), "jaw"), box("jawbill", (4, 1, 5), (0, -.7, 16.6), (-2, 0, 0), "bill"),
        box("tongue", (2, 1, 10), (0, .2, 8.6), (0, 0, 0), "tongue")])


def arm(m, s, k):
    """three fingers of one length; hooks are thick and blunt"""
    m.add(f"{s}_arm", "body", (k * 8.0, 3.6, 38.5), (16, 0, k * 5), [box(f"{s}_shoulder", (4, 7, 6), (0, -1.6, 0), (0, 0, 0), "arm"), box(f"{s}_upper", (4, 14, 5), (0, -9.0, 0), (0, 0, 0), "arm"),
        box(f"{s}_sleeve", (1, 13, 9), (k * 2.1, -9.6, -3.4), (-18, 0, 0), "fringe")])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -15.6, 0), (-62, 0, 0), [box(f"{s}_lower", (3, 11, 4), (0, -5.0, 0), (0, 0, 0), "arm"), box(f"{s}_sleeve2", (1, 10, 8), (k * 1.7, -4.4, -3.2), (30, 0, 0), "fringe")])
    c = [box(f"{s}_palm", (3, 5, 5), (0, -2.0, 0), (0, 0, 0), "hand")]
    for i, (z, a) in enumerate(((2.0, -14), (0, -2), (-2.0, 9))):
        d = lambda t: np.array([-k * .3 * (i == 0), -4.0 - t * math.cos(math.radians(a)), z - t * math.sin(math.radians(a))])
        c += [box(f"{s}_finger{i}", (2, 5, 2), d(2.0), (a, 0, 0), "hand", -.02 * i), box(f"{s}_claw{i}", (1, 4, 2), d(6.0) + (0, 0, .2), (a - 6, 0, 0), "claw"), box(f"{s}_tip{i}", (1, 2, 1), d(8.4) + (0, 0, -.9), (a + 34, 0, 0), "claw", .02)]
    m.add(f"{s}_hand", f"{s}_forearm", (0, -10.2, 0), (32, 0, 0), c)


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 6.6, hip, 0), (-30, 0, 0), [
        *loft(f"{s}_th1", (-.6, 5.6), (0, -7), (6.6, 7.4, 3.8), (7.8, 8.0, 4.3), "thigh", o=(0, 1), wt=.94, wb=.82, xc=(-k * .8, k * .5), **q),
        *loft(f"{s}_th2", (0, -7), (0, -20.0), (7.8, 8.0, 4.0), (4.0, 4.4, 2.9), "thigh", o=(1, 1), wt=.96, wb=.82, xc=(k * .5, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -19.6, 0), (63, 0, 0), [box(f"{s}_calf", (6, 11, 8), (k * .2, -3.4, -.8), (4, 0, 0), "thigh"), box(f"{s}_shank", (4, 13, 5), (k * .2, -12.6, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -19.0, 0), (-52, 0, 0), [box(f"{s}_meta", (5, 11, 5), (k * .1, -4.6, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (7, 3, 6), (0, -.6, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 2.4, 18, 6), ("4", k * 2.4, -18, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.6])
        t += [box(f"{s}_toe{n}", (3, 2, L), o + d * (L / 2) + (0, -1.1, 0), (0, ya, 0), "foot", {"3": 0, "2": .04, "4": .06}[n]), box(f"{s}_nail{n}", (2, 1, 2), o + d * (L + .7) + (0, -1.5, 0), (0, ya, 0), "claw", .08)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -9.6, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """own moves: what it does with hands and bill"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Deino(GL.Light):
        def attack(self):
            """one wide sweep with each hand; the first lands on tick 8"""
            s, n, arms = self.stand, self.neck, self.arms
            f = keyed([(0, s(0)), (.18, add(s(-.03, (-.05, .06)), body(-9, -9), n(-6, 10, 8, 8), jaw(18), arms(58, 52, 40, -40, .4, 1), self.tail(5))),
                       (.35, add(s(-.08, (.10, -.10)), body(10, 12), n(-6, 0, -6, -8), jaw(22), arms(60, -14, 44, 10, .5, 1), self.tail(-4))), (.47, add(s(-.06, (.06, -.06)), body(-3, 9), n(-4, 8, -8, -8), jaw(20), arms(58, 52, 40, -40, 1, .3), self.tail(3))),
                       (.62, add(s(-.08, (-.08, .10)), body(10, -12), n(-6, 0, 6, 8), jaw(20), arms(60, -14, 44, 10, 1, .4), self.tail(-4))), (1, s(0))])
            self.put("attack", 1.15, lambda t: add(f(t), self.tail(0, 6, t)), 32, False); self.hit = .35 * 1.15; self.dredge()

        def dredge(self):
            """bows to the bottom, one hand after the other rakes it towards the bill, which sweeps from side to side; then the head goes up and it swallows"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; base = s(-.10, (.12, -.10)); low = self.reach(base, 46, gap=0, jaws=6)
            dn = add(base, low, tail(-.35 * low["body"][0])); up = add(s(-.04, (.12, -.10)), body(low["body"][0] * .35), n(-8, -16), tail(-3))
            k = keyed([(0, dn), (.60, dn), (.70, add(up, arms(26, 6, 10))), (.76, add(up, n(-6, -10), arms(26, 6, 10))), (.90, add(up, arms(22, 4, 8))), (1, dn)])
            rake = lambda t, a: wave(t, a, a + .13)
            def pose(t):
                w = min(1, 1.6 * wave(t, -.06, .66)); p = add(k(t), n(0, 0, 5 * w * S(3.2 * t), 9 * w * S(3.2 * t)), jaw(5 * max(0, S(9 * t)) if t < .6 else 7 * max(0, S(14 * t)) * wave(t, .68, .92)), tail(0, 3, t))
                for a, l, r in ((.02, 1, 0), (.17, 0, 1), (.32, 1, 0), (.45, 0, 1)): p = add(p, arms(52 * wave(t, a, a + .09) - 22 * wave(t, a + .07, a + .16), 8 * rake(t, a), 26 * rake(t, a), -34 * wave(t, a, a + .08) + 40 * wave(t, a + .07, a + .16), l, r))
                return p
            self.put("dredge", 6.0, pose, 96)
            rot = {b: v for b, v in pose(.3).items() if b != "root"}; print("dredge: bill", round(max(-q[2] for x in self.m.parts["head"].cubes for q in self.m.cube_corners("head", x, rot).values()) * self.px, 2), "blocks ahead of the hips")

        def calm(self):
            super().calm(); s, n, arms, w = self.stand, self.neck, self.arms, self.c["wave"]
            up = lambda t: add(body(-8 + 1.5 * S(2 * t), 9 * S(t), 5 * S(t)), n(4, 8 + 3 * S(2 * t), 0, 6 * S(t)), jaw(20 + 5 * S(3 * t)), arms(40 + 5 * S(2 * t), 56 + 5 * S(2 * t + .2), 30, -34 + 12 * S(4 * t)), self.tail(12, 9, t))
            self.put("display", 2.8, lambda t: add(s(.01 * S(2 * t), (.07, -.07)), up(t)), 40)                       # stands across, ridge high, arms open, tail fan up
            for nm in ("rest", "sleep"):
                B = self.A[nm]["bones"]
                for q in "lr":
                    for b, r in (("arm", -10), ("forearm", -6), ("hand", -30)):
                        for v in B[f"{q}_{b}"]["rotation"].values(): v[:] = [r, 0, 0]
    return Deino(sp)


class Coat(T1.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: mallard; desert: ruddy shelduck; tundra: barnacle goose; females in the plain brown or grey of ducks
    RAMP = {("forest", 1): [(46, 38, 34), (74, 61, 52), (102, 87, 74), (128, 112, 97), (155, 140, 124), (196, 184, 168), (220, 211, 196)],
            ("forest", 0): [(62, 48, 36), (88, 69, 51), (112, 91, 68), (133, 111, 85), (156, 135, 108), (189, 170, 141), (208, 192, 166)],
            ("desert", 1): [(94, 46, 24), (146, 76, 34), (188, 106, 46), (208, 132, 66), (222, 162, 100), (236, 202, 156), (246, 226, 194)],
            ("desert", 0): [(122, 80, 54), (150, 104, 72), (172, 127, 92), (188, 147, 112), (203, 169, 137), (220, 196, 168), (232, 214, 190)],
            ("arctic", 1): [(34, 36, 42), (64, 68, 78), (96, 102, 113), (128, 135, 145), (164, 170, 178), (210, 213, 216), (234, 236, 236)],
            ("arctic", 0): [(66, 66, 68), (89, 89, 91), (110, 110, 111), (131, 131, 131), (155, 155, 154), (188, 188, 185), (208, 208, 204)]}
    # ridge patch, eye; feather, feather tip, leg
    X = {("forest", 1): ((56, 84, 150), (150, 108, 60), (40, 38, 42), (216, 210, 198), (150, 92, 48)), ("forest", 0): ((82, 92, 118), (138, 104, 66), (78, 62, 48), (176, 158, 130), (128, 90, 60)),
         ("desert", 1): ((36, 66, 58), (138, 96, 54), (44, 40, 40), (244, 232, 210), (76, 68, 66)), ("desert", 0): ((96, 104, 92), (140, 106, 70), (112, 84, 64), (222, 204, 180), (104, 90, 82)),
         ("arctic", 1): ((226, 228, 230), (120, 94, 66), (42, 44, 52), (232, 234, 236), (58, 58, 64)), ("arctic", 0): ((168, 168, 166), (126, 104, 80), (92, 92, 94), (196, 196, 192), (88, 86, 86))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # head and upper neck, collar, breast; bill
    HOOD = {("forest", 1): ((34, 84, 62), (226, 222, 210), (104, 56, 42)), ("forest", 0): ((120, 98, 72), (150, 130, 100), (120, 90, 64)), ("desert", 1): ((236, 214, 174), (44, 36, 34), (184, 98, 42)),
            ("desert", 0): ((216, 194, 164), (186, 156, 124), (176, 128, 92)), ("arctic", 1): ((36, 38, 44), (36, 38, 44), (44, 46, 54)), ("arctic", 0): ((96, 96, 98), (110, 110, 111), (104, 104, 106))}
    BEAK = {("forest", 1): (178, 156, 76), ("forest", 0): (150, 108, 66), ("desert", 1): (58, 52, 54), ("desert", 0): (98, 86, 80), ("arctic", 1): (50, 50, 56), ("arctic", 0): (82, 80, 82)}
    SKIN = {k: (v[0], v[0]) for k, v in HOOD.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 6, 1); q = math.floor(s)
        if not self.male: return 1.7 if v > .3 and rnd(q // 2, math.floor((x if v > .85 else y) / 2), 5) > .68 else -1.0 if v > .3 and n > .62 else 0           # mottled hen
        if self.v == "forest": return .9 if v > .34 and (q + math.floor(y)) % 3 == 0 else 0                                                             # fine grey waves
        if self.v == "desert": return 1.2 if v > .4 and n > .66 else 0
        return (2.0 if v > .36 and (q + 3 * n) % 8 < 3 else -.8 if v > .36 and (q + 3 * n) % 8 < 4.4 else 0)                                             # bars with pale edges

    def hood(self, bone, s, v, x, y, z):
        """colour of head and neck by the way along the neck; None below it"""
        h, c, b = self.HOOD[(self.v, int(self.male))]; e = 1.6 * (vnoise(x, y, z, 4, 3) - .5); n = (.92 if rnd(math.floor(y), math.floor(z), 3) > .6 else 1.04)
        if s > 54 + e: return mul(h, n * (.82 if v > .8 else 1))
        if s > 51.4 + e: return mul(c, n)
        return mul(b, n) if self.male and s > 36 + 8 * v + 2 * e and v < .72 else None

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; K_ = (self.v, int(self.male)); (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r in ("ridge", "root"):
            t0, b = interp(TOP, z), spine_y(z) - .5; h = max(0, min(1, (y - b) / max(2, t0 - b))); P_, W = self.X[K_][0], self.EXTRA[K_][1]; f = .94 if rnd(i // 2, j // 2, len(c.key), 4) > .75 else 1.03; edge = y > t0 - 1.6 or r == "ridge" and face == "top"
            if edge: return mul(self.ramp[0], 1.15 * f) if K_[0] != "arctic" else mul(self.EXTRA[K_][0], f)
            if self.male and self.v != "arctic" and -12 < z < 20 and .28 < h < .86: return mul(W, f) if h < .40 or h > .74 else mul(P_, f * (1.12 if (math.floor(z) + math.floor(y)) % 5 == 0 else 1))      # wing patch: colour between two white lines
            return T(2.0 - (self.marks(z, .75, x, y, z)) * .9, .7)
        if r == "claw": return mul(mix((62, 54, 48), (188, 176, 154), min(1, (1 - ny if ny <= 1 else 0) * 1.3) if c.h > c.d else .7), .92 if face in ("back", "bottom") else 1.05)
        if r == "bill":
            b = self.BEAK[K_]
            if (face == "bottom") if bone == "head" else (face == "top"): return MOUTH
            if c.key == "billtip": return mul(b, .62)                                             # nail
            if c.key == "bill" and face == "top" and i in (1, rw - 2) and j in (rh // 2, rh // 2 + 1): return mul(b, .5)          # nostrils open upwards
            return mul(b, 1.12 if face == "top" else .88 if j == rh - 1 else 1.0)
        if r in ("neck", "torso") and (bone.startswith("neck") or z > 26):
            if bone.startswith("neck"):
                s, v = self.spine(bone, y, z); s = s - self.NECK[0][0] + 35 if False else s; h = self.hood(bone, s, max(0, min(1, v)), x, y, z)
                if h is not None: return h
                v = max(0, min(1, v)); return T(max(1.4, interp(self.TONE, v)) - self.marks(s, v, x, y, z), .7)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; K_ = (self.v, int(self.male)); H = self.HOOD[K_][0]; B = self.BEAK[K_]; goose = self.v == "arctic"
        W = (232, 228, 216) if self.male else (182, 180, 174); hd = lambda f=1.0: mul(H, f * (.9 if rnd(i // 2, j // 2, sum(map(ord, key))) < .3 else 1.03)); face_ = (lambda f=1.0: mul(W, f)) if goose else hd
        if role == "jaw":
            if face == "top": return MOUTH
            return mix(face_(1.0), B, .7) if key == "jawmid" else face_(.94 if j < rh - 1 else 1.04)
        if role in ("lid", "brow"): return hd(.72) if not (self.v == "desert") else hd(.78)
        if role == "snout":
            if face == "bottom": return MOUTH
            return mul(B, 1.08 if face == "top" else .96 if j else 1.02) if key == "snout" else mix(face_(1.0), B, .55 if a < 2 and sf or face == "front" else .1)
        if key == "skull" and sf:                                                             # small dark brown eye
            dark = mul(H, .55) if not self.v == "desert" else (96, 74, 58); E = {(2, 1): dark, (1, 2): self.eye, (2, 2): (18, 13, 11), (3, 2): mul(self.eye, .9)}
            if (a, j) in E: return E[(a, j)]
            return hd(.9) if j <= 1 or not goose else face_()
        if key == "skull" and face == "front": return hd(.95)
        return hd(.86 if face == "top" else 1.0)
