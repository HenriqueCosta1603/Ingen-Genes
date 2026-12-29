"""InGen Genes, living animal of jungle rivers - basilisks, the lizards that run on water. Head in basilisco_head.py.
Body measured on phylopic.org fa3e8938 (J. Arenas-Monroy, Corytophanidae), cc96084a (L. Frishkoff) and a5dc4116 (M. Gordon, from above), all CC0; 200 model pixels = 1 m (25 cm without the tail, 90 cm with it: a big male).
Two real kinds: forest = plumed basilisk (Basiliscus plumifrons: bright green, bluish white spots, yellow eye; males with crests on head, back and tail), desert = common basilisk (B. basiliscus: brown to olive, a cream stripe on the lip and another along the side; the fin on the back in both sexes).
Fact (Wikipedia; ADW): tail 70-75 % of the length, very long hind toes with folds of skin that open on the water; runs upright on its hind legs, on water about 1.5 m/s, the young 10-20 m far, heavy adults a few metres before they sink; swims and stays under for up to half an hour; males hold a territory. Guess: exact shades and spots."""
from kit67 import *
from skin import *
import basilisco_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "basilisk", 9.4, .08, .11, True, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = .5; DEADNECK = 0; CUTOUT = ("fin", "sail", "fringe"); DIPS = ("cling", "clamber", "swim")
FY = [12.0]
SHOW = ("run", "swim", "display", "walk"); PHOTO = ("idle", 0, {}); LENS, LIFT = 44, .5; CAMS = {"clamber": dict(lens=36, target=[0, 0, 1.2])}
LABEL = dict(forest="de plumas, verde", desert="comum, marrom", walk="anda de quatro", run="corre em pé, até sobre a água", swim="nada com a cauda", display="mostra a crista e faz flexões")
INFO = dict(guide="forest", egg=(0x3FA046, 0x9FD8D0), drops=[("minecraft:bone", 0, 1)], pt="Basilisco", en="Basilisk")
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(.80, 1.75, .66, .26, .012, 1.4, 4.0, 18, WALK), run=(.24, 2.5, .42, .6, .05, 2.0, 4.0, 40, None), t=1.0, w=14, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-5, 9.0, 2.6, 2.6, 2.1), h0=(0, 9.8, 3.5, 3.3, 2.8), h1=(6, 10.7, 4.5, 4.3, 3.2), b1=(13, 12.0, 5.3, 5.1, 3.5), b2=(20, 13.5, 5.45, 5.0, 3.2), b3=(26, 15.2, 4.9, 4.5, 2.9), b4=(30, 16.8, 4.2, 4.1, 2.4))
NK = dict(n0=(28.5, 16.4, 4.4, 4.3, 2.4), n1=(34.5, 20.6, 3.7, 4.1, 2.2))
PIV = dict(body=(0, 9.4), neck_1=(28.5, 16.2), head=(34.4, 21.2), tail_1=(-4.4, 9.0))
TAIL = [(4, 5), (4, 4), (3, 4), (3, 3), (3, 3), (2, 3), (2, 2), (2, 2), (1, 2), (1, 1)]; TL = 12.8; DROOP = (-15, -14, -10, -5, -1, 0, 0, 0, 0, 0)      # angle of every piece at rest, over the horizon
THUMB = 1.0
SAIL = (36, 13)                                                 # the fin on the back: length and height of its box


def build(hip=HIP):
    m = D.Model(SP, .3, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]; return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.5, wb=.66, hs=.6, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    sl = 15.5; mz, my = 12.0, 16.9; h = SAIL[1] / 2 - 2; r = math.radians(sl)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=0, wb=.8, hs=.8), *seg("body", "hip", "h0", "h1", "torso", diag=1), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", diag=1, o=(.5, 0)),
        box("sail", (1, SAIL[1], SAIL[0]), (0, my - PIV["body"][1] + h * math.cos(r), mz - h * math.sin(r)), (-sl, 0, 0), "sail", -.22)])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", diag=1, hs=.8))
    A, B = PIV["neck_1"], PIV["head"]; KH.add(m, "neck_1", (0, B[1] - A[1], B[0] - A[0]), 4)
    e = 0
    for i, (w, h) in enumerate(TAIL, 1):
        c = [box(f"tl{i}", (w, h, TL + .9), (0, 0, -TL / 2), (0, 0, 0), "tail", .06 * (i % 2) - .1 - (.2 if i > 8 else 0))]
        if i <= 5: c.append(box(f"ts{i}", (1, 9, TL), (0, h / 2 + 3.6, -TL / 2), (0, 0, 0), "sail", -.22))
        rot = (DROOP[i - 1] - e, 0, 0); e = DROOP[i - 1]
        if i == 1: bone("tail_1", "body", c, rot)
        else: m.add(f"tail_{i}", f"tail_{i - 1}", (0, 0, -TL), rot, c)
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def strut(key, dx, dy, w, d, role, extra=1.2, inflate=0.0):
    """a bone that leans out by dx while it goes down by dy"""
    L = math.hypot(dx, dy); return box(key, (w, round(L + extra), d), (dx / 2, -dy / 2, 0), (0, 0, -math.degrees(math.atan2(dx, dy))), role, inflate)


def toes(p, k, T, y=-.6):
    out = []
    for i, (L, a) in enumerate(T):
        r = math.radians(a); out.append(box(f"{p}_t{i}", (1, 1, L), (k * math.sin(r) * L / 2, y, .6 + math.cos(r) * L / 2), (0, -a * k, 0), "toe", .02 * i - .08))
        if L > 7: out.append(box(f"{p}_f{i}", (3, 1, L - 2), (k * math.sin(r) * (L / 2 - .4), y - .1, .6 + math.cos(r) * (L / 2 - .4)), (0, -a * k, 0), "fringe", -.3))
    return out


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 2.3, FY[0], 26.4), (44, 0, 0), [strut(f"{p}_arm", k * 4.0, 6.0, 2, 3, "leg", inflate=.05)])
    m.add(f"{p}_lower", f"{p}_upper", (k * 4.0, -6.0, 0), (-74, 0, 0), [strut(f"{p}_for", -k * .6, 6.8, 2, 2, "leg", inflate=.05)])
    m.add(f"{p}_foot", f"{p}_lower", (-k * .6, -6.8, 0), (30, 0, 0), [box(f"{p}_paw", (2, 1, 2), (0, -.5, .3), (0, 0, 0), "paw", .1), *toes(p, k, [(3, -52), (4, -20), (5, 6), (5, 30), (3, 66)])])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 2.2, hip, 0), (-62, 0, 0), [strut(f"{p}_th", k * 5.6, 7.6, 3, 4, "leg", 1.6, .05)])
    m.add(f"{p}_lower", f"{p}_upper", (k * 5.6, -7.6, 0), (112, 0, 0), [strut(f"{p}_tib", -k * 1.4, 9.0, 2, 3, "leg", inflate=.1)])
    m.add(f"{p}_foot", f"{p}_lower", (-k * 1.4, -9.0, 0), (-50, 0, 0), [box(f"{p}_paw", (2, 1, 5), (0, -.4, 1.6), (0, 6 * k, 0), "paw", .12), *[q for q in toes(p, k, [(5, -40), (7, -14), (10, 4), (12, 20), (6, 58)], -.6)]])


def fit():
    h = HIP; FY[0] = 12.0; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    from leg4 import fore_world, vault
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda k: k * k * (3 - 2 * k))((t - a) / (b - a))
    HALF = [h / 2 for w, h in TAIL]; N = len(TAIL); rest = [DROOP[0]] + [b - a for a, b in zip(DROOP, DROOP[1:])]

    class Bas(H.Maker):
        FLOOR = .0; free = None

        def clear(self, a):
            if hasattr(super(), "clear"): super().clear(a)

        def tl(self, p, elev, yaw):
            """tail by the angles its pieces would like to have over the horizon; where the ground is in the way it lies on it"""
            pitch = p.get("body", [0, 0, 0])[0]; h = p.get("root@pos", [0, 0, 0])[1]
            z, Y = H.rot2(PIV["tail_1"][0], PIV["tail_1"][1] - PIV["body"][1], pitch); Y += h + self.by; e0 = pitch; q = {}
            for i, e in enumerate(elev):
                lo = HALF[i] + .15
                if Y + TL * math.sin(math.radians(e)) < lo and not self.free: e = math.degrees(math.asin(max(-1, min(1, (lo - Y) / TL))))
                Y += TL * math.sin(math.radians(e)); q[f"tail_{i + 1}"] = [e - e0 - rest[i], yaw[i], 0]; e0 = e
            return q

        def put(self, name, length, pose, n=16, loop=True, elev=None, yaw=None, free=False):
            zero = {b: [0, 0, 0] for l in self.legs.values() for b in l.names}
            if name in ("walk", "run") and yaw is None: yaw = lambda t: [(3 + 1.2 * i) * S(t - .11 * i) for i in range(N)]
            elev = elev or (lambda t: DROOP); yaw = yaw or (lambda t: [4 + .6 * S(t)] * 5 + [-7 + S(t)] * (N - 5))

            def full(t):
                self.free = free; p = add(zero, pose(t)); return {**p, **self.tl(p, elev(t), yaw(t))}
            super().put(name, length, full, n, loop)

        def tail(self, *a, **k): return {}

        def gait(self, name):
            if name == "walk": return vault(self, name)
            return self.sprint(name)

        def arms(self, pitch, l, r=None):
            p = {}
            for n, a in (("fl", l), ("fr", r or l)):
                sh = self.shoulder(pitch, self.legs[n]); q = fore_world(self.legs[n], *a[:3], roll=(a[3] if len(a) > 3 else 0) * (1 if n == "fl" else -1)); q[n + "_upper@pos"] = [0, sh[1], -sh[0]]; p.update(q)
            return p

        def sprint(self, name):
            """upright on the hind legs, the arms held to the sides, the tail as a counterweight; the soles slap down flat and push back"""
            T, stride, duty, lift, bob, nod, sway, heel, _ = self.c[name]; U = self.H; stride, lift, bob = stride * U, lift * U, bob * U; up = 2.6; P = -33

            def foot(f):
                if f < duty:
                    k = f / duty; return stride * (.42 - k), 0, heel * ez(k, .25, 1) - 10 * (1 - ez(k, 0, .15))
                k = (f - duty) / (1 - duty); return stride * (ez(k, 0, .92) - .58), lift * math.sin(math.pi * k) ** .8, heel * (1 - ez(k, .1, .6)) * 1.3 - 10 * ez(k, .7, 1)

            def pose(t):
                r = up + bob * S(2 * t + .1); p = P + 1.5 * S(2 * t); y = 9 * S(t + .2)
                legs = [self.legs[n].solve(*foot((t + o) % 1), r, self.shoulder(p, self.legs[n])) for n, o in (("bl", 0), ("br", .5))]
                arm = lambda o: (38 + 20 * S(t + o), -8 + 26 * S(t + o - .08), 20 + 26 * S(t + o - .16), 16)
                return add(H.root(r), {"body": [p, y, 7 * S(t + .02)]}, *legs, self.arms(p, arm(.5), arm(0)), self.neck(12, -P - 14 - 1.5 * S(2 * t), -y * .7, -y * .3, -5 * S(t)), jaw(5))
            self.put(name, T, pose, 24, elev=lambda t: [-26, -8, 6, 12, 14, 12, 8, 4, 0, -4], yaw=lambda t: [-9 * S(t + .2)] + [7 * S(t - .12 * i) for i in range(1, N)])
            self.speed[name] = stride / duty * self.px / T
            return pose

        def attack(self):
            f, n = self.stand, self.neck; T = .6
            self.put("attack", T, lambda t: add(keyed([(0, f()), (.25, f(-.08, 3)), (.5, f(-.02, -4, fl=(.1, 0, 0))), (1, f())])(t), keyed([(0, n()), (.25, n(-12, 2)), (.5, n(16, 0)), (1, n())])(t), jaw(42 * ez(t, .1, .36) * (1 - ez(t, .48, .56)))), 24, False); self.hit = .30

        def calm(self):
            f, n = self.stand, self.neck
            rz = 1 if H.BA.world(self.m, "head", {}, {"root": [0, 0, 1]})[1][2] < H.BA.world(self.m, "head", {}, {})[1][2] else -1
            breathe = lambda t: {"body": [.5 * S(t), 0, 0], "neck_1": [-.3 * S(t), 0, 0]}
            look = lambda *k: keyed([(0, k[0]), *[(p, q) for i, q in enumerate(k) for p in ((i / len(k) + .02), ((i + 1) / len(k) - .06))], (1, k[0])])          # quick turns with long stops
            curl = lambda a=9: (lambda t: [3, 5, 6, a, a, a, a, a, a, a])
            self.put("idle", 6.0, lambda t: add(f(), breathe(2 * t), look(n(), n(-2, 0, 22, 10), n(0, 4, 8, 4), n(-4, 2, -26, -8, 6), n(0, 0, -8))(t)), 120)
            tall = f(.06, -8)
            self.put("alert", 4.0, lambda t: add(tall, breathe(3 * t), look(n(-8, 10), n(-10, 12, 26, 10), n(-8, 10, -24, -10))(t)), 80)
            self.put("bask", 8.0, lambda t: add(f(-.42, -2, bl=(-.1, 0, 0), fr=(.12, 0, 0)), breathe(4 * t), n(-10, 4, 6)), 80, yaw=curl(5))
            # territory: tall on its legs, bobs with the whole forebody, the crest shown broadside
            pb = lambda t: f(-.16 * (1 - abs(S(2 * t))) + .06, -9 + 7 * (1 - abs(S(2 * t))))
            self.put("display", 2.4, lambda t: add(pb(t), n(-10 + 8 * (1 - abs(S(2 * t + .04))), 6), jaw(6), {"head": [0, 0, 5 * S(t)]}), 60, elev=lambda t: [-8, 0, 10, 16, 14, 6, -6, -14, -18, -18], yaw=lambda t: [6 * S(t - .1 * i) for i in range(N)])
            self.put("call", 1.0, lambda t: add(f(0, -4 * ez(t, 0, .2) * (1 - ez(t, .8, 1))), n(-6, 4), jaw(34 * ez(t, .1, .3) * (1 - ez(t, .7, .95)))), 24, False)
            b0 = f(-.10, 8, fl=(.10, 0, 0), fr=(.18, 0, 0)); dn = self.reach(b0, 38, gap=.4)
            peck = lambda t: ez(t, .06, .16) * (1 - ez(t, .24, .36))
            self.put("eat", 2.0, lambda t: add(keyed([(0, f(-.04, 2)), (.16, b0), (.24, b0), (.38, f(-.02, -2)), (1, f(-.04, 2))])(t), {b: [v * peck(t) for v in w] for b, w in dn.items() if b != "jaw"}, jaw(26 * ez(t, .06, .14) * (1 - ez(t, .18, .22)) + (12 * max(0, S(9 * t)) if .4 < t < .92 else 0)), n(-6 * ez(t, .3, .45) * (1 - ez(t, .9, 1)))), 80)
            self.put("drink", 3.0, lambda t: add(b0, dn, jaw(4 + 4 * S(6 * t)), breathe(2 * t)), 60)
            # in the water: limbs laid back along the body, the long tail does the work
            hang = lambda t, o: {**fore_world(self.legs["bl"], -20 + 16 * S(t + o), 62 + 12 * S(t + o - .1), 80), }
            def swim(t):
                P = -9; p = {}
                for l, o in (("bl", 0), ("br", .5)):
                    sh = self.shoulder(P, self.legs[l]); q = fore_world(self.legs[l], 34 + 12 * S(t + o), 66 + 10 * S(t + o - .12), 74 + 8 * S(t + o - .2)); q[l + "_upper@pos"] = [0, sh[1], -sh[0]]; p.update(q)
                return add({"body": [P, 5 * S(t + .3), 2 * S(t)]}, p, self.arms(P, (62 + 6 * S(t), 58, 74), (62 - 6 * S(t), 58, 74)), n(4, 7, -5 * S(t + .3), -2 * S(t + .3)))
            self.put("swim", .8, swim, 32, elev=lambda t: [-7, -5, -3, -2, -1, 0, 0, 0, 0, 0], yaw=lambda t: [(5 + 1.7 * i) * S(t + .16 - .10 * i) for i in range(N)], free=True)
            # flat on the trunk of a tree
            up = lambda q=1: {"root": [-90, 0, 0], "root@pos": [0, 6, rz * 31.5]}
            grip = f(-.30, 11); hangs = lambda t: [-10, -4, 0, 1, 2, 2, 2, 2, 2, 2]
            self.put("cling", 6.0, lambda t: add(grip, up(), breathe(2 * t), look(n(-6, 4), n(-8, 4, 20, 8), n(-6, 4, -18, -8))(t)), 120, elev=hangs)
            st = lambda l, p: (lambda u: (.8 * (.5 - u / .7) if u < .7 else .8 * (ez(u, .7, 1) - .5), 0 if u < .7 else .2 * math.sin(math.pi * (u - .7) / .3), 0))((p[0] + p[1]) % 1)
            self.put("clamber", 1.2, lambda t: add(f(-.30, 11, **{l: st(l, (t, o)) for l, o in zip(("bl", "fl", "br", "fr"), WALK)}), up(), {"body": [0, 5 * S(t), 0]}, n(-6, 4, -4 * S(t))), 34, elev=hangs, yaw=lambda t: [4 * S(t - .1 * i) for i in range(N)])
            lie = f(-.52, 7, fl=(.10, 0, 0), fr=(.02, 0, 0))
            self.put("rest", 8.0, lambda t: add(lie, breathe(3 * t), look(n(-10, 2), n(-12, 2, 18, 8), n(-10, 2, -14, -6))(t)), 80, yaw=curl(7))
            self.put("sleep", 6.0, lambda t: add(lie, breathe(2 * t), n(12, 4, 14, 6)), 24, yaw=curl(13))
    return Bas(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    #        ground (7 steps dark to light), dark bars, pale spots or stripe, crest rays, belly, eye
    LOOK = {("forest", 1): (((14, 74, 44), (22, 98, 52), (34, 124, 58), (52, 150, 62), (78, 174, 68), (112, 196, 82), (150, 214, 104)), (12, 58, 48), (170, 226, 226), (20, 92, 60), (188, 214, 120), (240, 176, 34)),
            ("forest", 0): (((22, 72, 44), (32, 94, 52), (46, 116, 58), (64, 138, 64), (88, 158, 72), (116, 178, 88), (150, 196, 112)), (24, 62, 46), (168, 212, 200), (30, 86, 56), (190, 206, 130), (226, 170, 52)),
            ("desert", 1): (((52, 40, 26), (70, 54, 34), (90, 70, 44), (110, 88, 56), (130, 106, 70), (150, 126, 88), (174, 152, 112)), (40, 28, 20), (238, 220, 150), (62, 44, 30), (206, 188, 146), (206, 150, 62)),
            ("desert", 0): (((62, 52, 34), (80, 68, 45), (100, 86, 57), (119, 103, 70), (138, 121, 85), (157, 140, 102), (180, 164, 126)), (50, 38, 26), (236, 224, 172), (74, 58, 40), (212, 198, 160), (196, 150, 74))}
    RAMP = {k: v[0] for k, v in LOOK.items()}; HEADC = {k: ((0, 0, 0), v[5]) for k, v in LOOK.items()}

    @property
    def look(self): return self.LOOK[self.v, int(self.male)]

    def shade(self, t, c, face, i, j, amp=1.0):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j); return self.look[0][max(0, min(6, round(t + (r - .5) * .9 * amp)))]

    def coat(self, part, y, z, c, face, i, j):
        g, bar, spot, ray, belly, eye = self.look; T = lambda t, k=1.0: self.shade(t, c, face, i, j, k); pan = self.v == "forest"
        if part == "socket": return T(5.4, .4) if pan else mix(T(5), spot, .3)
        if part == "brow": return T(1.6 if not pan else 5.2, .5)
        if part == "ear": return mix(T(2), (150, 120, 84), .5)
        if part == "lip": return mix(spot, T(5), .15) if not pan else mix(T(5.4, .5), belly, .55)
        if part == "throat": return mix(belly, T(5), .25) if pan or y < -7 else mix(spot, T(5), .35)
        if part in ("fin", "finedge"):                                                                                                                     # skin between rays of gristle
            u = z % 4.2
            if part == "finedge": return mix(T(5.6, .4), spot, .35 if pan else .2)
            if u < 1.1: return mix(T(2, .5), ray, .6)
            return mix(T(4.4, .6), spot, .5) if rnd(int(y // 2), int(z // 2), 5) > .90 and pan else T(interp([(0, 3.2), (12, 4.6)], y), .6)
        return T(interp([(-4, 5), (2, 4), (7, 3 if pan else 2.4)], y)) if not (not pan and -1.5 < y < .6 and z < 6) else mix(T(1.6), bar, .4)

    def high(self, z, tail):
        """how high the fin stands over that place; tail = distance along the tail, or None on the back"""
        pan = self.v == "forest"
        if tail is None:
            if self.male: return interp([(-6, 3.2), (-2, 5.4), (5, 9.6), (13, 10.6), (20, 9.4), (26, 5.6), (29.5, 1)], z) if pan else interp([(-6, 4), (0, 6.4), (8, 8.4), (16, 8.6), (22, 7.4), (27, 4), (29.5, 1)], z)
            return (1.5 if pan else interp([(-6, 1.4), (4, 3.2), (16, 3.8), (25, 2.6), (29.5, 1)], z))
        if self.male: return interp([(0, 3.2), (5, 3.8), (15, 7.0), (24, 7.6), (36, 6.2), (48, 3), (56, 1), (64, .8)], tail) if pan else interp([(0, 4), (8, 5.4), (20, 5.8), (34, 4.2), (50, 1.4), (64, .8)], tail)
        return interp([(0, 1.5), (40, .9), (64, .6)], tail)

    def fin(self, c, face, i, j, rw, rh, along, up, top):
        saw = .7 if int(along * 1.0 + 200) % 3 == 0 else 0
        if face not in ("east", "west") or up > top - saw or up < -2: return None
        return self.coat("finedge" if up > top - 1.3 else "fin", up, along * 1.25 + up * .5, c, face, i, j)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; g, bar, spot, ray, belly, eye = self.look; pan = self.v == "forest"; T = lambda t, k=1.0: self.shade(t, c, face, i, j, k)
        if r == "sail":
            up = rh - .5 - j
            if bone == "body": return self.fin(c, face, i, j, rw, rh, z, up - 2.2, self.high(z, None))
            n = int(bone.split("_")[1]) - 1; d = n * TL + abs(q[2]); return self.fin(c, face, i, j, rw, rh, -5 - d, up - .6, self.high(0, d))
        if r == "tail":
            n = int(bone.split("_")[1]) - 1; d = n * TL + abs(q[2]); k = d % 9.0
            if nr[1] < -.6: return mix(belly, T(5), .5)
            if k < interp([(0, 2.6), (60, 4), (128, 4.6)], d): return mix(T(2.4, .7), bar, .75 if pan else .6)
            return T(3.8 if pan else 4.2)
        if r == "toe": return (62, 52, 40) if abs(q[2]) > 0 and nz > .86 and face != "bottom" or face == "front" else (mix(T(4.6), (150, 124, 84), .45) if pan else T(4.8))
        if r == "fringe": return None if face not in ("top", "bottom") or i == 1 or (j + (i > 1)) % 2 else mix(T(5.4), belly, .45)
        if r == "paw": return mix(T(4), (150, 124, 84), .3) if pan else T(4.2)
        if r == "leg":
            if (y * .8 + z * .5 + 60) % 4.6 < 1.3: return mix(T(2.6, .6), bar, .55)
            if pan and rnd(i, j, sum(map(ord, c.key)), 3) > .95: return mix(spot, T(5), .2)
            return T(4.0 if nr[1] > -.3 else 5)
        z_, v = self.spine(bone, y, z); v = max(0, min(1, v))
        if v < .13: return mix(belly, T(5), .2)
        if v < .24: return mix(belly, T(4.8), .6)
        t = interp([(.2, 4.8), (.5, 3.8), (.8, 3.0), (1, 2.4)], v)
        if pan:
            for h, s in ((.74, 5.4), (.46, 6.8)):                                                                                                            # rows of bluish spots
                if abs(v - h) < .075 and (z + h * 9 + 40) % s < 1.6: return mix(spot, T(5), .12)
            return mix(T(2.4, .7), bar, .5) if (z + v * 3 + 60) % 7.6 < 1.4 and v > .5 else T(t)
        if .58 < v < .70 and z > 1: return mix(spot, T(5), .12 if self.male else .05)                                                                       # the stripe along the side
        if v > .70 and (z + 60) % 6.4 < 2.4: return mix(T(1.8, .7), bar, .6)
        if v < .58 and (z + v * 4 + 60) % 6.4 < 1.2: return mix(T(3), bar, .3)
        return T(t)
