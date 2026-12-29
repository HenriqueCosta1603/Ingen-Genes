"""InGen Genes, living animal of the plains and the woods - voles that pair for life. Few sharp blocks. Head in arganaz_head.py.
Body measured on the outlines phylopic.org fcc26dae (E. Price, Microtus) and f7d6d04c (Myodes), both CC0, only to take measurements.
Two real kinds, both of which pair for life: forest = prairie vole of the plains (Microtus ochrogaster), desert slot = woodland vole of the forests (M. pinetorum): chestnut, silver belly, smaller, tail and ears shorter.
Identity: a ball of fur with hardly any neck, tiny ears in the coat, beady eyes, orange chisels, a short tail dark above and pale below; it sits up and turns a stem in its hands.
Fact (ADW, both): 125-180 mm in all, tail 25-45 mm, 30-70 g; grizzled, hairs tipped black and yellow-brown, belly tan; runways through the grass; both parents care for the young; shares a nest, grooms its mate (Burkett 2016: also comforts it after a fright).
The woodland vole: head and body 83-120 mm, tail 15-40 mm. Guess: exact shades. Drawn twice life size, or nobody would see it."""
from kit67 import *
from skin import *
import arganaz_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "prairie_vole", 5.0, .125, .15, True, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .42; DEADNECK = 0; CUTOUT = ("ear", "tuft"); DIPS = ("cower",)
FY = [4.8]
SHOW = ("walk", "eat", "groom", "cower"); LENS, LIFT = 42, .8; CAMS = {}
LABEL = dict(forest="da pradaria", desert="do bosque", walk="anda", eat="gira o talo nas mãos", groom="cata o pelo do par", cower="some no capim", display="ameaça o rival", call="guincha")
INFO = dict(guide="forest", egg=(0x7A6248, 0xD8B880), drops=[], pt="Arganaz-da-pradaria", en="Prairie Vole")
WALK, ROTARY = (0, .25, .5, .75), (0, .10, .5, .58)
CYCLE = dict(walk=(.36, 1.05, .60, .22, .02, 1.2, 2.0, 24, WALK), run=(.24, 1.8, .42, .32, .09, 6.0, 1.0, 30, ROTARY), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-8.8, 7.4, 2.6, 3.4, 2.7), h0=(-6.6, 8.0, 5.0, 4.9, 4.7), h1=(-2.0, 8.5, 6.2, 5.8, 5.9), b1=(3.2, 8.4, 6.0, 5.7, 5.8), b2=(7.6, 8.0, 5.1, 5.0, 5.2), b3=(10.4, 7.9, 4.6, 4.4, 4.7))
NK = dict(n0=(9.4, 7.9, 4.5, 4.4, 4.6), n1=(11.4, 7.9, 4.2, 4.2, 4.4), n2=(13.0, 7.9, 4.0, 4.0, 4.1))
PIV = dict(body=(0, 5.0), neck_1=(9.4, 7.9), neck_2=(11.4, 7.9), head=(13.4, 8.0), tail_1=(-8.4, 7.0))
TL = (2.4, 2.4, 2.4, 2.2)                                                                                                # lengths of the tail bones


def build(hip=HIP):
    m = D.Model(SP, .7, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.58, wb=.68, hs=.60, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso", wt=.50, wb=.72), *seg("body", "breast", "b2", "b3", "torso", wb=.76, o=(.5, 0))])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", hs=.7))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", hs=.62, wt=.52, wb=.74))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 8)
    for n in range(4):
        L, w = TL[n], (2, 2, 2, 1)[n]; at = [box(f"tl{n}", (w, w, round(L) + 1), (0, 0, -L / 2 + .2), (0, 0, 0), "tail", (.0, -.12, -.25, 0)[n])]
        if n == 0: bone("tail_1", "body", at, (-8, 0, 0))
        else: m.add(f"tail_{n + 1}", f"tail_{n}", (0, 0, -TL[n - 1]), ((3, 4, 4)[n - 1], 0, 0), at)
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 2.9, FY[0], 8.6), (20, 0, 0), [box(f"{p}_sh", (3, 4, 4), (k * .5, .5, -.2), (-6, 0, k * 6), "leg"), box(f"{p}_arm", (2, 3, 2), (k * .4, -1.2, .1), (-8, 0, 0), "leg", .15)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -2.2, 0), (-28, 0, 0), [box(f"{p}_for", (2, 3, 2), (k * .2, -.8, .1), (0, 0, 0), "leg", .0)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -1.9, 0), (8, 0, 0), [box(f"{p}_paw", (2, 1, 2), (k * .2, -.3, .5), (0, 0, 0), "paw", .1), *fine([box(f"{p}_c{n}", (1, 1, 2), (k * .4 + n * 1.5, -.9, 3.6), (8, 8 * n, 0), "claw", -.1) for n in (-1, 0, 1)], 2)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 3.0, hip, -3.2), (-30, 0, 0), [box(f"{p}_th", (3, 5, 5), (k * .8, -.2, .3), (6, 0, k * 4), "leg"), box(f"{p}_kn", (3, 2, 3), (k * .4, -1.9, .4), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -2.3, 0), (62, 0, 0), [box(f"{p}_gas", (2, 3, 3), (k * .2, -1.0, 0), (4, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -2.3, 0), (-30, 0, 0), [box(f"{p}_can", (2, 2, 2), (k * .2, -.4, 0), (0, 0, 0), "paw", .05)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -.9, 0), (-2, 0, 0), [box(f"{p}_paw", (2, 1, 4), (k * .3, -.2, 1.0), (0, k * 6, 0), "paw", .1), *fine([box(f"{p}_c{n}", (1, 1, 2), (k * .8 + n * 1.5, -.6, 6.6), (8, 8 * n, 0), "claw", -.1) for n in (-1, 0, 1)], 2)])


def fit():
    h = HIP; FY[0] = 4.8; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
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
    tail = lambda a, b=0, c=0, d=0, y=0: {"tail_1": [a, y, 0], "tail_2": [b, y * .9, 0], "tail_3": [c, y * .8, 0], "tail_4": [d, y * .6, 0]}

    class Vole(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], ears(0), tail(0))
            extra = {"walk": lambda t: tail(2, 1, 2 * S(2 * t), 2 * S(2 * t), 6 * S(t)), "run": lambda t: add(tail(10 + 6 * S(t), 4, 4, 4), ears(-14))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def upright(self, a=-46, arms=(-70, -128, -96), thigh=-54, spread=10):
            """sits on its hind feet; arms = world angles of the parts of the arm"""
            hp = {**self.legs["bl"].world(thigh, 48, -72, 0, roll=-spread), **self.legs["br"].world(thigh, 48, -72, 0, roll=spread)}
            r = -min(-q[1] for b in ("bl_foot", "bl_toe") for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, hp, {"root": (0, 0, 0)}).values()); p = add(hp, H.root(r), {"body": [a, 0, 0]})
            for l, k in (("fl", 1), ("fr", -1)):
                w = arms if not isinstance(arms, dict) else arms[l]; sh = self.shoulder(a, self.legs[l]); q = fore_world(self.legs[l], *w, roll=6 * k); q[l + "_upper@pos"] = [0, sh[1], -sh[0]]; p = add(p, q)
            return p

        def attack(self):
            """rears a little, both hands out, and nips"""
            f, n = self.stand, self.neck; T = .6
            k = [(0, f()), (.12, add(f(-.08, -6), n(-12, 0), jaw(12), ears(-20))), (.22, add(f(-.02, -10, fl=(.5, .5, 20), fr=(.45, .45, 20)), n(4, -10), jaw(34), ears(-30))), (.30, add(f(-.06, 3, fl=(.45, .1, 0), fr=(.4, 0, 0)), n(14, -6), jaw(2), ears(-30))),
                 (.42, add(f(-.06, 2, fl=(.3, 0, 0), fr=(.2, 0, 0)), n(8, -4, 10, 6), jaw(3), ears(-16))), (.6, f())]
            self.put("attack", T, keyed(k), 28, False); self.hit = .30

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.6 * k * S(t), 0, 0]}
            flick = lambda t: {"l_ear": [20 * max(0, S(3 * t)) ** 6, 0, 0], "r_ear": [20 * max(0, S(2 * t + .4)) ** 6, 0, 0]}
            sway = lambda t, k=1: tail(1 * k * S(2 * t), 1 * k * S(2 * t), 1 * k * S(2 * t), 1 * k * S(2 * t), 7 * k * S(t))
            nib = lambda t: jaw(4 + 4 * S(t))
            sn = keyed([(0, n(12, 6)), (.12, n(20, 8, 12, 10)), (.26, n(20, 8, -12, -10)), (.36, n(2, 0)), (.46, n(-8, -8, 16, 14)), (.62, n(-8, -8, 16, 14)), (.70, n(-8, -8, -16, -14)), (.86, n(-8, -8, -16, -14)), (1, n(12, 6))])
            self.put("idle", 6.0, lambda t: add(f(-.012), breathe(8 * t), sn(t), n(1.2 * S(24 * t)), flick(t), sway(t)), 110)
            # up on its hind feet: looks over the grass
            lk = keyed([(0, n(32, 26)), (.12, n(32, 26, 20, 16)), (.38, n(30, 24, 20, 16)), (.50, n(32, 26, -20, -16)), (.80, n(30, 24, -20, -16)), (1, n(32, 26))])
            self.put("alert", 4.0, lambda t: add(self.upright(-46, (-20, -70, -10)), lk(t), breathe(8 * t), ears(10), tail(34)), 70)
            # against a rival: reared up, both hands out, teeth bared, chattering
            def show(t):
                w = lambda o: (-96 + 8 * S(4 * t + o), -112 + 8 * S(4 * t + o), -90); return add(self.upright(-50, dict(fl=w(0), fr=w(.5)), -54, 12), n(32, 20, 5 * S(t)), jaw(20 + 10 * S(6 * t)), ears(-34), tail(34, 0, 0, 0, 14 * S(3 * t)))
            self.put("display", 1.6, show, 60)
            sq = lambda t: max(0, S(3 * t)) ** 2 * (t < .9)
            self.put("call", 1.0, lambda t: add(f(0, -4 * sq(t)), n(-10 * sq(t), -6 * sq(t)), jaw(26 * sq(t)), ears(-14 * sq(t)), sway(t, .5)), 40, False)
            # a stem in both hands, turned and shortened bite by bite
            def eat(t):
                s = 12 * t; w = lambda o: (-74 + 4 * S(2 * t + o), -136 + 5 * S(4 * t + o), -100); return add(self.upright(-36, dict(fl=w(0), fr=w(.5))), n(24, 20 + 2 * S(s), 4 * S(t), 4 * S(2 * t)), nib(s), flick(t), tail(24))
            self.put("eat", 4.0, eat, 120)
            b0 = f(-.10, 6, fl=(.22, 0, 0), fr=(.22, 0, 0)); dn = self.reach(b0, 24, gap=.4)

            def dig(t):
                s = 10 * t; q = lambda o: (.32 + .26 * S(s + o), .18 * max(0, S(s + o + .25)), 28 * S(s + o)); return add(f(-.10, 6, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s)), {"body": [0, 0, 1.6 * S(s)]}, sway(t))
            self.put("dig", 4.0, dig, 160)
            base = f(-.08, 3, fl=(.10, 0, 0), fr=(.14, 0, 0)); lap = self.reach(base, 20, gap=.1)
            self.put("drink", 3.0, lambda t: add(base, lap, n(1.5 * S(9 * t)), jaw(5 + 5 * S(9 * t)), sway(t, .5)), 60)
            # combs the fur of the mate at its left side: nibbles along the flank, one hand on it
            def groom(t):
                s = 14 * t; y = 26 + 8 * S(t); return add(f(-.04, -4, fl=(.34 + .05 * S(2 * t), .42, 24)), n(8 + 6 * S(2 * t) + 1.5 * S(s), 6, y, y * .8, 10), jaw(7 + 6 * S(s)), ears(-8), flick(t), sway(t, .6))
            self.put("groom", 4.0, groom, 120)
            # flat in the grass, ears down: only the flanks go
            fl = add(f(-.26), {"body": [0, 0, 0]}, ears(-40), tail(-4)); self.put("cower", 2.0, lambda t: add(fl, n(12, 6), breathe(4 * t, .8)), 40)
            ln = add(f(-.27), {"body": [0, 0, 0]}); tz = tail(-4, 0, 0, 0, 30)
            lz = keyed([(0, n(6, 4)), (.2, n(6, 4, 14, 10)), (.45, n(6, 4, 14, 10)), (.6, n(10, 6, -10, -8)), (.85, n(10, 6, -10, -8)), (1, n(6, 4))])
            self.put("rest", 8.0, lambda t: add(ln, breathe(8 * t), lz(t), tz, flick(t)), 100)
            self.put("sleep", 6.0, lambda t: add(ln, breathe(3 * t, 1.6), n(22, 10, 26, 22), ears(-20), tz), 30)
    return Vole(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {**{("forest", s): [(58, 46, 36), (78, 63, 48), (99, 80, 59), (121, 99, 73), (143, 118, 88), (164, 138, 105), (184, 159, 125)] for s in (0, 1)},
            **{("desert", s): [(66, 38, 24), (86, 50, 31), (108, 64, 38), (130, 79, 47), (150, 95, 58), (168, 112, 72), (186, 134, 94)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (12, 8, 8)))
    PALE = dict(forest=(206, 170, 118), desert=(196, 188, 178)); HAND = dict(forest=(176, 140, 118), desert=(190, 146, 128))

    def fur(self, t, c, face, i, j, amp=1.0):
        """grizzled: single hairs tipped with black, others with yellow"""
        base = self.tone(t, c, face, i, j, i, j, len(c.key), amp); h = rnd(sum(map(ord, c.key)), i, j, 11)
        if self.v == "desert": return mul(base, .86) if h < .10 else base
        return mul(base, .86) if h < .12 else mix(base, (206, 164, 96), .20) if h > .86 else base

    def pale(self, c, i, j, k=1.0): return mul(self.PALE[self.v], k * (.90 + .13 * rnd(sum(map(ord, c.key)), i, j)))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role
        if r == "claw": return (120, 92, 78)
        if r == "tail": return self.fur(1.6, c, face, i, j) if face == "top" or face in ("east", "west") and j == 0 else self.pale(c, i, j, .96)
        if r == "paw": return mul(self.HAND[self.v], .86 if face == "bottom" else .94 + .1 * rnd(i, j))
        if r == "leg": return self.fur(3.2, c, face, i, j)
        v = self.spine(bone, y, z)[1]; edge = .24 + .05 * (rnd(int(z), 3) - .5)
        if v < edge: return self.pale(c, i, j, .94 if v > edge - .08 else 1)
        return self.fur(interp([(edge, 4.4), (.5, 3.6), (.8, 2.7), (1, 2.2)], v), c, face, i, j)
