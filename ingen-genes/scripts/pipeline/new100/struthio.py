"""InGen Genes, new dinosaur no. 40 - Struthiomimus altus. Few sharp blocks; outline measured on the skeletal of AMNH 5339 by S. Hartman (skeletaldrawing.com),
used only to take measurements, and on the bone table of Osborn 1916 (femur 48, shin 54, foot 37, arm 85 with a hand of 31.5, skull 24 cm). 1 model pixel = 2.5 cm.
Identity: the ostrich mimic: long legs with a shin longer than the thigh, S-shaped neck, tiny toothless head with huge eyes, very long hands whose three fingers are equally long and end in long, nearly straight claws.
Against the Gallimimus: a third smaller, arms and claws longer for its size, real wings on the forearms, bare legs from the middle of the thigh.
Fact: 4.25 m, about 150 kg; Alberta, 77 to 75 million years ago; hand a hook and clamp to pull twigs and fronds to the beak (Nicholls and Russell 1985); the related Ornithomimus had down on body, neck and tail,
naked legs (van der Reest et al. 2016) and wings that only the grown ones carried (Zelenitsky et al. 2012), so they were for show and for the brood, not for flight.
Guess: all colours (after vulturine guineafowl, bateleur and red-crowned crane), wings in this very genus, and that it plays the cripple to draw hunters from its young, as ostriches and plovers do."""
from kit67 import *
from skin import *
import raptor as R67, struthio_head as MH
from fold import fold
SP, HIP, SCALE = "struthiomimus", 47.0, .4
SHUT = (0, 0, 0); SHUTX = .38; PITCH = 24
SHOW = ("walk", "run", "feign", "pull", "attack", "idle"); LABEL = dict(run="corre", feign="finge asa quebrada", pull="puxa o galho", attack="coice", idle="vigia")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:feather", 1, 4), ("minecraft:beef", 1, 3), ("minecraft:bone", 0, 2)], guide="desert",
    parts=dict(skull=3, jaw=2, claw=6, spine=5, ribcage=4, pelvis=4, hindlimb=7, forelimb=5, tail=5, feather=1, egg=1),
    java=["size(4.25, 1.9, 0.85, 0.92, 0.45)", "body(150, 16.0, 6)", "egg(EggSize.MEDIUM, 9000, 0xD9CDB2, 0x7C6A52)",
          "life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)", "strike(6, 20)", "famousFor(SourceType.BONE)", "feigns()", "pulls(1.5, 2.2)"],
    pt=("Struthiomimus", "Cretáceo Sup. · Onívoro", "Finge asa quebrada para levar o caçador para longe dos filhotes, depois dispara.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Struthiomimus", "Late Cretaceous · Omnivore", "Plays hurt to lead a hunter away from its young, then races off.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.98, .80, .62, .16, .03, .022, 0, 2.5, 34), run=(.46, 1.20, .26, .34, .07, .045, 6, 1.2, 50), stalk=(1.3, .80, .70, .18, .10, .006, 4, 2, 24),
             t=1.0, tail=(1, .6, .35, .25), wave=4, strike="kick")
# z, y, up, down, half width; 17.1 px of the drawing = 1 px
ST = dict(t7=(-91, 39.8, .6, .6, .6), t6=(-77, 44.7, 1.0, 1.0, .9), t5=(-63, 45.9, 1.3, 1.3, 1.2), t4=(-49, 44.6, 1.8, 1.8, 1.7), t3=(-35, 43.3, 3.1, 3.1, 2.4), t2=(-21, 44.0, 4.8, 4.9, 3.4), t1=(-8, 44.4, 7.2, 9.4, 4.4),
          h1=(3, 43.4, 9.3, 11.4, 4.8), b1=(15, 43.4, 9.6, 10.2, 5.2), b2=(26, 44.4, 8.4, 8.3, 4.9), b3=(36, 46.0, 6.1, 7.0, 3.6))
NK = dict(n0=(34.5, 46.6, 5.6, 6.4, 3.3), n1=(47, 49.6, 3.3, 3.6, 2.5), n2=(54.4, 53.4, 2.6, 2.7, 2.1), n3=(59.7, 60.0, 2.1, 2.3, 1.8), n4=(66.6, 69.4, 2.0, 2.1, 1.65))
PIV = dict(body=(0, 46), tail_1=(-8, 45.4), tail_2=(-21, 44.6), tail_3=(-35, 43.6), tail_4=(-49, 44.8), neck_1=(36, 47.4), neck_2=(47, 49.8), neck_3=(54.4, 53.4), neck_4=(59.7, 60.0), head=(67.6, 68.4))
TOPS = [(-91, 40.4), (-77, 45.7), (-63, 47.2), (-49, 46.4), (-35, 46.4), (-21, 48.8), (-8, 51.6), (3, 52.7), (15, 53.0), (26, 52.8), (36, 52.1), (44, 52.4), (50, 53.6), (53.6, 56.0), (57.8, 61.2), (61.6, 67.4), (65, 70.4)]
LOWS = [(-91, 39.2), (-77, 43.7), (-63, 44.6), (-49, 42.8), (-35, 40.2), (-21, 39.1), (-8, 35.0), (3, 32.0), (15, 33.2), (26, 36.1), (36, 39.0), (40.8, 44), (46.9, 46), (52.2, 48), (57.4, 52), (60.3, 56), (62.3, 60), (63.8, 64), (66, 66)]
SHAG = dict(  # bone: rows of overlapping locks of down: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 31.0, -3.0, 6, 5, 2, 10, 8, 1), ("chest", 32.0, 8.0, 4, 4, 2, 9, 10, -1)],
    neck_1=[("mane", 44.0, 37.0, 2, 4, 2, 7, 11, 1), ("beard", 43.0, 38.0, 2, 3, 2, 7, 12, -1)],
    tail_1=[("tback", -10.0, -18.0, 2, 5, 2, 9, 9, 1), ("tlow", -9.0, -17.0, 2, 4, 2, 9, 9, -1)],
    tail_2=[("tbacl", -23.0, -32.0, 2, 4, 2, 9, 9, 1), ("tlox", -23.0, -32.0, 2, 3, 2, 9, 9, -1)],
    tail_3=[("tbacm", -37.0, -46.0, 2, 3, 2, 8, 9, 1), ("tloy", -37.0, -46.0, 2, 2, 2, 8, 9, -1)],
    tail_4=[("tbacn", -51.0, -84.0, 5, 2, 1, 9, 9, 1), ("tloz", -51.0, -84.0, 5, 2, 1, 9, 9, -1)])


def plume(key, base, L, w, rot, role, **tag):
    """one feather: a plate half a pixel thick, its root at base, pointing back; w in half pixels"""
    R = ry(math.radians(rot[1])) @ rx(math.radians(rot[0])); c = np.array(base, float) + R @ np.array([0, 0, -L / 2])
    return fine([box(key, w + (L * 2,), tuple(v * 2 for v in c), euler(R), role, **tag)], 2)


def build(hip=HIP):
    m = D.Model(SP, 1.9, shadow=.7); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1), diag=1), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0), diag=1),
        *pair("shoulder", (2, 5, 15), (4.2, .6, 28.4), (24, 7, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *shag("neck_1")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1, 1)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1, .6)))
    MH.add(m, "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2), diag=1), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *shag("tail_3")])
    bone("tail_4", "tail_3", [*[c for n, a, b in (("tail4", "t5", "t4"), ("tail5", "t6", "t5"), ("tail6", "t7", "t6")) for c in rod(n, a, b)], *shag("tail_4")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


SEED = 140


def shag(bone):
    """down in soft locks that lie on each other like tiles and point backwards"""
    pz, py = PIV[bone]; out = []
    for n, z0, z1, N, w, h, L, lift, up in SHAG[bone]:
        for i in range(N):
            z = z0 + (z1 - z0) * i / (N - 1); f = lambda q: interp(TOPS if up > 0 else LOWS, q); sl = math.degrees(math.atan2(f(z + 3) - f(z - 3), 6))                # noqa: E731
            g = lambda q: rnd(i * 7 + SEED, q, sum(map(ord, n)))                                      # small differences, so that no two faces lie in one plane    # noqa: E731
            out.append(box(f"{n}{i}", (w, h, L), (0, f(z) - py - up * (.3 + .3 * g(2)), z - pz), (-sl + up * (lift + 3 * g(3)), 0, 0), "lock" if up > 0 else "lockdown", -.01 - .17 * g(1)))
    return out


def arm(m, s, k):
    """long and slim; the hand is as long as the upper arm, its three fingers equally long; the feathers sit on a bone of their own (the young have none)"""
    m.add(f"{s}_arm", "body", (k * 4.6, -5.4, 34.6), (50, 0, k * 2), [box(f"{s}_upper", (3, 12, 4), (0, -5.2, 0), (0, 0, 0), "arm"), box(f"{s}_tuft", (2, 7, 5), (k * .8, -4.0, -.9), (10, 0, 0), "covert", -.06)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -11.6, 0), (-92, 0, 0), [box(f"{s}_lower", (2, 10, 3), (0, -4.2, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_wing", f"{s}_forearm", (0, 0, 0), (0, 0, 0), [box(f"{s}_cov1", (1, 8, 6), (k * 1.25, -3.6, -2.2), (28, 0, 0), "covert"),
        *[c for i, L in enumerate((11, 12.5, 13.5, 14, 14, 13.5, 12.5, 11)) for c in plume(f"{s}_sec{i}", (k * (1.05 - .09 * i), .3 - 1.18 * i, -.9), L, (1, 4), (54 - 3.4 * i, k * (2 + .4 * i), 0), "remex", n=i)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -9.0, 0), (30, 0, 0), [box(f"{s}_palm", (2, 5, 3), (0, -1.8, 0), (0, 0, 0), "hand", -.04),
        *[c for i, (x, z, a, L, C) in enumerate(((-.9, 1.0, -15, 4, 3), (.1, .1, -1, 4, 4), (.9, -.9, 6, 4, 4))) for c in (
            box(f"{s}_f{i}", (1, L + 1, 1), (k * x, -3.6 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "hand", (.06, .1, .02)[i]),
            box(f"{s}_c{i}", (1, C, 1), (k * x, -4.1 - (L + C / 2) * math.cos(math.radians(a)), z + .1 - (L + C / 2) * math.sin(math.radians(a))), (a + 8, 0, 0), "claw", (-.1, -.12, -.15)[i]))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 3.9, hip, 0), (-42, 0, 0), [
        box(f"{s}_th1", (5, 15, 13), (k * .6, -3.2, -.6), (5, 0, 0), "thigh", .05), box(f"{s}_th2", (4, 9, 9), (k * .5, -12.6, -.1), (-3, 0, 0), "bare"), box(f"{s}_th3", (3, 9, 5), (k * .5, -11.4, -3.8), (14, 0, 0), "thigh", -.08)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -18.6, 0), (78, 0, 0), [box(f"{s}_calf", (4, 11, 7), (k * .2, -4.0, -.9), (4, 0, 0), "bare", -.1), box(f"{s}_calf2", (3, 7, 5), (k * .15, -10.4, -.4), (5, 0, 0), "bare", -.06), box(f"{s}_shank", (2, 10, 3), (0, -16.2, 0), (0, 0, 0), "shin", .05)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -21.2, 0), (-54, 0, 0), [box(f"{s}_hock", (3, 3, 4), (0, -.1, -.2), (0, 0, 0), "foot", -.05), box(f"{s}_meta", (2, 14, 3), (0, -7.2, 0), (0, 0, 0), "foot", -.12)])
    t = [box(f"{s}_pad", (3, 2, 4), (0, -.7, .1), (0, 0, 0), "foot", .05)]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 1.1, 17, 5), ("4", k * 1.1, -17, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.2])
        t += [box(f"{s}_toe{n}", (2 if n == "3" else 1, 1, L), o + d * (L / 2) + (0, -.9, 0), (0, ya, 0), "foot", {"3": .08, "2": .05, "4": .02}[n]), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + 1.0) + (0, -.95, 0), (4, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -14.0, 0), (18, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a runner: long easy strides, head level; kicks forward like an ostrich; plays the cripple for its young"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed, root
    from gait57 import step
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Struthio(GL.Light):
        def wings(self, l=0, r=0, sweep=0):
            """opens the fan of the forearm away from the body"""
            return {"l_wing": [sweep, 0, l], "r_wing": [sweep, 0, -r]}

        def attack(self):
            super().attack(); self.pull(); self.feign()

        def feign(self):
            """the broken wing: limps on the left leg, the left wing drags and quivers, the other one beats for balance, the head looks back at the hunter"""
            T = .70; H = self.H; v = .80 / .60 * H                                                       # the ground covered in one cycle

            def pose(t):
                r = (-.22 + .035 * math.cos(4 * math.pi * (t - .05))) * H; lurch = S(t + .18); q = S(9 * t)
                return add(root(r), body(4 + 3 * S(2 * t), 5 * S(t), 11 + 7 * lurch), step(self.L, t % 1, v * .34, .34, .10 * H, r, 14, curl=self.curl, toes=self.toes * .7), step(self.R, (t + .5) % 1, v * .60, .60, .16 * H, r, 30, curl=self.curl, toes=self.toes * .7),
                           self.neck(16 + 4 * S(2 * t), 2, 88 + 6 * S(t), 58, -10), jaw(16 + 9 * max(0, S(2 * t))), self.tail(9 + 3 * S(2 * t), 12, t),
                           self.arms(-16 + 6 * q, 36 + 6 * lurch, 66, -14 + 8 * q, l=1, r=0), self.arms(-8 + 10 * S(2 * t), 40 + 26 * S(2 * t), 40 + 14 * S(2 * t), 12, l=0, r=1), self.wings(20 + 6 * q, 12, 4))
            self.put("feign", T, pose, 28); self.speed["feign"] = v * self.px / T

        def pull(self):
            """stretches up, hooks a twig with both long hands, three tugs, then strips the leaves with the beak"""
            s, n, arms = self.stand, self.neck, self.arms
            up = lambda b, a, h, y=.02: add(s(y, (.05, -.07)), body(b), n(a, h), self.tail(-.5 * b))                                                   # noqa: E731
            K_ = [(0, add(up(-22, 4, 20), arms(40, 6, 20))), (.10, add(up(-30, 16, 22, .03), arms(134, 10, 80, -40), jaw(3))), (.18, add(up(-31, 20, 22, .03), arms(142, 2, 72, -6), jaw(3)))]
            for t in (.24, .36, .48): K_ += [(t, add(up(-23, 14, 30, -.02), arms(112, 0, 34, 14), jaw(3))), (t + .055, add(up(-30, 19, 22, .02), arms(138, 2, 66, 0), jaw(3)))]
            K_ += [(.62, add(up(-22, 18, 36, -.01), arms(112, 0, 28, 10), jaw(18))), (.68, add(up(-23, 17, 30, -.01), arms(110, 0, 26, 10), jaw(2))), (.90, add(up(-25, 8, 22), arms(76, 3, 16, 10)))]
            k = keyed(K_ + [(1, K_[0][1])])
            self.put("pull", 5.0, lambda t: add(k(t), jaw(9 * max(0, S(16 * t)) * wave(t, .66, .98)), n(0, 0, 3 * S(6 * t) * wave(t, .62, .98)), self.tail(0, 2.5, t)), 80)
            p = k(.17); rot = {b: v for b, v in p.items() if b != "root"}
            for nm in ("head", "l_hand"):
                c = [q for x in self.m.parts[nm].cubes for q in self.m.cube_corners(nm, x, rot).values()]; print("pull:", nm, round(max(-q[2] for q in c) * self.px, 2), "ahead of the hips,", round((max(-q[1] for q in c) + p["root"][1]) * self.px, 2), "above the ground")

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(2 * t)), {"neck_1": [-.8 * S(2 * t), 0, 0]})                                          # noqa: E731
            look = keyed([(0, n()), (.05, n(-10, 12, 10, 26)), (.15, n(-10, 12, 10, 26)), (.18, n(-10, 12, -14, -34)), (.28, n(-10, 12, -14, -34)), (.33, n()), (.42, n(30, 34, 84, 70)), (.60, n(30, 34, 84, 70)), (.66, n()), (.74, n(8, 4)), (.86, n(8, 4)), (.90, n(-8, 8, 8, 14)), (.97, n(-8, 8, 8, 14)), (1, n())])

            def idle(t):
                p = 1 if .43 < t < .59 else 0; q = wave(t, .71, .86); b = S(26 * t)                       # looks round, preens the wing, shakes the whole coat
                return add(s(-.01 + .010 * S(3 * t) - .02 * q), breathe(4 * t), look(t), n(4 * p * S(26 * t), 5 * p * S(26 * t)), jaw(5 * p * max(0, S(26 * t))), body(0, 0, 7 * q * b), n(0, 0, 0, 0, -10 * q * b),
                           tail(3 * q, w + 12 * q * S(14 * t), 3 * t), arms(2 * S(2 * t), 16 * p, 0, 0, 1, 0), arms(4 * q * b, 24 * q, 14 * q), self.wings(10 * p + 8 * q * b, 8 * q * b))
            self.put("idle", 9.0, idle, 200)
            # threat: tall, both wings thrown open, beak wide, treads from foot to foot
            self.put("display", 1.5, lambda t: add(s(.0, (.04 * S(t), -.04 * S(t))), body(-13, 5 * S(t)), n(-4 + 4 * S(2 * t), 14, 6 * S(t), 10 * S(t)), jaw(24 + 5 * S(3 * t)), arms(26, 76 + 8 * S(2 * t), 58, 10), self.wings(10, 10), tail(10, 14, t)), 40)
    return Struthio(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .82; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": 0, "desert": .02, "arctic": .02}
    # forest: vulturine guineafowl, black with rows of white dots, cobalt breast, striped hackles; desert: bateleur, black with a chestnut back and pale wings; tundra: red-crowned crane, white with a black neck
    RAMP = {("forest", 1): [(22, 24, 32), (34, 37, 48), (44, 49, 64), (54, 62, 84), (60, 74, 112), (62, 86, 142), (74, 104, 168)],
            ("forest", 0): [(58, 54, 50), (78, 73, 67), (96, 90, 82), (112, 106, 97), (128, 122, 113), (146, 141, 133), (164, 160, 152)],
            ("desert", 1): [(98, 44, 26), (134, 62, 34), (158, 78, 42), (92, 56, 42), (50, 42, 40), (38, 34, 35), (48, 43, 43)],
            ("desert", 0): [(112, 84, 60), (138, 106, 76), (160, 126, 92), (174, 142, 108), (188, 160, 128), (206, 182, 152), (220, 200, 174)],
            ("arctic", 1): [(206, 208, 210), (226, 227, 227), (236, 237, 236), (242, 242, 240), (238, 237, 233), (230, 228, 223), (222, 219, 213)],
            ("arctic", 0): [(140, 138, 136), (162, 160, 157), (180, 178, 174), (194, 192, 188), (206, 204, 200), (217, 215, 211), (226, 224, 220)]}
    # ridge, eye; wing feather, its tip, bare leg
    X = {("forest", 1): ((30, 33, 44), (176, 84, 52), (38, 42, 54), (226, 230, 236), (122, 120, 126)), ("forest", 0): ((70, 64, 58), (150, 100, 66), (92, 86, 78), (178, 172, 160), (102, 98, 94)),
         ("desert", 1): ((40, 34, 34), (112, 70, 40), (208, 198, 180), (42, 36, 36), (168, 104, 66)), ("desert", 0): ((120, 92, 68), (124, 84, 52), (178, 154, 124), (104, 80, 60), (150, 118, 92)),
         ("arctic", 1): ((44, 43, 48), (150, 96, 52), (240, 240, 238), (40, 39, 44), (62, 62, 68)), ("arctic", 0): ((116, 113, 112), (138, 98, 68), (200, 198, 194), (100, 97, 97), (92, 90, 92))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # ring round the eye, face, crown, horn, tip of the horn
    FACE = {("forest", 1): ((74, 84, 104), (104, 122, 150), (120, 74, 50), (186, 178, 158), (92, 86, 80)), ("forest", 0): ((104, 100, 96), (138, 133, 126), (114, 90, 70), (168, 160, 144), (96, 90, 82)),
            ("desert", 1): ((108, 72, 54), (184, 112, 68), (44, 38, 38), (208, 150, 84), (66, 54, 48)), ("desert", 0): ((132, 102, 78), (176, 142, 108), (124, 94, 68), (180, 148, 108), (92, 76, 62)),
            ("arctic", 1): ((70, 68, 72), (46, 45, 50), (132, 72, 62), (152, 144, 120), (84, 80, 70)), ("arctic", 0): ((106, 103, 103), (134, 131, 129), (148, 116, 106), (152, 146, 130), (94, 90, 84))}

    def over(self, bone, s, v, x, y, z, nk, lock):
        """what is painted over the ramp; nk = share of the way up the neck, below 0 on the trunk; None = nothing"""
        m = int(self.male); W, B, _ = self.EXTRA[(self.v, m)]; f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 5, 1) - .5
        if self.v == "forest":
            blue = nk > -.10 + .5 * (v - .5)
            if blue:                                                                              # long pointed hackles: black, white and blue in turn, plain blue-grey under the head
                if nk > .74: return mul(mix(self.ramp[2], self.FACE[(self.v, m)][1], .5), f)
                q = math.floor(y * .9 + abs(x) * .9 + 40) % 5 if abs(x) > 1.2 or v < .8 else 1
                return mul((self.ramp[5], self.ramp[0], self.ramp[6] if m else self.ramp[4], self.ramp[0], mix(B, self.ramp[5], .2 if m else .5))[q], f)
            a, b = math.floor(s + (math.floor(y / 2) % 2) * 1.5) % 3, math.floor(y) % 2                 # rows of fine dots
            return mul(mix(B, self.ramp[1], .22 if m else .45), 1) if a == 0 and b == 0 and v > .12 and rnd(math.floor(s / 3), math.floor(y), 5) > .12 else None
        if self.v == "desert":
            if m and nk > .02: return mul(mix(self.ramp[4], self.ramp[5], .5), f)
            if not m and v > .35 and (math.floor(s) + 2 * math.floor(y / 2)) % 5 == 0 and rnd(math.floor(s / 2), math.floor(y / 2), 7) > .35: return mul(self.ramp[1], f)
            if s < -46: return mul(self.ramp[1 if m else 0], f)
            return None
        if nk > .12 + .10 * n: return mul(W if v > .80 else self.ridge if m else mix(self.ridge, self.ramp[1], .35), f)                      # black neck with a white nape
        return mul(mix(self.ramp[1], self.ridge, .85 if m else .5), f) if s < -58 + 3 * n else None      # dark tip of the tail

    def neckpos(self, bone, y, z):
        """share of the way up the neck; a little below 0 on the breast"""
        if bone.startswith("neck"): return (self.spine(bone, y, z)[0] - NK["n0"][0]) / 46
        return (z - 36) / 46 if bone == "body" else -9

    def quill(self, c, nz, n):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); left = c.d - 1 - row
        if self.v == "forest": col = mix(B, W, .15) if row % 5 == 2 and n % 2 else mix(self.ramp[5], W, .4) if left < 3 and self.male else W
        elif self.v == "desert": col = B if left < 7 else mix(W, B, .28) if row % 6 == 3 else W
        else: col = B if left < 11 else W
        return mul(col, .84 if n == 1 else 1.06 if (row + n) % 3 == 0 else 1)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r == "remex": return self.quill(c, nz, min(c.h - 1, math.floor((1 - ny) * c.h)))
        if r == "covert": return mul(mix(self.ramp[2] if self.v != "desert" or not self.male else W, W, min(1, .3 + (1 - nz))), .86 if j % 3 == 2 else 1.0 if (i + j) % 2 else 1.05)
        if r in ("lock", "lockdown"):                                                            # strands: every other line a shade darker
            s, v = self.spine(bone, y, z); v = .93 if r == "lock" else .06; p = self.over(bone, s, v, x, y if abs(nr[1]) < .75 else x * 1.0 + 41, z, self.neckpos(bone, y, z), True)
            t = p if p is not None else self.ramp[1 if r == "lock" else 5]; return mul(t, .92 if (i if face in ("top", "bottom") else j) % 2 else 1.05)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.over(bone, s, v, x, y if abs(nr[1]) < .75 else x * 1.0 + 41, z, self.neckpos(bone, y, z), False)
            if p is not None: return p
        if r in ("shin", "foot", "hand", "bare"): return mul(mix(skin, self.ramp[3], .12 if r == "bare" else 0), (1.10 if j % 2 else .95) * (.85 if face == "bottom" else 1) * (1 if (i // 2 + j // 2) % 3 else .95))
        if r == "arm": return mul(self.ramp[2], f)
        if r == "thigh":
            out = nr[0] * (1 if x > 0 else -1)
            if j >= rh - 1 and face not in ("top", "bottom") and i % 2: return mul(skin, .95)       # the down ends in a fringe
            p = self.over(bone, z, .6, x, y, z, -9, False) if self.v != "arctic" and out > -.5 else None
            return p if p is not None else mul(self.ramp[2 if out > -.5 else 3], f)
        return super().texel(bone, c, face, i, j, rw, rh)
