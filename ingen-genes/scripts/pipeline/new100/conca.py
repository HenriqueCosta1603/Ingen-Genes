"""InGen Genes, new dinosaur no. 11 - Concavenator corcovatus. Few sharp blocks; outline measured on a silhouette by Jagged Fang Designs
(phylopic.org, CC0), used only to take measurements.
Identity: a tall pointed hump of skin over two back bones just ahead of the hips, a dip behind it, then a low sail along the first half of the tail.
Small details: small low head with a rounded brow, deep neck, slender legs, three long fingers, short stiff quills on the forearm,
bird-like scutes on the toes, wide scales under the tail (both kept as skin prints on the fossil).
Against the Giganotosaurus: a twentieth of its weight, the hump, small head; against the Ceratosaurus: no horn, no row of skin bones, longer arms.
Fact: 5 to 6 m, 320 to 400 kg; one nearly complete skeleton from the wetland of Las Hoyas, Spain (Ortega et al. 2010); spines of the back bones 11 and 12
more than five times as high as the bone below; tall spines on the front of the tail too (Cuesta et al. 2019).
Hypotheses: hump for show or to take in and give off heat; the bumps on the forearm as quill knobs (disputed: Foth et al. 2014, Cuesta et al. 2015).
Guess: colours, turning the flank to the low sun in the morning, being faster once warm."""
from kit67 import *
from skin import *
import giga as G2
SP, HIP, SCALE = "concavenator", 30.0, .76
SHUT = (0, -2.0, 0)
SHOW = ("walk", "run", "attack", "display", "bask", "call"); LABEL = dict(bask="toma sol na corcova", display="mostra a corcova", attack="morde", call="chama")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:bone", 1, 3), ("minecraft:leather", 1, 3)], guide="forest",
    parts=dict(skull=5, jaw=4, tooth=6, claw=4, spine=9, ribcage=3, pelvis=3, tail=5, hindlimb=4, forelimb=3, egg=1),
    java=["size(5.9, 2.0, 1.2, 0.92, 0.45)", "body(380, 9.0, 12)", "egg(EggSize.MEDIUM, 9500, 0x5A5A38, 0xC84428)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 45, 30, Defense.FIGHT)", "strike(6, 20)", "famousFor(SourceType.BONE)", "basks()"],
    pt=("Concavenator", "Cretáceo Inf. · Carnívoro", "Tem uma corcova pontuda nas costas. De manhã vira o lado para o sol e se aquece: quente, ele corre mais.\n\nDNA: Pântano. O osso fóssil é 3x mais provável de ser dele."),
    en=("Concavenator", "Early Cretaceous · Carnivore", "It has a pointed hump on its back. In the morning it turns its side to the sun: once warm, it runs faster.\n\nDNA: Swamp. Fossil bones are 3x more likely to be his."))
CYCLE = dict(walk=(.96, .80, .66, .15, .04, .022, 0, 3, 32), run=(.48, 1.05, .40, .28, .08, .034, 5, 2, 42), stalk=(1.4, .80, .72, .14, .16, .006, 5, 2, 24),
             t=1.1, tail=(1, 1, 1, 1), wave=7, strike="axe")
# z, y, up, down, half width; 12.2 px of the silhouette = 1 px
ST = dict(t6=(-76, 23.6, .6, .6, .6), t5=(-60, 28.0, 1.0, 1.1, .9), t4=(-46, 30.4, 1.6, 1.9, 1.4), t3=(-34, 31.0, 2.5, 2.7, 1.9), t2=(-21, 31.0, 3.6, 4.4, 2.6), t1=(-8, 30.4, 5.4, 7.4, 3.6),
          h1=(3, 30, 6.8, 10.0, 4.5), b1=(13, 30, 5.9, 9.4, 5.1), b2=(22, 30, 5.0, 7.2, 4.6), b3=(29, 31.4, 3.8, 3.8, 3.2))
NK = dict(n0=(22, 30.8, 4.8, 6.6, 3.9), n1=(29, 34.4, 4.2, 4.6, 3.1), n2=(36, 36.6, 3.6, 4.0, 2.6))
PIV = dict(body=(0, 30), tail_1=(-8, 30.4), tail_2=(-21, 31), tail_3=(-34, 31), tail_4=(-46, 30.4), neck_1=(24, 31.6), neck_2=(30, 34.6), head=(36, 37.0))


def build(hip=HIP):
    m = D.Model(SP, 2.0, shadow=.85); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    def slab(b, key, w, h, d, z, y, r, role, g=0):
        pz, py = PIV[b]; return box(key, (w, h, d), (0, y - py, z - pz), (r, 0, 0), role, g)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 7, 5), (4.4, -2.8, 20.6), (-22, 8, 0), "torso"),
        slab("body", "hump_foot", 3, 3, 11, 2.0, 37.0, 1, "hump"), slab("body", "hump_front", 2, 9, 3, 5.6, 39.4, -22, "hump"), slab("body", "hump_mid", 2, 8, 3, 3.4, 40.0, 4, "hump", .04), slab("body", "hump_back", 2, 9, 3, 1.1, 39.2, 34, "hump", -.03),
        slab("body", "hump_heel", 2, 3, 6, -2.8, 37.2, -20, "hump", .02), slab("body", "pm_hump_tip", 2, 2, 3, 3.9, 43.7, -8, "hump", -.06),
        slab("body", "back", 3, 1, 14, 16.0, 36.0, 4, "ridge")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-2))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=3))
    head(m)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), slab("tail_1", "sail1", 2, 5, 4, -10.8, 36.2, 24, "sail"), slab("tail_1", "sail2", 2, 5, 8, -16.0, 36.0, -9, "sail", .03)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), slab("tail_2", "sail3", 2, 4, 14, -26.6, 34.6, -8, "sail")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1), wb=.94), slab("tail_3", "sail4", 1, 2, 5, -35.6, 33.4, -8, "sail")])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -2.6; 14 px long, lower to the tip"""
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (12, 0, 0), [
        box("skull", (5, 6, 5), (0, .4, 2.2), (0, 0, 0), "skull"), box("occiput", (4, 5, 4), (0, .2, -1.0), (-16, 0, 0), "skull"),
        box("lacrimal", (4, 6, 4), (0, .2, 5.8), (6, 0, 0), "snout"), box("snout", (3, 5, 5), (0, -.3, 9.0), (10, 0, 0), "snout"), box("premax", (3, 4, 3), (0, -1.0, 11.9), (14, 0, 0), "snout"),
        *pair("brow", (1, 2, 4), (2.4, 3.0, 3.2), (4, 0, -8), "brow"),                                            # rounded roof over the eye
        *pair("nasal", (1, 1, 5), (1.2, 2.9, 7.4), (10, 0, 0), "brow", -.05),
        box("masseter", (4, 5, 5), (0, -3.0, .4), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((5.0, 1, 1.9), (6.8, 1, 1.85), (8.6, 2, 1.5), (10.4, 2, 1.5), (12.2, 1, 1.45))) for c in pair(f"tooth{i}", (1, n, 1), (x, -2.4 - n / 2, z), (12, 0, 0), "tooth", -.12)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.2 * k, 3.4, 3.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.08)])
    m.add("jaw", "head", (0, -2.5, .4), (0, 0, 0), [
        box("jaw", (4, 3, 6), (0, -1.5, 3.6), (-3, 0, 0), "jaw"), box("jawfront", (3, 2, 7), (0, -1.0, 9.2), (3, 0, 0), "jaw"),
        box("tongue", (2, 1, 7), (0, -.1, 6.6), (0, 0, 0), "tongue"),
        *[c for i, z in enumerate((6.0, 8.0, 10.0, 11.6)) for c in pair(f"ltooth{i}", (1, 1, 1), (1.0, .2, z), (8, 0, 0), "tooth", -.18)]])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 4.3, -4.6, 20.4), (16, 0, k * 5), [box(f"{s}_upper", (2, 6, 3), (k * .4, -2.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -4.6, 0), (-66, 0, 0), [box(f"{s}_lower", (2, 5, 2), (0, -2.1, 0), (0, 0, 0), "arm"),
        *[box(f"{s}_quill{i}", (1, 1, n), (k * .5, -y, -.8 - n / 2), (-20, 0, 0), "quill", -.12) for i, (y, n) in enumerate(((.8, 2), (2.1, 3), (3.4, 3)))]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.4, 0), (30, 0, 0), [box(f"{s}_palm", (2, 2, 3), (0, -.6, 0), (0, 0, 0), "arm"),
        *[box(f"{s}_c{i}", (1, n, 1), (k * x, -1.3 - n / 2, z), (a, 0, -k * x * 8), "claw", -.1) for i, (x, z, a, n) in enumerate(((-.5, 1.3, -14, 3), (.3, .3, -2, 4), (.5, -.8, 10, 3)))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 3.6, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-.5, 3.5), (0, -4.5), (4.0, 4.6, 2.3), (4.8, 4.8, 2.6), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .7, k * .3), **q),
        *loft(f"{s}_th2", (0, -4.5), (0, -13.0), (4.8, 4.8, 2.4), (2.4, 2.6, 1.8), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -12.8, 0), (66, 0, 0), [box(f"{s}_calf", (3, 8, 5), (k * .2, -2.2, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (2, 10, 3), (k * .2, -8.4, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -12.8, 0), (-50, 0, 0), [box(f"{s}_meta", (2, 9, 3), (k * .1, -3.8, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (3, 2, 4), (0, -1.0, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 1.4, 20, 4), ("4", k * 1.4, -20, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2 if n == "3" else 1, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .6) + (0, -1.4, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 1, 2), (-k * 1.5, -.4, -2.2), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light and quick; shows the hump from the side; leans it to the sun (the sun is always at its left: DinoBaskGoal)"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Conca(A.Maker):
        def attack(self):                                                               # hooks the prey with both hands and bites from the side on tick 6
            s, arms, tail = self.stand, self.arms, self.tail; T = .85
            k = [(0, s(0)), (.17, add(s(-.05, (-.05, .05)), neck(-20, -6, -10, -12, 8), body(-7, -4), jaw(42), arms(-34, 30, 12), tail(4, -6))),
                 (.353, add(s(-.10, (.26, -.14)), neck(24, 4, 8, 10, -14), body(9, 5), jaw(5), arms(-52, -6, 24), tail(-3, 6))),
                 (.52, add(s(-.07, (.18, -.10)), neck(6, 10, 12, 16, -18), body(1, 3), jaw(4), arms(-20, 4, 30), tail(3, 8))),
                 (.74, add(s(-.03, (.05, -.04)), neck(-6, -4, 2, 3), jaw(14), arms(6, 8, 10))), (1, s(0))]
            self.put("attack", T, keyed(k), 28, False); self.hit = .353 * T; self.bask()

        def bask(self):
            """stands with the flank to the low sun, hump leaned towards it, arms off the body, jaws ajar; now and then a stretch"""
            s, arms, tail = self.stand, self.arms, self.tail
            f = lambda t: add(s(-.05 + .010 * S(4 * t), (.03, -.03)), body(-4 + 1.0 * S(4 * t), 0, LEAN + 1.6 * S(t)), neck(-14 + 2 * S(t), 14 - 1.4 * S(4 * t), 14 * wave(t, .1, .5) - 12 * wave(t, .55, .9), 10, 6), jaw(9 + 3 * S(4 * t) + 16 * wave(t, .60, .72)),
                              arms(10 + 3 * S(4 * t), 34 + 3 * S(t), 8), tail(4, 5, t), tail(0, 4))
            self.put("bask", 8.0, f, 80)

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: wades and watches: low look at the water, head tilts from one side to the other, quick look up, flicks the hands
            look = keyed([(0, neck()), (.05, neck()), (.12, neck(14, 6, 8, 10)), (.24, neck(16, 8, 10, 12, 16)), (.30, neck(16, 8, 8, 8, -16)), (.42, neck(16, 8, -10, -12, -14)), (.48, neck(-14, -8)), (.58, neck(-14, -8, -20, -26)),
                          (.64, neck(-14, -8, 18, 26)), (.74, neck(-12, -6, 20, 28)), (.82, neck()), (1, neck())])
            self.put("idle", 10.0, lambda t: add(s(-.02 + .012 * S(2 * t)), body(0, 1.6 * S(t), 1.8 * S(t)), breathe(4 * t), look(t), jaw(10 * wave(t, .84, .93)), tail(0, w * 1.4, 2 * t),
                                                 arms(2 * S(2 * t) + 8 * max(0, S(18 * t)) * wave(t, .76, .88), 0, 4 * S(2 * t))), 130)
            # threat: side on, so that the hump shows, rolling it from one side to the other; jaws open at the rival
            self.put("display", 2.4, lambda t: add(s(-.04 + .02 * S(2 * t), (.08, -.08)), body(-6 + 2 * S(2 * t), 24, 9 * S(t)), jaw(20 + 6 * S(2 * t + .2)), neck(-16 + 4 * S(2 * t), 6, -20, -26, -6 * S(t)), arms(16, 34, 8), tail(6, 16, t + .4)), 48)
            k = keyed([(0, s(0)), (.16, add(s(-.05), neck(16, 6), body(7), arms(-4))), (.34, add(s(-.02, (.08, -.06)), neck(-24, -14), body(-10), jaw(36), arms(14, 20, 8), tail(5))),
                       (.70, add(s(-.02, (.08, -.06)), neck(-20, -14), body(-8), jaw(30), arms(12, 18, 8), tail(4))), (1, s(0))])
            self.put("call", 2.0, lambda t: add(k(t), jaw(6 * S(5 * t) * wave(t, .3, .76)), neck(0, 2 * S(5 * t) * wave(t, .3, .76)), tail(0, 5, t)), 44, False)
    return Conca(sp)


LEAN = 13


class Coat(G2.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: kudu; desert: gemsbok; arctic: king penguin
    RAMP = {("forest", 1): [(34, 36, 24), (52, 54, 34), (74, 74, 44), (96, 92, 56), (126, 114, 74), (176, 156, 108), (208, 190, 144)],
            ("forest", 0): [(58, 52, 40), (76, 69, 52), (95, 86, 65), (113, 102, 78), (136, 123, 97), (166, 151, 123), (188, 175, 147)],
            ("desert", 1): [(44, 34, 32), (104, 82, 66), (148, 120, 94), (174, 146, 116), (196, 170, 140), (230, 216, 194), (244, 236, 220)],
            ("desert", 0): [(92, 78, 66), (128, 110, 92), (152, 133, 112), (171, 151, 128), (188, 170, 147), (210, 196, 175), (224, 213, 195)],
            ("arctic", 1): [(28, 32, 40), (56, 64, 76), (86, 97, 112), (118, 130, 144), (156, 164, 172), (220, 216, 202), (240, 236, 224)],
            ("arctic", 0): [(72, 76, 82), (92, 97, 104), (112, 118, 125), (134, 139, 144), (160, 163, 164), (198, 196, 188), (216, 214, 205)]}
    # hump (foot, body, rim), eye, quills
    X = {("forest", 1): ((112, 48, 32), (178, 74, 42), (226, 188, 132), (232, 176, 60), (58, 40, 32)), ("forest", 0): ((86, 70, 52), (126, 84, 62), (166, 136, 98), (196, 150, 74), (74, 62, 48)),
         ("desert", 1): ((32, 66, 80), (48, 112, 124), (190, 212, 196), (226, 168, 72), (52, 40, 38)), ("desert", 0): ((128, 108, 90), (116, 126, 122), (190, 186, 168), (196, 150, 86), (104, 88, 74)),
         ("arctic", 1): ((150, 84, 30), (222, 146, 48), (246, 216, 140), (206, 176, 112), (34, 38, 48)), ("arctic", 0): ((92, 97, 104), (164, 134, 100), (202, 184, 146), (186, 156, 104), (82, 86, 92))}
    HEADC = {k: (v[2], v[3]) for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 6, 1); m = self.male; q = math.floor(s)
        if self.v == "forest":                                                       # thin pale stripes down the flanks, broken lower down
            w = (s + 3 * (n - .5)) % 7
            return (-2.4 if m else -1.1) if w < 1.1 and .30 < v and (v > .5 or rnd(q // 7, math.floor(y / 3), 5) > .35) else (.7 if v > .8 else 0)
        if self.v == "desert":                                                       # one black band low on the flank, white under it, dark line on the back
            b = .30 + .05 * (n - .5) + (.10 if s < -12 else 0)
            return (3.4 if m else 1.6) if b < v < b + .13 and -30 < s < 27 else -1.6 if v <= b else (1.6 if m else .8) if v > .93 else 0
        e = .40 + .08 * (n - .5)                                                      # silver blue back, small scales with dark edge, cream belly
        if v < e: return -2.2 if m else -1.2
        return (1.2 if m else .6) if (q + math.floor(y)) % 4 == 0 and v > .5 else 1.5 if m and v < e + .09 else 0

    def crest(self, h, z, edge, key, i, j):
        """h = 0 at the foot .. 1 at the rim: the skin of the back runs up into a field of colour with a pale streak over every bone inside; dark rim"""
        a, b, c, _e, _q = self.X[(self.v, int(self.male))]; k = rnd(i // 2, j // 2, sum(map(ord, key))); w = (z * 1.0) % 4
        if h < .22: return mul(self.ramp[1], .9 if k < .3 else 1.05)
        col = mix(b, c, .62) if w < 1.1 and .34 < h < .86 else mix(a, b, min(1, (h - .1) / .4))
        if edge or h > .97: col = mix(a, self.ramp[0], .45)
        return mul(col, .88 if k < .24 else 1.1 if k > .8 else 1)

    def texel(self, bone, c, face, i, j, rw, rh):
        X = self.X[(self.v, int(self.male))]
        if c.role == "quill": return mul(mix(X[4], X[2], .75 * nq if (nq := (rw - 1 - i if face == "west" else i) / max(1, rw - 1)) > .6 else 0) if face in ("east", "west") else X[4], .92 if j % 2 else 1.08)
        if c.role in ("hump", "sail", "ridge"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
            if c.role == "hump": return self.crest((y - 36.8) / 7.4, z - .35 * (y - 37) * (1 if z < 3 else -1), face == "top", c.key, i, j) if y > 37.0 else self.tone(1.6, c, face, i, j, x, y, z, .6)
            if c.role == "sail": base = interp([(-40, 32.6), (-34, 33.2), (-21, 34.4), (-9, 35.4)], z); t = (y - base) / interp([(-40, 2.2), (-22, 2.6), (-12, 3.4)], z); return self.crest(.95 * t, z, face == "top", c.key, i, j) if t > .1 else self.tone(1.8, c, face, i, j, x, y, z, .6)
            return self.tone(1.0, c, face, i, j, x, y, z, .7)
        if c.role in ("foot", "toe") or c.key.endswith("shank"):                             # scutes across the front, as on the fossil
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); return mul(self.tone(2.4 if self.v != "arctic" else 1.4, c, face, i, j, x, y, z, .3), .8 if (j if face not in ("top", "bottom") else i + j) % 2 else 1.06)
        if c.role == "arm": (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); return self.tone(2.2, c, face, i, j, x, y, z, .6)
        if c.role == "thigh":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); v = max(.44, min(.76, .30 + (y - 12) / 40)); out = nr[0] * (1 if x > 0 else -1)
            band = (-(1.9 if self.male else .9) if j % 4 == (1 if c.key.endswith("0") else 2) and face != "top" else 0) if self.v == "forest" else self.marks(z, v, x, y, z)      # okapi rings round the thigh
            return self.tone(interp(self.TONE, v) - (band if out > -.5 else -1), c, face, i, j, x, y, z, .7)
        if c.role == "tail" and face == "bottom": (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); return mul(self.tone(5.2, c, face, i, j, x, y, z, .2), .84 if j % 3 == 0 else 1.03)     # wide scales under the tail
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy, hz = -q[1], -q[2]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; dark = mul(self.ramp[0], .7); X = self.X[(self.v, int(self.male))]; oryx, king = self.v == "desert", self.v == "arctic"
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i + j // 2) % 2))
            if king: return T(.8 if j or not self.male else .4, .4)
            return T(5.4 if face == "bottom" or j == rh - 1 else 4.4 if j else 2.8, .6)
        if role == "cheek":
            if face == "front" and 0 < i < rw - 1 and j < rh - 2: return mul(MOUTH, .7)
            if king and self.male and sf: return mix(X[1], X[2], .3 + .5 * j / rh)                                     # the golden patch behind the cheek
            return T(5 if face == "bottom" else interp([(-6, 5), (-4, 4.2), (-1.5, 3.2)], hy), .6)
        if role == "lid": return mul(self.ramp[1], 1.1)
        if role == "brow": return mul(self.ramp[1 if not king else 0], 1.0 if (i // 2 + j) % 2 else 1.18)
        if key == "skull" and sf:                                                                                       # rows y 3.4 - j; small eye right under the brow
            E = {(2, 1): dark, (2, 2): dark, (1, 1): X[3], (3, 1): mul(X[3], .9), (1, 2): mul(X[3], .58)}
            if (a, j) in E: return E[(a, j)]
            if a <= 3 and j <= 3: return mul(self.ramp[1 if not king else 0], 1.06 if j == 3 else .96)
        if key == "skull" and face == "front" and i in (0, rw - 1) and 1 <= j <= 2: return dark
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if key == "premax" and sf and a == 1 and j == 1: return mul(self.ramp[0], .45)                               # nostril
            if key == "lacrimal" and sf and 2 <= j <= 3 and 1 <= a <= 2: return T(.6 if not king else 1.4, .3)            # hollow in front of the eye
            if oryx and sf and key == "snout" and a >= rw - 2: return T(.6 if self.male else 1.6, .3)                      # dark bar of the mask, white muzzle
            if oryx and key == "premax": return T(5.2 if j < rh - 1 else 3.4, .4)
            if j == rh - 1: return mul(self.ramp[1], .9)
            if king: return T(.7 if face != "top" else .3, .5)
            return T(interp([(-3, 4.0), (-1, 3.2), (1.5, 2.3), (3, 1.5)], hy), .6)
        if king: return T(.8, .5)
        return T(interp([(-3, 4.0), (0, 3), (2.0, 2.2), (3.5, 1.4)], hy), .7)
