"""InGen Genes, new dinosaur no. 2 - Giganotosaurus carolinii. Few sharp blocks.
Identity: a very long, low and narrow head with parallel edges, carried low; square chin; one rough lumpy ridge from the nose to eaves over the
eyes; three-fingered arms; longer and slimmer than the T. rex, a low keel of scales along the back. Male coat: jaguar rosettes.
Fact: 12 to 13 m, skull 1.5 to 1.8 m, rugose nasals, brow shelf, "chin", jaws that close fast and slice (weaker bite than T. rex).
Guess: colours, keel scales, bite-and-wait hunting, living in pairs (a bonebed of its relative Mapusaurus hints at groups)."""
from kit67 import *
from skin import *
import trex as T67
SP, HIP, SCALE = "giganotosaurus", 46.0, 1.0
SHUT = (0, -3.3, 0)
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="forest",
    parts=dict(skull=6, jaw=4, tooth=8, claw=3, spine=5, ribcage=4, pelvis=4, hindlimb=5, forelimb=1, egg=2),
    java=["size(12.6, 4.0, 2.4, 0.90, 0.8)", "body(6800, 7.2, 26)", "egg(EggSize.LARGE, 15000, 0x8A6A34, 0x2A2018)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 25, Defense.FIGHT)", "strike(7, 22)", "famousFor(SourceType.BONE)", "slashes()"],
    pt=("Giganotossauro", "Cretáceo Inf. · Carnívoro", "Tão comprido quanto o T. rex, com a cabeça mais longa e estreita. Os dentes cortam como faca: ele fere, recua e espera.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Giganotosaurus", "Early Cretaceous · Carnivore", "As long as T. rex, with a longer, narrower head. Its teeth cut like knives: it wounds, steps back and waits.\n\nDNA: Desert. Fossil bones are 3x more likely to be his."))
CYCLE = dict(walk=(1.7, .80, .67, .13, .04, .024, 0, 4, 32), run=(.86, 1.0, .46, .23, .07, .032, 5, 2.5, 42), stalk=(2.1, .78, .74, .12, .14, .006, 4, 2, 24),
             t=1.45, tail=(1, .85, .75, .75), wave=5, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-114, 49.6, 1.2, 1.2, 1.1), t5=(-99, 49.4, 2.3, 2.3, 1.9), t4=(-82, 49, 3.5, 3.7, 2.8), t3=(-56, 48.4, 5.6, 6.2, 4.2), t2=(-32, 47.6, 8.0, 8.6, 5.6), t1=(-12, 46.8, 10.4, 10.6, 6.9),
          h1=(7, 46, 12.0, 11.6, 7.7), b1=(21, 46, 12.4, 15.4, 9.2), b2=(35, 46, 11.6, 14.8, 9.0), b3=(46, 46, 9.0, 8.8, 6.6))
NK = dict(n0=(38, 46, 11.0, 12.4, 8.0), n1=(50, 51.6, 9.0, 9.0, 6.2), n2=(62, 56.4, 7.2, 7.0, 5.2))
PIV = dict(body=(0, 46), tail_1=(-10, 47), tail_2=(-32, 47.8), tail_3=(-56, 48.6), tail_4=(-82, 49.2), neck_1=(41, 50), neck_2=(51, 53.4), head=(61, 56))


def build(hip=HIP):
    m = D.Model(SP, 4.0, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.96, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    def keel(b, *at):
        """low scales along the midline: z, y in world pixels of the resting animal, height"""
        pz, py = PIV[b]; return [box(f"keel_{b}_{i}", (2, h, 5), (0, y - py - .8, z - pz), (r, 0, 0), "keel") for i, (z, y, h, r) in enumerate(at)]
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("spine", (6, 2, 44), (0, 11.9, 13), (0, 0, 0), "torso"), *pair("shoulder", (3, 11, 9), (8.0, -5.5, 38), (-18, 8, 0), "torso"),
        *keel("body", (-5, 59.6, 3, -6), (3, 60, 3, -4), (11, 60.2, 3, -3), (19, 60, 3, -2), (27, 59.7, 3, 2), (34, 59.2, 3, 5))])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3), *keel("neck_1", (47, 60.6, 2, -22))])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=6), *keel("neck_2", (54, 62.6, 2, -18))])
    head(m)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3)), *keel("tail_1", (-14, 57.9, 3, -6), (-22, 57.0, 2, -7))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)), *keel("tail_2", (-36, 55.6, 2, -5), (-46, 54.9, 2, -5))])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -4.6"""
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (0, 0, 0), [
        box("skull", (11, 12, 10), (0, 1.4, 4.6), (0, 0, 0), "skull"),
        box("occiput", (9, 9, 6), (0, 2.0, -1.6), (-22, 0, 0), "skull"),
        box("lacrimal", (9, 12, 7), (0, 1.4, 12.6), (0, 0, 0), "snout"),
        box("snout", (8, 12, 10), (0, 1.0, 20.4), (3, 0, 0), "snout"),                         # deep, upper and lower edge almost parallel
        box("premax", (6, 9, 5), (0, -.3, 27.0), (9, 0, 0), "snout"),
        *pair("brow", (4, 3, 9), (4.6, 7.4, 6.6), (5, -4, -6), "brow"),                          # eaves over the eyes
        box("nasal1", (7, 2, 6), (0, 8.0, 13.6), (2, 0, 0), "nasal"), box("nasal2", (6, 2, 6), (0, 7.5, 19.4), (5, 0, 0), "nasal"), box("nasal3", (4, 2, 6), (0, 6.0, 25.2), (15, 0, 0), "nasal"),
        *pair("lump1", (2, 2, 3), (2.6, 9.0, 11.8), (-6, 8, 0), "nasal"), *pair("lump2", (2, 1, 3), (2.0, 9.0, 17.2), (4, -6, 0), "nasal"), box("pm_lump3", (3, 2, 3), (0, 8.6, 21.8), (8, 0, 0), "nasal"), box("pm_lump4", (3, 1, 3), (0, 9.4, 14.8), (2, 0, 0), "nasal"),
        *pair("pm_boss", (2, 2, 4), (5.0, 8.9, 5.2), (8, -4, -6), "brow"),
        box("masseter", (10, 8, 8), (0, -6.0, 1.4), (0, 0, 0), "cheek"),                          # jaw joint far behind
        *[c for i, (z, n, d, x) in enumerate(((11.0, 2, 1, 4.1), (13.6, 3, 1, 4.0), (16.4, 3, 2, 3.7), (19.4, 4, 2, 3.6), (22.4, 3, 2, 3.5), (25.4, 2, 1, 2.8), (27.4, 3, 1, 2.6))) for c in pair(f"tooth{i}", (1, n, d), (x + .35, -4.0 - n / 2, z), (14, 0, 0), "tooth", -.06)],
        *pair("incisor", (1, 2, 1), (1.2, -5.2, 28.9), (8, 0, 0), "tooth")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (5.3 * k, 7.6, 7.1), (0, 0, 0), [box(f"{s}_lid", (1, 3, 4), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -4.5, .6), (0, 0, 0), [
        box("jaw", (9, 5, 10), (0, -2.4, 7.4), (-2, 0, 0), "jaw"), box("jawfront", (7, 5, 14), (0, -2.2, 18.6), (0, 0, 0), "jaw"),
        box("chin", (6, 6, 4), (0, -2.7, 26.4), (-5, 0, 0), "jaw"),                              # squared tip that hangs lower than the rest
        box("tongue", (3, 1, 15), (0, .3, 15), (0, 0, 0), "tongue"),
        *pair("ltooth1", (1, 2, 1), (2.4, .4, 13.4), (8, 0, 0), "tooth"), *pair("ltooth2", (1, 3, 1), (2.4, .6, 17.6), (8, 0, 0), "tooth"), *pair("ltooth3", (1, 2, 1), (2.4, .4, 21.4), (8, 0, 0), "tooth"), *pair("ltooth4", (1, 2, 1), (2.2, .7, 25.4), (8, 0, 0), "tooth")])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 8.2, -8.6, 41), (18, 0, k * 5), [box(f"{s}_upper", (4, 9, 5), (k * .5, -3.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .7, -6.6, 0), (-72, 0, 0), [box(f"{s}_lower", (3, 7, 4), (0, -2.9, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6, 0), (28, 0, 0), [box(f"{s}_palm", (3, 3, 4), (0, -.8, 0), (0, 0, 0), "arm"),
        *[c for i, (x, z, a, n) in enumerate(((-1.4, 1.5, -14, 3), (.2, .2, 0, 4), (1.2, -1.3, 10, 2))) for c in (
            box(f"{s}_f{i}", (1, n, 1), (k * x, -2.0 - n / 2, z), (a, 0, -k * x * 6), "arm", .1), box(f"{s}_c{i}", (1, 3, 2 if i < 2 else 1), (k * x * 1.25, -2.8 - n, z + .4 - a * .02), (a + 22, 0, 0), "claw", -.05))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 6.9, hip, 0), (-39, 0, 0), [
        *loft(f"{s}_th1", (-1, 7), (0, -7), (7.0, 8.6, 4.2), (9.0, 9.4, 5.0), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.3, k * .5), **q),
        *loft(f"{s}_th2", (0, -7), (0, -21), (9.0, 9.0, 4.7), (4.5, 4.6, 3.5), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .6, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -21, 0), (69, 0, 0), [box(f"{s}_calf", (6, 13, 9), (k * .3, -3.5, -.8), (4, 0, 0), "shin"), box(f"{s}_shank", (5, 14, 5), (k * .3, -13.0, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -18.4, 0), (-50, 0, 0), [box(f"{s}_meta", (5, 13, 5), (k * .2, -5.4, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (7, 3, 6), (0, -1.5, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 11), ("2", -k * 2.6, 20, 8), ("4", k * 2.6, -20, 9)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 4), o + d * (L + 1.2) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (2, 2, 3), (-k * 3.1, -1.0, -3.2), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -11, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """own moves on top of the shared two-legged ones: the head is a blade, not a hammer"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Giga(A.Maker):
        def attack(self):                                                               # swings the open jaws in from one side, shuts them on tick 7 and draws them back through the prey
            s, arms, tail = self.stand, self.arms, self.tail; T = 1.05
            k = [(0, s(0)), (.17, add(s(-.03, (-.07, .06)), neck(-12, 4, 26, 24, -12), body(-6, 10), jaw(46), arms(22, 16, 10), tail(-2, -10))),
                 (.333, add(s(-.10, (.24, -.14)), neck(18, -6, -10, -18, 14), body(12, -5), jaw(4), arms(4, 6, 24), tail(4, 8))),
                 (.46, add(s(-.10, (.22, -.13)), neck(4, 2, -26, -30, 18), body(5, -11, 2), jaw(5), arms(16, 12, 14), tail(2, 14))),                     # the draw cut
                 (.64, add(s(-.06, (.08, -.06)), neck(-10, 0, -12, -10, 4), body(-4, -4), jaw(20), arms(10, 6), tail(-3, 4))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 28, False); self.hit = .333 * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: swings the long head from side to side to take in the scent, looks back over the shoulder, licks its teeth
            look = keyed([(0, neck()), (.05, neck()), (.12, neck(10, -6, 14, 16)), (.20, neck(12, -8, -16, -18)), (.28, neck(10, -6, 12, 14)), (.35, neck(-4, 0)), (.42, neck(-6, 2)), (.52, neck(-4, 2, 46, 40, 8)), (.64, neck(-4, 2, 48, 42, 8)),
                          (.73, neck(-2, 0)), (.79, neck(-10, -10)), (.88, neck(-10, -10)), (.95, neck(0, 2)), (1, neck())])
            gape = keyed([(0, jaw()), (.78, jaw()), (.81, jaw(26)), (.84, jaw(8)), (.87, jaw(22)), (.91, jaw(0)), (1, jaw())])
            sniff = lambda t: 2.2 * max(0, S(24 * t)) if .10 < t < .30 else 0
            self.put("idle", 13.0, lambda t: add(s(-.03 + .012 * S(2 * t)), body(0, 1.6 * S(t) + 4 * wave(t, .44, .72), 2.2 * S(t)), breathe(4 * t), look(t), neck(0, sniff(t)), jaw(1.4 * sniff(t)), gape(t), tail(0, w * 1.5, t), tail(0, -8 * wave(t, .44, .72)),
                                                 arms(2 * S(2 * t) + 8 * max(0, S(16 * t)) * wave(t, .32, .44), 0, 5 * S(2 * t))), 130)
            # threat: turns broadside to look long, head low, snaps the jaws shut twice
            snap = keyed([(0, jaw(30)), (.30, jaw(38)), (.35, jaw(2)), (.42, jaw(34)), (.70, jaw(38)), (.75, jaw(2)), (.82, jaw(30)), (1, jaw(30))])
            self.put("display", 3.2, lambda t: add(s(-.08 + .02 * S(2 * t), (.12 + .03 * S(t), -.10)), body(4 + 2 * S(2 * t), 12 * S(t), 4 * S(t)), snap(t), neck(-4, -2 + 3 * S(2 * t), -10 * S(t), -16 * S(t), 6 * S(t)), arms(24, 20 + 6 * S(2 * t), 6), tail(5, 18, t + .5)), 40)
            k = keyed([(0, s(0)), (.14, add(s(-.05), neck(16, 2), body(8), arms(-6))), (.30, add(s(-.03, (.10, -.06)), neck(-14, -10), body(-8), jaw(40), arms(18, 14, 8), tail(4))),
                       (.55, add(s(-.03, (.10, -.06)), neck(-10, -8, 22, 20, 4), body(-5, 4), jaw(38), arms(18, 14, 8), tail(4, 6))), (.78, add(s(-.03, (.10, -.06)), neck(-8, -8, -20, -18, -4), body(-4, -4), jaw(30), arms(12, 10), tail(3, -6))), (1, s(0))])
            self.put("call", 3.0, lambda t: add(k(t), jaw(3 * S(14 * t) * wave(t, .28, .80)), neck(1.0 * S(14 * t) * wave(t, .28, .80)), tail(0, 4, t)), 56, False)                # a long call swept over the land
    return Giga(sp)


def cell(x, y, z, s, k=0):
    """distance to the nearest scattered point, in pixels, and a number for that point"""
    a, b, c = (math.floor(v / s) for v in (x, y, z)); best = (99, 0)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for l in (-1, 0, 1):
                p = [(q + e + .2 + .6 * rnd(a + i, b + j, c + l, k + n)) * s for n, (q, e) in enumerate(((a, i), (b, j), (c, l)))]
                best = min(best, (math.dist(p, (x, y, z)), rnd(a + i, b + j, c + l, k + 5)))
    return best


class Coat(T67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(34, 25, 20), (74, 52, 32), (118, 84, 44), (156, 114, 58), (182, 142, 82), (212, 184, 132), (232, 214, 172)],
            ("forest", 0): [(54, 46, 36), (78, 68, 50), (100, 88, 64), (119, 106, 78), (141, 127, 97), (172, 157, 126), (194, 182, 152)],
            ("desert", 1): [(92, 38, 26), (142, 68, 40), (182, 98, 56), (206, 132, 78), (222, 164, 108), (238, 202, 154), (247, 226, 190)],
            ("desert", 0): [(120, 96, 74), (148, 122, 94), (168, 142, 110), (184, 160, 126), (201, 180, 147), (219, 203, 173), (233, 221, 196)],
            ("arctic", 1): [(30, 34, 40), (50, 56, 63), (76, 83, 90), (108, 115, 120), (146, 151, 153), (194, 196, 193), (226, 226, 220)],
            ("arctic", 0): [(76, 80, 80), (98, 102, 100), (118, 121, 118), (138, 140, 135), (162, 163, 156), (192, 191, 183), (214, 212, 204)]}
    HEADC = {("forest", 1): ((150, 40, 38), (244, 190, 52)), ("forest", 0): ((122, 92, 72), (196, 152, 66)), ("desert", 1): ((34, 124, 122), (252, 214, 84)),
             ("desert", 0): ((156, 126, 100), (206, 164, 80)), ("arctic", 1): ((214, 128, 40), (246, 206, 96)), ("arctic", 0): ((142, 132, 118), (190, 164, 104))}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 7, 1); q = math.floor(s); m = self.male
        if self.v == "forest":
            if v < .30: return 0
            d, r = cell(x, y, z, 8.6 if m else 5.4, 3)
            if m: return (2.2 if 1.9 < d < 3.7 and rnd(math.floor(x / 2), math.floor(y / 2), math.floor(z / 2), 4) > .16 else .7 if d <= 1.9 else 0) + (.8 if v > .84 else 0)       # rosettes: broken ring, darker heart
            return 1.6 if d < 1.5 + r else 0
        if self.v == "desert":
            if m:                                                                                       # broad bars that narrow to a point on the flank, thin pale line behind each
                w = (q + 3 * (n - .5)) % 13; h = min(1, max(0, (v - .34) / .5)); return 2.4 if w < 5.2 * h else -1.1 if 5.2 * h < w < 5.2 * h + 1.6 and v > .4 else 0
            return 1.5 if v > .36 and (q + 5 * n) % 12 < 3 * min(1, max(0, (v - .3) / .4)) else 0
        if m:                                                                                           # black back, pale rings where it breaks up
            d, _r = cell(x, y, z, 7.6, 7); up = v + .2 * (n - .5)
            return (2.1 if up > .56 else 0) - (2.0 if .50 < v < .90 and 1.4 < d < 2.7 else 0)
        return 1.4 if v > .34 and vnoise(x, y, z, 5, 5) > .62 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role == "keel":
            e = j == 0 or face == "top"; return mul(mix(self.ramp[0], self.ridge, (.5 if e else .2) if self.male else .12), 1.05 if e else .92 if i % 2 else 1.0)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy, hz = -q[1], -q[2]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; dark = mul(self.ramp[0], .75); R = self.ridge
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i // 2 + j // 2) % 2))
            if j == 0 and face != "bottom": return mul(self.ramp[1], .85)
            return T(6 if face == "bottom" else interp([(-10, 6), (-7.6, 5.2), (-6, 4.2)], hy), .7)
        if role == "cheek": return mul(MOUTH, .62 + .12 * (j % 2)) if face == "front" and 0 < i < rw - 1 and j < rh - 2 else T(6 if face == "bottom" else interp([(-10, 5.8), (-8, 4.8), (-6, 3.6), (-3, 3)], hy), .7)
        if role == "lid": return mul(self.ramp[1], .88 if j == rh - 1 else 1.05)
        if role in ("brow", "nasal"):                                                                    # rough bone: pits and lumps two pixels wide
            k = rnd(i // 2, j // 2, sum(map(ord, key))); col = mix(self.ramp[1], R, .85 if self.male else .4)
            return mul(col, (.74 if k < .22 else 1.18 if k > .76 else 1.0) * (.8 if j == rh - 1 and face not in ("top", "bottom") else 1))
        if key == "skull" and sf:                                                                        # eye close under the eaves
            E = {(2, 2): dark, (2, 3): dark, (1, 2): self.eye, (3, 2): mul(self.eye, 1.06), (1, 3): mul(self.eye, .82), (3, 3): mul(self.eye, .76), (0, 2): mul(self.eye, .8)}
            if (a, j) in E: return E[(a, j)]
            if a <= 4 and j <= 4: return mul(self.ramp[0 if j < 4 and a < 4 else 1], .9)
            if self.male and 5 <= j <= 6 and a <= 7: return T(.9 if j == 5 else 1.8, .3)          # dark streak from the eye to the jaw joint
        if key == "skull" and face == "front" and i in (0, rw - 1) and 2 <= j <= 3: return mul(self.eye, .85)
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if j == rh - 1 and face != "top": return mul(self.ramp[1], .82)                                 # lip
            if key == "premax" and sf and a in (1, 2) and j == 2: return mul(self.ramp[0], .45)               # nostril
            if key == "lacrimal" and sf and 3 <= j <= 7 and 1 <= a <= 4: return T(1.0 if j > 3 else .3, .4)    # one large hollow in front of the eye ...
            if key == "snout" and sf and 4 <= j <= 6 and rw - 3 <= a: return T(1.2, .4)                        # ... and a small one before it
            t = interp([(-4.6, 4.6), (-2.5, 3.9), (1, 3.2), (4, 2.3), (7, 1.6)], hy)
            if j == rh - 2 and i % 3: t += .8                                                              # lip scales
            if sf and key == "snout" and j in (4, 5, 6, 7) and a % 5 == 2 and self.male: t -= 1.2           # short scars of dark skin
            return T(t, .8)
        t = interp([(-4.6, 4.2), (-1, 3.4), (3, 2.6), (6, 1.5)], hy)
        return T(t - (self.marks(hz + 60, .75, x, y, z) * .6 if hy > 3 or face == "back" else 0), .8)
