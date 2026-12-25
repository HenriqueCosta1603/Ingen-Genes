"""InGen Genes, new dinosaur no. 58 - Megalosaurus bucklandii. Few sharp blocks. Head after the skull bones (megalo_head.py).
Outline laid over a silhouette on phylopic.org, only to take measurements: 7 m, back 1.9 m high, skull 0.72 m. 1 model pixel = 3.75 cm.
Identity: a compact, deep chested hunter with a big blunt head without horns, teeth like daggers, a short and very strong arm, slimmer lower legs than the Torvosaurus and a long straight tail.
Fact: Stonesfield and around, Oxfordshire, about 166 million years ago; the first dinosaur with a scientific name (Buckland 1824); femur 80 to 86 cm, humerus 39 cm, ulna 23 cm and stouter than in any
other tetanuran known, up to 14 teeth in each jaw with crowns of up to 7 cm (Benson 2010). Trackways at Ardley and Dewars Farm, in the mud of a lagoon, most likely of this animal: it walked at 6.8 km/h with the
feet apart and ran at 29.2 km/h with the feet in one line (Day et al. 2002), and its way crosses that of the giants (2024).
Length between 6 and 9 m after different authors; front of the snout, hand, most of the neck and the tail are unknown and follow its relatives.
Hypothesis: that it read the tracks of others. Guess: the colours (adder, cheetah, razorbill)."""
from kit67 import *
from skin import *
import trex as T67
import megalo_head as CH
SP, HIP, SCALE = "megalosaurus", 46.0, .6
SHUT = (0, 0, 0); SHUTX = 1.0; PITCH = 10
SHOW = ("walk", "track", "run"); LABEL = dict(track="segue o rastro com o focinho no chão", attack="mordida", display="ameaça", run="corre")
INFO = dict(clade="THEROPOD", regions=["forest"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 1, 4)], guide="forest",
    parts=dict(skull=4, jaw=6, tooth=8, claw=4, spine=5, ribcage=4, pelvis=5, tail=4, hindlimb=6, forelimb=4, egg=2),
    java=["size(7.0, 1.9, 1.35, 0.95, 0.65)", "body(1000, 8.1, 14)", "egg(EggSize.MEDIUM, 11000, 0x5A4E42, 0xD8CDB6)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)", "strike(7, 21)", "famousFor(SourceType.BONE)", "tracks()", "noses(5.2)"],
    pt=("Megalossauro", "Jurássico Médio · Carnívoro", "O primeiro dinossauro com nome. Segue pegadas até a presa e só perde o rastro na água.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Megalosaurus", "Middle Jurassic · Carnivore", "The first dinosaur ever named. Follows footprints to its prey; only water hides them.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(1.085, .80, .66, .14, .05, .024, 0, 4, 30), run=(.471, .94, .42, .26, .09, .036, 5, 2.5, 42), stalk=(1.7, .78, .74, .13, .16, .006, 4, 2, 22),
             t=1.3, tail=(.7, .8, .85, .85), wave=4.5, strike="clamp")
# z, y, up, down, half width
ST = dict(t6=(-119, 39.8, .6, .6, .6), t5=(-99, 41.8, 1.3, 1.3, 1.1), t4=(-75, 43.4, 2.2, 2.6, 1.9), t3=(-51, 43.8, 3.2, 5.0, 3.0), t2=(-30, 44.2, 4.6, 8.4, 4.4), t1=(-11, 44.2, 6.2, 13.2, 6.0),
          h1=(3, 44.2, 7.2, 16.8, 6.8), b1=(16, 44.4, 7.4, 17.4, 7.7), b2=(26, 44.6, 6.8, 16.4, 7.3), b3=(33, 45.2, 5.6, 12.4, 5.7))
NK = dict(n0=(29, 46.0, 4.6, 12.6, 6.3), n1=(38.5, 49.0, 5.6, 10.4, 5.3), n2=(46.5, 52.6, 5.0, 8.4, 4.8))
PIV = dict(body=(0, 44), tail_1=(-10, 44.0), tail_2=(-30, 43.6), tail_3=(-51, 43.2), tail_4=(-75, 43.2), neck_1=(32, 47.0), neck_2=(39.0, 49.8), head=(47.0, 53.6))


def build(hip=HIP):
    m = D.Model(SP, 2.7, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 12, 7), (6.6, -3.0, 27.0), (-34, 6, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=4)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2))])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """short and very strong, the forearm six tenths of the upper arm; three fingers after its relatives, the thumb claw the largest"""
    m.add(f"{s}_arm", "body", (k * 5.7, -8.4, 31.5), (30, 0, k * 5), [box(f"{s}_upper", (4, 10, 5), (k * .5, -3.4, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .7, -7.6, 0), (-70, 0, 0), [box(f"{s}_lower", (4, 6, 4), (0, -2.0, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.4, 0), (28, 0, 0), [box(f"{s}_palm", (2, 4, 4), (0, -1.2, 0), (0, 0, 0), "arm"),
        box(f"{s}_f0", (1, 3, 1), (-k * .4, -3.2, 1.9), (-24, 0, k * 12), "arm", .2), box(f"{s}_c0", (1, 4, 1), (-k * .9, -5.6, 2.7), (4, 0, k * 20), "claw", .14),
        *[c for i, (z, a, n) in enumerate(((.2, 4, 4), (-1.5, 16, 3))) for c in (
            box(f"{s}_f{i + 1}", (1, n, 1), (k * .4, -2.8 - n / 2, z), (a, 0, k * 4), "arm", .1), box(f"{s}_c{i + 1}", (1, 3, 1), (k * .1, -3.9 - n, z - .4), (a + 20, 0, k * 14), "claw", .02))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.9, hip, 0), (-37, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -6), (6.4, 8.2, 3.6), (8.2, 8.6, 4.2), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .8, k * .4), **q),
        *loft(f"{s}_th2", (0, -6), (0, -20.5), (8.2, 8.2, 4.0), (3.6, 3.8, 2.7), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -20.5, 0), (66, 0, 0), [box(f"{s}_calf", (5, 12, 8), (k * .2, -3.6, -1.0), (4, 0, 0), "shin"), box(f"{s}_shank", (4, 13, 5), (k * .2, -11.6, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -17.6, 0), (-48, 0, 0), [box(f"{s}_meta", (4, 12, 4), (k * .1, -5.2, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 3, 6), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 10), ("2", -k * 2.2, 20, 7), ("4", k * 2.2, -22, 8)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.6, 0), (0, ya, 0), "toe", .3), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + .9) + (0, -2.0, 0), (0, ya, 0), "claw", .1)]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.4, 1.4, -2.4), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -11.2, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a sudden bite with the whole weight behind it, then a wrench of the neck; walks for hours with the snout over the ground"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    hands = lambda a=0: {"l_hand": [a, 0, 0], "r_hand": [a, 0, 0]}

    class Megalo(A.Maker):
        def put(self, name, length, pose, n=28, loop=True):
            self.__dict__.setdefault("poses", {})[name] = (length, pose); super().put(name, length, pose, n, loop)

        def attack(self):                                                               # a straight bite, shut on tick 7, that pulls the prey back against the chest; the arms open and close round it
            s, arms, tail = self.stand, self.arms, self.tail; T = 1.05
            k = [(0, s(0)), (.17, add(s(-.03, (-.07, .06)), neck(-14, 6), body(-8), jaw(42), arms(26, 26, 14), tail(-3))),
                 (.333, add(s(-.10, (.24, -.14)), neck(20, -8), body(13), jaw(5), arms(-8, 30, 10), tail(5))),
                 (.50, add(s(-.09, (.20, -.13)), neck(16, 6, 7, 8, 6), body(3), jaw(5), arms(16, -6, 34), hands(26), tail(1, 6))),                        # drags it in
                 (.68, add(s(-.06, (.10, -.06)), neck(10, 6, -6, -8, -5), body(-1), jaw(8), arms(18, -4, 30), hands(20), tail(-1, -5))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 28, False); self.hit = .333 * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: reads the ground like a trail, raises the head and looks along it, stretches and shuts its claws
            look = keyed([(0, neck()), (.06, neck()), (.14, neck(20, 4, 8, 8)), (.24, neck(24, 6, -12, -12)), (.34, neck(20, 4, 10, 10)), (.42, neck(-12, -6, 0, 0)), (.50, neck(-12, -6, 24, 26, 4)), (.57, neck(-12, -6, -22, -26, -4)),
                          (.64, neck(-2, 0)), (.72, neck(6, 6)), (.86, neck(6, 6)), (.93, neck()), (1, neck())])
            down = lambda t: wave(t, .06, .42)
            sniff = lambda t: 2.2 * max(0, S(24 * t)) if .12 < t < .34 else 0
            claws = lambda t: wave(t, .70, .88)
            self.put("idle", 13.0, lambda t: add(s(-.03 - .03 * down(t) + .012 * S(2 * t)), body(5 * down(t), 0, 2.0 * S(t)), breathe(4 * t), look(t), neck(0, sniff(t)), jaw(1.4 * sniff(t) + 8 * claws(t)), tail(0, w * 1.5, t),
                                                 arms(2 * S(2 * t) + 16 * claws(t), 10 * claws(t), 5 * S(2 * t) + 26 * claws(t) * S(6 * t)), hands(20 * claws(t) * S(6 * t))), 130)
            # threat: rises to its full height, back arched so that the ridge stands up, body swung to show the side, claws spread
            gape = keyed([(0, jaw(20)), (.30, jaw(34)), (.62, jaw(36)), (.72, jaw(6)), (.82, jaw(20)), (1, jaw(20))])
            self.put("display", 3.4, lambda t: add(s(.02 + .015 * S(2 * t), (.10, -.08)), body(-9 + 2 * S(2 * t), 14 * S(t), 5 * S(t)), gape(t), neck(12, 12 + 3 * S(2 * t), -9 * S(t), -13 * S(t), 5 * S(t)), arms(30 + 5 * S(2 * t), 30 + 8 * S(2 * t), 4), hands(-14), tail(8, 14, t + .4)), 44)
            k = keyed([(0, s(0)), (.14, add(s(-.06), neck(20, 6), body(10), arms(-4))), (.32, add(s(.01, (.08, -.06)), neck(-10, -12), body(-12), jaw(42), arms(24, 22, 6), tail(6))),
                       (.74, add(s(.01, (.08, -.06)), neck(-12, -12, 0, 0), body(-12), jaw(38), arms(24, 22, 6), tail(6))), (.86, add(s(-.02), neck(4, 0), body(-2), jaw(8))), (1, s(0))])
            self.put("call", 2.8, lambda t: add(k(t), jaw(3 * S(15 * t) * wave(t, .28, .78)), neck(1.0 * S(15 * t) * wave(t, .28, .78), 0, 8 * S(t) * wave(t, .3, .76), 8 * S(t) * wave(t, .3, .76)), tail(0, 4, t)), 52, False)
            # "track": the walk with the neck let down along the way it goes and the snout just over the ground; it sweeps from side to side across the prints and draws the air in short bursts
            L, walk = self.poses["walk"]; n = 4; k3 = lambda t: S(t)
            self.put("track", L * n, lambda t: add(walk(n * t % 1), s(-.09, (.03, -.02)), body(15), arms(22, 26, 10), neck(23, -4, 9 * k3(t), 9 * k3(t), 5 * k3(t)), {"head": [-2 + 2.2 * max(0, S(6 * n * t)) * (S(t * 2) > -.2), 0, 0]}, jaw(3 + 2 * max(0, S(6 * n * t))), tail(-7, 3, t)), 20 * n)
            # "sniff": stands over one print, reads it from heel to toe, blows, lifts the head and looks along the way the feet point
            k4 = keyed([(0, neck()), (.10, neck(26, -8)), (.20, neck(30, -2, 4, 5)), (.30, neck(24, -10, -4, -5)), (.40, neck(30, -2, 2, 2)), (.50, neck(27, -5)), (.60, neck(-10, -4)), (.70, neck(-12, -4, 8, 12)), (.80, neck(-12, -4, -8, -12)), (.90, neck(-6, -2)), (1, neck())])
            low = lambda t: wave(t, .02, .60)
            self.put("sniff", 4.0, lambda t: add(s(-.11 * low(t)), body(17 * low(t)), k4(t), neck(0, 2.4 * max(0, S(22 * t)) * (.12 < t < .5)), jaw(4 * max(0, S(22 * t)) * (.12 < t < .5) + 5 * wave(t, .5, .62)), arms(22 * low(t), 26 * low(t), 3), tail(-8 * low(t), 4, t)), 80)
    return Megalo(sp)


class Coat(T67.Coat):
    """forest: the adder of the same English heaths (the male silver with a black zigzag, the female brown with a dark brown one, dark streak behind a copper eye); desert: a cheetah (tawny with solid round spots,
    white below, a black tear line from the eye to the mouth, rings on the end of the tail); tundra: a razorbill (black above and on the head, white below with a sharp edge, fine white line from the eye to the snout and a white bar across it)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(22, 22, 24), (74, 74, 72), (104, 104, 99), (130, 130, 122), (154, 153, 142), (180, 178, 164), (206, 203, 188)],
            ("forest", 0): [(54, 34, 24), (88, 60, 42), (116, 82, 57), (138, 101, 72), (158, 121, 90), (182, 149, 117), (206, 178, 146)],
            ("desert", 1): [(34, 25, 20), (120, 80, 42), (160, 112, 60), (188, 138, 78), (206, 160, 100), (228, 198, 150), (244, 232, 208)],
            ("desert", 0): [(62, 48, 38), (130, 102, 70), (162, 132, 94), (182, 153, 114), (198, 172, 134), (218, 200, 168), (236, 226, 206)],
            ("arctic", 1): [(20, 20, 23), (32, 32, 36), (42, 42, 47), (54, 53, 57), (74, 72, 74), (196, 196, 192), (240, 239, 232)],
            ("arctic", 0): [(46, 42, 42), (64, 58, 57), (78, 71, 69), (92, 84, 80), (112, 104, 99), (190, 184, 174), (222, 217, 206)]}
    # horny scales on the head, eye
    HEADC = {("forest", 1): ((92, 92, 88), (190, 84, 44)), ("forest", 0): ((104, 74, 52), (184, 92, 50)), ("desert", 1): ((150, 106, 62), (206, 146, 56)), ("desert", 0): ((146, 120, 88), (188, 142, 72)),
             ("arctic", 1): ((58, 58, 64), (122, 84, 52)), ("arctic", 0): ((88, 82, 80), (132, 98, 66))}
    TONE_C = dict(forest=[(0, 6), (.18, 5.7), (.34, 5.2), (.58, 4.7), (.82, 4.2), (1, 3.8)], desert=[(0, 6), (.20, 5.9), (.32, 5.2), (.46, 4.1), (.66, 3.3), (.85, 2.6), (1, 2.0)], arctic=[(0, 6), (.40, 5.9), (1, 1.8)])

    def marks(self, s, v, x, y, z): return 0

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .85; dark = self.ramp[0]
        if self.v == "forest":                                                                                       # one zigzag from the nape to the tip of the tail, a row of blots in its gaps on the flank
            p = 11.0; w = (s + 200) % p / p; tri = abs(2 * w - 1); lo = interp([(-119, .20), (-75, .46), (-40, .64), (0, .71), (60, .66)], s)
            if v > lo + .36 * tri + .05 * n: return mix(col, dark, .92 * k)
            if -50 < s < 34 and part != "neck" and math.hypot((w - .5) * p, (v - lo + .10) * 26) < 2.3 + 1.2 * n and tri < .5: return col
            if -60 < s < 36 and part != "neck" and math.hypot(min(w, 1 - w) * p, (v - lo + .10) * 24) < 2.5 + n: return mix(col, dark, .70 * k)
            return col
        if self.v == "desert":
            if s < -72:                                                                                             # rings, then a white tip
                i = math.floor((s + 119) / 6.6); a = (s + 119) % 6.6
                if s < -112: return mix(col, self.ramp[6], .8)
                if s < -86: return mix(col, dark, .88 * k) if a < 3.5 else col
            if v < .24 + .06 * n: return col
            g = 5.0 if part != "neck" else 4.0; q = s / g + .5 * (math.floor(y / g) % 2); i, j = math.floor(q), math.floor(y / g); side = 1 if x > 0 else 0
            cx, cy = .5 + .34 * (rnd(i, j, 4 + side) - .5), .5 + .34 * (rnd(i, j, 6 + side) - .5); r = (.30 + .12 * rnd(i, j, 8 + side)) * interp([(.24, .6), (.5, 1), (1, 1)], v)
            return mix(col, dark, .90 * k) if math.hypot(q % 1 - cx, y / g % 1 - cy) < r else col
        edge = interp([(-119, -.1), (-80, .10), (-50, .30), (-20, .40), (12, .46), (30, .50), (36, .66), (43, 1.05 if m else .74)], s) if part != "neck" else (.30 if m else .46) + (0 if s > 40 else .16 * (40 - s) / 10)
        if v > edge + .03 * n: return mul(mix(self.ramp[2], self.ramp[1], .5 + n), 1.12 if rnd(math.floor(s / 3), math.floor(y / 2), 5) < .10 else 1)
        return mul(self.ramp[6], .93 + .07 * min(1, v / .4)) if v < edge - .05 else self.ramp[5]

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 9, tip at 40"""
        m = self.male; k = 1 if m else .85; dark = self.ramp[0]; n = vnoise(x, y, z, 5, 3) - .5
        if self.v == "forest":
            if part == "jaw": return mix(col, dark, .7 * k) if (z + 1) % 6 < 1.6 and v > .2 else col                    # barred lips
            if z < 8 and abs(y - 2.2 + .15 * (8 - z)) < 1.7: return mix(col, dark, .90 * k)                            # streak behind the eye
            return mix(col, dark, .85 * k) if y > 5 and abs(x - .55 * (13 - z)) < 1.5 and z < 13 else mix(col, dark, .4 * k) if z > 33 else col      # the V on the crown
        if self.v == "desert":
            if part == "head" and 9 < z < 27 and abs(y - interp([(9, .8), (14, -2.2), (20, -5.4), (27, -8.2)], z)) < 1.35: return mix(col, dark, .92 * k)      # tear line
            if part == "jaw" or y < -3.5: return mix(col, self.ramp[6], .75)
            if z > 33: return mix(col, dark, .75 * k)
            return mix(col, dark, .80 * k) if y > 1 and (z < 6 or z > 13) and rnd(math.floor(z / 3), math.floor(y / 3), 12) < .28 and math.hypot(z % 3 - 1.5, y % 3 - 1.5) < 1.2 else col
        blk = mul(mix(self.ramp[2], self.ramp[1], .5 + n), 1)
        if part == "head" and 12.5 < z < 30 and abs(y - interp([(12, 4.6), (30, 1.8)], z)) < .62: return self.ramp[6]                                        # white line from the eye forwards
        if abs(z - 31.5 - .10 * (y + 6)) < .6 and y > -13: return self.ramp[6]                                              # bar across the snout
        if not m and (part == "jaw" and z < 20 or part == "head" and y < -2 and z < 6): return mix(self.ramp[5], blk, .25)     # pale throat, as in winter
        return mul(blk, .85) if z > 30 else blk

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            col = self.overlay(T(interp(self.TONE_C[self.v], v)), s, v, x, y, z, part)
            return mul(col, .84) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .85; n = vnoise(x, y, z, 5, 2) - .5; dark = self.ramp[0]
        if self.v == "forest":
            col = T((4.8 if inner else interp([(4, 3.0), (20, 4.2), (50, 4.6)], y)) + n)
            return mix(col, dark, .62 * k) if not inner and c.role in ("thigh", "shin") and abs((y + .5 * z + 1.6 * n) % 7.5 - 3.7) < interp([(8, .7), (30, 1.2), (52, 1.5)], y) and y > 8 else mix(col, dark, .5) if c.role == "toe" else col
        if self.v == "desert":
            col = T((5.6 if inner else interp([(0, 4.6), (16, 4.2), (50, 3.3)], y)) + n)
            if inner or c.role in ("foot", "toe") and y < 6: return col
            g = 4.2; q = z / g + .5 * (math.floor(y / g) % 2); a, b = math.floor(q), math.floor(y / g)
            return mix(col, dark, .88 * k) if math.hypot(q % 1 - .5 - .3 * (rnd(a, b, 3) - .5), y / g % 1 - .5) < (.36 if c.role == "thigh" else .28) else col
        if c.role == "thigh": return self.ramp[6] if y < 36 + 6 * n or inner else T(1.8 + n)
        if c.role == "arm": return T((3.2 if inner else 1.8) + n)
        return mul(self.ramp[6], .95) if c.role == "shin" and y > 21 + 4 * n else T(2.4 if c.role == "toe" else 3.0, .5)
