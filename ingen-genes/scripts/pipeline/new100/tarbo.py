"""InGen Genes, new dinosaur no. 60 - Tarbosaurus bataar. Few sharp blocks. Head after the skull (tarbo_head.py).
Outline laid over the skeletal of S. Hartman (skeletaldrawing.com), only to take measurements: 9.9 m, hip at 2.45 m, skull 1.25 m. 1 model pixel = 5.6 cm.
Identity: the smallest arms of the family for its size; a long low skull that stays narrow behind the eyes, without horns, with a dome of rough nasals between them; deep hump of the neck right behind the head; level back.
Against the Tyrannosaurus: a third to a half of the weight, skull not flared behind, eyes at the side; against the Daspletosaurus: larger, no horns, longer lower snout, arms two thirds as long.
Fact: 10 m and more, 4 to 5 t; Nemegt of Mongolia, about 70 million years ago, rivers and woods between dry times; more than 30 skeletons. A ridge of the angular locks into the dentary, so that the lower jaw did not
bend in the middle (Hurum & Sabath 2003); tooth marks on an arm of Saurolophus, bitten and scraped with care (Hone & Watabe 2010), and on belly ribs of Deinocheirus; fine scales of 2.4 mm on the chest;
keen nose and ears; chemistry of the teeth points to long-necks and duckbills as food (Owocki et al. 2020).
Hypothesis: that the stiff jaws held against prey and flesh pulled lengthwise. Guess: that two of them pulled a body apart between them, and the colours (Halys viper, marbled polecat, demoiselle crane)."""
from kit67 import *
from skin import *
import trex as T67
import tarbo_head as CH
SP, HIP, SCALE = "tarbosaurus", 44.5, .9
SHUT = (0, 0, 0); SHUTX = 1.0; PITCH = 14
SHOW = ("walk", "tug", "run"); LABEL = dict(attack="mordida", tug="cabo de guerra", toss="engole o pedaço", headbutt="briga de focinho", display="ameaça", run="corre")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 6)], guide="desert",
    parts=dict(skull=5, jaw=6, tooth=8, claw=4, spine=5, ribcage=5, pelvis=5, tail=4, hindlimb=5, forelimb=1, egg=1),
    java=["size(9.9, 2.9, 2.0, 0.95, 0.65)", "body(4200, 8.2, 24)", "egg(EggSize.LARGE, 14000, 0x5A4632, 0xE2CFA4)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)", "strike(7, 22)", "famousFor(SourceType.TOOTH)", "tugs(3.65)", "noses(7.4)"],
    pt=("Tarbossauro", "Cretáceo Sup. · Carnívoro", "Dois puxam a mesma carcaça até rasgar. Com um osso, você entra no cabo de guerra.\n\nDNA: Deserto. O dente fóssil é 3x mais provável de ser dele."),
    en=("Tarbosaurus", "Late Cretaceous · Carnivore", "Two pull one carcass until it tears. Offer a bone to play tug-of-war.\n\nDNA: Desert. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(1.5, .80, .67, .14, .04, .024, 0, 4, 32), run=(.74, 1.0, .43, .25, .08, .034, 5, 2.5, 42), stalk=(1.95, .78, .74, .13, .14, .006, 4, 2, 24),
             t=1.45, tail=(.9, .85, .8, .8), wave=4, strike="clamp")
# z, y, up, down, half width
ST = dict(t6=(-101.5, 36.4, .7, .7, .7), t5=(-84, 39.8, 1.4, 1.5, 1.3), t4=(-64, 41.8, 2.4, 2.6, 2.0), t3=(-45, 42.0, 2.8, 5.2, 3.0), t2=(-27, 42.2, 4.5, 8.4, 4.8), t1=(-10, 42.6, 6.9, 12.8, 6.9),
          h1=(4, 42.6, 8.5, 17.2, 8.0), b1=(16, 42.8, 8.9, 17.4, 9.2), b2=(27, 43.2, 8.2, 14.6, 8.7), b3=(34.5, 44.2, 6.4, 11.4, 6.6))
NK = dict(n0=(31, 44.8, 6.0, 12.2, 7.4), n1=(41, 47.6, 4.4, 9.8, 6.4), n2=(50, 50.6, 4.9, 9.8, 5.9))
PIV = dict(body=(0, 43), tail_1=(-10, 42.6), tail_2=(-27, 41.8), tail_3=(-45, 41.2), tail_4=(-64, 41.6), neck_1=(33, 45.6), neck_2=(41.5, 48.2), head=(50.8, 51.4))


def build(hip=HIP):
    m = D.Model(SP, 3.8, shadow=1.8); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 13, 7), (7.9, -3.4, 29.5), (-34, 6, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=0)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=4)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2))])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """the smallest arms of the family: from shoulder to claw no longer than half of the skull; two fingers, the second longer"""
    m.add(f"{s}_arm", "body", (k * 6.8, -10.0, 33.8), (30, 0, k * 5), [box(f"{s}_upper", (3, 6, 4), (k * .3, -1.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -4.6, 0), (-58, 0, 0), [box(f"{s}_lower", (2, 4, 3), (0, -1.5, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -3.2, 0), (22, 0, 0), [box(f"{s}_palm", (2, 2, 2), (0, -.6, 0), (0, 0, 0), "arm", -.08),
        *[c for i, (z, a, n) in enumerate(((.7, -12, 1), (-.5, 6, 2))) for c in (box(f"{s}_f{i}", (1, n, 1), (0, -1.5 - n / 2, z), (a, 0, 0), "arm", .14 + .03 * i), box(f"{s}_c{i}", (1, 2, 1), (0, -2.2 - n, z - .1), (a + 16, 0, 0), "claw", -.02 * i))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 6.2, hip, 0), (-37, 0, 0), [
        *loft(f"{s}_th1", (-1, 6), (0, -6), (7.2, 9.4, 4.3), (9.2, 9.8, 5.0), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.0, k * .5), **q),
        *loft(f"{s}_th2", (0, -6), (0, -20.4), (9.2, 9.4, 4.8), (4.4, 4.6, 3.2), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .5, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -20.4, 0), (66, 0, 0), [box(f"{s}_calf", (6, 12, 10), (k * .3, -3.6, -1.3), (4, 0, 0), "shin"), box(f"{s}_shank", (5, 13, 6), (k * .3, -11.4, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -17.0, 0), (-48, 0, 0), [box(f"{s}_meta", (5, 13, 5), (k * .2, -5.2, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (7, 3, 7), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 10), ("2", -k * 2.6, 18, 7), ("4", k * 2.6, -20, 8)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 4), o + d * (L + 1.2) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 3.0, 1.4, -2.8), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -11.3, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """bites, locks the jaws and hauls backwards with the legs; two of them do so against each other"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Tarbo(A.Maker):
        def put(self, name, length, pose, n=16, loop=True):
            self.__dict__.setdefault("poses", {})[name] = (length, pose); super().put(name, length, pose, n, loop)

        def attack(self):                                                               # drops into the bite, shuts on tick 7, then hauls back with the legs
            s, arms, tail = self.stand, self.arms, self.tail; T = 1.1; h = .35 / T
            k = [(0, s(0)), (.18, add(s(-.03, (-.07, .06)), neck(-18, 0), body(-8), jaw(40), arms(14, 10, 8), tail(4))), (h, add(s(-.11, (.24, -.15)), neck(24, -10), body(14), jaw(3), arms(-10, 14), tail(-4))),
                 (.44, add(s(-.13, (.26, -.10)), neck(24, -14), body(12), jaw(3), arms(4, 10, 4), tail(-3))), (.58, add(s(-.15, (.42, .02)), neck(10, -22, 0, 0, 6), body(4), jaw(3), arms(4, 10, 4), tail(4, 4))),
                 (.68, add(s(-.14, (.40, .02)), neck(12, -20, 0, 0, -6), body(5), jaw(3), arms(4, 10, 4), tail(3, -4))), (.80, add(s(-.06, (.12, -.02)), neck(-4, -6), body(-3), jaw(12), tail(3))), (1, s(0))]
            self.put("attack", T, keyed(k), 32, False); self.hit = h * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: feels the ground with the snout, looks about slowly, yawns
            low = self.reach(s(-.08, (.10, -.08)), 34, gap=self.H * .05)
            look = keyed([(0, neck()), (.06, neck()), (.14, neck(0, 0, 22, 24, 4)), (.24, neck(0, 0, 22, 24, 4)), (.33, neck(-6, -4, -16, -20, -4)), (.42, neck(-6, -4, -16, -20, -4)), (.48, neck()), (.78, neck()), (.86, neck(-10, -20, 0, 0, 7)), (.93, neck()), (1, neck())])
            dip = lambda t: min(1, wave(t, .47, .79) * 1.6)
            self.put("idle", 13.0, lambda t: add(s(-.03 + .012 * S(2 * t) - .05 * dip(t), (.10 * dip(t), -.08 * dip(t))), {b: [x * dip(t) for x in v] for b, v in low.items()}, body(0, 0, 1.4 * S(t)), breathe(4 * t), look(t), neck(0, 2 * dip(t) * S(26 * t), 7 * dip(t) * S(6 * t), 7 * dip(t) * S(6 * t)),
                                                 jaw(34 * wave(t, .78, .92)), tail(-12 * dip(t), w * 1.5, t), arms(2 * S(2 * t) + 12 * wave(t, .78, .92), 6 * S(3 * t), 3)), 130)
            # threat: low, jaws wide, rocks from foot to foot
            self.put("display", 3.0, lambda t: add(s(-.08 + .02 * S(2 * t), (.15 + .02 * S(t), -.11)), body(9 + 2 * S(2 * t), 6 * S(t), 4 * S(t)), jaw(33 + 4 * S(4 * t)), neck(-8, -2 + 3 * S(2 * t), 6 * S(t), 9 * S(t + .04), 6 * S(t + .2)), arms(16 + 4 * S(2 * t), 16, 6), tail(1, 12, t + .4)), 48)
            k = keyed([(0, s(0)), (.15, add(s(.0), neck(-8, 12), body(-7), tail(-4))), (.30, add(s(-.09, (.14, -.10)), neck(4, -16), body(8), jaw(42), arms(16, 14, 8), tail(3))),
                       (.72, add(s(-.09, (.14, -.10)), neck(0, -18), body(6), jaw(38), arms(16, 14, 8), tail(3))), (.86, add(s(-.03), neck(4, 0), body(2), jaw(8))), (1, s(0))])
            self.put("call", 2.8, lambda t: add(k(t), jaw(3 * S(14 * t) * wave(t, .26, .78)), neck(1.0 * S(14 * t) * wave(t, .26, .78), 0, 8 * S(t) * wave(t, .28, .76), 8 * S(t) * wave(t, .28, .76)), tail(0, 4, t)), 56, False)
            # "tug": jaws locked on something low, legs braced in front of the hips; one long haul with the whole body, half a metre back, then as much given: started half a clip apart, two of them pull in turn and their snouts keep their distance
            hold = self.reach(s(-.14, (.30, .14)), 22, gap=self.H * .26, jaws=9)
            pull = lambda t: .5 - .5 * math.cos(2 * math.pi * min(1, max(0, t)))
            self.put("tug", 2.0, lambda t: add(s(-.14 - .05 * pull(t), (.30 + .20 * pull(t), .14 + .20 * pull(t))), {"root": [0, 0, .20 * self.H * pull(t)]}, hold, body(-4 * pull(t)), neck(-3 * pull(t), -5 * pull(t), 5 * S(2 * t) * pull(t), 6 * S(2 * t) * pull(t), 5 * S(2 * t) * pull(t)), jaw(.8 * S(6 * t)), arms(8 + 4 * pull(t), 12, 4), tail(-7 + 6 * pull(t), 5 * S(2 * t), t)), 40)
            # "toss": it came off: a step back, throws the piece up, catches it further in, swallows
            low = add(s(-.14, (.30, .14)), hold)
            self.put("toss", 2.4, keyed([(0, low), (.10, add(s(-.10, (.46, .16)), neck(-6, -16), body(-5), jaw(9), arms(14, 14, 6), tail(5))), (.24, add(s(-.04, (.08, -.05)), neck(-22, -26), body(-8), jaw(14), arms(6, 8), tail(3))),
                                         (.34, add(s(-.05, (.08, -.05)), neck(-10, -14), body(-3), jaw(8))), (.42, add(s(-.01, (.06, -.04)), neck(-28, -30), body(-10), jaw(32), arms(12, 10, 4), tail(4))), (.50, add(s(-.02, (.06, -.04)), neck(-24, -30), body(-8), jaw(2))),
                                         (.60, add(s(-.02, (.06, -.04)), neck(-30, -20), body(-8), jaw(6))), (.68, add(s(-.02, (.05, -.03)), neck(-24, -26), body(-7), jaw(1))), (.84, add(s(-.01), neck(-6, -4), jaw(4))), (1, s(0))]), 48, False)
            # "headbutt": jaw against jaw: both lean in with the snouts crossed, push left, push right, snap in the air
            g = lambda y, r: add(s(-.10, (.22, -.14)), neck(8, -8, 5 + y, 8 + y, 20 + r), body(8, y * .5, r * .2), jaw(17), arms(10, 12, 6), tail(0, -y))
            self.put("headbutt", 1.8, keyed([(0, s(0)), (.13, add(s(-.04, (-.06, .05)), neck(-14, -2, 0, 0, 10), body(-6), jaw(30), tail(3))), (.25, add(g(0, 0), jaw(16))), (.36, g(10, 8)), (.48, g(-14, -12)), (.60, g(12, 10)),
                                             (.70, add(s(-.05, (.06, -.04)), neck(-12, -6, 0, 0, 8), body(-3), jaw(30))), (.76, add(s(-.06, (.10, -.06)), neck(0, -6, 0, 0, 6), jaw(1))), (1, s(0))]), 46, False)
    return Tarbo(sp)


class Coat(T67.Coat):
    """three animals of Mongolia. forest: the Halys pit viper (olive brown, pale saddles with dark edges, dark stripe with a white rim behind the eye); desert: the marbled polecat (yellow back torn by rust brown
    marbling, black below and on the legs, black face with a white band over the crown and a white muzzle); tundra: the demoiselle crane (pearl grey, black face and front of the neck down to the breast, white streak from
    the eye to the nape, black end of the tail)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(36, 30, 24), (66, 56, 42), (90, 77, 56), (114, 99, 72), (142, 126, 94), (180, 164, 128), (210, 196, 162)],
            ("forest", 0): [(56, 48, 42), (84, 73, 62), (106, 93, 78), (127, 113, 95), (150, 135, 115), (178, 163, 140), (202, 189, 166)],
            ("desert", 1): [(34, 25, 22), (58, 38, 28), (122, 72, 38), (188, 142, 76), (212, 172, 104), (232, 206, 152), (242, 228, 194)],
            ("desert", 0): [(54, 43, 37), (78, 60, 48), (128, 94, 64), (180, 150, 104), (200, 174, 130), (218, 200, 162), (230, 218, 190)],
            ("arctic", 1): [(30, 32, 37), (76, 84, 94), (108, 118, 129), (136, 146, 157), (160, 170, 179), (190, 198, 204), (228, 231, 232)],
            ("arctic", 0): [(56, 58, 62), (92, 97, 103), (118, 124, 130), (140, 146, 151), (162, 167, 170), (188, 191, 192), (212, 213, 211)]}
    # horn over the eyes and on the snout, eye
    HEADC = {("forest", 1): ((104, 86, 60), (206, 164, 82)), ("forest", 0): ((116, 100, 82), (184, 152, 92)), ("desert", 1): ((92, 62, 44), (196, 140, 62)), ("desert", 0): ((112, 88, 68), (176, 136, 78)),
             ("arctic", 1): ((112, 118, 124), (206, 92, 50)), ("arctic", 0): ((122, 124, 126), (180, 110, 70))}

    def marks(self, s, v, x, y, z): return 0
    TONE_C = dict(forest=[(0, 5.4), (.18, 5.0), (.34, 4.2), (.58, 3.4), (.85, 2.6), (1, 2.2)], desert=[(0, 1.2), (1, 1.2)], arctic=[(0, 5.4), (.22, 5.2), (.45, 4.7), (.70, 4.1), (1, 3.3)])
    SADDLE = 15.0

    def saddle(self, col, s, v, n, k):
        """a pale crossband with a dark hem, wide on the back and pointed on the flank"""
        p = self.SADDLE; d = abs((s + 300) % p - p / 2); w = interp([(.22, -1.0), (.42, 1.6), (.75, 3.4), (1, 4.2)], v) + 1.8 * n
        return mix(col, self.ramp[6], .62 * k) if d < w - 1.1 else mix(col, self.ramp[0], .74 * k) if d < w + .7 else col

    def marble(self, x, y, z, v):
        """0 yellow, 1 rust, 2 the black underside"""
        q = vnoise(x, y, z, 7.5, 21) + .45 * (vnoise(x, y, z, 3.2, 8) - .5)
        return 2 if v < .34 + .26 * (vnoise(x, y, z, 7, 4) - .5) else 1 if q < .46 else 0

    def marbled(self, x, y, z, v, T):
        a = self.marble(x, y, z, v)
        return T(.9, .5) if a == 2 else T(2.0, .5) if a else T(3.4 + 1.2 * (1 - v), .6)

    def overlay(self, col, s, v, x, y, z, part, T):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .72; dark = self.ramp[0]
        if self.v == "forest":
            col = self.saddle(col, s, v, n, k)
            return mix(col, dark, .55 * k) if part == "torso" and v < .30 and math.hypot((s + 300) % self.SADDLE - self.SADDLE / 2, (v - .24) * 26) < 2.0 + 1.6 * n else col      # a blot under each saddle
        if self.v == "desert":
            if part == "tail" and s < -58: return T(5.4, .5) if s > -88 else T(.9, .5)                                       # pale brush with a dark tip
            return self.marbled(x, y, z, v, T)
        if part == "tail": return mix(col, dark, .90) if s < -66 + 7 * n else col
        if part == "neck" or s > 27: return mix(col, dark, .92 if m else .80) if v < interp([(26, .16), (34, .42), (44, .56), (52, .66)], s) + .10 * n else col       # black front of the neck, hanging down on the breast
        return mix(col, self.ramp[6], .30) if v > .55 and rnd(math.floor(s / 4), math.floor(y / 2), 5) < .16 else col         # pale hems of the feathers

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 14.6, tip at 47"""
        m = self.male; k = 1 if m else .72; dark = self.ramp[0]; n = vnoise(x, y, z, 5, 3) - .5
        if self.v == "forest":
            if part == "jaw": return mix(col, self.ramp[6], .55) if v > .2 and z > 4 else col
            e = 4.0 + .34 * (z - 14); e = e if z < 14 else 3.6 - .10 * (z - 14)
            if z < 17 and abs(y - e + .8) < 1.9: return mix(col, dark, .86 * k)                                               # stripe behind the eye
            if z < 17 and 0 < y - e - 1.1 < 1.1 or z < 14 and -3.9 < y - e < -2.7: return mix(col, self.ramp[6], .72 * k)      # its pale rims
            return mix(col, dark, .5 * k) if y > 7 and z < 13 and abs(x - 2.6) < 1.3 else mix(col, dark, .30 * k) if z > 38 and y > -5 else col
        if self.v == "desert":
            pale = (240, 232, 212) if m else (216, 204, 182); blk = mix(self.ramp[0], self.ramp[1], .5 + n)
            if part == "head" and y > 6.2 - .5 * abs(z - 12) + n and 5.5 < z < 19: return pale                                  # band over the crown, above the eyes
            if z > 33 - .4 * y + 2 * n and part == "head" or part == "jaw" and z > 35 + .3 * (y + 9) + 2 * n: return pale                     # white muzzle
            if part == "head" and z < 4 + 2 * n and y > -2: return self.ramp[3]
            return blk
        blk = mix(self.ramp[0], self.ramp[1], .12 + .2 * n)
        if part == "head":
            if z < 13 and abs(y - 3.0 - .10 * (12 - z)) < 1.25: return (240, 241, 238) if m else (212, 212, 208)               # white streak from the eye to the nape
            if y > 6.0 - .02 * z and z < 34 and y > interp([(0, 6), (20, 6), (34, 2.5)], z): return col                            # grey crown
            return mix(self.ramp[2], blk, .25) if z > 40 else blk
        return blk

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            col = self.overlay(T(interp(self.TONE_C[self.v], v)), s, v, x, y, z, part, T)
            return mul(col, .82) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .72; n = vnoise(x, y, z, 5, 2) - .5; dark = self.ramp[0]
        if self.v == "forest":
            col = T((4.8 if inner else interp([(0, 2.4), (20, 3.2), (50, 3.6)], y)) + n)
            if inner or c.role in ("toe", "arm"): return col
            d = abs((y + .45 * z + 2.4 * n) % 10 - 5); w = interp([(8, .8), (30, 1.7), (50, 2.4)], y)
            return mix(col, self.ramp[6], .32 * k) if d < w - .9 else mix(col, dark, .50 * k) if d < w + .6 else col
        if self.v == "desert":
            if c.role == "thigh" and not inner: return self.marbled(x, y, z, interp([(24, .10), (38, .42), (54, .9)], y), T)
            return T(1.0 + .5 * n, .6)
        if c.role in ("foot", "toe"): return mix(T(1.0, .5), dark, .5)
        return T((5.0 if inner else 4.1) + n, .5) if c.role != "arm" else mix(T(2.0), dark, .5)
