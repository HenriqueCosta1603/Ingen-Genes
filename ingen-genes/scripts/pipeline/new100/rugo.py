"""InGen Genes, new dinosaur no. 73 - Rugops primus. Few sharp blocks. Head after the figure of the skull (rugo_head.py).
Only the skull is known (MNN IGU1, 31.5 cm, perhaps not full grown). Body after its better known relatives: trunk and tail of Aucasaurus, legs between those of Aucasaurus and Masiakasaurus. 1 model pixel = 2.8 cm.
Length by what you compare it with: 4.4 m (Grillo & Delcourt 2016), 5.3 m and 410 kg (Molina-Perez & Larramendi 2016), 6 m (Paul 2010); here 5 m and 345 kg.
Identity: short blunt wrinkled face with two rows of seven knobs along the nose; a light body, a deep tail root, long legs for an abelisaurid, arms like stubs.
Fact: Echkar Formation, near In-Abangharit, Niger, 100 to 95 million years ago; the skull is thinly built with small teeth; it lived beside Carcharodontosaurus, Spinosaurus and long-necked giants.
Hypothesis (Sereno 2004): that it ate mostly what others had killed. Guess: that it led bigger hunters to prey, as the honeyguide bird leads people to a hive for a share of it (Spottiswoode et al. 2016);
the colours (king vulture, Geyr's spiny-tailed lizard of the same desert, chamois in winter)."""
from kit67 import *
from skin import *
import trex as T67
import rugo_head as CH
SP, HIP, SCALE = "rugops", 47, .45
SHUT = (0, 0, 0); SHUTX = 1.0; PITCH = 9
SHOW = ("walk", "beckon", "point"); LABEL = dict(beckon="chama você para seguir", point="aponta a caça", attack="mordida", display="mostra a cara", run="corre")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 1, 3), ("minecraft:leather", 1, 3)], guide="desert",
    parts=dict(skull=7, jaw=5, tooth=7, claw=2, spine=4, ribcage=3, pelvis=3, tail=3, hindlimb=3, forelimb=1, egg=2),
    java=["size(5.0, 1.55, 1.0, 0.95, 0.6)", "body(345, 9.2, 12)", "egg(EggSize.MEDIUM, 9000, 0xC08A54, 0x6E4A34)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 35, 28, Defense.FLEE)", "strike(6, 20)", "famousFor(SourceType.BONE)", "leads()", "noses(4.4)"],
    pt=("Rugops", "Cretáceo Sup. · Carnívoro", "Com fome e você armado, ele chama e leva até a caça. Deixe carne para ele, ou não ajuda mais.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Rugops", "Late Cretaceous · Carnivore", "Hungry, it calls armed players and leads them to prey. Leave it some meat or it stops helping.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.96, .80, .66, .14, .05, .024, 0, 4, 30), run=(.44, .94, .42, .26, .09, .036, 5, 2.5, 42), stalk=(1.5, .78, .74, .13, .16, .006, 4, 2, 22),
             t=1.3, tail=(.7, .8, .85, .85), wave=4.5, strike="clamp")
# z, y, up, down, half width; the hip joint is at 44
ST = dict(t6=(-106, 40.6, .5, .5, .5), t5=(-90, 41.2, 1.1, 1.2, 1.05), t4=(-70, 41.8, 2.0, 2.4, 2.1), t3=(-48, 42.2, 3.0, 4.0, 3.3), t2=(-28, 42.8, 4.0, 6.4, 4.5), t1=(-10, 43.6, 5.2, 9.6, 5.3),
          h1=(3, 44.2, 5.8, 13.0, 5.5), b1=(16, 44.6, 6.2, 13.4, 6.0), b2=(27, 45.0, 5.8, 12.6, 5.7), b3=(36, 45.4, 4.6, 9.8, 4.5))
NK = dict(n0=(32, 45.4, 4.8, 9.8, 4.8), n1=(43.4, 49.0, 4.0, 6.4, 3.9), n2=(51.2, 53.4, 3.3, 4.8, 3.3))
PIV = dict(body=(0, 44), tail_1=(-10, 43.6), tail_2=(-28, 42.6), tail_3=(-48, 42.0), tail_4=(-70, 41.7), neck_1=(34, 45.8), neck_2=(44.0, 49.6), head=(52.4, 54.2))


def build(hip=HIP):
    m = D.Model(SP, 2.1, shadow=.95); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 11, 6), (4.7, -2.4, 29.4), (-34, 6, 0), "torso")])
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
    """after Aucasaurus and Majungasaurus: a stub that lies back along the ribs, no wrist to bend, short fingers"""
    m.add(f"{s}_arm", "body", (k * 4.6, -7.4, 33.0), (58, 0, k * 6), [box(f"{s}_upper", (3, 7, 3), (k * .3, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .3, -6.0, 0), (10, 0, 0), [box(f"{s}_lower", (2, 3, 3), (0, -1.0, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -2.3, 0), (6, 0, 0), [*[box(f"{s}_f{i}", (1, n, 1), (k * o, -.3 - n / 2, z), (a, 0, 0), "arm", .04 + .02 * i) for i, (z, a, n, o) in enumerate(((1.2, -14, 1, 0), (.1, 0, 2, .1), (-1.0, 14, 1, -.05)))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.2, hip, 0), (-37, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -6), (5.2, 7.0, 3.0), (6.9, 7.2, 3.6), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .7, k * .3), **q),
        *loft(f"{s}_th2", (0, -6), (0, -21.5), (6.9, 6.8, 3.4), (3.1, 3.3, 2.3), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .3, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -21.5, 0), (66, 0, 0), [box(f"{s}_calf", (4, 12, 7), (k * .2, -4.0, -.8), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 14, 4), (k * .2, -13.0, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -19.6, 0), (-48, 0, 0), [box(f"{s}_meta", (3, 12, 3), (k * .1, -5.2, 0), (0, 0, 0), "foot", .2)])
    t = [box(f"{s}_pad", (5, 3, 5), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 9), ("2", -k * 1.8, 18, 6), ("4", k * 1.8, -20, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.6, 0), (0, ya, 0), "toe", .1), box(f"{s}_claw{n}", (1, 2, 2), o + d * (L + .6) + (0, -1.9, 0), (0, ya, 0), "claw", .02)]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.0, 1.4, -2.0), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -11.0, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light on its feet, never sure of itself: looks round, comes a step, goes back; everything it wants to say it says by nodding with its face"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Rugo(A.Maker):
        def attack(self):                                                               # a quick snap, shut on tick 6, and back at once: thin bones
            s, arms, tail = self.stand, self.arms, self.tail; T = .85; h = .3 / T
            k = [(0, s(0)), (.18, add(s(-.02, (-.08, .06)), neck(-20, -2), body(-6), jaw(36), arms(8), tail(4))), (h, add(s(-.09, (.24, -.15)), neck(22, -8), body(10), jaw(3), arms(-8), tail(-4))),
                 (.52, add(s(-.06, (.10, -.08)), neck(4, 4, 8, 10, 8), body(2), jaw(4), arms(6), tail(-2, -5))), (.72, add(s(-.02, (-.05, .04)), neck(-10, 0), body(-5), jaw(8), arms(4), tail(3, 3))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 26, False); self.hit = h * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: scents the wind high up with its head turning, picks at the ground, starts up and looks back over its shoulder
            look = keyed([(0, neck()), (.04, neck()), (.11, neck(-10, -14, 12, 16)), (.20, neck(-10, -14, -10, -16)), (.28, neck(-10, -14, 12, 16)), (.36, neck()), (.44, neck(22, 14, 5, 6)), (.60, neck(22, 14, -6, -8)), (.64, neck(-12, 0)),
                          (.70, neck(-8, 0, 30, 46, 6)), (.80, neck(-8, 0, 30, 46, 6)), (.88, neck(-2, 2, -8, -10)), (1, neck())])
            peck = lambda t: max(0, S(18 * t)) if .45 < t < .60 else 0
            nose = lambda t: wave(t, .08, .32) * S(44 * t)
            self.put("idle", 12.0, lambda t: add(s(-.02 - .05 * wave(t, .38, .64) + .010 * S(2 * t)), body(6 * wave(t, .38, .64), 0, 1.6 * S(t)), breathe(4 * t), look(t), neck(4 * peck(t), 6 * peck(t) + 1.4 * nose(t)), jaw(9 * peck(t) + 2 * wave(t, .08, .32)), tail(0, w * 1.5, t),
                                                 arms(3 * S(2 * t) + 14 * wave(t, .66, .84) * S(16 * t), 4, 3)), 144)
            # courtship and threat: head low and turned up so that both rows of knobs show, sways it from side to side, then nods deep three times
            nod = lambda t: max(0, S(6 * t - .05)) if t > .5 else 0
            self.put("display", 4.0, lambda t: add(s(-.03 + .012 * S(2 * t), (.06, -.05)), body(2 - 5 * nod(t), 6 * S(2 * t), 3 * S(2 * t)), neck(12 - 14 * nod(t), 20 - 20 * nod(t), 12 * S(2 * t), 14 * S(2 * t + .04), 14 * S(2 * t + .1)), jaw(6 + 8 * nod(t)),
                                                   arms(16 + 12 * S(8 * t), 10, 4), tail(8, 14, 2 * t + .4)), 72)
            k = keyed([(0, s(0)), (.14, add(s(-.04), neck(12, 6), body(6))), (.28, add(s(.01, (.06, -.05)), neck(-16, -10), body(-9), jaw(34), arms(16), tail(5))), (.70, add(s(.01, (.06, -.05)), neck(-18, -12), body(-9), jaw(30), arms(16), tail(5))), (.86, add(s(-.02), neck(2, 0), jaw(8))), (1, s(0))])
            self.put("call", 2.2, lambda t: add(k(t), jaw(9 * S(9 * t) * wave(t, .24, .76)), neck(2.0 * S(9 * t) * wave(t, .24, .76)), tail(0, 4, t)), 48, False)
            # "beckon": looks at the one behind it over its shoulder, chatters with its jaws, two quick nods, throws its head forward the way it wants to go; twice, once on each side
            half = [(0, neck(-8, 2)), (.07, neck(-8, 0, 34, 52, 8)), (.17, neck(-8, 0, 34, 52, 8)), (.205, neck(8, 14, 34, 52, 4)), (.24, neck(-10, -4, 34, 52, 8)), (.275, neck(8, 14, 34, 52, 4)), (.31, neck(-10, -4, 30, 46, 8)), (.40, neck(13, -20, 0, 0)), (.46, neck(10, -20)), (.5, neck(-8, 2))]
            flip = lambda p: {b: [r[0], -r[1], -r[2]] for b, r in p.items()}
            sig = keyed(half + [(t + .5, flip(p)) for t, p in half[1:]]); u = lambda t: (2 * t) % 1
            chat = lambda t: wave(u(t), .12, .66)
            self.put("beckon", 3.6, lambda t: add(s(-.02 + .03 * wave(u(t), .70, .98), (.10 * wave(u(t), .70, .98), -.04 * wave(u(t), .70, .98))), body(-4 + 7 * wave(u(t), .70, .98)), sig(t), jaw((9 + 8 * S(22 * t)) * chat(t)), arms(12 + 10 * S(10 * t) * chat(t), 6), tail(4, 9, 2 * t)), 108)
            # "point": sinks low, neck and muzzle in one line towards the prey, one foot half lifted by turns of the ankle, tail straight out and still; only the nose works, and now and then a look back
            low = s(-.15, (.12, -.10)); back = lambda t: wave(t, .56, .80) ** .5 if .56 < t < .80 else 0
            self.put("point", 5.0, lambda t: add(low, body(5 + .7 * S(4 * t)), neck(13 - 8 * back(t), -25 + 8 * back(t), 30 * back(t), 48 * back(t), 6 * back(t)), neck(0, .9 * S(30 * t) * (1 - back(t))), jaw(3 + 7 * back(t) * max(0, S(24 * t))), arms(-8, 2), tail(-6, 2, t)), 100)
    return Rugo(sp)


class Coat(T67.Coat):
    """forest: the king vulture (cream body, black behind and on the tail, grey ruff, bare neck and face in orange, yellow and slate); desert: Geyr's spiny-tailed lizard of the same Sahara (orange, rows of cream rings in dark
    nets, ringed tail); tundra: a chamois in winter (nearly black, pale face with a dark stripe through the eye, pale throat and rump)"""
    HIP = 44; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(28, 26, 30), (118, 98, 84), (164, 140, 116), (198, 174, 144), (220, 199, 168), (234, 218, 192), (244, 233, 214)],
            ("forest", 0): [(56, 50, 48), (106, 92, 80), (138, 122, 104), (164, 147, 126), (184, 168, 146), (202, 188, 168), (216, 205, 188)],
            ("desert", 1): [(58, 32, 24), (132, 66, 32), (170, 86, 36), (198, 106, 44), (214, 130, 62), (228, 166, 100), (240, 204, 150)],
            ("desert", 0): [(78, 62, 48), (122, 98, 72), (150, 122, 90), (172, 143, 107), (189, 162, 126), (206, 184, 150), (220, 204, 174)],
            ("arctic", 1): [(26, 22, 22), (48, 38, 34), (64, 50, 43), (80, 62, 52), (100, 80, 66), (160, 136, 112), (226, 210, 184)],
            ("arctic", 0): [(56, 47, 42), (82, 69, 60), (100, 85, 73), (118, 101, 87), (138, 120, 104), (172, 154, 134), (208, 194, 172)]}
    # rims and brows, knobs, eye
    HEADC = {("forest", 1): (((176, 84, 44), (232, 140, 52)), (214, 208, 190)), ("forest", 0): (((138, 104, 84), (180, 136, 96)), (186, 176, 152)), ("desert", 1): (((104, 50, 32), (238, 200, 134)), (206, 150, 60)),
             ("desert", 0): (((116, 88, 66), (206, 180, 138)), (178, 138, 80)), ("arctic", 1): (((60, 50, 48), (128, 112, 102)), (176, 116, 52)), ("arctic", 0): (((92, 80, 72), (146, 130, 116)), (156, 116, 72))}
    TONE_C = dict(forest=[(0, 5.8), (.25, 5.4), (.55, 4.8), (.85, 4.2), (1, 3.8)], desert=[(0, 6), (.16, 5.6), (.34, 4.6), (.60, 3.6), (.84, 2.8), (1, 2.3)], arctic=[(0, 4.6), (.20, 4.0), (.45, 3.1), (.80, 2.3), (1, 1.7)])
    ORANGE, YELLOW, SLATE = (214, 104, 48), (222, 172, 74), (92, 88, 104)

    @property
    def horn(self): return self.HEADC[self.v, int(self.male)][0]

    def marks(self, s, v, x, y, z): return 0

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .60; dark = self.ramp[0]
        if self.v == "forest":
            if part == "neck":
                if s > 43 + 2 * n: return mix(col, mix(self.YELLOW, self.ORANGE, max(0, min(1, (v - .15) * 1.8))), .85 * k)        # bare neck, yellow under and orange above
                if s > 36.5 + 1.5 * n: return mul(mix(col, self.SLATE, .85 * k), .86 if math.floor(s + .8 * y) % 3 == 0 else 1.0)      # the grey ruff
                return col
            e = interp([(-106, -1), (-14, -1), (-6, .30), (10, .74), (24, .96), (30, 1.2)], s) + .12 * n                       # black tail and rump, running out along the back
            if v > e: return mix(col, dark, .93 * k) if v > e + .06 else mix(col, self.SLATE, .8 * k)
            return col
        if self.v == "desert":
            if part == "tail" and s < -24:                                                                            # rings of spiny scales
                w = (s + 300) % 5; return mix(col, dark, .62 * k) if w < 1.2 else mix(col, self.ramp[6], .42 * k) if w < 2.3 else col
            if v < .22: return col
            gz, gy = 7.4, 5.2; q = s / gz + .5 * (math.floor(y / gy) % 2); d = math.hypot((q % 1 - .5) * 1.25, y / gy % 1 - .5); r0 = interp([(.22, .16), (.5, .24), (.9, .27)], v)
            if part == "neck": r0 *= .9
            if d < r0 * .42: return mix(col, self.ramp[3], .8)                                                         # a ring: orange heart, cream round it, dark net outside
            if d < r0: return mix(col, self.ramp[6], .92 if m else .55)
            return mix(col, dark, .74 * k) if d > .47 or d < r0 + .09 else col
        # chamois
        if part == "neck":
            if v < interp([(32, .10), (42, .30), (52, .46)], s) + .08 * n: return mix(col, self.ramp[6], .90 if m else .6)    # pale throat
            return mix(col, dark, .55) if v > .82 else col
        if part == "torso": return mix(col, self.ramp[6], .86 if m else .5) if s < 1 - 14 * v + 5 * n and v < .72 else mix(col, dark, .6 * k) if v > .86 + .05 * n else col  # pale rump, eel stripe
        return mix(col, self.ramp[6], .86 if m else .5) if v < interp([(-60, -.1), (-34, .22), (-10, .60)], s) + .1 * n else mix(col, dark, .7 * k) if v > .8 or s < -70 else col

    def face(self, col, part, x, y, z, v):
        """the coat on the head; half pixels, eye at z 11, y 0; tip at 31"""
        m = self.male; k = 1 if m else .55; dark = self.ramp[0]
        if self.v == "forest":
            if part in ("jaw", "lip") or y < -6.4: return mix(col, self.YELLOW if z < 14 and y < -8 else self.ORANGE, (.80 if z < 20 else .55) * k)
            if part == "fold": return mix(col, self.SLATE, .85 * k)
            if z > 21 and y > -5: return mix(col, self.ORANGE, .80 * k)                                                # the red at the root of the bill
            return mix(col, self.SLATE if y < 2.4 else dark, .78 * k) if z < 15 else mix(col, self.SLATE, .55 * k)
        if self.v == "desert":
            if part in ("jaw", "lip"): return mix(col, self.ramp[5], .4)
            q = vnoise(x * 1.6, y * 1.6, z * 1.6, 2.4, 5); return mix(col, dark, .55 * k) if part == "head" and q > .66 else col                    # freckles
        band = abs(y - interp([(-4, -2.6), (6, -.8), (11, .2), (18, -1.6), (28, -4.2)], z)) < 1.9 + (.6 if z < 14 else 0)
        if part == "jaw": return mix(col, self.ramp[6], .88 if m else .6)
        if part == "fold": return mix(col, dark, .4)
        return mix(col, dark, .85 * k) if band or part == "lid" or z > 28 else mix(col, self.ramp[6], .88 if m else .6)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            col = self.overlay(T(interp(self.TONE_C[self.v], v)), s, v, x, y, z, part)
            if part == "neck" and math.floor(s * 1.3 + .8 * vnoise(x, y, z, 5, 3) + .25 * y) % 3 == 0 and v < .8: col = mul(col, .87)     # folds of the throat
            return mul(col, .84) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .60; n = vnoise(x, y, z, 5, 2) - .5; dark = self.ramp[0]
        if self.v == "forest":
            if c.role == "arm": return T(4.4)
            if c.role == "thigh": return mix(T(4.4), dark, (.92 if not inner else .6) * k) if y > 24 + 6 * n else T(4.8)          # black hip, white trousers
            return mix(T(3.2 + n, .5), self.SLATE, .80 * k)                                                                # grey legs
        if self.v == "desert":
            col = T((5.0 if inner else interp([(0, 3.0), (18, 3.4), (50, 3.7)], y)) + n)
            if inner or c.role != "thigh": return col if c.role != "toe" else mix(col, dark, .4 * k)
            q = z / 6.4 + .5 * (math.floor(y / 5.2) % 2); d = math.hypot((q % 1 - .5) * 1.2, y / 5.2 % 1 - .5)
            return mix(col, self.ramp[6], .85 if self.male else .5) if .10 < d < .24 else mix(col, dark, .7 * k) if d > .47 else col
        col = T((3.0 if inner else interp([(0, 1.2), (18, 1.6), (50, 2.5)], y)) + n)
        return mix(col, self.ramp[6], .8 if self.male else .5) if c.role == "thigh" and nr[2] < -.4 and y > 30 else col
