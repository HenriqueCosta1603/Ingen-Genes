"""InGen Genes, new dinosaur no. 51 - Torvosaurus gurneyi. Few sharp blocks. Head after the skull (torvo_head.py).
Outline laid over a public domain (CC0) silhouette by Jagged Fang Designs on phylopic.org, only to take measurements: 10 m, back 2.7 m high, skull 1.2 m. 1 model pixel = 5 cm.
Identity: the largest hunter of Jurassic Portugal: a long, low, heavy body on short legs, a long narrow snout with a kink over the nostrils and very long blade teeth, short arms as thick as a man's waist
with a huge claw on the thumb, a tail that is tall and stiff at the root. Against the Allosaurus: longer snout with low horns, shorter and thicker forearms, lower and heavier; against the Daspletosaurus: three
fingers and real arms, a longer, lower head.
Fact: T. gurneyi, Lourinha, Portugal, about 10 m and 4 to 5 t, with a clutch of eggs and embryos beside it in the same rocks (Hendrickx & Mateus 2014; Araujo et al. 2013); T. tanneri, Colorado, Wyoming and Utah, 9 m;
both about 150 million years old; forearm less than half of the upper arm (Galton & Jensen 1979; Britt 1991); large tooth marks on bones of giants at Mygatt-Moore fit it or the Saurophaganax (Drumheller et al. 2020).
Hypothesis: that it was built to open and take apart the bodies of giants, and that smaller hunters lived on what it left.
Guess: that it tossed pieces aside, how it used the arms for it, and the colours (thylacine, lappet-faced vulture, bearded vulture)."""
from kit67 import *
from skin import *
import trex as T67
import torvo_head as CH
SP, HIP, SCALE = "torvosaurus", 44.0, .8
SHUT = (0, 0, 0); SHUTX = 1.0; PITCH = 12
SHOW = ("walk", "attack", "rip"); LABEL = dict(attack="mordida", rip="abre a carcaça", hook="segura a presa", cling="agarra no flanco", display="ameaça")
INFO = dict(clade="THEROPOD", regions=["forest"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="forest",
    parts=dict(skull=4, jaw=5, tooth=8, claw=6, spine=5, ribcage=4, pelvis=5, tail=4, hindlimb=4, forelimb=5, egg=3),
    java=["size(10.0, 2.7, 2.0, 0.95, 0.95)", "body(4000, 7.2, 24)", "egg(EggSize.LARGE, 14000, 0x4A3826, 0xCDBB98)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 40, 30, Defense.FIGHT)", "strike(7, 23)", "famousFor(SourceType.EGG)", "hooks(2.8, 2.5)", "rips(3.3)"],
    pt=("Torvossauro", "Jurássico Sup. · Carnívoro", "Abre carcaças de gigantes com as garras do polegar e joga pedaços, que os pequenos comem.\n\nDNA: Floresta. O ovo fóssil é 3x mais provável de ser dele."),
    en=("Torvosaurus", "Late Jurassic · Carnivore", "Rips giants open with its thumb claws and flings pieces that small hunters eat.\n\nDNA: Forest. Fossil eggs are 3x more likely to be its own."))
CYCLE = dict(walk=(1.5, .80, .67, .13, .04, .024, 0, 4, 30), run=(.78, .94, .45, .22, .08, .032, 5, 2.5, 40), stalk=(1.9, .78, .74, .12, .14, .006, 4, 2, 22),
             t=1.45, tail=(.7, .8, .85, .85), wave=4, strike="clamp")
# z, y, up, down, half width; the first third of the tail is tall and narrow over its long spines
ST = dict(t6=(-125, 39.6, .7, .7, .7), t5=(-105, 41.8, 1.5, 1.4, 1.3), t4=(-81, 43.4, 3.0, 2.9, 2.2), t3=(-56, 44.0, 6.2, 5.0, 3.4), t2=(-33, 44.2, 8.4, 8.8, 5.2), t1=(-12, 44.2, 9.2, 13.0, 7.2),
          h1=(3, 44.2, 9.4, 17.0, 8.2), b1=(16, 44.2, 8.8, 17.6, 9.4), b2=(27, 44.4, 7.4, 16.2, 8.8), b3=(35, 45.2, 5.8, 12.6, 6.6))
NK = dict(n0=(31, 46.0, 4.8, 13.0, 7.4), n1=(41, 48.6, 6.2, 11.2, 6.3), n2=(50, 52.2, 5.8, 9.4, 5.8))
PIV = dict(body=(0, 44), tail_1=(-11, 44.0), tail_2=(-33, 43.6), tail_3=(-56, 43.2), tail_4=(-81, 43.2), neck_1=(34, 47.0), neck_2=(41.5, 49.4), head=(50.6, 53.4))


def build(hip=HIP):
    m = D.Model(SP, 3.8, shadow=1.7); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 13, 7), (8.0, -2.8, 29.0), (-34, 6, 0), "torso")])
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
    """short, and thicker than on any other hunter of its size; the forearm half as long as the upper arm; three fingers, the thumb with a claw as long as the whole hand"""
    m.add(f"{s}_arm", "body", (k * 6.9, -7.6, 34), (30, 0, k * 5), [box(f"{s}_upper", (5, 11, 6), (k * .6, -3.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .9, -8.2, 0), (-72, 0, 0), [box(f"{s}_lower", (4, 6, 5), (0, -1.9, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.2, 0), (30, 0, 0), [box(f"{s}_palm", (3, 4, 5), (0, -1.2, 0), (0, 0, 0), "arm"),
        box(f"{s}_f0", (2, 3, 2), (-k * .5, -3.2, 2.2), (-26, 0, k * 14), "arm"), box(f"{s}_c0", (2, 4, 2), (-k * 1.2, -5.9, 3.3), (0, 0, k * 24), "claw", .08), box(f"{s}_c0b", (1, 4, 2), (-k * 2.5, -8.8, 2.6), (30, 0, k * 32), "claw"),
        *[c for i, (z, a, n) in enumerate(((.2, 4, 4), (-1.7, 16, 3))) for c in (
            box(f"{s}_f{i + 1}", (1, n, 1), (k * .5, -2.8 - n / 2, z), (a, 0, k * 4), "arm", .16), box(f"{s}_c{i + 1}", (1, 3, 1), (k * .2, -3.9 - n, z - .4), (a + 20, 0, k * 14), "claw", .06))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 6.0, hip, 0), (-37, 0, 0), [
        *loft(f"{s}_th1", (-1, 6), (0, -6), (7.0, 9.2, 4.3), (9.0, 9.6, 5.0), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.0, k * .5), **q),
        *loft(f"{s}_th2", (0, -6), (0, -19.5), (9.0, 9.2, 4.8), (4.4, 4.6, 3.3), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .5, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -19.5, 0), (66, 0, 0), [box(f"{s}_calf", (6, 12, 10), (k * .3, -3.6, -1.3), (4, 0, 0), "shin"), box(f"{s}_shank", (5, 12, 6), (k * .3, -11.3, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -16.4, 0), (-48, 0, 0), [box(f"{s}_meta", (5, 12, 5), (k * .2, -5.0, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (7, 3, 7), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 10), ("2", -k * 2.6, 18, 7), ("4", k * 2.6, -20, 8)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 4), o + d * (L + 1.2) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 3.0, 1.4, -2.8), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -10.7, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """long blade teeth and thick arms: slices, digs the thumbs in, hauls"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    hands = lambda a=0: {"l_hand": [a, 0, 0], "r_hand": [a, 0, 0]}

    class Torvo(A.Maker):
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
            # "hook": bent over prey that lies under its chest, jaws shut on it, claws in it; heaves back once in every round and shifts the grip of the hands. DinoHook.java measures its place on this clip
            pull = lambda t: wave(t, .28, .82) ** .7
            side = lambda t: S(2 * t) * (1 - pull(t))
            self.put("hook", 1.6, lambda t: add(s(-.15 + .03 * pull(t), (.13, -.10)), body(17 - 6 * pull(t), 3 * side(t), 3 * side(t)), neck(17 - 7 * pull(t), 12 + 5 * pull(t), 5 * side(t), 9 * side(t), 9 * side(t)), jaw(9 + 3 * max(0, S(t + .1))),
                                                  arms(6 - 14 * pull(t), 12 - 6 * pull(t), 26 * pull(t) - 6 * S(t), 6), hands(-14 + 30 * pull(t)), tail(-6 + 1.5 * pull(t), 9, t)), 48)
            # "cling": on the flank of something bigger, upright, chest against it, both hands high in the hide, braced legs that slide along
            self.put("cling", 1.6, lambda t: add(s(-.07 + .02 * S(2 * t), (.16 + .02 * S(t), .04 - .02 * S(t))), body(-20 + 4 * pull(t), 3 * S(t), 4 * S(t)), neck(2 + 6 * pull(t), 10 + 6 * pull(t), 4 * S(t), 6 * S(t), 8 * S(2 * t)), jaw(12 + 4 * max(0, S(t + .1))),
                                                   arms(44 - 12 * pull(t), 10, 44 - 18 * pull(t)), hands(10 + 16 * pull(t)), tail(-12, 12, t)), 48)
            # "rip": opens a big body: snout down on it, both thumbs in, three hauls backwards that rock the whole animal, then the piece comes off, up it goes and is flung to the left. DinoRipGoal.java keeps the same times
            st = s(-.13, (.14, -.10)); grip = add(st, body(12), neck(11, 8), jaw(9), arms(-6, 18, 12), hands(-6), tail(-7))
            haul = add(s(-.12, (-.10, .10)), body(7, 0, 0), neck(9, 15), jaw(7), arms(20, -8, 34), hands(26), tail(-2))
            k2 = keyed([(0, s(0)), (.09, add(s(-.05, (.02, 0)), body(2), neck(-6, 0), jaw(36), arms(20, 24, 12), hands(-12), tail(2))), (.16, add(grip, jaw(16))), (.20, grip),
                        (.29, add(haul, neck(0, 0, 7, 8, 8))), (.36, grip), (.45, add(haul, neck(0, 0, -7, -8, -8))), (.51, grip), (.60, add(haul, body(-2), neck(-2, 2))),
                        (.66, add(s(-.03, (-.12, .10)), body(-9), neck(-10, 2), jaw(7), arms(30, 10, 24), hands(10), tail(6))), (.72, add(s(-.03, (-.08, .07)), body(-6), neck(-6, 6, -14, -18, -8), jaw(8), arms(16, 8, 12), tail(4, 8))),
                        (.78, add(s(-.04, (.02, 0)), body(-4), neck(-9, -4, 20, 24, 12), jaw(34), arms(10, 10, 8), tail(3, -9))), (.86, add(s(-.03), body(0), neck(-3, 0, 8, 10, 4), jaw(6), tail(0, -4))), (1, s(0))])
            self.put("rip", 3.6, lambda t: add(k2(t), neck(0, 0, 0, 1.6 * S(20 * t) * wave(t, .22, .62), 2 * S(20 * t) * wave(t, .22, .62))), 72)
    return Torvo(sp)


class Coat(T67.Coat):
    """three animals that live on what others leave, or did. forest: a thylacine (tawny olive, dark bars only on the rear half and the root of the tail); desert: a lappet-faced vulture (dark brown, bare flesh coloured
    head and neck, pale streaks on the breast, white thighs); tundra: a bearded vulture (slate back with fine pale streaks, rusty cream below and on the head, black mask and beard)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(36, 25, 18), (74, 54, 34), (98, 74, 46), (122, 95, 60), (146, 118, 78), (178, 152, 112), (206, 186, 150)],
            ("forest", 0): [(58, 46, 36), (88, 72, 54), (108, 90, 68), (128, 109, 84), (148, 129, 102), (174, 157, 130), (196, 182, 158)],
            ("desert", 1): [(28, 21, 18), (48, 36, 29), (63, 47, 37), (80, 61, 47), (102, 79, 61), (150, 124, 100), (206, 190, 166)],
            ("desert", 0): [(52, 42, 35), (78, 63, 51), (95, 78, 63), (113, 94, 76), (132, 112, 92), (164, 143, 120), (198, 182, 158)],
            ("arctic", 1): [(24, 25, 29), (42, 44, 50), (55, 57, 64), (72, 74, 80), (98, 98, 101), (176, 142, 108), (216, 180, 138)],
            ("arctic", 0): [(48, 47, 49), (70, 68, 69), (85, 83, 83), (102, 99, 97), (122, 117, 113), (168, 154, 136), (196, 182, 162)]}
    # horn over the eyes and on the snout, eye
    HEADC = {("forest", 1): ((92, 66, 44), (206, 150, 62)), ("forest", 0): ((104, 84, 64), (180, 140, 78)), ("desert", 1): ((132, 104, 84), (150, 100, 58)), ("desert", 0): ((126, 104, 86), (140, 104, 70)),
             ("arctic", 1): ((60, 58, 60), (226, 190, 92)), ("arctic", 0): ((88, 82, 78), (200, 172, 104))}
    SKIN = {1: ((206, 144, 126), (172, 106, 94)), 0: ((184, 148, 128), (156, 120, 102))}                                       # bare head and neck of the vulture, its folds
    RUST = {1: (212, 150, 92), 0: (190, 166, 134)}

    def marks(self, s, v, x, y, z): return 0
    TONE_C = dict(forest=[(0, 5.8), (.18, 5.3), (.34, 4.3), (.58, 3.2), (.82, 2.5), (1, 1.9)], desert=[(0, 4.6), (.20, 4.2), (.38, 3.4), (.60, 2.8), (.85, 2.1), (1, 1.6)], arctic=[(0, 6), (.18, 5.8), (.30, 5.1), (.42, 3.6), (.60, 2.8), (.85, 2.1), (1, 1.6)])

    def flesh(self, x, y, z, a, k=1.0):
        base, fold = self.SKIN[self.male]; n = vnoise(x, y, z, 3, 4)
        return mul(mix(base, fold, (.75 if a % 5 < 1.3 else .15) + .3 * (n - .5)), k * (.94 + .12 * rnd(math.floor(y * 2), math.floor(z * 2), 3)))

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .55; dark = self.ramp[0]
        if self.v == "forest":                                                                                       # bars from the last ribs to the root of the tail, longest over the hip, each one a wedge that hangs from the back
            if part == "neck" or not -50 < s < 25: return col
            w = s + 1.6 * math.sin(y * .33) + 1.4 * n; i = math.floor(w / 5.2); a = w % 5.2; low = interp([(-50, .74), (-30, .50), (-8, .30), (6, .26), (16, .48), (25, .80)], s) + .10 * (rnd(i, 3, 5) - .5)
            if v < low: return col
            half = (.55 + 1.05 * min(1, (v - low) / .4)) * interp([(-50, .6), (-30, 1), (25, .9)], s)
            return mix(col, dark, .84 * k) if abs(a - 2.6) < half else col
        if self.v == "desert":
            if part == "neck" or part == "torso" and s > 34:
                edge = 34 + 5 * (v - .5) + 4 * n                                                                       # ruff of dark skin where the bare neck begins
                return self.flesh(x, y, z, s + 1.2 * math.sin(y * .5), interp([(0, .82), (.3, .92), (.8, 1.06)], v)) if s > edge + 2.4 else mix(col, dark, .6) if s > edge else col
            if part == "torso" and v < .46 and s > 4 and rnd(math.floor(s / 5 + .5 * math.floor(y / 5)), math.floor(y / 5), 8) < .62 and abs((s + 2.5 * (math.floor(y / 5) % 2)) % 5 - 2.5) < .9: return mix(col, self.ramp[6], .72 * k)      # long pale streaks on the breast
            return col
        if v < .40 + .10 * n: return mix(col, self.RUST[m], .55 if v > .12 else .3)
        if part == "neck" or part == "torso" and s > 36: return mix(col, self.RUST[m], .80 if s > 37 + 14 * (v - .4) + 5 * n else 0)
        return mix(col, self.ramp[5], .42 * k) if rnd(math.floor(s / 4), math.floor(y / 1), 5) < .13 else col                     # shafts

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 11, tip at 49"""
        m = self.male; k = 1 if m else .6
        if self.v == "forest": return mix(col, self.ramp[6], .45 * k) if part == "head" and 1.2 < math.hypot(y - 4 , (z - 11) * .8) - 3.2 < 2.6 and y > 3 else mix(col, self.ramp[0], .45 * k) if part == "head" and z > 40 + 5 * (.5 - v) else col     # pale brow, dark nose
        if self.v == "desert": return self.flesh(x * 2, y, z, z * .8 + y * .5, (.84 if part == "jaw" else 1.0) * interp([(8, 1), (30, .92), (46, .72)], z))
        if part == "jaw": return mix(col, self.ramp[0], .85 * k) if z > 33 + 5 * (v - .2) else mix(col, self.RUST[m], .7)                 # the black beard
        band = abs(y - interp([(8, 4.4), (20, 3.2), (40, 0)], z)) < interp([(6, 1.6), (14, 3.6), (30, 3.2), (44, 5)], z)
        return mix(col, self.ramp[0], .85 * k) if z > 9 and band else mix(col, self.RUST[m], .82)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            t = interp(self.TONE_C[self.v], v) - (.5 if v < .16 and part != "tail" and math.floor(s) % 4 == 0 else 0)
            col = self.overlay(T(t), s, v, x, y, z, part)
            return mul(col, .80) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .55; n = vnoise(x, y, z, 5, 2) - .5
        if self.v == "forest":
            col = T((4.6 if inner else interp([(4, 2.0), (20, 3.2), (50, 3.0)], y)) + n)
            if inner or c.role != "thigh" or y < 26: return col
            w = z + .30 * y + 1.3 * n; return mix(col, self.ramp[0], .80 * k) if abs(w % 5.2 - 2.6) < interp([(26, .3), (36, 1.0), (50, 1.4)], y) else col
        if self.v == "desert":
            if c.role == "thigh": return mix(T(5.4, .7), self.ramp[6], .5 if not inner else .3) if rnd(math.floor(y), math.floor(z), 4) < interp([(38, 1), (52, 0)], y + 6 * n) else T(2.7)
            if c.role in ("foot", "toe", "shin") and y < 19 + 5 * n: return mix(T(4.6, .5), (126, 134, 146), .55)                          # blue grey feet
            return T((3.6 if inner else 2.8) + n)
        if c.role == "thigh": return mix(T(5.4, .7), self.RUST[self.male], .6) if y < 42 + 10 * n or inner else T(2.8 + n)
        if c.role == "arm": return T((3.4 if inner else 2.4) + n)
        return mix(T(5.0, .6), self.RUST[self.male], .55) if c.role == "shin" and y > 15 + 4 * n else T(2.6 if c.role == "toe" else 3.2, .5)
