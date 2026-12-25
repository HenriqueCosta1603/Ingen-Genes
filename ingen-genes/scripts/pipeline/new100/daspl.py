"""InGen Genes, new dinosaur no. 48 - Daspletosaurus torosus. Few sharp blocks. Head after the skull (daspl_head.py).
Outline laid over the skeletal of S. Hartman (skeletaldrawing.com), only to take measurements: 8.9 m, hip at 2.15 m, thigh 1.0 m, skull 1.03 m. 1 model pixel = 5 cm.
Identity: a heavy tyrannosaur on short shins: deep chest, thick neck with a hump behind the skull, tall snout with a rough ridge, rounded horn in front of each eye, a knob behind it, and the longest
arms of the family, which still are tiny. Against the Tyrannosaurus: a quarter shorter, a third of the weight, eyes at the side, horns; against the Albertosaurus: shins a sixth shorter, a third heavier, deep head.
Fact: 8.5 to 9 m, 2 to 3 t or more; Alberta and Montana, 77 to 74 million years ago, beside the lighter Gorgosaurus; three of different age lay with at least five duckbills in one bonebed (Currie et al. 2005);
flat scales on the face, patches of armour-like skin and horn over the eyes, thousands of openings for nerves in the snout (Carr et al. 2017); about 60% of grown tyrannosaurs, but none of the young, bear
healed bites on the face, from others of their own size (Brown, Currie & Therrien 2021).
Hypothesis (Carr et al.): that the sensitive snout served to handle eggs and hatchlings and that pairs rubbed their faces together; that the bites came from fights over mates, ground or rank.
Guess: that it carried its young in the jaws as crocodiles do, when it did so, and the colours (tayra, perentie, Steller's sea eagle)."""
from kit67 import *
from skin import *
import trex as T67
import daspl_head as CH
SP, HIP, SCALE = "daspletosaurus", 43.0, .8
SHUT = (0, 0, 0); SHUTX = 1.0; PITCH = 13
SHOW = ("walk", "run", "attack", "nuzzle", "carry", "caress", "headbutt", "display"); LABEL = dict(attack="mordida", nuzzle="pega o filhote", carry="leva na boca", caress="carinho do casal", headbutt="mordida na cara", display="ameaça")
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="forest",
    parts=dict(skull=5, jaw=5, tooth=8, claw=4, spine=5, ribcage=4, pelvis=4, tail=4, hindlimb=5, forelimb=2, egg=1),
    java=["size(8.9, 2.7, 1.9, 0.95, 0.95)", "body(2800, 8.0, 21)", "egg(EggSize.LARGE, 13000, 0x3A2A22, 0xD8CDB4)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)", "strike(7, 22)", "famousFor(SourceType.TOOTH)", "cradles()", "scars()"],
    pt=("Daspletossauro", "Cretáceo Sup. · Carnívoro", "Bruto com os rivais, que se mordem na cara e ficam com cicatrizes. Leva o filhote na boca, com cuidado.\n\nDNA: Badlands. O dente fóssil é 3x mais provável de ser dele."),
    en=("Daspletosaurus", "Late Cretaceous · Carnivore", "Rough with rivals: they bite faces and keep the scars. Carries its young in its jaws, gently.\n\nDNA: Badlands. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(1.45, .80, .67, .14, .04, .024, 0, 4, 32), run=(.72, 1.0, .43, .25, .08, .034, 5, 2.5, 42), stalk=(1.9, .78, .74, .13, .14, .006, 4, 2, 24),
             t=1.4, tail=(1, .85, .75, .75), wave=4, strike="clamp")
# z, y, up, down, half width
ST = dict(t6=(-103, 35.2, .7, .7, .7), t5=(-86, 38.6, 1.4, 1.4, 1.3), t4=(-66, 41.0, 2.2, 2.4, 2.0), t3=(-46, 41.4, 2.7, 5.0, 3.0), t2=(-27, 41.8, 4.0, 8.0, 4.8), t1=(-11, 42.4, 6.8, 12.4, 6.9),
          h1=(4, 42.6, 9.0, 16.6, 8.0), b1=(16, 42.8, 9.6, 17.4, 9.2), b2=(26, 43.2, 8.6, 15.4, 8.6), b3=(34, 44.6, 6.2, 12.2, 6.4))
NK = dict(n0=(30, 45.4, 4.6, 12.6, 7.3), n1=(41, 49.6, 5.8, 10.2, 6.3), n2=(51.4, 54.2, 5.4, 8.8, 5.9))
PIV = dict(body=(0, 43), tail_1=(-10, 42.4), tail_2=(-27, 41.6), tail_3=(-46, 41.0), tail_4=(-66, 41.0), neck_1=(33, 46.6), neck_2=(41.5, 50.2), head=(52.2, 55.4))


def build(hip=HIP):
    m = D.Model(SP, 3.4, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 13, 7), (7.9, -2.4, 28.5), (-34, 6, 0), "torso")])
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
    """the longest arms of a tyrannosaur, still no longer than its shin is thick; two fingers, the second longer"""
    m.add(f"{s}_arm", "body", (k * 6.4, -7.6, 33.4), (34, 0, k * 5), [box(f"{s}_upper", (3, 8, 4), (k * .4, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .5, -6.6, 0), (-66, 0, 0), [box(f"{s}_lower", (2, 5, 3), (0, -2.0, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.4, 0), (24, 0, 0), [box(f"{s}_palm", (2, 2, 3), (0, -.7, 0), (0, 0, 0), "arm", -.08),
        *[c for i, (z, a, n) in enumerate(((1.0, -12, 1), (-.6, 6, 3))) for c in (box(f"{s}_f{i}", (1, n, 1), (0, -1.6 - n / 2, z), (a, 0, 0), "arm", .14 + .03 * i), box(f"{s}_c{i}", (1, 2, 1), (0, -2.4 - n, z - .1), (a + 16, 0, 0), "claw", -.02 * i))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 6.2, hip, 0), (-37, 0, 0), [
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
    """heavy: bites, holds and shakes with the whole front; the same jaws lift a hatchling as if it were an egg"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Daspl(A.Maker):
        def put(self, name, length, pose, n=16, loop=True):
            self.__dict__.setdefault("poses", {})[name] = (length, pose); super().put(name, length, pose, n, loop)

        def attack(self):                                                               # drops into the bite, shuts on tick 7, holds and shakes twice
            s, arms, tail = self.stand, self.arms, self.tail; T = 1.05; h = .35 / T
            k = [(0, s(0)), (.19, add(s(-.03, (-.07, .06)), neck(-20, 0), body(-8), jaw(42), arms(14, 10, 8), tail(4))), (h, add(s(-.11, (.24, -.15)), neck(26, -10), body(14), jaw(3), arms(-10, 14), tail(-4))),
                 (.47, add(s(-.12, (.22, -.14)), neck(22, 2, 14, 15, 14), body(12, 5, 3), jaw(3), arms(4, 10, 4), tail(-2, -9))), (.60, add(s(-.11, (.20, -.13)), neck(18, 2, -14, -15, -14), body(9, -5, -3), jaw(3), arms(4, 10, 4), tail(-1, 9))),
                 (.76, add(s(-.06, (.09, -.06)), neck(-2, -4, 3, 3), body(-3), jaw(10), tail(3))), (1, s(0))]
            self.put("attack", T, keyed(k), 30, False); self.hit = h * T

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
            # "nuzzle": down to the hatchling, touches it with the snout twice, opens, takes it, lifts it slowly; "lay": the same way back
            st = s(-.12, (.20, -.13)); feel = self.reach(st, 30, gap=self.H * .16); grip = self.reach(st, 26, gap=self.H * .02, jaws=24)
            up = add(s(-.02), neck(-9, -3), jaw(15), tail(1)); G = .62
            n = keyed([(0, s(0)), (.20, add(st, feel, tail(-9))), (.27, add(st, feel, neck(3, 3, 5, 5, 6), tail(-9))), (.33, add(st, feel, neck(-1, 0, 2, 2), tail(-9))), (.40, add(st, feel, neck(3, 3, -5, -5, -6), tail(-9))), (.46, add(st, feel, jaw(3), tail(-9))),
                       (.54, add(st, grip, tail(-10))), (G, add(st, grip, jaw(-13), tail(-10))), (.70, add(st, grip, jaw(-13), tail(-10))), (.92, up), (1, up)])
            self.put("nuzzle", 3.0, lambda t: add(n(t), arms(4, 6, 4)), 60); self.put("lay", 3.0, lambda t: add(n(1 - t), arms(4, 6, 4)), 60)
            # "carry": walks with the neck up and the jaws a hand's breadth open, the head kept level
            L, walk = self.poses["walk"]
            self.put("carry", L, lambda t: add(walk(t), neck(-9, -3), jaw(15), arms(3, 4, 3)), 20)
            # "caress": the pair stand face to face and rub the scaly cheeks along each other
            self.put("caress", 3.2, lambda t: add(s(-.03 + .01 * S(2 * t), (.05, -.04)), body(3 + 1.2 * S(2 * t), 0, 0), neck(6 + 5 * S(t), 2 - 3 * S(t), 13, 9 + 5 * S(2 * t), 14 + 7 * S(t)), jaw(2 + 2 * max(0, S(2 * t))), arms(6, 8, 4), tail(3, 6, t)), 48)
            # "headbutt": the bite in the face: head tilted, jaws wide, grips the snout of the other one, wrenches and lets go
            g = lambda y, r: add(s(-.10, (.22, -.14)), neck(8, -8, 5 + y, 8 + y, 26 + r), body(8, y * .4, r * .2), jaw(19), arms(10, 12, 6), tail(0, -y))
            self.put("headbutt", 1.7, keyed([(0, s(0)), (.13, add(s(-.04, (-.06, .05)), neck(-14, -2, 0, 0, 10), body(-6), jaw(30), tail(3))), (.25, add(g(0, 0), jaw(20))), (.32, g(0, 0)), (.44, g(9, 10)), (.56, g(-11, -8)), (.68, g(8, 9)),
                                             (.80, add(s(-.05, (.06, -.04)), neck(-8, -4, 0, 0, 8), body(-3), jaw(26))), (1, s(0))]), 44, False)
    return Daspl(sp)


class Coat(T67.Coat):
    """forest: a tayra (chocolate, grizzled pale head and neck, a bright patch on the throat); desert: a perentie (cream net and rows of pale spots with dark rims on tan);
    tundra: Steller's sea eagle (slate brown, white shoulders, thighs and tail, ochre horns)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); scar = 0
    RAMP = {("forest", 1): [(26, 20, 18), (50, 35, 28), (66, 46, 35), (84, 59, 44), (104, 76, 58), (134, 108, 86), (168, 146, 122)],
            ("forest", 0): [(44, 36, 32), (74, 56, 45), (91, 70, 56), (108, 85, 68), (126, 102, 84), (150, 128, 108), (176, 158, 136)],
            ("desert", 1): [(46, 34, 28), (112, 78, 50), (146, 105, 66), (174, 131, 84), (196, 156, 106), (222, 196, 150), (238, 220, 184)],
            ("desert", 0): [(82, 68, 56), (126, 102, 78), (150, 124, 96), (170, 145, 114), (188, 165, 134), (208, 190, 160), (222, 208, 184)],
            ("arctic", 1): [(28, 28, 31), (47, 45, 48), (62, 58, 59), (79, 73, 72), (98, 91, 88), (128, 121, 116), (160, 154, 148)],
            ("arctic", 0): [(56, 54, 54), (76, 72, 70), (92, 87, 84), (108, 102, 98), (124, 118, 113), (146, 140, 134), (168, 163, 156)]}
    # horn over the eyes and on the snout, eye
    HEADC = {("forest", 1): ((136, 92, 60), (214, 164, 62)), ("forest", 0): ((126, 104, 84), (186, 146, 78)), ("desert", 1): ((108, 70, 48), (222, 186, 92)), ("desert", 0): ((134, 110, 88), (186, 160, 98)),
             ("arctic", 1): ((226, 152, 52), (236, 206, 112)), ("arctic", 0): ((176, 142, 94), (196, 170, 108))}
    PALE = {("forest", 1): (176, 164, 146), ("forest", 0): (162, 146, 126), ("arctic", 1): (228, 226, 220), ("arctic", 0): (180, 176, 168)}
    THROAT = {1: (212, 146, 66), 0: (180, 146, 104)}

    def marks(self, s, v, x, y, z): return 0
    TONE_C = dict(forest=[(0, 4.4), (.20, 4.2), (.36, 3.5), (.60, 2.8), (.85, 2.1), (1, 1.6)], desert=[(0, 6), (.20, 5.7), (.36, 4.8), (.55, 3.9), (.80, 3.2), (1, 2.6)], arctic=[(0, 4.6), (.20, 4.3), (.38, 3.5), (.60, 2.8), (.85, 2.2), (1, 1.7)])

    def pale(self): return self.PALE[(self.v, 1 if self.male else 0)]

    def ring(self, col, a, b, k, r=2.9):
        """a pale spot with a dark rim round the point (0, 0) of its cell"""
        d = math.hypot(a, b)
        return mix(col, self.ramp[6], .72 * k) if d < r - 1.1 else mix(col, self.ramp[0], .74 * k) if d < r + .35 else col

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .6; dark = self.ramp[0]
        if self.v == "forest":
            if part != "neck" and s < 26: return col
            grow = interp([(26, 0), (38, .45), (48, .85), (56, 1)], s + 9 * n)                                               # the pale hood fades into the brown over the shoulders, scale by scale
            if s > 28 + 7 * n and v < .40 + .16 * n and s < 50: return mix(col, self.THROAT[m], .85)
            return mix(col, self.pale(), .82 * k) if vnoise(x, y, z, 1.7, 9) < grow * .95 else col
        if self.v == "desert":
            if part == "neck":                                                                                       # a net of dark lines
                a, b = (s + y * .8) % 6, (s - y * .8 + 2) % 6
                return mix(col, dark, .66 * k) if v > .24 and min(a, b) < 1.1 else col
            if v < .26: return col
            if part == "tail" and s < -52: return mix(col, dark, .66 * k) if (s + (v - .5) * 3) % 7 < 2.4 else col        # bands on the thin half of the tail
            q = 10.0 if part == "torso" else 8.4; row = math.floor((y + 200) / (q * .82)); a = (s + (row % 2) * q / 2) % q - q / 2; b = (y + 200) % (q * .82) - q * .41
            if v > .9: a, b = (s + 2.5) % q - q / 2, abs(x) - 3.4
            return self.ring(col, a, b, k, 2.9 if part == "torso" else 2.3)
        if part == "tail": return mix(col, self.pale(), .92) if s < -30 + 9 * n else col                                         # white tail
        if part == "torso" and ((s - 24) / 8.5) ** 2 + ((v - .70) / .27) ** 2 < 1 + 1.3 * n + .5 * (vnoise(x, y, z, 2, 6) - .5): return mix(col, self.pale(), .92)                   # white shoulders
        return mix(col, self.ramp[5], .45 * k) if part == "neck" and rnd(math.floor(s / 2), math.floor(y / 2), 5) < .22 else col      # pale streaks on the neck

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 11.5, tip at 44"""
        m = self.male; k = 1 if m else .6
        if self.v == "forest":
            if part == "jaw" and z < 24 - 6 * v: return mix(col, self.THROAT[m], .8)
            return mix(col, self.pale(), .80 * k) if z < 30 + 8 * (v - .5) or vnoise(x, y, z, 1.8, 9) > (z - 26) / 14 else mix(col, self.pale(), .3 * k)      # pale head, darker nose
        if self.v == "desert":
            if part == "jaw": return mix(col, self.ramp[0], .55 * k) if z > 6 and (z + y) % 7 < 1.6 else col
            a, b = (z + y * .9) % 6.5, (z - y * .9 + 2) % 6.5
            return mix(col, self.ramp[0], .60 * k) if z < 36 and min(a, b) < 1.15 else col
        return mix(col, self.HEADC[(self.v, 1 if m else 0)][0], .72 * (1 if m else .7)) if part == "head" and z > 30 + 6 * (.5 - v) or part == "jaw" and z > 29 else col   # ochre snout: the bill of the eagle

    def texel(self, bone, c, face, i, j, rw, rh):
        if self.scar: return CH.scars(self, bone, c, face, i, j, rw, rh) if bone in ("head", "jaw") else None
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            t = interp(self.TONE_C[self.v], v) - (.5 if v < .16 and part != "tail" and math.floor(s) % 4 == 0 else 0)
            col = self.overlay(T(t), s, v, x, y, z, part)
            return mul(col, .76) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .6; n = vnoise(x, y, z, 5, 2) - .5
        if self.v == "forest": return T(1.2, .4) if c.role in ("foot", "toe") else T(3.4 if inner else interp([(14, 1.5), (30, 2.0), (50, 2.7)], y) + n)
        if self.v == "desert":
            if c.role in ("foot", "toe"): return T(4.4 if c.role == "foot" else 3.4, .6)
            col = T((5.0 if inner else 3.9) + n * .8)
            if inner: return col
            if c.role == "thigh":
                row = math.floor((y + 200) / 7.4); return self.ring(col, (z + 100 + (row % 2) * 4.4) % 8.8 - 4.4, (y + 200) % 7.4 - 3.7, k, 2.4)
            return mix(col, self.ramp[6], .7 * k) if rnd(math.floor(y / 2), math.floor(z / 2), 7) < .26 else mix(col, self.ramp[0], .4 * k) if rnd(math.floor(y / 2), math.floor(z / 2), 7) > .86 else col      # speckled shins and arms
        if c.role == "thigh" and y < 46 + 9 * n: return mix(T(5.0, .8), self.pale(), .90)                                        # white trousers
        if c.role in ("foot", "toe"): return mix(T(4.0, .5), self.HEADC[(self.v, 1 if self.male else 0)][0], .62)                   # ochre feet
        return T((3.4 if inner else 2.6) + n, .6)
