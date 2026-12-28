"""InGen Genes, living animal of the savanna - ratels (honey badgers). Few sharp blocks. Head in ratel_head.py.
Body measured on the outlines phylopic.org 8952c22d (M. Michaud) and 71409c76 (S. Traver), both CC0, only to take measurements; 60 model pixels = 1 m in the female (head and body 64 cm, some 24 cm at the shoulder).
Two real kinds: desert = Cape ratel (Mellivora capensis capensis, open savanna and dry country: white mantle with a bright edge), forest = black ratel (M. c. cottoni, rain forest of Ghana and the Congo: entirely black).
Identity: long low thick-set body on short legs, flat head, no visible ears, white mantle from the crown to the tail like a cape, very long front claws, short bushy tail often carried upright.
Fact (Wikipedia; SDZWA fact sheet): 55-77 cm, tail 12-30 cm, 23-28 cm at the shoulder, males a third heavier; skin 6 mm thick and so loose that it turns round inside it and bites whoever holds it; stings, quills and most bites do not get through; raids beehives, kills cobras and mambas; digs a burrow in ten minutes;
threat = rattle, hair on end, tail straight up, charge with the head high; a stinking liquid from the anal pouch. Guess: exact shades."""
from kit67 import *
from skin import *
import ratel_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "honey_badger", 8.5, .2667, .32, True, "brachiosaurus"
SHUT = (0, .2, -.42); SHUTX = .42; DEADNECK = 0; CUTOUT = ("fur",)
FY = [8.6]
SHOW = ("walk", "display", "rip", "dig"); LENS, LIFT = 42, .9; CAMS = {"rip": dict(lens=31, target=[0, .4, 1.75]), "display": dict(lens=36, target=[0, 0, 1.0])}
LABEL = dict(forest="preto, da selva", desert="do Cabo, da savana", walk="anda", display="ameaça de rabo em pé", rip="abre a colmeia", dig="cava atrás de comida")
INFO = dict(guide="desert", egg=(0xD8D4C8, 0x201C1C), drops=[("minecraft:bone", 0, 2)], pt="Ratel", en="Honey Badger")
WALK, ROTARY = (0, .25, .5, .75), (0, .42, .12, .54)
CYCLE = dict(walk=(.70, .95, .64, .20, .015, 1.6, 4.0, 26, WALK), run=(.40, 1.45, .36, .34, .07, 6.0, 1.0, 36, ROTARY), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-4.2, 10.8, 2.6, 2.8, 2.6), h0=(-2.2, 10.6, 4.1, 4.8, 4.2), h1=(2.5, 10.6, 5.0, 5.4, 5.0), b1=(8, 10.7, 5.6, 5.4, 5.3), b2=(13, 10.6, 5.3, 5.2, 5.0), b3=(17.5, 10.5, 4.6, 5.0, 4.6), b4=(20.5, 10.6, 4.0, 4.3, 3.9))
NK = dict(n0=(19, 10.8, 3.7, 4.3, 3.7), n1=(23, 11.2, 3.2, 3.7, 3.4), n2=(26.5, 11.7, 2.7, 3.1, 3.2))
PIV = dict(body=(0, 8.5), neck_1=(19, 10.8), neck_2=(23, 11.2), head=(26.6, 11.7), tail_1=(-4.0, 11.6))


def build(hip=HIP):
    m = D.Model(SP, .6, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.62, wb=.64, hs=.60, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", wb=.76, o=(.5, 0))])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", hs=.7))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", hs=.7))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 8)
    bone("tail_1", "body", [box("tl1", (3, 3, 5), (0, 0, -1.8), (0, 0, 0), "tail", .1)], (-30, 0, 0))
    m.add("tail_2", "tail_1", (0, 0, -3.8), (-6, 0, 0), [box("tl2", (3, 3, 5), (0, 0, -1.9), (0, 0, 0), "tail", .35)])
    m.add("tail_3", "tail_2", (0, 0, -3.8), (10, 0, 0), [box("tl3", (3, 3, 4), (0, 0, -1.8), (0, 0, 0), "tail"), box("tl4", (2, 2, 2), (0, 0, -4.0), (0, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 3.0, FY[0], 17.2), (22, 0, 0), [box(f"{p}_sh", (4, 6, 6), (k * .5, .3, -.2), (-8, 0, k * 4), "leg"), box(f"{p}_arm", (4, 4, 4), (k * .4, -2.6, .1), (-10, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.9, 0), (-30, 0, 0), [box(f"{p}_for", (4, 5, 4), (0, -1.5, .1), (0, 0, 0), "leg", -.15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -3.4, 0), (8, 0, 0), [box(f"{p}_paw", (4, 2, 4), (0, -.7, .8), (0, 0, 0), "paw", .15), box(f"{p}_cl", (5, 1, 3), (0, -.9, 4.0), (12, 0, 0), "claw", -.1)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 3.1, hip, 0), (-34, 0, 0), [box(f"{p}_th", (4, 6, 6), (k * .6, -1.0, .2), (6, 0, k * 3), "leg"), box(f"{p}_kn", (4, 4, 4), (k * .4, -3.0, .2), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.7, 0), (70, 0, 0), [box(f"{p}_gas", (4, 5, 4), (0, -1.6, -.1), (4, 0, 0), "leg", -.15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -3.7, 0), (-34, 0, 0), [box(f"{p}_can", (3, 3, 3), (0, -.9, 0), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -1.8, 0), (-2, 0, 0), [box(f"{p}_paw", (4, 2, 5), (0, -.5, .9), (0, 0, 0), "paw", .05), box(f"{p}_cl", (5, 1, 1), (0, -.9, 3.6), (0, 0, 0), "claw", -.1)])


def fit():
    h = HIP; FY[0] = 8.6; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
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
    UPTAIL = {"tail_1": [96, 0, 0], "tail_2": [18, 0, 0], "tail_3": [-6, 0, 0]}

    class Rat(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names])
            up = {"walk": 34, "run": 62}.get(name)
            extra = (lambda t: {"tail_1": [up, 0, 0], "tail_2": [8, 6 * S(t), 0]}) if up else lambda t: {}
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """leaps in low, bites and shakes"""
            f, n = self.stand, self.neck; T = .8
            k = [(0, f()), (.14, add(f(-.14, -3), n(-10, 4), jaw(10))), (.28, add(f(-.08, 3, fl=(.55, .10, 0), fr=(.35, 0, 0)), n(8, -16), jaw(38))), (.36, add(f(-.10, 5, fl=(.55, 0, 0), fr=(.35, 0, 0)), n(16, -14), jaw(3))),
                 (.46, add(f(-.10, 5, fl=(.55, 0, 0), fr=(.35, 0, 0)), n(12, -10, 26, 18, 14), jaw(3))), (.56, add(f(-.10, 5, fl=(.55, 0, 0), fr=(.35, 0, 0)), n(12, -10, -26, -18, -14), jaw(3))), (.64, add(f(-.08, 3, fl=(.4, 0, 0), fr=(.3, 0, 0)), n(10, -10, 14, 8, 6), jaw(3))), (.8, f())]
            self.put("attack", T, lambda t, q=keyed(k): add(q(t), {"tail_1": [70 * ez(t, 0, .2) * (1 - ez(t, .8, 1)), 0, 0]}), 36, False); self.hit = .36

        def upright(self, a=-70, arms=(-60, -80, -40), thigh=-46, spread=8):
            hp = {**self.legs["bl"].world(thigh, 36, -64, 0, roll=-spread), **self.legs["br"].world(thigh, 36, -64, 0, roll=spread)}
            r = -min(-q[1] for b in ("bl_foot", "bl_toe") for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, hp, {"root": (0, 0, 0)}).values()); p = add(hp, H.root(r), {"body": [a, 0, 0]})
            for l, k in (("fl", 1), ("fr", -1)): p = add(p, self.arm(l, a, arms if not isinstance(arms, dict) else arms[l], 6 * k))
            return add(p, {"tail_1": [-a + 14, 0, 0], "tail_2": [14, 0, 0], "tail_3": [-6, 0, 0]})

        def arm(self, l, a, w, roll=0): sh = self.shoulder(a, self.legs[l]); q = fore_world(self.legs[l], *w, roll=roll); q[l + "_upper@pos"] = [0, sh[1], -sh[0]]; return q

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.4 * k * S(t), 0, 0]}
            swish = lambda t, k=1: {f"tail_{i}": [2 * k * S(2 * t - .1 * i), 9 * k * S(t - .13 * i), 0] for i in (1, 2, 3)}
            sn = keyed([(0, n(14, 4)), (.12, n(26, 2, 14, 10)), (.26, n(28, 0, -14, -10)), (.36, n(4, -6)), (.46, n(-6, -8, 24, 16)), (.62, n(-6, -8, 24, 16)), (.70, n(-6, -6, -24, -16)), (.86, n(-6, -6, -24, -16)), (1, n(14, 4))])
            self.put("idle", 6.0, lambda t: add(f(-.012), breathe(5 * t), sn(t), swish(2 * t)), 90)
            lk = keyed([(0, n(-16, 4)), (.12, n(-16, 4, 24, 20)), (.38, n(-16, 4, 24, 20)), (.50, n(-16, 4, -24, -20)), (.80, n(-16, 4, -24, -20)), (1, n(-16, 4))])
            self.put("alert", 4.0, lambda t: add(f(0, -5), lk(t), breathe(5 * t)), 60)
            # threat: hair on end, tail straight up, head high, rattles and stamps forward
            st = lambda t: (.16 * max(0, S(2 * t)), .16 * max(0, S(2 * t)), 10); st2 = lambda t: (.16 * max(0, S(2 * t + .5)), .16 * max(0, S(2 * t + .5)), 10)
            self.put("display", 1.6, lambda t: add(f(.0, -6, fl=st(t), fr=st2(t)), n(-22, 14, 0, 0, 0), {"body": [0, 0, 1.6 * S(8 * t)]}, jaw(24 + 8 * S(4 * t)), UPTAIL, {"tail_1": [4 * S(6 * t), 0, 0]}), 60)
            rt = keyed([(0, f()), (.2, add(f(0, -5), n(-12, 2), jaw(8))), (.35, add(f(0, -6), n(-18, 2), jaw(30))), (.75, add(f(0, -6), n(-18, 2), jaw(26))), (1, f())])
            self.put("call", 1.3, lambda t: add(rt(t), jaw(6 * S(9 * t) if .3 < t < .75 else 0)), 50, False)
            # digs: the long claws in turn, then eats lying on what it found
            b0 = f(-.20, 7, fl=(.30, 0, 0), fr=(.30, 0, 0)); dn = self.reach(b0, 34, gap=.8)

            def dig(t):
                if t < .56:
                    s = 9 * t / .5; q = lambda o: (.42 + .34 * S(s + o), .20 * max(0, S(s + o + .25)), 34 * S(s + o)); return add(f(-.20, 7, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s), 0, 0, 0, 0), {"body": [0, 0, 1.2 * S(s)], "tail_1": [40, 8 * S(2 * t), 0]})
                k = ez(t, .56, .60) - ez(t, .94, 1); return add(b0, dn, n(-6 * k + 3 * k * S(6 * t), 0, 0, 0, 10 * k * S(3 * t)), jaw(k * (8 + 8 * S(20 * t))), {"tail_1": [40, 0, 0]})
            self.put("dig", 8.0, dig, 220)
            self.put("eat", 4.0, lambda t: add(b0, dn, n(-5 + 3 * S(4 * t), 0, 0, 0, 10 * S(2 * t)), jaw(8 + 8 * S(14 * t)), {"tail_1": [30, 6 * S(2 * t), 0]}), 100)
            # stands up against a bees' nest and tears it open with both hands
            def rip(t):
                s = 6 * t; w = lambda o: (-118 - 24 * S(s + o), -142 + 26 * S(s + o - .15), -112 + 34 * S(s + o - .2))
                return add(self.upright(-68, dict(fl=w(0), fr=w(.5)), -44), {"body": [2 * S(2 * s), 4 * S(s), 2 * S(s)]}, n(18, 6 + 5 * S(2 * s), 5 * S(s), 0, 0), jaw(8 + 8 * S(3 * s)))
            self.put("rip", 3.0, rip, 120)

            def lie():
                p = {}
                for l, k in (("fl", 1), ("fr", -1)): p.update(fore_world(self.legs[l], 50, -84, -10, roll=-8 * k))
                for l, k in (("bl", 1), ("br", -1)): p.update(self.legs[l].world(-76, 74, -80, 0, roll=-14 * k))
                return p
            ln = lie(); low = min(-q[1] for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_") or b == "body" for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, ln, {"root": (0, 0, 0)}).values())
            ln = add(ln, H.root(-low), {"body": [0, 0, 0]}); tz = {"tail_1": [10, 24, 0], "tail_2": [0, 24, 0], "tail_3": [-6, 24, 0]}
            base = f(-.16, 4, fl=(.10, 0, 0), fr=(.18, 0, 0)); lap = self.reach(base, 26, gap=-.3)
            self.put("drink", 3.0, lambda t: add(base, lap, n(1.5 * S(8 * t)), jaw(5 + 5 * S(8 * t)), swish(t, .4)), 60)
            lz = keyed([(0, n(0, 0)), (.2, n(0, 0, 18, 14)), (.45, n(0, 0, 18, 14)), (.6, n(8, 0, -10, -8)), (.85, n(8, 0, -10, -8)), (1, n(0, 0))])
            self.put("rest", 8.0, lambda t: add(ln, breathe(4 * t), lz(t), tz), 80)
            chin = self.reach(ln, 6, gap=.2)
            self.put("sleep", 6.0, lambda t: add(ln, chin, breathe(2 * t, 1.5), n(0, 0, 30, 20), tz), 24)
    return Rat(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("desert", 1): [(118, 112, 104), (146, 140, 131), (170, 164, 154), (190, 184, 173), (206, 201, 190), (221, 216, 206), (238, 235, 227)],
            ("desert", 0): [(126, 118, 108), (154, 146, 135), (178, 170, 158), (197, 189, 177), (212, 205, 194), (226, 220, 209), (240, 236, 228)],
            ("forest", 1): [(20, 18, 19), (25, 22, 23), (31, 28, 28), (37, 33, 33), (44, 39, 38), (52, 46, 44), (62, 55, 52)],
            ("forest", 0): [(23, 20, 20), (28, 25, 25), (35, 31, 30), (42, 37, 36), (50, 44, 42), (58, 52, 48), (68, 61, 57)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (78, 50, 32)))
    DARK = [(16, 14, 15), (21, 19, 20), (27, 24, 25), (34, 30, 30), (42, 37, 36), (52, 46, 44), (64, 57, 54)]

    def black(self, t, c, face, i, j, amp=1.0):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i // 2, j // 2); t += .7 * amp if r > .88 else -.6 * amp if r < .12 else 0
        return self.DARK[max(0, min(6, round(t)))]

    def mantle(self, d, c, face, i, j, x, y, z):
        """d = pixels above its edge: bright along the edge, grizzled grey along the spine"""
        if self.v == "forest": return self.tone(2.6 + min(1.4, d * .3), c, face, i, j, x, y, z, 1)
        if d < 1.0: return self.ramp[6]
        g = self.tone(interp([(1, 5.0), (3, 4.0), (6, 3.2)], d), c, face, i, j, x, y, z, 1.2)
        return mix(g, (52, 47, 45), .55) if x < 1.6 and rnd(i, j, int(z)) < .12 else g                                                       # single black hairs along the midline

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; ax = abs(x)
        if r == "claw": return mix((92, 82, 70), (206, 194, 170), nz) if face in ("east", "west") or i % 2 == 0 else None
        if r == "fur": return None if face in ("front", "back") or face in ("east", "west") and j == 0 and rnd(i, 3) < .5 else self.mantle(4.5, c, face, i, j, ax, y, z)
        if r == "tail":
            d = (int(bone[-1]) - 1) * 3.8 + abs(q[2])
            if d < 3.2 and nr[1] > .4: return self.mantle(3, c, face, i, j, 9, y, z)
            return mix(self.black(3, c, face, i, j), (150, 144, 136), .5 if self.v == "desert" and d > 10.5 and rnd(i, j, 4) < .5 else 0)
        if r == "paw": return self.black(1.8, c, face, i, j) if face != "bottom" else (58, 46, 42)
        if r == "leg": return self.black(3.0, c, face, i, j)
        if r == "neck": z_, v = self.spine(bone, y, z); e = .60; H_ = 7
        else: v = max(0, min(1, self.spine(bone, y, z)[1])); e = interp([(-4, .30), (-1, .50), (4, .60), (18, .60)], z); H_ = 10
        d = (v - e) * H_ + (rnd(int(z * 1.01), 5) - .5) * .35
        return self.mantle(d, c, face, i, j, ax, y, z) if d > 0 else self.black(2.8 if v > .25 else 2.0, c, face, i, j)
