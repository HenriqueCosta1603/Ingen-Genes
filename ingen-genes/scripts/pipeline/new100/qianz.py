"""InGen Genes, new dinosaur no. 90 - Qianzhousaurus sinensis. Few sharp blocks; head sculpted on its own (qianz_head.py).
Known: nearly whole skull, neck, some of the back and tail, left hind leg (Lu et al. 2014). Outline measured on the skeletal of its close kin Alioramus altai (F. Ippolito in Brusatte, Carr and Norell 2012, only to take measurements),
set to the bones of the animal itself: skull 90 cm, thigh 70 cm, shin 76 cm. Length 6.5 m (6.3 m for the type, which was not full grown). 1 model pixel = 4 cm.
Identity: a tyrannosaur drawn thin: skull a third longer than the thigh, a snout like tongs with a row of bumps, slim body, shins longer than the thighs, small arms with two fingers.
Against the Albertosaurus: a quarter shorter and half the weight, much longer and lower snout, bumps instead of big crests; against the Tarbosaurus: no deep jaws.
Fact: Nanxiong Formation, Ganzhou, south China, 72 to 66 million years ago, warm lowland with rivers and lakes among oviraptorids; the skull stood hard bites badly (Rowe and Rayfield 2024 for Alioramus),
so it probably chased small quick prey and left the big ones to its heavy kin (Foster et al. 2022). The snouts of tyrannosaurids were full of nerve openings, as sensitive as those of crocodiles (Carr et al. 2017).
Guess: that it plucked things with the tips of the jaws; the colours (three slim hunters of the marten family: yellow-throated marten, marbled polecat, wolverine)."""
from kit67 import *
from skin import *
import trex as T67
import qianz_head as CH
SP, HIP, SCALE = "qianzhousaurus", 44, .64
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 8
SHOW = ("run", "unseat", "tweeze"); LABEL = dict(run="corre", attack="mordida", unseat="arranca o cavaleiro da montaria", tweeze="tira flechas com a ponta do focinho", display="mostra o focinho")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:bone", 3, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=7, jaw=6, tooth=7, claw=3, spine=5, ribcage=3, pelvis=4, tail=4, hindlimb=6, forelimb=1, egg=1),
    java=["size(6.5, 1.95, 1.2, 0.95, 0.65)", "body(757, 8.6, 13)", "egg(EggSize.MEDIUM, 11000, 0x5A3A22, 0xE2B64A)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.PURSUIT, Activity.CATHEMERAL, 40, 40, Defense.FIGHT)", "strike(6, 18)", "famousFor(SourceType.TOOTH)", "tweezes()"],
    pt=("Qianzhousaurus", "Cretáceo Sup. · Carnívoro", "O focinho é uma pinça: arranca monstros da montaria e pega os pequenos. Com flechas em você? Clique nele.\n\nDNA: Pântano. O dente fóssil é 3x mais provável de ser dele."),
    en=("Qianzhousaurus", "Late Cretaceous · Carnivore", "Its snout is a pair of tongs: it plucks riders off mounts and nips small monsters. Arrows in you? Click it.\n\nDNA: Swamp. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(1.15, .84, .65, .16, .04, .022, 0, 4, 32), run=(.52, 1.10, .38, .28, .08, .034, 5, 2.5, 46), stalk=(1.7, .80, .73, .14, .14, .006, 4, 2, 24),
             t=1.2, tail=(1, .85, .75, .75), wave=7, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-90, 44.6, .6, .6, .6), t5=(-77, 44.3, 1.1, 1.3, 1.2), t4=(-61, 44.2, 1.6, 2.2, 1.8), t3=(-43, 44.4, 2.2, 4.0, 2.7), t2=(-25, 44.6, 3.8, 5.6, 3.7), t1=(-10, 44.4, 6.6, 9.4, 4.8),
          h1=(4, 44.2, 9.0, 13.0, 5.4), b1=(16, 44.2, 8.6, 13.6, 6.0), b2=(26, 44.6, 6.8, 12.8, 5.7), b3=(33, 45.4, 5.2, 10.4, 4.6))
NK = dict(n0=(30, 45.6, 5.2, 9.4, 4.9), n1=(41, 48.8, 4.3, 6.6, 4.0), n2=(50.5, 53.6, 3.7, 5.2, 3.6))
PIV = dict(body=(0, 44), tail_1=(-10, 44.4), tail_2=(-25, 44.4), tail_3=(-43, 44.0), tail_4=(-61, 44.0), neck_1=(33, 46.0), neck_2=(41.5, 49.2), head=(51.5, 55.6))


def build(hip=HIP):
    m = D.Model(SP, 3.4, shadow=1.5); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, tuck=True, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 11, 5), (6.3, -1.0, 29), (-34, 6, 0), "torso")])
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
    """small and slim, a little longer than those of the giants; two fingers, the second longer"""
    m.add(f"{s}_arm", "body", (k * 4.6, -8.0, 32.0), (34, 0, k * 5), [box(f"{s}_upper", (2, 7, 3), (k * .4, -2.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -5.8, 0), (-66, 0, 0), [box(f"{s}_lower", (2, 4, 2), (0, -1.6, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -3.4, 0), (24, 0, 0), [box(f"{s}_palm", (2, 2, 2), (0, -.7, 0), (0, 0, 0), "arm", -.08),
        *[c for i, (z, a, n) in enumerate(((.8, -12, 1), (-.5, 6, 2))) for c in (box(f"{s}_f{i}", (1, n, 1), (0, -1.6 - n / 2, z), (a, 0, 0), "arm", .12 + .03 * i), box(f"{s}_c{i}", (1, 2, 1), (0, -2.4 - n, z - .1), (a + 16, 0, 0), "claw", -.02 * i))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False, tuck=True)
    m.add(f"{s}_thigh", None, (k * 4.6, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -5), (5.4, 7.0, 3.1), (6.6, 7.2, 3.6), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .8, k * .4), **q),
        *loft(f"{s}_th2", (0, -5), (0, -17.5), (6.6, 6.8, 3.4), (3.3, 3.7, 2.4), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -17.5, 0), (65, 0, 0), [box(f"{s}_calf", (4, 12, 7), (k * .2, -3.8, -.8), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 13, 4), (k * .2, -13.0, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -19.0, 0), (-49, 0, 0), [box(f"{s}_meta", (3, 13, 3), (k * .1, -5.5, 0), (0, 0, 0), "foot", .15)])
    t = [box(f"{s}_pad", (4, 3, 5), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 1.6, 18, 6), ("4", k * 1.6, -20, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -2.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + .9) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 2), (-k * 1.9, 1.4, -1.9), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -11.3, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light on its feet, never still for long; everything is done with the tips of the jaws, quick and exact"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Qianz(A.Maker):
        def attack(self):                                                               # neck drawn in like that of a heron, then it shoots out, shuts on tick 6 and is back at once
            s, arms, tail = self.stand, self.arms, self.tail; T = .8; h = .3 / T
            k = [(0, s(0)), (.18, add(s(-.03, (-.05, .05)), neck(-26, 10), body(-5), jaw(16), arms(8), tail(4))), (h - .06, add(s(-.09, (.22, -.14)), neck(16, -6, 5, 6), body(10), jaw(30), arms(-8), tail(-4))),
                 (h, add(s(-.10, (.24, -.16)), neck(22, -8, 6, 6), body(11), jaw(1), arms(-8), tail(-4))), (.52, add(s(-.08, (.12, -.10)), neck(6, 2, -10, -14, -8), body(4), jaw(1), arms(4), tail(-2))),
                 (.66, add(s(-.05, (.03, -.04)), neck(-6, 2, 8, 10, 6), body(0), jaw(2), arms(5), tail(2))), (.82, add(s(-.02), neck(-4, 0), jaw(12), tail(2))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 28, False); self.hit = h * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: short quick looks with holds in between, a small gape, clacks the tips of the jaws three times
            look = keyed([(0, neck()), (.05, neck()), (.08, neck(-4, 0, 16, 20, 4)), (.17, neck(-4, 0, 16, 20, 4)), (.20, neck(-2, 2, 6, 8, -8)), (.27, neck(-2, 2, 6, 8, -8)), (.31, neck(-4, -2, -18, -22, -4)), (.40, neck(-4, -2, -18, -22, -4)),
                          (.46, neck(12, 10, -4, -4)), (.58, neck(14, 10, 4, 6, 4)), (.64, neck(-10, -4)), (.76, neck(-10, -4, 4, 6)), (.82, neck(-3, -8)), (.90, neck(-3, -8)), (.95, neck()), (1, neck())])
            clack = lambda t: 9 * max(0, S(24 * t)) if .66 < t < .75 else 0
            self.put("idle", 10.0, lambda t: add(s(-.02 + .010 * S(2 * t)), body(0, 0, 1.4 * S(t)), breathe(4 * t), look(t), jaw(clack(t) + 24 * wave(t, .80, .92) + 1.5 * max(0, S(8 * t))), tail(0, w * 1.4, t), arms(3 * S(2 * t) + 10 * wave(t, .8, .92), 0, 3)), 120)
            # shows the long snout from the side, throws it up, bumps to the light
            self.put("display", 3.0, lambda t: add(s(.01 + .012 * S(2 * t), (.06, -.05)), body(-8 + 2 * S(2 * t), 5 * S(t), 3 * S(t)), jaw(10 + 8 * max(0, S(4 * t))), neck(-8, -8 + 5 * S(2 * t), 12 * S(t), 20 * S(t + .04), 14 * S(t + .1)), arms(14 + 10 * S(6 * t), 8, 4), tail(8, 12, t + .4)), 60)
            k = keyed([(0, s(0)), (.14, add(s(-.04), neck(12, 6), body(6))), (.30, add(s(.01, (.07, -.05)), neck(-18, -18), body(-9), jaw(30), arms(12), tail(6))),
                       (.74, add(s(.01, (.07, -.05)), neck(-20, -19), body(-9), jaw(27), arms(12), tail(6))), (.87, add(s(-.02), neck(2, 0), body(-2), jaw(8))), (1, s(0))])
            self.put("call", 2.4, lambda t: add(k(t), jaw(3 * S(14 * t) * wave(t, .26, .78)), neck(0, 0, 5 * S(t) * wave(t, .28, .76), 5 * S(t) * wave(t, .28, .76)), tail(0, 4, t)), 48, False)
            # "unseat": draws back, shoots forward at the height of a rider, shuts on tick 6, heaves him up out of the saddle, one shake, flings him away to its left on tick 24
            p = keyed([(0, s(0)), (.10, add(s(-.04, (-.05, .05)), neck(-24, 14), body(-6), jaw(20), arms(8), tail(5))), (.155, add(s(-.09, (.24, -.14)), neck(13, -10), body(7), jaw(26), arms(-8), tail(-4))),
                       (.176, add(s(-.10, (.26, -.16)), neck(16, -10), body(8), jaw(5), arms(-8), tail(-4))), (.26, add(s(-.10, (.24, -.16)), neck(12, -2, 0, 0, 6), body(5), jaw(5), arms(2), tail(-2))),
                       (.38, add(s(-.02, (.10, -.08)), neck(-18, -14, -4, -6, -4), body(-10), jaw(5), arms(12, 4), tail(7))), (.46, add(s(-.02, (.10, -.08)), neck(-16, -10, 8, 12, 10), body(-9), jaw(5), arms(12, 4), tail(6))),
                       (.54, add(s(-.03, (.10, -.08)), neck(-14, -8, 14, 20, 14), body(-8, 4), jaw(5), arms(10, 4), tail(6, 6))), (.66, add(s(-.05, (.12, -.10)), neck(-2, -8, -26, -34, -18), body(-2, -9), jaw(7), arms(4), tail(2, -9))),
                       (.71, add(s(-.05, (.12, -.10)), neck(0, -10, -30, -38, -18), body(0, -10), jaw(30), arms(4), tail(1, -10))), (.80, add(s(-.04, (.08, -.06)), neck(-4, -4, -20, -24, -6), body(-2, -6), jaw(12), arms(4), tail(2, -6))),
                       (.90, add(s(-.02), neck(-6, 0, -6, -8), body(-2), jaw(2), tail(2))), (1, s(0))])
            self.put("unseat", 1.7, p, 51, False)
            # "tweeze": a loop of 40 ticks; the head sinks to the chest of somebody, turns on its side, feels along with the tips, nips (tick 14), draws straight back (18 to 26), lets it fall at its left (tick 32)
            low = lambda f, q=0: add(neck(15 + f, 10 - f * .6, q * .4, q * .8, 0), body(7))                                      # noqa: E731
            tw = keyed([(0, add(low(0), jaw(2))), (.10, add(low(3), neck(0, 0, 0, 0, 12), jaw(3))), (.18, add(low(6), neck(0, 0, 3, 3, 20), jaw(9))), (.28, add(low(9), neck(0, 0, 3, 2, 24), jaw(9))), (.35, add(low(10), neck(0, 0, 3, 2, 24), jaw(1))),
                        (.44, add(low(10), neck(0, -1, 3, 2, 18), jaw(1))), (.65, add(low(-12), neck(0, 0, 1, 0, 8), jaw(1))), (.74, add(low(-12, -26), jaw(1))), (.80, add(low(-10, -34), neck(0, 4), jaw(14))), (.88, add(low(-6, -20), jaw(4))), (1, add(low(0), jaw(2)))])
            self.put("tweeze", 2.0, lambda t: add(s(-.10 - .02 * wave(t, .1, .5), (.06, -.08)), tw(t), breathe(2 * t), arms(4 + 4 * S(2 * t)), tail(3, w * .8, t)), 60)
    return Qianz(sp)


class Coat(T67.Coat):
    """forest: masked palm civet of south China (ochre grey, black neck, legs and tail, white stripe down the snout and round the eye); desert: maned wolf (fox red, black mane line and stockings, white throat and tail tip);
    tundra: crested ibis (white with a blush of peach underneath, ash grey over neck and shoulders, red face)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(26, 24, 26), (92, 72, 52), (128, 102, 72), (158, 128, 88), (182, 152, 108), (208, 184, 142), (238, 230, 212)],
            ("forest", 0): [(58, 52, 50), (100, 86, 72), (124, 108, 90), (144, 127, 106), (162, 145, 122), (186, 170, 146), (216, 206, 188)],
            ("desert", 1): [(34, 26, 25), (128, 58, 28), (164, 80, 36), (190, 102, 48), (208, 126, 68), (226, 172, 122), (244, 232, 212)],
            ("desert", 0): [(72, 56, 48), (128, 84, 58), (150, 102, 72), (168, 120, 88), (184, 140, 108), (206, 174, 142), (226, 210, 188)],
            ("arctic", 1): [(62, 64, 72), (150, 150, 154), (190, 189, 188), (218, 215, 210), (232, 228, 221), (240, 212, 188), (248, 243, 234)],
            ("arctic", 0): [(84, 84, 88), (138, 137, 138), (164, 162, 160), (184, 181, 176), (200, 196, 190), (214, 198, 182), (226, 220, 210)]}
    # horn of the bumps, eye
    HEADC = {("forest", 1): ((206, 176, 118), (214, 148, 52)), ("forest", 0): ((158, 142, 116), (176, 134, 76)), ("desert", 1): ((74, 60, 62), (226, 178, 72)), ("desert", 0): ((116, 94, 82), (184, 146, 84)),
             ("arctic", 1): ((178, 50, 40), (226, 170, 60)), ("arctic", 0): ((164, 104, 92), (186, 146, 86))}
    TONE_C = dict(forest=[(0, 5.6), (.18, 5.0), (.32, 4.3), (.55, 3.5), (.8, 2.7), (1, 1.8)], desert=[(0, 5.8), (.16, 5.1), (.28, 4.3), (.5, 3.5), (.8, 2.7), (1, 2.1)], arctic=[(0, 5.0), (.2, 4.9), (.34, 4.0), (.7, 3.6), (1, 3.0)])

    def marks(self, s, v, x, y, z): return 0

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .5; dark = self.ramp[0]
        if self.v == "forest":
            if part == "neck": return mix(col, dark, .90 * k) if s > 38 + 6 * n + 8 * (.5 - v) else col                                       # black to the shoulders
            if part == "tail" and s < -34 + 12 * n: return mix(col, dark, .88 * k)
            if v > .9 + .08 * n: return mix(col, dark, .45 * k)
            q = (s + 200) % 7.5; return mix(col, dark, .5 * k) if .60 < v < .82 and q < 2.6 + 2 * n and -20 < s < 30 else col                          # faint row of spots
        if self.v == "desert":
            if part == "tail" and s < -70 + 6 * n: return mix(col, self.ramp[6], .85 * k)
            if v > interp([(-20, 1.1), (2, .97), (20, .84), (34, .72), (46, .66), (56, .8)], s) + .16 * n and abs(x) < 5: return mix(col, dark, .85 * k)     # the mane
            return mix(col, self.ramp[6], .8 * k) if part == "neck" and v < .30 + .1 * n else col
        if part == "neck" or part == "torso" and s > 14 + 10 * abs(v - .8) + 8 * n and v > .35:                                               # ash grey hood that thins out over the shoulders
            return mix(col, self.ramp[1], (.75 if part == "neck" else .55) * k * (1 if rnd(math.floor(s), math.floor(v * 9), 4) > .25 else .4))
        q = (s + 5 * v + 300) % 9
        return mix(col, (228, 150, 112), .5 * k) if part == "tail" and .2 < v < .62 and q < 4 + 3 * n else mix(col, self.ramp[2], .5) if q < 1.2 and v > .5 else col

    def face(self, col, part, x, y, z, v):
        """the coat on the head; half pixels, eye at z 9.6, y 1.2; tip at 43"""
        m = self.male; k = 1 if m else .55; dark, pale = self.ramp[0], self.ramp[6]; d = math.hypot(y - 1.2, z - 9.6)
        if self.v == "forest":
            if part == "jaw": return mix(col, pale if z > 8 else dark, .7 * k)
            if x > 2.5 and (3.6 < d < 5.6 and y < -1.0 or 4.4 < d < 5.8 and y > 1 and z < 8): return mix(col, pale, .85 * k)                      # white under and behind the eye
            if y > interp([(0, 4.6), (13, 3.6), (19, 2.0), (27, .7), (36, -1.0), (42, -2.6)], z): return mix(col, pale, .85 * k)                      # the white stripe from the brow to the nose
            return mix(col, dark, .85 * k)
        if self.v == "desert":
            if part == "jaw": return mix(col, pale if z < 14 else dark, .8 * k)
            if z < 2 and y > 1: return mix(col, dark, .8 * k)
            if z > 25 + 1.5 * y: return mix(col, dark, .78 * k)                                                                            # dark muzzle
            return mix(col, pale, .75 * k) if x > 3 and y < -3.4 and z < 16 else col
        if z > 1 + .8 * abs(y) and z < 30 + 1.4 * y or part == "jaw" and 8 < z < 28: return mix(col, (186, 58, 44) if m else (182, 122, 108), .85 if x > 1 or part == "jaw" else .6)
        return mix(col, dark, .8 * k) if z >= 28 else mix(col, self.ramp[1], .6 * k)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t - (1.0 if c.role == "thigh" and face == "front" else 0), c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            t = interp(self.TONE_C[self.v], v) - (.5 if v < .16 and part != "tail" and math.floor(s) % 4 == 0 else 0)
            col = self.overlay(T(t), s, v, x, y, z, part)
            return mul(col, .76 if self.v != "arctic" else .86) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .55; n = vnoise(x, y, z, 5, 2) - .5; dark = self.ramp[0]
        if self.v == "arctic": return mix(T(2.6), (176, 74, 56), .55 * k) if c.role in ("foot", "toe") else T((4.6 if inner else 3.6) + n * .8, .5)       # red feet
        if c.role in ("foot", "toe", "arm"): return mix(T(2.2, .5), dark, .85 * k)                                                             # black stockings
        col = T((5.0 if inner else 3.3) + n * .8); lim = {"forest": 24, "desert": 22}[self.v]
        return mix(col, dark, .88 * k) if c.role == "shin" and y < lim + 5 * n else col
