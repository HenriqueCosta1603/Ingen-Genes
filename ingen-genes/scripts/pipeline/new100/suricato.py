"""InGen Genes, living animal of the savanna - meerkats. Few sharp blocks. Head in suricato_head.py.
Body measured on the outlines phylopic.org a7243ae1, 3f51cce3 (A. Wilson), 44ead7ca (M. Michaud) and 71cc5f62 (T. M. Keesey), all CC0, only to take measurements; 120 model pixels = 1 m (head and body 28 cm, tail 21 cm, some 30 cm tall when it stands up).
Two real kinds: forest = Kalahari and South African meerkat (Suricata suricatta suricatta, dry savanna: darker, grizzled brown), desert = Namib meerkat (S. s. majoriae: paler). Source for the shade: Zenodo 5698475 and ADW, "darker in the south".
Identity: slim body, 8 to 10 dark bands across the rear half of the back, thin yellowish tail with a black tip, black eye patches, small black ears, long digging claws; stands upright on heels and tail.
Fact (Wikipedia; ADW; Zenodo 5698475): 24.5-29 cm, tail 19-24 cm, 620-970 g; packs of 3-30; one stands guard on a mound and barks, all run to the burrow; sunbathes at the den in the morning; sleeps under the ground; digs for beetles and scorpions, immune to their venom; mobs snakes. Guess: exact shades."""
from kit67 import *
from skin import *
import suricato_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "meerkat", 11.5, .1333, .16, True, "brachiosaurus"
SHUT = (0, 0, -.34); SHUTX = .27; DEADNECK = 0; CUTOUT = ("ear",); DIPS = ("hide", "burrow", "lurk")
FY = [10.8]
SHOW = ("watch", "dig", "hide", "bask"); LENS, LIFT = 42, .9; CAMS = {n: dict(lens=31, target=[0, .4, z]) for n, z in (("watch", 1.75), ("bask", 1.75), ("dig", 1.5))}
LABEL = dict(forest="do Kalahari", desert="do Namibe", walk="anda", run="corre", watch="em pé de vigia", dig="cava atrás de comida", hide="some no buraco", bask="toma sol de manhã", lurk="espia do buraco")
INFO = dict(guide="forest", egg=(0xB99A74, 0x2E2623), drops=[("minecraft:bone", 0, 1)], pt="Suricato", en="Meerkat")
WALK, ROTARY = (0, .25, .5, .75), (0, .42, .12, .54)                                              # bl, fl, br, fr; bounding gallop: hind feet, then fore feet
CYCLE = dict(walk=(.50, .90, .64, .16, .012, 1.0, 1.2, 26, WALK), run=(.30, 1.25, .30, .30, .06, 6.0, .6, 36, ROTARY), t=1.0, w=8, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-3.6, 12.6, 1.9, 2.6, 1.7), h0=(-1.6, 12.4, 3.0, 3.9, 2.7), h1=(2, 12.8, 3.5, 4.6, 3.4), b1=(7, 13, 3.7, 5.2, 3.6), b2=(12, 12.7, 3.6, 5.1, 3.5), b3=(16.5, 12.6, 3.0, 4.2, 2.9), b4=(19, 13.2, 2.8, 3.6, 2.5))
NK = dict(n0=(17.6, 13.4, 2.7, 3.5, 2.5), n1=(21, 16, 2.5, 3.0, 2.3), n2=(24, 18.6, 2.4, 2.6, 2.2))
PIV = dict(body=(0, 11.5), neck_1=(17.6, 13.4), neck_2=(21, 16), head=(24, 18.8), tail_1=(-3.6, 13.0))


def build(hip=HIP):
    m = D.Model(SP, .3, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.62, wb=.64, hs=.64, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=0, wb=.8, hs=.8), *seg("body", "hip", "h0", "h1", "torso", diag=1), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso", diag=1), *seg("body", "breast", "b3", "b4", "torso", diag=1, wb=.76, hs=.8, o=(.5, 0))])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", diag=1, hs=.8))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", diag=1, hs=.8))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 4)
    bone("tail_1", "body", [box("tl1", (3, 3, 7), (0, 0, -3.0), (0, 0, 0), "tail", -.2)], (-34, 0, 0))
    m.add("tail_2", "tail_1", (0, 0, -6.2), (10, 0, 0), [box("tl2", (2, 2, 7), (0, 0, -3.0), (0, 0, 0), "tail", .15)])
    m.add("tail_3", "tail_2", (0, 0, -6.2), (16, 0, 0), [box("tl3", (2, 2, 7), (0, 0, -3.0), (0, 0, 0), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -6.2), (10, 0, 0), [box("tl4", (2, 2, 7), (0, 0, -3.0), (0, 0, 0), "tail", -.2)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 2.0, FY[0], 16.8), (20, 0, 0), [box(f"{p}_sh", (2, 5, 4), (k * .7, .2, -.1), (-8, 0, k * 5), "leg"), box(f"{p}_arm", (2, 4, 3), (k * .3, -2.9, .1), (-10, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -4.2, 0), (-26, 0, 0), [box(f"{p}_for", (2, 6, 2), (0, -2.0, .1), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -4.4, 0), (6, 0, 0), [box(f"{p}_paw", (3, 1, 3), (0, -.8, .8), (0, 0, 0), "paw", .15), box(f"{p}_cl", (3, 1, 2), (0, -.9, 3.0), (6, 0, 0), "claw", -.12)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 2.0, hip, 0), (-30, 0, 0), [box(f"{p}_th", (3, 6, 5), (k * .5, -1.4, 0), (6, 0, k * 3), "leg"), box(f"{p}_kn", (2, 3, 3), (k * .3, -3.6, .2), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -4.6, 0), (72, 0, 0), [box(f"{p}_gas", (2, 4, 3), (0, -1.2, -.2), (4, 0, 0), "leg", .05), box(f"{p}_tib", (2, 3, 2), (0, -3.8, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -4.8, 0), (-38, 0, 0), [box(f"{p}_can", (2, 5, 2), (0, -1.9, 0), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -3.9, 0), (-4, 0, 0), [box(f"{p}_paw", (3, 1, 3), (0, -.5, .8), (0, 0, 0), "paw", .15), box(f"{p}_cl", (3, 1, 1), (0, -.6, 2.6), (0, 0, 0), "claw", -.12)])


def fit():
    h = HIP; FY[0] = 10.8; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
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
    ears = lambda a=0, b=None: {"l_ear": [0, -a, 0], "r_ear": [0, a if b is None else b, 0]}

    class Kat(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def clear(self, a):
            if not any(a is self.A.get(n) for n in DIPS): super().clear(a)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(ears(), *[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names])
            up = {"walk": 46, "run": 60, "display": 0}.get(name)                                                                       # the tail is carried high
            extra = (lambda t: {"tail_1": [up, 0, 0], "tail_2": [6, 5 * S(t), 0], "tail_3": [-4, 5 * S(t - .1), 0]}) if up else lambda t: {}
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            f, n = self.stand, self.neck; T = .5
            k = [(0, f()), (.12, add(f(-.10, -4, fl=(-.05, 0, 0)), n(-14, 6), jaw(8))), (.24, add(f(-.10, 5, fl=(.24, .02, 0), fr=(.18, 0, 0)), n(26, -12), jaw(34))), (.32, add(f(-.10, 6, fl=(.24, 0, 0), fr=(.18, 0, 0)), n(28, -10, 0, 0, 10), jaw(2))), (.5, f())]
            self.put("attack", T, keyed(k), 24, False); self.hit = .28

        def upright(self, a=-78, arms=(14, -44, 14), thigh=-46, spread=6, sway=0):
            """on its heels, the tail as a third leg, the hands before the belly"""
            hp = {**self.legs["bl"].world(thigh, 40, -84, 0, roll=-spread), **self.legs["br"].world(thigh, 40, -84, 0, roll=spread)}
            r = -min(-q[1] for b in ("bl_foot", "bl_toe") for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, hp, {"root": (0, 0, 0)}).values()); p = add(hp, H.root(r), {"body": [a, sway, 0]})
            for l, k in (("fl", 1), ("fr", -1)):
                sh = self.shoulder(a, self.legs[l]); q = fore_world(self.legs[l], *arms, roll=4 * k); q[l + "_upper@pos"] = [0, sh[1], -sh[0]]; p = add(p, q)
            base = -a + 34 - 30; want = r + PIV["tail_1"][1]
            return add(p, {"tail_1": [base, 0, 0], "tail_2": [8, 0, 0], "tail_3": [-6, 0, 0], "tail_4": [-8, 0, 0]})

        def calm(self):
            f, n = self.stand, self.neck; U = self.upright(); un = n(58, 18)
            breathe = lambda t, k=1: {"body": [.5 * k * S(t), 0, 0]}
            swish = lambda t, k=1: {f"tail_{i}": [2 * k * S(2 * t - .1 * i), 8 * k * S(t - .13 * i), 0] for i in (1, 2, 3, 4)}
            lk = keyed([(0, n()), (.10, n()), (.15, n(0, 0, 26, 22)), (.34, n(0, 0, 26, 22)), (.39, n(-3, 2, -30, -24)), (.62, n(-3, 2, -30, -24)), (.67, n()), (1, n())])
            scan = keyed([(0, n()), (.10, n()), (.14, n(0, 0, 34, 30)), (.32, n(0, 0, 34, 30)), (.36, n(0, -8, 6, 4)), (.48, n(0, -8, 6, 4)), (.52, n(0, 0, -34, -34)), (.74, n(0, 0, -34, -34)), (.78, n(-4, -24, 0, 0)), (.92, n(-4, -24, 0, 0)), (.96, n()), (1, n())])
            self.put("idle", 5.0, lambda t: add(f(-.012), breathe(5 * t), lk(t), swish(2 * t)), 90)
            self.put("alert", 4.0, lambda t: add(U, un, scan(t), breathe(4 * t)), 80)
            self.put("watch", 8.0, lambda t: add(U, un, scan((2 * t) % 1) if t < .5 else scan(1 - (2 * t) % 1), breathe(8 * t), {"body": [0, 6 * S(t), 0]}), 140)
            # bark of the guard: upright, the whole body jerks with every bark
            bk = lambda t: sum(math.exp(-((t - a) / .035) ** 2) for a in (.24, .44, .64))
            self.put("call", 1.0, lambda t: add(U, un, n(-10 * bk(t), -8 * bk(t)), jaw(26 * bk(t)), {"body": [4 * bk(t), 0, 0]}), 40, False)
            # mobbing: stiff legs, arched back, tail up, hops towards the snake
            hop = lambda t: abs(math.sin(2 * math.pi * t))
            self.put("display", .8, lambda t: add(f(-.02 + .10 * hop(t), 6), H.root(1.0 * hop(t)), n(30, -26), jaw(14 + 8 * S(2 * t)), {"tail_1": [104, 0, 0], "tail_2": [6, 0, 0], "tail_3": [-2, 0, 0], "tail_4": [-4, 6 * S(t), 0]}), 24)
            # digs for food: both hands in turn, looks, finds something and chews it
            b0 = f(-.16, 9, fl=(.22, 0, 0), fr=(.22, 0, 0)); dn = self.reach(b0, 40, gap=1.2); held = n(30, 4)

            def dig(t):
                if t < .56:
                    s = 9 * t / .5; q = lambda o: (.28 + .20 * S(s + o), .10 * max(0, S(s + o + .25)), 30 * S(s + o)); return add(f(-.16, 9, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s)), {"tail_1": [50, 0, 0]})
                k = ez(t, .56, .60) - ez(t, .94, 1); a = add(b0, dn, {"tail_1": [50, 0, 0]}); b = add(self.upright(-52, (4, -112, -40), -56), n(38 + 3 * S(20 * t), 20), jaw(9 * max(0, S(26 * t))))
                return {x: [(1 - k) * u + k * v for u, v in zip(a.get(x, [0, 0, 0]), b.get(x, [0, 0, 0]))] for x in {*a, *b}}
            self.put("dig", 8.0, dig, 240)
            self.put("eat", 4.0, lambda t: dig(.60 + .30 * t), 100)
            # into the ground, under it, and the head out again
            def hide(t):
                s = 6 * t; q = lambda o: (.28 + .22 * S(s + o), .12 * max(0, S(s + o + .25)), 30 * S(s + o)); k = ez(t, .30, .86)
                return add(f(-.18, 10, fl=q(0), fr=q(.5)), dn, H.root(-24 * k), {"root": [46 * ez(t, .25, .6), 0, 0], "tail_1": [40, 14 * S(4 * t), 0]})
            self.put("hide", 1.2, hide, 36)
            self.put("burrow", 2.0, lambda t: add(f(), H.root(-34)), 4)
            self.put("lurk", 3.0, lambda t: add(U, un, n(0, 0, 40 * S(t), 34 * S(t)), H.root(-27.5 + 1.5 * S(2 * t))), 60)
            # sunbathing: sits back on its rump, belly to the sun, arms open
            bs = self.upright(-66, (-24, -52, 0), -70, 16)
            nod = keyed([(0, n(46, 6)), (.4, n(46, 6)), (.6, n(54, 16)), (.74, n(56, 18)), (.78, n(40, 4)), (1, n(46, 6))])
            self.put("bask", 8.0, lambda t: add(bs, nod(t), breathe(4 * t, 2), {"body": [0, 0, 3 * S(t)]}), 90)

            def lie():
                p = {}
                for l, k in (("fl", 1), ("fr", -1)): p.update(fore_world(self.legs[l], 44, -86, -20, roll=-6 * k))
                for l, k in (("bl", 1), ("br", -1)): p.update(self.legs[l].world(-74, 72, -84, 0, roll=-12 * k))
                return p
            ln = lie(); low = min(-q[1] for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_") or b == "body" for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, ln, {"root": (0, 0, 0)}).values())
            ln = add(ln, H.root(-low), {"body": [0, 0, 0]}); tz = {"tail_1": [26, 20, 0], "tail_2": [-6, 30, 0], "tail_3": [-14, 34, 0], "tail_4": [-10, 34, 0]}
            base = f(-.20, 4, fl=(.10, 0, 0), fr=(.16, 0, 0)); lap = self.reach(base, 34, gap=-.3)
            self.put("drink", 3.0, lambda t: add(base, lap, n(1.5 * S(9 * t)), jaw(5 + 5 * S(9 * t)), swish(t, .4)), 60)
            self.put("rest", 8.0, lambda t: add(ln, breathe(4 * t), lk(t), tz), 80)
            chin = self.reach(ln, 6, gap=.2)
            self.put("sleep", 6.0, lambda t: add(ln, chin, breathe(2 * t), n(0, 0, 40, 30), tz), 24)
    return Kat(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(92, 72, 56), (118, 95, 74), (142, 117, 92), (163, 137, 109), (181, 156, 127), (198, 175, 147), (214, 195, 170)],
            ("forest", 0): [(98, 78, 61), (124, 101, 80), (148, 123, 98), (168, 143, 115), (186, 162, 133), (202, 180, 153), (217, 199, 175)],
            ("desert", 1): [(132, 104, 76), (160, 130, 98), (182, 153, 119), (200, 173, 139), (214, 190, 158), (226, 206, 178), (236, 220, 197)],
            ("desert", 0): [(138, 111, 83), (166, 137, 105), (188, 160, 127), (205, 180, 147), (218, 196, 165), (229, 211, 184), (238, 224, 202)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (158, 98, 46))); WHITE = dict(forest=(228, 219, 203), desert=(240, 232, 216))
    TONE = [(0, 5.8), (.2, 5.2), (.40, 4.4), (.62, 3.6), (.85, 2.9), (1, 2.5)]

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; W = self.WHITE[self.v]
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); dk = self.v == "forest"
        if r == "claw": return mix((58, 48, 42), (120, 104, 88), nz) if i % 2 == 0 or face in ("east", "west") else mul(self.ramp[1], .6) if nz < .5 else None
        if r == "tail":
            d = (int(bone[-1]) - 1) * 6.2 + abs(q[2])
            if d > 20.5 + rnd(i, j) * 1.2: return (38, 31, 29)
            return mix(T(3.6), (206, 168, 108), .45 if nr[1] < .5 else .25)
        if r == "paw": return T(4.8) if face != "bottom" else mul(self.ramp[1], .6)
        if r == "leg":
            if nr[0] * side < -.5: return mix(W, T(5), .35)
            return T(interp([(0, 5.0), (5, 4.5), (12, 3.5)], y))
        z_, v = self.spine(bone, y, z); v = max(0, min(1, v))
        if v < .2: return mix(W, mix(T(5), (172, 128, 104), .4), .55)                                                                      # thin fur, the dark skin shows through
        vv = interp(self.TONE, v)
        if r == "torso" and v > .52 and -3 < z < 15:                                                                                       # dark bands across the back, strongest on the loins; a pale edge beside each
            k = (z + 3 + (v - 1) * 1.5) % 2.25; s = interp([(-3, .6), (0, 1), (9, 1), (15, .35)], z) * min(1, (v - .52) / .16)
            if k < 1.0: return mix(T(vv), (70, 50, 40) if dk else (118, 84, 60), .72 * s)
            vv += .7 * s
        return T(vv, .9)
