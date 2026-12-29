"""InGen Genes, living animal of forest rivers - beavers. Few sharp blocks. Head in castor_head.py.
Body measured on the outlines phylopic.org be8670c2 (M. Michaud, CC0), b3dd721e (public domain) and 0b9b783b (S. Traver, CC0, Castor fiber), only to take measurements; 42 model pixels = 1 m in the female (head and body 86 cm, back 49 cm high).
Two real kinds: forest = American beaver (Castor canadensis: dark red-brown, broad oval tail), arctic = Eurasian beaver (C. fiber, taiga: paler, sandier coat, tail a third narrower).
Identity: humped back highest over the hips, blunt head with orange chisel teeth, small hands, large webbed hind feet, flat scaly tail like a paddle.
Fact (Wikipedia, Beaver): head and body 80-120 cm, tail 25-50 cm, 11-30 kg; the root of the tail is furred, the rest bears black scales; gnaws standing on the hind legs with the tail as a prop, head on its side, and fells a tree of 15 cm in less than 50 minutes;
swims with the hind feet only, hands held to the chest; slaps the water with the tail when alarmed and the others make for deep water; mostly active from dusk to dawn, does not hibernate. Guess: exact shades."""
from kit67 import *
from skin import *
import castor_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "beaver", 7.6, .38, .42, True, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .42; DEADNECK = 0; CUTOUT = ()
FY = [7.7]
SHOW = ("walk", "gnaw", "swim", "call"); LENS, LIFT = 40, .9; CAMS = {"gnaw": dict(lens=32, target=[0, .3, 1.4])}
LABEL = dict(forest="americano", arctic="europeu, da taiga", walk="anda", gnaw="rói o tronco", swim="nada", call="bate a cauda: alarme")
INFO = dict(guide="forest", egg=(0x6B4327, 0x241C1A), drops=[("minecraft:bone", 0, 1), ("minecraft:leather", 0, 1)], pt="Castor", en="Beaver")
WALK, ROTARY = (0, .25, .5, .75), (0, .42, .12, .54)
CYCLE = dict(walk=(.80, .80, .64, .22, .015, 1.4, 4.0, 22, WALK), run=(.46, 1.10, .40, .34, .06, 6.0, 1.0, 30, ROTARY), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-5.2, 8.2, 2.8, 2.6, 3.2), h0=(-2.6, 10.2, 4.6, 4.2, 4.8), h1=(1.4, 11.8, 7.3, 7.0, 6.7), b1=(6.5, 12.4, 8.4, 8.0, 7.4), b2=(11.5, 12.1, 7.7, 7.9, 7.0), b3=(16, 11.6, 6.3, 7.2, 6.1), b4=(19.5, 11.4, 5.0, 5.8, 5.0))
NK = dict(n0=(17.5, 11.5, 5.2, 6.0, 5.1), n1=(20.6, 11.8, 4.4, 5.0, 4.6), n2=(23.2, 12.1, 3.8, 4.1, 4.2))
PIV = dict(body=(0, 8.5), neck_1=(17.5, 11.5), neck_2=(20.6, 11.8), head=(23.4, 12.0), tail_1=(-4.0, 8.4))


def build(hip=HIP):
    m = D.Model(SP, .7, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.66, hs=.60, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", wb=.76, o=(.5, 0))])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", hs=.7))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", hs=.7))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 6)
    bone("tail_1", "body", [box("tl1", (5, 4, 6), (0, -.1, -1.4), (0, 0, 0), "tail", .1), box("tl1b", (3, 2, 3), (0, -.3, -4.2), (0, 0, 0), "tail", .15)], (-46, 0, 0))
    # the paddle; the American one is wider ("am_" boxes, only in that race)
    m.add("tail_2", "tail_1", (0, -.3, -5.0), (14, 0, 0), [box("tp1", (4, 1, 5), (0, 0, -1.8), (0, 0, 0), "scale", .20), box("am_1", (6, 1, 4), (0, 0, -2.4), (0, 0, 0), "scale", .24)])
    m.add("tail_3", "tail_2", (0, 0, -4.3), (14, 0, 0), [box("tp2", (5, 1, 5), (0, 0, -2.1), (0, 0, 0), "scale", .18), box("am_2", (8, 1, 5), (0, 0, -2.1), (0, 0, 0), "scale", .22)])
    m.add("tail_4", "tail_3", (0, 0, -4.4), (10, 0, 0), [box("tp3", (4, 1, 5), (0, 0, -2.1), (0, 0, 0), "scale", .14), box("tp4", (2, 1, 1), (0, 0, -5.0), (0, 0, 0), "scale", .12), box("am_3", (7, 1, 4), (0, 0, -1.8), (0, 0, 0), "scale", .18), box("am_4", (5, 1, 2), (0, 0, -4.6), (0, 0, 0), "scale", .16)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 3.9, FY[0], 16.6), (22, 0, 0), [box(f"{p}_sh", (4, 6, 6), (k * .5, .3, -.2), (-8, 0, k * 4), "leg"), box(f"{p}_arm", (4, 4, 4), (k * .2, -2.6, .1), (-10, 0, 0), "leg", .05)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.5, 0), (-30, 0, 0), [box(f"{p}_for", (3, 5, 3), (0, -1.5, .1), (0, 0, 0), "leg", .15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -3.0, 0), (8, 0, 0), [box(f"{p}_paw", (4, 1, 4), (0, -.9, .9), (0, 0, 0), "paw", .1), box(f"{p}_wr", (3, 2, 2), (0, .1, 0), (0, 0, 0), "paw", .05), box(f"{p}_cl", (4, 1, 1), (0, -1.0, 3.3), (10, 0, 0), "claw", -.1)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 4.4, hip, 1.0), (-34, 0, 0), [box(f"{p}_th", (5, 8, 8), (k * .8, -.4, .4), (6, 0, k * 3), "leg"), box(f"{p}_kn", (4, 4, 5), (k * .5, -3.0, .4), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.3, 0), (70, 0, 0), [box(f"{p}_gas", (4, 5, 4), (0, -1.6, -.1), (4, 0, 0), "leg", -.15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -3.3, 0), (-34, 0, 0), [box(f"{p}_can", (3, 3, 3), (0, -.9, 0), (0, 0, 0), "paw", .1)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -1.8, 0), (-2, 0, 0), [box(f"{p}_paw", (4, 1, 4), (0, -.6, .6), (0, 6 * k, 0), "paw", .15), box(f"{p}_web", (6, 1, 4), (k * .3, -.7, 4.2), (0, 6 * k, 0), "web", 0), box(f"{p}_cl", (6, 1, 1), (k * .6, -.75, 6.5), (0, 6 * k, 0), "claw", -.12)])


def fit():
    h = HIP; FY[0] = 7.7; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_toe"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    from leg4 import Leg4, fore_world, vault
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    ears = lambda a: {"l_ear": [a, 0, 0], "r_ear": [a, 0, 0]}
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda k: k * k * (3 - 2 * k))((t - a) / (b - a))
    tail = lambda a, b=0, c=0, d=0, y=0, r=0: {"tail_1": [a, y, r], "tail_2": [b, y * .8, r * .6], "tail_3": [c, y * .6, r * .4], "tail_4": [d, y * .4, 0]}

    class Beaver(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], ears(0), tail(0))
            extra = {"walk": lambda t: add(self.neck(6, -4), tail(4, 2 * S(2 * t), 3 * S(2 * t - .1), 0, 5 * S(t))), "run": lambda t: add(self.neck(4, -6), tail(26 + 6 * S(t), -2, -4, -4 + 6 * S(t - .2)))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """lunges and sinks the chisels in"""
            f, n = self.stand, self.neck; T = .8
            k = [(0, f()), (.14, add(f(-.10, -4), n(-12, 2), jaw(14), ears(-24))), (.26, add(f(-.04, 3, fl=(.45, .10, 0), fr=(.30, 0, 0)), n(6, -16), jaw(40), ears(-30))), (.34, add(f(-.08, 6, fl=(.5, 0, 0), fr=(.30, 0, 0)), n(16, -12), jaw(2), ears(-30))),
                 (.46, add(f(-.08, 6, fl=(.5, 0, 0), fr=(.30, 0, 0)), n(10, -8, 14, 10, 8), jaw(2), ears(-20))), (.58, add(f(-.06, 3, fl=(.4, 0, 0), fr=(.2, 0, 0)), n(8, -8, -8, -6), jaw(4))), (.8, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34

        def upright(self, a=-62, arms=(-60, -80, -40), thigh=-52, spread=10):
            hp = {**self.legs["bl"].world(thigh, 48, -72, 0, roll=-spread), **self.legs["br"].world(thigh, 48, -72, 0, roll=spread)}
            r = -min(-q[1] for b in ("bl_foot", "bl_toe") for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, hp, {"root": (0, 0, 0)}).values()); p = add(hp, H.root(r), {"body": [a, 0, 0]})
            for l, k in (("fl", 1), ("fr", -1)): p = add(p, self.arm(l, a, arms if not isinstance(arms, dict) else arms[l], 6 * k))
            return p

        def arm(self, l, a, w, roll=0): sh = self.shoulder(a, self.legs[l]); q = fore_world(self.legs[l], *w, roll=roll); q[l + "_upper@pos"] = [0, sh[1], -sh[0]]; return q

        def prop(self, p, gap=.15, rest=(0, 0, 0)):
            """lowers the tail in this pose until it lies on the ground"""
            low = lambda a: min(-q[1] for b in ("tail_1", "tail_2", "tail_3", "tail_4") for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, add(p, tail(a, *rest)), {"root": (0, 0, 0)}).values())
            lo, hi = -60, 130
            for _ in range(22):
                mid = (lo + hi) / 2
                if low(mid) < gap: lo = mid
                else: hi = mid
            return tail(hi, *rest)

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.4 * k * S(t), 0, 0]}
            flick = lambda t: {"l_ear": [18 * max(0, S(3 * t)) ** 6, 0, 0], "r_ear": [18 * max(0, S(2 * t + .4)) ** 6, 0, 0]}
            chew = lambda t, k=7: jaw(k * .6 + k * .6 * S(t))
            sn = keyed([(0, n(8, 4)), (.12, n(22, 4, 10, 8)), (.26, n(24, 2, -10, -8)), (.36, n(0, -4)), (.46, n(-8, -8, 18, 14)), (.62, n(-8, -8, 18, 14)), (.70, n(-8, -6, -18, -14)), (.86, n(-8, -6, -18, -14)), (1, n(8, 4))])
            self.put("idle", 6.0, lambda t: add(f(-.012), breathe(4 * t), sn(t), flick(t), tail(0, 0, 0, 2 * S(t), 4 * S(t))), 90)
            lk = keyed([(0, n(-14, 2)), (.12, n(-14, 2, 20, 16)), (.38, n(-14, 2, 20, 16)), (.50, n(-14, 2, -20, -16)), (.80, n(-14, 2, -20, -16)), (1, n(-14, 2))])
            self.put("alert", 4.0, lambda t: add(f(0, -5), lk(t), breathe(5 * t), ears(10), tail(-4)), 60)
            # threat: arched back, head low, hisses and grinds the teeth
            self.put("display", 1.6, lambda t: add(f(.02, 5), n(6, -18, 8 * S(t), 6 * S(t)), jaw(14 + 9 * S(4 * t)), ears(-34), {"body": [0, 0, 1.2 * S(8 * t)]}, tail(24 + 5 * S(2 * t), 6, 6, 6)), 60)
            # alarm: up goes the tail and down flat, with a clap
            sl = keyed([(0, tail(0)), (.20, tail(78, 26, 20, 14)), (.30, tail(84, 30, 24, 18)), (.38, tail(-3, -10, -10, -6)), (.44, tail(6, 4, 6, 6)), (.52, tail(-1, -2, -2, 0)), (.68, tail(76, 26, 20, 14)), (.76, tail(-3, -10, -10, -6)), (.82, tail(5, 4, 4, 4)), (1, tail(0))])
            by = keyed([(0, f()), (.26, add(f(-.04, 5), n(-14, 0), ears(12))), (.38, add(f(-.06, -2), n(-6, 0), ears(12))), (.68, add(f(-.04, 4), n(-14, 0), ears(12))), (.76, add(f(-.06, -2), n(-6, 0))), (1, f())])
            self.put("call", 1.3, lambda t: add(by(t), sl(t)), 50, False)
            # stands against the trunk on hind legs and tail, head on its side, and gnaws
            def gnaw(t):
                s = 8 * t; up = self.upright(-60, (-98, -96, -60)); pr = GP if t else GP
                bite = n(38, 2 + 5 * S(s), 10 * S(t), 8 * S(t), 52 + 6 * S(t))
                return add(up, pr, {"body": [1.2 * S(s), 3 * S(t), 0]}, bite, jaw(13 + 13 * S(s - .2)), flick(t))
            GP = self.prop(self.upright(-60, (-98, -96, -60)), rest=(-6, -6, -4)); self.put("gnaw", 2.4, gnaw, 110)
            # sits up and turns a twig in its hands
            def eat(t):
                s = 10 * t; w = lambda o: (-70 + 4 * S(2 * t + o), -128 + 5 * S(3 * t + o), -96)
                return add(self.upright(-34, dict(fl=w(0), fr=w(.5)), -58, 12), EP, n(26, 26 + 2 * S(s), 4 * S(t), 4 * S(2 * t)), chew(s, 9), flick(t))
            EP = self.prop(self.upright(-34, (-70, -128, -96), -58, 12)); self.put("eat", 4.0, eat, 110)
            # combs its belly fur with both hands
            def groom(t):
                s = 5 * t; w = lambda o: (-34 - 16 * S(s + o), -96 + 22 * S(s + o - .1), -60)
                return add(self.upright(-46, dict(fl=w(0), fr=w(.5)), -56, 12), GR, n(30, 22 + 3 * S(s), 14 * S(t), 10 * S(t)), {"body": [0, 4 * S(t), 2 * S(s)]}, flick(t))
            GR = self.prop(self.upright(-46, (-34, -96, -60), -56, 12)); self.put("groom", 4.0, groom, 110)
            # floats low, hands to the chest; the webbed feet push in turn, the tail steers
            def swim(t):
                p = {}
                for l, k in (("fl", 1), ("fr", -1)): p.update(fore_world(self.legs[l], -10, -130, -70, roll=-4 * k))
                for l, k, o in (("bl", 1, 0), ("br", -1, .5)):
                    u = S(t + o); p.update(self.legs[l].world(46 + 30 * u, 34 + 26 * S(t + o + .2), 40 + 50 * S(t + o + .25), 40 + 40 * S(t + o + .3), roll=-14 * k))
                return add(p, H.root(5.6), {"body": [-4 + 1.0 * S(2 * t), 3 * S(t), 2 * S(t)]}, n(-10, -4, -2 * S(t), -2 * S(t)), tail(30 + 4 * S(2 * t), -10 + 8 * S(2 * t - .15), -10 + 10 * S(2 * t - .3), 0, 9 * S(t - .2), 10 * S(t)), ears(-20))
            self.put("swim", .9, swim, 60)
            base = f(-.12, 5, fl=(.10, 0, 0), fr=(.18, 0, 0)); lap = self.reach(base, 26, gap=-.3)
            self.put("drink", 3.0, lambda t: add(base, lap, n(1.5 * S(8 * t)), jaw(5 + 5 * S(8 * t)), tail(-2)), 60)
            b0 = f(-.10, 6, fl=(.22, 0, 0), fr=(.22, 0, 0)); dn = self.reach(b0, 30, gap=.6)
            def dig(t):
                s = 9 * t; q = lambda o: (.34 + .26 * S(s + o), .16 * max(0, S(s + o + .25)), 28 * S(s + o)); return add(f(-.10, 6, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s)), {"body": [0, 0, 1.2 * S(s)]}, tail(2, 0, 0, 0, 5 * S(t)))
            self.put("dig", 4.0, dig, 160)
            ln = {}
            for l, k in (("fl", 1), ("fr", -1)): ln.update(fore_world(self.legs[l], 50, -84, -10, roll=-8 * k))
            for l, k in (("bl", 1), ("br", -1)): ln.update(self.legs[l].world(-76, 74, -80, 0, roll=-12 * k))
            low = min(-q[1] for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_") or b == "body" for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, ln, {"root": (0, 0, 0)}).values())
            ln = add(ln, H.root(-low), {"body": [0, 0, 0]}); tz = self.prop(ln, rest=(0, 0, 0))
            lz = keyed([(0, n(0, 0)), (.2, n(0, 0, 16, 12)), (.45, n(0, 0, 16, 12)), (.6, n(8, 0, -10, -8)), (.85, n(8, 0, -10, -8)), (1, n(0, 0))])
            self.put("rest", 8.0, lambda t: add(ln, breathe(4 * t), lz(t), tz, flick(t)), 80)
            chin = self.reach(ln, 6, gap=.2)
            self.put("sleep", 6.0, lambda t: add(ln, chin, breathe(2 * t, 1.5), n(0, 0, 26, 18), tz), 24)
    return Beaver(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(38, 24, 18), (54, 33, 23), (73, 44, 28), (92, 56, 34), (112, 70, 42), (134, 87, 53), (158, 108, 68)],
            ("forest", 0): [(45, 29, 21), (63, 40, 28), (84, 53, 34), (105, 67, 42), (126, 83, 52), (148, 102, 66), (171, 124, 84)],
            ("arctic", 1): [(56, 42, 31), (76, 58, 41), (98, 76, 54), (120, 95, 68), (142, 115, 84), (165, 138, 104), (188, 162, 128)],
            ("arctic", 0): [(64, 49, 37), (86, 67, 49), (110, 87, 63), (133, 107, 79), (155, 128, 96), (177, 151, 118), (199, 175, 142)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (40, 26, 18)))
    PADDLE = [(28, 26, 28), (38, 35, 37), (50, 46, 47), (64, 59, 58), (80, 74, 71)]

    def sexed(self, c): return c.key.startswith("am_") and self.v != "forest" or super().sexed(c)

    def fur(self, t, c, face, i, j, amp=1.0):
        """tufts of wet-looking guard hair: one or two pixels wide, three long"""
        k = sum(map(ord, c.key)); o = int(rnd(k, i, 3) * 3); r = rnd(k, ord(face[0]), i // 2, (j + o) // 3); t += amp * ((r - .5) * 1.3 + (.35 if (j + o) % 3 == 2 else 0))
        return self.ramp[max(0, min(6, round(t)))]

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role
        if r == "scale":                                                                                                                    # rows of scales, each shifted by half a one
            P = self.PADDLE
            if face not in ("top", "bottom"): return P[1]
            row = j + (int(bone[-1]) * 2); a = (i + row) % 2; e = i in (0, rw - 1)
            return P[1 if e else 3 if a else 2 if rnd(i, row, 9) < .7 else 1] if face == "top" else P[2 if a else 1]
        if r == "claw": return mix((52, 44, 38), (128, 112, 92), nz) if face in ("east", "west") or i % 2 == 0 else None
        if r == "web":
            if face == "bottom": return (44, 36, 34)
            return (70, 60, 56) if i % 2 == 0 else (42, 36, 35)
        if r == "paw": return (44, 36, 34) if face == "bottom" else [(48, 39, 36), (58, 48, 43), (68, 56, 50)][int(rnd(i, j, sum(map(ord, c.key))) * 3)]
        if r == "tail": return self.fur(2.2, c, face, i, j)
        if r == "leg": return self.fur(interp([(2, 1.0), (6, 1.8), (11, 3.2)], y), c, face, i, j)
        v = self.spine(bone, y, z)[1]; t = interp([(0, 1.4), (.22, 2.2), (.5, 3.4), (.8, 3.6), (1, 3.1)], v)
        return self.fur(t + (.2 if r == "neck" else 0), c, face, i, j)
