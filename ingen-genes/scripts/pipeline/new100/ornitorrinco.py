"""InGen Genes, living animal of rivers - platypus. Few sharp blocks. Head in ornitorrinco_head.py.
Body measured on the outlines phylopic.org f11ede6b (public domain, seen from above), 61932f57 (S. Traver, CC0) and 162021b6 (R. T. Mason, CC0), only to take measurements: bill .13, head .15, trunk .44 and tail .28 of the length; trunk a quarter as wide as the animal is long.
One species, two real kinds: forest = Tasmania and the south (up to 3 kg, thick dark coat), desert slot = north Queensland (males about 1 kg, a quarter shorter, more reddish).
Identity: soft duck bill with a shield over the forehead, flat body carried low on legs that stand out to the sides, huge webbed hands, broad furry tail like a beaver's but with hair.
Fact (australian.museum/platypus; nre.tas.gov.au): total length 37-63 cm; the hands row in turn, the hind feet only steer; shuts eyes, ears and nose under water and finds its food with the bill, which it swings from side to side over the bottom; dives of 30-140 seconds, then floats and chews what is in its cheeks;
only the male has a spur of 12 mm on the ankle, whose poison hurts for days or months; out from dusk to dawn, by day in a burrow in the bank; growls when held. Guess: exact shades. Drawn one and a half times life size."""
from kit67 import *
from skin import *
import ornitorrinco_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "platypus", 3.7, .235, .30, True, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .42; DEADNECK = 0; CUTOUT = ("plume",); DIPS = ("hide", "burrow", "lurk", "swim", "dive")
FY = [4.0]; LIDS = dict(dive=((0, 1), (1, 1)), dabble=((0, 1), (1, 1)))
SHOW = ("walk", "dive", "dabble", "attack"); LENS, LIFT = 42, .8; CAMS = {}
LABEL = dict(forest="da Tasmânia", desert="do norte, de Queensland", walk="anda", dive="nada debaixo d'água", dabble="procura comida no fundo com o bico", attack="ferroa com o esporão", hide="entra na toca", swim="nada na superfície", rest="descansa")
INFO = dict(guide="forest", egg=(0x5A3B28, 0x4A5566), drops=[("minecraft:leather", 0, 1)], pt="Ornitorrinco", en="Platypus")
WALK, ROTARY = (0, .25, .5, .75), (0, .10, .5, .58)
CYCLE = dict(walk=(.46, 1.25, .64, .22, .02, 1.6, 4.0, 22, WALK), run=(.34, 1.6, .50, .30, .05, 4.0, 2.0, 28, WALK), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-7.4, 5.2, 1.7, 2.0, 3.2), h0=(-5.4, 5.5, 2.9, 3.0, 4.4), h1=(-1.6, 5.8, 3.8, 3.7, 5.6), b1=(4.0, 5.8, 4.1, 4.0, 6.0), b2=(9.0, 5.6, 3.8, 3.8, 5.5), b3=(12.4, 5.4, 3.3, 3.4, 4.8))
NK = dict(n0=(11.4, 5.4, 3.2, 3.3, 4.7), n1=(13.6, 5.3, 3.0, 3.0, 4.4), n2=(15.6, 5.2, 2.8, 2.7, 4.2))
PIV = dict(body=(0, 4.4), neck_1=(11.4, 5.4), neck_2=(13.6, 5.3), head=(16.6, 5.0), tail_1=(-6.8, 5.2))
TL = (3.6, 3.7, 3.7, 3.4)                                                                                                # lengths of the tail bones
TW = ((6, 3), (8, 2), (8, 2), (7, 1))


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
        L, (w, h) = TL[n], TW[n]; at = [box(f"tl{n}", (w, h, round(L) + 1), (0, 0, -L / 2 + .2), (0, 0, 0), "tail", .1 - .06 * n)]
        if n in (1, 2): at.append(box(f"tl{n}m", (4, 3, round(L) + 1), (0, .1, -L / 2 + .2), (0, 0, 0), "tail", .02 - .05 * n))
        if n == 3: at.append(box("tltip", (4, 1, 2), (0, 0, -L - .4), (0, 0, 0), "tail", -.12))
        if n == 0: bone("tail_1", "body", at, (-6, 0, 0))
        else: m.add(f"tail_{n + 1}", f"tail_{n}", (0, 0, -TL[n - 1]), ((3, 2, 1)[n - 1], 0, 0), at)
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
    m.add(f"{p}_upper", None, (k * 4.4, FY[0], 10.4), (14, 0, 0), [box(f"{p}_sh", (4, 4, 5), (k * .6, .3, 0), (0, 0, k * 14), "leg"), box(f"{p}_arm", (4, 3, 3), (k * 1.3, -.9, .1), (0, 0, k * 26), "leg", .05)])
    m.add(f"{p}_lower", f"{p}_upper", (k * 1.4, -1.5, 0), (-20, 0, 0), [box(f"{p}_for", (3, 3, 3), (k * .5, -.6, .1), (0, 0, k * 16), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (k * .9, -1.2, 0), (6, 0, 0), [box(f"{p}_paw", (4, 1, 4), (k * .5, -.4, .8), (0, k * 30, 0), "paw", .1), box(f"{p}_web", (7, 1, 4), (k * 2.0, -.5, 3.4), (0, k * 30, 0), "web", -.1), *claws(f"{p}_c", 5, 1.4, 5.4, -.45, k * 30)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 4.2, hip, -3.2), (-24, 0, 0), [box(f"{p}_th", (4, 4, 5), (k * .6, -.2, .3), (6, 0, k * 12), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (k * 1.1, -1.6, 0), (46, 0, 0), [box(f"{p}_gas", (3, 3, 3), (k * .5, -.7, 0), (4, 0, k * 10), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (k * .5, -1.4, 0), (-20, 0, 0), [box(f"{p}_can", (2, 2, 2), (k * .4, -.3, 0), (0, 0, 0), "paw", .1), box(f"{p}_spur", (1, 1, 2), (k * -.9, -.1, -1.2), (24, k * 30, 0), "spur", -.22)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -.7, 0), (-2, 0, 0), [box(f"{p}_paw", (4, 1, 4), (k * .7, -.2, 1.0), (0, k * 40, 0), "paw", 0), *claws(f"{p}_c", 4, 1.1, 3.8, -.25, k * 40)])


def fit():
    h = HIP; FY[0] = 3.3; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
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

    lids = {"l_lid": [0, 0, 0], "r_lid": [0, 0, 0]}

    class Platypus(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], tail(0))
            extra = {"walk": lambda t: tail(2, 0, 1 * S(2 * t), 0, 5 * S(t)), "run": lambda t: tail(8, 2 * S(2 * t), 2 * S(2 * t), 0, 6 * S(t))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def paddle(self, t, reach=50, spread=52, trail=8):
            """the hands row in turn, far out to the sides: forward with the web folded and the arm drawn in, back with the hand spread; the hind feet trail and steer"""
            p = {}
            for l, k, o in (("fl", 1, 0), ("fr", -1, .5)):
                s = S(t + o); d = max(0, S(t + o + .25))                                                                     # d = on the way forward
                p.update(fore_world(self.legs[l], 8 + reach * s, -14 + reach * s - 26 * d, 60 + reach * s - 60 * d, roll=-k * (spread - 26 * d)))
            for l, k in (("bl", 1), ("br", -1)): p.update(self.legs[l].world(68, 74, 84, 80 + trail * S(t + (0 if k > 0 else .5)), roll=-26 * k))
            return p

        def attack(self):
            """whirls round and drives the spurs of both hind legs in"""
            f, n = self.stand, self.neck; T = .9
            turn = keyed([(0, {"root": [0, 0, 0]}), (.20, {"root": [0, 96, 0]}), (.32, {"root": [0, 160, 0]}), (.56, {"root": [0, 160, 0]}), (.9, {"root": [0, 0, 0]})])
            k = [(0, f()), (.18, add(f(-.02, 4, fl=(.2, .2, 0), fr=(-.1, .2, 0)), n(-8, 0, 20, 16), jaw(12), tail(10, 6, 4, 2, 14))), (.32, add(f(.02, 16, bl=(.10, .5, 10), br=(.10, .5, 10)), n(-14, -6), jaw(16), tail(34, 12, 8, 4))),
                 (.40, add(f(.02, 14, bl=(-.55, .42, 60), br=(-.55, .42, 60)), n(-14, -6), jaw(22), tail(44, 14, 10, 6))), (.54, add(f(.02, 14, bl=(-.45, .40, 60), br=(-.45, .40, 60)), n(-12, -4), jaw(14), tail(40, 12, 8, 6))), (.70, add(f(-.02, 2, fl=(.1, .2, 0), fr=(-.1, 0, 0)), tail(12, 4, 2, 0, -10))), (.9, f())]
            kk = keyed(k); self.put("attack", T, lambda t: add(kk(t), turn(t)), 40, False); self.hit = .40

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
                s = 7 * t; q = lambda o: (.30 + .26 * S(s + o), .16 * max(0, S(s + o + .25)), 24 * S(s + o)); return add(f(-.10, 5, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s)), {"body": [0, 3 * S(s), 2 * S(s)]}, sway(t))
            self.put("dig", 4.0, dig, 140)
            self.put("eat", 4.0, lambda t: add(b0, dn, n(-3 + 3 * S(5 * t), 0, 16 * S(3 * t), 14 * S(3 * t)), jaw(10 * max(0, S(14 * t))), sway(t)), 110)

            def groom(t):
                """combs its flank with a hind foot, first the one side and then the other"""
                l, k, u = ("bl", 1, 2 * t) if t < .5 else ("br", -1, 2 * t - 1); e = ez(u, 0, .14) - ez(u, .86, 1); s = 12 * u
                return add(f(-.04, 0, **{l: (.34 * e + .14 * e * S(s), (.95 + .12 * S(s + .25)) * e, 30 * e)}), {"body": [0, 6 * k * e, -9 * k * e]}, n(4 * e, 2 * e, 24 * k * e, 20 * k * e), tail(0, 0, 0, 0, 12 * k * e))
            self.put("groom", 4.8, groom, 160)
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

            shut = {"l_lid": [0, 0, 0], "r_lid": [0, 0, 0]}
            # on the surface: head, back and tail just show; chews what it has in its cheeks
            self.put("swim", 1.0, lambda t: add(self.paddle(t, 34, 46), {"body": [-2 + 1.5 * S(2 * t), 3 * S(t), 2 * S(t)]}, n(-8, -4, -3 * S(t), -3 * S(t)), jaw(4 + 4 * S(3 * t)), tail(6, -2 + 2 * S(2 * t), 0, 0, -5 * S(t - .15))), 40)
            # under water, eyes shut: stretched out, the bill swings from side to side against the strokes
            self.put("dive", .8, lambda t: add(self.paddle(t, 54, 56), {"body": [2 * S(2 * t), 6 * S(t), 5 * S(t)]}, n(-2, 0, -12 * S(t), -14 * S(t)), tail(4 + 5 * S(2 * t), 3 * S(2 * t - .15), 4 * S(2 * t - .3), 0, -7 * S(t - .15))), 40)
            # over the bottom, head down: sweeps the bill left and right twice a second and shovels
            self.put("dabble", 2.0, lambda t: add(self.paddle(3 * t, 40, 50), {"root": [34, 0, 0], "body": [2 * S(4 * t), 5 * S(3 * t), 4 * S(3 * t)]}, n(-14 + 3 * S(6 * t), -10, 24 * S(3 * t), 22 * S(3 * t - .08)), jaw(6 + 6 * S(8 * t)), tail(16 + 5 * S(4 * t), 6, 4, 2, -9 * S(3 * t - .15))), 90)
    return Platypus(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {**{("forest", s): [(38, 26, 21), (54, 37, 28), (73, 49, 36), (93, 64, 45), (114, 80, 57), (136, 100, 73), (158, 122, 94)] for s in (0, 1)},
            **{("desert", s): [(48, 29, 20), (66, 40, 26), (87, 54, 34), (108, 69, 43), (130, 86, 55), (152, 105, 70), (176, 130, 92)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (12, 8, 8)))
    BILL = dict(forest=(86, 98, 116), desert=(98, 106, 118)); BELLY = dict(forest=(178, 158, 134), desert=(204, 172, 132)); PAW = (52, 46, 46)

    def sexed(self, c): return c.role == "spur" and not self.male or super().sexed(c)

    def fur(self, t, c, face, i, j, amp=1.0):
        """dense short coat, wet look: strands two pixels long"""
        k = sum(map(ord, c.key)); o = int(rnd(k, i, 3) * 2); r = rnd(k, ord(face[0]), i, (j + o) // 2)
        return self.ramp[max(0, min(6, round(t + amp * ((r - .5) * 1.2))))]

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if r == "claw": return (206, 190, 164) if face == "front" or j < rh - 1 else (150, 134, 112)
        if r == "spur": return (232, 216, 170) if n > .3 else (206, 184, 132)
        if r == "web": return mul((38, 34, 36), .9 + .15 * n) if face == "bottom" else mul((66, 60, 62), .84 if i % 2 else 1.06)                          # toes and the skin between them
        if r == "paw": return mul(self.PAW, .84 + .3 * n)
        if r == "tail": return mul(self.BELLY[self.v], .72 + .14 * n) if nr[1] < -.5 else self.fur(2.0 + (1 if n > .86 else 0), c, face, i, j, 1.3)                  # coarse bristles on top, worn almost bare below
        if r == "leg": return self.fur(2.4, c, face, i, j)
        v = self.spine(bone, y, z)[1]
        if v < .24 + .05 * n: return mul(self.BELLY[self.v], (.88 if v < .1 else .98) + .08 * n)
        return self.fur(interp([(.24, 4.4), (.45, 3.2), (1, 2.2)], v), c, face, i, j)
