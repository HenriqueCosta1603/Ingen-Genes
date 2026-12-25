"""InGen Genes, new dinosaur no. 61 - Dryosaurus. Few sharp blocks; head sculpted on its own (dryo_head.py).
Outline measured on two silhouettes, only to take measurements: Dysalotosaurus, the closest relative (M. Dempsey, phylopic.org), and Dryosaurus elderae with its scale of 3 m (Wikimedia Commons);
the neck is a little longer than in the relative, as the bones of D. elderae ask for (Carpenter and Galton 2018). 1 model pixel = 1.9 cm.
Identity: a light runner on two long legs: shin longer than the thigh, three toes and no fourth one, short arms with five fingers, small high head with a bar of bone over a big eye, toothless beak, long stiff tail.
Against the Heterodontosaurus: twice as long, no tusks, no bristles, short arms; against the Camptosaurus kind: slender, no spike on the thumb; against the Psittacosaurus: long legs and tail, low beak.
Fact: about 3 m and 100 kg, no fully grown one is known; Morrison Formation of Wyoming, Utah and Colorado, 156 to 147 million years ago; it had speed and nothing else against an Allosaurus.
The relative lived in herds of all ages, its young could walk at once and seem to have eaten small animals as well (Huebner 2011, thesis, Munich).
Guess: the white underside of the tail, that it was raised in flight as deer, pronghorns and rabbits do, that the hunter loses the animal when the white goes out, that the young run after it;
the larger bar over the eye of the male; the colours (after three animals of North America: eastern chipmunk, pronghorn, caribou)."""
from kit67 import *
from skin import *
import raptor as R67, dryo_head as HH
from fold import fold
SP, HIP, SCALE = "dryosaurus", 40.3, .3
SHUT = (0, 0, 0); SHUTX = .62; PITCH = 14
LENS, LIFT = 40, 1.35  # room for the raised tail in the clips
SHOW = ("walk", "flag", "startle"); LABEL = dict(walk="anda", run="corre", flag="foge de cauda erguida", startle="alarme: bate o pé e ergue a cauda", attack="coice")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 0, 2), ("minecraft:leather", 0, 2), ("minecraft:beef", 1, 2)], guide="forest",
    parts=dict(skull=4, jaw=4, tooth=4, claw=2, spine=6, ribcage=4, pelvis=4, hindlimb=7, forelimb=3, tail=5, egg=2),
    java=["size(3.0, 1.15, 0.62, 0.90, 0.35)", "body(100, 13.5, 5)", "egg(EggSize.SMALL, 7500, 0x8A5230, 0xF2EAD6)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)", "strike(6, 20)", "famousFor(SourceType.BONE)", "flags()", "noses(3.15)"],
    pt=("Driossauro", "Jurássico Sup. · Herbívoro", "Foge de cauda branca erguida. Quando a abaixa e vira, o caçador o perde. Filhotes seguem quem leva algo branco.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Dryosaurus", "Late Jurassic · Herbivore", "Flees with its white tail up, drops it, turns, and the hunter loses it. The young follow anything white.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.78, .82, .62, .17, .04, .024, 0, 3, 33), run=(.40, 1.18, .27, .34, .09, .048, 6, 1.4, 50), stalk=(1.1, .78, .70, .18, .16, .006, 5, 1.5, 24),
             t=.9, tail=(1, .5, .3, .2), wave=4, strike="kick")
# z, y, up, down, half width
ST = dict(t7=(-98, 41.2, .5, .5, .5), t6=(-83, 42.7, 1.0, 1.0, .9), t5=(-66, 41.5, 2.1, 2.2, 1.6), t4=(-50, 40.1, 3.0, 3.1, 2.2), t3=(-35, 39.5, 4.2, 4.4, 2.9), t2=(-21, 39.7, 5.5, 5.8, 3.7), t1=(-8.5, 39.7, 8.0, 8.8, 5.0),
          h1=(2, 39.4, 10.1, 11.0, 5.8), b1=(12, 38.6, 10.7, 11.4, 6.3), b2=(22, 38.2, 9.8, 10.6, 5.9), b3=(31, 38.0, 7.2, 8.4, 4.3))
NK = dict(n0=(29.5, 38.4, 7.4, 8.0, 4.4), n1=(38, 39.4, 4.7, 5.2, 3.3), n2=(45, 43.0, 3.9, 4.0, 2.7), n3=(50.4, 49.4, 3.5, 3.6, 2.4))
PIV = dict(body=(0, 40.3), tail_1=(-8.5, 41.0), tail_2=(-21, 40.0), tail_3=(-35, 39.6), tail_4=(-50, 40.1), neck_1=(30, 40.0), neck_2=(38, 40.0), neck_3=(45, 43.2), head=(51.2, 50.4))


def build(hip=HIP):
    m = D.Model(SP, 1.25, shadow=.55); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1), diag=1), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0), diag=1),
        *pair("shoulder", (1, 9, 5), (4.9, -4.4, 26.2), (-26, 9, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .8)))
    HH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2.6), ot=1, diag=1))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1), wb=.85))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1), wb=.9))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.95), *[c for n, a, b in (("tail5", "t6", "t5"), ("tail6", "t7", "t6")) for c in rod(n, a, b)]])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def arm(m, s, k):
    """short and slim: five fingers, the outer two tiny, no spike on the thumb"""
    m.add(f"{s}_arm", "body", (k * 4.8, -8.6, 28.2), (34, 0, k * 4), [box(f"{s}_upper", (3, 10, 4), (k * .1, -3.6, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -8.2, 0), (-66, 0, 0), [box(f"{s}_lower", (2, 8, 3), (0, -3.0, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.6, 0), (24, 0, 0), [
        box(f"{s}_palm", (2, 2, 4), (0, -.8, 0), (0, 0, 0), "arm", .05),
        *[c for i, (z, a, L) in enumerate(((1.6, -24, 1), (.6, -7, 2), (-.5, 4, 2))) for c in (
            box(f"{s}_f{i}", (1, L, 1), (0, -1.7 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.06 - .01 * i),
            box(f"{s}_c{i}", (1, 1, 1), (0, -2.0 - L * math.cos(math.radians(a)), z - (L + .3) * math.sin(math.radians(a))), (a + 10, 0, 0), "claw", -.12))],
        *[box(f"{s}_f{i}", (1, L, 1), (0, -1.6 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.15) for i, z, a, L in ((3, -1.3, 18, 2), (4, -1.9, 38, 1))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 3.9, hip, 0), (-34, 0, 0), [
        box(f"{s}_th1", (5, 14, 12), (k * .5, -4.8, -.8), (4, 0, 0), "thigh"), box(f"{s}_th2", (4, 9, 8), (k * .6, -12.6, -.1), (-3, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -16.5, 0), (64, 0, 0), [box(f"{s}_calf", (4, 11, 6), (k * .3, -3.9, -1.2), (4, 0, 0), "thigh", -.1), box(f"{s}_shank", (3, 11, 3), (k * .1, -13.0, -.1), (0, 0, 0), "shin", .05)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -18.4, 0), (-46, 0, 0), [box(f"{s}_meta", (3, 11, 3), (0, -4.4, 0), (0, 0, 0), "foot", -.05)])
    t = [box(f"{s}_pad", (4, 2, 4), (0, -.9, .1), (0, 0, 0), "foot", -.05)]
    for n, x, yaw, L in (("3", 0, 0, 7), ("2", -k * 1.4, 17, 5), ("4", k * 1.4, -17, 5)):                  # three toes; blunt nails, half way to a hoof
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2 if n == "3" else 1, 2, L), o + d * (L / 2) + (0, -.95, 0), (0, ya, 0), "foot", {"3": .08, "2": .05, "4": .02}[n]), box(f"{s}_claw{n}", (2 if n == "3" else 1, 1, 2), o + d * (L + .8) + (0, -1.35, 0), (4, ya, 0), "claw", -.1)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -9.0, 0), (16, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


RAISED = 25                                                         # how far the tail goes up at its root; the thin end of it is stiff


def maker(sp):
    """a runner on springs: long strides with a level back, quick jerks of the head, a tail that says everything"""
    import copy
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Dryo(GL.Light):
        def up(self, k, y=0.0):
            """the tail as a flag: k = 1 fully raised"""
            return {"tail_1": [RAISED * k, y, 0], "tail_2": [16 * k, .5 * y, 0], "tail_3": [7 * k, .3 * y, 0]}

        def gait(self, name):
            super().gait(name)
            if name != "run": return
            a = copy.deepcopy(self.A["run"]); L = a["animation_length"]                              # the same strides with the tail raised and swinging, the head higher
            for b, v in a["bones"].items():
                for t, r in v.get("rotation", {}).items():
                    u = self.up(1, 13 * S(float(t) / L)); e = u.get(b) or {"neck_1": [-9, 0, 0], "neck_2": [-5, 0, 0], "head": [12, 0, 0]}.get(b)
                    if e: r[:] = [round(p + q, 2) for p, q in zip(r, e)]
            self.A["flag"] = a; self.speed["flag"] = self.speed["run"]

        def attack(self):
            super().attack(); s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            # startle: freezes with the neck stretched, stamps the left foot twice, throws the tail up
            tall = lambda y=0: add(s(.015), body(-9), n(-10, 14), arms(-6), {"head": [0, y, 0]})                                 # noqa: E731
            lift = add(self.kick(.06, .30, 26, 34, .01), body(-9), n(-10, 14, 0, 14), arms(-6))
            f = keyed([(0, s(0)), (.12, tall(12)), (.24, tall(14)), (.31, lift), (.36, add(tall(14), body(2))), (.46, lift), (.51, add(tall(14), body(2))), (.60, add(tall(), self.up(1.06), jaw(16))), (.90, add(tall(-10), self.up(1), jaw(3))), (1, add(s(0), self.up(.9)))])
            self.put("startle", 1.3, lambda t: add(f(t), {"tail_1": [0, 11 * S(5 * t) * wave(t, .56, 1.0), 0]}), 44, False)
            # jink: the flag drops, the body leans over and throws itself round
            g = keyed([(0, add(s(-.05), self.up(1))), (.22, add(s(-.15, (.20, -.14)), body(3, 12, 17), n(4, 0, 24, 18, -12), self.up(.35, -30), arms(16, 34, 20))), (.50, add(s(-.09, (-.12, .20)), body(6, 7, 9), n(8, -6, 12, 10, -6), self.up(-.12, -20), arms(6, 12, 10))), (1, add(s(-.03), n(6, -6), self.up(-.05)))])
            self.put("jink", .5, g, 18, False)

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(t)), {"neck_1": [-.8 * S(t), 0, 0]})                                               # noqa: E731
            # idle: looks round in jerks, one ear to the ground is not enough; scratches its cheek with a hand, flicks the tail so that the white shows
            look = keyed([(0, n()), (.05, n(-8, 6, 14, 26)), (.15, n(-8, 6, 14, 26)), (.17, n(-8, 6, -14, -28)), (.29, n(-8, 6, -14, -28)), (.32, n()), (.38, n(34, 30, -10, -20, 16)), (.52, n(34, 30, -10, -20, 16)), (.57, n()), (.74, n(4, 2)), (.77, n(-12, 12, 6, 12)), (.92, n(-12, 12, 6, 12)), (1, n())])

            def idle(t):
                rub = wave(t, .36, .55); q = S(24 * t); fl = wave(t, .60, .66) + wave(t, .68, .74)
                return add(s(-.015 + .010 * S(2 * t)), breathe(4 * t), look(t), arms(30 * rub + 8 * rub * q, -4 * rub, -34 * rub, 6 * rub, l=0, r=1), tail(0, w, 2 * t), self.up(.55 * fl, 10 * fl * S(8 * t)), jaw(5 * max(0, S(14 * t)) if .75 < t < .92 else 0))
            self.put("idle", 9.0, idle, 200)
            # call: a short bark, three times, the head thrown up
            f = keyed([(0, s(0)), (.14, add(s(-.03), n(8, 4), body(3))), (.26, add(s(0), n(-12, -8), body(-6))), (.84, add(s(0), n(-12, -8), body(-6))), (1, s(0))])
            self.put("call", 1.4, lambda t: add(f(t), jaw(22 * max(0, S(5.5 * t)) * wave(t, .20, .88)), n(-5 * S(5.5 * t) * wave(t, .20, .88)), self.up(.3 * wave(t, .18, .9))), 44, False)
            # threat: tall, tail up and beating, treads from foot to foot
            self.put("display", 1.5, lambda t: add(s(.0, (.05 * S(t), -.05 * S(t))), body(-8, 4 * S(t)), n(-6 + 4 * S(2 * t), 8, 5 * S(t), 9 * S(t)), jaw(18 + 5 * S(3 * t)), arms(16, 20, 10), self.up(.9, 16 * S(t))), 40)
            # contest: two males stand up breast to breast, box with the hands and shove with the shoulders
            h = lambda y, r: add(s(.01, (.12, -.12)), body(-20, y * .5, r * .4), n(4, 12, y, y, r), arms(46 + r, 16, 20 - r, 0, l=1, r=0), arms(46 - r, 16, 20 + r, 0, l=0, r=1), jaw(10), self.up(.5, -y))      # noqa: E731
            self.put("headbutt", 1.6, keyed([(0, s(0)), (.14, add(s(-.06, (-.06, .05)), body(5), n(4, 0))), (.27, h(0, 18)), (.38, h(9, -20)), (.49, h(-10, 20)), (.60, h(8, -18)), (.72, add(s(-.04, (.06, -.06)), body(6), n(12, 0), arms(20, 8, 10))), (1, s(0))]), 42, False)
    return Dryo(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .80; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    TONE = [(0, 6), (.16, 5.8), (.24, 5.0), (.34, 3.8), (.50, 3.1), (.72, 2.6), (.88, 1.8), (1, 1.4)]
    LOW = {"forest": .02, "desert": .16, "arctic": .02}
    # three animals of North America. forest: eastern chipmunk (russet, two pale stripes between black ones); desert: pronghorn (tan and white in clean blocks, black mask); tundra: caribou (smoke brown, white neck and rump, dark band on the flank)
    RAMP = {("forest", 1): [(66, 36, 26), (98, 54, 34), (130, 74, 42), (158, 94, 52), (184, 120, 74), (220, 176, 130), (242, 224, 196)],
            ("forest", 0): [(66, 52, 42), (90, 71, 56), (112, 90, 70), (132, 108, 84), (154, 130, 104), (190, 168, 142), (218, 202, 178)],
            ("desert", 1): [(110, 66, 40), (146, 92, 54), (178, 118, 70), (200, 142, 88), (218, 168, 114), (242, 232, 214), (248, 242, 230)],
            ("desert", 0): [(122, 92, 66), (148, 116, 84), (170, 136, 101), (188, 154, 118), (204, 174, 140), (230, 216, 194), (238, 228, 210)],
            ("arctic", 1): [(42, 38, 38), (62, 55, 52), (82, 73, 68), (104, 94, 87), (132, 122, 114), (182, 175, 167), (222, 218, 211)],
            ("arctic", 0): [(78, 71, 67), (98, 90, 84), (118, 109, 102), (138, 129, 121), (158, 149, 141), (190, 183, 175), (214, 209, 201)]}
    # eye, leg, dark mark, pale mark, throat of the male
    X = {("forest", 1): ((196, 120, 44), (92, 56, 40), (38, 27, 24), (240, 218, 178), (232, 116, 40)), ("forest", 0): ((150, 100, 58), (92, 74, 59), (66, 53, 45), (208, 188, 158), (188, 160, 128)),
         ("desert", 1): ((120, 70, 36), (206, 160, 110), (46, 33, 28), (250, 246, 236), (250, 246, 236)), ("desert", 0): ((116, 76, 46), (190, 160, 126), (112, 84, 62), (236, 226, 208), (230, 218, 198)),
         ("arctic", 1): ((168, 108, 52), (50, 45, 44), (40, 36, 36), (240, 238, 232), (246, 244, 238)), ("arctic", 0): ((138, 98, 62), (84, 77, 73), (84, 76, 71), (210, 204, 196), (206, 200, 191))}
    HEADC = {k: (v[2], v[0]) for k, v in X.items()}; EXTRA = {k: (v[2], v[3], v[1]) for k, v in X.items()}
    WHITE = {1: (252, 251, 246), 0: (238, 233, 222)}                                               # the flag
    # crown, pale parts, snout, shade round the eye
    FACE = {("forest", 1): ((104, 56, 34), (240, 218, 178), (134, 78, 46), (38, 27, 24)), ("forest", 0): ((94, 74, 58), (208, 188, 158), (116, 94, 73), (66, 53, 45)),
            ("desert", 1): ((158, 102, 60), (250, 246, 236), (46, 33, 28), (52, 37, 30)), ("desert", 0): ((154, 122, 90), (236, 226, 208), (124, 95, 71), (116, 88, 65)),
            ("arctic", 1): ((66, 58, 55), (232, 229, 222), (52, 46, 45), (46, 41, 40)), ("arctic", 0): ((104, 95, 89), (204, 198, 190), (90, 82, 77), (86, 78, 73))}
    BEAK = {"forest": (74, 62, 54), "desert": (62, 52, 46), "arctic": (58, 54, 53)}

    def marks(self, s, v, x, y, z): return 0

    def over(self, bone, s, v, x, y, z):
        m = int(self.male); K_ = (self.v, m); _, _, dark, pale, throat = self.X[K_]; f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .72 else 1.03; n = vnoise(x, y, z, 5, 1) - .5
        if bone.startswith("tail"):                                                                 # white below from root to tip, a black end
            t = (-8 - s) / 90
            if v < .40 + .10 * t + .05 * n: return mul(self.WHITE[m], f if f > 1 else .97)
            if s < -88: return mul(dark, f)
            if v < .47 + .10 * t + .05 * n: return mul(mix(dark, self.ramp[1], .25), f)              # a dark line that sets the white off
        if self.v == "forest":
            if bone.startswith("neck") and v < .34 + .2 * n: return mul(throat if v < .30 and m and s > 34 else pale, f)
            w = v + .035 * n + (0 if not bone.startswith("tail") else -.04 * min(1, (-8 - s) / 20))
            if s > 47 or s < -44: return None
            if .955 < w: return mul(dark, f)
            for a, b, c in ((.835, .895, dark), (.745, .835, pale), (.685, .745, dark)):
                if a < w <= b: return mul(c, f)
            return None
        if self.v == "desert":
            if bone.startswith("neck"):                                                              # two white bands across the throat
                q = s - 29.5 + 1.4 * n
                if v < .60 and (2.5 < q < 6 or 9.5 < q < 13): return mul(pale, f)
                return mul(self.ramp[2 if v > .5 else 3], f)
            if bone == "body" and z < 29 and v < .44 + .05 * n + (.10 if z > 22 else 0) - (.06 if z < 4 else 0): return mul(pale, f)       # white flank with a clean edge
            return None
        if bone.startswith("neck") or bone == "body" and z > 25 + 3 * n + (1 - v) * 2: return mul(mix(pale, self.ramp[5], .25 + .5 * max(0, v - .6)), f * (.94 if math.floor(y + z) % 3 == 0 else 1))
        if bone == "body" and .24 < v < .37 + .06 * n: return mul(dark, f)                            # dark band along the flank
        return None

    def face(self, T, x, y, z, v, f, r, face, sf, cap, pale, snout, shade):
        m = int(self.male); d = math.hypot((y - 4.0) * .95, z - 10.2)
        if self.v == "forest":                                                                       # stripes run through the eye
            if r == "hcrown": return mul(cap, f)
            if sf and 6.3 < y < 7.7 and 3 < z < 14: return mul(pale, f)
            if sf and abs(y - 3.8 + max(0, z - 13) * .35) < (1.5 if m else 1.2) and z < 19: return mul(shade, f)
            if sf and abs(y - .5 + max(0, z - 12) * .16) < 1.1 and z < 17: return mul(pale, f)
            return mul(mix(cap, snout, min(1, max(0, (8 - y) / 6))), f)
        if self.v == "desert":
            if r == "hcrown": return mul(cap, f)
            if y - .18 * (z - 14) < -.2 and z < 15: return mul(pale, f)                                # white cheek
            if z > 14.5 - 1.2 * (y > 1) or face == "top" and z > 11: return mul(snout if m else mix(snout, cap, .3), f)     # black mask
            return mul(mix(cap, self.ramp[3], .5), f)
        if d < 4.0 and sf: return mul(mix(shade, pale, .12), f)
        if z > 18: return mul(pale, f)                                                                # white muzzle
        return mul(mix(cap, self.ramp[2], .4 if y < 3 else 0), f)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return HH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); K_ = (self.v, m); _, legc, dark, pale, _ = self.X[K_]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03; out = nr[0] * (1 if x > 0 else -1)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if bone == "body" and z < -5 and v < .45: return mul(self.WHITE[m], f if f > 1 else .97)     # white rump
            p = self.over(bone, s, v, x, y, z)
            if p is not None: return p
        if r == "thigh":
            if "calf" not in c.key and nr[2] < -.6 or z < -5.4 + .22 * (y - 34) and "th1" in c.key and out > -.5: return mul(self.WHITE[m], f)    # the rump goes on down the back of the thigh
            if self.v == "desert" and out < -.5: return mul(pale, f)
            t = 3.1 - .8 * min(1, max(0, (y - 26) / 16)) + (1.4 if out < -.5 else 0)
            return self.tone(t, c, face, i, j, x, y, z, .7)
        if r == "arm": return mul(mix(self.ramp[3], legc, .3 if "upper" in c.key else .85), f * (1 if out > -.4 else .9))
        if r in ("shin", "foot"): return mul(legc, (1.06 if j % 2 else .97) * (.85 if face == "bottom" else 1))
        return super().texel(bone, c, face, i, j, rw, rh)
