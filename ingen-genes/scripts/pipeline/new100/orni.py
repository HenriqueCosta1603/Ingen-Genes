"""InGen Genes, new dinosaur no. 72 - Ornithomimus edmontonicus. Few sharp blocks; built on the Struthiomimus (no. 40) and changed where the two differ. 1 model pixel = 2.5 cm.
Measures: thigh 46.8 cm in an animal of 3.8 m and about 170 kg (Paul 2010), shin a fifth longer than the thigh, middle foot 38 cm (Sternberg 1933), back shorter and forearm longer than in Struthiomimus.
Identity: the runner with proven feathers: ostrich-like plumes on the tail, wings on the forearms of the grown ones only, naked legs from the middle of the thigh, a fold of skin between thigh and belly;
slender hands with three fingers of one length and long, almost straight claws; small toothless beak, very large eyes.
Fact: Alberta, 72 million years ago; plumage of three skeletons (Zelenitsky et al. 2012), the 2009 one with tail plumes, bare legs and the skin fold (van der Reest, Wolfe and Currie 2016).
Guess: all colours (after blue crane, secretary bird and snow bunting), and that it races whoever runs beside it: pronghorns do so with cars and cross in front of the one they have passed; ostriches steer and brake with their wings (Schaller 2010)."""
from kit67 import *
from skin import *
import raptor as R67, orni_head as MH
from fold import fold
SP, HIP, SCALE = "ornithomimus", 48.0, .4
SHUT = (0, 0, 0); SHUTX = .38; PITCH = 24
SHOW = ("walk", "race", "waltz"); LABEL = dict(race="aposta corrida", waltz="festeja a vitória")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:feather", 1, 4), ("minecraft:beef", 1, 3), ("minecraft:bone", 0, 2)], guide="desert",
    parts=dict(skull=3, jaw=2, claw=6, spine=5, ribcage=4, pelvis=4, hindlimb=7, forelimb=5, tail=5, feather=1, egg=1),
    java=["size(3.8, 1.8, 0.80, 0.92, 0.45)", "body(165, 17.0, 6)", "egg(EggSize.MEDIUM, 9000, 0xCFD6C4, 0x6C7A66)",
          "life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 50, Defense.FLEE)", "strike(6, 20)", "famousFor(SourceType.SKIN_FEATHER)", "noses(4.4)", "races()"],
    pt=("Ornithomimus", "Cretáceo Sup. · Onívoro", "Só o adulto tem asas. Corra perto dele e ele aposta corrida: se ganha, cruza na sua frente.\n\nDNA: Badlands. A pena fóssil é 3x mais provável de ser dele."),
    en=("Ornithomimus", "Late Cretaceous · Omnivore", "Only adults have wings. Run near one and it races you; if it wins, it cuts in front.\n\nDNA: Badlands. Fossil feathers are 3x more likely to be its own."))
CYCLE = dict(walk=(.98, .80, .62, .16, .03, .022, 0, 2.5, 34), run=(.46, 1.20, .26, .34, .07, .045, 6, 1.2, 50), stalk=(1.3, .80, .70, .18, .10, .006, 4, 2, 24),
             t=1.0, tail=(1, .6, .35, .25), wave=4, strike="kick")
# z, y, up, down, half width; 17.1 px of the drawing = 1 px
ST = dict(t7=(-84, 38.6, .6, .6, .6), t6=(-71, 43.6, .9, .9, .8), t5=(-58, 45.2, 1.2, 1.2, 1.1), t4=(-45, 44.6, 1.7, 1.7, 1.6), t3=(-32, 43.9, 3.0, 3.0, 2.3), t2=(-19.5, 44.6, 4.7, 4.8, 3.3), t1=(-7.5, 45.1, 7.0, 9.2, 4.3),
          h1=(2.6, 44.2, 9.0, 11.0, 4.7), b1=(13, 44.4, 9.3, 9.8, 5.0), b2=(22.6, 45.6, 8.2, 8.0, 4.7), b3=(31.4, 47.2, 6.0, 6.8, 3.4))
NK = dict(n0=(30, 47.8, 5.4, 6.2, 3.2), n1=(41.5, 50.2, 3.2, 3.5, 2.45), n2=(48.4, 54.2, 2.5, 2.7, 2.05), n3=(51.6, 62.6, 2.05, 2.3, 1.75), n4=(54.8, 73.0, 1.95, 2.05, 1.6))
PIV = dict(body=(0, 46.6), tail_1=(-7.5, 46), tail_2=(-19.5, 45.2), tail_3=(-32, 44.2), tail_4=(-45, 44.8), neck_1=(31.4, 48.6), neck_2=(41.5, 50.4), neck_3=(48.4, 54.4), neck_4=(51.6, 62.6), head=(55.8, 72.2))
TOPS = [(-84, 39.2), (-71, 44.5), (-58, 46.4), (-45, 46.3), (-32, 46.9), (-19.5, 49.3), (-7.5, 52.1), (2.6, 53.2), (13, 53.7), (22.6, 53.8), (31.4, 53.2), (38, 53.4), (44, 54.6), (47, 57.6)]
LOWS = [(-84, 38), (-71, 42.7), (-58, 44), (-45, 42.9), (-32, 40.9), (-19.5, 39.8), (-7.5, 35.9), (2.6, 33.2), (13, 34.6), (22.6, 37.6), (31.4, 40.4), (36.5, 44), (42, 46.5), (47.5, 49.6)]
SHAG = dict(  # bone: rows of overlapping locks of down: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 27.5, -3.0, 6, 5, 2, 10, 9, 1), ("chest", 28.5, 8.0, 4, 4, 2, 9, 11, -1)],
    neck_1=[("mane", 39.0, 32.5, 2, 4, 2, 7, 11, 1), ("beard", 38.5, 33.0, 2, 3, 2, 7, 12, -1)],
    tail_1=[("tback", -9.5, -17.0, 2, 5, 2, 9, 9, 1), ("tlow", -8.5, -16.0, 2, 4, 2, 9, 11, -1)],
    tail_2=[("tbacl", -21.0, -30.0, 2, 4, 2, 9, 9, 1)],
    tail_3=[("tbacm", -34.0, -43.0, 2, 3, 2, 8, 9, 1)],
    tail_4=[("tbacn", -47.0, -78.0, 5, 2, 1, 9, 9, 1)])
# ostrich plumes on both sides of the tail: bone: first and last z, number of pairs, length, height in half pixels, how far they hang and stand out
TRAIN = dict(tail_2=(-22, -31, 4, (13, 15), 6, (34, 28), (26, 20)), tail_3=(-33, -44, 6, (16, 17), 6, (34, 27), (24, 17)), tail_4=(-46, -81, 13, (17, 10), 5, (30, 14), (22, 9)))


def train(bone):
    pz, py = PIV[bone]; z0, z1, N, L, h, hang, out = TRAIN[bone]; o = []
    for i in range(N):
        q = i / (N - 1); z = z0 + (z1 - z0) * q; mix_ = lambda p: p[0] + (p[1] - p[0]) * q; y = interp(LOWS, z) * .6 + interp(TOPS, z) * .4; w = interp(sorted((v[0], v[4]) for v in ST.values()), z)      # noqa: E731
        for s, k in (("l", 1), ("r", -1)): o += plume(f"{s}_{bone}_pl{i}", (k * (w * .75 + .1 * (i % 2)), y - py, z - pz), mix_(L) + (1.5 if i % 2 else 0), (1, h), (-mix_(hang) - (6 if i % 2 else 0), -k * mix_(out) * (1 if i % 2 else .62), 0), "plume", n=i)
    return o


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
        *pair("shoulder", (2, 5, 14), (4.0, .6, 24.6), (24, 7, 0), "torso"), *pair("web", (1, 9, 8), (4.3, -8.6, 7.5), (38, 0, 4), "web"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *shag("neck_1")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1, 1)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1, .6)))
    MH.add(m, "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2), diag=1), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *shag("tail_2")])
    m.add("train_2", "tail_2", (0, 0, 0), (0, 0, 0), train("tail_2"))
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *shag("tail_3")])
    m.add("train_3", "tail_3", (0, 0, 0), (0, 0, 0), train("tail_3"))
    bone("tail_4", "tail_3", [*[c for n, a, b in (("tail4", "t5", "t4"), ("tail5", "t6", "t5"), ("tail6", "t7", "t6")) for c in rod(n, a, b)], *shag("tail_4")])
    m.add("train_4", "tail_4", (0, 0, 0), (0, 0, 0), train("tail_4"))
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
    """very slim; forearm almost as long as the upper arm, the fingers of one length with long, hardly curved claws; the feathers sit on bones of their own (the young have none)"""
    m.add(f"{s}_arm", "body", (k * 4.3, -5.0, 29.8), (54, 0, k * 2), [box(f"{s}_upper", (3, 11, 4), (0, -4.8, 0), (0, 0, 0), "arm"), box(f"{s}_tuft", (2, 7, 5), (k * .8, -3.6, -.9), (10, 0, 0), "covert", -.06)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -10.8, 0), (-96, 0, 0), [box(f"{s}_lower", (2, 12, 2), (0, -5.0, 0), (0, 0, 0), "arm", .08)])
    m.add(f"{s}_wing", f"{s}_forearm", (0, 0, 0), (0, 0, 0), [box(f"{s}_cov1", (1, 10, 7), (k * 1.25, -4.4, -2.6), (28, 0, 0), "covert"), box(f"{s}_cov2", (1, 6, 6), (k * 1.45, -2.4, -4.6), (34, 0, 0), "covert", -.05),
        *[c for i, L in enumerate((13, 15, 16.5, 17.5, 18, 18, 17, 15.5, 13.5, 11)) for c in plume(f"{s}_sec{i}", (k * (1.05 - .08 * i), .4 - 1.16 * i, -.8), L, (1, 5), (57 - 3.1 * i, k * (2 + .4 * i), 0), "remex", n=i)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -10.8, 0), (28, 0, 0), [box(f"{s}_palm", (2, 5, 2), (0, -1.9, 0), (0, 0, 0), "hand", -.04),
        *[c for i, (x, z, a, L, C) in enumerate(((-.8, .7, -9, 4, 4), (.05, .05, 0, 4, 4), (.85, -.7, 6, 4, 4))) for c in (
            box(f"{s}_f{i}", (1, L + 1, 1), (k * x, -3.8 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "hand", (.02, .06, .0)[i]),
            box(f"{s}_c{i}", (1, C, 1), (k * x, -4.3 - (L + C / 2) * math.cos(math.radians(a)), z + .1 - (L + C / 2) * math.sin(math.radians(a))), (a + 4, 0, 0), "claw", (-.1, -.12, -.15)[i]))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 3.8, hip, 0), (-42, 0, 0), [
        box(f"{s}_th1", (5, 15, 13), (k * .6, -3.2, -.6), (5, 0, 0), "thigh", .05), box(f"{s}_th2", (4, 9, 9), (k * .5, -12.6, -.1), (-3, 0, 0), "bare"), box(f"{s}_th3", (3, 9, 5), (k * .5, -11.4, -3.8), (14, 0, 0), "thigh", -.08)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -18.6, 0), (78, 0, 0), [box(f"{s}_calf", (4, 11, 7), (k * .2, -4.0, -.9), (4, 0, 0), "bare", -.1), box(f"{s}_calf2", (3, 7, 5), (k * .15, -10.4, -.4), (5, 0, 0), "bare", -.06), box(f"{s}_shank", (2, 11, 3), (0, -16.9, 0), (0, 0, 0), "shin", .05)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -22.4, 0), (-54, 0, 0), [box(f"{s}_hock", (3, 3, 4), (0, -.1, -.2), (0, 0, 0), "foot", -.05), box(f"{s}_meta", (2, 15, 3), (0, -7.4, 0), (0, 0, 0), "foot", -.12)])
    t = [box(f"{s}_pad", (3, 2, 4), (0, -.7, .1), (0, 0, 0), "foot", .05)]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 1.1, 17, 5), ("4", k * 1.1, -17, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.2])
        t += [box(f"{s}_toe{n}", (2 if n == "3" else 1, 1, L), o + d * (L / 2) + (0, -.9, 0), (0, ya, 0), "foot", {"3": .08, "2": .05, "4": .02}[n]), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + 1.0) + (0, -.95, 0), (4, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -14.6, 0), (18, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a runner: long easy strides, head level; kicks forward like an ostrich; opens the wings in a race and dances when it has won"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed, root
    from gait57 import step
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Orni(GL.Light):
        def wings(self, l=0, r=0, sweep=0, turn=0):
            """opens the fan of the forearm away from the body"""
            return {"l_wing": [sweep, turn, l], "r_wing": [sweep, -turn, -r]}

        def attack(self):
            super().attack(); self.race(); self.waltz()

        def race(self):
            """the run with both wings half open: they steer and balance (ostriches do so, Schaller 2010); neck stretched, now and then a look to the side at the rival is left to the head of the entity"""
            T, H = .46, self.H; v = 1.20 / .26 * H

            def pose(t):
                r = (-.07 + .045 * math.cos(4 * math.pi * (t - .02))) * H; b = S(2 * t)
                return add(root(r), body(7 + 1.4 * b, 0, 2.5 * S(t)), step(self.L, t % 1, 1.20 * H, .26, .34 * H, r, 50, curl=self.curl, toes=self.toes * .7), step(self.R, (t + .5) % 1, 1.20 * H, .26, .34 * H, r, 50, curl=self.curl, toes=self.toes * .7),
                           self.neck(20 - 3 * b, -16 + 2 * b, 0, 0, -2 * S(t)), jaw(7), self.tail(5 + 2 * b, 3, t),
                           self.arms(14, 52 + 9 * b, 40, 12, l=1, r=0), self.arms(14, 52 - 9 * b, 40, 12, l=0, r=1), self.wings(14 + 4 * b, 14 - 4 * b, 6))
            self.put("race", T, pose, 24); self.speed["race"] = v * self.px / T

        def waltz(self):
            """the winner: high steps on the spot with the wings thrown up and the plumes of the tail spread; the entity turns round once meanwhile (young ostriches waltz like this)"""
            n, arms = self.neck, self.arms

            def pose(t):
                q = 4 * t; l, r = max(0, S(q)), max(0, -S(q)); y = -.03 * self.H + .02 * self.H * abs(S(q)); hop = lambda leg, k: leg.solve(leg.z0 + .10 * k * self.H, leg.y0 + .22 * k * self.H, -10 + 34 * k, 50 * k, y)      # noqa: E731
                return add(root(y), body(-15, 3 * S(q), 5 * S(q)), hop(self.L, l), hop(self.R, r), n(-14 + 6 * S(2 * t), 20, 12 * S(q), 8 * S(q), 8 * S(q)), jaw(12 + 10 * max(0, S(8 * t))), self.tail(20, 12, 2 * t),
                           arms(34 + 10 * S(8 * t), 84 + 14 * S(8 * t), 52, 6), self.wings(4, 4, 4, 72))
            self.put("waltz", 3.0, pose, 72)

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
            self.put("display", 1.5, lambda t: add(s(.0, (.04 * S(t), -.04 * S(t))), body(-13, 5 * S(t)), n(-4 + 4 * S(2 * t), 14, 6 * S(t), 10 * S(t)), jaw(24 + 5 * S(3 * t)), arms(26, 76 + 8 * S(2 * t), 58, 10), self.wings(4, 4, 0, 72), tail(10, 14, t)), 40)
    return Orni(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .82; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": 0, "desert": .02, "arctic": .02}
    # forest: sunbittern, barred and dull until it opens the wings; desert: secretary bird, grey with black wings and thighs and a bare orange face; tundra: snow bunting, white with a black mantle and black wing tips
    RAMP = {("forest", 1): [(66, 58, 48), (88, 78, 62), (112, 98, 78), (138, 112, 82), (168, 134, 98), (200, 178, 146), (222, 208, 182)],
            ("forest", 0): [(78, 72, 64), (100, 92, 80), (122, 112, 97), (144, 126, 104), (166, 146, 122), (194, 178, 154), (212, 200, 180)],
            ("desert", 1): [(118, 126, 136), (140, 148, 157), (160, 167, 174), (178, 184, 189), (194, 198, 201), (208, 210, 211), (220, 221, 220)],
            ("desert", 0): [(120, 114, 108), (142, 134, 126), (162, 153, 144), (180, 171, 161), (195, 187, 177), (208, 201, 192), (218, 212, 204)],
            ("arctic", 1): [(38, 38, 44), (44, 44, 50), (232, 233, 234), (240, 241, 241), (244, 244, 242), (238, 237, 234), (230, 228, 224)],
            ("arctic", 0): [(96, 88, 82), (124, 114, 105), (206, 200, 193), (220, 216, 210), (228, 225, 220), (224, 221, 215), (216, 212, 205)]}
    # ridge, eye; wing feather, its tip, bare leg
    X = {("forest", 1): ((46, 41, 38), (178, 50, 36), (190, 178, 152), (92, 84, 72), (206, 124, 58)), ("forest", 0): ((64, 58, 53), (156, 74, 52), (176, 164, 142), (100, 92, 82), (170, 118, 74)),
         ("desert", 1): ((42, 42, 48), (122, 82, 50), (44, 44, 50), (28, 28, 33), (206, 158, 138)), ("desert", 0): ((70, 65, 63), (118, 86, 60), (74, 68, 66), (54, 50, 50), (182, 146, 128)),
         ("arctic", 1): ((34, 34, 40), (92, 60, 40), (242, 242, 240), (36, 36, 42), (58, 57, 62)), ("arctic", 0): ((92, 84, 78), (96, 68, 48), (224, 220, 214), (92, 85, 80), (80, 76, 76))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # ring round the eye, face, crown, horn, tip of the horn
    FACE = {("forest", 1): ((40, 36, 35), (48, 43, 41), (36, 33, 33), (216, 134, 58), (62, 50, 42)), ("forest", 0): ((66, 60, 56), (76, 69, 64), (62, 57, 53), (186, 130, 78), (80, 68, 58)),
            ("desert", 1): ((226, 128, 54), (222, 104, 44), (150, 156, 162), (142, 156, 172), (66, 72, 82)), ("desert", 0): ((198, 136, 86), (190, 118, 72), (150, 142, 133), (146, 148, 152), (78, 78, 82)),
            ("arctic", 1): ((226, 226, 224), (242, 242, 240), (238, 238, 236), (44, 43, 48), (30, 30, 35)), ("arctic", 0): ((206, 190, 172), (222, 212, 200), (172, 122, 82), (166, 146, 104), (96, 82, 62))}

    def over(self, bone, s, v, x, y, z, nk, lock):
        """what is painted over the ramp; nk = share of the way up the neck, below 0 on the trunk; None = nothing"""
        m = int(self.male); W, B, _ = self.EXTRA[(self.v, m)]; f = .95 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 5, 1) - .5
        if self.v == "forest":
            if nk > .80: return mul(self.ridge, f)                                                # the black hood ends in a point down the nape
            if nk > .50 and v > .74: return mul(self.ridge, f)
            if nk > -.05: return mul(mix(self.ramp[3], (150, 84, 50) if m else (138, 100, 76), .62), (.80 if math.floor(y * 1.4 + abs(x) * .6) % 3 == 0 else 1.04) * f)   # rusty neck, finely barred
            if v < .20: return None
            w = math.floor(s + 1.4 * math.sin(y * .8) + (y - 44) * .35) % 4                        # wavy cross bars
            return mul(self.ridge, f) if w == 0 and rnd(math.floor(s / 4), math.floor(y / 2), 3) > .14 else mul(self.ramp[4], f) if w == 2 and v > .5 else None
        if self.v == "desert":
            if s < -40 and math.floor(-s / 7) % 2 == 0 and v > .3: return mul(self.ridge, f)        # two bars on the tail
            if nk > .1 and v < .35: return mul(self.ramp[6], f)
            return None
        if s < -50: return mul(self.ridge if m else self.ramp[1], f)
        if nk > -.14 + .2 * n: return mul(self.ramp[4] if m else mix(self.ramp[3], self.FACE[(self.v, m)][2], .55 if v > .55 else .1), f)
        if v > .58 + .16 * n: return mul(self.ramp[1] if (math.floor(s / 2) + math.floor(abs(x))) % 3 else mix(self.ramp[1], self.ramp[3], .30 if m else .55), f)   # mantle with pale fringes
        return mul(self.ramp[4], f)

    def neckpos(self, bone, y, z):
        """share of the way up the neck; a little below 0 on the breast"""
        if bone.startswith("neck"): return (self.spine(bone, y, z)[0] - NK["n0"][0]) / 40
        return (z - 31.4) / 40 if bone == "body" else -9

    def quill(self, c, nz, n):
        """a wing feather from the root to the tip"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); left = c.d - 1 - row; q = row / c.d
        if self.v == "forest":                                                                    # the sun: cream, gold, chestnut between black lines, grey tips
            gold, red = ((226, 166, 62), (164, 72, 36)) if self.male else ((200, 160, 96), (146, 92, 62))
            col = W if q < .30 else gold if q < .46 else self.ridge if q < .52 else red if q < .72 else self.ridge if q < .78 else B if row % 4 else W
        elif self.v == "desert": col = W if left > 2 else mix(W, self.ramp[6], .55)
        else: col = B if q > (.45 if n < 5 else .62) else W
        return mul(col, .86 if n % 2 else 1.06 if (row + n) % 3 == 0 else 1)

    def frond(self, c, face, nx, ny, nz, i, j, rh):
        """a tail plume: soft barbs, the end cut out unevenly"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; h = sum(map(ord, c.key[1:])); row = math.floor((1 - nz) * c.d); left = c.d - 1 - row; k = j if face in ("east", "west") else 0
        if face == "back" or left < round(3.4 * rnd(h, k, 9)) or (face in ("east", "west") and j == rh - 1 and rnd(h, row // 2, 4) < .45): return None
        if self.v == "forest": col = self.ridge if row % 6 in (4, 5) else mix(self.ramp[2], self.ramp[4], .5) if left > 4 else self.ramp[6]
        elif self.v == "desert": col = self.ramp[6] if left < 4 else self.ridge if left < 10 else self.ramp[1]
        else: col = self.ridge if row < 7 and self.male else self.ramp[4] if left > 5 or not self.male else self.ridge if j == 0 else self.ramp[4]
        return mul(col, .88 if (row + j) % 3 == 0 else 1.05 if (row - j) % 4 == 0 else 1)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "pm_quills"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r == "remex": return self.quill(c, nz, min(c.h - 1, math.floor((1 - ny) * c.h)))
        if r == "plume": return self.frond(c, face, nx, ny, nz, i, j, rh)
        if r == "web": return mul(mix(skin, self.ramp[3], .3), f)
        if r == "covert": return mul(mix(self.ramp[2], W if self.v != "desert" else self.ramp[4], min(1, .3 + (1 - nz))), .86 if j % 3 == 2 else 1.0 if (i + j) % 2 else 1.05)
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
            if self.v == "desert": return mul(self.ridge if j > rh * .30 + 3.5 * rnd(i // 2, 3, 5) or c.key[-1] == "3" else self.ramp[1], f)                                         # black breeches
            p = self.over(bone, z, .5, x, y, z, -9, False) if self.v == "forest" and out > -.5 else self.ramp[4] if self.v == "arctic" else None
            return p if p is not None else mul(self.ramp[2 if out > -.5 else 3], f)
        return super().texel(bone, c, face, i, j, rw, rh)
