"""InGen Genes, new dinosaur no. 63 - Monolophosaurus jiangi. Few sharp blocks. Head after a photograph of the skull (monolo_head.py).
Measured on Scott Hartman's skeletal drawing (2003, with a 1 m scale), only to take measurements: about 5.3 m along the back, hips 1.4 m high, skull 0.65 m. 1 model pixel = 3.06 cm (the drawing at 5.2 m).
Identity: one thick hollow crest along the whole snout, flat on top; a long low head, a deep neck, a slim body with a low straight back, a tail that starts a little downwards.
Fact: Shishugou Formation, Junggar Basin, Xinjiang, China, about 163 to 160 million years ago; one skeleton (IVPP 84019) with skull, neck, back, hips and the first bones of the tail; shoulders, arms, legs and
the rest of the tail are unknown and follow other tetanurans (Zhao & Currie 1993; Brusatte et al. 2010; Zhao et al. 2010). 5 to 5.5 m, 475 kg (Paul 2010).
Same rocks: pits of mud up to 2 m deep, most likely footprints of giant sauropods in a marsh of volcanic ash; small dinosaurs up to 3 m long sank into them and lie there one above the other (Eberth et al. 2010).
Hypothesis: that it came to such pits to pull out what was stuck; no Monolophosaurus was found in one. Guess: the colours (chukar, tragopan, emperor goose)."""
from kit67 import *
from skin import *
import trex as T67
import monolo_head as CH
SP, HIP, SCALE = "monolophosaurus", 43.9, .49
SHUT = (0, 0, 0); SHUTX = 1.0; PITCH = 8
SHOW = ("walk", "wrest", "display"); LABEL = dict(wrest="puxa a presa atolada na lama", attack="mordida", display="mostra a crista", watch="vigia o atoleiro", run="corre")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 1, 4), ("minecraft:leather", 1, 3)], guide="desert",
    parts=dict(skull=6, jaw=5, tooth=7, claw=3, spine=6, ribcage=4, pelvis=5, tail=3, hindlimb=3, forelimb=2, egg=2),
    java=["size(5.2, 1.6, 1.05, 0.95, 0.65)", "body(475, 8.6, 14)", "egg(EggSize.MEDIUM, 9000, 0x9A7A5E, 0xE4D2B4)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 40, 30, Defense.FIGHT)", "strike(6, 20)", "famousFor(SourceType.BONE)", "mires()", "noses(4.6)"],
    pt=("Monolofossauro", "Jurássico Médio · Carnívoro", "Uma crista oca no focinho. Vigia pegadas de gigantes na lama e puxa quem atolou nelas.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Monolophosaurus", "Middle Jurassic · Carnivore", "A hollow crest on its snout. Waits at mud pits left by giants and hauls out what got stuck.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.96, .80, .66, .14, .05, .024, 0, 4, 30), run=(.44, .94, .42, .26, .09, .036, 5, 2.5, 42), stalk=(1.5, .78, .74, .13, .16, .006, 4, 2, 22),
             t=1.3, tail=(.7, .8, .85, .85), wave=4.5, strike="clamp")
# z, y, up, down, half width; the hip joint is at 40
ST = dict(t6=(-104, 36.6, .5, .5, .5), t5=(-86, 37.0, 1.1, 1.1, .95), t4=(-65, 37.4, 1.9, 2.1, 1.7), t3=(-45, 37.4, 2.6, 3.2, 2.4), t2=(-26, 37.4, 3.2, 4.8, 3.4), t1=(-10, 39.4, 6.0, 9.2, 4.9),
          h1=(2, 40.2, 6.5, 15.4, 5.5), b1=(14, 40.4, 7.0, 15.4, 6.2), b2=(23, 40.6, 6.8, 14.6, 5.9), b3=(31, 40.8, 5.4, 11.4, 4.8))
NK = dict(n0=(27, 40.6, 5.6, 11.8, 5.2), n1=(38.0, 45.4, 5.2, 8.2, 4.4), n2=(46.4, 50.4, 4.4, 5.8, 3.8))
PIV = dict(body=(0, 40), tail_1=(-9, 39.4), tail_2=(-26, 37.2), tail_3=(-45, 37.2), tail_4=(-65, 37.3), neck_1=(29, 41.6), neck_2=(38.8, 46.2), head=(47.6, 51.2))


def build(hip=HIP):
    m = D.Model(SP, 2.2, shadow=.95); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 11, 6), (5.2, -3.4, 25.4), (-34, 6, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=4)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2))])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """unknown: after other tetanurans of its size, three fingers, the thumb claw the largest"""
    m.add(f"{s}_arm", "body", (k * 4.7, -7.4, 28.6), (32, 0, k * 5), [box(f"{s}_upper", (3, 10, 4), (k * .4, -3.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .5, -8.0, 0), (-72, 0, 0), [box(f"{s}_lower", (3, 7, 3), (0, -2.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -5.4, 0), (28, 0, 0), [box(f"{s}_palm", (2, 3, 4), (0, -1.0, 0), (0, 0, 0), "arm"),
        box(f"{s}_f0", (1, 3, 1), (-k * .4, -2.9, 1.9), (-24, 0, k * 12), "arm", .1), box(f"{s}_c0", (1, 3, 1), (-k * .9, -5.0, 2.6), (4, 0, k * 20), "claw", .1),
        *[c for i, (z, a, n) in enumerate(((.2, 4, 4), (-1.5, 16, 3))) for c in (
            box(f"{s}_f{i + 1}", (1, n, 1), (k * .4, -2.3 - n / 2, z), (a, 0, k * 4), "arm", .06), box(f"{s}_c{i + 1}", (1, 2, 1), (k * .1, -3.0 - n, z - .4), (a + 20, 0, k * 14), "claw", .02))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.0, hip, 0), (-37, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -6), (5.6, 7.2, 3.1), (7.2, 7.4, 3.6), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .7, k * .3), **q),
        *loft(f"{s}_th2", (0, -6), (0, -20.5), (7.2, 7.0, 3.4), (3.1, 3.3, 2.3), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .3, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -20.5, 0), (66, 0, 0), [box(f"{s}_calf", (4, 11, 7), (k * .2, -3.4, -.8), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 13, 4), (k * .2, -11.0, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -17.0, 0), (-48, 0, 0), [box(f"{s}_meta", (3, 11, 3), (k * .1, -4.8, 0), (0, 0, 0), "foot", .2)])
    t = [box(f"{s}_pad", (5, 3, 5), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 9), ("2", -k * 1.8, 20, 6), ("4", k * 1.8, -22, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.6, 0), (0, ya, 0), "toe", .1), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + .9) + (0, -1.9, 0), (0, ya, 0), "claw", .02)]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.0, 1.4, -2.0), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -10.2, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """patient beside the mud, then slow and strong: everything it does with its neck shows the crest from the side"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    hands = lambda a=0: {"l_hand": [a, 0, 0], "r_hand": [a, 0, 0]}

    class Monolo(A.Maker):
        def attack(self):                                                               # a bite from above, shut on tick 6, then a short sideways tear with the head laid over
            s, arms, tail = self.stand, self.arms, self.tail; T = .95
            k = [(0, s(0)), (.16, add(s(-.02, (-.06, .05)), neck(-18, 10), body(-7), jaw(40), arms(20, 22, 14), tail(-3))),
                 (.316, add(s(-.09, (.22, -.13)), neck(24, -8), body(12), jaw(5), arms(-6, 26, 10), tail(5))),
                 (.46, add(s(-.08, (.18, -.12)), neck(16, 0, 14, 16, 14), body(5), jaw(5), arms(8, 8, 26), hands(18), tail(1, -7))),
                 (.64, add(s(-.05, (.09, -.05)), neck(8, 4, -12, -14, -12), body(0), jaw(8), arms(10, 4, 22), hands(14), tail(-1, 6))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 28, False); self.hit = .316 * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: listens to one side, then to the other with the head laid over, shakes flies off the crest, stretches the claws
            look = keyed([(0, neck()), (.05, neck()), (.12, neck(-6, 2, 16, 26, 10)), (.24, neck(-6, 2, 16, 26, 10)), (.32, neck(2, 6, -8, -18, -14)), (.44, neck(2, 6, -8, -18, -14)), (.52, neck(10, 8)), (.62, neck(10, 8)), (.70, neck()), (1, neck())])
            fly = lambda t: wave(t, .52, .60)
            claws = lambda t: wave(t, .74, .92)
            self.put("idle", 12.0, lambda t: add(s(-.02 + .012 * S(2 * t)), body(0, 0, 1.6 * S(t)), breathe(4 * t), look(t), neck(0, 0, 0, 16 * fly(t) * S(38 * t), 12 * fly(t) * S(38 * t + .2)), jaw(7 * claws(t)), tail(0, w * 1.5, t),
                                                 arms(2 * S(2 * t) + 14 * claws(t), 9 * claws(t), 5 * S(2 * t) + 24 * claws(t) * S(6 * t)), hands(18 * claws(t) * S(6 * t))), 144)
            # threat and courtship: chest up, the head turned to show the whole length of the crest, held, a slow nod, then the other side
            side = keyed([(0, neck(-10, 14, 12, 34, 6)), (.10, neck(-10, 14, 12, 34, 6)), (.20, neck(6, 22, 12, 32, 8)), (.30, neck(-10, 14, 12, 34, 6)), (.42, neck(-14, 18)), (.50, neck(-10, 14, -12, -34, -6)), (.60, neck(-10, 14, -12, -34, -6)),
                          (.70, neck(6, 22, -12, -32, -8)), (.80, neck(-10, 14, -12, -34, -6)), (.92, neck(-14, 18)), (1, neck(-10, 14, 12, 34, 6))])
            self.put("display", 5.0, lambda t: add(s(.02 + .012 * S(2 * t), (.08, -.06)), body(-9 + 1.5 * S(2 * t), 9 * S(t + .02), 3 * S(t)), side(t), jaw(6 + 4 * S(2 * t)), arms(20 + 5 * S(2 * t), 22 + 6 * S(2 * t), 4), hands(-10), tail(7, 12, t + .4)), 60)
            # call: breathes in, then hums with the jaws all but shut; the air sings in the hollow crest and the whole neck trembles
            k = keyed([(0, s(0)), (.14, add(s(-.03), neck(-10, -4), body(-6), jaw(18), arms(8, 6), tail(3))), (.26, add(s(-.05), neck(16, 12), body(4), jaw(4), arms(-4, 2), tail(-2))),
                       (.44, add(s(.01), neck(-4, 16), body(-6), jaw(5), arms(10, 10), tail(4))), (.76, add(s(.01), neck(-8, 18), body(-8), jaw(6), arms(12, 12), tail(5))), (.88, add(s(-.02), neck(4, 2), body(0), jaw(8))), (1, s(0))])
            hum = lambda t: wave(t, .26, .84)
            self.put("call", 3.2, lambda t: add(k(t), neck(.9 * S(22 * t) * hum(t), .8 * S(22 * t + .3) * hum(t)), body(.4 * S(22 * t) * hum(t)), tail(0, 4, t)), 72, False)
            # "watch": stands at the edge of the mud, neck low, snout slanting down; dead still but for the breath, tips the head to look with one eye and then with the other
            low = s(-.10, (.16, -.10)); d = self.reach(low, 30, 13)
            tip = keyed([(0, neck()), (.16, neck()), (.22, neck(2, 3, 5, 9, 16)), (.42, neck(2, 3, 5, 9, 16)), (.50, neck(4, -2)), (.60, neck(4, -2)), (.66, neck(2, 3, -5, -9, -16)), (.88, neck(2, 3, -5, -9, -16)), (.95, neck()), (1, neck())])
            self.put("watch", 9.0, lambda t: add(low, d, tip(t), body(.8 * S(3 * t)), {"neck_1": [-.8 * S(3 * t), 0, 0]}, jaw(3), arms(12, 10, 14 + 3 * S(3 * t)), tail(-7, 3, t)), 108)
            # "wrest": leans over the pit, bites, leans back and heaves; the mud lets go a little and sucks it back; a second heave frees it, two shakes high up, then it lays it on firm ground
            a = s(-.17, (.20, -.12)); r = self.reach(a, 46, 1.5, 8); b = s(-.13, (.20, -.12)); q = self.reach(b, 40, 9, 8)
            up = lambda y=0: add(s(.0, (.12, -.10)), body(-6), neck(-12, 6, y * .6, y, y * .5), jaw(8), arms(16, 16, 20), tail(5, -y * .4))
            c = s(-.10, (.18, -.14)); h1 = self.reach(c, 28, 17, 8)
            k2 = keyed([(0, s(0)), (.10, add(s(-.13, (.20, -.12)), self.reach(b, 40, 9, 8), jaw(26), arms(10, 12), tail(-5))), (.163, add(a, r, jaw(8), arms(6, 16, 10), tail(-7))),
                        (.26, add(c, h1, jaw(8), arms(14, 18, 18), tail(-3, 5))), (.33, add(b, q, jaw(8), arms(8, 16, 12), tail(-6, -3))),
                        (.44, add(s(-.08, (.16, -.15)), self.reach(c, 20, 23, 8), jaw(8), arms(16, 20, 22), tail(-1, -6))), (.50, add(c, h1, jaw(8), arms(12, 18, 16), tail(-4, 4))), (.60, up()),
                        (.66, up(24)), (.72, up(-24)), (.78, up(22)), (.83, up(0)), (.92, add(b, q, jaw(20), arms(6, 10), tail(-5))), (1, s(0))])
            strain = lambda t: wave(t, .18, .32) + wave(t, .34, .50)
            self.put("wrest", 4.6, lambda t: add(k2(t), neck(.9 * S(40 * t) * strain(t), 0, 0, 2.5 * S(23 * t) * strain(t)), body(.6 * S(40 * t + .2) * strain(t))), 92, False)
    return Monolo(sp)


class Coat(T67.Coat):
    """desert: the chukar partridge of the same dry hills of Xinjiang (sandy grey back, black, cream and chestnut bars on the flanks, a black band from the eye round a cream throat, coral crest like its bill);
    forest: a tragopan (crimson with pearl grey drops in black rims, black head, blue bare face and crest); tundra: an emperor goose (blue grey, every scale edged in black and white, white head and nape with a rusty crest, black throat)"""
    HIP = 40; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(26, 18, 20), (78, 22, 22), (112, 30, 26), (140, 40, 30), (160, 54, 38), (176, 84, 58), (196, 120, 88)],
            ("forest", 0): [(48, 34, 26), (82, 58, 42), (108, 78, 56), (130, 96, 70), (150, 116, 86), (174, 144, 112), (198, 174, 142)],
            ("desert", 1): [(34, 26, 24), (116, 98, 86), (148, 128, 112), (172, 150, 130), (192, 172, 148), (218, 198, 166), (238, 224, 196)],
            ("desert", 0): [(56, 44, 38), (120, 102, 84), (148, 128, 106), (168, 147, 122), (186, 166, 140), (208, 190, 162), (226, 212, 188)],
            ("arctic", 1): [(28, 30, 34), (76, 86, 98), (98, 110, 122), (118, 130, 142), (140, 151, 160), (176, 184, 188), (236, 236, 230)],
            ("arctic", 0): [(46, 46, 48), (88, 92, 96), (108, 111, 114), (126, 128, 129), (146, 146, 144), (178, 176, 170), (218, 214, 204)]}
    # horn over the brow, eye
    HEADC = {("forest", 1): ((58, 92, 128), (196, 120, 48)), ("forest", 0): ((110, 88, 70), (176, 124, 66)), ("desert", 1): ((168, 92, 66), (178, 84, 48)), ("desert", 0): ((150, 116, 90), (166, 110, 66)),
             ("arctic", 1): ((168, 150, 128), (132, 92, 58)), ("arctic", 0): ((140, 130, 118), (128, 98, 70))}
    # crest: base, upper edge
    CREST = {("forest", 1): ((30, 44, 66), (64, 142, 186)), ("forest", 0): ((86, 66, 52), (128, 126, 122)), ("desert", 1): ((120, 60, 46), (206, 82, 54)), ("desert", 0): ((126, 98, 78), (184, 118, 86)),
             ("arctic", 1): ((206, 186, 158), (212, 124, 56)), ("arctic", 0): ((160, 148, 132), (186, 144, 102))}
    TONE_C = dict(desert=[(0, 6), (.16, 5.7), (.34, 4.8), (.60, 3.9), (.84, 3.2), (1, 2.6)], forest=[(0, 5), (.20, 4.6), (.45, 3.8), (.75, 2.9), (1, 2.0)], arctic=[(0, 4.8), (.24, 4.3), (.55, 3.5), (.85, 2.7), (1, 2.2)])

    @property
    def crest(self): return self.CREST[self.v, int(self.male)]

    def marks(self, s, v, x, y, z): return 0

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .62; dark = self.ramp[0]
        if self.v == "desert":
            if part == "neck":                                                                                        # cream throat inside a black band that runs from the eye down to the breast
                e = interp([(28, .20), (36, .46), (46, .72)], s) + .04 * n
                return mix(col, dark, .92 * k) if e < v < e + .17 else mix(col, self.ramp[6], .7) if v <= e else col
            if part == "torso" and -16 < s < 29:                                                                      # bars on the flank: black, cream, chestnut
                e = interp([(-16, .40), (-4, .66), (18, .72), (24, .66), (29, .42)], s) + .06 * n
                if .10 < v < e:
                    b = (s + 2.6 * (v - .3) * 4 + 1.2 * n) % 6.4
                    return mix(col, dark, .92 * k) if b < 1.5 else mix(col, self.ramp[6], .85) if b < 3.0 else mix(col, (134, 66, 42), .85 * k) if b < 4.5 else col
                return col
            if part == "tail": return mix(col, (142, 72, 46), .75 * k) if s < -62 else mix(col, dark, .22) if v > .5 and (s + 200 + 3 * n) % 8 < 1.8 else col      # chestnut end, as the outer tail feathers
            return col
        if self.v == "forest":
            g = interp([(-104, 3.4), (-50, 4.6), (0, 6.2), (30, 5.6), (46, 4.4)], s); g = 6.0 if part == "torso" else 4.4; q = s / g + .5 * (math.floor(y / g) % 2); i, j = math.floor(q), math.floor(y / g)
            if part == "neck" and v > .30 and s > 38: return mix(col, dark, .85 * k)                                  # black hood
            if v < .12: return col
            d = math.hypot(q % 1 - .5, y / g % 1 - .5); r0 = interp([(.12, .24), (.5, .21), (.85, .17), (1, .14)], v)
            if d < r0: return mix(col, (196, 200, 204) if m else (212, 192, 160), .9 if m else .6)
            return mix(col, dark, .88 * k) if d < r0 + .12 and y / g % 1 < .62 else col
        # arctic
        if part == "neck":
            e = interp([(27, 1.1), (34, .62), (40, .40), (46, .34)], s) + .05 * n
            if v > e: return mix(col, self.ramp[6], .95 if m else .55)
            if v < .42 and s > 30: return mix(col, dark, .85 * k)
        if s < -72: return mix(col, self.ramp[6], .9 if m else .6)                                                    # white tail end
        g = 5.0 if part == "torso" else 4.0; w = (s + 200 + (1.6 if math.floor(y / 3) % 2 else 0) - .5 * abs((y % 6) - 3)) % g
        if v > .1: return mix(col, dark, .80 * k) if w < 1.15 else mix(col, self.ramp[6], .72 * (1 if m else .7)) if w < 2.1 else col
        return col

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 8.4, tip at 41"""
        m = self.male; k = 1 if m else .62; dark = self.ramp[0]
        if self.v == "desert":
            if abs(y - interp([(-6, -2.0), (4, .8), (8, 2.4), (16, 2.6), (28, 3.4), (40, 3.6)], z)) < 1.5 and part == "head": return mix(col, dark, .90 * k)          # the band through the eye
            return mix(col, self.ramp[6], .72) if y < 0 and z < 34 else mix(col, self.crest[1], .45 * k) if z >= 34 else col
        if self.v == "forest":
            if part == "lip" or part == "jaw" and z > 4 and y > -13.4 or part == "head" and y < .8 and z < 14 and z > 2: return mix(col, self.crest[1], .72 if m else .15)       # bare blue skin
            return mix(col, dark, .78 * k)
        if part == "jaw": return mix(col, dark, .84 * k) if y < -10.5 else mix(col, self.ramp[6], .8 if m else .5)
        return mix(col, self.ramp[6] if z < 30 else self.crest[1], (.92 if m else .55) if z < 30 else .45 * k)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            col = self.overlay(T(interp(self.TONE_C[self.v], v)), s, v, x, y, z, part)
            return mul(col, .84) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .62; n = vnoise(x, y, z, 5, 2) - .5; dark = self.ramp[0]
        if self.v == "desert":
            col = T((5.2 if inner else interp([(0, 4.4), (16, 4.2), (46, 3.7)], y)) + n)
            return mix(col, self.crest[1], .55 * k) if c.role in ("foot", "toe") or c.role == "shin" and y < 14 + 3 * n else col      # coral feet
        if self.v == "forest":
            col = T((4.4 if inner else interp([(0, 2.2), (18, 3.0), (46, 3.6)], y)) + n)
            if inner or c.role != "thigh": return mix(col, dark, .35) if c.role in ("foot", "toe") else col
            g = 5.0; q = z / g + .5 * (math.floor(y / g) % 2); d = math.hypot(q % 1 - .5, y / g % 1 - .5)
            return mix(col, (196, 200, 204) if self.male else (212, 192, 160), .85 if self.male else .55) if d < .19 else mix(col, dark, .85 * k) if d < .34 else col
        col = T((4.4 if inner else interp([(0, 4.0), (18, 3.6), (46, 3.2)], y)) + n)
        if c.role in ("foot", "toe") or c.role == "shin" and y < 12 + 3 * n: return mix(col, (214, 132, 58), .72 if self.male else .4)          # orange feet of the goose
        w = (y + .4 * z + 200) % 4.6
        return col if inner or c.role != "thigh" else mix(col, dark, .7 * k) if w < 1.1 else mix(col, self.ramp[6], .6) if w < 2.0 else col
