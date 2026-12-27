"""InGen Genes, new dinosaur no. 65 - Herrerasaurus ischigualastensis. Few sharp blocks. Head after the drawing of the skull (herrera_head.py).
Measured on the skeletal drawing of Sereno & Novas (Sereno 1993, fig. 16) and the bone lengths printed there, only to take measurements: 4.8 m, hips 1.15 m high, skull 0.56 m. 1 model pixel = 2.8 cm (2.67 cm on the drawing).
Identity: a long box of a head on a short slim neck, long hands with three hooked fingers and two stubs, a body deep at the hips (the pubis points backwards and ends in a big boot) and narrow, short thick thighs, a stiff tail end.
Fact: Ischigualasto Formation, San Juan, Argentina, about 231 million years ago, forest and rivers under volcanoes, among the first dinosaurs known; the hand is longer than the upper arm and made to grasp and rake (Sereno 1993);
the middle of the lower jaw slides, to hold what struggles; healed bites in the skull, probably from its own kind (Sereno & Novas 1993); the ring of its eye fits short spells of activity by day and by night
(Schmitz & Motani 2011); droppings full of bone. 200 to 350 kg.
Hypothesis: that hands and jaws worked together on prey. Guess: lifting it over a fence and carrying it off, and the colours (three animals of Argentina: red tegu, ocelot, black-chested buzzard-eagle)."""
from kit67 import *
from skin import *
import trex as T67
import herrera_head as CH
SP, HIP, SCALE = "herrerasaurus", 43.87, .4476
SHUT = (0, 0, 0); SHUTX = 1.0; PITCH = 8
SHOW = ("walk", "snatch", "attack"); LABEL = dict(snatch="rouba por cima da cerca", clutch="leva a presa nos braços", attack="mordida com a mandíbula que dobra", display="ameaça", run="corre")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 1, 3), ("minecraft:leather", 1, 2)], guide="desert",
    parts=dict(skull=6, jaw=6, tooth=7, claw=6, spine=5, ribcage=4, pelvis=5, tail=3, hindlimb=4, forelimb=5, egg=2),
    java=["size(4.8, 1.35, 0.95, 0.85, 0.65)", "body(210, 8.8, 12)", "egg(EggSize.MEDIUM, 8400, 0xA06A4C, 0xE2CBAA)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.CATHEMERAL, 36, 28, Defense.FIGHT)", "strike(6, 18)", "famousFor(SourceType.BONE)", "snatches()", "scars()", "noses(4.6)"],
    pt=("Herrerassauro", "Triássico Superior · Carnívoro", "Um dos primeiros dinossauros. Estica os braços por cima da cerca e rouba os bichos do curral.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Herrerasaurus", "Late Triassic · Carnivore", "One of the first dinosaurs. Reaches over the fence with its long arms and steals livestock.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.88, .80, .64, .15, .05, .024, 0, 3.6, 30), run=(.40, .98, .40, .28, .09, .038, 5, 2.4, 42), stalk=(1.4, .80, .73, .14, .20, .006, 5, 2, 22),
             t=1.15, tail=(.8, .8, .55, .35), wave=4.5, strike="snap")
# z, y, up, down, half width; the hip joint is at 40
ST = dict(t6=(-100, 44.3, .5, .5, .5), t5=(-74, 46.0, 1.1, 1.1, .95), t4=(-48, 44.3, 2.0, 2.2, 1.7), t3=(-31, 43.7, 2.4, 4.8, 2.4), t2=(-18.7, 43.5, 2.8, 8.2, 3.3), t1=(-9, 43.5, 3.6, 13.0, 4.2),
          h1=(1, 43.4, 4.3, 19.4, 4.8), b1=(16, 42.6, 4.5, 18.0, 5.5), b2=(26, 41.7, 3.6, 14.8, 5.2), b3=(34, 40.6, 2.6, 11.0, 4.2))
NK = dict(n0=(30, 41.2, 3.0, 11.2, 4.4), n1=(42.0, 41.6, 2.5, 6.2, 3.5), n2=(50.4, 45.0, 2.4, 4.2, 3.0))
PIV = dict(body=(0, 40), tail_1=(-8, 42.5), tail_2=(-18.7, 43.0), tail_3=(-31, 43.5), tail_4=(-48, 44.2), neck_1=(32, 39.6), neck_2=(42.4, 41.2), head=(51.4, 46.2))


def build(hip=HIP):
    m = D.Model(SP, 1.9, shadow=.8); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 10, 5), (4.9, -4.6, 29.8), (-40, 8, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=0)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=3)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2))])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """upper arm 175 mm, forearm 153, hand longer than either: three fingers with hooked claws, the outer two only stubs"""
    m.add(f"{s}_arm", "body", (k * 4.6, -8.4, 33.2), (30, 0, k * 5), [box(f"{s}_upper", (3, 11, 4), (k * .4, -4.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .5, -9.6, 0), (-84, 0, 0), [box(f"{s}_lower", (2, 9, 3), (0, -3.6, 0), (0, 0, 0), "arm", .15)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -8.2, 0), (26, 0, 0), [box(f"{s}_palm", (2, 4, 4), (0, -1.6, 0), (0, 0, 0), "arm", .05),
        box(f"{s}_f4", (1, 2, 1), (k * .5, -4.0, -1.9), (24, 0, k * 6), "arm", -.05),
        *[c for i, (z, a, n) in enumerate(((1.7, -18, 3), (.5, -4, 5), (-.8, 8, 5))) for c in (
            box(f"{s}_f{i + 1}", (1, n, 1), (k * .2, -3.1 - n / 2, z - a * .03), (a, 0, k * 4), "arm", .12), box(f"{s}_c{i + 1}", (1, 3, 1), (-k * .3, -4.2 - n, z - a * .075 - .3), (a + 22, 0, k * 14), "claw", .04))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 3.7, hip, 0), (-37, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -6), (5.0, 6.4, 2.9), (6.2, 6.2, 3.2), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .7, k * .3), **q),
        *loft(f"{s}_th2", (0, -6), (0, -20.0), (6.2, 5.8, 3.1), (2.7, 2.9, 2.1), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .3, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -20.0, 0), (66, 0, 0), [box(f"{s}_calf", (4, 11, 6), (k * .2, -3.6, -.8), (4, 0, 0), "shin", -.1), box(f"{s}_shank", (3, 15, 3), (k * .2, -11.4, 0), (0, 0, 0), "shin", .1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -18.3, 0), (-48, 0, 0), [box(f"{s}_meta", (3, 10, 3), (k * .1, -4.4, 0), (0, 0, 0), "foot", .1)])
    t = [box(f"{s}_pad", (4, 3, 5), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 1.6, 20, 5), ("4", k * 1.6, -22, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.6, 0), (0, ya, 0), "toe", 0), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + .9) + (0, -1.9, 0), (0, ya, 0), "claw", .02)]
    t += [box(f"{s}_hallux", (1, 2, 4), (-k * 2.0, .4, -.6), (24, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -9.4, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """hands and jaws work together: it seizes with both, the lower jaw bends round what it holds"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    hands = lambda a=0: {"l_hand": [a, 0, 0], "r_hand": [a, 0, 0]}
    dent = lambda a=0: {"dent": [-a, 0, 0]}                                              # positive: the front of the lower jaw bends up round the prey
    grip = lambda k=1: add(jaw(17 * k), dent(15 * k))

    class Herrera(A.Maker):
        def put(self, name, length, pose, n=16, loop=True):
            self.__dict__.setdefault("poses", {})[name] = (length, pose); super().put(name, length, lambda t: add(dent(), pose(t)), n, loop)

        def attack(self):                                                               # rakes the prey in with both hands, the jaws close on tick 6, the lower jaw bends and saws while the hands pull
            s, arms, tail = self.stand, self.arms, self.tail; T = .95
            k = [(0, s(0)), (.17, add(s(-.02, (-.06, .05)), neck(-16, 10), body(-9), jaw(38), dent(-5), arms(52, 24, 34), hands(-20), tail(-3))),
                 (.316, add(s(-.09, (.22, -.13)), neck(22, -8), body(10), grip(), arms(56, -2, 44), hands(26), tail(-1))),
                 (.44, add(s(-.08, (.18, -.12)), neck(12, 0, 8, 10, 10), body(3), grip(.8), dent(4), arms(16, -4, 6), hands(44), tail(1, -6))),
                 (.56, add(s(-.07, (.13, -.09)), neck(14, 0, -8, -10, -10), body(4), grip(), arms(20, -4, 10), hands(44), tail(2, 5))),
                 (.70, add(s(-.05, (.08, -.05)), neck(2, 2), body(-2), grip(.8), arms(6, 0, 0), hands(40), tail(-1))), (1, s(0))]
            self.put("attack", T, keyed(k), 30, False); self.hit = .316 * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: scans, then brings the hands up and scrapes the claws against each other, works the loose jaw as if to seat it
            look = keyed([(0, neck()), (.04, neck()), (.09, neck(-6, 2, 14, 26, 4)), (.20, neck(-6, 2, 14, 26, 4)), (.25, neck(-4, 2, -12, -24, -4)), (.38, neck(-4, 2, -12, -24, -4)), (.45, neck(12, 14)), (.66, neck(12, 14)), (.74, neck(-6, -8)), (.88, neck(-6, -8)), (1, neck())])
            up = keyed([(a, {"w": [b, 0, 0]}) for a, b in ((0, 0), (.42, 0), (.49, 1), (.64, 1), (.71, 0), (1, 0))]); rub = lambda t: S(12 * t) if .47 < t < .66 else 0
            work = lambda t: wave(t, .74, .81) + wave(t, .81, .88)
            self.put("idle", 11.0, lambda t: add(s(-.02 + .012 * S(2 * t)), body(0, 0, 1.4 * S(t)), breathe(4 * t), look(t), jaw(14 * work(t)), dent(16 * wave(t, .755, .80) + 16 * wave(t, .83, .87)), tail(0, w * 1.4, t),
                                                 arms(26 * up(t)["w"][0] + 2 * S(2 * t), -7 * up(t)["w"][0], -14 * up(t)["w"][0]), {"l_hand": [18 * up(t)["w"][0] + 14 * rub(t), 0, 0], "r_hand": [18 * up(t)["w"][0] - 14 * rub(t), 0, 0]}), 132)
            # threat: chest up, long arms thrown wide with the claws spread, jaws open, sways from one foot to the other
            self.put("display", 3.4, lambda t: add(s(.01 + .016 * S(2 * t), (.09, -.07)), body(-15 + 2 * S(2 * t), 6 * S(t), 4 * S(t)), neck(-2, 16 + 3 * S(2 * t), 5 * S(t), 9 * S(t), 5 * S(t + .2)), jaw(30 + 5 * S(4 * t)), dent(-4 + 5 * S(4 * t)),
                                                   arms(62 + 6 * S(2 * t), 40 + 7 * S(2 * t + .2), 30), hands(-16 + 14 * S(4 * t)), tail(9, 11, t + .4)), 52)
            k = keyed([(0, s(0)), (.16, add(s(-.04), neck(12, 8), body(6), jaw(4), arms(-6), tail(-3))), (.32, add(s(.01), neck(-18, -12), body(-9), jaw(32), arms(16, 12), tail(5))), (.72, add(s(.01), neck(-14, -14), body(-7), jaw(28), arms(14, 14), tail(4))), (.86, add(s(-.01), neck(2, 0), jaw(8))), (1, s(0))])
            rasp = lambda t: wave(t, .28, .80)
            self.put("call", 2.0, lambda t: add(k(t), jaw(4 * S(12 * t) * rasp(t)), dent(5 * S(12 * t + .3) * rasp(t)), neck(.8 * S(12 * t) * rasp(t)), tail(0, 4, t)), 48, False)
            # rivals bite each other in the face (the holes in the skull)
            g = lambda y, r: add(s(-.08, (.22, -.14)), neck(10, -6, 5 + y, 8 + y, 24 + r), body(4, y * .4, r * .2), grip(1.15), arms(40, 18, 24), hands(10), tail(0, -y))
            self.put("headbutt", 1.6, keyed([(0, s(0)), (.13, add(s(-.03, (-.06, .05)), neck(-14, 0, 0, 0, 10), body(-8), jaw(32), arms(46, 26, 26), tail(3))), (.25, g(0, 0)), (.40, g(9, 10)), (.54, g(-11, -8)), (.67, g(8, 9)),
                                             (.80, add(s(-.04, (.06, -.04)), neck(-8, 0, 0, 0, 8), body(-6), jaw(26), arms(26, 18, 10))), (1, s(0))]), 44, False)
            # "snatch": rears up at the fence, stretches both arms over it, closes hands and jaws on the back of the prey, tries the hold, heaves it up over the rail and draws back two steps
            hold = add(s(.0), body(-20), neck(16, 22), grip(.9), arms(30, 9, 6), hands(24), tail(9)); self.hold = hold
            rear = add(s(.02, (.10, -.12)), body(-28), neck(4, 20), jaw(14), arms(78, 18, 34), hands(-16), tail(14))
            over = lambda y=0, d=0: add(s(.01, (.14, -.16)), body(-21 + d), neck(40, 14, y * .5, y, y * .6), grip(), arms(74, 8, 52), hands(20 + d), tail(9, -y * .5))
            high = lambda y=0: add(s(.03, (.12, -.14)), body(-36), neck(26, 26, y * .5, y, y * .5), grip(), arms(82, 8, 30), hands(26), tail(17, -y * .5))
            st = lambda a, b, p, up=0: add(self.L.solve(self.L.z0 + a * self.H, self.L.y0 + max(0, up) * self.H, -10, 0, p * self.H), self.R.solve(self.R.z0 + b * self.H, self.R.y0 + max(0, -up) * self.H, -10, 0, p * self.H), {"root": [0, p * self.H, 0]})
            back = lambda a, b, u: add(st(a, b, .01, u), body(-30), neck(22, 25), grip(), arms(62, 8, 20), hands(26), tail(14))
            k2 = keyed([(0, s(0)), (.13, rear), (.20, add(rear, neck(-3, 4), jaw(10), arms(4, 6, 4))), (.30, over()), (.37, over(9, 2)), (.44, over(-9, 2)), (.50, over(5, 3)), (.63, high()), (.69, high(8)), (.74, high(-4)),
                        (.79, back(.05, -.14, .10)), (.84, back(-.04, .02, 0)), (.89, back(.08, -.06, -.10)), (.94, add(hold, body(-4))), (1, hold)])
            strain = lambda t: wave(t, .30, .64)
            self.put("snatch", 3.8, lambda t: add(k2(t), neck(.7 * S(34 * t) * strain(t), 0, 0, 1.6 * S(19 * t) * strain(t)), arms(1.2 * S(34 * t + .2) * strain(t))), 76, False)
            # "carry": walks upright on its load, held against the chest
            L, walk = self.poses["walk"]; self.put("carry", L, lambda t: add(walk(t), {b: v for b, v in hold.items() if b[2:] not in ("thigh", "shin", "foot", "toe") and b != "root"}, body(.8 * S(2 * t)), arms(1.6 * S(2 * t))), 20)
            # "lay": sets it down, leans on it with both hands, bites and tears once
            a = s(-.16, (.20, -.13)); r = self.reach(a, 44, 9, 17); down = add(a, r, dent(15), arms(26, 7, 40), hands(8), tail(-7)); r2 = self.reach(a, 50, 5, 12)
            k3 = keyed([(0, hold), (.16, add(s(-.06, (.10, -.08)), body(-8), neck(20, 22), grip(), arms(34, 9, 20), hands(20), tail(4))), (.34, down), (.46, down), (.54, add(a, r, neck(-20, -6), jaw(20), arms(26, 7, 40), hands(8), tail(-5))),
                        (.62, add(a, r2, dent(12), arms(26, 7, 40), hands(8), tail(-8))), (.70, add(a, r2, neck(0, 0, 9, 12, 10), dent(12), arms(26, 7, 40), hands(8), tail(-7, -6))), (.78, add(a, r2, neck(0, 0, -9, -12, -10), dent(12), arms(26, 7, 40), hands(8), tail(-7, 6))),
                        (.88, add(s(-.08, (.10, -.08)), body(2), neck(-2, -6), jaw(10), arms(20, 4, 20))), (1, s(0))])
            self.put("lay", 3.0, k3, 60, False)
    return Herrera(sp)


class Coat(T67.Coat):
    """desert: the red tegu of the dry Argentine west (brick red male, dun female, dark crossbands edged with rows of cream beads, dark jowls); forest: an ocelot (tawny, long open blotches in chains along the flank, stripes down
    the neck, white below, ringed tail, two dark lines on the cheek); tundra: the black-chested buzzard-eagle of the Andes (slate grey back, black breast, white belly with fine bars, dark tail with a pale end, yellow feet)"""
    HIP = 40; TRUNK = sorted(ST.values()); NECK = list(NK.values()); scar = 0
    RAMP = {("desert", 1): [(36, 22, 20), (96, 42, 32), (132, 56, 40), (160, 74, 50), (182, 98, 66), (206, 140, 100), (228, 188, 146)],
            ("desert", 0): [(44, 36, 30), (92, 72, 54), (120, 96, 72), (142, 116, 88), (164, 138, 106), (190, 166, 132), (214, 196, 164)],
            ("forest", 1): [(30, 22, 18), (116, 78, 44), (148, 102, 58), (174, 126, 74), (196, 152, 98), (220, 190, 146), (240, 228, 204)],
            ("forest", 0): [(40, 34, 30), (108, 92, 70), (132, 114, 88), (152, 134, 106), (174, 156, 128), (200, 186, 160), (226, 218, 200)],
            ("arctic", 1): [(24, 27, 33), (58, 68, 82), (78, 90, 104), (100, 112, 126), (134, 144, 154), (190, 196, 200), (238, 238, 234)],
            ("arctic", 0): [(38, 36, 38), (76, 74, 76), (96, 93, 94), (116, 112, 112), (142, 137, 134), (184, 178, 172), (222, 216, 206)]}
    # skin over the brow, eye
    HEADC = {("desert", 1): ((120, 52, 40), (206, 130, 50)), ("desert", 0): ((110, 88, 68), (186, 128, 66)), ("forest", 1): ((132, 96, 64), (198, 162, 74)), ("forest", 0): ((120, 104, 84), (176, 148, 86)),
             ("arctic", 1): ((84, 92, 104), (206, 150, 62)), ("arctic", 0): ((98, 94, 94), (178, 132, 76))}
    TONE_C = dict(desert=[(0, 5.6), (.18, 5.2), (.40, 4.2), (.65, 3.4), (.86, 2.8), (1, 2.3)], forest=[(0, 6), (.18, 5.8), (.36, 4.7), (.60, 3.8), (.84, 3.1), (1, 2.5)], arctic=[(0, 6), (.30, 5.8), (.44, 4.2), (.60, 3.1), (.85, 2.6), (1, 2.1)])

    def marks(self, s, v, x, y, z): return 0

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .68; dark = self.ramp[0]
        if self.v == "desert":
            P = 10.0 if part == "torso" else 8.4; b = (s + 200 + 3.4 * n + 1.6 * math.sin(v * 5)) % P                     # crossbands, each closed behind by a row of beads
            if v < .16: return mix(col, dark, .5 * k) if b < 2.0 and v > .05 else col
            if b < P * .36: return mix(col, dark, (.86 if v > .3 else .66) * k)
            if P * .36 + .1 < b < P * .36 + 1.7 and math.floor(y / 1.4) % 2 == 0: return mix(col, (238, 214, 172), .82 if m else .66)
            return col
        if self.v == "forest":
            if part == "tail" and s < -16:                                                                                # rings
                b = (s + 200 + 1.2 * n) % 7.6; return mix(col, dark, .88 * k) if b < 2.7 and v > .12 else col
            if v < .2: return mix(col, dark, .7 * k) if (math.floor(s / 2.4) + math.floor(y / 2)) % 4 == 0 and v > .06 else col
            if part == "neck" or v > .84:                                                                                 # stripes along the neck and the back
                b = (y + (.10 * s if part == "torso" else 0) + 1.2 * n + 200) % 4.2 if v < .84 else abs(x) % 3.0 + 1.2; return mix(col, dark, .85 * k) if b < 1.4 or v > .84 and abs(abs(x) - 1.6) < .7 and (s + 200) % 7 < 5 else col
            g = 5.4; q2 = vnoise(x, y, z, 2.6, 4) - .5; y += 2.6 * q2; s += 3 * q2; r = math.floor((y - .12 * s) / g); u = (s + 4.1 * (r % 3) + 200) / 9.6 % 1 - .5; w = (y - .12 * s) / g % 1 - .5
            d = math.hypot(max(0, abs(u * 9.6) - 2.0), w * g) + .7 * n                                                     # long rings: a dark edge round a richer middle
            return mix(col, dark, .90 * k) if 1.2 < d < 2.15 else mix(col, (158, 96, 46), .5 * k) if d <= 1.2 else col
        # arctic
        if s > 27.5 + 3 * n and part in ("torso", "neck") and v < .86: return mix(col, dark, interp([(27, .75), (32, .92), (44, .82), (52, .7)], s) * (1 if m else .6))      # black breast
        if part == "tail" and s < -30: return mix(col, self.ramp[6], .8) if s < -92 else mix(col, dark, .72 * k)
        if v < .46: return mix(col, self.ramp[3], .75) if (y + 200) % 2.8 < .9 and s < 27 else col                          # fine bars
        return mix(col, self.ramp[5], .34) if rnd(math.floor(s / 1.6), math.floor(y / 2.4), 7) > .86 else mix(col, dark, .35) if (s + 200 + 2 * (math.floor(y / 2.6) % 2)) % 4 < .9 else col

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 11, tip at 40"""
        m = self.male; k = 1 if m else .68; dark = self.ramp[0]
        if self.v == "desert":
            if part == "jaw": return mix(col, dark, .82 * k) if z < 11 and y > -11 else mix(col, dark, .7 * k) if (z + .6 * y) % 6 < 1.7 else col
            if z < 5 and y < -2.6: return mix(col, dark, .8 * k)
            return mix(col, dark, .72 * k) if part == "lip" and math.floor(z / 2) % 3 == 0 else col
        if self.v == "forest":
            if part in ("jaw", "lip"): return mix(col, self.ramp[6], .7)
            for z0, y0, sl in ((8, -1.0, .32), (8, -4.0, .20)):
                if z < 9 and abs(y - (y0 - sl * (8 - z))) < .7: return mix(col, dark, .9 * k)                              # two lines on the cheek
            if (y - EYB) ** 2 + (z - 11) ** 2 < 24 and y < 0: return mix(col, self.ramp[6], .55)
            return mix(col, dark, .8 * k) if y > 2 and x < 4 and z < 26 and abs(x - 2.2) < .6 else mix(col, dark, .6 * k) if part == "head" and z > 27 and y < 1 and (z + 1.5 * y) % 3.4 < .8 else col
        return mix(col, dark, .62 * k) if part == "jaw" and z < 26 else mix(col, self.ramp[4], .35) if z > 30 else col

    def texel(self, bone, c, face, i, j, rw, rh):
        if self.scar: return CH.scars(self, bone, c, face, i, j, rw, rh) if bone in ("head", "jaw", "dent") else None
        if bone in ("head", "jaw", "dent", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            col = self.overlay(T(interp(self.TONE_C[self.v], v)), s, v, x, y, z, part)
            return mul(col, .84) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .68; n = vnoise(x, y, z, 5, 2) - .5; dark = self.ramp[0]
        if self.v == "desert":
            col = T((5.0 if inner else interp([(0, 3.4), (16, 3.5), (46, 3.1)], y)) + n)
            if inner: return col
            b = (y + .5 * z + 2 * n + 200) % (6.4 if c.role == "thigh" else 4.6)
            return mix(col, dark, .74 * k) if b < 1.8 else mix(col, (238, 214, 172), .7) if c.role == "thigh" and b < 3.0 and math.floor(z / 1.4) % 2 == 0 else col
        if self.v == "forest":
            col = T((5.4 if inner else interp([(0, 4.4), (16, 4.0), (46, 3.7)], y)) + n)
            if inner or c.role in ("foot", "toe"): return col
            g = 4.8 if c.role == "thigh" else 3.4; q2 = vnoise(x, y, z, 2.4, 4) - .5; y += 2.4 * q2; z += 2.4 * q2; q = z / g + .5 * (math.floor(y / g) % 2); d = math.hypot(q % 1 - .5, y / g % 1 - .5)
            return mix(col, dark, .86 * k) if d < .27 else col
        col = T((4.6 if inner else interp([(0, 3.6), (18, 3.6), (46, 2.8)], y)) + n)
        if c.role in ("foot", "toe") or c.role == "shin" and y < 11 + 3 * n: return mix(col, (212, 170, 72), .62 if self.male else .36)      # yellow feet
        return mix(col, self.ramp[6], .5) if c.role in ("thigh", "shin") and not inner and (y + 200) % 3.2 < .9 else mix(col, dark, .45 * k) if c.role == "arm" else col


EYB = CH.EY
