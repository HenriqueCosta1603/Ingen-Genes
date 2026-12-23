"""InGen Genes, new dinosaur no. 22 - Yutyrannus huali. Few sharp blocks; outline measured on the skeleton of the type by Franz-Josef73 (DeviantArt),
used only to take measurements; its scale set by the thigh bone (85 cm) and the skull (90.5 cm).
Identity: a slim big hunter in a coat of long hair-like feathers. Mane from the back of the head to the shoulders, beard under the throat, hair down the arms,
the backs of the legs and the tail; along the nose a crest of rough bone with a wavy edge, a pointed horn in front of each eye.
Small details: long arms with three clawed fingers, bare scaly feet, bare face, small knob behind the eye.
Against the Tyrannosaurus: feathers, three long fingers, crest, long low body; against the Cryolophosaurus: crest along the nose, heavy head; against the
Therizinosaurus and Deinocheirus: teeth, level back.
Fact: about 7.5 to 9 m, 1.1 to 1.4 t, feathers up to 20 cm on neck, arm, hip, foot and tail; Early Cretaceous of Liaoning, where the year averaged about 10 C;
three animals of different ages found together (Xu et al. 2012).
Hypotheses: that the three hunted as a group; that feathers covered all of it.
Guess: colours (bearded vulture, great bustard, snowy owl), the drive hunt: the lightest goes round and scares the prey towards the others."""
from kit67 import *
from skin import *
import giga as G2
SP, HIP, SCALE = "yutyrannus", 32.0, 1.0
SHUT = (0, -2.4, 0); CUTOUT = ("lock", "lockdown", "hang")
SHOW = ("walk", "run", "attack", "lurk", "call", "display"); LABEL = dict(display="arrepia as penas", lurk="espera escondido", attack="morde", call="espanta a presa")
INFO = dict(clade="THEROPOD", regions=["tundra"], drops=[("minecraft:bone", 2, 5), ("minecraft:feather", 3, 7), ("minecraft:leather", 1, 2)], guide="arctic",
    parts=dict(skull=6, jaw=5, tooth=6, claw=4, spine=5, ribcage=4, pelvis=4, tail=4, hindlimb=4, forelimb=4, skin_feather=6, egg=1),
    java=["size(8.0, 2.4, 1.5, 0.98, 0.55)", "body(1300, 8.6, 13)", "egg(EggSize.LARGE, 12000, 0x2C2F37, 0xC8804A)",
          "life(Diet.CARNIVORE, Social.PACK, Hunt.AMBUSH, Activity.DIURNAL, 45, 40, Defense.FIGHT)", "strike(6, 18)", "famousFor(SourceType.SKIN_FEATHER)", "drives()"],
    pt=("Iutirano", "Cretáceo Inf. · Carnívoro", "O maior dino com penas provadas em fóssil. Em família, um dá a volta e espanta a presa para os outros.\n\nDNA: Tundra. A pena fóssil é 3x mais provável de ser dele."),
    en=("Yutyrannus", "Early Cretaceous · Carnivore", "Largest dinosaur with proven feathers. In a family, one circles round and scares prey to the others.\n\nDNA: Tundra. Fossil feathers are 3x more likely to be his."))
CYCLE = dict(walk=(1.05, .84, .65, .16, .04, .022, 0, 3, 32), run=(.52, 1.08, .37, .29, .08, .034, 5, 2, 42), stalk=(1.5, .82, .72, .15, .17, .006, 5, 2, 24),
             t=1.15, tail=(1, .9, .8, .7), wave=6, strike="axe")
# z, y, up, down, half width; 6.65 px of the drawing = 1 px
ST = dict(t6=(-76, 30.6, .5, .5, .5), t52=(-68, 32.0, .8, .7, .8), t5=(-59, 33.4, 1.0, 1.0, 1.1), t4=(-46, 33.8, 1.4, 1.5, 1.6), t3=(-33, 32.0, 2.0, 2.2, 2.1), t2=(-20, 31.2, 3.8, 3.8, 2.9), t1=(-8, 30.8, 6.0, 6.6, 3.8),
          h1=(3, 29.6, 8.2, 9.6, 4.8), b1=(13, 28.8, 7.6, 8.0, 5.4), b2=(20.5, 28.9, 6.0, 6.7, 4.8), b3=(26.5, 29.8, 4.4, 5.0, 3.4))
NK = dict(n0=(21, 29.8, 5.2, 6.4, 3.8), n1=(29, 33.0, 4.4, 4.8, 2.9), n2=(35, 36.4, 3.7, 4.2, 2.6))
PIV = dict(body=(0, 31), tail_1=(-8, 30.8), tail_2=(-20, 31.2), tail_3=(-33, 32.0), tail_4=(-46, 33.8), neck_1=(23, 29.8), neck_2=(29.5, 33.2), head=(35.4, 37.2))


def build(hip=HIP):
    m = D.Model(SP, 2.4, shadow=1.1); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.94, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 9, 5), (4.3, -2.4, 21.4), (-26, 8, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *shag("neck_1")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=3), *shag("neck_2")])
    head(m)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1), wb=.94), *shag("tail_3")])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *rod("tail5", "t52", "t5"), *rod("tail6", "t6", "t52"), *shag("tail_4")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


TOPS = [(-68, 32.8), (-59, 34.4), (-46, 35.2), (-33, 34.0), (-20, 35.0), (-8, 36.8), (3, 37.8), (13, 36.4), (20.5, 34.9), (25, 35.9), (29.6, 37.6), (34.4, 40.4), (38, 41.6)]
LOWS = [(-68, 31.3), (-59, 32.4), (-46, 32.3), (-33, 29.8), (-20, 27.4), (-8, 24.2), (3, 20.0), (13, 20.8), (20.5, 22.2), (26, 25.0), (30, 28.9), (35.5, 32.6), (38, 33.0)]
SHAG = dict(  # bone: rows of overlapping locks of long feathers: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 16.5, -4.5, 5, 5, 2, 7, 11, 1), ("chest", 23.0, 9.0, 4, 5, 2, 6, 15, -1)],
    neck_1=[("mane", 26.0, 21.0, 2, 5, 2, 7, 19, 1), ("beard", 28.0, 25.4, 2, 4, 2, 6, 20, -1)],
    neck_2=[("manf", 34.6, 30.0, 2, 4, 2, 7, 24, 1), ("bearf", 33.4, 31.0, 2, 3, 2, 5, 22, -1)],
    tail_1=[("tback", -9.5, -18.0, 3, 4, 2, 6, 11, 1), ("tlow", -11.0, -18.5, 3, 3, 2, 6, 12, -1)],
    tail_2=[("tbacl", -22.5, -31.5, 3, 3, 2, 6, 11, 1), ("tlox", -22.5, -31.0, 3, 2, 2, 6, 12, -1)],
    tail_3=[("tbacm", -36.0, -44.5, 3, 2, 2, 6, 12, 1), ("tloy", -35.5, -44.0, 3, 1, 2, 6, 12, -1)],
    tail_4=[("tbacn", -49.0, -68.0, 5, 1, 2, 6, 12, 1), ("tloz", -48.5, -67.5, 5, 1, 2, 6, 12, -1)])


def shag(bone):
    """long hair-like feathers in locks that lie on each other like tiles and point backwards"""
    pz, py = PIV[bone]; out = []
    for n, z0, z1, N, w, h, L, lift, up in SHAG[bone]:
        for i in range(N):
            z = z0 + (z1 - z0) * i / (N - 1); f = lambda q: interp(TOPS if up > 0 else LOWS, q); sl = math.degrees(math.atan2(f(z + 2) - f(z - 2), 4))
            out.append(box(f"{n}{i}", (w, h, L), (0, f(z) - py - up * .3, z - pz), (-sl + up * (lift + i % 2 * 2), 0, 0), "lock" if up > 0 else "lockdown", -.03 * (i % 3) - .02 * (i % 2)))
    return out


def head(m):
    """origin = joint with the neck; mouth line y -2.8; 15 px long, deep"""
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (14, 0, 0), [
        box("skull", (6, 7, 6), (0, .5, 2.4), (0, 0, 0), "skull"), box("occiput", (5, 6, 3), (0, .1, -1.0), (-16, 0, 0), "skull"),
        box("lacrimal", (5, 6, 4), (0, .0, 6.6), (5, 0, 0), "snout"), box("snout", (4, 5, 5), (0, -.45, 10.2), (8, 0, 0), "snout"),
        box("premax", (3, 4, 3), (0, -1.0, 13.3), (13, 0, 0), "snout"),
        box("crest1", (2, 2, 4), (0, 3.6, 6.8), (9, 0, 0), "crest"), box("crest2", (1, 2, 4), (0, 2.9, 9.9), (14, 0, 0), "crest", .1), box("crest3", (1, 1, 3), (0, 1.9, 12.6), (18, 0, 0), "crest", .05),
        *pair("rim", (1, 1, 7), (1.6, 2.6, 9.0), (10, 5, 0), "crest", -.08),                                                        # wavy side rims
        *pair("horn", (1, 3, 2), (2.6, 4.2, 5.2), (-24, 0, -10), "horn"), *pair("knob", (1, 1, 2), (2.9, 3.4, 1.4), (-8, 0, 0), "brow", .06),
        *pair("brow", (1, 1, 3), (2.7, 3.5, 3.4), (4, 0, 0), "brow", .02),
        box("masseter", (5, 4, 5), (0, -3.6, .6), (0, 0, 0), "cheek"),
        box("nape0", (5, 2, 5), (0, 3.7, -.9), (4, 0, 0), "lock", .04), box("nape1", (4, 2, 5), (0, 2.6, -3.2), (-14, 0, 0), "lock"),
        *[c for i, (z, n, x) in enumerate(((5.8, 1, 2.25), (7.4, 2, 2.2), (9.1, 2, 1.85), (10.8, 2, 1.75), (12.5, 1, 1.45), (13.9, 1, 1.2))) for c in pair(f"tooth{i}", (1, n, 1), (x, -2.6 - n / 2, z), (12, 0, 0), "tooth", -.14)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.7 * k, 3.2, 2.9), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.08)])
    m.add("jaw", "head", (0, -2.8, .4), (0, 0, 0), [
        box("jaw", (5, 3, 6), (0, -1.5, 4.0), (-3, 0, 0), "jaw"), box("jawfront", (4, 2, 8), (0, -1.1, 10.2), (3, 0, 0), "jaw"),
        box("tongue", (2, 1, 7), (0, 0, 7.6), (0, 0, 0), "tongue"), box("chin", (3, 2, 5), (0, -3.0, 2.6), (-14, 0, 0), "lockdown"),
        *[c for i, (z, n) in enumerate(((7.0, 1), (9.0, 1), (11.0, 1), (12.8, 1))) for c in pair(f"ltooth{i}", (1, n, 1), (1.4, .1 + n / 2 - .3, z), (8, 0, 0), "tooth", -.15)]])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 4.4, -5.6, 22.0), (26, 0, k * 5), [box(f"{s}_upper", (3, 9, 4), (k * .4, -3.0, 0), (0, 0, 0), "arm"), box(f"{s}_hang1", (2, 6, 2), (k * .5, -3.4, -2.0), (17, 0, 0), "hang"), box(f"{s}_hang2", (2, 5, 2), (k * .5, -6.2, -1.8), (20, 0, 0), "hang", -.05)])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -6.8, 0), (-70, 0, 0), [box(f"{s}_lower", (2, 7, 3), (0, -2.7, 0), (0, 0, 0), "arm"), box(f"{s}_hang3", (1, 5, 2), (0, -3.0, -1.7), (17, 0, 0), "hang")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -5.8, 0), (22, 0, 0), [box(f"{s}_palm", (1, 3, 3), (0, -1.0, 0), (0, 0, 0), "hand", .1),
        *[c for i, (z, a, n) in enumerate(((1.3, -16, 2), (.2, -2, 4), (-.9, 10, 3))) for c in (
            box(f"{s}_f{i}", (1, n, 1), (0, -2.2 - n / 2 * math.cos(math.radians(a)), z - n / 2 * math.sin(math.radians(a))), (a, 0, 0), "hand", -.06 - .01 * i),
            box(f"{s}_c{i}", (1, 2, 1), (0, -2.9 - n * math.cos(math.radians(a)), z + .2 - (n + .6) * math.sin(math.radians(a))), (a + 14, 0, 0), "claw", -.14))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 3.9, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-.4, 4.6), (0, -5.0), (4.4, 5.2, 2.6), (5.2, 5.2, 2.9), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .7, k * .3), **q),
        *loft(f"{s}_th2", (0, -5.0), (0, -14.0), (5.1, 5.1, 2.7), (2.7, 2.9, 1.9), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .3, k * .2), **q),
        box(f"{s}_hang4", (3, 7, 2), (k * .3, -8.0, -4.2), (22, 0, 0), "hang"), box(f"{s}_hang5", (2, 6, 2), (k * .3, -11.6, -3.0), (24, 0, 0), "hang", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.8, 0), (68, 0, 0), [box(f"{s}_calf", (4, 9, 6), (k * .2, -2.8, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 10, 4), (k * .2, -8.8, -.1), (0, 0, 0), "shin"),
        box(f"{s}_hang6", (2, 6, 2), (k * .2, -4.6, -3.2), (16, 0, 0), "hang"), box(f"{s}_hang7", (2, 5, 2), (k * .2, -8.4, -2.2), (19, 0, 0), "hang", -.05)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -13.0, 0), (-51, 0, 0), [box(f"{s}_meta", (3, 9, 3), (k * .1, -3.6, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (4, 2, 4), (0, -1.0, .3), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 1.7, 20, 5), ("4", k * 1.7, -20, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 1, L), o + d * (L / 2) + (0, -1.4, 0), (0, ya, 0), "toe", {"3": .06, "2": .04, "4": .02}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .7) + (0, -1.45, 0), (0, ya, 0), "claw", -.02)]
    t += [box(f"{s}_hallux", (1, 1, 2), (-k * 1.8, -.4, -2.1), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.4, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """heavy, patient, warm in its coat: long looks, shakes the feathers out, waits flat on the ground"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Yuty(A.Maker):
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
            # waits for the prey: flat on its bent legs, neck stretched out low, only the tip of the tail and the head move
            low = add(s(-.40, (.10, -.08)), body(5), neck(22, -20), arms(10, -22, 8), tail(-3))
            self.put("lurk", 4.0, lambda t: add(low, neck(1.2 * S(t), 0, 5 * S(t), 6 * S(t)), body(.6 * S(2 * t)), {"tail_4": [0, 14 * S(3 * t) * wave(t, .3, .8), 0]}, tail(0, 3, t)), 60)
            k = keyed([(0, s(0)), (.14, add(s(-.05), neck(14, 8), body(6), arms(-4))), (.32, add(s(-.01, (.08, -.06)), neck(-30, -8), body(-10), jaw(34), arms(16, 16, 8), tail(6))),
                       (.72, add(s(-.01, (.08, -.06)), neck(-26, -8), body(-8), jaw(28), arms(14, 14, 8), tail(5))), (1, s(0))])
            self.put("call", 2.2, lambda t: add(k(t), jaw(5 * S(8 * t) * wave(t, .28, .78)), neck(0, 2.0 * S(8 * t) * wave(t, .28, .78)), tail(0, 5, t)), 44, False)
    return Yuty(sp)


class Coat(G2.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: bearded vulture; desert: great bustard; arctic: snowy owl
    RAMP = {("forest", 1): [(30, 32, 38), (45, 48, 56), (64, 66, 74), (94, 82, 78), (150, 96, 60), (190, 126, 76), (214, 160, 108)],
            ("forest", 0): [(58, 48, 40), (76, 64, 53), (95, 81, 66), (115, 99, 81), (137, 119, 98), (166, 147, 122), (188, 171, 146)],
            ("desert", 1): [(76, 48, 34), (122, 76, 46), (164, 106, 62), (190, 134, 84), (206, 164, 118), (228, 212, 186), (240, 230, 212)],
            ("desert", 0): [(104, 86, 66), (128, 107, 82), (151, 128, 99), (171, 148, 116), (190, 168, 136), (214, 197, 168), (228, 214, 190)],
            ("arctic", 1): [(84, 86, 92), (176, 178, 181), (196, 198, 199), (206, 207, 206), (222, 222, 219), (234, 234, 230), (243, 243, 239)],
            ("arctic", 0): [(82, 78, 76), (112, 107, 103), (150, 145, 139), (176, 171, 164), (196, 191, 183), (214, 210, 202), (227, 224, 217)]}
    # crest (base, tip), mane (root, tip), eye, bare face, scales of feet and hands
    X = {("forest", 1): ((112, 56, 42), (158, 88, 54), (150, 92, 54), (214, 158, 100), (196, 144, 66), (56, 54, 60), (112, 112, 116)),
         ("forest", 0): ((104, 82, 66), (130, 104, 82), (88, 74, 60), (150, 130, 105), (196, 164, 104), (78, 68, 58), (116, 106, 94)),
         ("desert", 1): ((74, 92, 104), (120, 140, 148), (168, 172, 172), (222, 224, 220), (224, 176, 84), (134, 128, 122), (140, 118, 92)),
         ("desert", 0): ((138, 118, 96), (164, 142, 116), (132, 112, 88), (196, 176, 146), (190, 150, 90), (140, 122, 102), (142, 124, 102)),
         ("arctic", 1): ((56, 60, 70), (96, 102, 112), (214, 215, 213), (246, 246, 243), (232, 184, 72), (74, 76, 84), (92, 92, 98)),
         ("arctic", 0): ((108, 100, 94), (134, 126, 118), (160, 154, 147), (220, 216, 208), (196, 160, 92), (104, 98, 94), (108, 103, 100))}
    HEADC = {k: (v[0], v[4]) for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 6, 1); m = self.male; q = math.floor(s)
        if self.v == "forest":                                                      # pale shafts on a slate back; the female in soft bars
            if v < .42: return 0
            return (-1.2 if q % 4 == 0 and vnoise(q, y, x, 4, 3) > .5 else 0) if m else (1.2 if (q + 4 * n) % 9 < 2.4 else 0)
        if self.v == "desert":                                                      # broken black bars across a rusty back
            if v < .46: return 0
            return (2.2 if (q + 5 * n + (1 - v) * 5) % 8 < 2.6 else 0) if m else (1.4 if (q + 5 * n) % 7 < 2 else 0)
        if v < (.46 if m else .3): return 0                                         # white, the male with few spots, the female barred
        return (2.0 if q % 5 == 0 and vnoise(x, y, z, 3, 5) > .5 else 0) if m else (2.0 if (q + 3 * n) % 5 < 1.6 and vnoise(x, y, z, 3, 5) > .42 else 0)

    def strands(self, c, face, i, j, rw, rh):
        """hair-like feathers: dark roots, pale uneven tips cut out of the texture"""
        nx, ny, nz = P.texel_info(face, i, j, rw, rh); X = self.X[(self.v, int(self.male))]; role = c.role; h = sum(map(ord, c.key[2:] if c.key[1] == "_" else c.key))
        if role == "hang":                                                                                  # hair on the back of the limbs
            if face in ("top", "bottom"): return None
            k = i if face in ("front", "back") else 5 + i; e = rh - 1 - j - round(rnd(h, k, 9) * 2.6)
            return None if e < 0 else mul(mix(self.ramp[2], mix(self.ramp[4], X[3], .4), .8 if e == 0 else .2 + .3 * rnd(k, h)), .88 if k % 2 else 1.04)
        k = math.floor((nx if face in ("top", "bottom") else 0) * c.w); back = math.floor(nz * c.d); r = rnd(h, k if face in ("top", "bottom") else j, 7)
        if face in ("back", "front"): return None if face == "back" else self.ramp[2]
        if face in ("east", "west"): e = back - (j if role == "lock" else rh - 1 - j) - (r > .6)                 # wedge that runs out into the tip
        else: e = back - round(r * 2.4)
        if e < 0: return None
        mane = c.key[:4] in ("mane", "manf", "nape", "bear", "chin") or c.key == "chest0"
        root, tip = (X[2], X[3]) if mane else (self.ramp[1], mix(self.ramp[3], X[3], .3)) if role == "lock" else (self.ramp[4], mix(self.ramp[5], X[3], .3))
        return mul(mix(root, tip, .8 if e == 0 else max(.1, .55 - .1 * e) + .2 * rnd(h, k // 2, 5)), .88 if (k if face in ("top", "bottom") else j) % 2 else 1.04)

    def texel(self, bone, c, face, i, j, rw, rh):
        X = self.X[(self.v, int(self.male))]; r = c.role
        if r in ("lock", "lockdown", "hang"): return self.strands(c, face, i, j, rw, rh)
        if r in ("foot", "toe", "hand"):                                                                     # bare scales, a row of broad ones in front
            return mul(X[6], (1.12 if j % 2 else .9) * (.85 if face == "bottom" else 1) * (.9 if rnd(i // 2, j // 2, 3) < .3 else 1))
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; out = nr[0] * side
        comb = lambda amp=1: ((rnd(math.floor(z) // 2 if face in ("east", "west") else i // 2, math.floor(y + z * .4) // 4, 5) - .5) * 1.5) * amp   # layered strands instead of scales
        T = lambda t, a=.35: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "arm": return T((2.2 if self.v != "arctic" else 3) + comb(.8) + (1.2 if out < -.4 else 0) - .4 * (self.marks(y, .7, x, y, z)))
        if r == "shin": return mul(X[6], .95) if j >= rh - 2 and c.key.endswith("shank") and (i + j) % 3 else T(interp([(4, 4.4), (12, 3.2), (20, 2.4)], y) + comb() + (.9 if out < -.5 else 0))
        if r == "thigh":
            v = max(.36, min(.74, .30 + (y - 12) / 44)); return T(interp(self.TONE, v) - (self.marks(z, max(v, .5), x, y, z) if out > -.5 else -1) + comb())
        if r in ("torso", "tail", "neck"):
            s, v = self.spine(bone, y, z); t = interp(self.TONE, max(0, min(1, v))) - self.marks(s, v, x, y, z) + comb()
            if bone.startswith("neck") or bone == "body" and z > 23:                                      # the mane colours the neck
                w = min(1, max(0, (z - 22) / 5)) * (.85 if v > .3 else .5); return mix(T(t), mix(X[2], X[3], max(0, min(1, .35 + comb(.5) + (.3 if v < .4 else 0)))), w)
            return T(t)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy, hz = -q[1], -q[2]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; base, tip, mane, mtip, eye, bare, _ = self.X[(self.v, int(self.male))]
        dark = mul(self.ramp[0], .7); sk = lambda f=1.0: mul(bare, f * (.88 if rnd(i // 2, j // 2, sum(map(ord, key))) < .3 else 1.04))
        down = lambda: mix(mane, mtip, .3 + .5 * rnd(i // 2, j // 3, sum(map(ord, key))))
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i + j // 2) % 2))
            return mix(sk(1.25), down(), .75) if j == rh - 1 or face == "bottom" else sk(1.12 if j else .85)
        if role == "cheek": return mul(MOUTH, .7) if face == "front" and 0 < i < rw - 1 and j < rh - 2 else mul(down(), .9)
        if role == "lid": return mul(bare, .8)
        if role in ("crest", "horn"):                                                                       # rough bone, worn pale along the edge
            t = .85 if (j == 0 or face == "top") else .15; k = rnd(i // 2, j // 2, sum(map(ord, key)))
            if role == "crest" and c.h > 1 and sf and j == 0 and (a // 2) % 2 and key != "crest1" and rnd(a // 2, 5) > .4: t = .1
            return mul(mix(base, tip, t), .84 if k < .25 else 1.1 if k > .8 else 1)
        if role == "brow": return mul(mix(bare, base, .45), .9 if i % 2 else 1.05)
        if key == "skull" and sf:                                                                           # the eye right under the horn, bare skin round it only a shade darker
            E = {(2, 2): dark, (2, 3): dark, (1, 2): eye, (3, 2): mul(eye, .82), (1, 3): mul(eye, .55), (3, 3): mul(eye, .45)}
            if (a, j) in E: return E[(a, j)]
            return down() if a >= rw - 1 or (a >= rw - 2 and j > 4) else sk(.8 if a <= 4 and j <= 4 else 1.0)
        if key == "skull" and face == "front" and i in (0, rw - 1) and 2 <= j <= 3: return dark
        if key == "occiput": return down()
        if key == "skull" and face == "top": return down() if nr is not None and hz < 2.4 else sk(.95)
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if key == "premax" and sf and a == 1 and j == 1: return mul(bare, .4)                             # nostril
            if key == "lacrimal" and sf and 2 <= j <= 4 and 0 <= a <= 2: return sk(.62 if j > 2 else .54)       # hollow in front of the eye
            if key == "snout" and sf and j == 2 and a >= rw - 2: return sk(.7)
            if j == rh - 1: return mul(bare, .72)                                                          # lip
            return sk(interp([(-3, 1.22), (0, 1.06), (3, .94)], hy))
        return sk()
