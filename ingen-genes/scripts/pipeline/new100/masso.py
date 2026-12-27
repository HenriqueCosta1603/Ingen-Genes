"""InGen Genes, new dinosaur no. 95 - Massospondylus carinatus. Few sharp blocks; outline measured on the silhouette by S. Hartman (phylopic.org 2da08fc6), used only to take measurements: 1 model pixel = 11 px of 1500.
Head in its own file (masso_head.py).
Identity: a small low head on a long slim neck, a long level trunk that is deepest at the belly, a heavy tail base, two slender legs, short arms with a big hooked thumb claw.
Against the Plateosaurus (no. 15): two thirds of its length and a tenth of its weight, slimmer neck and legs, larger eyes, low scales along the back; against the Eoraptor: long neck, small head, thumb claw.
Fact: Early Jurassic, South Africa, Lesotho and Zimbabwe, about 200 to 185 million years ago; about 5 m (neotype BP/1/4934, Barrett et al. 2019), 137 to 195 kg; it walked on two legs all its life (Bonnan and Senter 2007, Chapelle et al. 2020)
and could not turn its palms to the ground; at Rooidraai lie at least ten clutches of up to 34 eggs in four layers: it came back to the same nesting ground again and again (Reisz et al. 2012).
Guess: that it finds its way for a player, the scales along the back and that they are longer in the male, colours (after three animals of South Africa: boomslang, blesbok, Drakensberg rockjumper)."""
from kit67 import *
from skin import *
import raptor as R67, eorap as EO, masso_head as HH
from fold import fold
SP, HIP, SCALE = "massospondylus", 25.4, .59
SHUT = (0, 0, 0); SHUTX = .5; PITCH = 14
SHOW = ("walk", "scout", "recall"); LABEL = dict(run="corre", scout="ergue-se e procura o rumo", recall="espera e chama você", attack="unhada de polegar", display="mostra as garras")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 1, 3), ("minecraft:beef", 1, 3)],
    parts=dict(skull=6, jaw=5, tooth=4, claw=5, spine=6, ribcage=4, pelvis=4, hindlimb=5, forelimb=5, tail=5, egg=6),          # its eggs, with the young inside, are among the oldest known of any dinosaur
    java=["size(5.0, 1.7, 0.9, 0.82, 0.45)", "body(170, 7.6, 6)", "egg(EggSize.MEDIUM, 9000, 0x5E7A3A, 0xE6DCC0)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 50, 35, Defense.FLEE)", "strike(7, 20)", "famousFor(SourceType.EGGSHELL)", "varies(0.85, 1.15)", "homes()"],
    pt=("Massospondylus", "Jurássico Inf. · Herbívoro", "Sempre voltava ao mesmo ninho. Mostre uma bússola: ele guia você até a cama. Com a de recuperação, até onde morreu.\n\nDNA: Deserto. A casca de ovo fóssil é 3x mais provável de ser dele."),
    en=("Massospondylus", "Early Jurassic · Herbivore", "Always came back to the same nest. Show it a compass: it leads you to your bed. A recovery compass: to where you died.\n\nDNA: Desert. Fossil eggshells are 3x more likely to be its own."))
CYCLE = dict(walk=(1.0, .78, .66, .15, .05, .024, 0, 3.5, 30), run=(.50, 1.02, .40, .28, .08, .038, 5, 2.5, 42), stalk=(1.4, .74, .72, .15, .12, .006, 4, 2, 22),
             t=1.0, tail=(1, 1, 1, 1), wave=5, strike="clamp")
# z, y, up, down, half width
ST = dict(t7=(-77, 13.6, .45, .45, .45), t6=(-65.5, 16.6, .85, .85, .75), t5=(-54.5, 19.9, 1.35, 1.35, 1.1), t4=(-43.6, 22.4, 2.0, 2.0, 1.6), t3=(-32.7, 24.2, 3.0, 3.2, 2.2), t2=(-20, 25.3, 4.4, 4.9, 2.9), t15=(-11, 25.9, 4.9, 5.9, 3.5), t1=(-3.6, 25.7, 5.5, 7.6, 4.2),
          h1=(4, 25.9, 5.8, 9.6, 4.9), b1=(12.7, 26.3, 6.0, 10.0, 5.5), b2=(21, 26.7, 5.2, 8.8, 4.9), b3=(26.4, 28.0, 3.6, 6.4, 3.5))
NK = dict(n0=(24.6, 28.4, 3.2, 4.4, 3.0), n1=(34.5, 29.7, 2.35, 2.45, 2.1), n2=(40, 31.2, 2.15, 2.2, 1.9), n3=(44.5, 33.4, 2.0, 2.05, 1.75), n4=(48.8, 35.5, 1.8, 1.8, 1.6))
LIFT, LENS = 1.45, 40
PIV = dict(body=(0, 25.4), tail_1=(-3.6, 25.9), tail_2=(-11, 26.0), tail_3=(-20, 25.4), tail_4=(-43.6, 22.4), neck_1=(26.4, 28.7), neck_2=(34.5, 29.8), neck_3=(40, 31.3), neck_4=(44.5, 33.5), head=(49.0, 35.7))


TOP = sorted([(s[0], s[1] + s[2]) for k, s in ST.items() if k != "b3"] + [(s[0], s[1] + s[2]) for k, s in NK.items() if k != "n0"])


def ridge(bone, a, b):
    """low soft scales along the middle of the back, every 2.6 px; the male has a second, longer row on top of them"""
    pz, py = PIV[bone]; out = []
    for n in range(int(-(-b // 2.6)), int(a // 2.6) + 1):
        z = n * 2.6; y = interp(TOP, z); sl = math.degrees(math.atan2(interp(TOP, z + 1.5) - interp(TOP, z - 1.5), 3)); h = 1 if z < -30 or z > 40 else 2
        out.append(box(f"spike{n + 40}", (1, h, 2), (0, y - py + h / 2 - .75, z - pz), (-sl - 14, 0, 0), "spike", -.18))
        if n % 2 == 0 and -24 < z: out.append(box(f"pm_spike{n + 40}", (1, 2, 2), (0, y - py + h - .75, z - pz - .5), (-sl - 24, 0, 0), "spike", -.3))
    return out


def build(hip=HIP):
    m = D.Model(SP, 1.7, shadow=.9); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 8, 5), (4.3, -3.4, 20.6), (-26, 8, 0), "torso"), *pair("ilium", (1, 4, 10), (4.0, 1.0, -.2), (3, 0, -8), "torso"), *ridge("body", 24, -2)])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *ridge("neck_1", 33.5, 27)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.2, .8)), *ridge("neck_2", 39, 35)])
    bone("neck_3", "neck_2", [*seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .8)), *ridge("neck_3", 43.6, 40.5)])
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1.2, .5)))
    HH.add(m, "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1.5)), *ridge("tail_1", -5, -10.5)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 1)), *ridge("tail_2", -12, -19.5)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t3", "t2", "tail", o=(0, 1), wb=.9), *seg("tail_3", "tail4", "t4", "t3", "tail", o=(0, 1), wb=.92), *ridge("tail_3", -22, -42)])
    bone("tail_4", "tail_3", [c for n, a, b in (("tail5", "t5", "t4"), ("tail6", "t6", "t5"), ("tail7", "t7", "t6")) for c in rod(n, a, b)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def arm(m, s, k):
    """palms face each other: the thumb is in front, its claw points forward and inward"""
    m.add(f"{s}_arm", "body", (k * 4.1, -4.8, 21.6), (34, 0, k * 4), [box(f"{s}_upper", (2, 8, 4), (k * .4, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .2, -6.2, 0), (-64, 0, 0), [box(f"{s}_lower", (2, 7, 3), (0, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.0, 0), (14, 0, 0), [
        box(f"{s}_palm", (2, 3, 3), (0, -1, 0), (0, 0, 0), "arm"), box(f"{s}_f1", (2, 2, 2), (-k * .4, -1.4, 2.3), (-40, 0, 0), "arm", .03),
        box(f"{s}_c1", (1, 3, 2), (-k * .4, -2.9, 3.8), (-34, 0, 0), "claw"), box(f"{s}_c1b", (1, 2, 1), (-k * .4, -4.5, 4.3), (8, 0, 0), "claw", -.05),
        box(f"{s}_f2", (1, 3, 1), (0, -3.4, 1.0), (-6, 0, 0), "arm"), box(f"{s}_f3", (1, 3, 1), (0, -3.3, -.3), (2, 0, 0), "arm"), box(f"{s}_f4", (1, 2, 1), (0, -2.6, -1.6), (14, 0, 0), "arm"),
        box(f"{s}_c2", (1, 2, 1), (0, -5.4, 1.0), (10, 0, 0), "claw", -.05), box(f"{s}_c3", (1, 2, 1), (0, -5.2, -.3), (14, 0, 0), "claw", -.05)])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 3.7, hip, 0), (-32, 0, 0), [
        *loft(f"{s}_th1", (-.4, 3.6), (0, -4.6), (3.9, 4.4, 2.2), (4.4, 4.6, 2.5), "thigh", o=(0, 1), wt=.94, wb=.82, xc=(-k * .6, k * .4), **q),
        *loft(f"{s}_th2", (0, -4.6), (0, -13.0), (4.4, 4.6, 2.4), (2.3, 2.5, 1.7), "thigh", o=(1, 1), wt=.96, wb=.82, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -12.8, 0), (56, 0, 0), [box(f"{s}_calf", (3, 8, 4), (k * .2, -2.2, -.5), (4, 0, 0), "shin"), box(f"{s}_shank", (2, 8, 3), (k * .2, -7.6, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -11.0, 0), (-44, 0, 0), [box(f"{s}_meta", (3, 7, 3), (k * .1, -2.7, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (4, 2, 4), (0, -1.0, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", .2 * k, 0, 5), ("2", -k * 1.1, 15, 4), ("4", k * 1.5, -18, 4), ("1", -k * 2.1, 34, 2)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8]); e = {"3": 0, "2": -.04, "4": -.03, "1": -.07}[n]
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "foot", e), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + .9) + (0, -1.4, 0), (0, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -5.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h



def maker(sp):
    """walks light, rises on its toes to look round, turns the neck back and calls"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Masso(GL.Light):
        def attack(self):
            """rises, strikes down with both thumb claws; they land on tick 7"""
            s, n, arms = self.stand, self.neck, self.arms
            f = keyed([(0, s(0)), (.20, add(s(-.02, (-.06, .06)), body(-20), n(-14, 14), jaw(16), arms(88, 18, 24, -30), self.tail(7))), (.33, add(s(-.08, (.12, -.10)), body(3), n(-16, 12), jaw(22), arms(52, -10, 30, 30), self.tail(-2))),
                       (.45, add(s(-.09, (.12, -.10)), body(9), n(-14, 6), jaw(10), arms(10, -6, 26, 34), self.tail(-3))), (.62, add(s(-.05, (.06, -.05)), body(-3), n(-6, 4), arms(16, 4, 6), self.tail(2))), (1, s(0))])
            self.put("attack", .95, lambda t: add(f(t), self.tail(0, 6, t)), 30, False); self.hit = .33 * .95; self.scout(); self.recall()

        def scout(self):
            """rises high on straight legs with the hands at the chest, stretches the neck and looks far to the left and to the right, sniffs twice, settles; 3.4 s, once"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            up = lambda a, h, y=0, w=0: add(s(.0, (.05, -.05)), body(-31), n(a, h, y, w), arms(62, 12, 34, -20), tail(11))
            f = keyed([(0, s(0)), (.07, add(s(-.10), body(4), n(8, 0), arms(14, 6, 10), tail(-4))), (.18, up(-14, 34)), (.27, up(-16, 32, 26, 34)), (.42, up(-16, 32, 26, 34)), (.54, up(-16, 32, -26, -34)), (.68, up(-16, 32, -26, -34)), (.77, up(-12, 36)), (.84, up(-14, 26)), (1, s(0))])
            self.put("scout", 3.4, lambda t: add(f(t), jaw(6 * max(0, S(18 * t)) * wave(t, .27, .70)), n(2.5 * S(18 * t) * wave(t, .30, .70)), tail(0, 7, 2 * t)), 76, False)

        def recall(self):
            """turns the neck back over the shoulder, calls twice with the head thrown up, points ahead again; 2 s, once"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            f = keyed([(0, s(0)), (.16, add(s(-.02), body(-7, 10), n(-10, 10, 34, 40), arms(20, 14, 20, -10), tail(3, 8))), (.62, add(s(-.02), body(-7, 10), n(-10, 10, 34, 40), arms(20, 14, 20, -10), tail(3, 8))),
                       (.80, add(s(-.01), body(-5, -4), n(-12, 14, -8, -12), arms(8, 6, 8), tail(2))), (1, s(0))])
            call = lambda t: wave(t, .20, .37) + wave(t, .42, .59)
            self.put("recall", 2.0, lambda t: add(f(t), jaw(20 * call(t)), n(-5 * call(t), -12 * call(t)), arms(16 * call(t))), 56, False)

        def calm(self):
            super().calm(); s, n, arms, w = self.stand, self.neck, self.arms, self.c["wave"]
            up = lambda t: add(body(-26 + 1.5 * S(2 * t), 5 * S(t)), n(-16, 26, 8 * S(t), 6 * S(t)), jaw(16 + 5 * S(3 * t)), arms(66 + 6 * S(2 * t), 26, 20, -26 + 14 * S(4 * t)), self.tail(9, 9, t))
            self.put("display", 2.8, lambda t: add(s(.01 * S(2 * t), (.07, -.07)), up(t)), 40)                       # rises and shows the thumb claws
    return Masso(sp)


def post(mk): fold(mk)


class Coat(EO.HT.Coat):
    HIPV = .80; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": .02, "desert": .06, "arctic": .03}
    # three animals of South Africa. forest: boomslang (green male with black edges to the scales, olive brown female); desert: blesbok (glossy red-brown, white blaze, belly and stockings); tundra: Drakensberg rockjumper (grey streaked back, black throat with a white stripe, rufous belly)
    RAMP = {("forest", 1): [(36, 48, 28), (56, 76, 38), (76, 102, 48), (96, 126, 60), (118, 146, 78), (150, 168, 108), (182, 190, 140)],
            ("forest", 0): [(58, 48, 36), (78, 65, 48), (98, 82, 61), (117, 100, 75), (136, 119, 91), (164, 148, 118), (190, 176, 146)],
            ("desert", 1): [(58, 32, 27), (82, 44, 34), (108, 58, 42), (132, 74, 52), (154, 96, 70), (190, 148, 120), (222, 200, 176)],
            ("desert", 0): [(92, 66, 51), (116, 85, 65), (138, 104, 80), (158, 123, 96), (176, 143, 115), (202, 176, 150), (220, 202, 180)],
            ("arctic", 1): [(52, 54, 58), (72, 75, 80), (94, 97, 101), (116, 119, 121), (138, 140, 140), (168, 168, 164), (200, 198, 190)],
            ("arctic", 0): [(76, 74, 72), (96, 93, 90), (116, 113, 108), (134, 131, 125), (152, 148, 141), (178, 173, 164), (200, 195, 185)]}
    X = {("forest", 1): ((150, 112, 50), (70, 84, 46)), ("forest", 0): ((138, 104, 58), (102, 86, 64)), ("desert", 1): ((150, 100, 48), (196, 178, 156)), ("desert", 0): ((138, 98, 56), (186, 168, 146)),
         ("arctic", 1): ((158, 92, 48), (72, 70, 70)), ("arctic", 0): ((138, 92, 58), (102, 97, 92))}                 # eye, leg
    HEADC = {k: ((40, 36, 34), v[0]) for k, v in X.items()}; LEG = {k: v[1] for k, v in X.items()}; EXTRA = {k: ((40, 36, 34), (200, 190, 180), v[0]) for k, v in X.items()}
    # crown, pale parts, snout, shade round the eye, scales of the back
    FACE = {("forest", 1): ((52, 72, 35), (166, 176, 122), (92, 104, 58), (44, 58, 32), (120, 132, 62)), ("forest", 0): ((86, 72, 54), (178, 164, 134), (112, 96, 74), (72, 60, 45), (122, 104, 78)),
            ("desert", 1): ((78, 43, 34), (230, 218, 200), (120, 92, 80), (66, 38, 31), (54, 32, 28)), ("desert", 0): ((112, 83, 64), (212, 198, 178), (136, 112, 96), (98, 72, 56), (104, 77, 60)),
            ("arctic", 1): ((84, 88, 93), (222, 218, 208), (62, 60, 62), (40, 39, 41), (64, 66, 71)), ("arctic", 0): ((108, 106, 102), (196, 190, 178), (98, 94, 90), (82, 79, 76), (96, 93, 90))}
    RUFOUS = {1: (164, 88, 48), 0: (172, 126, 94)}

    def over(self, bone, s, v, x, y, z):
        m = int(self.male); K_ = (self.v, m); f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 5, 1) - .5; pale = self.FACE[K_][1]; neck = bone.startswith("neck")
        if self.v == "forest":                                                                  # slanting rows of dark-edged scales over the back, plain pale belly
            if v < .28 + .1 * n: return None
            q = (s + 1.4 * y + 200) % 4.2; w = (s - 1.4 * y + 200) % 4.2
            return mul(self.ramp[0], f) if min(q, w) < (.95 if m else .6) and v < .93 else None
        if self.v == "desert":                                                                  # white belly with a sharp edge, a darker saddle, pale rump round the root of the tail
            if v < (.24 if neck else .27) + .07 * n: return mul(pale, f)
            if not neck and -17 < z < -5 and v > .60 + .2 * abs(z + 11) / 6 + .1 * n: return mul(mix(self.ramp[5], pale, .5), f)
            return mul(self.ramp[1], f) if -4 < z < 27 and v > .72 + .1 * n else None
        if neck:                                                                                # black throat, white stripe above it
            lo = .42 + .06 * n
            return mul((38, 37, 40) if m else (104, 98, 94), f) if v < lo else mul(pale, f) if v < lo + .16 and s > 8 else None
        if v < .42 + .1 * n: return mul(self.RUFOUS[m], f * (1.08 if v < .2 else 1))
        if bone == "tail_4": return mul(pale, f) if s < -66 + 3 * n else mul(self.ramp[0], f)
        if v > .55 and (abs(x) * 1.1 + .4 + 1.4 * n) % 2.4 < .9: return mul(self.ramp[0], f)      # dark streaks along the back
        return None

    def face(self, x, y, z, v, r, face):
        """x, y, z in thirds of a pixel (masso_head.py), v = height on the head from 0 to 1"""
        cap, pale, snout, shade, _ = self.FACE[(self.v, int(self.male))]; R = self.ramp; tip = min(1, max(0, (z - 15) / 6)); top = r == "hcrown" or face == "top"
        if self.v == "forest":
            if v < .30: return mix(pale, snout, tip * .4)
            return mix(cap if top else R[3] if (z * .7 + y) % 3 > .9 else R[1], snout, tip * .8)
        if self.v == "desert":                                                                  # the white blaze from the brow to the nose
            if top and x < (2.2 if z > 9 else 1.3) and z > 3: return mix(pale, snout, max(0, tip - .5))
            if v < .20: return mix(pale, snout, tip * .4)
            return mix(cap if top else R[2], snout, tip * .8)
        if v < .52 and z < 17: return mix(pale, snout, tip) if v > .34 else (40, 39, 41) if self.male else (108, 102, 98)                # black chin, white stripe from the mouth back
        return mix(cap if top else mul(shade, 1.1) if v < .85 else cap, snout, tip * .8)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return HH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); K_ = (self.v, m)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .93 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); p = self.over(bone, s, max(0, min(1, v)), x, y, z)
            if p is not None: return mul(p, .86 if face == "bottom" else 1)
        out = nr[0] * (1 if x > 0 else -1)
        if r == "spike": return mul(self.FACE[K_][4], f * (1.15 if face == "top" else .95))
        if r == "thigh" and out > -.5:
            if y > 17:
                p = self.over("body", z, max(.45, min(.70, y / 34)), x, y, z)
                if p is not None and self.v == "forest": return p
            if self.v == "arctic" and y < 20 + 5 * (vnoise(x, y, z, 5, 1) - .5): return mul(self.RUFOUS[m], f * .94)
        if r == "thigh" and "calf" in c.key and self.v == "desert": return mul(mix(self.ramp[2], self.LEG[K_], .0 if y > 12 else .8), f)
        if r == "arm": return mul(mix(self.ramp[2], self.LEG[K_], .15 if "upper" in c.key else .75), f * (1 if out > -.4 else .9))
        if r in ("shin", "foot"): return mul(self.LEG[K_], (1.10 if j % 2 else .94) * (.85 if face == "bottom" else 1))
        return R67.Coat.texel(self, bone, c, face, i, j, rw, rh)
