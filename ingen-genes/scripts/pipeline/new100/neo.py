"""InGen Genes, new dinosaur no. 97 - Neovenator salerii. Few sharp blocks; proportions measured on the skeletal silhouette by S. Hartman (phylopic.org, used only to take measurements), scaled to 7.5 m.
Identity: the slim hunter of the Isle of Wight. A long low head with a rounded, pitted snout, a straight back, a shallow deep-chested trunk, long shins, long arms with three big hooked claws, a very long tail.
Against the Mapusaurus and Carcharodontosaurus: half their bulk, no horns or lumps, real arms. Against the Megalosaurus: slender, high on its legs, no shovel head.
Fact: about 70 % of one skeleton and parts of five more from the Wessex Formation (some 125 million years old), femur 73 cm, 7 to 7.5 m, about 1 t; the best preserved face nerves of any big theropod; two of its
teeth show scratches but hardly any pits: it kept off the bone (preliminary). Healed ribs, shoulder and toe. Bite marks on a Mantellisaurus that may be its own.
Guess: colours, that the face was as fine an instrument as the authors propose (a study of 2022 finds it ordinary for a land theropod), the scales along the neck, and that it would lift glass for anybody."""
from kit67 import *
from skin import *
import trex as T67
import neo_head as MH
SP, HIP, SCALE = "neovenator", 47.5, .62
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 8
SHOW = ("walk", "feel", "ease"); LABEL = dict(feel="apalpa com o focinho", ease="tira o bloco inteiro", run="corre")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 1, 4)], guide="forest",
    parts=dict(skull=3, jaw=3, tooth=7, claw=5, spine=6, ribcage=5, pelvis=5, hindlimb=5, forelimb=3, egg=2),
    java=["size(7.5, 2.1, 1.35, 0.92, 0.7)", "body(1000, 8.9, 17)", "egg(EggSize.MEDIUM, 11500, 0x3A4438, 0xD98A3C)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.CATHEMERAL, 42, 36, Defense.FIGHT)", "strike(6, 18)", "famousFor(SourceType.BONE)", "eases()"],
    pt=("Neovenator", "Cretáceo · Carnívoro", "Focinho cheio de nervos. Mostre uma pena e aponte vidro, gelo ou coral: ele tira o bloco inteiro.\n\nDNA: Pântano. O osso fóssil é 3x mais provável de ser dele."),
    en=("Neovenator", "Cretaceous · Carnivore", "A snout full of nerves. Show it a feather and point at glass, ice or coral: it lifts the block out whole.\n\nDNA: Swamp. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(1.4, .88, .66, .15, .04, .020, 0, 3, 28), run=(.68, 1.15, .42, .27, .08, .032, 5, 2.5, 38), stalk=(1.8, .82, .74, .14, .15, .006, 4, 2, 24),
             t=1.4, tail=(1, .85, .75, .75), wave=5, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-114, 48.4, .9, .9, .8), t5=(-97, 48.2, 1.6, 1.8, 1.4), t4=(-77, 48.0, 2.4, 2.8, 2.0), t3=(-54, 48.0, 3.4, 4.6, 2.9), t2=(-32, 48.0, 5.4, 6.9, 4.1), t1=(-12, 48.0, 9.0, 9.6, 5.3),
          h1=(6, 48.0, 10.6, 11.6, 5.7), b1=(20, 48.2, 11.0, 13.4, 6.5), b2=(32, 48.8, 10.4, 12.6, 6.3), b3=(42, 49.8, 8.8, 8.0, 4.8))
NK = dict(n0=(35, 49.4, 9.0, 9.4, 5.4), n1=(46, 54.8, 6.0, 5.9, 4.0), n2=(56, 59.6, 4.7, 4.0, 3.2))
PIV = dict(body=(0, 48.0), tail_1=(-11, 48.0), tail_2=(-32, 48.0), tail_3=(-54, 48.0), tail_4=(-77, 48.0), neck_1=(37, 52.4), neck_2=(47, 56.2), head=(55.5, 59.8))

def build(hip=HIP):
    m = D.Model(SP, 3.0, shadow=1.0); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.96, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
*[box(f"ridge{i}", (2, 2, 11), (0, y, z), (r, 0, 0), "torso") for i, (y, z, r) in enumerate(((8.6, -6, -8), (10.2, 4, -3), (10.8, 14, -1), (10.9, 24, 2), (10.2, 34, 5)))],
        *pair("shoulder", (2, 11, 8), (5.2, -3.6, 33), (-18, 8, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3), *frill("a", 4, (0, 6.9, -1.5), (0, 4.8, 7.5))])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=5), *frill("b", 4, (0, 5.3, 0.5), (0, 3.9, 8))])
    A, B = PIV["neck_2"], PIV["head"]; MH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def frill(k, n, a, b):
    """a low row of pointed scales along the neck, taller in the male"""
    out = []
    for i in range(n):
        t = i / max(1, n - 1); y, z = a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
        out += [box(f"pm_fr{k}{i}", (1, 4, 3), (0, y + 1, z), (-34, 0, 0), "spike"), box(f"pf_fr{k}{i}", (1, 3, 3), (0, y + .3, z), (-34, 0, 0), "spike")]
    return out


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 5.2, -7.0, 35), (26, 0, k * 5), [box(f"{s}_upper", (3, 10, 5), (k * .5, -3.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .7, -7.8, 0), (-74, 0, 0), [box(f"{s}_lower", (3, 7, 4), (0, -2.9, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.0, 0), (24, 0, 0), [box(f"{s}_palm", (3, 4, 4), (0, -1.4, 0), (0, 0, 0), "arm"),
        *[c for i, (x, z, a, n) in enumerate(((-1.4, 1.6, -16, 4), (.2, .2, 0, 6), (1.3, -1.4, 12, 5))) for c in (
            box(f"{s}_f{i}", (1, n, 1), (k * x, -2.8 - n / 2, z), (a, 0, -k * x * 6), "arm", .1), box(f"{s}_c{i}", (1, 4, 2), (k * x * 1.25, -4.2 - n, z + .5 - a * .03), (a + 24, 0, 0), "claw", -.05))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 5.0, hip, 0), (-39, 0, 0), [
        *loft(f"{s}_th1", (-1, 6.0), (0, -7.0), (5.8, 7.0, 3.2), (7.4, 7.6, 3.7), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.2, k * .4), **q),
        *loft(f"{s}_th2", (0, -7.0), (0, -20.5), (7.4, 7.2, 3.5), (3.6, 3.8, 2.6), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .5, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -20.5, 0), (69, 0, 0), [box(f"{s}_calf", (4, 13, 7), (k * .3, -3.6, -.8), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 15, 4), (k * .3, -13.4, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -19.8, 0), (-50, 0, 0), [box(f"{s}_meta", (3, 14, 4), (k * .2, -5.8, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (5, 3, 5), (0, -1.5, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 9), ("2", -k * 2.1, 20, 6), ("4", k * 2.1, -20, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -2.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 2, 4), o + d * (L + 1.2) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.6, -1.0, -3.0), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -12, 0), (20, 0, 0), t)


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

    class Neo(A.Maker):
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
            # "feel": noses along something it must not break: lips almost touching, small sweeps from side to side and up and down, soft sniffs. 48 ticks, loop
            fl = lambda t: add(s(-.05 + .01 * S(2 * t), (.07, -.05)), body(3 + 1.0 * S(2 * t), 2 * S(t)), neck(5 + 2 * S(2 * t + .2), 6, 9 * S(t), 12 * S(t + .05), 9 * S(t + .3)), neck(0, 1.4 * S(16 * t)), jaw(2 + 1.5 * max(0, S(16 * t))), arms(14, 18, 6 + 3 * S(2 * t)), tail(2, 6, t + .5))
            self.put("feel", 2.4, fl, 48)
            # "ease": opens wide and slow, shuts the lips round the block (tick 14), rocks it loose four times and draws it straight out (tick 34), lifts it up, still held. 52 ticks; DinoEaseGoal follows these keys
            e = keyed([(0, add(s(-.05, (.07, -.05)), neck(5, 6), body(3), jaw(2), arms(14, 18, 6))), (.13, add(s(-.05, (.04, -.03)), neck(-3, 4), body(0), jaw(34), arms(18, 20, 6), tail(3))), (.215, add(s(-.08, (.16, -.10)), neck(6, 2), body(6), jaw(34), arms(8, 12), tail(-2))),
                       (.27, add(s(-.08, (.16, -.10)), neck(6, 2), body(6), jaw(22), arms(8, 12), tail(-2))), (.35, add(s(-.08, (.16, -.10)), neck(6, 2, 3, 4, 7), body(6, 2), jaw(21), arms(10, 12), tail(0, 4))),
                       (.43, add(s(-.09, (.15, -.11)), neck(5, 2, -3, -4, -7), body(5, -2), jaw(21), arms(10, 12), tail(0, -4))), (.51, add(s(-.09, (.14, -.11)), neck(4, 1, 3, 4, 7), body(4, 2), jaw(21), arms(12, 13), tail(1, 4))),
                       (.59, add(s(-.09, (.12, -.11)), neck(3, 0, -2, -3, -5), body(3, -1), jaw(21), arms(14, 14), tail(2, -3))), (.72, add(s(-.06, (-.02, -.02)), neck(-6, -2), body(-4), jaw(21), arms(18, 18, 8), tail(5))),
                       (.86, add(s(-.02, (.02, -.02)), neck(-12, 2), body(-6), jaw(21), arms(16, 16, 6), tail(5))), (1, add(s(0), neck(-2, 0), jaw(21)))])
            self.put("ease", 2.6, e, 52, False)
    return Neo(sp)


S1 = lambda a: math.sin(2 * math.pi * a)


class Coat(T67.Coat):
    """three animals of the British Isles, where it was found. forest: great crested newt (near-black, warty, white-dotted flanks, orange belly with black blotches; the male with a silver band along the
    tail); desert: sand lizard (male with grass-green flanks, brown back with a broken pale line; female sandy with rows of dark eye-spots); tundra: northern goshawk (slate back, pale finely barred underside,
    dark mask with a white line over it; the female browner)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(18, 18, 20), (29, 30, 32), (42, 43, 44), (58, 58, 56), (120, 74, 34), (212, 116, 34), (232, 144, 52)],
            ("forest", 0): [(34, 30, 25), (50, 45, 37), (66, 60, 48), (84, 76, 60), (138, 100, 54), (198, 146, 70), (214, 170, 96)],
            ("desert", 1): [(56, 40, 28), (84, 62, 40), (110, 84, 54), (92, 118, 50), (112, 150, 62), (196, 204, 138), (222, 224, 176)],
            ("desert", 0): [(70, 54, 40), (98, 78, 56), (126, 102, 74), (150, 124, 92), (174, 148, 114), (208, 190, 156), (226, 212, 184)],
            ("arctic", 1): [(28, 33, 42), (46, 54, 67), (65, 75, 90), (86, 97, 113), (140, 149, 158), (204, 208, 208), (230, 231, 227)],
            ("arctic", 0): [(46, 43, 42), (68, 64, 61), (90, 85, 80), (112, 106, 99), (154, 147, 137), (204, 198, 186), (224, 218, 206)]}
    # rough bone, eye
    HEADC = {("forest", 1): ((64, 64, 62), (214, 164, 62)), ("forest", 0): ((96, 86, 68), (186, 146, 74)), ("desert", 1): ((120, 96, 62), (212, 150, 70)), ("desert", 0): ((142, 116, 84), (190, 142, 84)),
             ("arctic", 1): ((84, 92, 104), (222, 132, 52)), ("arctic", 0): ((108, 100, 92), (206, 164, 74))}

    def marks(self, s, v, x, y, z): return 0

    def beads(self, x, y, z, k=.7): return rnd(int(math.floor(x * k + 50)), int(math.floor(y * k + 50)), int(math.floor(z * k + 200)))

    def overlay(self, col, s, v, x, y, z, tail=False, neck=False):
        m = self.male; n = vnoise(x, y, z, 6, 1)
        if self.v == "forest":
            edge = .30 + .10 * (n - .5) - (.08 if tail else 0)
            if v < edge: return mix(self.ramp[0], self.ramp[1], .5) if vnoise(x, y, z, 3.4, 5) > .60 else mix(col, self.ramp[6 if v < edge - .14 else 5], .92 if m else .75)
            if v < edge + .05: return self.ramp[0]
            if tail and m and .44 < v < .62: return mix(col, (176, 186, 192), .72 * min(1, max(0, (-14 - s if s < 0 else 0)) / 20))         # the silver band of the male
            if v < .66 and self.beads(x, y, z, .9) > .86 - .18 * (.66 - v): return mix(col, (222, 222, 214), .7 if m else .4)
            return mix(col, self.ramp[0], .8) if vnoise(x, y, z, 4.2, 11) > .68 else col
        if self.v == "desert":
            if v < .26: return mix(col, self.ramp[6], .8)
            if v > .93: return mix(col, self.ramp[6], .75) if (s + 2 * n) % 7 < 4.6 else mix(col, self.ramp[0], .7)                        # broken pale line down the back
            back = v > .70 + .05 * (n - .5)
            if back or not m:
                r = (s + (3.5 if back else 0)) % 9 - 4.5; c = .82 if back else .52; d = math.hypot(r, (v - c) * (24 if not neck else 16))      # eye-spots: dark ring, pale middle
                if d < 1.2: return mix(col, self.ramp[6], .8)
                if d < 3.1 + (n - .5): return mix(col, self.ramp[0], .82)
                return mix(col, self.ramp[2], .5) if back else col
            return mix(col, self.ramp[0], .65) if self.beads(x, y, z, .55) > .84 else mix(col, self.ramp[4], .5)
        edge = .47 + .05 * (n - .5) - (.05 if tail else 0)
        if v < edge:
            c = mix(col, self.ramp[6], .9)
            return mix(c, self.ramp[2], .62 if m else .5) if (y * 1.0 + 1.1 * n if not neck else s + 1.2 * n) % 3.0 < 1.0 else c                                       # fine bars
        if tail: return mix(col, self.ramp[0], .6) if s % 16 < 5.5 else col
        return mix(col, self.ramp[1], .5) if v > .8 else mix(col, self.ramp[1 if self.beads(x, y, z) < .3 else 3], .3)

    def face(self, col, part, x, y, z, v):
        """the coat on the head"""
        m = self.male; k = self.beads(x + 9, y + 40, z, .6)
        if self.v == "forest":
            if part == "jaw": return mix(self.ramp[0], self.ramp[1], .5) if vnoise(x, y, z, 3.6, 5) > .56 else mix(col, self.ramp[5], .9 if m else .7)
            if y < 0 and self.beads(x, y, z, .8) > .82: return mix(col, (222, 222, 214), .6 if m else .35)
            return mix(col, self.ramp[1], .5) if z > 2 or m else col
        if self.v == "desert":
            if part == "jaw": return mix(col, self.ramp[6 if y < -8.6 else (4 if m else 5)], .75)
            if y < -1.2 - .1 * z + (2 if z < 6 else 0): return mix(col, self.ramp[4 if m else 5], .75)
            return mix(col, self.ramp[0], .7) if k > .80 else mix(col, self.ramp[2], .5)
        if part == "jaw": return mix(self.ramp[6], self.ramp[3], .5 if k > .72 else 0)
        if y > 6.2 - .25 * max(0, z - 14): return mix(col, self.ramp[0], .7)                         # dark crown
        if z < 13 and y > 7.2 - .3 * abs(z - 7): return mix(col, self.ramp[6], .88 if m else .6)      # the pale line over the eye
        if z < 14 and y > -.5: return mix(col, self.ramp[0], .8 if m else .5)                         # mask
        return mix(col, self.ramp[6], .8) if y < -.5 - .12 * max(0, z - 12) else mix(col, self.ramp[1], .5)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        if c.role == "spike": return mul(mix(self.ramp[0], self.ridge, .5 if self.male else .25), .85 if j == rh - 1 else 1.05)
        col = super().texel(bone, c, face, i, j, rw, rh)
        if c.role in ("torso", "neck", "tail"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s, v = self.spine(bone, y, z); return self.overlay(col, s, max(0, min(1, v)), x, y, z, c.role == "tail", c.role == "neck")
        if c.role in ("thigh", "shin", "arm", "foot"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1
            if nr[0] * side < -.5: return col
            if c.role == "thigh": return self.overlay(col, z, max(.34, min(1, (y - 12) / 46)), x, y, z)
            if self.v == "forest" and self.beads(x, y, z, .9) > .86: return mix(col, (222, 222, 214), .55 if self.male else .3)
            if self.v == "arctic" and c.role != "foot" and (y + vnoise(x, y, z, 4, 3)) % 4 < 1.4: return mix(col, self.ramp[1], .5)
        return col
