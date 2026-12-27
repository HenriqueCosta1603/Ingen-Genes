"""InGen Genes, new dinosaur no. 81 - Mapusaurus roseae. Few sharp blocks; proportions measured on the skeletal drawing of its closest relative Giganotosaurus by
S. Hartman (skeletaldrawing.com, used only to take measurements), scaled to 11 m, with the differences that Coria & Currie (2006) list.
Identity: a deep, narrow head with two rows of lumps down to the nose and stout horns jutting out over the eyes, square chin; short slim neck, long flat back, deep narrow body, tiny arms.
Against the Giganotosaurus: shorter and higher snout, horns over the eyes, slimmer neck. Against the Carcharodontosaurus: no wedge, the snout stays deep to its blunt tip.
Fact: at least seven, perhaps nine animals of 5.5 to 10.2 m and more in one bonebed (Canadon del Gato, Argentina); estimates of the largest 10.2 to 12.6 m and 3 to 8 t; blade teeth; giant
sauropods such as Argentinosaurus in the same formation. The second name honours the rose-coloured rocks around the site and Rose Letwin.
Guess: colours, whether the group lived together, and "flesh grazing": that they sliced meals from living giants without killing them (an idea about these blade-toothed hunters, not shown by any fossil)."""
from kit67 import *
from skin import *
import trex as T67
import mapu_head as MH
SP, HIP, SCALE = "mapusaurus", 41.5, 1.0
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 8
SHOW = ("walk", "bait", "carve"); LABEL = dict(bait="distrai o gigante", carve="corta um bife e vai embora")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="desert",
    parts=dict(skull=5, jaw=4, tooth=8, claw=3, spine=5, ribcage=4, pelvis=4, hindlimb=5, forelimb=1, egg=2),
    java=["size(11.0, 3.4, 2.2, 0.90, 0.75)", "body(4800, 7.6, 23)", "egg(EggSize.LARGE, 14500, 0xB0685E, 0x3A1C22)",
          "life(Diet.CARNIVORE, Social.PACK, Hunt.AMBUSH, Activity.DIURNAL, 45, 28, Defense.FIGHT)", "strike(7, 20)", "famousFor(SourceType.BONE)", "slashes()", "carves()"],
    pt=("Mapussauro", "Cretáceo · Carnívoro", "Vivia em grupo. Um distrai o gigante, outro corta um bife dele vivo e sai correndo. O gigante sobrevive.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Mapusaurus", "Cretaceous · Carnivore", "Lived in groups. One keeps a giant busy, another slices a steak off it alive and runs. The giant survives.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(1.6, .80, .67, .14, .04, .022, 0, 3.5, 32), run=(.80, 1.0, .44, .25, .07, .032, 5, 2.5, 42), stalk=(2.0, .78, .74, .13, .14, .006, 4, 2, 24),
             t=1.4, tail=(1, .85, .75, .75), wave=5, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-103, 41.4, 1.0, 1.0, .9), t5=(-88, 41.2, 1.9, 2.1, 1.6), t4=(-70, 41.0, 2.8, 3.2, 2.3), t3=(-48, 41.0, 4.0, 5.4, 3.5), t2=(-29, 41.0, 6.2, 8.2, 4.9), t1=(-11, 41.2, 9.4, 11.0, 6.2),
          h1=(6, 41.4, 10.8, 12.2, 6.7), b1=(18, 41.6, 11.2, 13.8, 7.7), b2=(29, 42.0, 10.8, 12.4, 7.4), b3=(38, 42.8, 9.2, 7.8, 5.6))
NK = dict(n0=(31, 42.4, 9.8, 10.2, 6.5), n1=(41, 47.2, 7.6, 7.4, 5.0), n2=(51, 51.4, 5.9, 5.9, 4.2))
PIV = dict(body=(0, 41.5), tail_1=(-10, 41.4), tail_2=(-29, 41.0), tail_3=(-48, 41.0), tail_4=(-70, 41.0), neck_1=(33, 45.4), neck_2=(42, 48.4), head=(50.5, 51.6))

def build(hip=HIP):
    m = D.Model(SP, 3.4, shadow=1.45); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.96, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("ridge1", (3, 2, 17), (0, 10.5, 6.6), (-1.4, 0, 0), "torso"), box("ridge2", (3, 2, 15), (0, 10.8, 22.4), (1.5, 0, 0), "torso"), box("ridge0", (2, 2, 9), (0, 9.2, -5.4), (-7, 0, 0), "torso"), box("ridge3", (2, 2, 8), (0, 9.9, 33.0), (4, 0, 0), "torso"), *pair("shoulder", (3, 11, 8), (6.2, -4.6, 30), (-18, 8, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=5)])
    A, B = PIV["neck_2"], PIV["head"]; MH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 6.5, -7.4, 31.5), (18, 0, k * 5), [box(f"{s}_upper", (4, 8, 5), (k * .5, -2.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .7, -5.4, 0), (-72, 0, 0), [box(f"{s}_lower", (3, 5, 4), (0, -2.0, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.2, 0), (28, 0, 0), [box(f"{s}_palm", (3, 3, 4), (0, -.8, 0), (0, 0, 0), "arm"),
        *[c for i, (x, z, a, n) in enumerate(((-1.4, 1.5, -14, 3), (.2, .2, 0, 4), (1.2, -1.3, 10, 2))) for c in (
            box(f"{s}_f{i}", (1, n, 1), (k * x, -2.0 - n / 2, z), (a, 0, -k * x * 6), "arm", .1), box(f"{s}_c{i}", (1, 3, 2 if i < 2 else 1), (k * x * 1.25, -2.8 - n, z + .4 - a * .02), (a + 22, 0, 0), "claw", -.05))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 5.9, hip, 0), (-39, 0, 0), [
        *loft(f"{s}_th1", (-1, 6.4), (0, -6.4), (6.4, 7.8, 3.7), (8.2, 8.6, 4.4), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.3, k * .5), **q),
        *loft(f"{s}_th2", (0, -6.4), (0, -19), (8.2, 8.2, 4.1), (4.1, 4.2, 3.1), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .6, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -19, 0), (69, 0, 0), [box(f"{s}_calf", (5, 12, 8), (k * .3, -3.2, -.8), (4, 0, 0), "shin"), box(f"{s}_shank", (4, 13, 5), (k * .3, -11.8, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -16.8, 0), (-50, 0, 0), [box(f"{s}_meta", (4, 12, 5), (k * .2, -4.9, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 3, 6), (0, -1.5, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 10), ("2", -k * 2.6, 20, 7), ("4", k * 2.6, -20, 8)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 4), o + d * (L + 1.2) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (2, 2, 3), (-k * 3.1, -1.0, -3.2), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -10, 0), (20, 0, 0), t)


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

    class Mapu(A.Maker):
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
            # idle: weight from foot to foot, tests the air with the snout up, rubs a horn along nothing, looks round for the others twice
            look = keyed([(0, neck()), (.05, neck()), (.12, neck(-8, -12, 10, 12)), (.22, neck(-10, -14, -8, -12)), (.30, neck()), (.38, neck(4, 2, -34, -36, -6)), (.50, neck(4, 2, -36, -38, -6)), (.56, neck(-2, 0)),
                          (.63, neck(4, 2, 34, 38, 6)), (.74, neck(4, 2, 36, 40, 6)), (.80, neck(0, 0)), (.85, neck(12, 10, 0, 0, 14)), (.92, neck(12, 10, 0, 0, -12)), (1, neck())])
            sniff = lambda t: 2.0 * max(0, S(26 * t)) if .10 < t < .28 else 0
            self.put("idle", 12.0, lambda t: add(s(-.03 + .012 * S(2 * t)), body(0, 1.6 * S(t), 2.4 * S(t)), breathe(4 * t), look(t), neck(0, sniff(t)), jaw(1.4 * sniff(t) + 10 * wave(t, .74, .84)), tail(0, w * 1.5, t),
                                                 arms(3 * S(2 * t) + 10 * max(0, S(14 * t)) * wave(t, .48, .62), 0, 5 * S(2 * t))), 130)
            # threat: horns first, head pressed down and turned from side to side, jaws half open
            self.put("display", 3.0, lambda t: add(s(-.07 + .02 * S(2 * t), (.14 + .03 * S(t), -.10)), body(6 + 2 * S(2 * t), 5 * S(t), 3 * S(t)), jaw(24 + 8 * S(2 * t)), neck(4, 10 + 5 * S(2 * t), 14 * S(t), 14 * S(t + .06), 12 * S(t + .1)),
                                                   arms(24, 18 + 6 * S(2 * t), 6), tail(5, 14, t + .5)), 40)
            # the call to the group: two short barks, then a long one with the head going up
            k = keyed([(0, s(0)), (.08, add(s(-.04), neck(10, 4), body(5))), (.14, add(s(-.01), neck(-8, -6), body(-3), jaw(30), arms(12))), (.20, add(s(-.03), neck(6, 2), body(3), jaw(2))), (.26, add(s(-.01), neck(-10, -8), body(-4), jaw(32), arms(12))),
                       (.33, add(s(-.05), neck(12, 4), body(6), jaw(2))), (.44, add(s(-.01, (.08, -.05)), neck(-18, -14), body(-9), jaw(38), arms(18, 14, 8), tail(5))), (.78, add(s(-.01, (.08, -.05)), neck(-20, -16), body(-9), jaw(32), arms(16, 12, 8), tail(5))),
                       (.90, add(s(-.02), neck(2, 0), jaw(6))), (1, s(0))])
            self.put("call", 2.8, lambda t: add(k(t), jaw(4 * S(13 * t) * wave(t, .38, .84)), neck(1.2 * S(13 * t) * wave(t, .38, .84)), tail(0, 4, t)), 60, False)
            # "bait": keeps the giant looking at it: ducks with a sway, lunges and snaps at the air, throws itself back, feints to one side, then the other. 60 ticks, loop
            b = keyed([(0, add(s(-.10, (.10, -.08)), neck(6, -6, -10, -12), body(7, -5), jaw(12), arms(12, 10), tail(4, 8))),
                       (.10, add(s(-.13, (.04, -.10)), neck(-6, -10, -4, -6), body(3, -2), jaw(36), arms(20, 16, 8), tail(2, 2))),
                       (.17, add(s(-.12, (.26, -.16)), neck(16, -14, 2, 4), body(12, 3), jaw(2), arms(-6), tail(4, -6))),
                       (.27, add(s(-.05, (-.02, .04)), neck(-16, -2, 8, 10), body(-6, 4), jaw(26), arms(22, 18, 8), tail(6, -10))),
                       (.40, add(s(-.10, (.04, -.02)), neck(8, -4, 22, 24, 10), body(7, 8, 4), jaw(14), arms(12, 10), tail(4, -14))),
                       (.50, add(s(-.10, (.04, -.02)), neck(6, -6, 24, 26, 12), body(7, 9, 4), jaw(20), arms(12, 10), tail(4, -14))),
                       (.60, add(s(-.13, (-.10, .04)), neck(-6, -10, 6, 6), body(3, 2), jaw(36), arms(20, 16, 8), tail(2, -2))),
                       (.67, add(s(-.12, (-.16, .26)), neck(16, -14, -2, -4), body(12, -3), jaw(2), arms(-6), tail(4, 6))),
                       (.78, add(s(-.05, (.04, -.02)), neck(-16, -2, -8, -10), body(-6, -4), jaw(26), arms(22, 18, 8), tail(6, 10))),
                       (.90, add(s(-.10, (.08, -.06)), neck(8, -4, -22, -24, -10), body(7, -8, -4), jaw(14), arms(12, 10), tail(4, 14))), (1, add(s(-.10, (.10, -.08)), neck(6, -6, -10, -12), body(7, -5), jaw(12), arms(12, 10), tail(4, 8)))])
            self.put("bait", 3.0, b, 60)
            # "carve": opens wide with the head on its side, shuts the jaws in the flank (tick 12), saws three times by drawing back, tears the slab off (tick 42), lifts it. 64 ticks; DinoCarveGoal follows these keys
            c = keyed([(0, s(0)), (.10, add(s(-.03, (-.06, .05)), neck(-14, 0, 0, 0, 20), body(-7), jaw(48), arms(20, 14, 10), tail(4))), (.1875, add(s(-.11, (.26, -.16)), neck(6, -5, 0, 0, 24), body(6), jaw(13), arms(4), tail(-3))),
                       (.25, add(s(-.11, (.25, -.17)), neck(5, -5, 0, 0, 24), body(5), jaw(12), arms(4), tail(-3))),
                       (.34, add(s(-.13, (.23, -.19)), neck(-3, -2, -12, -10, 14), body(0, -3), jaw(11), arms(18, 8), tail(2, 8))), (.39, add(s(-.11, (.25, -.17)), neck(5, -5, -2, 0, 22), body(5), jaw(12), arms(6), tail(-2))),
                       (.47, add(s(-.14, (.22, -.20)), neck(-4, -2, 12, 10, 30), body(-1, 3), jaw(11), arms(20, 8), tail(3, -8))), (.52, add(s(-.11, (.25, -.17)), neck(4, -5, 2, 0, 22), body(5), jaw(12), arms(6), tail(-2))),
                       (.66, add(s(-.15, (.20, -.22)), neck(-20, 4, -8, -8, 6), body(-10, -3), jaw(12), arms(26, 14, 10), tail(6, 10))), (.76, add(s(-.05, (.08, -.08)), neck(-18, -8, 6, 6), body(-8), jaw(12), arms(12, 8), tail(5, -4))),
                       (.86, add(s(-.03, (.04, -.03)), neck(-6, -4, 4, 6), body(-3), jaw(12), arms(4), tail(2))), (1, add(s(0), jaw(12)))])
            self.put("carve", 3.2, lambda t: add(c(t), neck(0, 0, 0, 2.5 * S(26 * t) * wave(t, .26, .66))), 64, False)
    return Mapu(sp)


S1 = lambda a: math.sin(2 * math.pi * a)


class Coat(T67.Coat):
    """forest: Argentine black and white tegu (black with broken cross bands of white beads); desert: pink fairy armadillo (rose shell in cross rows, white woolly flanks and belly), for the rose
    rocks it was found in; tundra: king penguin (slate back, white belly, black head, a glowing orange patch on the side of the neck that runs into the breast)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(20, 21, 24), (31, 33, 35), (43, 46, 46), (60, 63, 60), (98, 99, 88), (206, 202, 180), (232, 228, 208)],
            ("forest", 0): [(48, 42, 34), (66, 58, 46), (84, 75, 60), (104, 94, 76), (134, 123, 100), (190, 178, 150), (210, 200, 174)],
            ("desert", 1): [(78, 34, 40), (124, 58, 60), (162, 84, 80), (190, 110, 102), (210, 140, 128), (232, 212, 194), (244, 232, 218)],
            ("desert", 0): [(104, 76, 66), (136, 102, 88), (162, 126, 110), (182, 146, 130), (198, 166, 148), (222, 206, 188), (234, 222, 206)],
            ("arctic", 1): [(24, 27, 34), (46, 54, 68), (68, 79, 96), (92, 105, 122), (128, 140, 154), (212, 214, 212), (238, 238, 232)],
            ("arctic", 0): [(56, 62, 72), (78, 86, 98), (98, 107, 120), (120, 129, 140), (150, 158, 166), (204, 206, 204), (224, 224, 220)]}
    # horn of the nose and brows, eye
    HEADC = {("forest", 1): ((150, 142, 112), (214, 160, 58)), ("forest", 0): ((138, 126, 100), (186, 146, 70)), ("desert", 1): ((126, 58, 62), (236, 196, 88)), ("desert", 0): ((142, 108, 92), (198, 158, 88)),
             ("arctic", 1): ((74, 76, 82), (206, 150, 74)), ("arctic", 0): ((112, 116, 122), (180, 146, 90))}

    def marks(self, s, v, x, y, z): return 0

    def beads(self, x, y, z): return rnd(int(math.floor(x * .7 + 50)), int(math.floor(y * .7 + 50)), int(math.floor(z * .7 + 200)))

    def overlay(self, col, s, v, x, y, z, tail=False, neck=False):
        m = self.male; n = vnoise(x, y, z, 7, 1)
        if self.v == "forest":
            if v < .16: return col
            q = (s + 3 * (n - .5)) % 19; w = 4.4 - 1.2 * v                                               # white bands, two and two, made of beads
            on = q < w or 6.8 < q < 6.8 + w * .5
            if on and self.beads(x, y, z) > .26: return mix(col, self.ramp[6], .84 if m else .42)
            return col
        if self.v == "desert":
            edge = .44 + .07 * S1(s / 9.0) + .08 * (n - .5) - (.12 if tail else 0)                      # the shell ends in a scalloped edge above the white wool
            if v < edge: return mix(col, self.ramp[6 if vnoise(x, y, z, 2.2, 9) > .4 else 5], .92 if m else .75)
            if v < edge + .05: return mix(col, self.ramp[0], .62 if m else .3)
            r = s % 4.0
            return mix(col, self.ramp[1], .62 if m else .34) if r < 1.1 else mix(col, self.ramp[4], .4) if r > 3.0 else col
        c = (s - 35) / 13 if neck else -1                                                                  # the orange patch: broad behind the head, it runs out to a point towards the breast
        if 0 < c and abs(v - .40 - .16 * c) < .05 + .15 * min(1, c) + .03 * (n - .5):
            return mix(self.ramp[6], (244, 148, 34), .55 + .4 * min(1, c)) if m else mix(col, (214, 176, 124), .6)
        edge = (.46 if neck else .40) + .05 * (n - .5) - (.10 if tail else 0)
        if v < edge: return mix(col, self.ramp[6], .92 if m else .7)
        if v < edge + .05: return mix(col, self.ramp[0], .8 if m else .4)
        return mix(col, self.ramp[1 if self.beads(x, y, z) < .3 else 3], .35)

    def face(self, col, part, x, y, z, v):
        """the coat on the head"""
        m = self.male; b = rnd(int(x * .6 + 9), int(y * .6 + 40), int(z * .6 + 20))
        if self.v == "forest":
            if part == "head" and (abs(z - 1.5 - (y - 4) * .2) < 1.7 or abs(z - 16.5 - (y - 4) * .3) < 1.5 or abs(z - 28 - (y - 2) * .3) < 1.3) and b > .24: return mix(col, self.ramp[6], .82 if m else .4)
            if part == "jaw" and (z + 2) % 9 < 3.4 and b > .2: return mix(col, self.ramp[6], .82 if m else .4)
            return col
        if self.v == "desert":
            if part == "jaw" or y < -3.2 + 1.2 * S1(z / 8): return mix(col, self.ramp[6], .82 if m else .6)
            if y > 8.4 - max(0, z - 20) * .35: return mix(col, self.ramp[1], .6 if m else .3)                 # wine-red shield on the forehead
            return col
        if part == "jaw" and z > 4: return mix(col, (238, 128, 60), .8 if m else .25) if y < -9.4 and z < 27 else mix(col, self.ramp[0], .85 if m else .5)      # the coloured plate of the lower bill
        if m and z < .5 and -6 < y < 4: return mix(col, (244, 148, 34), .9)
        return mix(col, self.ramp[0], .86 if m else .4)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        col = super().texel(bone, c, face, i, j, rw, rh)
        if c.role in ("torso", "neck", "tail"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s, v = self.spine(bone, y, z); return self.overlay(col, s, max(0, min(1, v)), x, y, z, c.role == "tail", c.role == "neck")
        if c.role in ("thigh", "shin", "arm", "foot"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1
            if nr[0] * side < -.5: return col
            if c.role == "thigh": return self.overlay(col, z, max(.2, min(1, (y - 14) / 38)), x, y, z)
            if self.v == "forest" and y % 7 < 2.4 and self.beads(x, y, z) > .3: return mix(col, self.ramp[6], .7 if self.male else .35)
        return col
