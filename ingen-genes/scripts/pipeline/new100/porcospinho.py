"""InGen Genes, living animal of woods and savanna - porcupines. Few sharp blocks. Head in porcospinho_head.py.
Body measured on the outlines phylopic.org c55d (K. Caspar, CC0) and be83 (CC0), both Erethizon dorsatum, and cf85 (S. Traver, CC0), Hystrix cristata, only to take measurements; 52 model pixels = 1 m (head and body 70 cm).
Two real kinds on the same bones, each with its own coat (am_ and cr_ cubes): forest = North American porcupine (Erethizon dorsatum: taiga and woods, climbs trees, short pale quills hidden in long dark hair, thick spiny tail),
desert = crested porcupine (Hystrix cristata: savanna, on the ground, banded quills of 35 cm on the hind half, a crest of long bristles from the head to the shoulders, short tail with hollow rattling quills).
Fact (Wikipedia, both species): 60-90 cm, tail 15-30 cm in the American one; quills lie flat until it is threatened; it turns its rear, stamps, rattles or clacks its teeth, then lashes with the tail or runs backwards into the enemy; quills come off and stay in the flesh, they are never thrown;
twigs, bark, roots, bulbs; at night. Guess: exact shades."""
from kit67 import *
from skin import *
import porcospinho_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "porcupine", 8.0, .31, .36, True, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .42; DEADNECK = 0; CUTOUT = ("quill",); DIPS = ("cling", "clamber")
FY = [7.6]
SHOW = ("walk", "display", "attack", "eat"); LENS, LIFT = 40, 1.0; CAMS = {}
LABEL = dict(forest="americano, da floresta", desert="de crista, da savana", walk="anda", display="arma os espinhos de costas", attack="golpe de ré", eat="come")
INFO = dict(guide="desert", egg=(0x2A211C, 0xEDE6D4), drops=[("minecraft:bone", 0, 2)], pt="Porco-espinho", en="Porcupine")
WALK, ROTARY = (0, .25, .5, .75), (0, .42, .12, .54)
CYCLE = dict(walk=(.80, .95, .64, .20, .015, 1.6, 5.0, 24, WALK), run=(.44, 1.25, .40, .32, .05, 5.0, 2.0, 34, ROTARY), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-4.6, 10.6, 2.8, 3.4, 3.2), h0=(-2.6, 11.0, 4.7, 5.0, 5.0), h1=(1.6, 11.4, 6.2, 6.4, 6.2), b1=(7, 11.4, 6.2, 6.6, 6.4), b2=(12, 11.0, 5.6, 6.2, 5.8), b3=(16.5, 10.6, 4.8, 5.6, 5.0), b4=(19.6, 10.6, 4.1, 4.8, 4.3))
NK = dict(n0=(18, 10.6, 4.1, 4.8, 4.2), n1=(21.6, 10.8, 3.6, 4.2, 3.8), n2=(24.4, 11.0, 3.2, 3.6, 3.4))
PIV = dict(body=(0, 8.0), neck_1=(18, 10.6), neck_2=(21.6, 10.8), head=(24.6, 11.0), tail_1=(-4.4, 10.4))
ROWS = ((14.5, 9, 7), (10.5, 15, 8), (6.5, 18, 8), (2.5, 19, 8), (-1.4, 13, 8))                                                 # z, length of the banded quills, length of the American coat
LAY, UP = 9, (72, 62, 50, 37, 22)                                                                                                         # degrees above the back: at rest, and how much more when it bristles


def rows(m):
    """every row of quills is a bone of its own, so that they can rise; a clump = a thin sheet whose columns are single quills"""
    T = sorted(ST.values())
    for n, (z, cl, al) in enumerate(ROWS):
        y, up, w = (interp([(q[0], q[k]) for q in T], z) for k in (1, 2, 4)); cubes = []
        for g, a in enumerate((-78, -47, -16, 16, 47, 78)):
            r = math.radians(a); at = (w * .86 * math.sin(r), up * .86 * math.cos(r) - up * .5)
            for lay in (0, 1):
                k = lambda L: (at[0] + math.sin(r) * lay * 1.2, at[1] + math.cos(r) * lay * 1.2, -L / 2 + 1.5)
                L = cl - 3 * lay - (abs(a) > 60) * 4; cubes.append(box(f"cr_{n}{g}{lay}", (5, 1, L), k(L), (3 * lay, 0, -a), "quill", -.3))
                L = al + 2 - lay; cubes.append(box(f"am_{n}{g}{lay}", (7, 1, L), k(L), (9 + 17 * lay, 0, -a), "quill", -.3))
        m.add(f"quills_{n + 1}", "body", (0, y + up * .5 - 8.0, z), (LAY + 3 * (n == 4), 0, 0), cubes)
    cubes = []
    for g, (x, z) in enumerate(((0, 2.6), (-1.4, 1), (1.4, 1), (0, -.6), (-1.6, -2.4), (1.6, -2.4))):
        for lay in (0, 1, 2):
            L = 15 - g // 2 - 2 * lay; cubes.append(box(f"cr_m{g}{lay}", (5, 1, L), (x * 1.2, .3 + .5 * lay, z - L / 2 + 1), (10 * lay + (4 if g < 3 else 0), x * -6 * lay, -x * 30), "quill", -.3))
        L = 7; cubes.append(box(f"am_m{g}", (5, 1, L), (x * 1.3, .2, z - L / 2 + 1), (24, 0, -x * 26), "quill", -.3))
    m.add("mane", "neck_2", (0, 2.9, 2.2), (16, 0, 0), cubes)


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
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 10)
    rows(m)
    bone("tail_1", "body", [box("tl0", (4, 4, 7), (0, 0, -2.6), (0, 0, 0), "tail"), box("am_tl", (5, 5, 6), (0, -.2, -3.0), (0, 0, 0), "tail"),
                            *[box(f"cr_t{q}", (5, 1, 8), (0, .2, -5.4), (4, 0, 60 * q), "quill", -.3) for q in range(3)], *[box(f"am_t{q}", (9, 1, 8), (0, 0, -4.2), (0, 0, 45 * q), "quill", -.3) for q in range(4)]], (-26, 0, 0))
    m.add("tail_2", "tail_1", (0, 0, -5.6), (6, 0, 0), [box("am_tl2", (4, 4, 7), (0, 0, -2.8), (0, 0, 0), "tail"), *[box(f"am_u{q}", (8, 1, 9), (0, 0, -4.0), (0, 0, 45 * q), "quill", -.35) for q in range(4)]])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 3.0, FY[0], 16.0), (22, 0, 0), [box(f"{p}_sh", (4, 6, 6), (k * .5, .3, -.2), (-8, 0, k * 4), "leg"), box(f"{p}_arm", (3, 4, 4), (k * .4, -2.4, .1), (-10, 0, 0), "leg", .15)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.4, 0), (-30, 0, 0), [box(f"{p}_for", (3, 4, 3), (0, -1.2, .1), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -2.9, 0), (8, 0, 0), [box(f"{p}_paw", (3, 2, 4), (0, -.7, .7), (0, 0, 0), "paw", .1), box(f"{p}_cl", (4, 1, 2), (0, -.9, 3.3), (12, 0, 0), "claw", -.15)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 3.2, hip, .4), (-34, 0, 0), [box(f"{p}_th", (4, 7, 7), (k * .7, -.6, .3), (6, 0, k * 3), "leg"), box(f"{p}_kn", (3, 4, 4), (k * .5, -2.8, .3), (0, 0, 0), "leg", .15)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -3.4, 0), (70, 0, 0), [box(f"{p}_gas", (3, 5, 4), (0, -1.5, -.1), (4, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -3.4, 0), (-34, 0, 0), [box(f"{p}_can", (3, 3, 3), (0, -.8, 0), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -1.7, 0), (-2, 0, 0), [box(f"{p}_paw", (3, 2, 5), (0, -.4, .9), (0, 0, 0), "paw", .05), box(f"{p}_cl", (4, 1, 1), (0, -.8, 3.6), (0, 0, 0), "claw", -.15)])


def fit():
    h = HIP; FY[0] = 7.6; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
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
    tail = lambda a, b=0, c=0, d=0, y=0: {"tail_1": [a * .3, y, 0], "tail_2": [b * .5, y, 0]}

    def quills(k, sh=0):
        """k = 0 flat, 1 every quill on end; sh = shiver in degrees"""
        o = {f"quills_{n + 1}": [k * UP[n] + sh * (-1) ** n, 0, 0] for n in range(5)}; o["mane"] = [k * 50 + sh, 0, 0]; return o

    class Porcupine(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], ears(0), tail(0))
            extra = {"walk": lambda t: tail(16, 2 * S(2 * t), -6, -8 + 3 * S(2 * t), 7 * S(t)), "run": lambda t: tail(30 + 6 * S(t), 4, -4, -6 + 8 * S(t - .2))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """backwards into the enemy: the rump comes up, the tail lashes"""
            f, n = self.stand, self.neck; T = .7
            k = [(0, add(f(), quills(1))), (.14, add(f(-.08, 6), n(6, -8), quills(1), tail(40, 20, y=-30))), (.26, add(f(.02, -12, fl=(-.22, 0, 0), fr=(-.22, 0, 0), bl=(-.3, 0, 0), br=(-.3, 0, 0)), n(4, 10), quills(.72), tail(120, 60, y=34))), (.36, add(f(.02, -12, fl=(-.22, 0, 0), fr=(-.22, 0, 0), bl=(-.3, 0, 0), br=(-.3, 0, 0)), n(4, 10), quills(.72), tail(120, 60, y=-34))),
                 (.50, add(f(-.03, -3), n(4, 0), quills(1, 3), tail(60, 20, y=10))), (.7, add(f(), quills(1)))]
            self.put("attack", T, keyed(k), 30, False); self.hit = .28

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.4 * k * S(t), 0, 0]}
            flick = lambda t: {"l_ear": [18 * max(0, S(3 * t)) ** 6, 0, 0], "r_ear": [18 * max(0, S(2 * t + .4)) ** 6, 0, 0]}
            sway = lambda t, k=1: tail(3 * k * S(2 * t), 3 * k * S(2 * t - .1), 3 * k * S(2 * t - .2), 4 * k * S(2 * t - .3), 7 * k * S(t))
            sn = keyed([(0, n(14, 4)), (.12, n(26, 4, 12, 8)), (.26, n(28, 2, -12, -8)), (.36, n(0, -4)), (.46, n(-10, -8, 20, 14)), (.62, n(-10, -8, 20, 14)), (.70, n(-10, -6, -20, -14)), (.86, n(-10, -6, -20, -14)), (1, n(14, 4))])
            self.put("idle", 6.0, lambda t: add(f(-.012), breathe(5 * t), sn(t), flick(t), sway(t)), 90)
            lk = keyed([(0, n(-20, 6)), (.12, n(-20, 6, 22, 18)), (.38, n(-20, 6, 22, 18)), (.50, n(-20, 6, -22, -18)), (.80, n(-20, 6, -22, -18)), (1, n(-20, 6))])
            self.put("alert", 4.0, lambda t: add(f(0, -4), lk(t), breathe(5 * t), ears(8), tail(34, 6, -4, -8), sway(t, .5)), 60)
            self.put("display", 1.6, lambda t: add(f(-.03, 5 - 3 * max(0, S(2 * t)), bl=(0, .16 * max(0, S(2 * t)) ** 2, 0), br=(0, .16 * max(0, S(2 * t + .5)) ** 2, 0)), n(-2, -6, 26 + 5 * S(t), 18), ears(-24), quills(1, 2.5 * S(16 * t)), tail(70, 10, y=14 * S(8 * t))), 100)
            st = keyed([(0, f()), (.2, add(f(-.03, 4), n(4, -10), quills(.9), tail(60))), (.8, add(f(-.03, 4), n(4, -10), quills(.9), tail(60))), (1, f())])
            self.put("call", 1.2, lambda t: add(st(t), jaw(9 * max(0, S(6 * t)) if .15 < t < .85 else 0), quills(0, 4 * S(14 * t) * (.15 < t < .85))), 60, False)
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
            self.put("sleep", 6.0, lambda t: add(ln, {"mane": [-34, 0, 0]}, chin, breathe(2 * t, 1.5), n(0, 0, 30, 20), tz, tail(0, 0, 0, 0, 10)), 24)
            # ---- the American one flat on the trunk of a tree: the wall is its ground; root turns about the ground point
            rz = 1 if H.BA.world(self.m, "head", {}, {"root": [0, 0, 1]})[1][2] < H.BA.world(self.m, "head", {}, {})[1][2] else -1; up = {"root": [-90, 0, 0], "root@pos": [0, 8, rz * 17]}
            step = lambda t: f(-.1, 0, **{l: (.16 * S(t + o), .10 * max(0, S(t + o + .25)), 0) for l, o in (("fl", 0), ("br", .08), ("fr", .5), ("bl", .58))})
            self.put("cling", 6.0, lambda t: add(f(-.1), lk(t), breathe(3 * t), tail(-6), up), 80)
            self.put("clamber", .9, lambda t: add(step(t), n(-6, -4, 5 * S(t)), tail(-6), up), 32)
    return Porcupine(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {**{("forest", s): [(24, 19, 17), (33, 26, 22), (43, 34, 28), (55, 43, 35), (69, 54, 43), (86, 68, 53), (106, 86, 66)] for s in (0, 1)},
            **{("desert", s): [(22, 19, 20), (30, 26, 26), (40, 34, 33), (51, 43, 41), (64, 54, 50), (80, 68, 62), (99, 86, 78)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (30, 24, 24)))
    PALE = dict(forest=(226, 208, 160), desert=(238, 232, 216)); INK = dict(forest=(34, 26, 22), desert=(30, 24, 23))

    def sexed(self, c): return c.key.startswith("am_") and self.v != "forest" or c.key.startswith("cr_") and self.v != "desert" or super().sexed(c)
    def fur(self, t, c, face, i, j, amp=1.0): return self.tone(t, c, face, i, j, i, j, len(c.key), amp)

    def quill(self, bone, c, face, i, j, rw, rh):
        k = sum(ord(a) * (n + 3) for n, a in enumerate(c.key)); flat = c.w < c.h                                               # the two upright sheets of the crest
        if face not in (("east", "west") if flat else ("top", "bottom")): return None
        n, L = (j, rw) if flat else (i, rh)
        d = ((i if face == "west" else rw - 1 - i) if flat else (rh - 1 - j if face == "top" else j)); d = L - 1 - d if self.flip(face, flat) else d   # from the root
        r = rnd(k, n, 11); end = L * (1 - .38 * r)
        if d > end: return None
        pale, ink = self.PALE[self.v], self.INK[self.v]
        if self.v == "forest":
            if r > .54: return mul(ink, .8) if d > end - 1.5 else mul(pale, .72 + .1 * d / L + .15 * r)                                # a quill with its dark barbed tip
            return self.fur(2.0 + 2.6 * d / L + (r - .3), c, face, i, j, .6)
        if bone == "mane": return None if (n + k) % 2 and d > 2 else mix(ink, pale, min(1, max(0, (d / L - .12 - .25 * r)) * 2.2))
        if (n + k) % 2 and d > 2 + 3 * r: return None                                                                          # single quills with air between them
        q = (d + 1.6 * rnd(k, n, 5) + 2 * int(c.key[-1])) % 6
        return mul(pale, .94 + .1 * r) if d > end - 2 or q < 2.6 else ink

    def flip(self, face, flat): return False

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; ax = abs(x)
        if r == "claw": return mix((60, 52, 46), (168, 152, 128), nz) if face in ("east", "west") or i % 2 == 0 else None
        if r == "quill": return self.quill(bone, c, face, i, j, rw, rh)
        if r == "paw": return self.fur(1.0, c, face, i, j, .6) if face != "bottom" else (58, 46, 42)
        if r in ("leg", "tail"): return self.fur(1.8, c, face, i, j)
        v = self.spine(bone, y, z)[1]; t = interp([(0, 1.6), (.3, 2.4), (.6, 3.0), (1, 2.2)], v)
        if self.v == "desert" and bone.startswith("neck") and .22 < v < .42 and 19 < z < 23: return mix(self.ramp[4], self.PALE["desert"], .6)      # the white band on the throat
        return self.fur(t, c, face, i, j)
