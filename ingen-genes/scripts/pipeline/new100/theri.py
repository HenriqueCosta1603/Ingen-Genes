"""InGen Genes, 100 new dinosaurs, no. 1 - Therizinosaurus cheloniformis (Nemegt Formation, Mongolia, about 70 million years ago).
Identity: three straight claws like swords on each hand, hanging in front of a huge pot belly.
Small details: small beaked head on a long neck, very wide hips, FOUR toes on the ground (other theropods stand on three), short tail, shaggy coat.
Against the Gallimimus: heavy and slow, belly, claws, short legs; against the Oviraptor: giant, no crest, long neck.
Measured (fossil): claw bone over 50 cm, arm about 2.4 m, humerus 76 cm. Estimated: 9-10 m long, 4-5 m tall, 5 t or more, neck about 2.2 m.
Inferred from relatives: head (Erlikosaurus), feathers (Beipiaosaurus), beak, tail fan. Hypothesis: colours, the male's crest and throat.
The claws break easily under load (2023 study), so here they are for showing, pulling branches and a last-resort swipe."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE, LIGHT = "therizinosaurus", 38.0, .95, True
SHUT = (0, 0, 0); SHUTX = .95; CUTOUT = ("fringe", "fan", "crest")          # feathers with a ragged edge: transparent texels
LABEL = dict(eat="puxa um galho e come")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 2, 5), ("minecraft:feather", 2, 6)],
    parts=dict(claw=8, forelimb=6, hindlimb=3, spine=2, ribcage=1, pelvis=2, skin_feather=1, egg=2),          # what was really found: claws, arms, parts of a leg
    java=["size(9.5, 4.8, 2.2, 0.95, 0.5)", "body(5000, 4.2, 12)", "egg(EggSize.MEDIUM, 12000, 0x4E3424, 0x2C7090)",
          "life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 35, 20, Defense.STAND)", "strike(8, 26)", "famousFor(SourceType.BONE)", "browses()", "warns()"],
    pt=("Terizinossauro", "Cretáceo Sup. · Herbívoro", "As maiores garras que já existiram: só o osso passava de 50 cm. Comia plantas. Abre os braços para assustar e só depois bate.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Therizinosaurus", "Late Cretaceous · Herbivore", "The longest claws ever: the bone alone was over 50 cm. It ate plants. Opens its arms to scare you before it strikes.\n\nDNA: Desert. Fossil bones are 3x more likely to be his."))
CYCLE = dict(walk=(1.9, .70, .70, .12, .03, .022, 0, 5, 24), run=(.95, .95, .56, .17, .05, .028, 3, 4, 30), stalk=(2.4, .62, .76, .10, .06, .006, 2, 3, 18),
             t=1.55, tail=(1, .8, .6, .5), wave=4, strike="clamp")
A1, A2, A3 = 34, -88, 42
ST = dict(t5=(-54, 31.5, 1.4, 1.6, 1.4), t4=(-44, 32.6, 2.8, 3.2, 2.6), t3=(-33, 34.2, 4.6, 5.4, 4.2), t2=(-21, 36, 6.8, 8.2, 6.4), t1=(-8, 37.6, 8.6, 11.6, 9.6),
          h1=(3, 39, 9.8, 15, 12), b1=(15.5, 43.5, 10.2, 19.5, 14), b2=(26, 50.5, 8.6, 11.5, 9.4))
NK = dict(n0=(23, 50.5, 7.4, 11, 7), n1=(34.5, 56, 5.2, 5.8, 4.8), n2=(41.5, 63, 4.0, 4.3, 3.8), n3=(45.6, 71, 3.3, 3.5, 3.1), n4=(48, 78, 2.9, 3.1, 2.7))
PIV = dict(body=(0, 38), tail_1=(-8, 38), tail_2=(-21, 36.6), tail_3=(-33, 34.8), tail_4=(-44, 33), neck_1=(25, 51.5), neck_2=(34.5, 56.2), neck_3=(41.5, 63), neck_4=(45.6, 71), head=(47.6, 77.4))


def build(hip=HIP):
    m = D.Model(SP, 5.0, shadow=1.7); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=1.0, wb=.8, side=False), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    R = dict(wt=.70, wb=.74, side=True, hs=.60)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1), **R), *seg("body", "belly", "h1", "b1", "torso", o=(1, 1), **R), *seg("body", "chest", "b1", "b2", "torso", o=(1, 0), **R),
        box("mantle1", (15, 2, 15), (0, 18.9, 18.5), (-26, 0, 0), "plume"), box("mantle2", (18, 2, 15), (0, 13.7, 7), (-18, 0, 0), "plume"), box("mantle3", (17, 2, 14), (0, 9.9, -4.5), (-9, 0, 0), "plume"),
        *pair("shag1", (1, 14, 14), (14.6, -3.5, 12.5), (-14, 0, 6), "fringe"), *pair("shag2", (1, 14, 13), (13.0, -6.5, 1), (-14, 0, 6), "fringe"), *pair("shag0", (1, 14, 12), (12.6, -1.5, 24.2), (6, -17, 5), "fringe"), box("bib1", (15, 11, 2), (0, 5.8, 33.2), (12, 0, 0), "fringe"), box("bib2", (19, 11, 2), (0, .2, 32.2), (27, 0, 0), "fringe"), box("bib3", (17, 11, 2), (0, -6.4, 28.2), (36, 0, 0), "fringe")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("ruff1", (13, 9, 9), (0, 1.2, 4), (-34, 0, 0), "plume"), box("bib0", (13, 11, 2), (0, -4.6, 9.4), (-4, 0, 0), "fringe")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, 1)), box("ruff2", (10, 8, 7), (0, 1.8, 1.4), (-48, 0, 0), "plume")])
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, 1)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1.2, 0), ob=2))
    bone("head", "neck_4", [
        box("skull", (6, 6, 7), (0, 2.6, 2.4), (0, 0, 0), "skull"), box("occiput", (5, 6, 3), (0, 1.8, -1.6), (-24, 0, 0), "skull"),
        *pair("brow", (1, 1, 5), (2.8, 5.0, 3.0), (0, 0, 0), "brow"), box("snout", (5, 4, 5), (0, 1.9, 7.6), (9, 0, 0), "snout"),
        box("beak", (4, 3, 4), (0, 1.2, 11.2), (13, 0, 0), "beak"), box("beaktip", (3, 2, 1), (0, -.3, 12.9), (13, 0, 0), "beak"),
        box("cheek", (5, 2, 6), (0, -1.0, 2.0), (0, 0, 0), "cheek"),
        box("pf_crest", (1, 5, 7), (0, 5.6, -2.6), (-38, 0, 0), "crest"), box("pm_crest1", (1, 9, 9), (0, 7.4, -3.4), (-30, 0, 0), "crest"), *pair("pm_crest", (1, 7, 7), (1.3, 6.4, -3.4), (-40, 9, 0), "crest")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.15 * k, 3.1, 3.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -.4, 1.4), (0, 0, 0), [box("jaw", (4, 2, 8), (0, -.6, 5), (0, 0, 0), "jaw"), box("jawfront", (3, 1, 3), (0, -.3, 10.0), (-4, 0, 0), "beak"), box("tongue", (2, 1, 7), (0, .5, 5.6), (0, 0, 0), "tongue")])
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2), **R), box("plume1", (12, 2, 13), (0, 7.0, -6.5), (5, 0, 0), "plume"), *pair("tshag1", (1, 10, 12), (7.6, -6, -7), (4, 13, 5), "fringe")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), box("plume2", (9, 2, 12), (0, 5.0, -6.5), (7, 0, 0), "plume")])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("fan0", (5, 1, 15), (0, 1.4, -12), (-6, 0, 0), "fan"), *pair("fan1", (5, 1, 14), (3.0, .9, -10.5), (-6, 15, 0), "fan"), *pair("fan2", (4, 1, 11), (4.8, .4, -7.4), (-6, 32, 0), "fan")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 10.6, 9.0, 23.5), (A1, 0, k * -7), [box(f"{s}_shoulder", (6, 8, 9), (0, -1, 0), (0, 0, 0), "arm"), box(f"{s}_upper", (5, 10, 6), (0, -7.5, 0), (0, 0, 0), "arm"),
            box(f"{s}_sleeve", (1, 11, 11), (k * 2.6, -7.6, -3), (-34, 0, 0), "fringe")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -12.6, 0), (A2, 0, k * 4), [box(f"{s}_lower", (4, 11, 5), (0, -4.6, 0), (0, 0, 0), "arm"), box(f"{s}_cuff", (5, 5, 6), (0, -2.6, -.4), (0, 0, 0), "plume"),
            box(f"{s}_sleeve2", (1, 9, 10), (k * 2.1, -3.0, -3.4), (54, 0, 0), "fringe")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -10.4, 0), (A3, 0, k * 3), [box(f"{s}_palm", (4, 5, 4), (0, -2.0, 0), (0, 0, 0), "hand"),
            *[c for i, (z, a, L) in enumerate(((2.4, -15, 13), (0, -3, 15), (-2.2, 9, 12))) for c in claw3(s, k, i, z, a, L)]])
        leg(m, s, k, hip)
    return m


def claw3(s, k, i, z, a, L):
    """finger, long flat blade, tip that bends back a little (only the tip of the real one curves)"""
    d = lambda t: np.array([k * .1 * i, -3.4 - t * math.cos(math.radians(a)), z - t * math.sin(math.radians(a))])
    return [box(f"{s}_finger{i}", (2, 4, 2), d(1.6), (a, 0, 0), "hand"), box(f"{s}_c{i}", (1, L, 2), d(3.0 + L / 2), (a, 0, 0), "claw", .05), box(f"{s}_t{i}", (1, 4, 1), d(3.0 + L + .9) + (0, 0, -.25), (a + 9, 0, 0), "clawtip")]


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 8.4, hip, 0), (-34, 0, 0), [
        box(f"{s}_th1", (9, 14, 16), (k * .8, -2.6, -.6), (5, 0, 0), "thigh"), box(f"{s}_th2", (8, 10, 12), (k * .5, -11.4, 0), (0, 0, 0), "thigh"), box(f"{s}_breech", (1, 13, 13), (k * 5.4, -7.6, -2.6), (34, 0, k * 4), "fringe")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -16, 0), (56, 0, 0), [
        box(f"{s}_calf", (7, 11, 9), (k * .2, -3.6, -.6), (3, 0, 0), "thigh"), box(f"{s}_shank", (5, 9, 6), (0, -11.4, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -15.4, 0), (-36, 0, 0), [box(f"{s}_meta", (6, 9, 5), (0, -3.6, 0), (0, 0, 0), "foot", .05)])
    t = [box(f"{s}_pad", (7, 3, 7), (0, -.6, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", .7, 0, 7), ("4", 2.7, -20, 6), ("2", -1.3, 14, 6), ("1", -2.9, 38, 5)):          # x, yaw for the left foot; toe 1 is the inner one
        x, ya = x * k, yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 2.4])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.1, 0), (0, ya, 0), "foot", {"3": 0, "4": .04, "2": .06, "1": .09}[n]), box(f"{s}_claw{n}", (1, 1, 4), o + d * (L + 1.2) + (0, -1.5, 0), (4, ya, 0), "claw", .1)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -8.4, 0), (14, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """own moves on top of the shared two-legged ones: what this animal does with its claws"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Theri(GL.Light):
        def attack(self):                                                               # last resort: one wide sweep with each hand, the first lands on tick 8
            s, n, arms = self.stand, self.neck, self.arms
            k = [(0, s(0)), (.18, add(s(-.03, (-.05, .06)), body(-13, -9), n(-6, 10, 8, 8), jaw(18), arms(74, 58, 52, -52, .45, 1), self.tail(6))),
                 (.35, add(s(-.09, (.10, -.10)), body(9, 12), n(4, 0, -6, -8), jaw(22), arms(66, -16, 58, -6, .5, 1), self.tail(-4))),
                 (.47, add(s(-.07, (.06, -.06)), body(-4, 9), n(-4, 8, -8, -8), jaw(20), arms(74, 58, 52, -52, 1, .3), self.tail(3))),
                 (.62, add(s(-.09, (-.08, .10)), body(9, -12), n(4, 0, 6, 8), jaw(20), arms(66, -16, 58, -6, 1, .4), self.tail(-4))), (1, s(0))]
            f = keyed(k); self.put("attack", 1.15, lambda t: add(f(t), self.tail(0, 6, t)), 32, False); self.hit = .35 * 1.15

        def calm(self):
            super().calm(); s, n, arms, w = self.stand, self.neck, self.arms, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            look = keyed([(0, n()), (.05, n()), (.10, n(-4, 2, 18, 18)), (.22, n(-4, 2, 20, 20)), (.30, n(-10, -6, -6, -8)), (.40, n(-10, -6, -8, -10)), (.47, n(20, 24, 20, 14)), (.68, n(20, 24, 20, 14)),
                          (.76, n(-3, 0)), (.82, n(-3, 0, -20, -18)), (.94, n(-3, 0, -20, -18)), (1, n())])
            comb = keyed([(0, arms()), (.42, arms()), (.49, arms(30, 4, -52, 66, 1, 0)), (.66, arms(30, 4, -52, 66, 1, 0)), (.73, arms()), (1, arms())])
            self.put("idle", 13.0, lambda t: add(s(-.02 + .010 * S(2 * t)), body(0, 1.2 * S(t), 2.2 * S(t)), breathe(4 * t), look(t), comb(t), jaw(5 * max(0, S(20 * t)) if .82 < t < .9 else 0), self.tail(0, w * 1.4, t),
                                                     arms(7 * S(14 * t) * wave(t, .49, .66), 0, 16 * S(14 * t) * wave(t, .49, .66), 0, 1, 0), arms(2 * S(2 * t), 1.5 * S(t), 3 * S(2 * t))), 130)       # combs the breast feathers with the claws
            c = keyed([(0, add(body(-11), n(-8, 2), arms(112, 12, 58, -26), self.tail(5))), (.10, add(body(-13), n(-10, 0), arms(122, 6, 62, -8), self.tail(6))), (.22, add(body(-4), n(6, 16), arms(84, -4, 14, 14), jaw(20), self.tail(2))),
                       (.28, add(body(-3), n(9, 18), arms(78, -4, 10, 14), jaw(2), self.tail(2))), (.36, add(body(-6), n(-8, 6, 0, 10, 8), arms(54, 0, 28, -14), jaw(2), self.tail(3))),
                       (.46, add(body(-5), n(-6, 4), arms(26, 4, 12, -10), self.tail(2))), (.84, add(body(-5), n(-6, 4), arms(26, 4, 12, -10), self.tail(2))), (1, add(body(-11), n(-8, 2), arms(112, 12, 58, -26), self.tail(5)))])
            self.put("eat", 4.6, lambda t: add(s(-.03, (.05, -.05)), c(t), jaw(8 * max(0, S(14 * t)) * wave(t, .42, .88)), n(0, 0, 2 * S(7 * t) * wave(t, .42, .88)), self.tail(0, w, t)), 60)                  # hooks a branch, draws it to the beak, strips it, chews
            up = lambda t: add(body(-17 + 1.5 * S(2 * t), 5 * S(t), 4 * S(t)), n(4, 14 + 4 * S(2 * t), 0, 6 * S(t)), jaw(24 + 5 * S(3 * t)), arms(44 + 5 * S(2 * t), 70 + 6 * S(2 * t + .2), 54, -58 + 12 * S(4 * t)), self.tail(9, 8, t))
            self.put("display", 2.8, lambda t: add(s(.02 * S(2 * t), (.07 + .02 * S(t), -.07)), up(t)), 36)                                       # rears up, arms wide open, claws spread: looks twice as big
            k = keyed([(0, s(0)), (.16, add(s(-.04), body(4), n(16, -2), arms(-6))), (.34, add(s(0), body(-10), n(-16, -8), jaw(26), arms(20, 24, 14, -14), self.tail(5))),
                       (.74, add(s(0), body(-9), n(-13, -8), jaw(22), arms(20, 26, 14, -14), self.tail(5))), (1, s(0))])
            self.put("call", 2.9, lambda t: add(k(t), jaw(3 * S(12 * t) * wave(t, .32, .76)), n(1.2 * S(12 * t) * wave(t, .32, .76)), self.tail(0, 5, t)), 48, False)
            k = keyed([(0, s(0)), (.22, add(s(-.02, (-.06, .06)), body(-14), n(-4, 10), arms(66, 30, 40, -50), jaw(12))), (.42, add(s(-.08, (.12, -.10)), body(6), n(0, 6), arms(80, 6, 70, -64), jaw(20))),
                       (.58, add(s(-.08, (.12, -.10)), body(4, 4), n(0, 6), arms(76, 8, 64, -58), jaw(16))), (1, s(0))])
            self.put("headbutt", 1.5, k, 26, False)                                       # contest: pushes with open hands
            self.belly_rest()

        def belly_rest(self):
            for nm in ("rest", "sleep"):                                                   # the wide pubis was made for sitting: belly down, forearms along the flanks, claws flat on the ground
                B = self.A[nm]["bones"]
                for q in "lr":
                    for b, r in (("arm", -30), ("forearm", 4), ("hand", -46)):
                        for v in B[f"{q}_{b}"]["rotation"].values(): v[:] = [r, 0, 0]
    return Theri(sp)


def post(mk):
    m = mk.m
    for nm in ("rest", "sleep"):
        a = mk.A[nm]; B = a["bones"]
        rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["body"].cubes if c.role != "fringe" for p in BA.corners(m, "body", c, rot, pos).values())
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .1, 2)
        for q in "lr": B[q + "_arm"]["position"] = {"0": [0, 0, 0]}
        for _ in range(40):
            rot, pos = BA.pose_from_anim(a, 0.0); low = {b: min(float(-p[1]) for c in m.parts[b].cubes if c.role != "fringe" for p in BA.corners(m, b, c, rot, pos).values()) for b in ("l_arm", "l_forearm", "l_hand")}
            if min(low.values()) > .1: break
            for q in "lr": B[q + "_arm"]["position"]["0"][1] = round(B[q + "_arm"]["position"]["0"][1] + .25, 2)
        print(nm, low, B["l_arm"]["position"]["0"])
    fold(mk)


class Coat(R67.Coat):
    JAWY = .4
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    TONE = [(0, 5.6), (.12, 5.0), (.24, 4.2), (.38, 3.5), (.58, 2.9), (.76, 2.2), (.9, 1.5), (1, 1.1)]
    RAMP = {("forest", 1): [(34, 25, 22), (54, 37, 29), (78, 52, 36), (104, 70, 45), (138, 98, 64), (186, 150, 108), (214, 188, 148)],
            ("forest", 0): [(54, 46, 34), (72, 62, 45), (91, 79, 57), (110, 97, 71), (133, 119, 89), (164, 150, 117), (188, 175, 143)],
            ("desert", 1): [(82, 48, 32), (134, 86, 50), (168, 116, 68), (194, 145, 90), (213, 172, 119), (232, 205, 160), (243, 226, 191)],
            ("desert", 0): [(116, 92, 66), (142, 116, 84), (162, 135, 100), (179, 153, 117), (197, 173, 138), (217, 197, 164), (231, 215, 186)],
            ("arctic", 1): [(36, 38, 46), (58, 61, 71), (92, 96, 106), (136, 140, 147), (176, 179, 183), (212, 214, 216), (237, 238, 239)],
            ("arctic", 0): [(92, 88, 85), (114, 110, 106), (134, 130, 125), (154, 150, 144), (176, 172, 166), (202, 198, 192), (222, 219, 214)]}
    # crest, eye; feather, feather tip, leg
    X = {("forest", 1): ((214, 92, 34), (246, 176, 50), (46, 33, 28), (224, 200, 158), (92, 82, 78)), ("forest", 0): ((120, 96, 68), (186, 134, 60), (80, 69, 51), (160, 145, 112), (96, 86, 72)),
        ("desert", 1): ((74, 42, 30), (250, 206, 74), (96, 58, 38), (244, 228, 192), (140, 104, 78)), ("desert", 0): ((156, 126, 92), (190, 142, 74), (136, 110, 80), (214, 194, 160), (146, 122, 98)),
        ("arctic", 1): ((236, 238, 240), (238, 178, 56), (42, 45, 55), (240, 241, 243), (84, 86, 96)), ("arctic", 0): ((148, 143, 137), (180, 142, 88), (112, 108, 104), (208, 204, 198), (112, 108, 106))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    SKIN = {("forest", 1): ((44, 112, 140), (206, 74, 48)), ("forest", 0): ((104, 112, 108), (158, 118, 84)), ("desert", 1): ((176, 70, 44), (232, 150, 66)), ("desert", 0): ((178, 132, 96), (206, 166, 116)),
            ("arctic", 1): ((74, 84, 104), (232, 176, 62)), ("arctic", 0): ((122, 126, 134), (186, 164, 118))}                    # bare skin of face and upper neck, throat
    BEAK = {("forest", 1): (66, 58, 54), ("forest", 0): (92, 80, 66), ("desert", 1): (88, 66, 54), ("desert", 0): (128, 108, 86), ("arctic", 1): (54, 56, 64), ("arctic", 0): (108, 104, 102)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 7, 1); m = self.male
        if self.v == "desert": return (1.9 if v > .38 and (q + 4 * (n - .5) + (1 - v) * 7) % 11 < 4 else 0) if m else (1.6 if v > .42 and (q + 4 * (n - .5) + (1 - v) * 7) % 9 < 2.6 else 0)
        if self.v == "arctic": return (1.9 if v > .60 + .22 * (n - .5) else -.7 if v > .5 else 0) if m else (1.6 if v > .45 and vnoise(x, y, z, 6, 5) > .58 else -.5 if v < .6 else 0)
        return (-1.7 if .3 < v < .8 and q % 5 == 0 and vnoise(q, y, x, 5, 3) > .42 else 0) if m else (1.6 if v > .4 and vnoise(x, y, z, 5, 5) > .6 else -1.2 if vnoise(x, y, z, 4, 8) > .68 else 0)      # pale shaft streaks

    def strand(self, k, c): return rnd(sum(map(ord, c.key[2:] if c.key[1] == "_" else c.key[:-2])), k // 2, 7)

    def fringe(self, c, face, nx, ny, nz, y):
        """hanging feathers: strands two pixels wide, uneven lower edge cut out of the texture, pale tips"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; k = math.floor((nx if c.w > c.d else nz) * max(c.w, c.d)); r = self.strand(k, c)
        if face == "bottom": return None
        L = c.h - round(r * 4.4) - (k % 2) * (1 if r > .3 else 0); d = math.floor(ny * c.h)
        if d >= L: return None
        t = 2.2 + (y < 30) * .5 + (1.5 if c.w > c.d else .5 if c.key.startswith("shag0") else 0) + (r - .5) * 1.3 - (1.0 if k % 2 else 0); col = self.ramp[max(0, min(5, round(t + 1.2 * d / c.h)))]
        if d >= L - 2: col = mix(col, B, .62 if self.male else .4)
        elif self.v == "desert" and self.male and d in (4, 5): col = mix(col, W, .7)
        return col

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; K_ = (self.v, int(self.male))
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); ny = 1 - ny; side = 1 if x > 0 else -1; T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        W, B, LEG = self.EXTRA[K_]; skin, throat = self.SKIN[K_]
        if r == "fringe": return self.fringe(c, face, nx, ny, nz, y)
        if r in ("claw", "clawtip") and "_c" == c.key[1:3] and c.key[3:].isdigit() or r == "clawtip":           # dark root, horn colour, pale edge
            f = ny * (.8 if r == "claw" else .2) + (.8 if r == "clawtip" else 0); col = interp([(0, 0), (.18, .3), (.5, .72), (1, 1)], f)
            col = mix((70, 58, 48), (226, 214, 186), col); return mul(col, (.80 if face == "back" or (face in ("east", "west") and nz < .5) else 1.06))
        if r == "hand": return mul(LEG, (1.14 if j % 2 else .92))
        if r == "fan":
            d = math.floor((1 - nz) * c.d); k = math.floor(nx * c.w); s = rnd(sum(map(ord, c.key)), k // 2, 3); L = c.d - round(s * 3)
            if d >= L or face == "back": return None
            col = B if d >= L - 2 else W if d % 6 < 3 or not self.male else mix(W, self.ramp[4], .6)
            return mul(col, .86 if k % 2 else 1.02)
        if r == "crest":                                                                                   # a comb of single feathers, longest in the middle
            k = math.floor(nz * c.d); d = math.floor((1 - ny) * c.h); L = c.h - (0, 2, 0, 1, 0, 2, 1, 3, 1, 4)[k]
            if d >= L or face == "top" and k in (1, 5): return None
            return mix(self.ridge, B if K_ != ("arctic", 1) else W, .7) if d >= L - 2 else mul(mix(self.ridge, self.ramp[0], .6 if d < 3 else 0), .8 if k % 2 else 1.06)
        if r == "beak":
            b = self.BEAK[K_]
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            if c.key == "beak" and face in ("east", "west") and j == 0 and (rw - 1 - i if side < 0 else i) == 1: return mul(b, .4)
            return mul(b, 1.2 if face == "top" else .84 if j == rh - 1 else 1.0)
        if r == "arm": return T(2.2 - self.marks(z, .7, x, y, z) * .4 + (1.2 if nr[0] * side < -.4 else 0) - (.7 if j % 4 == 3 else 0) + (.7 if j == rh - 1 else 0))
        if r == "thigh":
            out = nr[0] * side; v = max(.40, min(1, (y - 12) / 36)); return T(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if y > 20 and out > -.5 else 0) + (1 if out < -.5 else 0) + (.9 if j == rh - 1 else 0))
        if r in ("neck", "plume") and bone in ("neck_2", "neck_3", "neck_4"):
            s, v = self.spine(bone, y, z); edge = 66 + 5 * (rnd(i // 2, sum(map(ord, c.key)), 5) - .5)
            if y > edge and r == "neck":                                                                     # bare skin with rows of folds, coloured throat
                f = (.88 if math.floor(y) % 4 == 0 else 1.0) * (1.05 if rnd(i // 2, j // 2, 11) > .6 else 1); return mul(mix(throat, skin, max(0, min(1, (v - .22) * 5))), f * (.82 if v > .86 else 1))
        if r == "plume":
            t = 1.7 - self.marks(z if bone == "body" else 30, .8, x, y, z) * .7; e = nz < 1.5 / c.d if face == "top" else j == rh - 1
            return mix(T(1.6), B, .5 if self.male else .3) if e and (i // 2) % 2 else T(t - (.9 if (j if face == "top" else i) % 4 == 3 else 0) + (.7 if face in ("east", "west") and j == rh - 1 else 0))
        if r in ("torso", "tail", "neck") and face != "bottom":                                              # belly down in strands too, never one flat colour
            s, v = self.spine(bone, y, z)
            if v < .36: return T(interp(self.TONE, max(0, v)) + (rnd(math.floor(z) // 2 if face in ("east", "west") else i // 2, j // 5, 5) - .62) * 2.2, .5)
        if r in ("shin", "foot"): return mul(LEG, (1.16 if j % 2 else .92) * (.85 if face == "bottom" else 1) * (.9 if rnd(i // 2, j // 2, 3) < .3 else 1))
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; K_ = (self.v, int(self.male)); skin, throat = self.SKIN[K_]
        sk = lambda f=1.0: mul(skin, f * (.9 if rnd(i // 2, j // 2, sum(map(ord, key))) < .3 else 1.03))
        if role == "jaw": return MOUTH if face == "top" else mix(throat, self.ramp[5], .25) if j == rh - 1 or face == "bottom" else sk(.92)
        if role == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 else mul(throat, 1.0)
        if role in ("lid", "brow"): return mul(self.ramp[1], .95 if j else 1.1)
        if role == "snout":
            if face == "bottom": return MOUTH
            if sf and j == 1 and a == 0: return mul(skin, .42)                                                # nostril
            return mix(sk(), self.BEAK[K_], .4) if a < 2 and sf else sk(1.12 if face == "top" else 1.18 if j == rh - 1 else 1.0)
        if key == "skull" and sf:
            E = {(2, 1): (250, 246, 236), (1, 2): self.eye, (2, 2): (16, 11, 10), (3, 2): mul(self.eye, 1.05), (1, 3): mul(self.eye, .78), (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .76), (1, 1): self.eye, (3, 1): self.eye}
            if (a, j) in E: return E[(a, j)]
            return mul(self.ramp[1], 1) if j == 0 or a == rw - 1 else sk(1.16 if j >= 4 else .86)
        if key == "skull" and face == "front": return sk(.9)
        return T(1.6 if face == "top" else 2.0, .4)
