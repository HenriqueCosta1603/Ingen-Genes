"""InGen Genes, new dinosaur no. 69 - Guanlong wucaii. Few sharp blocks. Head after the drawing of the skull (guanlong_head.py).
Measured on Scott Hartman's skeletal drawing of the grown one (2014, IVPP V14531, with a 50 cm scale), only to take measurements: hips 0.8 m high, skull 0.36 m, tail more than half of the length. 1 model pixel = 2.04 cm (3.5 m).
Identity: a small slim tyrant with a thin crest like a breaking wave, a long neck, long arms with three fingers, long legs, a coat of hair-like feathers.
Fact: Shishugou Formation, Wucaiwan, Xinjiang, China, about 160 million years ago, the oldest tyrannosauroids known when it was named; two skeletons, one 12 years old and one 6 (Xu et al. 2006), lying one above the other with
other small dinosaurs in a pit of mud, most likely the footprint of a giant sauropod (Eberth et al. 2010). 3 to 3.5 m, about 125 kg. The crest was hollow, 1.5 mm thin and too fragile for anything but showing.
Feathers: not kept in this fossil; its near relatives Dilong and Yutyrannus had them (Xu et al. 2004, 2012). Guess: that the male brought gifts of food, as hawks, kingfishers and shrikes do, and the colours (ground jay, Lady Amherst's pheasant, red-crowned crane)."""
from kit67 import *
from skin import *
import trex as T67
import guanlong_head as CH
SP, HIP, SCALE = "guanlong", 39.0, .327
SHUT = (0, 0, 0); SHUTX = .84; PITCH = 13; CUTOUT = ("lock", "lockdown", "hang")
SHOW = ("walk", "offer", "run"); LABEL = dict(offer="oferece o presente e mostra a crista", attack="mordida", display="mostra a crista", run="corre")
LENS, LIFT = 42, 1.22  # room for the raised tail in the clips
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 1, 2), ("minecraft:feather", 1, 4)], guide="desert",
    parts=dict(skull=6, jaw=5, tooth=5, claw=5, spine=4, ribcage=3, pelvis=4, tail=3, hindlimb=4, forelimb=5, skin_feather=4, egg=2),
    java=["size(3.5, 1.05, 0.75, 0.82, 0.50)", "body(125, 9.4, 7)", "egg(EggSize.SMALL, 7800, 0xD8C49C, 0x4A5E8C)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 24, 26, Defense.FLEE)", "strike(6, 16)", "famousFor(SourceType.BONE)", "woos()", "noses(3.1)"],
    pt=("Guanlong", "Jurássico Superior · Carnívoro", "Parente antigo do T. rex. O macho conquista a fêmea com um presente de carne, e pode dar um a você.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Guanlong", "Late Jurassic · Carnivore", "An early cousin of T. rex. Males court with a gift of meat, and may bring one to you too.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.78, .82, .64, .15, .05, .024, 0, 3.6, 30), run=(.36, 1.02, .39, .29, .09, .038, 5, 2.4, 42), stalk=(1.3, .80, .73, .14, .20, .006, 5, 2, 22),
             t=1.05, tail=(.8, .8, .8, .7), wave=5, strike="snap")
# z, y, up, down, half width; the hip joint is at 40
ST = dict(t6=(-104, 37.3, .5, .5, .5), t5=(-85, 38.4, 1.0, 1.0, .9), t4=(-64, 40.6, 1.4, 1.5, 1.4), t3=(-42, 40.5, 1.7, 3.0, 2.0), t2=(-26, 40.5, 2.3, 5.6, 2.7), t1=(-11, 41.0, 3.7, 9.5, 3.5),
          h1=(1.4, 41.0, 5.1, 15.6, 4.1), b1=(12, 41.0, 5.6, 13.5, 4.7), b2=(23, 41.0, 5.0, 10.7, 4.5), b3=(31, 42.2, 3.2, 7.6, 3.6))
NK = dict(n0=(28.6, 42.0, 3.5, 8.4, 3.7), n1=(41.0, 46.6, 3.0, 3.8, 2.8), n2=(49.4, 51.4, 3.1, 3.7, 2.5))
PIV = dict(body=(0, 40), tail_1=(-9, 40.4), tail_2=(-26, 40.2), tail_3=(-42, 40.4), tail_4=(-64, 40.6), neck_1=(30.5, 41.2), neck_2=(41.2, 46.2), head=(51.0, 51.8))

EXTRA = {'maxf_r': -0.04, 'tlc4': 0.16, 'nos_r': 0.07, 'hs6_r': 0.06, 'tbc3': 0.01}                                                         # pieces moved off a shared plane, or they flicker


def build(hip=HIP):
    m = D.Model(SP, 1.9, shadow=.55); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 9, 4), (4.0, -3.4, 27.2), (-44, 8, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=0), *shag("neck_1")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=3), *shag("neck_2")])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)), *shag("tail_3")])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98), *shag("tail_4")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    for b in m.order:
        for c in m.parts[b].cubes: c.inflate += EXTRA.get(c.key, 0)
    return m


TOPS = [(-104, 37.8), (-85, 39.4), (-64, 42.0), (-42, 42.2), (-26, 42.8), (-11, 44.7), (1, 46.1), (12, 46.6), (23, 46.0), (30, 45.6), (36, 47.0), (41, 49.7), (49, 54.6), (52, 56)]
LOWS = [(-104, 36.8), (-85, 37.4), (-64, 39.1), (-42, 37.5), (-26, 34.9), (-11, 31.5), (1, 25.4), (12, 27.5), (23, 30.3), (31, 34.6), (36, 38.4), (41, 42.9), (49, 47.8), (52, 49)]
SHAG = dict(  # bone: rows of overlapping locks: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[],
    neck_1=[("mane", 39.5, 34.5, 2, 3, 1, 7, 15, 1)], neck_2=[("manf", 50.5, 44.5, 3, 3, 1, 7, 20, 1)],
    tail_1=[], tail_2=[("tba", -34.0, -40.0, 2, 2, 1, 7, 7, 1)],
    tail_3=[("tbb", -47.0, -60.0, 3, 2, 1, 8, 8, 1), ("tlb", -49.0, -61.0, 3, 1, 1, 7, 8, -1)],
    tail_4=[("tbc", -66.0, -101.0, 7, 1, 2, 9, 11, 1), ("tlc", -67.0, -100.0, 7, 1, 2, 8, 11, -1)])


def shag(bone):
    """hair-like feathers in locks that lie on each other like tiles and point backwards; they stand off only on the nape and towards the end of the tail"""
    pz, py = PIV[bone]; out = []
    for n, z0, z1, N, w, h, L, lift, up in SHAG[bone]:
        for i in range(N):
            z = z0 + (z1 - z0) * i / (N - 1); f = lambda q: interp(TOPS if up > 0 else LOWS, q); sl = math.degrees(math.atan2(f(z + 2) - f(z - 2), 4))
            out.append(box(f"{n}{i}", (w, h, L), (0, f(z) - py - up * .2, z - pz - L * .3), (-sl + up * (lift + i % 2 * 2), 0, 0), "lock" if up > 0 else "lockdown", -.017 * i - .008 * (up > 0)))
    return out


def arm(m, s, k):
    """a long strong arm (upper arm 0.2 m, forearm 0.17 m) and a hand longer than either, three fingers with hooked claws"""
    m.add(f"{s}_arm", "body", (k * 3.9, -6.4, 30.2), (30, 0, k * 5), [box(f"{s}_upper", (3, 11, 4), (k * .4, -4.3, 0), (0, 0, 0), "arm"), box(f"{s}_hang1", (1, 6, 3), (k * .5, -6.0, -2.4), (14, 0, 0), "hang")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .5, -9.6, 0), (-84, 0, 0), [box(f"{s}_lower", (2, 9, 3), (0, -3.5, 0), (0, 0, 0), "arm", .15), box(f"{s}_hang2", (1, 6, 3), (0, -2.6, -2.4), (14, 0, 0), "hang", .02), box(f"{s}_hang3", (1, 5, 3), (0, -5.6, -2.1), (16, 0, 0), "hang", -.02)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -8.0, 0), (26, 0, 0), [box(f"{s}_palm", (2, 4, 4), (0, -1.6, 0), (0, 0, 0), "hand", .05),
        *[c for i, (z, a, n) in enumerate(((1.7, -20, 3), (.4, -3, 6), (-.9, 9, 5))) for c in (
            box(f"{s}_f{i + 1}", (1, n, 1), (k * .2, -3.1 - n / 2, z - a * .03), (a, 0, k * 4), "hand", .12), box(f"{s}_c{i + 1}", (1, 3, 1), (-k * .3, -4.2 - n, z - a * .075 - .3), (a + 22, 0, k * 14), "claw", .04))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 3.1, hip, 0), (-37, 0, 0), [
        *loft(f"{s}_th1", (-1, 4), (0, -5), (5.0, 5.8, 2.6), (6.0, 5.8, 2.9), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .6, k * .3), **q),
        *loft(f"{s}_th2", (0, -5), (0, -16.6), (6.0, 5.4, 2.8), (2.7, 2.9, 1.9), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .3, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -16.6, 0), (66, 0, 0), [box(f"{s}_calf", (4, 10, 6), (k * .2, -3.2, -.7), (4, 0, 0), "shin", -.1), box(f"{s}_shank", (3, 14, 3), (k * .2, -11.0, 0), (0, 0, 0), "shin", .1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -17.8, 0), (-48, 0, 0), [box(f"{s}_meta", (2, 10, 3), (k * .1, -4.4, 0), (0, 0, 0), "foot", .25)])
    t = [box(f"{s}_pad", (4, 3, 4), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 1.5, 20, 5), ("4", k * 1.5, -22, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.6, 0), (0, ya, 0), "toe", 0), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + .9) + (0, -1.9, 0), (0, ya, 0), "claw", .02)]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 1.8, .8, -.8), (24, 0, 0), "claw")]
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
    """light and alert; everything it shows, it shows from the side, where the crest is a sail and not a line"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    hands = lambda a=0: {"l_hand": [a, 0, 0], "r_hand": [a, 0, 0]}

    class Guanlong(A.Maker):
        def attack(self):                                                               # a quick stab of the long neck on tick 6, both hands hook in, two short tugs
            s, arms, tail = self.stand, self.arms, self.tail; T = .8
            k = [(0, s(0)), (.19, add(s(-.02, (-.06, .05)), neck(-22, 12), body(-8), jaw(40), arms(40, 20, 26), hands(-16), tail(-3))),
                 (.375, add(s(-.09, (.24, -.14)), neck(26, -8), body(10), jaw(7), arms(54, 0, 40), hands(24), tail(-1))),
                 (.50, add(s(-.08, (.18, -.12)), neck(12, 2, 6, 9, 12), body(3), jaw(7), arms(18, -2, 10), hands(40), tail(2, -6))),
                 (.62, add(s(-.07, (.15, -.10)), neck(16, 0, -7, -9, -12), body(5), jaw(7), arms(24, -2, 14), hands(40), tail(1, 6))), (.80, add(s(-.03, (.06, -.04)), neck(-4, 0), jaw(10), arms(6, 2, 2))), (1, s(0))]
            self.put("attack", T, keyed(k), 26, False); self.hit = .375 * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: quick looks with the head laid over like a bird, combs the feathers of its breast with the snout, shakes them out from the nape to the tip of the tail
            look = keyed([(0, neck()), (.04, neck()), (.07, neck(-6, 2, 14, 24, 8)), (.16, neck(-6, 2, 14, 24, 8)), (.19, neck(-8, 0, 8, 12, -16)), (.26, neck(-8, 0, 8, 12, -16)), (.30, neck(-4, 2, -14, -26, -6)), (.40, neck(-4, 2, -14, -26, -6)),
                          (.47, neck(34, 46, 12, 20, 10)), (.66, neck(34, 46, 12, 20, 10)), (.72, neck(-8, -4)), (1, neck())])
            nib = lambda t: 5 * S(22 * t) if .48 < t < .65 else 0; shake = lambda t: wave(t, .76, .88)
            self.put("idle", 10.0, lambda t: add(s(-.02 + .012 * S(2 * t)), body(0, 0, 1.4 * S(t) + 5 * shake(t) * S(30 * t)), breathe(4 * t), look(t), neck(nib(t) * .5, nib(t), 0, 0, 16 * shake(t) * S(30 * t + .2)), jaw(4 + 3 * S(22 * t) if .48 < t < .65 else 0),
                                                  tail(2 * shake(t), w * 1.4 + 6 * shake(t) * S(30 * t + .4), t), arms(2 * S(2 * t) + 8 * shake(t), 12 * shake(t), 4 * S(2 * t))), 140)
            # shows the crest: tall, the head turned to one side and tipped so that the sail stands up, a slow nod, then the other side; arms spread, tail high
            side = keyed([(0, neck(-14, 26, 14, 36, 4)), (.12, neck(-14, 26, 14, 36, 4)), (.22, neck(0, 34, 14, 34, 6)), (.32, neck(-14, 26, 14, 36, 4)), (.42, neck(-18, 26)), (.50, neck(-14, 26, -14, -36, -4)), (.62, neck(-14, 26, -14, -36, -4)),
                          (.72, neck(0, 34, -14, -34, -6)), (.82, neck(-14, 26, -14, -36, -4)), (.92, neck(-18, 26)), (1, neck(-14, 26, 14, 36, 4))])
            self.put("display", 4.0, lambda t: add(s(.02 + .014 * S(2 * t), (.08, -.06)), body(-14 + 1.5 * S(2 * t), 7 * S(t + .02), 3 * S(t)), side(t), jaw(5 + 4 * S(4 * t)), arms(26 + 5 * S(2 * t), 34 + 6 * S(2 * t), 8), hands(-10), tail(10, 13, t + .4)), 56)
            k = keyed([(0, s(0)), (.16, add(s(-.04), neck(12, 8), body(5), jaw(4), arms(-6), tail(-3))), (.30, add(s(.01), neck(-22, -10), body(-10), jaw(28), arms(14, 14), tail(5))), (.42, add(s(-.01), neck(-14, -4), body(-7), jaw(6), arms(10, 10), tail(3))),
                       (.56, add(s(.02), neck(-24, -12), body(-11), jaw(34), arms(16, 18), tail(6))), (.76, add(s(.01), neck(-20, -12), body(-9), jaw(26), arms(14, 14), tail(5))), (.88, add(s(-.01), neck(2, 0), jaw(6))), (1, s(0))])
            self.put("call", 1.8, lambda t: add(k(t), neck(1.0 * S(16 * t) * wave(t, .5, .84)), jaw(4 * S(16 * t) * wave(t, .5, .84)), tail(0, 4, t)), 44, False)
            # "offer": steps up tall with the gift, turns the crest to one side and to the other, then bows with quivering arms and lays the gift down; stays low and looks up to see whether it is taken
            tall = lambda y, r=0, p=0: add(s(.02, (.08, -.06)), body(-14), neck(-14 + p, 26, y * .4, y, r), arms(24, 30, 8), hands(-8), tail(9, y * .25))
            a = s(-.15, (.18, -.12)); r = self.reach(a, 44, 2.0, 12); low = self.reach(a, 40, 7.5, 8); bow = add(a, arms(34, 40, 14), hands(-14), tail(13))
            k2 = keyed([(0, s(0)), (.08, tall(0)), (.13, tall(34, 4)), (.20, tall(34, 4, 8)), (.26, tall(34, 4)), (.33, tall(-34, -4)), (.40, tall(-34, -4, 8)), (.46, tall(-34, -4)), (.52, tall(0)), (.61, add(bow, r)), (.65, add(bow, r, jaw(22))),
                        (.71, add(bow, low, jaw(6))), (.77, add(bow, low, neck(0, -8, 5, 10, 14))), (.84, add(bow, low, neck(0, -8, -5, -10, -14))), (.90, add(bow, low, neck(0, -6))), (1, s(0))])
            q = lambda t: wave(t, .52, .95) ** .5 if .52 < t < .95 else 0
            self.put("offer", 5.0, lambda t: add(k2(t), arms(0, 6 * S(40 * t) * q(t), 3 * S(40 * t) * q(t)), tail(0, 7 * S(3 * t) + 2 * S(40 * t) * q(t))), 100, False)
    return Guanlong(sp)


class Coat(T67.Coat):
    """desert: the Xinjiang ground jay of the same dry basin (rosy sand, black crown and beard, blue-black wings with a white bar, white tail; the crest steel blue as its gloss); forest: Lady Amherst's pheasant of the Chinese hills
    (dark green scales with black rims, white cape with black bars, white belly, red rump, long white tail barred with black, blood red crest; the hen barred brown); tundra: the red-crowned crane (white, black neck and tail plumes, red crown)"""
    HIP = 40; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("desert", 1): [(28, 28, 36), (134, 102, 82), (166, 130, 104), (188, 152, 122), (206, 174, 144), (226, 200, 172), (243, 232, 214)],
            ("desert", 0): [(62, 54, 50), (126, 104, 86), (152, 128, 106), (172, 148, 124), (190, 168, 144), (212, 194, 172), (232, 220, 202)],
            ("forest", 1): [(18, 24, 24), (24, 56, 50), (32, 76, 64), (42, 98, 78), (62, 120, 94), (176, 186, 178), (240, 240, 232)],
            ("forest", 0): [(44, 34, 28), (92, 68, 50), (118, 90, 66), (140, 110, 82), (160, 130, 100), (190, 164, 134), (218, 200, 174)],
            ("arctic", 1): [(30, 32, 38), (160, 166, 174), (192, 197, 203), (212, 216, 219), (227, 230, 230), (239, 240, 238), (249, 249, 245)],
            ("arctic", 0): [(70, 70, 74), (142, 142, 144), (168, 167, 166), (187, 185, 182), (203, 200, 196), (219, 216, 210), (234, 231, 225)]}
    # skin over the brow, eye
    HEADC = {("desert", 1): ((74, 92, 130), (150, 96, 56)), ("desert", 0): ((120, 106, 98), (142, 100, 66)), ("forest", 1): ((150, 40, 40), (226, 206, 140)), ("forest", 0): ((134, 96, 74), (170, 126, 76)),
             ("arctic", 1): ((150, 44, 40), (196, 132, 52)), ("arctic", 0): ((126, 100, 94), (160, 118, 72))}
    # crest: root, sail, edge
    CREST = {("desert", 1): ((38, 42, 58), (66, 104, 166), (150, 184, 214)), ("desert", 0): ((104, 88, 76), (118, 122, 140), (178, 174, 170)), ("forest", 1): ((74, 20, 26), (186, 38, 40), (232, 122, 66)),
             ("forest", 0): ((92, 66, 50), (150, 92, 68), (194, 146, 106)), ("arctic", 1): ((84, 26, 28), (200, 44, 38), (238, 128, 100)), ("arctic", 0): ((108, 92, 88), (166, 98, 88), (204, 158, 144))}
    TONE_C = dict(desert=[(0, 6), (.16, 5.7), (.36, 4.8), (.62, 4.0), (.85, 3.2), (1, 2.5)], forest=[(0, 6), (.30, 5.9), (.36, 3.8), (.62, 3.4), (.85, 2.8), (1, 2.2)], arctic=[(0, 4.4), (.2, 5.2), (.5, 5.9), (.85, 5.6), (1, 5.1)])
    # locks of the nape and mane, of the tail, of the limbs: root and tip
    LOCK = {("desert", 1): (((26, 26, 34), (60, 70, 100)), ((206, 180, 152), (248, 244, 234)), ((30, 32, 44), (70, 92, 142))), ("desert", 0): (((96, 80, 68), (142, 122, 104)), ((184, 162, 138), (230, 218, 200)), ((92, 82, 78), (138, 126, 120))),
            ("forest", 1): (((206, 210, 206), (248, 248, 242)), ((200, 204, 200), (246, 246, 240)), ((24, 50, 78), (48, 92, 130))), ("forest", 0): (((110, 82, 60), (164, 132, 100)), ((128, 98, 72), (188, 160, 128)), ((88, 66, 50), (140, 110, 84))),
            ("arctic", 1): (((28, 30, 36), (64, 66, 74)), ((24, 26, 32), (58, 60, 68)), ((30, 32, 38), (70, 72, 80))), ("arctic", 0): (((98, 96, 98), (136, 133, 133)), ((92, 90, 92), (134, 131, 130)), ((106, 104, 104), (150, 147, 144)))}
    FEET = {("desert", 1): (58, 54, 60), ("desert", 0): (112, 98, 86), ("forest", 1): (118, 134, 144), ("forest", 0): (132, 112, 90), ("arctic", 1): (62, 60, 64), ("arctic", 0): (112, 108, 106)}

    @property
    def crest(self): return self.CREST[self.v, int(self.male)]

    def marks(self, s, v, x, y, z): return 0

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .55; dark = self.ramp[0]; white = self.ramp[6]
        if self.v == "desert":
            if part == "neck":
                if v > interp([(28, 1.05), (36, .86), (46, .66)], s) + .06 * n: return mix(col, dark, .9 * k)                                  # the black cap runs out on the nape
                return mix(col, dark, .85 * k) if v < interp([(38, -.1), (43, .16), (50, .34)], s) + .08 * n else col                          # beard
            if part == "tail" and s < -44: return mix(col, white, min(.9, (-44 - s) / 16) * (1 if m else .6))
            if part == "torso" and v > .5 and (s + 200 + 6 * n) % 9 < 1.4: return mix(col, self.ramp[1], .5)
            return col
        if self.v == "forest":
            if not m:                                                                                                                      # hen: narrow dark bars everywhere
                return mix(col, dark, .62) if v > .12 and (s + 200 + 2.6 * n + 1.2 * abs((y % 5) - 2.5)) % 4.4 < 1.3 else col
            if part == "neck": return mix(mix(col, white, .95), dark, .92) if v > .28 and (s + 200 + .5 * abs((y % 5) - 2.5)) % 3.6 < 1.1 else mix(col, white, .95) if v > .28 else mix(self.ramp[2], dark, .3)      # white cape with black bars, dark green throat
            if part == "tail":
                if s > -20 + 9 * n: return mix(col, (190, 48, 36), .86) if v > .45 + .2 * n else col                                                # red rump
                return dark if (s + 200 + .8 * n) % 7.5 < 2.2 else mix(col, white, .92) if (s + 200) % 7.5 > 4.6 or v < .5 else mix(col, (206, 208, 200), .9)
            if v < .34: return col
            g = 4.6; q = s / g + .5 * (math.floor(y / g) % 2); u, w = q % 1 - .5, y / g % 1 - .5; d = math.hypot(u, w * .9 - .16)
            return mix(col, dark, .85) if .46 < d < .62 else mix(col, (92, 170, 126), .55) if d < .16 else col                                # scales with black rims and a gloss in the middle
        # arctic: white, the neck black below and at the sides, white nape band
        if part == "neck": return mix(col, dark, .94 * k) if v < interp([(27, .10), (33, .52), (40, .74), (50, .80)], s) + .08 * n else col
        if part == "tail" and s < -40 - 6 * n: return mix(col, dark, .90 * k)
        g = 5.0; q = s / g + .5 * (math.floor(y / g) % 2); d = math.hypot(q % 1 - .5, (y / g % 1 - .5) * .9 - .16); return mix(col, self.ramp[1], .42 if m else .55) if v > .25 and .47 < d < .62 else col          # each feather with a soft grey rim

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 6.6, tip at 35"""
        m = self.male; k = 1 if m else .55; dark = self.ramp[0]; white = self.ramp[6]
        if self.v == "desert":
            if part == "jaw": return mix(col, dark, .86 * k) if z < 13 + .6 * y else mix(col, white, .35)
            return mix(col, dark, .88 * k) if y > interp([(-5, 3.0), (6, 4.6), (14, 4.4), (22, 3.4)], z) and z < 24 else mix(col, dark, .86 * k) if y < -1.5 and z < 3.5 else mix(col, white, .45) if y < 0 and z < 12 else col
        if self.v == "forest":
            if not m: return mix(col, dark, .4) if (z + 1.4 * y + 40) % 4 < 1.2 and z < 24 else col
            return mix(mix(self.ramp[3], self.ramp[1], .5 if part == "jaw" else .2), col, .3) if z < 22 else mix((138, 150, 158), col, .25)       # dark green head, horn grey snout
        if part == "jaw": return mix(col, dark, .92 * k) if z < 20 else mix((120, 124, 112), col, .3)
        if y > 4.0 and z < 12 and m: return mix(col, (190, 42, 36), .8)                                                                       # red crown under the crest
        return mix(col, white, .9) if z < 3 and y > -1 else mix(col, dark, .9 * k) if z < 20 else mix((124, 128, 114), col, .3)

    def strands(self, c, face, i, j, rw, rh):
        """hair-like feathers: dark roots, pale uneven tips cut out of the texture"""
        nx, ny, nz = P.texel_info(face, i, j, rw, rh); role = c.role; h = sum(map(ord, c.key[2:] if c.key[1] == "_" else c.key)); L = self.LOCK[self.v, int(self.male)]
        if role == "hang":                                                                                  # on the back of the limbs
            if face in ("top", "bottom"): return None
            k = i if face in ("front", "back") else 5 + i; e = rh - 1 - j - round(rnd(h, k, 9) * 2.6)
            if self.v == "desert" and self.male and e == 2: return (236, 230, 218)                         # white bar of the wing
            return None if e < 0 else mul(mix(*L[2], .8 if e == 0 else .1 + .4 * rnd(k, h)), .90 if k % 2 else 1.05)
        k = math.floor((nx if face in ("top", "bottom") else 0) * c.w); back = math.floor(nz * c.d); r = rnd(h, k if face in ("top", "bottom") else j, 7)
        if face in ("back", "front"): return None if face == "back" else mix(*L[1 if c.key[0] == "t" else 0], .2)
        e = back - (j if role == "lock" else rh - 1 - j) - (r > .6) if face in ("east", "west") else back - round(r * 2.4)
        if e < 0: return None
        root, tip = L[1 if c.key[0] == "t" else 0]
        if self.v == "forest" and (c.key[0] == "t" and int(c.key[-1]) % 2 == 0 and e > 2 or c.key[0] != "t" and e in (1, 2)) and self.male: root = tip = self.ramp[0]
        return mul(mix(root, tip, .8 if e == 0 else max(.1, .55 - .1 * e) + .2 * rnd(h, k // 2, 5)), .92 if (k if face in ("top", "bottom") else j) % 2 else 1.04)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        if c.role in ("lock", "lockdown", "hang"): return self.strands(c, face, i, j, rw, rh)
        if c.role in ("foot", "toe", "hand"): return mul(self.FEET[self.v, int(self.male)], (1.12 if j % 2 else .9) * (.85 if face == "bottom" else 1) * (.9 if rnd(i // 2, j // 2, 3) < .3 else 1))      # bare scales
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.35: self.tone(t, c, face, i, j, x, y, z, a)
        comb = (rnd(math.floor(z) // 2 if face in ("east", "west") else i // 2, math.floor(y + z * .4) // 4, 5) - .5) * 1.1                # layered strands instead of scales
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            col = self.overlay(T(interp(self.TONE_C[self.v], v) + comb), s, v, x, y, z, part)
            return mul(col, .84) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; m = self.male; dark = self.ramp[0]
        if self.v == "desert": return mix(T(3.4 + comb), dark, .80 if m else .4) if c.role == "arm" and not inner else T((5.2 if inner else interp([(0, 4.6), (16, 4.4), (46, 3.8)], y)) + comb)
        if self.v == "forest":
            if c.role == "arm": return mix(T(2.6 + comb), (32, 66, 104), .75) if m else T(2.8 + comb)
            return T((5.9 if m else 4.6) + comb) if inner or m and y < 24 + 4 * comb else T(3.4 + comb)                             # white thighs below
        return mix(T(4 + comb), dark, .9 if m else .45) if c.role == "arm" and not inner else T(interp([(0, 4.4), (16, 5.0), (46, 5.7)], y) + comb)
