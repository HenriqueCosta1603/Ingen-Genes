"""InGen Genes, new dinosaur no. 75 - Homalocephale. Few sharp blocks; head sculpted on its own (homalo_head.py).
Outline measured on the skeletal of the closest relative, Prenocephale prenes (S. Hartman, skeletaldrawing.com), only to take measurements, at the 1.8 m given for the one skeleton of Homalocephale. 1 model pixel = 1.25 cm.
Identity: flat, thick, rough skull roof like a table top with knobs along the edge and no dome; big round eyes; very broad hips and root of the tail; long legs with a long shin; tiny arms; stiff tail in a basket of bony tendons.
Against the Pachycephalosaurus: a third of the length, no dome, no spikes.
Fact: Nemegt Formation of Mongolia, about 70 million years ago; described by Maryanska and Osmolska in 1974 on a skull and skeleton without neck and arms; some took it for a young Prenocephale (Longrich et al. 2010),
young ones of that animal with round domes speak against it (Evans et al. 2018). Hypothesis: two of them pushed head against head as the marine iguana does.
Guess: arms and neck (after the relative), the herd, pushing carts, the thicker roof of the male, the colours (after three animals that live in Asia: yellow-throated marten, Pallas's sandgrouse, red-breasted goose)."""
from kit67 import *
from skin import *
import raptor as R67, homalo_head as HH
from fold import fold
SP, HIP, SCALE = "homalocephale", 31.7, .2
SHUT = (0, 0, 0); SHUTX = .62; PITCH = 24
LENS, LIFT = 40, 1.15
SHOW = ("walk", "lock", "shove"); LABEL = dict(walk="anda", run="corre", lock="mede força testa com testa", shove="empurra com a testa chata", attack="cabeçada")
INFO = dict(clade="ORNITHISCHIAN", regions=["desert"], drops=[("minecraft:bone", 0, 2), ("minecraft:leather", 0, 1), ("minecraft:beef", 1, 1)], guide="desert",
    parts=dict(skull=7, jaw=3, tooth=4, claw=2, spine=5, ribcage=3, pelvis=7, hindlimb=6, forelimb=1, tail=6, egg=2),
    java=["size(1.8, 0.65, 0.45, 0.85, 0.35)", "body(45, 11.0, 4)", "egg(EggSize.SMALL, 6500, 0xC9A878, 0x5A4636)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 45, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "locks(0.55)", "shoves(0.56)", "noses(1.75)"],
    pt=("Homalocéfalo", "Cretáceo Sup. · Herbívoro", "Mede força testa com testa. Sente num carrinho nos trilhos: ele empurra você e termina com uma cabeçada.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Homalocephale", "Late Cretaceous · Herbivore", "Rivals push head to head. Sit in a minecart on rails: it pushes you along and ends with a butt.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.62, .82, .62, .18, .05, .026, 0, 3, 32), run=(.32, 1.12, .28, .34, .09, .046, 6, 1.6, 48), stalk=(.95, .78, .70, .18, .16, .006, 5, 1.5, 24),
             t=.85, tail=(1, .45, .25, .2), wave=4, strike="ram")
# z, y, up, down, half width
ST = dict(t7=(-93, 20.4, .5, .5, .5), t6=(-76, 21.1, 1.0, 1.0, .9), t5=(-57, 21.9, 1.8, 1.8, 1.6), t4=(-42, 22.9, 2.6, 2.6, 2.4), t3=(-30.5, 24.8, 3.6, 3.7, 3.4), t2=(-19, 27.0, 5.3, 5.4, 5.0), t1=(-7.5, 27.1, 7.7, 8.3, 6.6),
          h1=(1.5, 26.8, 8.5, 9.0, 6.9), b1=(10, 27.2, 8.6, 8.9, 6.1), b2=(17.5, 27.9, 7.9, 8.1, 5.3), b3=(24, 28.7, 6.0, 6.6, 3.9))
NK = dict(n0=(22.5, 28.9, 6.1, 6.4, 4.0), n1=(28.6, 30.1, 4.3, 4.6, 3.1), n2=(33.4, 33.0, 3.6, 3.8, 2.7), n3=(37.0, 37.0, 3.3, 3.4, 2.5))
PIV = dict(body=(0, 31.7), tail_1=(-7.5, 28.6), tail_2=(-19, 27.4), tail_3=(-30.5, 25.0), tail_4=(-42, 22.9), neck_1=(23, 30.0), neck_2=(28.6, 30.6), neck_3=(33.4, 33.2), head=(37.6, 38.0))


def build(hip=HIP):
    m = D.Model(SP, 1.25, shadow=.45); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1), diag=1), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0), diag=1),
        *pair("shoulder", (1, 7, 4), (4.3, -4.2, 20.0), (-26, 9, 0), "torso"), *pair("ilium", (1, 4, 13), (5.6, 1.7, .5), (-3, 0, 24), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .8)))
    HH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2.6), ot=1, diag=1))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1), wb=.85))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1), wb=.9))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.95), *[c for n, a, b in (("tail5", "t6", "t5"), ("tail6", "t7", "t6")) for c in rod(n, a, b)]])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def arm(m, s, k):
    """tiny: five fingers in the relative's hand, the outer two only stumps"""
    m.add(f"{s}_arm", "body", (k * 4.1, -8.0, 21.2), (30, 0, k * 4), [box(f"{s}_upper", (2, 7, 3), (k * .1, -2.6, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -5.8, 0), (-52, 0, 0), [box(f"{s}_lower", (2, 6, 2), (0, -2.2, 0), (0, 0, 0), "arm", -.1)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.9, 0), (18, 0, 0), [
        box(f"{s}_palm", (1, 2, 3), (0, -.7, 0), (0, 0, 0), "arm", .05),
        *[c for i, (z, a, L) in enumerate(((1.1, -22, 1), (.1, -3, 2), (-.9, 14, 1))) for c in (
            box(f"{s}_f{i}", (1, L, 1), (0, -1.5 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.08 - .01 * i),
            box(f"{s}_c{i}", (1, 1, 1), (0, -1.8 - L * math.cos(math.radians(a)), z - (L + .3) * math.sin(math.radians(a))), (a + 10, 0, 0), "claw", -.16))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 4.5, hip, 0), (-32, 0, 0), [
        box(f"{s}_th1", (5, 11, 10), (k * .7, -4.6, -.8), (4, 0, 0), "thigh"), box(f"{s}_th2", (4, 7, 7), (k * .5, -10.4, -.1), (-3, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.1, 0), (60, 0, 0), [box(f"{s}_calf", (3, 9, 5), (k * .2, -3.2, -.9), (4, 0, 0), "thigh", .1), box(f"{s}_shank", (2, 9, 3), (k * .1, -10.3, -.1), (0, 0, 0), "shin", .1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14.5, 0), (-44, 0, 0), [box(f"{s}_meta", (3, 9, 2), (0, -3.4, 0), (0, 0, 0), "foot", -.05), box(f"{s}_hallux", (1, 1, 2), (-k * 1.1, -6.0, -1.4), (-40, 0, 0), "foot", -.1)])
    t = [box(f"{s}_pad", (3, 2, 3), (0, -.9, .1), (0, 0, 0), "foot", -.05)]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 1.2, 17, 4), ("4", k * 1.2, -17, 4)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 2, L), o + d * (L / 2) + (0, -.95, 0), (0, ya, 0), "foot", {"3": .16, "2": .06, "4": .02}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .7) + (0, -1.35, 0), (4, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.1, 0), (16, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a small ram: springy steps, jerky looks round, and every quarrel is settled with the top of the head"""
    import copy
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Homalo(GL.Light):
        def gait(self, name):
            super().gait(name)
            if name != "run": return
            a = copy.deepcopy(self.A["run"])                                                      # "shove": the same strides behind a load, table of the skull straight ahead, back low, tail held up against it
            for b, e in {"body": (3, 0, 0), "neck_1": (6, 0, 0), "neck_2": (8, 0, 0), "neck_3": (6, 0, 0), "head": (34, 0, 0), "tail_1": (-3, 0, 0), "tail_2": (-4, 0, 0)}.items():
                r = a["bones"].setdefault(b, {}).setdefault("rotation", {"0.0": [0, 0, 0]})
                for v in r.values(): v[:] = [round(p + q, 2) for p, q in zip(v, e)]
            self.A["shove"] = a; self.speed["shove"] = self.speed["run"]

        def attack(self):
            """gathers itself, two quick steps, the flat roof goes in from below and throws up"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            f = keyed([(0, s(0)), (.16, add(s(-.07, (-.10, .06)), body(-4), n(-12, 14), arms(-6))), (.33, add(s(-.09, (.18, -.14)), body(14), n(46, 12), arms(-16), tail(-8))), (.42, add(s(-.08, (.18, -.14)), body(11), n(42, 14), arms(-14), tail(-6))),
                       (.54, add(s(-.02, (.10, -.08)), body(-8), n(-10, -8), arms(4), tail(7))), (.72, add(s(-.03), n(-4, 6, 0, 10, 10))), (1, s(0))])
            self.put("attack", .85, lambda t: add(f(t), self.tail(0, 4, t)), 28, False); self.hit = .33 * .85

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(t)), {"neck_1": [-.8 * S(t), 0, 0]})                                               # noqa: E731
            # idle: looks round, scrapes the edge of its roof along the shin of a raised foot, sniffs
            look = keyed([(0, n()), (.05, n(-8, 6, 14, 24)), (.16, n(-8, 6, 14, 24)), (.19, n(-6, 6, -14, -26)), (.30, n(-6, 6, -14, -26)), (.35, n()), (.42, n(26, 18, 8, 10, 24)), (.58, n(26, 18, 8, 10, 24)), (.64, n()), (.76, n(16, 8)), (.90, n(16, 8)), (1, n())])

            def idle(t):
                q = wave(t, .40, .60); return add(s(-.015 + .010 * S(2 * t)), breathe(4 * t), look(t), {"head": [7 * q * S(18 * t), 0, 0]}, tail(0, w, 2 * t), jaw(4 * max(0, S(16 * t)) if .77 < t < .89 else 0))
            self.put("idle", 9.0, idle, 160)
            # call: a dry click of the beak and a short bleat, twice
            f = keyed([(0, s(0)), (.16, add(s(-.03), n(8, 6), body(3))), (.30, add(s(0), n(-14, -8), body(-6))), (.82, add(s(0), n(-14, -8), body(-6))), (1, s(0))])
            self.put("call", 1.2, lambda t: add(f(t), jaw(20 * max(0, S(3.5 * t)) * wave(t, .22, .90)), n(-5 * S(3.5 * t) * wave(t, .22, .90))), 36, False)
            # display (loop of 64 ticks): broadside of the roof: nods slowly so that the table shines, treads, sways the broad hips
            self.put("display", 3.2, lambda t: add(s(-.03, (.05 * S(2 * t), -.05 * S(2 * t))), body(5 + 2 * S(2 * t), 7 * S(t)), n(20 + 12 * S(2 * t), 18 + 10 * S(2 * t), 10 * S(t), 12 * S(t + .05), 8 * S(t)), arms(8), jaw(4), tail(8, 13, 2 * t)), 64)

            # lock / lockb (loops of 48 ticks, DinoLockGoal): roof against roof; legs braced behind, treading in turn, the push runs through the back
            def lock(t, b):
                p = S(2 * t + b); step = .045 * S(4 * t + b)
                return add(s(-.13 - .012 * p, (-.13 + step, -.20 - step)), body(15 + 2.5 * p, 3 * S(t + b), 2 * S(t + b)), n(43 - 3 * p, 21, 5 * S(t + b), 4 * S(t + b), 7 * S(t + b)), arms(-12 + 4 * p), jaw(3 + 3 * max(0, p)), tail(2 - 4 * p, 7, 2 * t + b))
            self.put("lock", 2.4, lambda t: lock(t, 0), 48); self.put("lockb", 2.4, lambda t: lock(t, .5), 48)
            # contest without a lock (only looked at): one blow
            self.put("headbutt", 1.0, keyed([(0, s(0)), (.24, add(s(-.05, (-.10, .08)), body(-6), n(-10, 18))), (.38, add(s(-.12, (.18, -.14)), body(15), n(45, 14), arms(-16), tail(-8))), (.62, add(s(-.09, (.12, -.10)), body(9), n(34, 12, 0, 0, -8), arms(-8))), (1, s(0))]), 26, False)
    return Homalo(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .80; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    TONE = [(0, 6), (.16, 5.8), (.24, 5.0), (.34, 3.8), (.50, 3.1), (.72, 2.6), (.88, 1.8), (1, 1.4)]
    LOW = {"forest": .02, "desert": .14, "arctic": .02}
    # three animals that live in Asia. forest: yellow-throated marten (golden throat and shoulders that darken to a black tail, black cap, white chin); desert: Pallas's sandgrouse (sand with black
    # crescents on the back, grey breast with a fine barred line, black patch on the belly, orange face); tundra: red-breasted goose (black, chestnut breast and cheek with white edges, white line on the flank)
    RAMP = {("forest", 1): [(34, 24, 22), (66, 42, 30), (104, 66, 38), (142, 94, 50), (176, 124, 66), (214, 166, 92), (236, 200, 128)],
            ("forest", 0): [(48, 38, 32), (78, 58, 44), (106, 80, 58), (132, 102, 74), (156, 124, 92), (186, 154, 116), (208, 180, 142)],
            ("desert", 1): [(92, 66, 42), (136, 102, 66), (170, 132, 88), (194, 156, 108), (212, 178, 130), (228, 200, 158), (240, 220, 186)],
            ("desert", 0): [(104, 82, 60), (138, 112, 82), (164, 136, 102), (184, 156, 120), (200, 174, 140), (218, 196, 164), (230, 212, 184)],
            ("arctic", 1): [(20, 20, 24), (30, 30, 35), (40, 40, 46), (52, 51, 58), (70, 68, 74), (200, 200, 200), (240, 240, 236)],
            ("arctic", 0): [(46, 45, 48), (60, 58, 62), (74, 72, 75), (90, 87, 90), (110, 106, 108), (194, 191, 187), (222, 219, 213)]}
    # eye, leg, dark mark, pale mark, throat
    X = {("forest", 1): ((150, 92, 44), (38, 28, 26), (30, 22, 22), (246, 240, 224), (240, 176, 40)), ("forest", 0): ((128, 88, 52), (58, 46, 40), (52, 42, 38), (226, 216, 198), (206, 164, 88)),
         ("desert", 1): ((140, 92, 48), (216, 190, 150), (44, 34, 30), (244, 232, 208), (226, 132, 48)), ("desert", 0): ((126, 90, 54), (204, 180, 146), (84, 66, 52), (232, 216, 190), (206, 156, 92)),
         ("arctic", 1): ((120, 76, 44), (34, 33, 38), (22, 22, 26), (246, 246, 242), (162, 62, 32)), ("arctic", 0): ((112, 80, 54), (62, 60, 63), (50, 48, 52), (224, 221, 215), (150, 98, 74))}
    HEADC = {k: (v[2], v[0]) for k, v in X.items()}; EXTRA = {k: (v[2], v[3], v[1]) for k, v in X.items()}
    # roof, pale parts, snout, shade round the eye
    FACE = {("forest", 1): ((38, 28, 27), (246, 240, 224), (52, 38, 34), (30, 22, 22)), ("forest", 0): ((66, 52, 45), (226, 216, 198), (82, 65, 55), (56, 45, 40)),
            ("desert", 1): ((190, 154, 108), (240, 224, 194), (206, 172, 124), (150, 96, 56)), ("desert", 0): ((172, 144, 108), (228, 210, 180), (186, 158, 122), (138, 108, 78)),
            ("arctic", 1): ((28, 28, 33), (246, 246, 242), (30, 30, 35), (24, 24, 28)), ("arctic", 0): ((62, 60, 64), (224, 221, 215), (68, 66, 69), (54, 52, 55))}
    BEAK = {"forest": (66, 56, 52), "desert": (116, 98, 82), "arctic": (52, 50, 54)}

    def marks(self, s, v, x, y, z): return 0

    def over(self, bone, s, v, x, y, z):
        m = int(self.male); _, _, dark, pale, throat = self.X[(self.v, m)]; f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .72 else 1.03; n = vnoise(x, y, z, 5, 1) - .5
        nk, tl = bone.startswith("neck"), bone.startswith("tail")
        if self.v == "forest":
            if nk and v > .74 + .10 * n: return mul(dark, f)                                          # the black cap runs down the nape
            if nk or bone == "body" and z > 19 + 3 * n + 5 * (v - .3): return mul(mix(throat, pale, .55 if nk and s > 31 and v < .28 else .08 + .2 * max(0, .4 - v)), f)
            if tl: return mul(mix(self.ramp[1], dark, min(1, max(0, (-6 - s + 6 * n) / 22))), f * (1.05 if v > .7 else 1))
            q = min(1, max(0, (z + 8) / 26)) + .12 * n                                                  # golden shoulders, dark rump
            t = 1.0 + 3.6 * q + (.7 if v < .3 else 0) - (.5 if v > .8 else 0); i = min(5, max(0, int(t))); return mul(mix(self.ramp[i], self.ramp[i + 1], t - i), f)
        if self.v == "desert":
            if nk: return mul(mix(throat, self.ramp[4], .25 + .5 * (v > .6)), f) if s > 32 or v > .7 and s > 28 else mul(mix((176, 168, 158), self.ramp[4], .25 if m else .6), f)
            if bone == "body":
                if z > 19: return mul(mix((176, 168, 158), self.ramp[4], .25 if m else .6), f)              # grey breast
                if 16.4 < z <= 19 and v < .8: return mul(dark if math.floor(z * 1.5 + y * .5) % 2 and m else pale, f)      # barred line across the breast
                if v < .27 + .05 * n and -4 < z < 11: return mul(dark, f)                                  # the black patch on the belly
            if v > .52 and s < 17:                                                                          # crescents on the back and the tail
                r = math.floor((s + 60) / 3.2); c = (s + 60) / 3.2 - r; u = (v * 9 + abs(x) * .25 + (r % 2) * .5) % 1
                if c < .42 and u < (.62 if m else .5): return mul(mix(dark, self.ramp[2], .05 if m else .35), f)
            return None
        if nk or bone == "body" and z > 16:
            e = 16 + 2.2 * (v - .4) + .8 * n; w = nk and v > .62 + .06 * n
            if bone == "body" and z < e + 1.6: return mul(pale, f) if v < .78 else mul(self.ramp[1], f)
            if w: return mul(dark, f)
            if nk and .56 + .06 * n < v: return mul(pale, f)
            return mul(throat, f)
        if bone == "body" and .40 < v < .50 + .05 * n and -9 < z < 13: return mul(pale, f)
        if (tl or z < -5) and v < .36 + .05 * n and s > -30: return mul(pale, f)                          # white under the tail
        if v < .42: return mul(self.ramp[1], f)
        return None

    def face(self, T, x, y, z, v, f, r, face, sf, cap, pale, snout, shade):
        m = int(self.male); d = math.hypot(y - 3.4, z - 10.4); throat = self.X[(self.v, m)][4]
        if r == "hcrown": return mul(cap, f)
        if self.v == "forest":
            if y < .4 - .10 * max(0, z - 12): return mul(pale, f)                                         # white lips and chin
            return mul(mix(cap, snout, min(1, max(0, (z - 8) / 10))), f)
        if self.v == "desert":
            if d < 3.9 and sf: return mul(mix(shade, cap, .35), f)
            if y < 3.6 and z < 13: return mul(mix(throat, cap, .1 if m else .4), f)
            return mul(mix(snout, throat, .35 if y < 2 else 0), f)
        if sf and z < 7.2 and -3.4 < y < 5.2:                                                              # chestnut cheek in a white frame
            return mul(throat if 0 < z < 5.8 and -2.4 < y < 4.0 else pale, f)
        if sf and 14.6 < z < 18.6 and y > -1.8: return mul(pale, f)                                        # white patch before the eye
        return mul(cap if y > 1 else snout, f)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return HH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); _, legc, dark, pale, _ = self.X[(self.v, m)]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03; out = nr[0] * (1 if x > 0 else -1)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.over(bone, s, v, x, y, z)
            if bone in ("tail_2", "tail_3", "tail_4") and .3 < v < .9 and (math.floor(s * 1.1) + math.floor(y * 1.3) * 2) % 5 == 0:     # the tendons show through as a faint net
                return mul(p if p is not None else self.tone(2.4, c, face, i, j, x, y, z, .5), .84)
            if p is not None: return p
        if r == "thigh":
            if self.v == "forest": return mul(mix(self.ramp[1 if out > -.5 else 0], legc, min(1, max(0, (24 - y) / 12))), f)
            if self.v == "desert" and out < -.5: return mul(pale, f)
            t = 3.0 - .8 * min(1, max(0, (y - 20) / 13)) + (.8 if out < -.5 and self.v != "arctic" else 0)
            return self.tone(t, c, face, i, j, x, y, z, .7)
        if r == "arm": return mul(mix(self.ramp[3], legc, .3 if "upper" in c.key else .8), f * (1 if out > -.4 else .9))
        if r in ("shin", "foot"): return mul(legc, (1.06 if j % 2 else .96) * (.85 if face == "bottom" else 1))
        return super().texel(bone, c, face, i, j, rw, rh)
