"""InGen Genes, living animal of wet ground - star-nosed mole. Few sharp blocks. Head in toupeira_head.py.
Body measured on the outlines phylopic.org 823fa387 (B. Lang, Talpa europaea), 0465d81c (S. Traver, Talpa europaea) and 09ca6201 (Talpidae), all CC0, only to take measurements.
Two real kinds of one species: forest = northern (Condylura cristata cristata), desert slot = southern, of the swamps (C. c. nigra, once parva): smaller.
Identity: a star of 22 pink rays round the nose, never still; a barrel without a neck or ears; broad scaly hands turned outwards; a ringed tail, thin at its root and fat in the middle.
Fact (ADW, Condylura cristata; Zenodo 6671950): head and body 96-128 mm, tail 65-84 mm, 27-75 g; blackish brown, paler below; the rays touch up to 12 things a second; swims well, also under ice, hands and feet in turn;
awake by day and night, also in winter, when the tail stores fat; tunnels in wet soil, pushes up molehills, many end under water; worms, leeches, water insects. Guess: the southern one browner. Drawn twice life size, or nobody would see the star."""
from kit67 import *
from skin import *
import toupeira_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "star_nosed_mole", 4.6, .125, .15, True, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .42; DEADNECK = 0; CUTOUT = ("plume",); DIPS = ("hide", "burrow", "lurk", "swim")
FY = [4.4]
SHOW = ("walk", "dig", "hide", "swim"); LENS, LIFT = 42, .8; CAMS = {}
LABEL = dict(forest="do norte", desert="do sul, do pântano", walk="anda", dig="acha a minhoca com a estrela", hide="entra na terra", lurk="espia do buraco", swim="nada", call="guincha")
INFO = dict(guide="forest", egg=(0x2A2422, 0xE58A94), drops=[("minecraft:clay_ball", 0, 1)], pt="Toupeira-nariz-de-estrela", en="Star-nosed Mole")
WALK, ROTARY = (0, .25, .5, .75), (0, .10, .5, .58)
CYCLE = dict(walk=(.40, 1.05, .62, .22, .02, 1.2, 4.0, 22, WALK), run=(.26, 1.5, .48, .30, .05, 3.0, 2.0, 28, WALK), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-9.6, 6.6, 2.3, 3.0, 2.4), h0=(-7.4, 7.0, 4.3, 4.6, 4.1), h1=(-2.6, 7.3, 5.4, 5.0, 5.3), b1=(3.6, 7.1, 5.2, 4.8, 5.3), b2=(8.6, 6.6, 4.6, 4.4, 5.0), b3=(11.8, 6.2, 4.0, 4.0, 4.4))
NK = dict(n0=(10.8, 6.2, 3.9, 3.9, 4.3), n1=(12.8, 5.9, 3.5, 3.6, 3.8), n2=(14.6, 5.6, 3.1, 3.2, 3.3))
PIV = dict(body=(0, 4.6), neck_1=(10.8, 6.2), neck_2=(12.8, 5.9), head=(15.0, 5.5), tail_1=(-9.0, 6.4))
TL = (4.4, 4.8, 4.8, 4.8)                                                                                                # lengths of the tail bones


def build(hip=HIP):
    m = D.Model(SP, .7, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.66, hs=.60, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso", wt=.50, wb=.70), *seg("body", "breast", "b2", "b3", "torso", wb=.76, o=(.5, 0))])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", hs=.7))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", hs=.62, wt=.52, wb=.74))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 4)
    for n in range(4):
        L, w = TL[n], (2, 3, 3, 2)[n]; at = [box(f"tl{n}_{q}", (w - q * (w > 2), w - q * (w > 2), round(L) + 1), (0, 0, -L / 2 + .2), (0, 0, 45 * q), "tail", .1 - .08 * n) for q in (0, 1)]
        if n == 3: at.append(box("tuft", (2, 2, 3), (0, 0, -L - .6), (0, 0, 45), "tuft", -.35))
        if n == 0: bone("tail_1", "body", at, (-14, 0, 0))
        else: m.add(f"tail_{n + 1}", f"tail_{n}", (0, 0, -TL[n - 1]), ((6, 4, 2)[n - 1], 0, 0), at)
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def claws(key, n, w, z, y, yaw, L=2):
    """n nails side by side at the edge of a hand that is turned by yaw"""
    a = math.radians(yaw); out = []
    for i in range(n):
        x = (i - (n - 1) / 2) * w; out.append(box(f"{key}{i}", (1, 1, L), (x * math.cos(a) + z * math.sin(a), y, z * math.cos(a) - x * math.sin(a)), (10, yaw + 7 * (i - (n - 1) / 2), 0), "claw", -.25))
    return out


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 4.0, FY[0], 10.0), (14, 0, 0), [box(f"{p}_sh", (3, 4, 4), (k * .5, .4, 0), (0, 0, k * 10), "leg"), box(f"{p}_arm", (3, 3, 3), (k * .8, -1.0, .2), (0, 0, k * 14), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (k * .5, -1.8, 0), (-20, 0, 0), [box(f"{p}_for", (3, 2, 3), (k * .5, -.6, .2), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (k * .5, -1.4, 0), (6, 0, 0), [box(f"{p}_paw", (6, 1, 5), (k * .8, -.5, 1.0), (0, k * 34, k * -4), "paw", 0), *[c for c in claws(f"{p}_c", 5, 1.2, 4.0, -.5, k * 34)]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 3.0, hip, -5.4), (-24, 0, 0), [box(f"{p}_th", (3, 4, 4), (k * .7, -.4, .3), (6, 0, k * 6), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (k * .4, -2.0, 0), (46, 0, 0), [box(f"{p}_gas", (2, 3, 3), (k * .4, -.8, 0), (4, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -1.9, 0), (-20, 0, 0), [box(f"{p}_can", (2, 2, 2), (k * .4, -.3, 0), (0, 0, 0), "paw", .05)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -.7, 0), (-2, 0, 0), [box(f"{p}_paw", (3, 1, 5), (k * .6, -.2, 1.2), (0, k * 14, 0), "paw", 0), *claws(f"{p}_c", 3, 1.0, 4.4, -.25, k * 14)])


def fit():
    h = HIP; FY[0] = 4.4; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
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
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda k: k * k * (3 - 2 * k))((t - a) / (b - a))
    tail = lambda a, b=0, c=0, d=0, y=0: {"tail_1": [a, y, 0], "tail_2": [b, y * .9, 0], "tail_3": [c, y * .8, 0], "tail_4": [d, y * .6, 0]}

    def star(t=0, stir=1, shut=0):
        """the rays: each group beats on its own; shut = drawn together to a point"""
        q = {}
        for s, k in (("l", 1), ("r", -1)):
            o = .18 if k > 0 else 0
            q[f"{s}_star1"] = [20 * shut + 13 * stir * S(t + o), 0, 0]; q[f"{s}_star2"] = [0, k * (-26 * shut + 14 * stir * S(t + .3 + o)), 0]; q[f"{s}_star3"] = [-20 * shut + 13 * stir * S(t + .62 + o), 0, 0]
        return q

    class Mole(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], tail(0))
            beat = {"rest": 8, "sleep": 0, "call": 6, "attack": 2, "hide": 4, "burrow": 4}.get(name, max(2, round(length * 5)))              # touches the ground about ten times a second; a slower beat is what the eye can follow
            extra = {"walk": lambda t: tail(0, 0, 2 * S(2 * t), 2 * S(2 * t), 4 * S(t)), "run": lambda t: tail(6, 3 * S(2 * t), 3 * S(2 * t), 0, 6 * S(t))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t), star(beat * t, .15 if name in ("sleep", "burrow") else .4 if name == "rest" else 1, 1 if name in ("sleep", "burrow") else 0)), n, loop)

        def attack(self):
            """a snap at what the star has just touched"""
            f, n = self.stand, self.neck; T = .6
            k = [(0, f()), (.12, add(f(-.06), n(-14, -4), jaw(14))), (.22, add(f(-.04, 2, fl=(.3, .1, 0), fr=(.2, 0, 0)), n(10, -4), jaw(34))), (.30, add(f(-.06, 3, fl=(.3, 0, 0), fr=(.2, 0, 0)), n(14, 0), jaw(2))), (.42, add(f(-.04, 2, fl=(.2, 0, 0)), n(6, 0, 8, 6), jaw(3))), (.6, f())]
            self.put("attack", T, keyed(k), 24, False); self.hit = .30

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.5 * k * S(t), 0, 0]}
            sway = lambda t, k=1: tail(0, 1 * k * S(2 * t), 1 * k * S(2 * t), 2 * k * S(2 * t), 6 * k * S(t))
            sn = keyed([(0, n(10, 6)), (.14, n(12, 8, 16, 14)), (.28, n(10, 6, -14, -12)), (.38, n(-10, -10)), (.48, n(-14, -12, 14, 12)), (.62, n(-14, -12, -14, -12)), (.74, n(8, 6, -8, -6)), (.88, n(12, 8, 10, 8)), (1, n(10, 6))])
            self.put("idle", 6.0, lambda t: add(f(-.012), breathe(6 * t), sn(t), sway(t)), 100)
            lk = keyed([(0, n(-20, -12)), (.12, n(-20, -12, 20, 16)), (.38, n(-22, -14, 20, 16)), (.50, n(-20, -12, -20, -16)), (.80, n(-22, -14, -20, -16)), (1, n(-20, -12))])
            self.put("alert", 4.0, lambda t: add(f(0, -7), lk(t), breathe(6 * t), sway(t, .4)), 70)
            self.put("display", 1.6, lambda t: add(f(.02, -12, fl=(.2, .3, 14), fr=(.2, .3, 14)), n(-10, -8, 6 * S(t)), jaw(14 + 8 * S(4 * t)), sway(t)), 50)
            sq = lambda t: max(0, S(3 * t)) ** 2 * (t < .9)
            self.put("call", 1.0, lambda t: add(f(0, -3 * sq(t)), n(-12 * sq(t), -6 * sq(t)), jaw(24 * sq(t)), sway(t, .5)), 40, False)
            b0 = f(-.10, 5, fl=(.22, 0, 0), fr=(.22, 0, 0)); dn = self.reach(b0, 22, gap=.9)

            def dig(t):
                """both hands shovel sideways; then the star feels over the hole, and the worm is gone"""
                if t < .56:
                    s = 9 * t / .5; q = lambda o: (.30 + .26 * S(s + o), .16 * max(0, S(s + o + .25)), 24 * S(s + o)); return add(f(-.10, 5, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s)), {"body": [0, 3 * S(s), 2 * S(s)]}, sway(t))
                k = ez(t, .56, .60) - ez(t, .94, 1); return add(b0, dn, n(-3 * k + 3 * k * S(9 * t), 0, 0, 0, 12 * k * S(3 * t)), jaw(k * 14 * max(0, S(18 * t))), sway(t))
            self.put("dig", 8.0, dig, 240)
            self.put("eat", 4.0, lambda t: add(b0, dn, n(-3 + 3 * S(5 * t), 0, 0, 0, 12 * S(2 * t)), jaw(12 * max(0, S(14 * t))), sway(t)), 110)
            base = f(-.08, 3, fl=(.10, 0, 0), fr=(.14, 0, 0)); lap = self.reach(base, 18, gap=.1)
            self.put("drink", 3.0, lambda t: add(base, lap, n(1.5 * S(7 * t)), jaw(5 + 5 * S(7 * t)), sway(t, .5)), 60)
            ln = add(f(-.30), {"body": [0, 0, 0]}); lz = keyed([(0, n(8, 2)), (.2, n(8, 2, 14, 10)), (.45, n(8, 2, 14, 10)), (.6, n(10, 4, -10, -8)), (.85, n(10, 4, -10, -8)), (1, n(8, 2))]); tz = tail(-2, 0, 0, 0, 24)
            self.put("rest", 8.0, lambda t: add(ln, breathe(5 * t), lz(t), tz), 90)
            self.put("sleep", 6.0, lambda t: add(ln, breathe(2 * t, 1.6), n(16, 6, 26, 22), tz, tail(0, 0, 0, 0, 10)), 24)

            def hide(t):
                """head first into the ground, shovelling"""
                s = 7 * t; q = lambda o: (.30 + .28 * S(s + o), .18 * max(0, S(s + o + .25)), 26 * S(s + o)); k = ez(t, .22, .97)
                return add(f(-.10, 6, fl=q(0), fr=q(.5)), n(26, 14), H.root(-25 * k), {"root": [50 * ez(t, .10, .4) - 40 * ez(t, .7, 1), 0, 0], "body": [0, 4 * S(s), 3 * S(s)]}, tail(-4, 0, 0, 0, 14 * S(4 * t)))
            self.put("hide", 1.2, hide, 40)
            self.put("burrow", 2.0, lambda t: add(f(), H.root(-26)), 4)
            up = lambda t: {"root": [-30, 0, 0]}
            self.put("lurk", 3.0, lambda t: add(f(0, 0, fl=(.3, .3, 20), fr=(.3, .3, 20)), up(t), n(84, 40, 18 * S(t), 16 * S(t)), tail(-34), H.root(-12.0 + 1.0 * S(2 * t))), 70)

            def swim(t):
                """hand and opposite foot in turn, the body winds from side to side"""
                q = {}
                for l, o in (("fl", 0), ("br", 0), ("fr", .5), ("bl", .5)): q[l] = (.10 + .52 * S(t + o), .10 * max(0, S(t + o + .25)), 34 * S(t + o))
                return add(f(.10, 0, **q), n(-6, -4, -7 * S(t), -7 * S(t)), {"body": [0, 7 * S(t), 0]}, tail(6, 2, 2, 2, -13 * S(t - .15)))
            self.put("swim", .6, swim, 40)
    return Mole(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {**{("forest", s): [(26, 23, 25), (36, 32, 34), (47, 42, 44), (59, 53, 54), (72, 65, 64), (86, 78, 75), (102, 93, 88)] for s in (0, 1)},
            **{("desert", s): [(40, 30, 26), (52, 40, 34), (65, 50, 42), (79, 62, 52), (94, 75, 62), (110, 89, 74), (128, 106, 88)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (12, 8, 8)))
    HAND = dict(forest=(178, 142, 130), desert=(188, 150, 132)); RAY = dict(forest=(232, 132, 142), desert=(236, 146, 146))

    def fur(self, t, c, face, i, j, amp=1.0): return self.tone(t, c, face, i, j, i, j, len(c.key), amp)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid") or "_star" in bone: return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role
        if r == "claw": return (232, 214, 192) if face == "front" or j < rh - 1 else (206, 180, 158)
        if r == "tuft":
            if face in ("front", "back"): return None
            return None if rnd(i, j, len(c.key), 5) < .25 + .2 * j else self.fur(1.6, c, face, i, j)
        if r == "tail":
            n = int(bone[-1]); d = sum(TL[:n - 1]) + abs(q[2]); base = mix(self.HAND[self.v], self.RAMP[(self.v, 0)][3], .62)                # ringed, scaly, with coarse hair
            return mul(base, .74 if int(d) % 2 else 1.02) if rnd(i, j, n, len(c.key)) > .22 else self.fur(1.2, c, face, i, j)
        if r == "paw":
            p = self.HAND[self.v]; return mul(p, .80 if (i + j) % 2 and face == "top" else .94 if face == "bottom" else 1.0)                    # scales
        if r == "leg": return self.fur(2.2, c, face, i, j)
        v = self.spine(bone, y, z)[1]
        return self.fur(interp([(0, 4.9), (.30, 4.3), (.55, 3.0), (1, 2.0)], v), c, face, i, j)
