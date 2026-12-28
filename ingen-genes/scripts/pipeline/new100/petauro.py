"""InGen Genes, living animal of forest and jungle - gliding possums. Few sharp blocks. Head in petauro_head.py.
Body measured on the outlines phylopic.org 59897ba2 (M. Michaud), fa9c205c and 735f29a4 (S. Traver), all Petaurus breviceps, CC0, only to take measurements.
Two real kinds: forest = sugar glider (Petaurus breviceps: blue-grey, cream belly, black stripe from the nose down the back, black end of the tail), desert slot = yellow-bellied glider for the jungle (Petaurus australis: half as large again, dusky brown,
yellow-orange belly, black feet, nearly black tail, larger ears).
Identity: a skin from the little finger to the first toe, folded along the flank like a hem while it runs and spread like a kite in the air; huge dark eyes; a tail longer than the body.
Fact (Wikipedia, Sugar glider; ADW, Petaurus): 24-30 cm in all, 115-140 g; glides 50 m and more and loses 1 m for every 1.8 m; the male has a bald scent gland on the forehead; sap, gum, nectar, insects; at night, in families of up to seven; barks at danger.
Guess: exact shades. Drawn about one and a half times life size, or nobody would see it."""
from kit67 import *
from skin import *
import petauro_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "glider", 7.6, .125, .15, True, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .42; DEADNECK = 0; CUTOUT = ("plume",); DIPS = ("cling", "clamber", "glide", "fly", "takeoff", "land")
FY = [7.4]
SHOW = ("glide", "clamber", "walk", "call"); LENS, LIFT = 40, 1.0; CAMS = dict(glide=dict(lens=30))
LABEL = dict(forest="petauro-do-açúcar, da floresta", desert="de barriga amarela, da selva", walk="anda", glide="plana", clamber="sobe no tronco", call="late: alarme", cling="lambe a seiva")
INFO = dict(guide="forest", egg=(0x8E949C, 0x2A2624), drops=[("minecraft:string", 0, 1)], pt="Petauro", en="Glider")
WALK, ROTARY = (0, .25, .5, .75), (0, .10, .5, .58)
CYCLE = dict(walk=(.44, .95, .60, .22, .03, 2.0, 4.0, 26, WALK), run=(.30, 1.75, .34, .36, .12, 9.0, 1.0, 34, ROTARY), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-4.2, 10.0, 2.1, 2.4, 2.0), h0=(-2.4, 10.2, 3.5, 3.7, 3.3), h1=(1.6, 10.5, 4.5, 4.5, 4.2), b1=(6.5, 10.4, 4.4, 4.5, 4.2), b2=(11, 10.3, 3.9, 4.2, 3.8), b3=(14.4, 10.4, 3.4, 3.8, 3.3))
NK = dict(n0=(13, 10.6, 3.3, 3.7, 3.2), n1=(15.4, 11.4, 3.1, 3.2, 3.1), n2=(17.6, 12.2, 2.9, 3.0, 3.0))
PIV = dict(body=(0, 7.6), neck_1=(13, 10.6), neck_2=(15.4, 11.4), head=(18.0, 12.4), tail_1=(-3.8, 10.6))
TL = (8.6, 9.0, 9.0, 8.4)                                                                                                # lengths of the tail bones
W1, W2, L1, L2 = 4.5, 6.0, 14.0, 19.0                                                                                    # the skin: width and length of the inner and the outer half
SHUT1, SHUT2 = -104, -174                                                                                                  # folded: up along the flank, and down again outside


def build(hip=HIP):
    m = D.Model(SP, .7, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.66, hs=.60, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso", wt=.50, wb=.72), *seg("body", "breast", "b2", "b3", "torso", wb=.76, o=(.5, 0))])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", hs=.7))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", hs=.62, wt=.52, wb=.74))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 10)
    hair = (7, 8, 8, 7)
    for n in range(4):
        L = TL[n]; at = [box(f"tl{n}", (3, 3, round(L) + 1), (0, 0, -L / 2 + .3), (0, 0, 0), "tail", .15 - .02 * n)]
        at += [box(f"pl{n}_{q}", (hair[n] - (q % 2), 1, round(L) + (3 if n == 3 else 1)), (0, 0, -L / 2 - (1.5 if n == 3 else .5)), (0, 0, 45 * q), "plume", -.3 - .01 * n) for q in range(4)]
        if n == 0: bone("tail_1", "body", at, (12, 0, 0))
        else: m.add(f"tail_{n + 1}", f"tail_{n}", (0, 0, -TL[n - 1]), ((-8, -14, -14)[n - 1], 0, 0), at)
    for s, k in (("l", 1), ("r", -1)): sail(m, s, k); fore(m, s, k); hind(m, s, k, hip)
    return m


def sail(m, s, k):
    """the gliding skin of one side: two leaves, folded once"""
    m.add(f"{s}_sail", "body", (k * 3.7, .5, 6.6), (0, 0, k * SHUT1), fine([box(f"{s}_s1", (round(W1 * 2), 1, round(L1 * 2)), (k * W1, 0, 0), (0, 0, 0), "sail")], 2))
    m.add(f"{s}_sail2", f"{s}_sail", (k * W1, -.5, 0), (0, 0, k * SHUT2), fine([box(f"{s}_s2", (round(W2 * 2), 1, round(L2 * 2)), (k * W2, 0, 0), (0, 0, 0), "sail")], 2))


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 2.5, FY[0], 12.4), (22, 0, 0), [box(f"{p}_sh", (3, 5, 4), (k * .5, .1, -.2), (-8, 0, k * 4), "leg"), box(f"{p}_arm", (2, 4, 3), (k * .4, -2.2, .1), (-10, 0, 0), "leg", .15)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.6, 0), (-30, 0, 0), [box(f"{p}_for", (2, 4, 2), (k * .1, -1.4, .1), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -3.2, 0), (8, 0, 0), [box(f"{p}_paw", (3, 1, 3), (0, -.4, .6), (0, 0, 0), "paw", 0), box(f"{p}_cl", (3, 1, 2), (0, -.45, 2.7), (8, 0, 0), "claw", -.2)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 2.7, hip, .4), (-34, 0, 0), [box(f"{p}_th", (3, 6, 5), (k * .6, -.7, .3), (6, 0, k * 3), "leg"), box(f"{p}_kn", (3, 3, 3), (k * .3, -2.8, .3), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.5, 0), (70, 0, 0), [box(f"{p}_gas", (2, 5, 3), (k * .1, -1.6, -.1), (4, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -3.6, 0), (-34, 0, 0), [box(f"{p}_can", (2, 3, 2), (0, -.7, 0), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -1.5, 0), (-2, 0, 0), [box(f"{p}_paw", (3, 1, 4), (0, -.2, .9), (0, 0, 0), "paw", 0), box(f"{p}_cl", (3, 1, 2), (0, -.3, 3.3), (6, 0, 0), "claw", -.2)])


def fit():
    h = HIP; FY[0] = 7.4; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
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

    def skin(o, dip=0):
        """o = 0 folded, 1 spread; dip = how far the edge hangs"""
        q = {}
        for s, k in (("l", 1), ("r", -1)): q[f"{s}_sail"] = [0, 0, k * o * (-SHUT1 + 4)]; q[f"{s}_sail2"] = [0, 0, k * (-o * SHUT2 + dip)]
        return q

    class Glider(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], ears(0), tail(0), skin(0))
            extra = {"walk": lambda t: add(tail(-2, 2 * S(2 * t), 2, 3 * S(2 * t), 5 * S(t)), skin(.03 + .02 * S(2 * t))), "run": lambda t: add(tail(-8 + 8 * S(t), 6 + 6 * S(t - .15), 12 + 7 * S(t - .3), 12 + 8 * S(t - .4)), skin(.07 + .06 * S(t)))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """a short lunge and a bite"""
            f, n = self.stand, self.neck; T = .7; up = tail(-20, 6, 8, 4)
            k = [(0, f()), (.14, add(f(-.10, -3), n(-10, 2), jaw(12), up)), (.26, add(f(-.06, 3, fl=(.45, .10, 0), fr=(.30, 0, 0)), n(8, -14), jaw(38), up)), (.34, add(f(-.08, 5, fl=(.5, 0, 0), fr=(.30, 0, 0)), n(16, -12), jaw(2), up)),
                 (.48, add(f(-.06, 3, fl=(.4, 0, 0), fr=(.2, 0, 0)), n(8, -8, 12, 8), jaw(4), up)), (.7, f())]
            self.put("attack", T, keyed(k), 30, False); self.hit = .34

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.4 * k * S(t), 0, 0]}
            flick = lambda t: {"l_ear": [18 * max(0, S(3 * t)) ** 6, 0, 0], "r_ear": [18 * max(0, S(2 * t + .4)) ** 6, 0, 0]}
            sway = lambda t, k=1: tail(3 * k * S(2 * t), 3 * k * S(2 * t - .1), 3 * k * S(2 * t - .2), 4 * k * S(2 * t - .3), 7 * k * S(t))
            sn = keyed([(0, n(14, 4)), (.12, n(26, 4, 12, 8)), (.26, n(28, 2, -12, -8)), (.36, n(0, -4)), (.46, n(-10, -8, 20, 14)), (.62, n(-10, -8, 20, 14)), (.70, n(-10, -6, -20, -14)), (.86, n(-10, -6, -20, -14)), (1, n(14, 4))])
            self.put("idle", 6.0, lambda t: add(f(-.012), breathe(5 * t), sn(t), flick(t), sway(t)), 90)
            lk = keyed([(0, n(-20, 6)), (.12, n(-20, 6, 22, 18)), (.38, n(-20, 6, 22, 18)), (.50, n(-20, 6, -22, -18)), (.80, n(-20, 6, -22, -18)), (1, n(-20, 6))])
            self.put("alert", 4.0, lambda t: add(f(0, -4), lk(t), breathe(5 * t), ears(8), tail(-6, 4, 0, 0), sway(t, .5)), 60)
            # sits up on its hind legs and spreads the skin a little: larger than it is
            self.put("display", 1.6, lambda t: add(f(.02, -14, fl=(.14, .5, 20), fr=(.14, .5, 20)), n(12, 2, 5 * S(t)), jaw(16 + 8 * S(4 * t)), ears(-14), skin(.42 + .05 * S(4 * t)), tail(8, 0, 0, 0, 10 * S(2 * t))), 60)
            # the bark: "wok, wok", the whole body jerks with it
            def bark(t):
                s = max(0, S(4 * t)) ** 2 * (t < .9); e = 1 - ez(t, .88, 1) - (1 - ez(t, 0, .08)); return add(f(0, -6 * e + 3 * s), n(-10 * e - 6 * s, 4), jaw(30 * s), ears(-10 * s), tail(-4 * e - 6 * s, 2, 4, 6 * s))
            self.put("call", 1.6, bark, 60, False)
            b0 = f(-.16, 7, fl=(.26, 0, 0), fr=(.26, 0, 0)); dn = self.reach(b0, 34, gap=.7); tu = tail(26, 2, -6, -10)

            def dig(t):
                if t < .56:
                    s = 8 * t / .5; q = lambda o: (.36 + .28 * S(s + o), .18 * max(0, S(s + o + .25)), 32 * S(s + o)); return add(f(-.16, 7, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s)), {"body": [0, 0, 1.4 * S(s)]}, tu, sway(t))
                k = ez(t, .56, .60) - ez(t, .94, 1); return add(b0, dn, n(-6 * k + 3 * k * S(6 * t), 0, 0, 0, 10 * k * S(3 * t)), jaw(k * (8 + 8 * S(20 * t))), tu, sway(t))
            self.put("dig", 8.0, dig, 220)
            self.put("eat", 4.0, lambda t: add(b0, dn, n(-5 + 3 * S(4 * t), 0, 0, 0, 10 * S(2 * t)), jaw(8 + 8 * S(14 * t)), tu, sway(t)), 100)
            base = f(-.12, 4, fl=(.10, 0, 0), fr=(.18, 0, 0)); lap = self.reach(base, 26, gap=-.3)
            self.put("drink", 3.0, lambda t: add(base, lap, n(1.5 * S(8 * t)), jaw(5 + 5 * S(8 * t)), tail(14), sway(t, .5)), 60)
            ln = {}
            for l, k in (("fl", 1), ("fr", -1)): ln.update(fore_world(self.legs[l], 50, -84, -10, roll=-8 * k))
            for l, k in (("bl", 1), ("br", -1)): ln.update(self.legs[l].world(-76, 74, -80, 0, roll=-12 * k))
            low = min(-q[1] for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_") or b == "body" for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, ln, {"root": (0, 0, 0)}).values())
            ln = add(ln, H.root(-low), {"body": [0, 0, 0]}); tz = tail(6, 2, 2, 0, 38)
            lz = keyed([(0, n(0, 0)), (.2, n(0, 0, 16, 12)), (.45, n(0, 0, 16, 12)), (.6, n(8, 0, -10, -8)), (.85, n(8, 0, -10, -8)), (1, n(0, 0))])
            self.put("rest", 8.0, lambda t: add(ln, breathe(4 * t), lz(t), tz, flick(t)), 80)
            chin = self.reach(ln, 6, gap=.2)
            self.put("sleep", 6.0, lambda t: add(ln, chin, breathe(2 * t, 1.5), n(0, 0, 30, 20), tz, tail(0, 0, 0, 0, 10)), 24)
            # ---- flat on the trunk of a tree: the wall is its ground; root turns about the ground point
            rz = 1 if H.BA.world(self.m, "head", {}, {"root": [0, 0, 1]})[1][2] < H.BA.world(self.m, "head", {}, {})[1][2] else -1; wall = lambda a=1: {"root": [-90 * a, 0, 0], "root@pos": [0, 7 * a, rz * 13 * a]}
            LG = ("fl", "br", "fr", "bl"); spread = {}
            for l, k in (("fl", 1), ("fr", -1), ("bl", 1), ("br", -1)): spread[l + "_upper"] = [0, 0, -24 * k]
            low = add(f(-.26), spread, skin(.12)); step = lambda t: add(f(-.26, 0, **{l: (.24 * S(t + o), .10 * max(0, S(t + o + .25)), 0) for l, o in (("fl", 0), ("br", .08), ("fr", .5), ("bl", .58))}), spread, skin(.12 + .03 * S(2 * t)))
            lick = keyed([(0, n(22, 10)), (.40, n(22, 10)), (.46, n(-24, -4, 20, 14)), (.62, n(-24, -4, 20, 14)), (.68, n(-24, -4, -24, -16)), (.86, n(-24, -4, -24, -16)), (1, n(22, 10))])
            self.put("cling", 6.0, lambda t: add(low, lick(t), n(4 * S(12 * t) * (t < .4)), jaw(6 + 6 * S(12 * t) if t < .4 else 0), breathe(4 * t), tail(-14, 6, 8 + 3 * S(t), 8 + 5 * S(t - .1), 6 * S(t)), flick(t), wall()), 110)
            self.put("clamber", .44, lambda t: add(step(t), n(-14, -4, 5 * S(t)), {"body": [0, 5 * S(t), 0]}, tail(-14, 6, 8, 8, -6 * S(t)), wall()), 32)
            # ---- in the air: the four limbs hold the skin like the corners of a kite, the tail steers
            def kite(o, w=0, reach=0):
                q = {}
                for l, k in (("fl", 1), ("fr", -1)): q = add(q, fore_world(self.legs[l], *[v + reach for v in (-30, -22, -16)], roll=-k * (82 + w)))
                for l, k in (("bl", 1), ("br", -1)): q = add(q, self.legs[l].world(26 + reach, 34 + reach, 30 + reach, 26 + reach, roll=-k * (82 - w)))
                q = {b: [v * o for v in a] for b, a in q.items()}; return add(q, skin(o))
            air = lambda t, o=1: add(kite(o, 2.5 * S(t)), {f"{s}_sail2": [0, 0, k * (4 * S(5 * t) + 3)] for s, k in (("l", 1), ("r", -1))}, n(-8, -8, 3 * S(t)), tail(-14, 8 + 2 * S(2 * t), 13 + 3 * S(2 * t - .1), 13 + 4 * S(2 * t - .2), 7 * S(t)), ears(-20))
            for nm in ("glide", "fly"): self.put(nm, 1.2, air, 48)
            tk = keyed([(0, add(f(-.22, 4), tail(-10), ears(-10))), (.30, add(f(-.30, 6), n(-14, -6), tail(-16), ears(-16))), (.55, add(kite(.55), n(-10, -8), tail(-10, 6, 8, 8), ears(-20))), (1, air(0))])
            self.put("takeoff", .4, tk, 30, False)
            # just before the trunk: body upright, all four feet ahead, the skin a brake
            self.put("land", .8, lambda t: add(kite(.80, 3 * S(2 * t), -34), n(20, 6), tail(-34, 4, 8, 8 + 4 * S(2 * t)), {"root": [-52, 0, 0], "root@pos": [0, 3, rz * 6]}), 32)
    return Glider(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {**{("forest", s): [(66, 68, 74), (84, 87, 93), (103, 106, 113), (122, 126, 133), (141, 145, 151), (160, 164, 169), (180, 183, 187)] for s in (0, 1)},
            **{("desert", s): [(44, 36, 32), (58, 48, 42), (73, 61, 53), (89, 75, 65), (106, 91, 79), (124, 108, 94), (144, 128, 112)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (30, 24, 24)))
    INK = dict(forest=(38, 34, 36), desert=(26, 21, 20)); PALE = dict(forest=(236, 226, 204), desert=(232, 178, 84)); HEM = dict(forest=(242, 238, 228), desert=(238, 204, 132))

    def fur(self, t, c, face, i, j, amp=1.0): return self.tone(t, c, face, i, j, i, j, len(c.key), amp)
    def ink(self, c, i, j, k=1.0): return mul(self.INK[self.v], k * (.86 + .3 * rnd(len(c.key), i, j)))
    def pale(self, c, i, j, k=1.0): return mul(self.PALE[self.v], k * (.93 + .1 * rnd(sum(map(ord, c.key)), i, j)))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; ax = abs(x); yb = self.v == "desert"
        if r == "claw": return (206, 190, 170) if not yb and i % 2 == 0 else (120, 104, 92) if i % 2 == 0 else None if face in ("top", "bottom", "front") else (150, 134, 118)
        if r == "sail":
            out = abs(q[0]) + (W1 if bone.endswith("2") else 0); e = W1 + W2 - out                                          # from the flank, and to the free edge
            if e < .75: return mul(self.HEM[self.v], .94 + .08 * rnd(i, j))
            if e < 2.4: return self.ink(c, i, j, 1.25)
            if face == "bottom" and not bone.endswith("2"): return self.pale(c, i, j, .92)
            return self.fur(3.6 - .12 * out, c, face, i // 2, j // 2, .8)
        if r in ("plume", "tail"):
            n = int(bone[-1]); d = sum(TL[:n - 1]) + abs(q[2]); L = sum(TL); dark = interp([(0, 0), (L * .56, 0), (L * .72, 1)], d) if not yb else interp([(0, .25), (L * .3, .9), (L, 1)], d)
            if r == "plume":
                if face not in ("top", "bottom"): return None
                k = sum(map(ord, c.key)); a = abs(i - (rw - 1) / 2) / (rw / 2); jag = rnd(k, i * 2 > rw, j // 2, 7)
                if a > .98 - .34 * jag: return None
                if n == 4 and d > L + 2.6 * (rnd(k, i, 3) - .35) + 1.4 * (1 - a): return None
            return self.ink(c, i, j, 1.15) if rnd(i, j, len(c.key)) < dark else self.fur(3.4, c, face, i, j)
        if r == "paw": return self.ink(c, i, j) if yb else ((196, 152, 142) if face in ("bottom", "front") else (178, 160, 156))
        if r == "leg":
            if yb: return self.ink(c, i, j, 1.2) if bone.endswith(("lower", "foot", "toe")) else self.fur(2.0, c, face, i, j)
            return self.pale(c, i, j) if bone.endswith("lower") and face in ("east", "west") and nx * (1 if bone[1] == "l" else -1) < 0 else self.fur(3.0, c, face, i, j)
        v = self.spine(bone, y, z)[1]; edge = .36 + .05 * (rnd(int(z), 3) - .5)
        if v < edge: return self.pale(c, i, j, .96 if v > edge - .1 else 1)
        w = interp([(-5, .7), (4, 1.0), (14, 1.3), (20, 1.4)], z)
        if v > .75 and ax < w + .35 * (rnd(int(z), 9) - .5): return self.ink(c, i, j)
        return self.fur(interp([(edge, 4.2), (.6, 3.6), (1, 2.8)], v), c, face, i, j)
