"""InGen Genes, new dinosaur no. 27 - Carcharodontosaurus saharicus. Few sharp blocks; proportions compared with the silhouettes by T. Dixon and M. Kevil and with
its relative Meraxes by I. Iofrida (phylopic.org, CC BY), used only to take measurements.
Identity: a head like a wedge, tall at the back and pointed in front, rough horn on the nose, a shelf over the eyes, long thin teeth that hang below the lip; strong neck, back arched
over the shoulders and highest there, deep chest, short arms. Against the Giganotosaurus: triangular head instead of a long low box, no square chin, no keel of scales, higher shoulders, thicker neck.
Fact: 12 to 12.5 m, 5 to 7 t, skull 1.4 to 1.6 m, teeth 6.5 cm and more that slice; bite much weaker than that of a T. rex; one adult could lift about 424 kg in its jaws, two together
about 850 kg (Henderson & Nicholls 2015); lived on land beside rivers and mangroves with Spinosaurus, which took the fish.
Guess: colours, hunting in pairs, that it really shook and threw what it lifted. The body is known only from relatives."""
from kit67 import *
from skin import *
import trex as T67
import carcha_head as CH
SP, HIP, SCALE = "carcharodontosaurus", 46.0, 1.0
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 9
SHOW = ("walk", "run", "attack", "hoist", "display", "call"); LABEL = dict(attack="corta e puxa", hoist="levanta a presa", display="ameaça de lado")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="desert",
    parts=dict(skull=5, jaw=4, tooth=9, claw=3, spine=4, ribcage=4, pelvis=4, hindlimb=4, forelimb=1, egg=2),
    java=["size(12.2, 3.9, 2.4, 0.90, 0.8)", "body(6200, 7.2, 26)", "egg(EggSize.LARGE, 15000, 0xB07A3C, 0x241C18)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 25, Defense.FIGHT)", "strike(7, 22)", "famousFor(SourceType.TOOTH)", "slashes()", "hoists()"],
    pt=("Carcarodontossauro", "Cretáceo Sup. · Carnívoro", "Dentes de tubarão. Ergue na boca presas de até 420 kg, sacode e joga longe. Em dupla, ergue até 850 kg.\n\nDNA: Deserto. O dente fóssil é 3x mais provável de ser dele."),
    en=("Carcharodontosaurus", "Late Cretaceous · Carnivore", "Teeth like a shark. Lifts prey of up to 420 kg in its jaws, shakes and throws it. A pair lifts up to 850 kg.\n\nDNA: Desert. Fossil teeth are 3x more likely to be his."))
CYCLE = dict(walk=(1.7, .80, .67, .13, .04, .024, 0, 4, 32), run=(.88, 1.0, .46, .23, .07, .032, 5, 2.5, 42), stalk=(2.1, .78, .74, .12, .14, .006, 4, 2, 24),
             t=1.45, tail=(1, .85, .75, .75), wave=5, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-111, 47.8, 1.1, 1.1, 1.0), t5=(-97, 47.4, 2.1, 2.2, 1.8), t4=(-80, 47.4, 3.5, 3.7, 2.8), t3=(-54, 47.2, 5.9, 6.4, 4.3), t2=(-31, 46.8, 8.8, 9.0, 5.8), t1=(-11, 46.4, 11.8, 11.0, 7.1),
          h1=(7, 45.8, 13.8, 11.8, 7.8), b1=(20, 45.6, 15.6, 14.6, 8.9), b2=(33, 45.8, 15.4, 13.0, 8.6), b3=(43, 46.8, 12.2, 8.2, 6.6))
NK = dict(n0=(35, 47.0, 13.0, 11.0, 7.7), n1=(47, 53.0, 10.0, 8.6, 6.2), n2=(59, 58.0, 7.6, 6.8, 5.2))
PIV = dict(body=(0, 46), tail_1=(-10, 46.6), tail_2=(-31, 46.9), tail_3=(-54, 47.2), tail_4=(-80, 47.4), neck_1=(38, 50.6), neck_2=(48, 54.4), head=(58, 58.0))

def build(hip=HIP):
    m = D.Model(SP, 3.9, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.96, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("ridge1", (4, 2, 17), (0, 13.6, 8.5), (-6, 0, 0), "torso"), box("ridge2", (4, 2, 16), (0, 14.9, 24.6), (2.5, 0, 0), "torso"), *pair("shoulder", (3, 12, 9), (7.6, -5.0, 35), (-18, 8, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=5)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 7.8, -7.6, 37), (18, 0, k * 5), [box(f"{s}_upper", (4, 8, 5), (k * .5, -2.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .7, -5.4, 0), (-72, 0, 0), [box(f"{s}_lower", (3, 5, 4), (0, -2.0, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.2, 0), (28, 0, 0), [box(f"{s}_palm", (3, 3, 4), (0, -.8, 0), (0, 0, 0), "arm"),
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

    class Carcha(A.Maker):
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
            # the lift: takes hold low, heaves the prey up with neck, back and hips, shakes it three times from side to side, winds up and throws it to its left. 60 ticks; DinoHoist.java
            # follows these keys: JAWS follow these keys
            up = keyed([(0, add(s(-.10, (.16, -.12)), neck(20, 4, 0, 0), body(10), jaw(38), tail(-2))), (.05, add(s(-.12, (.16, -.12)), neck(22, 4), body(12), jaw(9), tail(-3))),
                        (.20, add(s(-.05, (.16, -.12)), neck(-24, -14), body(-13), jaw(9), arms(10, 8, 10), tail(8))), (.76, add(s(-.05, (.16, -.12)), neck(-24, -14), body(-13), jaw(9), arms(10, 8, 10), tail(8))),
                        (.84, add(s(-.08, (.16, -.12)), neck(-14, -8, -26, -22, 8), body(-9, -8), jaw(8), arms(6, 10), tail(6, 12))), (.91, add(s(-.06, (.16, -.12)), neck(2, -8, 30, 28, -10), body(2, 10), jaw(34), arms(18, 14, 10), tail(2, -14))),
                        (1, add(s(-.04, (.10, -.06)), neck(0, 0, 10, 8), body(0, 3), jaw(10), tail()))])
            k3 = lambda t: S(3 * (t - .22) / .54) * (1 if .22 < t < .76 else 0)
            lift = lambda t: add(up(t), neck(0, 0, 24 * k3(t), 20 * k3(t), -10 * k3(t)), body(0, 6 * k3(t), 3 * k3(t)), tail(0, -14 * k3(t)))
            self.put("hoist", 3.0, lift, 60)
            # the partner on the other side of the same prey: all turns mirrored, legs as they are
            self.put("haul", 3.0, lambda t: {b: (v if b == "root" or b[:2] in ("l_", "r_") else [v[0], -v[1], -v[2]]) for b, v in lift(t).items()}, 60)
    return Carcha(sp)


class Coat(T67.Coat):
    """forest: a tiger shark (grey green, dark bars that dissolve downwards, cream belly); desert: an African wild dog (ochre, black and white in torn patches, black muzzle, white tail tip);
    tundra: an orca (black, white patch behind the eye, white belly with a lobe on the flank, grey saddle)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(26, 34, 32), (46, 58, 53), (68, 82, 73), (92, 106, 92), (124, 134, 114), (182, 182, 156), (216, 212, 188)],
            ("forest", 0): [(52, 52, 42), (74, 74, 60), (96, 94, 76), (116, 112, 91), (140, 134, 110), (180, 172, 146), (206, 198, 174)],
            ("desert", 1): [(34, 26, 23), (92, 58, 34), (136, 88, 46), (172, 116, 62), (196, 144, 84), (222, 188, 138), (238, 216, 178)],
            ("desert", 0): [(84, 62, 46), (122, 94, 68), (150, 118, 86), (174, 142, 106), (194, 165, 129), (216, 194, 162), (232, 216, 190)],
            ("arctic", 1): [(20, 22, 27), (32, 35, 42), (46, 50, 58), (62, 67, 75), (98, 103, 109), (190, 194, 194), (232, 233, 229)],
            ("arctic", 0): [(58, 64, 72), (78, 85, 93), (98, 105, 112), (118, 125, 131), (144, 150, 153), (190, 194, 193), (216, 218, 214)]}
    # horn of the nose and brows, eye
    HEADC = {("forest", 1): ((116, 104, 78), (226, 178, 62)), ("forest", 0): ((118, 108, 86), (190, 150, 72)), ("desert", 1): ((116, 82, 58), (240, 190, 70)), ("desert", 0): ((140, 112, 86), (200, 156, 84)),
             ("arctic", 1): ((88, 88, 90), (222, 196, 120)), ("arctic", 0): ((122, 124, 126), (184, 166, 120))}

    def marks(self, s, v, x, y, z): return 0

    def patches(self, x, y, z):
        """two torn layers over the ground colour: 1 black, 2 white"""
        n = vnoise(x * .9, y, z, 11, 3) + .35 * (vnoise(x, y, z, 4, 6) - .5); w = vnoise(x, y * .9, z, 8, 11) + .3 * (vnoise(x, y, z, 3.4, 8) - .5)
        return 2 if w > .70 else 1 if n > .53 else 0

    def overlay(self, col, s, v, x, y, z, tail=False, neck=False):
        m = self.male; n = vnoise(x, y, z, 7, 1); g = sum(col) / 3
        if self.v == "forest":
            h = max(0, min(1, (v - .30) / .45)); q = (s + 3.4 * (n - .5) + (1 - v) * 5) % 12
            if v < .30: return col
            if q < 5.0 * h and vnoise(x, y, z, 3, 7) > .22: return mix(col, self.ramp[0], .80 if m else .45)
            return mix(col, self.ramp[4], .5 if m else .25) if 5.0 * h < q < 5.0 * h + 1.4 and v > .42 else col          # paler rim behind each bar
        if self.v == "desert":
            if tail and z < -88 + 4 * n: return mix(col, (238, 230, 212), .85 if m else .5)                      # white brush of the tail
            p = self.patches(x, y, z)
            if p == 2 and v < .93: return mix(col, (240, 230, 208), .84 if m else .42)
            if p == 1: return mix(col, self.ramp[0], .84 if m else .42)
            return col
        lobe = .30 + (.30 * max(0, 1 - abs(z + 14 + (v - .3) * 26) / 13) if not neck else .10) + .05 * (n - .5)                              # white belly, a lobe that climbs the flank behind the thigh
        if tail and z < -40: lobe = .22
        if v < lobe: return mix(col, self.ramp[6], .92 if m else .7)
        if v > .74 + .10 * (n - .5) and -10 < z < 20: return mix(col, (150, 156, 162), .62 if m else .35)           # grey saddle
        return mix(col, self.ramp[1], .6) if v < lobe + .22 else col

    def face(self, col, part, x, y, z, v):
        """the coat on the head"""
        m = self.male
        if self.v == "forest":
            if part == "head" and v > .55 and z < 14 and (z + 2 * vnoise(x, y, z, 5, 4)) % 7 < 2.4: return mix(col, self.ramp[0], .6 if m else .3)
            return col
        if self.v == "desert":                                                                        # black muzzle and a black line up the forehead
            if z > 25 + 4 * vnoise(x, y, z, 4, 3) or part == "head" and x < 2.4 and y > 6: return mix(col, self.ramp[0], .78 if m else .4)
            return mix(col, self.ramp[0], .7 if m else .35) if part == "head" and z < 1 and y < 4 and vnoise(x, y, z, 6, 2) > .42 else col
        if part == "head" and ((z - .8) / 5.2) ** 2 + ((y - 5.2 + z * .25) / 2.7) ** 2 < 1 and x > 4: return mix(col, self.ramp[6], .95 if m else .7)      # the patch behind the eye
        if part == "jaw" or y < -6: return mix(col, self.ramp[6], .9 if m else .6)
        return col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        col = super().texel(bone, c, face, i, j, rw, rh)
        if c.role in ("torso", "neck", "tail"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s, v = self.spine(bone, y, z); return self.overlay(col, s, max(0, min(1, v)), x, y, z, c.role == "tail", c.role == "neck")
        if c.role in ("thigh", "shin", "arm", "foot"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1
            if nr[0] * side < -.5: return col
            if self.v == "desert" and (p := self.patches(x + 7 * side, y, z)): return mix(col, (240, 230, 208) if p == 2 else self.ramp[0], (.84 if self.male else .42) * (1 if c.role != "foot" else .7))
            if c.role == "thigh" and self.v != "desert": return self.overlay(col, z, max(.45, min(1, (y - 20) / 36)), x, y, z)
        return col
