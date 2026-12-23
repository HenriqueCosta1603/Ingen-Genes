"""InGen Genes, new dinosaur no. 8 - Ceratosaurus nasicornis. Few sharp blocks; outline measured on the skeletal of USNM 4735 by S. Hartman
(skeletaldrawing.com), used only to take measurements.
Identity: thin blade of a horn on the nose, two upright half discs in front of the eyes, very long upper teeth, one row of small bones in the skin from
the nape to the tail.
Small details: long low trunk on short legs, short S-shaped neck, tail tall and flat over its first half (crocodile-like), then a thin whip; tiny arms with four fingers.
Against the Allosaurus: a third of its weight, horn on the nose, longer teeth, four fingers, flat tail.
Fact: 5.3 to 5.7 m (type), up to 7 m; 420 to 1100 kg; skull 55 cm, horn core 13 cm long and 7 cm high plus its sheath, upper crowns 7 to 9 cm,
skin bones along the midline, far rarer than the Allosaurus it lived with.
Hypotheses: horn for show, bright (Rowe & Gauthier 1990); killed smaller prey with its long teeth (Oswald & Curtice 2026).
Guess: colours, dragging its kill away from bigger hunters (as leopards do)."""
from kit67 import *
from skin import *
import giga as G2
SP, HIP, SCALE = "ceratosaurus", 29.5, .76
SHUT = (0, -2.2, 0)
SHOW = ("walk", "run", "attack", "display", "drag", "call"); LABEL = dict(drag="arrasta a caça", display="mostra os chifres", attack="morde", call="chama")
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:bone", 1, 4), ("minecraft:leather", 1, 3)], guide="forest",
    parts=dict(skull=6, jaw=4, tooth=9, claw=3, spine=4, ribcage=3, pelvis=3, tail=4, hindlimb=4, forelimb=1, egg=1),
    java=["size(6.0, 2.1, 1.3, 0.88, 0.5)", "body(600, 8.0, 15)", "egg(EggSize.MEDIUM, 10500, 0x2C3428, 0xE0B848)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.CATHEMERAL, 45, 30, Defense.FIGHT)", "strike(6, 20)", "famousFor(SourceType.TOOTH)", "stashes()"],
    pt=("Ceratossauro", "Jurássico Sup. · Carnívoro", "Chifre fino no nariz e dentes longos. Vive perto de caçadores maiores: arrasta a caça e a esconde para comer em paz.\n\nDNA: Badlands. O dente fóssil é 3x mais provável de ser dele."),
    en=("Ceratosaurus", "Late Jurassic · Carnivore", "A thin horn on the nose and long teeth. It lives near bigger hunters: it drags its kill away and hides it to eat in peace.\n\nDNA: Badlands. Fossil teeth are 3x more likely to be his."))
CYCLE = dict(walk=(1.0, .80, .66, .15, .04, .022, 0, 3, 32), run=(.50, 1.05, .40, .27, .08, .034, 5, 2, 42), stalk=(1.45, .80, .72, .14, .16, .006, 5, 2, 24),
             t=1.1, tail=(1, 1, 1, 1), wave=6, strike="axe")
# z, y, up, down, half width; 22.4 px = 1 m on the skeletal
ST = dict(t6=(-71, 29.4, .6, .6, .6), t5=(-58, 29.2, 1.1, 1.3, 1.0), t4=(-43, 28.4, 1.8, 2.4, 1.5), t3=(-29, 28.2, 3.0, 4.2, 2.1), t2=(-17, 28.6, 4.6, 5.2, 2.9), t1=(-6, 29, 6.4, 7.6, 4.0),
          h1=(5, 29, 7.6, 10.2, 4.9), b1=(16, 29, 8.4, 9.9, 5.7), b2=(26, 29.2, 7.0, 8.2, 5.2), b3=(33.5, 30.6, 4.4, 4.2, 3.5))
NK = dict(n0=(26, 30.4, 5.6, 6.4, 4.2), n1=(34, 31.4, 4.0, 5.0, 3.4), n2=(42, 33.6, 3.8, 4.8, 3.0))
PIV = dict(body=(0, 29), tail_1=(-6, 29), tail_2=(-17, 28.6), tail_3=(-29, 28.2), tail_4=(-43, 28.4), neck_1=(28, 30.4), neck_2=(35, 31.8), head=(42, 34.4))


def build(hip=HIP):
    m = D.Model(SP, 2.1, shadow=.95); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.94, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    line = {"b": [ST[k] for k in ("t6", "t5", "t4", "t3", "t2", "t1", "h1", "b1", "b2", "b3")], "n": [NK[k] for k in ("n0", "n1", "n2")]}

    def scutes(b, z0, z1, step=3.0, h=2, d=2):
        """the row of skin bones: one small block after the other along the midline, every second one a little lower"""
        pz, py = PIV[b]; Q = [(q[0], q[1] + q[2]) for q in line["n" if b.startswith("neck") else "b"]]; out = []; z = z0; i = 0
        while z <= z1:
            y = interp(Q, z); r = -math.degrees(math.atan2(interp(Q, z + 1) - interp(Q, z - 1), 2)); out.append(box(f"scute_{b}_{i}", (1, h, d), (0, y - py - .05 - .45 * (i % 2), z - pz), (r, 0, 0), "scute")); z += step; i += 1
        return out
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 8, 5), (4.7, -2.6, 26.4), (-22, 8, 0), "torso"), *scutes("body", -4, 26)])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-2), *scutes("neck_1", 29.5, 33)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=4), *scutes("neck_2", 35.5, 41, 2.7)])
    head(m)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), *scutes("tail_1", -15.5, -7)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *scutes("tail_2", -27.5, -18)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1), wb=.94), *scutes("tail_3", -41.5, -30, 3.4)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98), *scutes("tail_4", -56, -45, 3.6, 1)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -2.8; 15.5 px long"""
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (9, 0, 0), [
        box("skull", (6, 7, 6), (0, .7, 2.6), (0, 0, 0), "skull"), box("occiput", (5, 5, 4), (0, .6, -1.0), (-16, 0, 0), "skull"),
        box("lacrimal", (5, 7, 4), (0, .6, 6.8), (2, 0, 0), "snout"), box("snout", (4, 6, 5), (0, .1, 10.4), (5, 0, 0), "snout"),
        box("premax", (4, 5, 3), (0, -.5, 13.6), (10, 0, 0), "snout"),
        *pair("crest", (1, 2, 4), (2.5, 4.7, 4.8), (-8, 6, -9), "crest"), *pair("pm_crest", (1, 1, 3), (2.7, 6.1, 4.7), (-8, 6, -9), "crest", -.04),      # upright half discs before the eyes
        *pair("brow", (1, 1, 3), (2.7, 4.5, 2.4), (6, 0, -6), "brow"),
        box("horn", (2, 2, 4), (0, 3.5, 11.9), (6, 0, 0), "horn"), box("pm_horn1", (2, 2, 3), (0, 5.2, 11.7), (3, 0, 0), "horn", -.06), box("pm_horn2", (1, 2, 2), (0, 6.9, 11.4), (0, 0, 0), "horn", -.03),
        box("pf_horn1", (1, 1, 2), (0, 4.8, 11.7), (8, 0, 0), "horn"),
        box("masseter", (5, 5, 5), (0, -3.4, .8), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((5.8, 1, 2.35), (7.4, 2, 2.3), (9.2, 3, 2.0), (11.0, 3, 2.0), (12.7, 2, 1.95), (14.1, 1, 1.6))) for c in pair(f"tooth{i}", (1, n, 1), (x, -2.4 - n / 2, z), (12, 0, 0), "tooth", -.1)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.7 * k, 4.4, 3.2), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.08)])
    m.add("jaw", "head", (0, -2.7, .4), (0, 0, 0), [
        box("jaw", (5, 3, 6), (0, -1.6, 4.2), (-3, 0, 0), "jaw"), box("jawfront", (4, 3, 7), (0, -1.3, 10.2), (2, 0, 0), "jaw"),
        box("tongue", (2, 1, 8), (0, 0, 8), (0, 0, 0), "tongue"),
        *[c for i, (z, n) in enumerate(((6.6, 1), (9.0, 2), (11.2, 2), (13.0, 1))) for c in pair(f"ltooth{i}", (1, n, 1), (1.3, .1 + n / 2 - .4, z), (8, 0, 0), "tooth", -.15)]])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 4.6, -4.6, 26.6), (14, 0, k * 5), [box(f"{s}_upper", (2, 5, 3), (k * .4, -1.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -3.8, 0), (-62, 0, 0), [box(f"{s}_lower", (2, 4, 2), (0, -1.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -3.3, 0), (26, 0, 0), [box(f"{s}_palm", (2, 2, 3), (0, -.6, 0), (0, 0, 0), "arm"),
        *[box(f"{s}_c{i}", (1, n, 1), (k * x, -1.3 - n / 2, z), (a, 0, -k * x * 8), "claw", -.1) for i, (x, z, a, n) in enumerate(((-.5, 1.3, -14, 2), (.3, .4, -2, 3), (.5, -.7, 8, 2), (.2, -1.5, 18, 1)))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.0, hip, 0), (-38, 0, 0), [
        *loft(f"{s}_th1", (-.5, 4.5), (0, -4.5), (4.4, 5.2, 2.6), (5.4, 5.6, 3.0), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .8, k * .3), **q),
        *loft(f"{s}_th2", (0, -4.5), (0, -13.4), (5.4, 5.4, 2.8), (2.8, 3.0, 2.1), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.2, 0), (68, 0, 0), [box(f"{s}_calf", (4, 8, 6), (k * .2, -2.2, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 9, 3), (k * .2, -8.4, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -12.2, 0), (-50, 0, 0), [box(f"{s}_meta", (3, 8, 3), (k * .1, -3.3, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (4, 2, 4), (0, -1.0, .3), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 1.6, 20, 4), ("4", k * 1.6, -20, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + .8) + (0, -1.4, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 1, 2), (-k * 1.8, -.4, -2.2), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -6.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """long teeth and a quick neck; shows its horns; walks backwards with its kill in the jaws"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Cera(A.Maker):
        def attack(self):                                                               # jaws wide, drives the long upper teeth down on tick 6, rips back and shakes once
            s, arms, tail = self.stand, self.arms, self.tail; T = .95
            k = [(0, s(0)), (.17, add(s(-.03, (-.05, .05)), neck(-24, -8), body(-6), jaw(48), arms(14, 10, 10), tail(4))),
                 (.316, add(s(-.10, (.24, -.14)), neck(27, 2), body(11), jaw(8), arms(6, 6, 20), tail(-3))),
                 (.46, add(s(-.08, (.18, -.10)), neck(16, 24, -10, -16, -12), body(4, -5), jaw(4), arms(18, 10, 14), tail(2, 10))),                    # pulls back
                 (.60, add(s(-.08, (.16, -.10)), neck(14, 18, 12, 18, 14), body(3, 5), jaw(5), arms(18, 10, 14), tail(2, -10))), (.78, add(s(-.03, (.05, -.04)), neck(-6, -4), jaw(16))), (1, s(0))]
            self.put("attack", T, keyed(k), 28, False); self.hit = .316 * T; self.drag()

        def drag(self):
            """the walk played backwards, neck stretched down to a body on the ground; one tug per step"""
            W = self.A["walk"]; T = W["animation_length"]; L = {b: c for b, c in W["bones"].items() if b == "root" or b.split("_")[-1] in ("thigh", "shin", "foot", "toe")}
            get = lambda b, t: [float(v) for v in BA.sample(next(iter(L[b].values())), T * (1 - t) if t > 0 else T)]
            low = self.reach(self.stand(-.12), 30, gap=2.2, jaws=12)

            def f(t):
                p = {b: get(b, t) for b in L}; tug = max(0.0, S(2 * t + .15)) ** 2
                return add(p, low, body(-4 * tug, 2.5 * S(t)), neck(-3 * tug, 7 * tug, 4 * S(t), 7 * S(t), 5 * S(t)), jaw(12), self.tail(-.45 * low["body"][0] + 2, 10, t), self.arms(-6, 4, 10))
            self.put("drag", T, f, 24)

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: on the watch for bigger hunters: looks far to both sides, listens, scents, shakes its head
            look = keyed([(0, neck()), (.05, neck()), (.09, neck(-10, -4, 22, 26)), (.22, neck(-10, -4, 24, 28)), (.27, neck(-12, -4, -22, -28)), (.40, neck(-12, -4, -24, -30)), (.45, neck()), (.52, neck(20, 4)), (.66, neck(22, 2, 6, 8)),
                          (.72, neck(-4, 0)), (.90, neck(-2, 0)), (1, neck())])
            snf = lambda t: 2.4 * max(0, S(26 * t)) * (1 if .53 < t < .66 else 0)
            self.put("idle", 10.0, lambda t: add(s(-.02 + .012 * S(2 * t)), body(0, 1.6 * S(t), 1.8 * S(t)), breathe(4 * t), look(t), neck(0, snf(t), 0, 0, 16 * wave(t, .76, .86) * S(30 * t)), jaw(1.5 * snf(t) + 10 * wave(t, .87, .95)),
                                                 tail(0, w * 1.4, 2 * t), arms(2 * S(2 * t) + 7 * max(0, S(16 * t)) * wave(t, .44, .54), 0, 4 * S(2 * t))), 130)
            # threat: side of the head first, the horns bob up and down, jaws open
            self.put("display", 2.2, lambda t: add(s(-.05 + .02 * S(2 * t), (.08, -.08)), body(-2 + 2 * S(2 * t), 9 * S(t), 3 * S(t)), jaw(22 + 6 * S(2 * t + .2)), neck(-22 + 9 * S(2 * t), 10 + 14 * S(2 * t + .12), 10 * S(t), 24 * S(t), 9 * S(t)), arms(20, 22, 8), tail(4, 18, t + .4)), 44)
            k = keyed([(0, s(0)), (.16, add(s(-.05), neck(16, 6), body(7), arms(-4))), (.34, add(s(-.02, (.08, -.06)), neck(-22, -14), body(-8), jaw(38), arms(14, 14, 8), tail(5))),
                       (.70, add(s(-.02, (.08, -.06)), neck(-18, -14), body(-6), jaw(32), arms(12, 12, 8), tail(4))), (1, s(0))])
            self.put("call", 2.1, lambda t: add(k(t), jaw(4 * S(11 * t) * wave(t, .3, .76)), neck(0, 1.4 * S(11 * t) * wave(t, .3, .76)), tail(0, 5, t)), 44, False)
    return Cera(sp)


class Coat(G2.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: lace monitor; desert: Gila monster; arctic: puffin
    RAMP = {("forest", 1): [(22, 27, 28), (36, 44, 42), (52, 62, 56), (74, 84, 70), (122, 126, 88), (190, 178, 106), (222, 210, 150)],
            ("forest", 0): [(48, 50, 42), (66, 69, 56), (84, 87, 70), (103, 106, 85), (128, 129, 104), (158, 156, 126), (184, 180, 150)],
            ("desert", 1): [(34, 24, 26), (58, 36, 34), (150, 72, 52), (206, 112, 78), (226, 144, 104), (238, 180, 142), (246, 208, 176)],
            ("desert", 0): [(94, 70, 58), (118, 90, 74), (144, 112, 92), (166, 134, 111), (186, 156, 132), (205, 180, 157), (220, 200, 180)],
            ("arctic", 1): [(20, 22, 28), (34, 37, 44), (50, 54, 62), (84, 88, 94), (150, 152, 152), (214, 213, 206), (238, 236, 228)],
            ("arctic", 0): [(64, 64, 66), (82, 82, 83), (102, 101, 100), (124, 122, 119), (152, 149, 143), (184, 180, 171), (208, 204, 194)]}
    # horns (base, tip), row of skin bones, eye, bare skin of the face
    X = {("forest", 1): ((206, 132, 26), (253, 224, 96), (196, 184, 108), (252, 186, 52), (52, 62, 56)), ("forest", 0): ((122, 86, 62), (160, 122, 84), (134, 134, 104), (206, 160, 70), (86, 88, 72)),
         ("desert", 1): ((30, 118, 128), (120, 214, 200), (44, 30, 30), (250, 222, 110), (54, 36, 36)), ("desert", 0): ((140, 98, 74), (178, 138, 104), (120, 92, 76), (212, 170, 88), (146, 114, 94)),
         ("arctic", 1): ((66, 88, 116), (238, 104, 40), (72, 78, 90), (232, 158, 62), (222, 220, 212)), ("arctic", 0): ((112, 102, 96), (164, 124, 92), (110, 109, 108), (196, 142, 84), (150, 147, 141))}
    HEADC = {k: (v[0], v[3]) for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 5, 1); m = self.male
        if self.v == "forest":                                                       # dark, with cross rows of yellow spots that join into bands on the tail
            d, r = G2.cell(x, y, z, 4.6, 3); band = (s + 4 * (n - .5)) % 11
            if m: return -3.0 if band < 5.4 and v > .22 and d < (2.5 if s > -14 else 3.4) else -1.5 if band > 6 and d < 1.0 and v > .3 else 0
            return -1.3 if band < 4 and d < 1.7 and v > .3 else 0
        if self.v == "desert":                                                       # beaded black and salmon, ragged bands
            w = math.sin(2 * math.pi * s / 15 + 3.6 * (n - .5)) + 1.5 * (vnoise(x, y, z, 4, 8) - .5)
            return (2.6 if m else 1.3) if w > .12 and v > .2 else 0
        e = .46 + .07 * (n - .5) + (.06 if s > 24 else 0)                              # black coat, white below, a sharp edge
        if m: return 1.6 if v > e else -2.4
        return .9 if v > e else -.9

    def texel(self, bone, c, face, i, j, rw, rh):
        X = self.X[(self.v, int(self.male))]
        if c.role == "scute": return mul(X[2], 1.12 if j == 0 or face == "top" else .84)
        if c.role in ("shin", "foot", "toe") and self.v == "arctic" and self.male:           # the orange feet of the puffin
            return mul((214, 104, 48), (1.08 if j % 3 else .84) * (.9 if c.role == "shin" else 1)) if c.role != "shin" or c.key.endswith("shank") else super().texel(bone, c, face, i, j, rw, rh)
        if c.role == "arm": (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); return self.tone(2.2, c, face, i, j, x, y, z, .6)
        if c.role == "thigh":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); out = nr[0] * (1 if x > 0 else -1); v = max(.36, min(.72, .30 + (y - 12) / 40)) if self.v != "arctic" else .5 + (y - 18) * .02 + (.1 if z < 0 else 0)
            return self.tone(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if out > -.5 or self.v == "arctic" else -1), c, face, i, j, x, y, z, .7)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy, hz = -q[1], -q[2]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; base, tip, row, eye, skin = self.X[(self.v, int(self.male))]; dark = mul(self.ramp[0], .75); puf = self.v == "arctic"
        F = lambda f=1.0: mul(skin, f * (.88 if rnd(i // 2, j // 2, sum(map(ord, key))) < .3 else 1.05))
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i + j // 2) % 2))
            return T(5.4 if face == "bottom" else 5 if j == rh - 1 else 4 if j else 2.4, .6) if not puf else F(.8 if j == 0 else 1)
        if role == "cheek": return mul(MOUTH, .7) if face == "front" and 0 < i < rw - 1 and j < rh - 2 else F(.95) if puf else T(5 if face == "bottom" else interp([(-6, 5), (-4, 4), (-1.5, 3)], hy), .6)
        if role == "lid": return mul(self.ramp[1], 1.2)
        if role == "horn":                                                                                  # blade: grows brighter to the rim, ridges of growth
            t = min(1, max(0, (hy - 2.6) / (4.2 if self.male else 3)))
            if puf and self.male: return ((238, 104, 40), (246, 206, 92), (66, 88, 116))[min(2, int(abs(hz - 11.7 + (hy - 3) * .3) + (0 if t > .5 else 1.1)) % 3)]
            return mul(mix(base, tip, t), .86 if (i + j) % 3 == 0 and sf else 1.06 if t > .7 else 1)
        if role == "crest": t = min(1, max(0, (hy - 3.6) / 2.8)); return mul(mix(base, tip, t), .84 if sf and a == rw - 1 else 1.04)
        if role == "brow": return mul(mix(self.ramp[1], base, .6 if self.male else .3), .95)
        if key == "skull" and sf:                                                                            # rows y 4.2 - j; the eye right under the brow
            E = {(2, 1): dark, (2, 2): dark, (1, 1): mul(eye, 1.05), (3, 1): eye, (1, 2): mul(eye, .62), (3, 2): mul(eye, .5)}
            if (a, j) in E: return E[(a, j)]
            if a <= 4 and j <= 3: return mul(self.ramp[2 if self.v != "desert" else 1], .9 if j < 3 else 1.05) if not puf else mix(skin, self.ramp[2], (.62 if self.male else .5) - (.22 if j == 3 or a == 4 else 0))      # soft grey shade, so that the eye stays small
        if key == "skull" and face == "front" and i in (0, rw - 1) and 1 <= j <= 2: return dark
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if key == "premax" and sf and a == 1 and j == 1: return mul(self.ramp[0], .4)                       # nostril
            if key == "lacrimal" and sf and 2 <= j <= 4 and 0 <= a <= 2: return T(.2 if j > 2 else 0, .3) if not puf else F(.8)       # hollow in front of the eye
            if j == rh - 1: return mul(self.ramp[1], .9) if not puf else F(.78)                                # lip
            if puf and face != "top" and j > 0: return F()
            return T(interp([(-3, 4.2), (-1, 3.2), (1.5, 2.2), (4, 1.4)], hy), .7)
        if puf and hy < 3 and key == "skull": return F()
        t = interp([(-3, 4.0), (0, 3), (2.5, 2.2), (4.5, 1.4)], hy); return T(t - self.marks(hz * 1.0 + 60, .6, x, y, z) * .5, .7)
