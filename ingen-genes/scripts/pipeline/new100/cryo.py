"""InGen Genes, new dinosaur no. 20 - Cryolophosaurus ellioti. Few sharp blocks; outline measured on the silhouette by S. Hartman (PhyloPic, CC BY 3.0),
used only to take measurements.
Identity: a thin furrowed crest that stands ACROSS the head above the eyes and curls forward like a quiff, so that it only shows from the front.
Small details: a small horn at each side of the crest, two low ridges from the nose up to it, high narrow skull, slim long body, long tail, arms with three clawed
fingers and the stub of a fourth, a short ruff of bristles on the nape.
Against the Dilophosaurus: one crest across the head, not two along it; against the Ceratosaurus: no horn on the nose, slim deep tail, longer legs and arms.
Fact: 6 to 7 m (type, not full grown), 350 to 465 kg, skull about 65 cm; Early Jurassic of Antarctica (Hanson Formation), then at 60 to 70 degrees south: cool wet
forest, winters with hardly any daylight; found at 4000 m on Mount Kirkpatrick. Broken teeth of young ones lay round the body.
Hypotheses: crest useless as a weapon, for show (Smith et al. 2007; Yun 2019); whether it was fused to other hunters of its kind is disputed.
Guess: colours, bristles, settling quarrels with the crest alone."""
from kit67 import *
from skin import *
import giga as G2
SP, HIP, SCALE = "cryolophosaurus", 26.4, .80
SHUT = (0, -2.2, 0); CUTOUT = ("fringe",)
SHOW = ("walk", "run", "attack", "display", "bow", "call"); LABEL = dict(display="mostra o topete", bow="perdeu, se curva", attack="morde", call="chama")
INFO = dict(clade="THEROPOD", regions=["tundra"], drops=[("minecraft:bone", 1, 4), ("minecraft:leather", 1, 3)], guide="arctic",
    parts=dict(skull=5, jaw=4, tooth=7, claw=3, spine=5, ribcage=4, pelvis=3, tail=4, hindlimb=4, forelimb=2, egg=1),
    java=["size(6.5, 1.95, 1.2, 0.90, 0.5)", "body(460, 9.0, 13)", "egg(EggSize.MEDIUM, 10000, 0x4A5A68, 0xE8A83C)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.CATHEMERAL, 50, 35, Defense.FIGHT)", "strike(6, 18)", "famousFor(SourceType.TOOTH)", "flaunts()"],
    pt=("Criolofossauro", "Jurássico Inf. · Carnívoro", "Caçador da Antártida, com um topete de osso. Rivais brigam só no visual: quem tem o topete pior se curva e sai.\n\nDNA: Tundra. O dente fóssil é 3x mais provável de ser dele."),
    en=("Cryolophosaurus", "Early Jurassic · Carnivore", "Hunter of Antarctica with a crest of bone. Rivals fight by looks alone: the lesser crest bows and leaves.\n\nDNA: Tundra. Fossil teeth are 3x more likely to be his."))
CYCLE = dict(walk=(.95, .84, .65, .16, .04, .022, 0, 3, 32), run=(.46, 1.10, .37, .29, .08, .036, 5, 2, 44), stalk=(1.4, .82, .72, .15, .17, .006, 5, 2, 24),
             t=1.05, tail=(1, .9, .8, .7), wave=6, strike="axe")
# z, y, up, down, half width; 8 px of the drawing = 1 px
ST = dict(t6=(-76, 23.4, .5, .5, .5), t52=(-68, 25.7, .7, .7, .5), t5=(-60, 25.8, .9, .9, .8), t4=(-46, 24.4, 1.4, 1.5, 1.1), t3=(-33, 23.7, 2.2, 2.5, 1.6), t2=(-20, 24.0, 3.2, 3.5, 2.3), t1=(-8, 24.4, 4.9, 4.8, 3.2),
          h1=(3, 24.2, 6.6, 8.0, 4.0), b1=(12, 24.6, 6.6, 7.2, 4.5), b2=(19.5, 25.3, 5.2, 5.9, 4.1), b3=(25.5, 26.4, 3.7, 3.7, 2.9))
NK = dict(n0=(20, 26.0, 4.5, 5.2, 3.3), n1=(29, 28.0, 3.3, 3.5, 2.5), n2=(35.5, 31.8, 3.0, 3.1, 2.2))
PIV = dict(body=(0, 26), tail_1=(-8, 24.6), tail_2=(-20, 24.2), tail_3=(-33, 23.8), tail_4=(-46, 24.4), neck_1=(22.5, 26.4), neck_2=(29.5, 28.4), head=(35.6, 32.6))


def build(hip=HIP):
    m = D.Model(SP, 1.95, shadow=.85); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.94, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 7, 4), (3.7, -1.2, 20.4), (-24, 8, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *bristles(1)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=3), *bristles(2)])
    head(m)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1))])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1), wb=.94)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *rod("tail5", "t52", "t5"), *rod("tail6", "t6", "t52")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def bristles(n):
    """stiff hairs on the nape, thin sheets with a ragged edge"""
    return {1: [box("ruff1", (1, 4, 6), (0, 4.3, 3.6), (-14, 0, 0), "fringe")], 2: [box("ruff2", (1, 4, 5), (0, 3.9, 1.6), (-31, 0, 0), "fringe"), box("ruff3", (1, 3, 3), (0, 5.4, 4.8), (-24, 0, 0), "fringe", -.05)]}[n]


def head(m):
    """origin = joint with the neck; mouth line y -2.6; 14.5 px long"""
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (10, 0, 0), [
        box("skull", (5, 6, 6), (0, .6, 2.2), (0, 0, 0), "skull"), box("occiput", (4, 5, 3), (0, .3, -1.2), (-18, 0, 0), "skull"),
        box("lacrimal", (4, 5, 4), (0, .1, 6.4), (6, 0, 0), "snout"), box("snout", (3, 4, 5), (0, -.35, 9.8), (7, 0, 0), "snout"),
        box("premax", (3, 3, 3), (0, -.85, 12.7), (11, 0, 0), "snout"),
        *pair("ridge", (1, 1, 6), (1.15, 2.35, 7.9), (11, 5, 0), "ridge", -.04),                                                     # low rims from the nose up to the crest
        box("crest", (4, 2, 1), (0, 4.2, 4.9), (-6, 0, 0), "crest", .1), box("crest2", (6, 2, 1), (0, 5.9, 5.0), (3, 0, 0), "crest"), box("crest3", (7, 2, 1), (0, 7.2, 5.5), (34, 0, 0), "crest", -.03),
        *pair("horn", (1, 2, 1), (2.55, 4.4, 4.4), (-6, 0, -16), "horn"),
        *pair("brow", (1, 1, 4), (2.2, 3.5, 2.4), (4, 0, 0), "brow"),
        box("masseter", (4, 4, 5), (0, -3.0, .6), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((5.6, 1, 1.85), (7.2, 2, 1.8), (8.9, 2, 1.45), (10.5, 2, 1.4), (12.2, 1, 1.35), (13.4, 1, 1.2))) for c in pair(f"tooth{i}", (1, n, 1), (x, -2.3 - n / 2, z), (12, 0, 0), "tooth", -.14)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.2 * k, 3.6, 2.8), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.08)])
    m.add("jaw", "head", (0, -2.5, .4), (0, 0, 0), [
        box("jaw", (4, 3, 6), (0, -1.5, 4.0), (-3, 0, 0), "jaw"), box("jawfront", (3, 2, 7), (0, -1.0, 9.6), (3, 0, 0), "jaw"),
        box("tongue", (2, 1, 7), (0, 0, 7.4), (0, 0, 0), "tongue"),
        *[c for i, (z, n) in enumerate(((6.6, 1), (8.6, 1), (10.4, 1), (12.0, 1))) for c in pair(f"ltooth{i}", (1, n, 1), (1.0, .1 + n / 2 - .3, z), (8, 0, 0), "tooth", -.15)]])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 3.6, -4.2, 20.8), (20, 0, k * 5), [box(f"{s}_upper", (2, 7, 3), (k * .4, -2.4, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -5.4, 0), (-58, 0, 0), [box(f"{s}_lower", (2, 6, 2), (0, -2.4, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -5.0, 0), (24, 0, 0), [box(f"{s}_palm", (1, 2, 3), (0, -.6, 0), (0, 0, 0), "arm", .1), box(f"{s}_stub", (1, 1, 1), (0, -1.1, -1.6), (0, 0, 0), "arm", -.1),
        *[c for i, (z, a, n) in enumerate(((1.2, -14, 2), (.2, -2, 3), (-.8, 9, 2))) for c in (
            box(f"{s}_f{i}", (1, n, 1), (0, -1.3 - n / 2 * math.cos(math.radians(a)), z - n / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.08 - .01 * i),
            box(f"{s}_c{i}", (1, 2, 1), (0, -2.0 - n * math.cos(math.radians(a)), z + .2 - (n + .6) * math.sin(math.radians(a))), (a + 14, 0, 0), "claw", -.16))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 3.3, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-.4, 3.8), (0, -4.2), (3.6, 4.4, 2.1), (4.4, 4.5, 2.4), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .6, k * .3), **q),
        *loft(f"{s}_th2", (0, -4.2), (0, -11.6), (4.3, 4.3, 2.2), (2.2, 2.4, 1.6), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .3, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -11.4, 0), (68, 0, 0), [box(f"{s}_calf", (3, 7, 5), (k * .2, -2.2, -.5), (4, 0, 0), "shin"), box(f"{s}_shank", (2, 9, 3), (k * .2, -7.3, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -10.9, 0), (-51, 0, 0), [box(f"{s}_meta", (2, 8, 3), (k * .1, -3.2, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (3, 2, 4), (0, -1.0, .3), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 1.3, 21, 4), ("4", k * 1.3, -21, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1 if n != "3" else 2, 1, L), o + d * (L / 2) + (0, -1.4, 0), (0, ya, 0), "toe", {"3": .06, "2": .04, "4": .02}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .7) + (0, -1.45, 0), (0, ya, 0), "claw", -.05)]
    t += [box(f"{s}_hallux", (1, 1, 2), (-k * 1.5, -.4, -1.9), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -6.2, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light on its feet and vain: everything it does ends with the crest towards the other one"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Cryo(A.Maker):
        def attack(self):                                                               # a quick deep snap on tick 6, then two pulls backwards
            s, arms, tail = self.stand, self.arms, self.tail; T = .85; h = .3 / T
            k = [(0, s(0)), (.18, add(s(-.04, (-.06, .05)), neck(-26, 4), body(-7), jaw(42), arms(16, 12, 12), tail(5))), (h, add(s(-.10, (.26, -.15)), neck(30, -10), body(12), jaw(4), arms(26, 6, 30, 10), tail(-4))),
                 (.50, add(s(-.09, (.18, -.10)), neck(12, 14, -8, -10, -12), body(3, -4), jaw(4), arms(18, 8, 22), tail(3, 9))), (.62, add(s(-.09, (.19, -.11)), neck(18, 8, 6, 8, 8), body(6, 3), jaw(4), arms(22, 8, 24), tail(1, -8))),
                 (.80, add(s(-.03, (.05, -.04)), neck(-8, -2), jaw(12))), (1, s(0))]
            self.put("attack", T, keyed(k), 28, False); self.hit = .3

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]; up = lambda x: max(0.0, x)
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: scents the air, looks about, shivers the bristles off with a quick shake of the head, scratches the ground once
            look = keyed([(0, neck()), (.08, neck()), (.13, neck(-6, 0, 20, 24)), (.26, neck(-6, 0, 22, 26, 6)), (.32, neck(-8, 0, -18, -24)), (.46, neck(-8, 0, -20, -26, -6)), (.52, neck(-16, -14)), (.68, neck(-18, -16)), (.74, neck()), (1, neck())])
            snf = lambda t: 2.2 * up(S(24 * t)) * (1 if .54 < t < .67 else 0)
            self.put("idle", 9.0, lambda t: add(s(-.02 + .010 * S(2 * t)), body(0, 1.5 * S(t), 1.6 * S(t)), breathe(4 * t), look(t), neck(0, snf(t), 0, 0, 18 * wave(t, .78, .90) * S(34 * t)), jaw(1.4 * snf(t)),
                                                 tail(0, w * 1.4, 2 * t), arms(2 * S(2 * t), 0, 4 * S(2 * t) + 10 * wave(t, .3, .42) * up(S(14 * t)))), 130)
            # face to face: neck drawn up, brow lowered so that the crest stands upright before the other one; nods, tilts it to one side, then the other
            tilt = keyed([(0, neck()), (.12, neck(0, 0, 8, -4, 20)), (.26, neck(0, 0, 8, -4, 20)), (.38, neck(0, 0, -8, 4, -20)), (.52, neck(0, 0, -8, 4, -20)), (.62, neck()), (1, neck())])
            nod = lambda t: up(S(3 * (t - .62) / .38 - .0)) if t > .62 else 0
            self.put("display", 2.8, lambda t: add(s(-.03 + .02 * S(2 * t), (.06, -.06)), body(-12, 0, 2.5 * S(t)), neck(-26 + 12 * nod(t), 44 + 6 * nod(t)), tilt(t), jaw(4 + 10 * nod(t)), arms(-6, 26, 6), tail(10, 14, t + .3)), 56)
            # the one that gives in: chest and head close to the ground, face turned away, tail down
            low = add(s(-.16, (.10, -.08)), body(14), neck(26, -16, 16, 26, 10), arms(4, 4, 14), tail(-12))
            self.put("bow", 1.6, lambda t: add(low, neck(1.5 * S(2 * t), 0, 2 * S(t), 3 * S(t)), body(.8 * S(2 * t)), tail(0, 7, t)), 24)
            k = keyed([(0, s(0)), (.14, add(s(-.05), neck(14, 8), body(6), arms(-4))), (.32, add(s(-.01, (.08, -.06)), neck(-30, -8), body(-10), jaw(34), arms(16, 16, 8), tail(6))),
                       (.72, add(s(-.01, (.08, -.06)), neck(-26, -8), body(-8), jaw(28), arms(14, 14, 8), tail(5))), (1, s(0))])
            self.put("call", 2.2, lambda t: add(k(t), jaw(5 * S(8 * t) * wave(t, .28, .78)), neck(0, 2.0 * S(8 * t) * wave(t, .28, .78)), tail(0, 5, t)), 44, False)
    return Cryo(sp)


class Coat(G2.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: kea; desert: guanaco and culpeo; arctic: leopard seal
    RAMP = {("forest", 1): [(36, 42, 26), (54, 64, 36), (78, 90, 50), (104, 114, 66), (132, 136, 84), (178, 166, 112), (206, 194, 146)],
            ("forest", 0): [(62, 60, 46), (80, 78, 60), (100, 97, 76), (119, 115, 92), (140, 134, 109), (170, 162, 134), (194, 186, 160)],
            ("desert", 1): [(84, 46, 30), (120, 66, 40), (160, 94, 58), (188, 122, 80), (208, 154, 112), (238, 222, 196), (246, 236, 216)],
            ("desert", 0): [(110, 88, 70), (134, 108, 86), (158, 130, 104), (178, 150, 122), (196, 170, 142), (222, 206, 182), (234, 222, 202)],
            ("arctic", 1): [(40, 48, 58), (58, 68, 80), (82, 94, 107), (116, 128, 139), (156, 166, 173), (206, 211, 212), (230, 233, 231)],
            ("arctic", 0): [(76, 76, 76), (96, 96, 95), (118, 117, 115), (139, 138, 135), (162, 160, 155), (194, 191, 184), (214, 211, 203)]}
    # crest (base, tip), bristles, eye, furrows of the crest
    X = {("forest", 1): ((176, 62, 34), (240, 138, 52), (58, 62, 34), (226, 206, 132), (104, 34, 26)), ("forest", 0): ((132, 98, 70), (166, 124, 84), (82, 78, 60), (190, 166, 108), (94, 70, 52)),
         ("desert", 1): ((36, 104, 122), (112, 196, 196), (70, 42, 30), (214, 170, 84), (22, 62, 80)), ("desert", 0): ((128, 118, 104), (158, 150, 132), (112, 92, 74), (184, 146, 88), (96, 86, 76)),
         ("arctic", 1): ((214, 118, 36), (250, 206, 84), (46, 54, 64), (158, 196, 190), (138, 62, 24)), ("arctic", 0): ((148, 124, 98), (184, 156, 118), (88, 87, 86), (160, 158, 130), (108, 90, 72))}
    HEADC = {k: (v[0], v[3]) for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 5, 1); m = self.male; k = 1.0 if m else .5
        if self.v == "forest":                                                       # scales of green with a dark rim, rusty hips
            d, r = G2.cell(x, y, z, 4.2, 3); return (1.2 * k if d > 2.1 else -.3 * k) if v > .34 else 0
        if self.v == "desert":                                                       # rufous cloak that ends high on the flank, dark line down the back
            e = .44 + .06 * (n - .5) + .03 * math.sin(s / 4.0); return 1.3 * k if v > .86 else 0 if v > e else -2.2 * k
        d, r = G2.cell(x, y, z, 4.8, 3); size = .8 + 1.3 * r                             # dark back, silver flank, both with spots
        return -1.5 * k if v > .60 and d < size * .7 else 1.9 * k if .18 < v < .60 and d < size else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        X = self.X[(self.v, int(self.male))]
        if c.role == "fringe":
            sf = face in ("east", "west")
            if (sf and j < (1 if i % 3 == 1 else 0)) or face == "top": return None
            return mul(X[2], (1.25 if i % 2 else .9) * (1.15 if j < 2 else .95))
        if c.role == "arm": (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); return self.tone(2.4, c, face, i, j, x, y, z, .6)
        if c.role == "thigh":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); out = nr[0] * (1 if x > 0 else -1); v = max(.36, min(.74, .30 + (y - 10) / 36))
            return self.tone(interp(self.TONE, v) - (self.marks(z, max(v, .46), x, y, z) if out > -.5 else -1), c, face, i, j, x, y, z, .7)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy, hz = -q[1], -q[2]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; base, tip, hair, eye, furrow = self.X[(self.v, int(self.male))]; dark = mul(self.ramp[0], .7)
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i + j // 2) % 2))
            return T(5.4 if face == "bottom" else 5 if j == rh - 1 else 4 if j else 2.6, .6)
        if role == "cheek": return mul(MOUTH, .7) if face == "front" and 0 < i < rw - 1 and j < rh - 2 else T(5 if face == "bottom" else interp([(-6, 5), (-4, 4), (-1.5, 3)], hy), .6)
        if role == "lid": return mul(self.ramp[1], 1.2)
        if role in ("crest", "horn"):                                                                        # furrows run up the sheet and spread like a comb
            t = min(1, max(0, (hy - 3.6) / 4.4)); f = face in ("front", "back", "north", "south"); col = mix(base, tip, t)
            if role == "horn": return mul(mix(base, tip, .35), .95 if j else 1.1)
            if f and (i % 2 == (1 if rw != 4 else 0)) and not (j == 0 and key == "crest3"): return mix(col, furrow, .62)
            return mul(col, 1.08 if t > .8 else 1)
        if role == "ridge": return mul(mix(self.ramp[1], base, (.25 + .05 * (hz < 8)) if self.male else .15), .95 if i % 2 else 1.08)
        if role == "brow": return mul(self.ramp[0], 1.12)
        if key == "skull" and sf:                                                                            # the eye right under the brow, the skin round it only a shade darker
            E = {(2, 1): dark, (2, 2): dark, (1, 1): mul(eye, 1.04), (3, 1): eye, (1, 2): mul(eye, .7), (3, 2): mul(eye, .62)}
            if (a, j) in E: return E[(a, j)]
            if a <= 4 and j <= 3: return mul(self.ramp[2], .86 if j < 3 else .96)
        if key == "skull" and face == "front" and i in (0, rw - 1) and 1 <= j <= 2: return dark
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if key == "premax" and sf and a == 1 and j == 1: return mul(self.ramp[0], .5)                       # nostril
            if key == "lacrimal" and sf and 2 <= j <= 4 and 0 <= a <= 2: return T(.8 if j > 2 else .5, .3)          # hollow in front of the eye
            if j == rh - 1: return mul(self.ramp[1], .9)                                                       # lip
            return T(interp([(-3, 4.2), (-1, 3.2), (1.5, 2.2), (4, 1.4)], hy), .7)
        t = interp([(-3, 4.2), (0, 3), (2.5, 2.2), (4.5, 1.4)], hy); return T(t - self.marks(hz * 1.0 + 60, .5, x, y, z) * .4, .7)
