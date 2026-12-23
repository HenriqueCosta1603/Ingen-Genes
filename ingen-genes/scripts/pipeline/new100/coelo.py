"""InGen Genes, new dinosaur no. 18 - Coelophysis bauri. Few sharp blocks; outline measured on the silhouette by S. Hartman (PhyloPic, CC BY 3.0),
used only to take measurements.
Identity: very slim and long: a narrow trunk on thin legs, a slender S-shaped neck, a long flat narrow head, half of the animal is a thin stiff tail.
Small details: two low ridges from the nostrils to the eyes, many tiny teeth, a small notch in the upper jaw behind the front teeth, short arms with three working
fingers and the stub of a fourth, three-toed feet with a small raised first toe, a short fringe on the nape.
Against the Compsognathus: three times as long, longer neck and head; against the Velociraptor: no wings, no sickle claw; against the Dilophosaurus: no crests, a tenth of the weight.
Fact: up to 3 m, 15 to 25 kg, hips below 1 m; New Mexico, Late Triassic, about 210 million years ago; hundreds of skeletons in one quarry at Ghost Ranch; two builds, one
with longer skull and neck and shorter arms (females after Rinehart et al. 2009, doubted by Griffin 2016); day-active by its eye rings.
Guess: colours (after animals that live around Ghost Ranch today: collared lizard, whiptail, magpie), the fringe, stealing from the kills of bigger hunters."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE = "coelophysis", 26.0, .325
SHUT = (0, 0, 0); SHUTX = .95
SHOW = ("walk", "run", "catch", "attack", "alert", "call"); LABEL = dict(catch="rouba um pedaço", attack="bote rápido", alert="vigia", call="chama o bando")
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:bone", 0, 2), ("minecraft:leather", 0, 1)], guide="forest",
    parts=dict(skull=4, jaw=3, tooth=5, claw=3, spine=4, ribcage=4, pelvis=4, hindlimb=5, forelimb=3, tail=5, egg=1),                     # whole skeletons by the hundred
    java=["size(3.0, 0.95, 0.6, 0.90, 0.3)", "body(20, 10.5, 4)", "egg(EggSize.SMALL, 6500, 0x2E8C7C, 0xE8C24C)",
          "life(Diet.CARNIVORE, Social.PACK, Hunt.PACK, Activity.DIURNAL, 70, 60, Defense.FLEE)", "strike(4, 14)", "famousFor(SourceType.BONE)", "steals()"],
    pt=("Celófise", "Triássico Sup. · Carnívoro", "Leve e rápido, anda em bando. Espera o caçador grande se distrair, rouba um pedaço da carcaça e foge.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Coelophysis", "Late Triassic · Carnivore", "Light and quick, lives in flocks. It waits for a big hunter to look away, steals a bite of the kill and runs.\n\nDNA: Badlands. Fossil bones are 3x more likely to be his."))
CYCLE = dict(walk=(.62, .84, .62, .18, .03, .024, 0, 2.5, 32), run=(.32, 1.15, .28, .34, .10, .045, 6, 1.5, 48), stalk=(.95, .85, .70, .20, .20, .006, 5, 1.5, 24),
             t=.9, tail=(1, .6, .4, .3), wave=5, strike="snap")
# z, y, up, down, half width; 10 px of the drawing = 1 px
ST = dict(t6=(-87, 21.4, .5, .5, .5), t5=(-73, 23.2, .8, .8, .7), t4=(-59, 24.9, 1.1, 1.1, .9), t3=(-44, 25.6, 1.6, 1.6, 1.2), t2=(-27, 25.3, 2.4, 2.4, 1.7), t15=(-15, 25.0, 3.4, 3.6, 2.2), t1=(-6, 24.9, 4.6, 5.8, 2.7),
          h1=(3, 24.4, 5.9, 7.2, 3.0), b1=(13, 24.3, 6.4, 7.2, 3.3), b2=(21, 24.8, 5.6, 6.3, 3.0), b3=(26.5, 26.7, 3.7, 4.0, 2.2))
NK = dict(n0=(25, 27.2, 3.5, 3.9, 2.2), n1=(31, 29.6, 2.9, 3.2, 1.9), n2=(36, 34.2, 2.4, 2.4, 1.6), n3=(39.6, 39.6, 2.0, 2.1, 1.5))
PIV = dict(body=(0, 26), tail_1=(-6, 25.2), tail_2=(-15, 25.2), tail_3=(-27, 25.4), tail_4=(-44, 25.6), neck_1=(26, 27.6), neck_2=(31, 29.8), neck_3=(35.8, 34.0), head=(39.4, 40.2))


def build(hip=HIP):
    m = D.Model(SP, .95, shadow=.45); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.72), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 5, 4), (2.6, -.6, 21.4), (-24, 6, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)), box("pm_nape2", (1, 5, 2), (0, 3.9, .3), (43, 0, 0), "nape")])
    bone("neck_3", "neck_2", [*seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, 0), ob=1), box("nape3", (1, 5, 2), (0, 3.6, -.3), (33, 0, 0), "nape")])
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t3", "t2", "tail", o=(0, 1), wb=.92))
    bone("tail_4", "tail_3", [*[c for n, a, b in (("tail4", "t4", "t3"), ("tail5", "t5", "t4"), ("tail6", "t6", "t5")) for c in rod(n, a, b)]])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def head(m):
    """origin = joint with the neck; mouth line y -1.2; 14 px long"""
    m.add("head", "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), (8, 0, 0), [
        box("skull", (4, 4, 5), (0, .8, 1.6), (0, 0, 0), "skull"), box("occiput", (3, 3, 2), (0, .55, -1.2), (-20, 0, 0), "skull"),
        box("snout", (3, 3, 5), (0, .3, 6.0), (6, 0, 0), "snout"), box("nose", (2, 2, 4), (0, -.25, 10.2), (5, 0, 0), "snout"), box("premax", (2, 1, 1), (0, -.72, 12.3), (10, 0, 0), "snout", -.06),
        *pair("brow", (1, 1, 4), (1.6, 2.45, 2.0), (2, 0, 0), "brow", -.08), *pair("ridge", (1, 1, 5), (1.05, 1.85, 6.2), (9, 4, 0), "ridge", -.08),
        box("cheek", (3, 1, 3), (0, -1.6, .8), (0, 0, 0), "cheek"),
        *[c for i, (z, x) in enumerate(((4.4, 1.0), (6.0, 1.0), (7.6, .95), (9.3, .6), (11.9, .55))) for c in pair(f"tooth{i}", (1, 1, 1), (x, -1.35, z), (8, 0, 0), "tooth", -.16)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.15 * k, 1.3, 2.1), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -1.2, .2), (0, 0, 0), [
        box("jaw", (3, 2, 5), (0, -.7, 3.6), (-3, 0, 0), "jaw"), box("jawfront", (2, 1, 6), (0, -.45, 8.8), (0, 0, 0), "jaw"), box("tongue", (1, 1, 6), (0, .12, 6.0), (0, 0, 0), "tongue"),
        *[c for i, z in enumerate((7.2, 9.4, 11.0)) for c in pair(f"ltooth{i}", (1, 1, 1), (.5, .05, z), (0, 0, 0), "tooth", -.22)]])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 2.8, -3.6, 21.6), (22, 0, k * 4), [box(f"{s}_upper", (2, 6, 2), (0, -2.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -4.8, 0), (-66, 0, 0), [box(f"{s}_lower", (1, 5, 2), (0, -2.0, 0), (0, 0, 0), "arm", .08)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.2, 0), (24, 0, 0), [
        box(f"{s}_palm", (1, 2, 3), (0, -.7, 0), (0, 0, 0), "arm"), box(f"{s}_stub", (1, 1, 1), (k * .3, -1.4, -1.5), (0, 0, 0), "arm", -.12),
        *[c for i, (z, a, L) in enumerate(((1.1, -14, 1), (.1, -2, 2), (-.9, 9, 2))) for c in (
            box(f"{s}_f{i}", (1, L + 1, 1), (0, -1.4 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.10 - .01 * i),
            box(f"{s}_c{i}", (1, 1, 1), (0, -2.1 - L * math.cos(math.radians(a)), z + .15 - (L + .6) * math.sin(math.radians(a))), (a + 12, 0, 0), "claw", -.18))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.5, hip, 0), (-34, 0, 0), [
        box(f"{s}_th1", (3, 8, 6), (k * .35, -1.6, -.1), (3, 0, 0), "thigh"), box(f"{s}_th2", (3, 6, 4), (k * .2, -7.2, .2), (-3, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -10.0, 0), (66, 0, 0), [box(f"{s}_calf", (3, 6, 3), (k * .1, -2.2, -.6), (4, 0, 0), "thigh", -.1), box(f"{s}_shank", (2, 8, 2), (0, -7.6, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -11.4, 0), (-48, 0, 0), [box(f"{s}_meta", (2, 8, 2), (0, -3.0, 0), (0, 0, 0), "foot", -.06), box(f"{s}_hallux", (1, 1, 2), (-k * .9, -4.6, -1.3), (-18, 0, 0), "claw", -.1)])
    t = [box(f"{s}_pad", (3, 1, 3), (0, -.5, .1), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 5), ("2", -k * .9, 22, 4), ("4", k * .9, -22, 4)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5, 0), (0, ya, 0), "foot", {"3": .04, "2": .02, "4": 0}[n]), box(f"{s}_claw{n}", (1, 1, 1), o + d * (L + .3) + (0, -.58, 0), (0, ya, 0), "claw", -.1)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -6.6, 0), (16, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """nervous and quick: darts, tears a bite off and is gone"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Coelo(GL.Light):
        def attack(self):
            """one dart of the long neck: back, out, back; lands on tick 4"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; T = .62
            f = keyed([(0, s(0)), (.16, add(s(-.04, (-.05, .05)), n(-44, 40), body(-7), jaw(30), arms(12, 10, 14), tail(5))), (.32, add(s(-.12, (.22, -.14)), n(40, -46), body(13), jaw(3), arms(30, 8, 26, 10), tail(-6))),
                       (.46, add(s(-.10, (.20, -.12)), n(30, -34, 8, 12, 14), body(10, 3), jaw(3), arms(26, 6, 22), tail(-4))), (.66, add(s(-.04, (.05, -.04)), n(-30, 26, -4, -6, -10), body(-5), jaw(6), arms(10), tail(4))), (1, s(0))])
            self.put("attack", T, lambda t: add(f(t), tail(0, 4, t)), 26, False); self.hit = .32 * T; self.snatch()

        def snatch(self):
            """sneaks its head to the meat, bites, braces the legs and rips a piece off, throws the head up with it"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; base = s(-.16, (.20, -.12)); low = self.reach(base, 40, gap=1.5, jaws=26); dn = add(base, low, tail(-.4 * low["body"][0]))
            shut = add(dn, jaw(-23)); back = add(s(-.16, (.26, -.02)), body(low["body"][0] * .55), n(18, 6), jaw(3), tail(-4))
            f = keyed([(0, s(0)), (.14, dn), (.22, shut), (.34, add(back, n(0, 0, 8, 12, 16))), (.44, add(back, n(6, 6, -8, -12, -16))), (.56, add(back, n(0, 0, 6, 10, 12))), (.70, add(s(-.04, (.06, -.05)), body(-6), n(-22, 12), jaw(3), arms(14, 10, 14), tail(6))), (1, s(0))])
            self.put("catch", 1.1, lambda t: add(f(t), tail(0, 5, 2 * t)), 40, False)

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: bird-like jerks, stretches the neck to look over the grass, scratches the jaw with a foot
            look = keyed([(0, n()), (.04, n(-6, 6, 14, 20)), (.12, n(-6, 6, 14, 20)), (.14, n(-6, 6, -16, -24, 10)), (.22, n(-6, 6, -16, -24, 10)), (.25, n()), (.32, n(24, -22)), (.46, n(26, -24, 6, 10)), (.49, n(-4, 2)), (.56, n(6, 4, 20, 26, 26)), (.72, n(6, 4, 20, 26, 26)), (.78, n()), (.84, n(-10, 10)), (.95, n(-10, 10)), (1, n())])

            def idle(t):
                k = min(1, 2.2 * wave(t, .53, .75)); q = S(40 * t) * (1 if .59 < t < .69 else 0)
                legs = add(self.kick(.34 * k + .02 * q, .62 * k, -20 * k + 14 * q * k, -20 * k, -.02 * k), body(-6 * k, 0, -5 * k)) if k > 0 else s(-.02 + .012 * S(2 * t))
                return add(legs, breathe(4 * t), look(t), tail(3 * k, w, 2 * t), arms(3 * S(2 * t) + 6 * max(0, S(20 * t)) * wave(t, .33, .46), 0, 4 * S(2 * t)))
            self.put("idle", 9.0, idle, 180)
            # call: a row of chirps with the head thrown up
            f = keyed([(0, s(0)), (.14, add(s(-.05), n(16, 0), body(5))), (.28, add(s(.01), n(-26, 8), body(-8), jaw(18), tail(6))), (.76, add(s(.01), n(-24, 10), body(-8), jaw(18), tail(6))), (1, s(0))])
            self.put("call", 1.5, lambda t: add(f(t), jaw(14 * max(0, S(6 * t)) * wave(t, .22, .82)), n(-5 * S(6 * t) * wave(t, .22, .82)), tail(0, 5, 2 * t)), 40, False)
            # threat: low in front, jaws open, hisses, the tail whips
            self.put("display", 1.8, lambda t: add(s(-.12 + .02 * S(2 * t), (.12, -.10)), body(8, 4 * S(t)), n(-18 + 6 * S(2 * t), 8, 6 * S(t), 12 * S(t)), jaw(30 + 6 * S(3 * t)), arms(20, 20, 6), tail(10, 14, 2 * t)), 40)
    return Coelo(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    JAWY = 1.2; HIPV = .9
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": .02, "desert": 0, "arctic": .05}
    # forest: collared lizard; desert: whiptail; tundra: magpie; females in the brown and grey of the hens and females of these
    RAMP = {("forest", 1): [(24, 62, 58), (34, 92, 82), (48, 122, 104), (70, 148, 122), (118, 174, 134), (196, 204, 146), (228, 224, 180)],
            ("forest", 0): [(66, 56, 40), (92, 80, 58), (116, 102, 76), (136, 122, 94), (160, 146, 116), (190, 178, 146), (210, 200, 170)],
            ("desert", 1): [(44, 30, 24), (66, 46, 35), (90, 63, 46), (116, 84, 60), (160, 126, 92), (212, 186, 146), (234, 214, 178)],
            ("desert", 0): [(98, 78, 58), (120, 98, 74), (140, 117, 90), (158, 135, 106), (180, 158, 128), (206, 188, 158), (222, 208, 182)],
            ("arctic", 1): [(22, 24, 32), (32, 36, 46), (44, 50, 62), (62, 68, 80), (120, 126, 134), (222, 224, 224), (240, 241, 240)],
            ("arctic", 0): [(72, 74, 80), (92, 94, 100), (112, 114, 119), (134, 136, 139), (164, 165, 166), (200, 200, 198), (220, 220, 217)]}
    # nape fringe, eye; mark dark, mark pale, leg
    X = {("forest", 1): ((214, 176, 62), (170, 184, 130), (24, 26, 28), (218, 224, 178), (104, 128, 92)), ("forest", 0): ((142, 104, 68), (156, 112, 62), (72, 58, 44), (190, 172, 134), (120, 104, 80)),
         ("desert", 1): ((196, 142, 74), (212, 158, 78), (40, 28, 24), (232, 206, 148), (142, 112, 84)), ("desert", 0): ((160, 130, 96), (156, 116, 74), (104, 82, 62), (212, 194, 160), (146, 124, 98)),
         ("arctic", 1): ((40, 62, 104), (176, 134, 84), (18, 20, 28), (236, 238, 238), (52, 54, 62)), ("arctic", 0): ((118, 124, 136), (120, 96, 76), (80, 82, 88), (208, 208, 206), (92, 92, 96))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    HOOD = {("forest", 1): (206, 172, 74), ("forest", 0): (154, 130, 92)}                         # head and throat of the collared lizard
    END = {("forest", 1): (92, 138, 92), ("desert", 1): (58, 142, 150), ("desert", 0): (134, 144, 134), ("arctic", 1): (34, 74, 110)}      # colour of the tail

    def marks(self, s, v, x, y, z):
        q = math.floor(s); m = self.male; n = vnoise(x, y, z, 4, 1)
        if self.v == "forest":                                                                  # rows of pale spots
            on = v > .34 and (q + 2 * (math.floor(v * 9) % 2)) % 4 == 0 and math.floor(v * 9) % 2 == 0
            return (-1.9 if m else -1.0) if on else (.7 if m else 1.0) if v > .5 and n > .66 else 0
        if self.v == "desert":                                                                  # pale lines from the neck to the tail
            h = v * 13; return (-2.9 if m else -1.3) if v > .40 and math.floor(h) % 3 == 0 and s > -34 else 0
        return 0

    def bars(self, bone, s, v, x, y, z):
        """what is painted over the ramp: collar, hood, wing patch, coloured tail; None = nothing"""
        K_ = (self.v, int(self.male)); W, B, _ = self.EXTRA[K_]; f = .93 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03
        if self.v == "forest":
            if bone.startswith("neck") or s > 24:
                if 33.4 < s < 35.8 or 38.0 < s < 40.2: return mul(W, f) if self.male or v > .3 else None        # the two collars
                if 35.8 <= s <= 38.0 and self.male: return mul(B, f)
                if s >= 40.2: return mul(self.HOOD[K_], f * (.90 if v > .7 else 1.08 if v < .3 else 1))
        if self.v == "arctic" and v > .30 + .06 * (vnoise(x, y, z, 4, 2) - .5) and 4 < s < 21 and v < .66: return mul(B, f)              # white flank patch over the dark coat
        if K_ in self.END and s < -12:
            t = min(1, max(0, (-s - 12) / 26)); c = self.END[K_]; r = self.ramp[2 if v > .4 else 4]
            if v < .18 and self.v != "arctic": return None
            return mul(mix(r, c, t), f * (.84 if math.floor(s) % 7 < 2 and self.v != "arctic" else 1))
        return None

    def texel(self, bone, c, face, i, j, rw, rh):
        role = c.role
        if role == "nape": return mul(mix(self.ridge, self.ramp[0], .55 if j == rh - 1 else 0), .86 if (i + j) % 2 else 1.05)
        if role in ("torso", "neck", "tail"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s, v = self.spine(bone, y, z); p = self.bars(bone, s, max(0, min(1, v)), x, y, z)
            if p is not None: return p
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; K_ = (self.v, int(self.male)); H = self.HOOD.get(K_)
        f = .93 if rnd(i // 2, j // 2, sum(map(ord, key))) < .3 else 1.03; B = (lambda t, k=1.0: mul(H, f * k * (1.12 - .08 * t))) if H else (lambda t, k=1.0: mul(T(t, .3), k)); dark = mul(H, .60) if H else mul(self.ramp[1], .95)
        if role == "jaw": return MOUTH if face == "top" else B(5)
        if role == "cheek": return MOUTH if face == "front" else B(5)
        if role in ("lid", "brow"): return dark
        if role == "ridge": return mul(mix(self.ridge, self.ramp[1], .25 if self.male else .5), 1.05 if face == "top" else .88)
        if role == "snout":
            if face == "bottom": return MOUTH
            if key == "nose" and sf and (a, j) == (0, 0): return mul(dark, .5)                                                     # nostril
            if key == "nose" and sf and a == 1 and j == 1: return mul(dark, .8)                                                    # the notch
            if key == "snout" and sf and j == 1 and a in (2, 3): return B(3, .80)                                                   # hollow before the eye
            if j == rh - 1 and face != "top": return B(5)
            return B(2 if face == "top" else 3)
        if key == "skull" and sf:                                                                                                 # top at y 2.8
            E = {(1, 1): self.eye, (2, 1): (16, 12, 11), (1, 2): mul(self.eye, .72), (2, 2): (16, 12, 11), (3, 1): mul(self.eye, .92), (3, 2): mul(self.eye, .62)}
            if (a, j) in E: return E[(a, j)]
            return dark if j == 0 or (a, j) in ((0, 1), (4, 1), (4, 2)) and not H else B(5 if j == 3 else 3)
        return B(4 if -q[1] < -1 else 2)
