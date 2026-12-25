"""InGen Genes, new dinosaur no. 45 - Heterodontosaurus tucki. Few sharp blocks; outline measured on the skeletal by S. Hartman (skeletaldrawing.com, SAM-PK-K1332, 2013, revised 2026),
used only to take measurements. 1 model pixel = 22 px of the drawing.
Identity: a small plant eater with the tusks of a boar: short high head with huge eyes and a hooked beak, long strong arms with big hands, a back full of bristles, a long low tail.
Against the Psittacosaurus: tusks, arms that almost reach the ground, slim deep body, bristles from the nape on; against the Masiakasaurus: beak, bristles, long arms.
Fact: the best skeleton is 1.2 m long and grown up, another skull belongs to an animal of about 1.75 m; two legs, tibia 30 % longer than the femur, hands as long as the upper arm with three big claws and two small fingers;
arms fit for digging up roots and opening insect nests (Santa Luca 1980, Weishampel and Witmer 1990); Early Jurassic, South Africa, dry land with a long dry season. A relative, Tianyulong, was found with long bristles from the neck to the tail.
Guess: bristles on this very animal, that it raises them, the digging out of root crops, the longer bristles and cheek bosses of the male, colours (after three animals of South Africa: Cape porcupine, aardwolf, honey badger)."""
from kit67 import *
from skin import *
import raptor as R67, hetero_head as HH
from fold import fold
SP, HIP, SCALE = "heterodontosaurus", 29.6, .183
SHUT = (0, 0, 0); SHUTX = .58; PITCH = 15
SHOW = ("walk", "run", "dig", "pluck", "display", "attack"); LABEL = dict(run="corre", dig="cava com as mãos", pluck="arranca a raiz", display="arrepia e mostra as presas", attack="golpe de presa")
INFO = dict(clade="ORNITHISCHIAN", regions=["desert"], drops=[("minecraft:bone", 0, 2), ("minecraft:leather", 0, 1)],
    parts=dict(skull=5, jaw=6, tooth=7, claw=3, spine=5, ribcage=3, pelvis=3, hindlimb=4, forelimb=5, tail=4, egg=1),
    java=["size(1.45, 0.6, 0.42, 0.88, 0.3)", "body(6, 9.5, 3)", "egg(EggSize.SMALL, 6500, 0x3A2C24, 0xE8DCC4)",
          "life(Diet.OMNIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)", "strike(4, 14)", "famousFor(SourceType.TOOTH)", "varies(0.83, 1.20)", "roots()", "rattles()"],
    pt=("Heterodontossauro", "Jurássico Inf. · Onívoro", "Pequeno, com presas de javali. Cava raízes com as mãos e invade a horta sem cerca. Acuado, arrepia as cerdas.\n\nDNA: Deserto. O dente fóssil é 3x mais provável de ser dele."),
    en=("Heterodontosaurus", "Early Jurassic · Omnivore", "Small, with the tusks of a boar. Digs up roots and raids open gardens. Cornered, it raises its bristles.\n\nDNA: Desert. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(.50, .82, .62, .18, .04, .026, 0, 3, 32), run=(.26, 1.12, .28, .34, .10, .048, 6, 1.5, 48), stalk=(.85, .78, .70, .20, .20, .006, 5, 1.5, 24),
             t=.8, tail=(1, .7, .5, .4), wave=5, strike="snap")
# z, y, up, down, half width
ST = dict(t7=(-81, 13.0, .4, .4, .4), t6=(-65, 19.3, .9, .9, .8), t5=(-54, 22.4, 1.2, 1.3, 1.0), t4=(-42.5, 24.8, 1.5, 1.6, 1.3), t3=(-31, 25.8, 1.9, 2.0, 1.6), t2=(-20, 25.9, 2.7, 2.8, 2.1), t15=(-13, 26.2, 3.5, 3.6, 2.6), t1=(-6.5, 26.3, 5.0, 5.1, 3.2),
          h1=(1, 26.4, 6.9, 7.0, 3.7), b1=(8, 26.5, 7.5, 7.6, 4.2), b2=(15.5, 26.3, 6.7, 6.8, 3.9), b3=(22, 26.0, 5.0, 5.4, 3.0))
NK = dict(n0=(20.5, 26.2, 5.2, 5.6, 3.0), n1=(26, 26.9, 3.7, 3.8, 2.5), n2=(30, 29.0, 3.5, 3.5, 2.3), n3=(33.8, 32.0, 3.6, 3.6, 2.2))
PIV = dict(body=(0, 29.6), tail_1=(-6.5, 26.8), tail_2=(-13, 26.4), tail_3=(-20, 25.9), tail_4=(-42.5, 24.8), neck_1=(21, 26.8), neck_2=(26, 27.2), neck_3=(30, 29.2), head=(34.2, 32.6))
TAIL3 = (-31, 25.8)


def build(hip=HIP):
    m = D.Model(SP, .55, shadow=.35); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 7, 4), (3.5, -3.6, 18.6), (-28, 8, 0), "torso"), *pair("ilium", (1, 4, 9), (2.8, 1.6, .4), (3, 0, -8), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .6)))
    HH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t3", "t2", "tail", o=(0, 1), wb=.9), *seg("tail_3", "tail4", "t4", "t3", "tail", o=(0, 1), wb=.92)])
    bone("tail_4", "tail_3", [c for n, a, b in (("tail5", "t5", "t4"), ("tail6", "t6", "t5"), ("tail7", "t7", "t6")) for c in rod(n, a, b)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    mane(m); return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


# bristles: twelve tufts along the back, each on a joint of its own so that they rise one after the other: bone they sit on, z, length, lean above the back
TUFTS = [("neck_3", 32.6, 5, 32), ("neck_2", 28.6, 6, 32), ("neck_1", 24.4, 7, 32), ("body", 19.6, 9, 31), ("body", 14.8, 10, 30), ("body", 9.8, 11, 29), ("body", 4.8, 11, 28), ("body", -.4, 10, 27),
         ("tail_1", -7, 9, 27), ("tail_2", -13.6, 8, 27), ("tail_3", -21, 7, 27), ("tail_3", -28.6, 6, 27)]
TOP = lambda z: interp(sorted([(s[0], s[1] + s[2]) for s in ST.values()] + [(24.6, 30.9), (27, 31.0), (29.6, 32.8), (32.4, 35.0)]), z)


def mane(m):
    for i, (par, z, L, lean) in enumerate(TUFTS):
        pz, py = PIV[par]; sl = math.degrees(math.atan2(TOP(z + 2) - TOP(z - 2), 4)) if i > 2 else (40, 34, 10)[i]
        c = []
        for k, (x, dz, dl, ro) in enumerate(((0, 1.2, 1, 0), (1.15, .2, 0, 13), (-1.15, -.3, 0, -13), (.55, -1.7, 0, 6), (-.55, -2.3, 1, -6))):
            n = L + dl - (1 if k == 3 else 0); a = math.radians(lean + (0, 5, 3, 8, -3)[k]); r = math.radians(ro)
            d = np.array([math.sin(r) * math.sin(a) * 1.4, math.sin(a), -math.cos(a)]); d /= np.linalg.norm(d)
            pm = "pm_" if k in (0, 4) and 2 < i < 11 else ""                          # the male has two long ones more in every tuft
            c.append(box(f"{pm}quill{i}_{k}", (1, 1, n + (1 if pm else 0)), np.array([x, -.7, dz]) + d * n / 2, (math.degrees(math.asin(d[1])), math.degrees(math.atan2(-d[0], -d[2])), 0), "quill", -.25))
        m.add(f"mane_{i + 1}", par, (0, TOP(z) - py, z - pz), (sl * -1, 0, 0), c)


def arm(m, s, k):
    """long and strong; the hand is as long as the upper arm: three big hooked claws, two small fingers"""
    m.add(f"{s}_arm", "body", (k * 3.3, -5.6, 20.4), (32, 0, k * 5), [box(f"{s}_upper", (3, 11, 4), (k * .1, -3.9, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -9.3, 0), (-74, 0, 0), [box(f"{s}_lower", (2, 8, 3), (0, -3.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -7.0, 0), (22, 0, 0), [
        box(f"{s}_palm", (2, 3, 4), (0, -1.0, 0), (0, 0, 0), "arm", .05),
        *[c for i, (z, a, L) in enumerate(((1.5, -16, 2), (.45, -3, 3), (-.65, 7, 3))) for c in (
            box(f"{s}_f{i}", (1, L, 1), (0, -2.3 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.06 - .01 * i),
            box(f"{s}_c{i}", (1, 2, 1), (0, -2.9 - L * math.cos(math.radians(a)), z + .2 - (L + .8) * math.sin(math.radians(a))), (a + 16, 0, 0), "claw", -.14))],
        *[box(f"{s}_f{i}", (1, L, 1), (0, -2.2 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.16) for i, z, a, L in ((3, -1.5, 20, 2), (4, -1.9, 38, 1))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.6, hip, 0), (-34, 0, 0), [
        box(f"{s}_th1", (4, 10, 8), (k * .3, -3.9, -.4), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 7, 6), (k * .4, -9.2, -.1), (-3, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -12.4, 0), (64, 0, 0), [box(f"{s}_calf", (3, 9, 4), (k * .2, -3.1, -1.0), (4, 0, 0), "thigh", -.1), box(f"{s}_shank", (2, 9, 2), (0, -9.6, -.1), (0, 0, 0), "shin", .1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14.0, 0), (-46, 0, 0), [box(f"{s}_meta", (2, 9, 2), (0, -3.3, 0), (0, 0, 0), "foot", .1), box(f"{s}_hallux", (1, 1, 2), (-k * .9, -5.0, -1.4), (-24, 0, 0), "claw", -.05)])
    t = [box(f"{s}_pad", (3, 2, 3), (0, -.5, .1), (0, 0, 0), "foot", -.05)]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * .9, 18, 5), ("4", k * .9, -18, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.9, 0), (0, ya, 0), "foot", {"3": .08, "2": .05, "4": .02}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .8) + (0, -.95, 0), (6, ya, 0), "claw", -.1)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.2, 0), (16, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h



def maker(sp):
    """busy and bold: digs with both hands in turn, throws the earth behind it, pulls roots out with the tusks; raises its bristles tuft by tuft"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    def bristle(k, t=None, amp=0, n=0):
        """k = 1: straight up; from the nape to the tail one after the other when t is given"""
        return {f"mane_{i + 1}": [RAISE * k + (0 if t is None else amp * S(n * t - .06 * i)), 0, 0] for i in range(len(TUFTS))}

    class Hetero(GL.Light):
        def attack(self):
            """ducks, thrusts forward and slashes upwards with the lower tusks; lands on tick 4"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; T = .64
            f = keyed([(0, s(0)), (.15, add(s(-.10, (-.06, .05)), n(18, 8), body(2), jaw(26), arms(10, 12, 10), tail(5), bristle(.8))), (.31, add(s(-.14, (.24, -.15)), n(20, -30), body(11), jaw(12), arms(30, 10, 24, 10), tail(-6), bristle(1))),
                       (.45, add(s(-.08, (.20, -.13)), n(-16, -34, 8, 14, 16), body(2, 3), jaw(9), arms(22, 14, 16), tail(3), bristle(1))), (.68, add(s(-.06, (-.02, .02)), n(-6, -4), body(-3), jaw(4), arms(10), tail(5), bristle(.6))), (1, s(0))])
            self.put("attack", T, lambda t: add(f(t), tail(0, 5, t)), 26, False); self.hit = .31 * T; self.digging()

        def digging(self):
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            low = add(s(-.17, (.20, -.14)), body(19), n(-6, 12), tail(-6))
            # one hand reaches out over the ground while the other rakes back under the belly; the angles of shoulder and elbow are searched for the path of the claws
            tip = lambda p: min((c[1], c[2]) for q in self.m.parts["l_hand"].cubes if q.key == "l_c1" for c in ((0, -v[1], -v[2]) for v in self.m.cube_corners("l_hand", q, {b: tuple(a) for b, a in p.items() if b != "root"}).values()))
            path = []
            for i in range(12):
                a = i / 12; back = min(1, a / .55); up = max(0.0, math.sin(math.pi * (a - .55) / .45)) if a > .55 else 0
                k = back * back * (3 - 2 * back) if a <= .55 else .5 + .5 * math.cos(math.pi * (a - .55) / .45); want = (.3 + 5.5 * up - low["root"][1], 29 - 13 * k)
                path.append(min(((tip(add(low, arms(f, 4, e, h)))[0] - want[0]) ** 2 + (tip(add(low, arms(f, 4, e, h)))[1] - want[1]) ** 2, f, e, h) for h in (30 - 44 * k,) for f in range(-30, 76, 6) for e in range(-50, 61, 10))[1:])
            for i in range(12): print("dig", i, path[i]) if "-v" in sys.argv else None

            def hand(t):
                q = (t % 1) * 12; i = int(q); a, b = path[i % 12], path[(i + 1) % 12]; return [x + (y - x) * (q - i) for x, y in zip(a, b)]

            def dig(t):
                (fa, ea, ha), (fb, eb, hb) = hand(t), hand(t + .5)
                return add(low, body(1.5 * S(2 * t), 4 * S(t), 4 * S(t)), n(2 * S(2 * t), 3 * S(2 * t), -5 * S(t), -8 * S(t)), jaw(3), arms(fa, 4, ea, ha, l=1, r=0), arms(fb, 4, eb, hb, l=0, r=1), tail(0, 6, t))
            self.put("dig", .5, dig, 24)
            # pull: sniffs into the hole, sets the tusks, tugs three times with straight legs, falls back a step with the root, throws it up and chews
            base = s(-.18, (.18, -.12)); down = add(base, self.reach(base, 44, gap=-2, jaws=20)); shut = add(down, jaw(-17)); lift = add(s(-.05, (-.04, .04)), body(-7), n(-20, 0), tail(5))
            tug = lambda y: add(shut, s(-.02, (-.05, .04)), body(-5), n(-6, 4, .3 * y, .6 * y, y), arms(26, 8, 20, 10))
            f = keyed([(0, s(0)), (.10, add(base, n(24, 10), body(10))), (.20, down), (.26, shut), (.33, tug(8)), (.38, shut), (.45, tug(-9)), (.50, shut), (.59, add(s(-.14, (-.16, .12)), body(-4), n(-14, 4), jaw(4), arms(30, 16, 24), tail(8), bristle(.5))),
                       (.67, add(lift, jaw(5))), (.71, add(lift, n(-6, -6), jaw(26))), (.76, add(lift, jaw(3))), (.92, add(lift, jaw(3))), (1, s(0))])
            self.put("pluck", 2.2, lambda t: add(f(t), jaw(9 * max(0, S(24 * t)) if .77 < t < .93 else 0), n(0, 0, 0, 3 * S(12 * t) if .77 < t < .93 else 0), tail(0, 5, 2 * t)), 66, False)

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: looks round in jerks, rubs its hands clean, shakes itself so that the bristles rattle
            look = keyed([(0, n()), (.05, n(-6, 4, 14, 24)), (.15, n(-6, 4, 14, 24)), (.17, n(-6, 4, -14, -26, 8)), (.28, n(-6, 4, -14, -26, 8)), (.31, n()), (.36, n(16, 16, 0, 0)), (.55, n(18, 16, 0, 0)), (.60, n()), (.78, n()), (.81, n(-8, 6, 10, 18, -8)), (.92, n(-8, 6, 10, 18, -8)), (1, n())])

            def idle(t):
                rub, sh = wave(t, .34, .58), wave(t, .60, .78); q = S(26 * t)
                return add(s(-.02 + .012 * S(2 * t) - .05 * sh), breathe(4 * t), look(t), arms(26 * rub + 7 * rub * q, -9 * rub, -30 * rub, 10 * rub, l=1, r=0), arms(26 * rub - 7 * rub * q, -9 * rub, -30 * rub, 10 * rub, l=0, r=1),
                           body(0, 0, 7 * sh * S(16 * t)), n(0, 0, 6 * sh * S(16 * t + .2), 8 * sh * S(16 * t + .3), 9 * sh * S(16 * t + .2)), tail(0, w, 2 * t), tail(0, 7 * sh, 16 * t), bristle(.7 * sh, t, 7 * sh, 16), jaw(4 * max(0, q) * rub))
            self.put("idle", 9.0, idle, 200)
            # call: three short grunts with a nod
            f = keyed([(0, s(0)), (.16, add(s(-.05), n(8, 6), body(4))), (.28, add(s(-.01), n(-14, -12), body(-5), tail(5))), (.82, add(s(-.01), n(-14, -12), body(-5), tail(5))), (1, s(0))])
            self.put("call", 1.4, lambda t: add(f(t), jaw(24 * max(0, S(5.5 * t)) * wave(t, .22, .86)), n(-5 * S(5.5 * t) * wave(t, .22, .86)), bristle(.3 * wave(t, .2, .9))), 44, False)
            # threat: every bristle up and rattling, mouth wide open so that all four tusks show, small steps from foot to foot, arms spread
            self.put("display", 1.6, lambda t: add(s(-.13 + .02 * S(2 * t), (.10 + .04 * S(t), -.08 - .04 * S(t))), body(4, 5 * S(t), 3 * S(t)), n(-10 + 4 * S(2 * t), 0, 5 * S(t), 9 * S(t)), jaw(36 + 4 * S(4 * t)), arms(26, 24, 8, 14), tail(5, 12, t), bristle(1, t, 5, 8)), 60)
    return Hetero(sp)


RAISE = 34


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .82; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": .02, "desert": .05, "arctic": 0}
    # three animals of South Africa. forest: Cape porcupine (dark brown, black and white quills, pale crest); desert: aardwolf (tawny with upright black bars, dark mane); tundra: honey badger (black under a silver mantle)
    RAMP = {("forest", 1): [(34, 27, 25), (50, 39, 34), (68, 52, 44), (88, 68, 56), (112, 88, 72), (146, 120, 98), (178, 152, 126)],
            ("forest", 0): [(58, 46, 39), (78, 62, 52), (98, 79, 65), (118, 97, 80), (138, 116, 96), (164, 142, 119), (188, 168, 144)],
            ("desert", 1): [(112, 76, 48), (148, 104, 66), (178, 132, 86), (200, 156, 106), (216, 178, 130), (232, 204, 164), (242, 222, 190)],
            ("desert", 0): [(118, 96, 74), (144, 119, 93), (166, 140, 111), (184, 159, 129), (200, 177, 147), (218, 199, 172), (230, 214, 191)],
            ("arctic", 1): [(28, 27, 30), (38, 36, 39), (50, 47, 49), (62, 58, 59), (76, 71, 71), (92, 86, 84), (110, 103, 100)],
            ("arctic", 0): [(60, 55, 54), (74, 68, 66), (88, 81, 78), (102, 94, 90), (118, 109, 103), (138, 128, 120), (158, 147, 138)]}
    # bristles (root, tip), eye, leg
    X = {("forest", 1): ((30, 25, 25), (240, 234, 220), (170, 98, 42), (48, 38, 35)), ("forest", 0): ((58, 46, 40), (212, 200, 178), (142, 94, 54), (72, 58, 49)),
         ("desert", 1): ((52, 36, 30), (224, 178, 118), (196, 118, 40), (74, 54, 43)), ("desert", 0): ((104, 78, 60), (212, 188, 150), (160, 108, 56), (112, 90, 70)),
         ("arctic", 1): ((176, 176, 176), (246, 245, 241), (186, 132, 60), (30, 29, 32)), ("arctic", 0): ((158, 152, 146), (222, 217, 208), (148, 112, 66), (64, 59, 58))}
    HEADC = {k: (v[0], v[2]) for k, v in X.items()}; LEG = {k: v[3] for k, v in X.items()}; EXTRA = {k: (v[0], v[1], v[2]) for k, v in X.items()}
    # cap, pale parts, snout, shade round the eye, ridge on the snout of the male
    FACE = {("forest", 1): ((42, 33, 30), (196, 172, 142), (84, 66, 56), (44, 35, 32), (150, 70, 48)), ("forest", 0): ((74, 59, 50), (192, 172, 146), (104, 84, 70), (72, 58, 49), (0, 0, 0)),
            ("desert", 1): ((96, 64, 44), (242, 224, 194), (62, 46, 39), (92, 64, 47), (74, 106, 116)), ("desert", 0): ((132, 106, 82), (228, 212, 188), (98, 78, 63), (124, 99, 77), (0, 0, 0)),
            ("arctic", 1): ((214, 213, 209), (58, 54, 55), (34, 32, 35), (30, 29, 32), (172, 128, 66)), ("arctic", 0): ((188, 182, 174), (112, 103, 98), (70, 64, 62), (68, 62, 60), (0, 0, 0))}
    BEAK = {"forest": (104, 90, 78), "desert": (120, 104, 88), "arctic": (92, 88, 88)}
    BAR = {1: (54, 38, 32), 0: (110, 84, 64)}; MANTLE = {1: (204, 203, 199), 0: (180, 173, 164)}

    def marks(self, s, v, x, y, z): return 0

    def over(self, bone, s, v, x, y, z):
        m = int(self.male); f = .93 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 4, 1) - .5
        if self.v == "forest":                                                                 # pale half collar on the throat, small light flecks on the flank
            if bone.startswith("neck") and .12 < v < .5 + .12 * n and 5 < s < 11: return mul(self.X[(self.v, m)][1], f * (.92 if m else .95))
            if .28 < v < .72 and rnd(math.floor(s / 2), math.floor(y / 2), 5) > (.86 if m else .92): return mul(self.ramp[5], f)
            return None
        if self.v == "desert":
            if bone == "tail_4" and s < -56: return mul(self.BAR[m], f)                         # black tip
            if v > .86: return mul(mix(self.BAR[m], self.ramp[1], .35), f)                      # dark line under the mane
            q = (s + 4 * n + (1 - v) * 1.6) % 7
            return mul(mix(self.BAR[m], self.ramp[1], .1 if q > .6 else .4), f) if v > .20 + .14 * n and q < (2.3 if m else 1.7) else None
        edge = .60 + .10 * n                                                                    # silver mantle with a white rim over a black animal
        if v > edge + .05: return mul(mix(self.MANTLE[m], (150, 149, 148), .35 * vnoise(x, y, z, 3, 7)), f)
        return mul((238, 237, 232) if m else (208, 202, 193), f) if v > edge - .03 else None

    def face(self, T, x, y, z, v, f, r, face, sf, cap, pale, snout, shade):
        d = math.hypot(y - 3.2, z - 10.4); tip = min(1, max(0, (z - 15.5 + 1.5 * (rnd(math.floor(y), 3, 1) - .5)) / 3)); m = int(self.male)
        if self.v == "arctic":                                                                  # the mantle runs over the crown down to the eyes
            if r == "hcrown" or v > .70 - .02 * z and z < 13: return mul(cap, f * (1.04 if face == "top" else .98))
            return mul(mix(self.ramp[2], snout, tip), f)
        if r == "hcrown" or v > .84 and z < 15: return mul(cap, f * (1.05 if face == "top" else .97))
        if sf and d < 4.0: return mul(mix(shade, T(3), .15), f)
        if y < -1.2 and z > 2: return mul(mix(pale, snout, tip * .8), f * 1.02)
        if self.v == "desert":
            if sf and z < 8 and abs((z + y * .6) % 4.5) < 1.4 and y > -1: return mul(mix(self.BAR[m], self.ramp[2], .35), f)              # short bars on the cheek
            return mix(T(interp([(0, 5), (.5, 4), (1, 3)], v)), snout, tip)
        if sf and z < 6 and y < 2: return mul(mix(pale, self.ramp[4], .5), f)                                    # pale cheek of the porcupine
        return mix(T(interp([(0, 4.2), (.5, 3), (1, 2)], v)), snout, tip)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return HH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); K_ = (self.v, m)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .93 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r == "quill":
            root, tip = self.X[K_][:2]; t = (.5 + (.5 - nz)) if face not in ("north", "south") else (1.0 if face == "south" else 0.0); t = max(0, min(1, t)); n = int(c.key.split("_")[-1])
            if self.v == "forest": return mul(tip if (t * c.d + n % 2) % 4 >= 2.2 or t > .88 else root, f)                         # banded like the quills of a porcupine
            if self.v == "desert": return mul(mix(tip, root, min(1, max(0, (t - .22) / .25))), f)                                  # tawny at the root, black outside
            return mul(mix(root, tip, min(1, t * 1.3)), f)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); p = self.over(bone, s, max(0, min(1, v)), x, y, z)
            if p is not None: return p
        out = nr[0] * (1 if x > 0 else -1)
        if r == "thigh" and out > -.5 and self.v == "desert" and (y + z * .4 + 3 * vnoise(x, y, z, 4, 1)) % 6 < (2 if m else 1.4): return mul(mix(self.BAR[m], self.ramp[2], .2), f)
        if r == "thigh" and out > -.5 and self.v == "arctic" and y > 29.2 + 2 * (vnoise(x, y, z, 3, 1) - .5): return mul(self.MANTLE[m] if y > 30.2 else (238, 237, 232) if m else (208, 202, 193), f)
        if r == "arm":
            if self.v == "desert" and "upper" in c.key and math.floor(y) % 4 == 0 and out > -.5: return mul(self.BAR[m], f)
            return mul(mix(self.ramp[3], self.LEG[K_], .35 if "upper" in c.key else .8), f * (1 if out > -.4 else .9))
        if r in ("shin", "foot"): return mul(self.LEG[K_], (1.14 if j % 2 else .93) * (.85 if face == "bottom" else 1))
        return super().texel(bone, c, face, i, j, rw, rh)
