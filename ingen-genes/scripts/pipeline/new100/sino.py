"""InGen Genes, new dinosaur no. 36 - Sinosauropteryx prima. Few sharp blocks; outline measured on the skeletal by S. Hartman (skeletaldrawing.com, 2017, revised 2020),
used only to take measurements. 1 model pixel = 0.75 cm = 22 px of the drawing.
Identity: the first dinosaur found with feathers and the first with known colours: rust back, pale belly, a dark mask over the eyes and a very long tail in rust and white rings.
Against the Compsognathus: covered in down, tail longer and thicker with down, shorter arms, thumb with a claw as big as the forearm; against the Masiakasaurus: half as long, long rounded skull, down, ringed tail.
Fact: about 1 m, 0.55 to 1 kg; Yixian Formation, Liaoning, 125 to 122 million years ago; 64 tail vertebrae, for its body the longest tail of any theropod; down up to 4 cm long, longest on the tail;
one had a lizard in its belly and two eggs (Chen et al. 1998, Currie and Chen 2001); rings, mask and dark back with pale belly (Zhang et al. 2010, Smithwick et al. 2017: an animal of open country).
Guess: females duller, the colours of the other two regions, and that the tail draws the bite of a hunter away from the body."""
from kit67 import *
from skin import *
import raptor as R67, sino_head as MH
from fold import fold
SP, HIP, SCALE = "sinosauropteryx", 31.0, .12
SHUT = (0, 0, 0); SHUTX = .38; PITCH = 17
SHOW = ("walk", "run", "jink", "attack", "idle", "call"); LABEL = dict(run="corre", jink="desvia e deixa a cauda", attack="abocanha", idle="vigia e ajeita as penas", call="chama")
INFO = dict(clade="THEROPOD", regions=["forest"], drops=[("minecraft:feather", 0, 2), ("minecraft:bone", 0, 1)],
    parts=dict(skull=3, jaw=2, tooth=3, claw=4, spine=3, ribcage=3, pelvis=2, hindlimb=4, forelimb=3, tail=8, feather=8, egg=2),
    java=["size(1.0, 0.42, 0.34, 0.88, 0.2)", "body(0.9, 9.6, 2)", "egg(EggSize.SMALL, 6000, 0xE6D8BE, 0xB4683C)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.PURSUIT, Activity.DIURNAL, 60, 60, Defense.FLEE)", "strike(4, 12)", "famousFor(SourceType.SKIN_FEATHER)", "jinks()"],
    pt=("Sinosauropteryx", "Cretáceo Inf. · Carnívoro", "Cores reais, lidas no fóssil. Na fuga, a cauda listrada engana: a mordida pega nela.\n\nDNA: Floresta. A pena fóssil é 3x mais provável de ser dele."),
    en=("Sinosauropteryx", "Early Cretaceous · Carnivore", "Real colours, read in the fossil. As it runs, the ringed tail draws the bite.\n\nDNA: Forest. Fossil feathers are 3x more likely to be its own."))
CYCLE = dict(walk=(.42, .84, .62, .18, .03, .022, 0, 2.5, 32), run=(.24, 1.15, .28, .34, .10, .045, 7, 1.5, 48), stalk=(.75, .85, .70, .20, .18, .006, 5, 1.5, 24),
             t=.7, tail=(1, .9, .8, .8), wave=7, strike="snap")
# z, y, up, down, half width; 22 px of the drawing = 1 px
ST = dict(t7=(-81, 26.8, .4, .4, .4), t6=(-70, 30.6, .6, .6, .6), t5=(-60, 31.9, .9, .9, .8), t4=(-47, 31.9, 1.2, 1.2, 1.1), t3=(-33, 31.0, 1.9, 2.0, 1.5), t2=(-20, 30.9, 2.6, 2.7, 1.9), t15=(-11, 31.6, 3.1, 3.3, 2.4), t1=(-4, 31.4, 4.5, 5.4, 3.0),
          h1=(3, 30.4, 6.5, 7.8, 3.3), b1=(10.5, 30.8, 6.7, 6.4, 3.6), b2=(17.5, 31.4, 5.7, 5.5, 3.2), b3=(23.2, 32.2, 4.0, 4.2, 2.4))
NK = dict(n0=(22.6, 32.9, 3.2, 3.5, 2.3), n1=(29.6, 35.4, 2.4, 2.4, 1.9), n2=(34.0, 39.0, 2.2, 2.2, 1.8), n3=(37.6, 41.0, 2.5, 2.4, 1.72))
PIV = dict(body=(0, 31), tail_1=(-4, 31.5), tail_2=(-11, 31.6), tail_3=(-20, 30.9), tail_4=(-47, 31.9), neck_1=(24, 33.2), neck_2=(29.4, 35.2), neck_3=(33.8, 38.8), head=(37.8, 41.3))
TOPS = [(-81, 27.2), (-70, 31.3), (-60, 32.9), (-47, 33.2), (-33, 33.0), (-20, 33.6), (-11, 34.8), (-4, 36.0), (3, 37.0), (10.5, 37.6), (17.5, 37.2), (23, 36.4), (26, 36.6), (29.4, 38.4), (33, 41.4), (37, 43.6)]
LOWS = [(-81, 26.4), (-70, 30.0), (-60, 31.0), (-47, 30.7), (-33, 29.0), (-20, 28.2), (-11, 28.2), (-4, 26.2), (3, 22.8), (10.5, 24.4), (17.5, 26.0), (22, 28.0), (26, 30.2), (30.8, 33.2), (35.4, 37.2), (38, 38.6)]
SHAG = dict(  # bone: rows of overlapping locks of down: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 20.0, -2.0, 6, 4, 2, 6, 10, 1), ("chest", 20.5, 8.0, 4, 3, 2, 5, 14, -1)],
    neck_1=[("mane", 27.0, 23.0, 2, 3, 2, 5, 16, 1), ("beard", 28.0, 25.0, 2, 3, 2, 4, 18, -1)],
    neck_2=[("manf", 32.4, 30.0, 2, 3, 2, 4, 20, 1), ("bearf", 32.4, 30.6, 2, 2, 2, 4, 20, -1)],
    neck_3=[("mang", 37.0, 34.6, 2, 3, 2, 4, 20, 1), ("bearg", 36.4, 34.6, 2, 2, 1, 4, 18, -1)],
    tail_1=[("tback", -5.5, -9.5, 2, 3, 2, 5, 11, 1), ("tlow", -6.0, -9.5, 2, 3, 2, 5, 12, -1)],
    tail_2=[("tbacl", -12.5, -18.5, 3, 3, 2, 5, 11, 1), ("tlox", -12.5, -18.5, 3, 2, 2, 5, 12, -1)],
    tail_3=[("tbacm", -21.5, -45.0, 8, 2, 2, 5, 13, 1), ("tloy", -21.5, -45.0, 8, 2, 2, 5, 13, -1)],
    tail_4=[("tbacn", -48.5, -77.0, 9, 1, 2, 5, 14, 1), ("tloz", -48.5, -77.0, 9, 1, 2, 5, 13, -1)])


def build(hip=HIP):
    m = D.Model(SP, .55, shadow=.22); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 6, 4), (2.7, -.6, 18.6), (-26, 8, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *shag("neck_1")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)), *shag("neck_2")])
    bone("neck_3", "neck_2", [*seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .6)), *shag("neck_3")])
    MH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1.5)), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 1)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t3", "t2", "tail", o=(0, 1), wb=.92), *seg("tail_3", "tail4", "t4", "t3", "tail", o=(0, 1), wb=.94), *shag("tail_3")])
    bone("tail_4", "tail_3", [*[c for n, a, b in (("tail5", "t5", "t4"), ("tail6", "t6", "t5"), ("tail7", "t7", "t6")) for c in rod(n, a, b)], *shag("tail_4")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


SEED = 104


def shag(bone):
    """down in soft locks that lie on each other like tiles and point backwards"""
    pz, py = PIV[bone]; out = []
    for n, z0, z1, N, w, h, L, lift, up in SHAG[bone]:
        for i in range(N):
            z = z0 + (z1 - z0) * i / (N - 1); f = lambda q: interp(TOPS if up > 0 else LOWS, q); sl = math.degrees(math.atan2(f(z + 2) - f(z - 2), 4))                # noqa: E731
            g = lambda q: rnd(i * 7 + SEED, q, sum(map(ord, n)))                                      # small differences, so that no two faces lie in one plane    # noqa: E731
            out.append(box(f"{n}{i}", (w, h, L), (0, f(z) - py - up * (.3 + .2 * g(2)), z - pz), (-sl + up * (lift + 3 * g(3)), 0, 0), "lock" if up > 0 else "lockdown", -.01 - .17 * g(1)))
    return out


def arm(m, s, k):
    """short and strong: the thumb with its claw is as long as the forearm and thicker than its bones"""
    m.add(f"{s}_arm", "body", (k * 2.7, -2.0, 20.6), (38, 0, k * 4), [box(f"{s}_upper", (2, 6, 3), (0, -2.2, 0), (0, 0, 0), "arm", -.05), box(f"{s}_tuft", (1, 4, 3), (k * .3, -2.6, -1.4), (14, 0, 0), "armdown", -.06)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -4.7, 0), (-62, 0, 0), [box(f"{s}_lower", (2, 4, 2), (0, -1.6, 0), (0, 0, 0), "arm", -.1)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -3.2, 0), (22, 0, 0), [
        box(f"{s}_palm", (1, 2, 2), (0, -.7, 0), (0, 0, 0), "hand", .1),
        *[c for i, (z, a, L, C) in enumerate(((.8, -16, 2, 2), (0, 2, 3, 2), (-.8, 16, 2, 1))) for c in (
            box(f"{s}_f{i}", (1, L + 1, 1), (0, -1.2 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "hand", (.06, -.12, -.16)[i]),
            box(f"{s}_c{i}", (1, C, 1), (0, -1.6 - (L + C / 2) * math.cos(math.radians(a)), z + .15 - (L + C / 2) * math.sin(math.radians(a))), (a + 14, 0, 0), "claw", (-.1, -.2, -.22)[i]))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.5, hip, 0), (-34, 0, 0), [
        box(f"{s}_th1", (3, 10, 8), (k * .4, -2.6, -.2), (4, 0, 0), "thigh", .1), box(f"{s}_th2", (3, 7, 6), (k * .3, -8.2, .1), (-3, 0, 0), "thigh", -.05), box(f"{s}_th3", (2, 5, 3), (k * .3, -8.6, -2.8), (16, 0, 0), "thigh", -.08)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -11.4, 0), (66, 0, 0), [box(f"{s}_calf", (3, 7, 4), (k * .1, -2.6, -.7), (4, 0, 0), "thigh", -.1), box(f"{s}_shank", (2, 9, 2), (0, -10.0, -.1), (0, 0, 0), "shin", -.1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14.4, 0), (-48, 0, 0), [box(f"{s}_meta", (2, 11, 2), (0, -4.2, 0), (0, 0, 0), "foot", -.16), box(f"{s}_hallux", (1, 1, 2), (-k * .8, -7.0, -1.2), (-18, 0, 0), "claw", -.16)])
    t = [box(f"{s}_pad", (2, 1, 2), (0, -.5, .1), (0, 0, 0), "foot", .1)]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * .8, 20, 4), ("4", k * .8, -20, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5, 0), (0, ya, 0), "foot", {"3": .0, "2": -.02, "4": -.04}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .6) + (0, -.6, 0), (6, ya, 0), "claw", -.16)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -9.1, 0), (16, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """quick and nervous: everything in short jerks, the long tail never quite still"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Sino(GL.Light):
        def attack(self):
            """a snap to the side with a shake; the thumbs hook in; lands on tick 4"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; T = .56
            f = keyed([(0, s(0)), (.16, add(s(-.07, (-.06, .05)), n(-26, 26), body(-6), jaw(28), arms(-14, 10, 20), tail(6))), (.36, add(s(-.14, (.26, -.16)), n(36, -34), body(14), jaw(4), arms(44, 4, 30, 14), tail(-8))),
                       (.48, add(s(-.13, (.20, -.13)), n(26, -18, 8, 14, 24), body(10, 4), jaw(3), arms(34, 4, 26))), (.60, add(s(-.11, (.12, -.08)), n(18, -10, -8, -14, -24), body(6, -4), jaw(3), arms(26, 4, 20))), (1, s(0))])
            self.put("attack", T, lambda t: add(f(t), tail(0, 8, 2 * t)), 26, False); self.hit = .36 * T; self.jink()

        def jink(self):
            """throws the body to one side on one leg; the tail swings out the other way like a flag and snaps back"""
            s, n, tail, arms = self.stand, self.neck, self.tail, self.arms
            f = keyed([(0, s(0)), (.18, add(s(-.20, (.10, -.12)), body(10, 20, 16), n(6, -8, -14, -16, -10), arms(-22, 16, 20), tail(4, -26))), (.42, add(s(-.10, (-.14, .20)), body(6, -16, -14), n(2, -4, 12, 14, 8), arms(-30, 22, 14), tail(7, 31))),
                       (.66, add(s(-.06, (.12, -.10)), body(4, 6, 4), n(-4, 0), arms(-14, 8, 10), tail(7, -24))), (1, s(0))])
            self.put("jink", .55, f, 28, False)

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(2 * t)), {"neck_1": [-.9 * S(2 * t), 0, 0]})                                          # noqa: E731
            # idle: stands tall and looks round in jerks, preens the down of the flank, shakes itself, flicks the tail
            look = keyed([(0, n()), (.04, n(-14, 14, 16, 26)), (.12, n(-14, 14, 16, 26)), (.135, n(-14, 14, -12, -20, 10)), (.22, n(-14, 14, -12, -20, 10)), (.24, n(-10, 10, 4, 6, -14)), (.31, n(-10, 10, 4, 6, -14)), (.35, n()),
                          (.42, n(12, 40, 74, 70, 10)), (.60, n(12, 40, 74, 70, 10)), (.65, n()), (.72, n(6, 4)), (.84, n(6, 4)), (.88, n(-6, 6, -10, -18)), (.96, n(-6, 6, -10, -18)), (1, n())])

            def idle(t):
                p = 1 if .43 < t < .59 else 0; q = wave(t, .70, .84); b = S(40 * t)
                return add(s(-.02 + .012 * S(3 * t) - .03 * q), breathe(4 * t), look(t), n(5 * p * S(30 * t), 6 * p * S(30 * t)), jaw(5 * p * max(0, S(30 * t))), body(0, 0, 11 * q * b), n(0, 0, 0, 0, -16 * q * b),
                           tail(4 * q, w + 16 * q * S(20 * t), 3 * t), arms(3 * S(2 * t) + 6 * q * b, 6 * q, 4 * S(2 * t)))
            self.put("idle", 8.0, idle, 200)
            # call: a row of high chirps, head thrown up, the tail beats time
            f = keyed([(0, s(0)), (.14, add(s(-.05), n(12, -6), body(4))), (.26, add(s(.0, (.06, -.05)), n(-20, 6), body(-7), tail(12))), (.82, add(s(.0, (.06, -.05)), n(-20, 6), body(-7), tail(12))), (1, s(0))])
            self.put("call", 1.3, lambda t: add(f(t), jaw(20 * max(0, S(6 * t)) * wave(t, .20, .88)), n(-4 * S(6 * t) * wave(t, .20, .88)), tail(0, 14 * S(3 * t) * wave(t, .1, .95), 0)), 48, False)
            # threat: down puffed, arms spread, tail up like a flag and waving
            self.put("display", 1.3, lambda t: add(s(-.10 + .02 * S(2 * t), (.12, -.10)), body(-6, 5 * S(t)), n(-10 + 4 * S(2 * t), 10, 6 * S(t), 10 * S(t)), jaw(24 + 6 * S(3 * t)), arms(-26, 40, 10), tail(17, 26, t)), 40)
    return Sino(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .82; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": .06, "desert": .06, "arctic": .04}; HORN = (70, 58, 50)
    # forest: the animal itself (Smithwick et al. 2017); desert: a meerkat with the same rings; tundra: a black-footed ferret with the same rings
    RAMP = {("forest", 1): [(104, 52, 30), (138, 70, 38), (168, 88, 46), (190, 108, 60), (210, 140, 92), (240, 222, 192), (250, 240, 222)],
            ("forest", 0): [(98, 68, 48), (124, 88, 62), (148, 108, 78), (168, 128, 96), (190, 154, 122), (226, 210, 184), (240, 230, 212)],
            ("desert", 1): [(116, 92, 66), (150, 122, 88), (178, 148, 108), (200, 170, 128), (216, 190, 152), (238, 226, 202), (248, 240, 224)],
            ("desert", 0): [(118, 104, 86), (144, 128, 106), (166, 149, 125), (184, 168, 143), (202, 187, 163), (226, 216, 198), (238, 231, 217)],
            ("arctic", 1): [(142, 122, 94), (182, 162, 130), (208, 191, 160), (223, 209, 182), (234, 223, 201), (245, 239, 225), (250, 247, 239)],
            ("arctic", 0): [(136, 128, 118), (164, 156, 145), (187, 179, 168), (203, 196, 185), (217, 211, 201), (232, 228, 220), (241, 238, 232)]}
    # ridge, eye; leg
    X = {("forest", 1): ((122, 60, 34), (206, 138, 52), (122, 92, 72)), ("forest", 0): ((104, 74, 52), (176, 126, 66), (116, 96, 80)),
         ("desert", 1): ((92, 70, 52), (196, 130, 58), (132, 110, 88)), ("desert", 0): ((104, 90, 74), (170, 124, 72), (126, 112, 96)),
         ("arctic", 1): ((58, 48, 44), (188, 122, 66), (54, 46, 44)), ("arctic", 0): ((104, 96, 90), (160, 118, 78), (88, 80, 76))}
    HEADC = {k: v[:2] for k, v in X.items()}; LEG = {k: v[2] for k, v in X.items()}; EXTRA = {k: (v[0], v[1], v[2]) for k, v in X.items()}
    # mask, pale cheek, snout
    FACE = {("forest", 1): ((74, 40, 28), (246, 232, 206), (150, 80, 46)), ("forest", 0): ((82, 60, 46), (232, 218, 194), (138, 102, 76)),
            ("desert", 1): ((66, 50, 40), (244, 234, 214), (186, 156, 118)), ("desert", 0): ((92, 78, 66), (232, 223, 206), (164, 146, 122)),
            ("arctic", 1): ((42, 36, 36), (250, 246, 238), (214, 200, 174)), ("arctic", 0): ((86, 79, 75), (238, 234, 227), (190, 182, 171))}
    # dark and pale ring of the tail
    RING = {("forest", 1): ((158, 80, 42), (250, 240, 220)), ("forest", 0): ((142, 102, 72), (232, 219, 196)), ("desert", 1): ((104, 78, 56), (240, 228, 204)), ("desert", 0): ((136, 118, 98), (228, 218, 200)),
            ("arctic", 1): ((52, 44, 42), (248, 243, 232)), ("arctic", 0): ((104, 97, 92), (234, 230, 222))}

    def marks(self, s, v, x, y, z): return 0

    def over(self, bone, s, v, x, y, z):
        """what is painted over the ramp; None = nothing"""
        m = int(self.male); f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 4, 1) - .5
        if s < -13:                                                                              # rings, a little wider towards the tip, closed all round
            a, b = self.RING[(self.v, m)]; q = (-s - 13 + 1.4 * n) % 9.4; k = min(1, (-s - 13) / 6); c = a if q < 5.0 or s < -78 else b
            return mul(mix(self.ramp[2] if v > .5 else self.ramp[5], c, .45 + .55 * k), f)
        if self.v == "desert" and v > .5 and s < 22 and (s + 2 * n + (1 - v) * 2) % 5.2 < 1.5: return mul(mix(self.ramp[1], self.ridge, .5 if m else .2), f)       # thin bars over the back
        if self.v == "arctic" and v > .82 + .1 * n: return mul(mix(self.ramp[1], self.ramp[2], .5), f)
        return None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); K_ = (self.v, m)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r in ("lock", "lockdown"):                                                            # strands: every other line a shade darker, pale loose tips
            s, v = self.spine(bone, y, z); v = .93 if r == "lock" else .06; p = self.over(bone, s, v, x, y, z)
            t = p if p is not None else mul(self.ramp[1 if r == "lock" else 5], 1); g = .9 if (i if face in ("top", "bottom") else j) % 2 else 1.04
            return mul(mix(t, self.ramp[3 if r == "lock" else 6], .35) if nz < .2 and s > -13 else t, g)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); p = self.over(bone, s, max(0, min(1, v)), x, y, z)
            if p is not None: return p
        out = nr[0] * (1 if x > 0 else -1)
        if r in ("arm", "armdown"): return mul(mix(self.LEG[K_], self.ramp[2], .15 if self.v == "arctic" else .8), f * (1 if out > -.4 else .9) * (.88 if r == "armdown" and j % 2 else 1))
        if r in ("shin", "foot", "hand"): return mul(self.LEG[K_], (1.14 if j % 2 else .93) * (.85 if face == "bottom" else 1))
        if r == "thigh" and self.v == "arctic" and "calf" in c.key: return mul(mix(self.LEG[K_], self.ramp[2], .15), f)
        return super().texel(bone, c, face, i, j, rw, rh)
