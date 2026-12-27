"""InGen Genes, new dinosaur no. 79 - Eoraptor lunensis. Few sharp blocks; outline measured on the skeletal by S. Hartman (skeletaldrawing.com, PVSJ 512, 2012, revised 2022), used only to take measurements.
1 model pixel = 22 px of the drawing. Head in its own file (eorap_head.py).
Identity: one of the very first dinosaurs, small and plain: a light head with huge eyes on a slim neck, a long low body on two legs, arms half as long as the legs, five fingers of which three have claws, a thin tail longer than the rest.
Against the Heterodontosaurus: no beak, no tusks, no bristles, slim neck, short arms; against the Herrerasaurus: a third of the length, small pointed head instead of the long box; against the Coelophysis: short neck, small head.
Fact: Ischigualasto, San Juan, Argentina, about 231 million years ago; 1.2 to 1.3 m, up to 10 kg, thigh 152 mm, shin 157 mm; ran on its toes; teeth of two kinds, so it ate meat and plants; first taken for a theropod, later for
an early relative of the long-necked giants (Sereno et al. 1993, 2013).
Guess: that it digs and smells out old bones for a player, that it hops and calls when it has found something, colours (after three animals of Argentina: Molina's hog-nosed skunk, burrowing owl, rufous-collared sparrow)."""
from kit67 import *
from skin import *
import raptor as R67, hetero as HT, eorap_head as HH
from fold import fold
SP, HIP, SCALE = "eoraptor", 25.5, .192
SHUT = (0, 0, 0); SHUTX = .5; PITCH = 13
SHOW = ("walk", "dig", "hail"); LABEL = dict(run="corre", dig="cava com as mãos", hail="achou! pula e chama", track="segue o cheiro", attack="mordida")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 0, 1), ("minecraft:leather", 0, 1)],
    parts=dict(skull=6, jaw=6, tooth=5, claw=4, spine=5, ribcage=3, pelvis=4, hindlimb=5, forelimb=5, tail=4, egg=1),
    java=["size(1.3, 0.55, 0.4, 0.9, 0.18)", "body(6, 10.5, 2)", "egg(EggSize.SMALL, 6000, 0x6E5A48, 0xE6DCC8)",
          "life(Diet.OMNIVORE, Social.PACK, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)", "strike(4, 12)", "famousFor(SourceType.BONE)", "varies(0.85, 1.15)", "unearths(0.24)"],
    pt=("Eoraptor", "Triássico Superior · Onívoro", "Um dos primeiros dinossauros. Mostre um pincel: ele fareja um fóssil enterrado, leva você até lá e diz a profundidade.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Eoraptor", "Late Triassic · Omnivore", "One of the first dinosaurs. Show it a brush: it smells out a buried fossil, leads you there and tells how deep.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.46, .84, .62, .18, .05, .028, 0, 3.5, 32), run=(.24, 1.14, .30, .34, .10, .05, 7, 2, 50), stalk=(.8, .78, .70, .20, .18, .006, 5, 2, 24),
             t=.7, tail=(1, .8, .6, .5), wave=6, strike="snap")
# z, y, up, down, half width
ST = dict(t7=(-67, 17.9, .4, .4, .4), t6=(-58, 21.5, .65, .65, .6), t5=(-48.9, 23.8, .95, .95, .85), t4=(-39.8, 24.9, 1.15, 1.15, 1.05), t3=(-30.7, 25.4, 1.4, 1.6, 1.3), t2=(-21.6, 25.5, 1.7, 2.5, 1.7), t15=(-14, 25.4, 2.2, 3.6, 2.1), t1=(-7, 25.2, 2.9, 5.0, 2.6),
          h1=(0, 24.9, 3.7, 6.2, 3.1), b1=(8.5, 24.2, 4.8, 6.3, 3.6), b2=(15, 24.1, 4.7, 5.6, 3.4), b3=(20, 24.4, 3.8, 4.4, 2.7))
NK = dict(n0=(18.8, 24.9, 3.5, 4.2, 2.7), n1=(23.9, 26.7, 2.3, 2.5, 1.9), n2=(27.4, 28.6, 1.9, 2.0, 1.55), n3=(31.8, 30.3, 2.0, 2.0, 1.5))
PIV = dict(body=(0, 25.5), tail_1=(-6.5, 25.4), tail_2=(-14, 25.4), tail_3=(-21.6, 25.5), tail_4=(-39.8, 24.9), neck_1=(19.6, 25.2), neck_2=(23.9, 26.8), neck_3=(27.4, 28.7), head=(32.3, 30.3))


def build(hip=HIP):
    m = D.Model(SP, .5, shadow=.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 6, 4), (2.9, -2.6, 17.6), (-30, 8, 0), "torso"), *pair("ilium", (1, 3, 8), (2.4, .8, .2), (4, 0, -10), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .6)))
    HH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t3", "t2", "tail", o=(0, 1), wb=.9), *seg("tail_3", "tail4", "t4", "t3", "tail", o=(0, 1), wb=.92)])
    bone("tail_4", "tail_3", [c for n, a, b in (("tail5", "t5", "t4"), ("tail6", "t6", "t5"), ("tail7", "t7", "t6")) for c in rod(n, a, b)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def arm(m, s, k):
    """half as long as the leg: three clawed fingers, the outer two only stubs"""
    m.add(f"{s}_arm", "body", (k * 2.7, -3.4, 18.6), (44, 0, k * 5), [box(f"{s}_upper", (2, 7, 3), (k * .1, -2.5, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -5.9, 0), (-70, 0, 0), [box(f"{s}_lower", (2, 5, 2), (0, -2.0, 0), (0, 0, 0), "arm", -.1)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.4, 0), (18, 0, 0), [
        box(f"{s}_palm", (1, 2, 3), (0, -.7, 0), (0, 0, 0), "arm", .05),
        *[c for i, (z, a, L) in enumerate(((1.1, -20, 1), (.2, -3, 2), (-.7, 9, 2))) for c in (
            box(f"{s}_f{i}", (1, L, 1), (0, -1.6 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.1 - .02 * i),
            box(f"{s}_c{i}", (1, 2, 1), (0, -2.0 - L * math.cos(math.radians(a)), z + .15 - (L + .7) * math.sin(math.radians(a))), (a + 14, 0, 0), "claw", -.2))],
        box(f"{s}_f3", (1, 1, 1), (0, -2.0, -1.4), (24, 0, 0), "arm", -.18)])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.0, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (3, 9, 7), (k * .3, -3.2, -.3), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 5, 5), (k * .2, -7.9, -.1), (-3, 0, 0), "thigh", -.12)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -10.4, 0), (66, 0, 0), [box(f"{s}_calf", (2, 8, 4), (k * .2, -2.7, -.8), (4, 0, 0), "thigh", .1), box(f"{s}_shank", (2, 7, 2), (0, -8.4, -.1), (0, 0, 0), "shin", 0)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -11.8, 0), (-48, 0, 0), [box(f"{s}_meta", (2, 7, 2), (0, -2.5, 0), (0, 0, 0), "foot", .05), box(f"{s}_hallux", (1, 1, 2), (-k * .8, -4.0, -1.3), (-24, 0, 0), "claw", -.12)])
    t = [box(f"{s}_pad", (3, 1, 3), (0, -.5, .1), (0, 0, 0), "foot", .02)]
    for n, x, yaw, L in (("3", 0, 0, 5), ("2", -k * .8, 17, 4), ("4", k * .8, -17, 4)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.6, 0), (0, ya, 0), "foot", {"3": .06, "2": .03, "4": 0}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .7) + (0, -.65, 0), (6, ya, 0), "claw", -.14)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -5.8, 0), (18, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h



def maker(sp):
    """light and quick, never still: turns its head in jerks, runs with its nose on the ground, rakes the earth with both hands in turn, hops and calls when it has found something"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Eoraptor(GL.Light):
        def attack(self):
            """a quick snap with a step; lands on tick 4"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; T = .6
            f = keyed([(0, s(0)), (.14, add(s(-.10, (-.08, .05)), n(-10, -6), body(-4), jaw(22), arms(14, 8, 12), tail(6))), (.33, add(s(-.10, (.26, -.16)), n(20, -14), body(9), jaw(4), arms(-10, 10, -16), tail(-6))),
                       (.48, add(s(-.08, (.18, -.12)), n(14, -10, 8, 12), body(6), jaw(2), arms(0, 8, 0), tail(3))), (1, s(0))])
            self.put("attack", T, lambda t: add(f(t), tail(0, 6, t)), 26, False); self.hit = .33 * T; self.digging(); self.trail(); self.hail()

        def digging(self):
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            low = add(s(-.17, (.12, -.10)), body(27), n(-10, 8), tail(-12))
            # one hand reaches out over the ground while the other rakes back under the belly; the angles of shoulder and elbow are searched for the path of the claws
            tip = lambda p: min((c[1], c[2]) for q in self.m.parts["l_hand"].cubes if q.key == "l_c1" for c in ((0, -v[1], -v[2]) for v in self.m.cube_corners("l_hand", q, {b: tuple(a) for b, a in p.items() if b != "root"}).values()))
            path = []
            for i in range(12):
                a = i / 12; back = min(1, a / .55); up = max(0.0, math.sin(math.pi * (a - .55) / .45)) if a > .55 else 0
                k = back * back * (3 - 2 * back) if a <= .55 else .5 + .5 * math.cos(math.pi * (a - .55) / .45); want = (.3 + 3.6 * up - low["root"][1], 23 - 10 * k)
                path.append(min(((tip(add(low, arms(f, 4, e, h)))[0] - want[0]) ** 2 + (tip(add(low, arms(f, 4, e, h)))[1] - want[1]) ** 2, f, e, h) for h in (26 - 40 * k,) for f in range(-60, 61, 6) for e in range(-50, 71, 10))[1:])
                if "-v" in sys.argv: print("dig", i, path[i], tip(add(low, arms(path[i][0], 4, path[i][1], path[i][2]))), want)

            def hand(t):
                q = (t % 1) * 12; i = int(q); a, b = path[i % 12], path[(i + 1) % 12]; return [x + (y - x) * (q - i) for x, y in zip(a, b)]

            def dig(t):
                (fa, ea, ha), (fb, eb, hb) = hand(t), hand(t + .5)
                return add(low, body(1.5 * S(2 * t), 4 * S(t), 3 * S(t)), n(2 * S(2 * t), 3 * S(2 * t), -5 * S(t), -8 * S(t)), jaw(2), arms(fa, 4, ea, ha, l=1, r=0), arms(fb, 4, eb, hb, l=0, r=1), tail(0, 8, t))
            self.put("dig", .4, dig, 24)

        def trail(self):
            """walks with the nose just over the ground and swings it from side to side"""
            a = self.A["walk"]; L = a["animation_length"]; n, tail = self.neck, self.tail
            keys = {b: sorted((float(t) / L, r) for t, r in next(iter(c.values())).items()) for b, c in a["bones"].items()}
            walk = lambda t: {b: [float(np.interp(t, [q[0] for q in k], [q[1][i] for q in k])) for i in range(3)] for b, k in keys.items()}; low = add(body(16), n(36, -8), tail(-10))
            self.put("track", L * 4, lambda t: add(walk(4 * t % 1), low, n(3 * S(4 * t), 3 * S(4 * t), 9 * S(t), 15 * S(t)), tail(0, 5, 2 * t)), 64)

        def hail(self):
            """two hops on the spot, then up on straight legs with the neck stretched, three short calls with a nod; 2.2 s"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            up = add(s(-.01), body(-16), n(-10, 6), tail(9), arms(20, 14, 16))
            f = keyed([(0, s(0)), (.06, add(s(-.16), body(5), arms(24, 8, 20))), (.12, add(s(0), body(-6), n(-8, -4), arms(-14, 22, -10), tail(-8))), (.18, add(s(0), body(-3), arms(-14, 22, -10), tail(6))), (.23, add(s(-.16), body(6), arms(24, 8, 20))),
                       (.29, add(s(0), body(-6), n(-8, -4), arms(-14, 22, -10), tail(-8))), (.35, add(s(0), body(-3), arms(-14, 22, -10), tail(6))), (.40, add(s(-.14), body(5), arms(24, 8, 20))), (.50, up), (.90, up), (1, s(0))])

            def hop(t):
                h = max(wave(t, .085, .205), wave(t, .255, .375)); return {"root": [0, 5.2 * h, 0]}
            self.put("hail", 2.2, lambda t: add(f(t), hop(t), jaw(26 * max(0, S(3 * (t - .5) / .4)) if .5 < t < .9 else 0), n(-7 * S(3 * (t - .5) / .4) if .5 < t < .9 else 0, 0, 0, 7 * S(1.5 * (t - .5) / .4) if .5 < t < .9 else 0), tail(0, 7, 3 * t)), 66, False)

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: looks round in jerks with a tilted head, scratches the ground with one foot's weight shift, pecks once
            look = keyed([(0, n()), (.04, n(-6, 2, 12, 26)), (.14, n(-6, 2, 12, 26)), (.16, n(-6, 2, 12, 26, 18)), (.24, n(-6, 2, 12, 26, 18)), (.27, n(-8, 0, -12, -28)), (.40, n(-8, 0, -12, -28)), (.43, n()), (.50, n(34, 26)), (.53, n(40, 30)), (.56, n(34, 26)), (.59, n(41, 30)), (.64, n(30, 22, 8, 12)), (.70, n()), (.82, n(-4, 4, 0, 0, -20)), (.92, n(-4, 4, 0, 0, -20)), (1, n())])
            self.put("idle", 7.5, lambda t: add(s(-.02 + .012 * S(2 * t) - .05 * wave(t, .46, .68)), breathe(4 * t), look(t), body(12 * wave(t, .44, .70)), tail(-6 * wave(t, .44, .70), w, 2 * t), arms(8 * wave(t, .44, .70)), jaw(7 * max(0, S(13 * t)) * wave(t, .62, .74))), 170)
    return Eoraptor(sp)


def post(mk): fold(mk)


class Coat(HT.Coat):
    HIPV = .82; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": 0, "desert": .05, "arctic": .03}
    # three animals of Argentina. forest: Molina's hog-nosed skunk (black with two white stripes); desert: burrowing owl (brown with white spots, white brow and throat); tundra: rufous-collared sparrow (striped head, rufous collar, streaked back)
    RAMP = {("forest", 1): [(24, 21, 22), (33, 29, 29), (44, 38, 37), (56, 49, 46), (70, 61, 57), (92, 81, 75), (116, 104, 96)],
            ("forest", 0): [(48, 40, 36), (62, 52, 47), (77, 66, 59), (92, 80, 72), (108, 95, 86), (130, 116, 106), (152, 138, 127)],
            ("desert", 1): [(76, 54, 38), (100, 73, 51), (124, 93, 66), (148, 115, 84), (174, 142, 108), (214, 190, 156), (234, 218, 190)],
            ("desert", 0): [(96, 78, 62), (118, 98, 79), (140, 118, 97), (160, 138, 115), (180, 159, 135), (208, 191, 168), (224, 211, 191)],
            ("arctic", 1): [(62, 48, 38), (86, 67, 52), (112, 89, 70), (138, 114, 92), (164, 142, 120), (196, 184, 170), (222, 215, 206)],
            ("arctic", 0): [(82, 70, 60), (104, 90, 77), (127, 111, 96), (148, 132, 116), (168, 153, 137), (194, 183, 170), (212, 204, 194)]}
    # (unused, unused), eye, leg
    X = {("forest", 1): (0, 0, (150, 92, 44), (38, 33, 32)), ("forest", 0): (0, 0, (134, 90, 52), (68, 58, 52)), ("desert", 1): (0, 0, (206, 158, 52), (150, 122, 90)), ("desert", 0): (0, 0, (176, 138, 66), (156, 134, 108)),
         ("arctic", 1): (0, 0, (132, 78, 46), (122, 92, 78)), ("arctic", 0): (0, 0, (122, 82, 56), (130, 108, 94))}
    HEADC = {k: ((40, 36, 34), v[2]) for k, v in X.items()}; LEG = {k: v[3] for k, v in X.items()}; EXTRA = {k: ((40, 36, 34), (200, 190, 180), v[2]) for k, v in X.items()}
    # cap, pale parts, snout, shade round the eye, throat pouch of the male
    FACE = {("forest", 1): ((226, 220, 208), (238, 233, 222), (112, 82, 76), (26, 23, 23), (146, 88, 76)), ("forest", 0): ((190, 180, 166), (206, 198, 186), (120, 96, 88), (50, 42, 38), (0, 0, 0)),
            ("desert", 1): ((92, 66, 46), (238, 226, 204), (128, 112, 92), (84, 60, 43), (196, 150, 78)), ("desert", 0): ((112, 91, 73), (222, 210, 190), (138, 122, 104), (102, 83, 67), (0, 0, 0)),
            ("arctic", 1): ((34, 30, 30), (198, 198, 196), (84, 78, 76), (42, 37, 36), (176, 92, 50)), ("arctic", 0): ((74, 66, 62), (184, 181, 176), (104, 96, 92), (80, 71, 66), (0, 0, 0))}
    COLLAR = {1: (176, 92, 50), 0: (168, 118, 86)}

    def over(self, bone, s, v, x, y, z):
        m = int(self.male); K_ = (self.v, m); f = .93 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 4, 1) - .5; pale = self.FACE[K_][1]
        if self.v == "forest":                                                                  # a white stripe on each side of the back, a black line between them, the tail end white
            if bone == "tail_4" and s < -50 + 8 * n: return mul(pale, f)
            lo, hi = (.66, .90) if m else (.72, .90)
            return mul(pale, f) if lo + .06 * n < v < hi and abs(x) > .9 and not (bone == "tail_4") else None
        if self.v == "desert":                                                                  # white spots in rows on the back, brown bars on the pale belly, barred tail
            if bone in ("tail_2", "tail_3", "tail_4"): return mul(self.ramp[5], f) if (s + 60) % 6.5 < 1.5 and v > .2 else None
            if bone.startswith("neck") and v < .34: return mul(pale, f)
            if v > .40: return mul(mix(self.ramp[6], pale, .4), f) if rnd(math.floor(s / 1.5), math.floor(v * 7) + 9 * math.floor(x / 1.5), 3) > (.80 if m else .86) else None
            return mul(self.ramp[2], f) if (y + .3 * z + 2 * n) % 3.2 < (1.1 if m else .8) and v > .12 else mul(self.ramp[6], f)
        if bone.startswith("neck") and .26 < v and z < 25.5 + 3 * n + 2 * (v - .5): return mul(self.COLLAR[m], f)                                        # the rufous collar
        if bone.startswith("neck") and v < .30: return mul(pale, f)
        if bone.startswith("neck"): return mul(mix(self.FACE[K_][1], self.ramp[2], .35), f)
        if v > .56 and (abs(x) * 1.2 + .5 + 1.4 * n) % 2.2 < .9 and bone != "tail_4": return mul(self.ramp[0], f)                                  # dark streaks along the back
        return None

    def face(self, x, y, z, v, r, face):
        cap, pale, snout, shade, _ = self.FACE[(self.v, int(self.male))]; R = self.ramp; tip = min(1, max(0, (z - 16.5) / 4)); top = r == "hcrown" or face == "top"
        if self.v == "forest":                                                                   # black mask, white cap that parts into the two stripes
            c = pale if top and z < 9 and x > (.8 if z < 0 else -1) else R[1] if v > .1 else R[2]
            return mix(c, snout, tip)
        if self.v == "desert":                                                                   # white brows that meet over the snout, white chin
            if v < .16: return mix(pale, snout, tip * .4)
            if not top and y > 6.0 - .16 * max(0, z - 9) - .1 * max(0, 3 - z) and z > 0: return mix(pale, snout, tip * .7)
            return mix(cap if top else R[2] if (z + y) % 3 > 1 else R[1], snout, tip)
        if v < .22: return mix(self.ramp[6], snout, tip * .3)                                    # grey head with black stripes: one on each side of the crown, one through the eye
        if top and z < 13: return cap if .9 < x < 3.1 else mul(pale, .92)
        if z < 13 and abs(y - 3.6) < 1.3 and (z < 4.4 or z > 9.4): return cap
        return mix(mul(pale, .90), snout, tip)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return HH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); K_ = (self.v, m)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .93 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); p = self.over(bone, s, max(0, min(1, v)), x, y, z)
            if p is not None: return mul(p, .86 if face == "bottom" else 1)
        out = nr[0] * (1 if x > 0 else -1)
        if r == "thigh" and out > -.5 and self.v == "desert" and rnd(math.floor(y / 1.5), math.floor(z / 1.5), 8) > (.84 if m else .9): return mul(self.ramp[6], f)
        if r == "arm": return mul(mix(self.ramp[2], self.LEG[K_], .35 if "upper" in c.key else .8), f * (1 if out > -.4 else .9))
        if r in ("shin", "foot"): return mul(self.LEG[K_], (1.12 if j % 2 else .93) * (.85 if face == "bottom" else 1))
        return R67.Coat.texel(self, bone, c, face, i, j, rw, rh)
