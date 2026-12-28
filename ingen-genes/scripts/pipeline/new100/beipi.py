"""InGen Genes, new dinosaur no. 93 - Beipiaosaurus inexpectus. Few sharp blocks; two-legged frame of the Anzu (no. 82), all sections measured anew. Head sculpted on its own (beipi_head.py).
Built from the bones of the type specimen and its table of measurements (Xu, Tang and Wang 1999; Liao, Zanno, Wang and Xu 2021): thigh 27.6 cm, shin 27.1, middle foot bone 10.6, neck vertebrae 4.6 each and about ten of them,
back 3.7 to 4.5, more than thirty in the tail, the longest finger 27 cm with its claw of 8.6: 2.2 m from beak to tail. 1 model pixel = 2 cm.
Identity: the small cousin of the Therizinosaurus: a coat of soft down out of which long stiff single bristles stand, a large narrow head on a neck that is short for the family, long arms with three curved claws,
feet with THREE toes on the ground, a tail that ends in a blunt stump with a small tuft instead of a fan.
Against the Therizinosaurus: a quarter as long, slim, short neck, long tail, three toes instead of four, short curved claws; against the Anzu: no crest, no wings, teeth in the cheek.
Fact: Yixian Formation, Liaoning, about 125 million years ago; cool forest by lakes, about 10 degrees over the year; bristles 10 to 15 cm long on head, neck, trunk and tail (Xu et al. 2009), hairs of 4 to 7 cm on the tail tip;
round pigment grains in the neck, so brown (Li et al. 2014); flakes of dandruff in the coat (McNamara et al. 2018).
Inferred: plant eater from its teeth, belly and the hips of its relatives; hatchlings of the family came from ground nests in groups.
Guess: the colours other than brown (emu, houbara bustard, willow ptarmigan), and that it rakes up litter into heaps the way the malleefowl does for its mound."""
from kit67 import *
from skin import *
import raptor as R67, beipi_head as MH
from fold import fold
SP, HIP, SCALE = "beipiaosaurus", 28.0, .32
SHUT = (0, 0, 0); SHUTX = .42; PITCH = 14
LENS, LIFT = 42, 1.12
SHOW = ("walk", "rake", "heap"); LABEL = dict(rake="junta folhas com as garras", heap="põe na composteira e aperta", display="abre os braços e ameaça", attack="golpe de garras", run="corre")
INFO = dict(clade="THEROPOD", regions=["snowy_plains"], drops=[("minecraft:feather", 1, 4), ("minecraft:bone", 0, 2), ("minecraft:bone_meal", 0, 2)], guide="forest",
    parts=dict(jaw=5, tooth=5, claw=6, spine=4, ribcage=3, pelvis=3, hindlimb=5, forelimb=6, tail=5, skin_feather=7, egg=1),
    java=["size(2.2, 1.15, 0.62, 0.90, 0.30)", "body(40, 7.0, 5)", "egg(EggSize.SMALL, 7000, 0x5A3E28, 0xD8C49A)",
          "life(Diet.HERBIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 40, 34, Defense.STAND)", "strike(8, 22)", "famousFor(SourceType.SKIN_FEATHER)", "composts()", "warns()"],
    pt=("Beipiaossauro", "Cretáceo Inf. · Herbívoro", "Primo pequeno do Terizinossauro. Junta mudas, sementes e folhas do chão e enche a composteira.\n\nDNA: Tundra. O fóssil de pena é 3x mais provável de ser dele."),
    en=("Beipiaosaurus", "Early Cretaceous · Herbivore", "Small cousin of Therizinosaurus. Rakes up saplings, seeds and leaves and fills the composter.\n\nDNA: Tundra. Fossil feathers are 3x more likely to be its own."))
CYCLE = dict(walk=(.86, .78, .62, .16, .03, .022, 0, 4, 28), run=(.44, 1.10, .36, .30, .07, .035, 6, 2, 42), stalk=(1.3, .74, .72, .18, .08, .006, 3, 2, 22),
             t=1.0, tail=(1, .7, .5, .35), wave=5, strike="clamp")
# z, y, up, down, half width; the hip joint is at 28
ST = dict(t5=(-50, 24.6, .8, .8, .8), t4=(-39, 26.2, 1.4, 1.5, 1.3), t3=(-28, 27.3, 2.0, 2.3, 1.9), t2=(-16, 27.8, 2.9, 3.7, 2.8), t1=(-6.5, 28.0, 4.5, 6.6, 4.0),
          h1=(1.5, 28.2, 5.5, 9.4, 5.0), b1=(10.5, 29.0, 5.7, 9.6, 5.4), b2=(18.5, 30.6, 5.1, 7.8, 4.8), b3=(24.5, 32.6, 4.0, 5.4, 3.7))
NK = dict(n0=(23.2, 33.6, 3.5, 4.9, 3.3), n1=(30.0, 37.0, 2.6, 3.0, 2.4), n2=(33.8, 42.0, 2.1, 2.3, 2.0), n3=(36.2, 46.8, 1.9, 2.0, 1.8), n4=(39.0, 50.6, 1.7, 1.9, 1.6))
PIV = dict(body=(0, 28), tail_1=(-6.5, 28.6), tail_2=(-16, 28), tail_3=(-28, 27.4), tail_4=(-39, 26.3), neck_1=(24.2, 34.2), neck_2=(30.0, 37.2), neck_3=(33.8, 42.0), neck_4=(36.2, 46.8), head=(39.4, 50.4))
TOPS = [(q[0], q[1] + q[2]) for q in sorted(ST.values())] + [(30, 39.0), (33, 41)]
LOWS = [(q[0], q[1] - q[3]) for q in sorted(ST.values())] + [(29.5, 32.6), (34, 37)]
SHAG = dict(  # bone: rows of overlapping locks of down: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 22.0, -4.0, 6, 6, 2, 8, 9, 1), ("chest", 23.0, 6.0, 4, 5, 2, 7, 11, -1)],
    neck_1=[("mane", 28.5, 25.0, 2, 4, 2, 6, 12, 1), ("beard", 29.0, 25.5, 2, 4, 2, 6, 13, -1)],
    tail_1=[("tback", -7.5, -14.0, 2, 5, 2, 8, 9, 1), ("tlow", -7.5, -14.0, 2, 4, 2, 8, 10, -1)],
    tail_2=[("tbacl", -17.5, -25.0, 2, 4, 1, 9, 9, 1), ("tlox", -17.5, -25.0, 2, 3, 2, 9, 10, -1)],
    tail_3=[("tbacm", -29.5, -36.0, 2, 3, 1, 8, 9, 1), ("tloy", -29.5, -36.0, 2, 2, 1, 8, 10, -1)])
QUILL = dict(  # bone: first and last z, number, length, lift of the tip: the long single bristles, half a pixel thick
    body=(21.0, -4.0, 12, 7.0, 20), neck_1=(29.0, 25.0, 4, 6.0, 26), tail_1=(-8.0, -15.0, 4, 7.0, 18), tail_2=(-17.5, -26.0, 5, 6.5, 17), tail_3=(-29.5, -38.0, 5, 5.5, 16))
SEED = 293


def quills(bone):
    """in two or three irregular rows along the back, each leaning outwards a little"""
    pz, py = PIV[bone]; z0, z1, N, L, lift = QUILL[bone]; out = []; W = [(q[0], q[4]) for q in sorted(ST.values())] + [(31, 2.4)]
    for i in range(N):
        z = z0 + (z1 - z0) * i / (N - 1); g = lambda q: rnd(i * 5 + SEED, q, sum(map(ord, bone))); k = (-1, 1, 0)[i % 3]; f = lambda q: interp(TOPS, q)                                  # noqa: E731
        sl = math.degrees(math.atan2(f(z + 3) - f(z - 3), 6)); x = k * interp(W, z) * (.42 + .22 * g(1)); y = f(z) - .35 * abs(x) * .6; l = L * (.82 + .36 * g(2))
        R = ry(math.radians(k * (10 + 12 * g(3)))) @ rx(math.radians(-sl + lift + 9 * g(4))); c = np.array([x, y - py + .1, z - pz]) + R @ np.array([0, 0, -l / 2 + .8])
        out += fine([box(f"q_{bone}{i}", (1, 1, l * 2), tuple(v * 2 for v in c), euler(R), "ebff", -.06 - .1 * g(5))], 2)
    return out


def build(hip=HIP):
    m = D.Model(SP, 2.4, shadow=.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    breast = seg("body", "breast", "b2", "b3", "torso", o=(1, 0), diag=1)
    for c in breast: c.inflate -= .07                                                                       # not in one plane with the chest
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1), diag=1), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1), diag=1), *breast,
        *pair("shoulder", (2, 5, 9), (4.2, 1.4, 18.6), (24, 8, 0), "torso"), *shag("body"), *quills("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *shag("neck_1"), *quills("neck_1")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)), *nape("neck_2", "n1", "n2", 3)])
    bone("neck_3", "neck_2", [*seg("neck_3", "neck3", "n2", "n3", "neck", o=(1, 1)), *nape("neck_3", "n2", "n3", 3)])
    bone("neck_4", "neck_3", [*seg("neck_4", "neck4", "n3", "n4", "neck", o=(1, 1)), *nape("neck_4", "n3", "n4", 2)])
    MH.add(m, "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2), diag=1), *shag("tail_1"), *quills("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *shag("tail_2"), *quills("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *shag("tail_3"), *quills("tail_3")])
    pz, py = PIV["tail_4"]
    bone("tail_4", "tail_3", [*rod("tail4", "t5", "t4"), box("stump", (2, 2, 2), (0, ST["t5"][1] - py, ST["t5"][0] - pz - .4), (-10, 0, 0), "tail", .12),                       # five fused vertebrae, no fan
        *[c for i, (x, a, L) in enumerate(((0, 8, 4.5), (.6, -4, 4), (-.6, -6, 4), (.3, 20, 3.5), (-.4, -20, 3.5)))
          for c in fine([box(f"tuft{i}", (1, 1, L * 2), (x * 2, (ST["t5"][1] - py) * 2 + a * .06, (ST["t5"][0] - pz - 1.2 - L / 2) * 2), (a, x * 16, 0), "ebff", -.05 - .03 * i)], 2)]])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def nape(bone, a, b, N):
    """bristles behind the upright neck"""
    pz, py = PIV[bone]; A, B = NK[a], NK[b]; t = math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])); out = []
    for i in range(N):
        u = (i + .4) / N; g = lambda q: rnd(i * 5 + SEED, q, sum(map(ord, bone))); L = 5.0 + 1.4 * g(1); up = A[2] + (B[2] - A[2]) * u; k = (0, 1, -1)[i % 3]                                 # noqa: E731
        c = np.array([k * .8, A[1] + (B[1] - A[1]) * u - py, A[0] + (B[0] - A[0]) * u - pz]); n = np.array([0, math.cos(math.radians(t)), -math.sin(math.radians(t))]); c = c + n * (up - .2)
        R = ry(math.radians(k * 14)) @ rx(math.radians(-t + 24 + 8 * g(2)));  c = c + R @ np.array([0, 0, -L / 2 + .6])
        out += fine([box(f"q_{bone}{i}", (1, 1, L * 2), tuple(v * 2 for v in c), euler(R), "ebff", -.06 - .1 * g(5))], 2)
    return out


def rod(key, a, b):
    """thin end of the tail"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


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
    """as long as the leg; the middle claw is the largest, all three curved; hair hangs from the elbow and the forearm, no wing"""
    m.add(f"{s}_arm", "body", (k * 4.4, .4, 21.4), (46, 0, k * 4), [box(f"{s}_upper", (3, 10, 4), (0, -4.4, 0), (0, 0, 0), "arm"), box(f"{s}_tuft", (3, 7, 5), (k * .4, -3.6, -1.0), (12, 0, 0), "lock", -.06)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -9.4, 0), (-92, 0, 0), [box(f"{s}_lower", (3, 9, 3), (0, -3.8, 0), (0, 0, 0), "arm", -.1),
        *[box(f"{s}_hair{i}", (1, 5, 2), (k * (.9 - .9 * i), -1.6 - 1.9 * i, -1.7), (34 - 4 * i, k * 6, 0), "lock", .04 - .06 * i) for i in range(3)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -8.2, 0), (24, 0, 0), [box(f"{s}_palm", (2, 5, 3), (0, -1.8, 0), (0, 0, 0), "hand", .06),
        *[c for i, (x, z, a, L, C) in enumerate(((-.7, 1.2, -20, 3, 3), (.1, .1, -2, 5, 4), (.7, -1.0, 9, 4, 3))) for c in (
            box(f"{s}_f{i}", (1, L + 1, 1), (k * x, -3.6 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "hand", (.16, .22, .12)[i]),
            box(f"{s}_c{i}", (1, C, 2), (k * x, -3.8 - (L + C / 2 - .3) * math.cos(math.radians(a)), z - (L + C / 2 - .3) * math.sin(math.radians(a))), (a + 12, 0, 0), "claw", -.12),
            box(f"{s}_t{i}", (1, 2, 1), (k * x, -3.8 - (L + C + .3) * math.cos(math.radians(a + 5)), z - .5 - (L + C + .3) * math.sin(math.radians(a + 5))), (a + 34, 0, 0), "claw", -.16))]])
    if s == "r": m.add("gift", "r_hand", (0, -8.4, 1.6), (0, 0, 0), [])                                            # what hangs on its claws


def leg(m, s, k, hip):
    """thigh 13.8, shin 13.6, middle foot 5.3 and short: no runner"""
    m.add(f"{s}_thigh", None, (k * 3.9, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (5, 11, 10), (k * .7, -2.4, -.4), (5, 0, 0), "thigh", .05), box(f"{s}_th2", (4, 8, 8), (k * .5, -9.0, -.1), (-3, 0, 0), "thigh"), box(f"{s}_th3", (3, 8, 4), (k * .5, -7.8, -3.6), (14, 0, 0), "thigh", -.08)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -13.8, 0), (66, 0, 0), [box(f"{s}_calf", (4, 9, 6), (k * .1, -2.8, -.8), (5, 0, 0), "thigh", -.1), box(f"{s}_calf2", (3, 5, 4), (k * .1, -7.8, -.5), (6, 0, 0), "thigh", -.06), box(f"{s}_shank", (2, 6, 3), (0, -10.8, 0), (0, 0, 0), "shin", .1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -13.6, 0), (-48, 0, 0), [box(f"{s}_hock", (3, 3, 4), (0, -.1, -.1), (0, 0, 0), "foot", -.05), box(f"{s}_meta", (3, 6, 2), (0, -3.0, 0), (0, 0, 0), "foot", .04)])
    t = [box(f"{s}_pad", (3, 2, 4), (0, -1.0, .1), (0, 0, 0), "foot", .05)]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 1.1, 22, 5), ("4", k * 1.1, -22, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.2])
        t += [box(f"{s}_toe{n}", (1 if n != "3" else 2, 2, L), o + d * (L / 2) + (0, -1.1, 0), (0, ya, 0), "foot", {"3": -.10, "2": .16, "4": .12}[n]), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + 1.0) + (0, -1.3, 0), (10, ya, 0), "claw", .02)]
    t += [box(f"{s}_hallux", (1, 1, 4), (-k * 1.7, 1.2, .2), (-20, k * 30, 0), "claw", .04)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -5.6, 0), (18, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """waddles a little; rakes litter towards itself hand over hand, carries a bunch on its claws, drops it on a heap and pats it down"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed, root
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Beipi(GL.Light):
        def attack(self):                                                               # one sweep with each hand, the first lands on tick 8
            s, n, arms = self.stand, self.neck, self.arms
            f = keyed([(0, s(0)), (.18, add(s(-.03, (-.05, .06)), body(-13, -9), n(-6, 10, 8, 8), jaw(18), arms(74, 50, 52, -30, .45, 1), self.tail(6))),
                 (.35, add(s(-.09, (.10, -.10)), body(9, 12), n(4, 0, -6, -8), jaw(22), arms(66, -12, 58, -6, .5, 1), self.tail(-4))),
                 (.47, add(s(-.07, (.06, -.06)), body(-4, 9), n(-4, 8, -8, -8), jaw(20), arms(74, 50, 52, -30, 1, .3), self.tail(3))),
                 (.62, add(s(-.09, (-.08, .10)), body(9, -12), n(4, 0, 6, 8), jaw(20), arms(66, -12, 58, -6, 1, .4), self.tail(-4))), (1, s(0))])
            self.put("attack", 1.15, lambda t: add(f(t), self.tail(0, 6, t)), 32, False); self.hit = .35 * 1.15

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(2 * t)), {"neck_1": [-.8 * S(2 * t), 0, 0]})                                          # noqa: E731
            look = keyed([(0, n()), (.05, n(-6, 8, 12, 24)), (.15, n(-6, 8, 12, 24)), (.19, n(-6, 8, -14, -30)), (.29, n(-6, 8, -14, -30)), (.35, n()), (.43, n(24, 26, 60, 54)), (.60, n(24, 26, 60, 54)), (.67, n()), (.74, n(8, 4)), (.86, n(8, 4)), (.91, n(-6, 6, 8, 14)), (.97, n(-6, 6, 8, 14)), (1, n())])

            def idle(t):
                p = 1 if .44 < t < .59 else 0; q = wave(t, .71, .86); b = S(26 * t)                       # looks round, nibbles the coat, shakes until the dandruff flies
                return add(s(-.01 + .008 * S(3 * t) - .02 * q), breathe(4 * t), look(t), n(4 * p * S(26 * t), 5 * p * S(26 * t)), jaw(6 * p * max(0, S(26 * t))), body(0, 0, 5 * q * b), n(0, 0, 0, 0, -8 * q * b),
                           tail(3 * q, w + 9 * q * S(14 * t), 3 * t), arms(2 * S(2 * t), 6 * p, 0, 0, 1, 0), arms(4 * q * b, 12 * q, 8 * q))
            self.put("idle", 11.0, idle, 220)
            # threat: tall, arms wide open, claws spread, treads from foot to foot
            self.put("display", 2.2, lambda t: add(s(.0, (.04 * S(t), -.04 * S(t))), body(-13, 4 * S(t)), n(2 + 4 * S(2 * t), 10, 6 * S(t), 9 * S(t)), jaw(22 + 5 * S(3 * t)), arms(48 + 5 * S(2 * t), 66 + 8 * S(2 * t), 54, -36 + 12 * S(4 * t)), tail(8, 12, t)), 44)
            # "rake": head low over the leaves, the hands reach out and draw them in, one after the other; leans from side to side
            LOW = add(s(-.17, (.12, -.10)), body(19), n(30, -30))

            def rake(t):
                a = lambda u: (30 + 34 * S(u), 7 + 7 * S(u + .25), 34 + 34 * S(u + .06), 20 * S(u - .22))                                  # noqa: E731
                return add(LOW, body(1.2 * S(2 * t), 3.5 * S(t), 3 * S(t + .1)), n(2.5 * S(2 * t + .1), 0, 6 * S(t), 8 * S(t)), arms(*a(t), 1, 0), arms(*a(t + .5), 0, 1), tail(-7, 9, t), jaw(3))
            self.put("rake", 1.5, rake, 40)
            # "heap": holds the bunch out over the heap or the composter, opens the claws (tick 10), pats twice with both hands, looks, steps back
            T = 44.0; out = add(s(-.05, (.06, -.04)), body(8), n(16, 2))
            bd = keyed([(0, s(0)), (7 / T, out), (34 / T, out), (1, s(0))])
            ar = keyed([(0, arms()), (7 / T, arms(58, 8, 62, 4)), (10 / T, arms(58, 14, 62, -34)), (15 / T, arms(72, 6, 58, -10)), (19 / T, arms(48, 4, 50, -20)), (23 / T, arms(74, 6, 60, -8)), (27 / T, arms(48, 4, 50, -20)), (31 / T, arms(60, 8, 50, 0)), (1, arms())])
            beat = lambda t: max(0, *(1 - abs(t * T - h) / 3 for h in (19, 27)))                                                      # noqa: E731
            self.put("heap", T / 20, lambda t: add(bd(t), ar(t), body(3.5 * beat(t)), n(3 * beat(t), 0, 0, 10 * wave(t, 30 / T, 40 / T)), tail(3 * beat(t), 5, 2 * t)), 44, False)
    return Beipi(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    """forest: brown like the emu and as its pigment grains say, pale bristles; desert: the houbara bustard (sand with fine dark lines, white belly, black and white bristles down the neck; the hen without them);
    tundra: the willow ptarmigan in spring (chestnut head and neck on a white body; the hen barred brown and white)"""
    HIPV = .82; HIP = 28; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": 0, "desert": 0, "arctic": 0}
    RAMP = {("forest", 1): [(44, 32, 25), (68, 48, 35), (88, 62, 44), (108, 78, 55), (130, 97, 70), (154, 120, 90), (180, 148, 116)],
            ("forest", 0): [(48, 42, 36), (70, 60, 50), (86, 74, 61), (102, 89, 74), (121, 107, 90), (144, 130, 111), (168, 154, 134)],
            ("desert", 1): [(72, 56, 40), (134, 104, 70), (164, 132, 92), (184, 152, 110), (203, 173, 131), (226, 206, 174), (243, 234, 216)],
            ("desert", 0): [(92, 74, 54), (136, 112, 82), (157, 131, 98), (174, 149, 114), (191, 167, 133), (212, 193, 163), (230, 216, 192)],
            ("arctic", 1): [(74, 38, 24), (150, 150, 152), (186, 188, 190), (211, 212, 212), (228, 229, 228), (239, 239, 237), (247, 247, 244)],
            ("arctic", 0): [(76, 54, 38), (112, 84, 58), (142, 114, 84), (172, 148, 118), (200, 184, 160), (224, 215, 200), (240, 236, 226)]}
    # neck, eye; bristle, its tip, bare leg
    X = {("forest", 1): ((104, 64, 42), (150, 92, 40), (176, 146, 106), (214, 192, 152), (104, 90, 76)), ("forest", 0): ((104, 88, 72), (138, 92, 50), (142, 124, 100), (176, 160, 134), (108, 98, 86)),
         ("desert", 1): ((206, 186, 154), (196, 146, 60), (34, 30, 28), (242, 236, 222), (156, 142, 112)), ("desert", 0): ((186, 164, 130), (172, 130, 66), (134, 110, 80), (214, 198, 170), (150, 136, 110)),
         ("arctic", 1): ((128, 62, 34), (92, 58, 36), (232, 232, 228), (166, 92, 56), (196, 192, 184)), ("arctic", 0): ((158, 126, 92), (100, 68, 44), (120, 92, 64), (226, 218, 204), (178, 170, 156))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # ring round the eye, face, crown, horn of the tip, cheek and throat
    FACE = {("forest", 1): ((66, 52, 44), (96, 70, 51), (58, 40, 29), (62, 56, 50), (128, 100, 76)), ("forest", 0): ((80, 70, 60), (108, 92, 76), (76, 65, 54), (74, 68, 60), (136, 120, 100)),
            ("desert", 1): ((140, 120, 92), (190, 168, 134), (150, 122, 86), (92, 84, 72), (228, 216, 194)), ("desert", 0): ((132, 112, 86), (180, 156, 122), (146, 120, 88), (96, 86, 72), (208, 190, 160)),
            ("arctic", 1): ((104, 62, 42), (134, 68, 40), (106, 50, 28), (56, 50, 46), (158, 92, 60)), ("arctic", 0): ((120, 94, 70), (164, 134, 100), (120, 92, 64), (72, 64, 56), (202, 184, 156))}

    def neckpos(self, bone, y, z):
        if bone.startswith("neck"): return (self.spine(bone, y, z)[0] - NK["n0"][0]) / 24
        return (z - 24.5) / 24 if bone == "body" else -9

    def over(self, bone, s, v, x, y, z, nk, lock):
        """the whole pattern; nk = share of the way up the neck, below 0 on the trunk"""
        m = self.male; f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 6, 1) - .5; R = self.ramp
        if self.v == "forest":
            q = (s + 1.4 * abs(x) + 300) % 4
            c = R[1 if q < 1 else 4 if v > .5 and q > 3.2 and m else 2 if v > .62 else 3 if v > .34 else 4]
            if nk > -.05 + .12 * n: c = mix(c, self.ridge, .62)
            return mul(c, f)
        if self.v == "desert":
            if v < .30 + .12 * n: return mul(R[6 if m else 5], f)                                                                # white below
            if nk > .02: return mul(mix(self.ridge, R[5], .5 * (1 - v)), f * (.92 if math.floor(y * .8) % 3 == 0 else 1.02))
            q = (s + 1.6 * math.sin(y * .9 + x * 1.3) + 300) % 4.4; return mul(R[1] if q < .9 else R[4] if q > 3.3 else R[3], f)          # wavy dark lines
        if m:
            e = .06 + .16 * n
            if nk > e: return mul(mix(self.ridge, R[0], .5 if (math.floor(y) + math.floor(abs(x))) % 3 == 0 else .1), f)              # chestnut to the breast
            if nk > e - .16 and (math.floor(y * 1.1) + math.floor(z)) % 3 == 0: return mul(self.ridge, 1.05)                       # and a ragged edge of single brown feathers
            return mul(R[5 if v > .4 else 4] if (s + abs(x) + 300) % 4 > 1 else R[3], f)
        if v < .28 + .1 * n: return mul(R[6], f)
        q = (s + 1.2 * (math.floor(y + abs(x)) % 2) + 300) % 3.6; return mul(R[1] if q < 1.1 else R[4] if q > 2.6 else R[3], f)               # barred like dead grass and snow

    def bristle(self, c, nz, a, b):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; u = 1 - nz                                                              # root dark, tip pale
        if self.v == "desert" and self.male: return B if (sum(map(ord, c.key)) % 2) else W                                         # white ones among black ones
        return mix(mix(self.ramp[2], W, min(1, u * 2.4)), B, max(0, u * 2 - 1))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r == "ebff": return self.bristle(c, nz, j, i)
        if r in ("lock", "lockdown", "torso", "neck", "tail"):
            limb = bone[2:] in ("arm", "forearm")
            s, v = (z, .6) if limb else self.spine(bone, y, z); v = max(0, min(1, v))
            if r != "torso" and not limb and r[:4] == "lock": v = .93 if r == "lock" else .06
            t = self.over(bone, s, v, x, y if abs(nr[1]) < .75 else x + 41, z, -9 if limb else self.neckpos(bone, y, z), r[:4] == "lock")
            return mul(t, .88 if (i if face in ("top", "bottom") else j) % 2 else 1.07) if r[:4] == "lock" else t                  # strands: every other line a shade darker
        if r in ("shin", "foot", "hand"): return mul(skin, (1.10 if j % 2 else .95) * (.85 if face == "bottom" else 1) * (1 if (i // 2 + j // 2) % 3 else .95))
        if r == "arm": return mul(self.ramp[3 if self.v != "arctic" or not self.male else 4], f)
        if r == "thigh":
            out = nr[0] * (1 if x > 0 else -1)
            if bone.endswith("shin") and j >= rh - 1 and face not in ("top", "bottom") and i % 2: return mul(skin, .95)                 # the down ends in a fringe
            return mul(self.over(bone, z, .6 if y > 20 else .42, x, y, z, -9, False), .82 if out < -.5 else 1)
        return super().texel(bone, c, face, i, j, rw, rh)
