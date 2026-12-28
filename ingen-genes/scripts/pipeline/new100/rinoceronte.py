"""InGen Genes, living animal of the savanna - African rhinoceroses. Few sharp blocks. Head in rino_head.py.
Body measured on the outlines phylopic.org 55b24c01 (white) and 0f140008 (black), both C. Mallet, public domain, only to take measurements; 21 model pixels = 1 m in the white cow.
Two real species: desert = white rhinoceros (Ceratotherium simum, open savanna, grazer; cow 1.60-1.77 m at the shoulder, bull 1.70-1.86), forest = black rhinoceros (Diceros bicornis, bush, browser; 1.32-1.80 m; hooked lip, no hump, darker).
Identity: barrel of a trunk with three high points (nape hump, shoulder, hips), short thick legs with three toes, folds at the neck, before the shoulder and at the thigh, two horns.
Fact (Wikipedia): poor eyesight, fine ears that turn on their own, wallows in mud against heat and parasites, 50 km/h; the black one charges at the slightest thing; bulls clash horns.
Guess: exact shades, how much mud lies on it."""
from kit67 import *
from skin import *
import rino_head as KH
from leg4 import *
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "rhinoceros", 23.0, .76, 1.3, True, "brachiosaurus"         # drawn in the size of the white cow: 36 px = 1.70 m
SHUT = (0, 0, 0); SHUTX = .55; DEADNECK = 0; CUTOUT = ("ear", "eside", "hair"); DIPS = ("drink", "dustbath")
FY = [17.0]
SHOW = ("walk", "run", "dustbath", "spar"); LENS, LIFT = 46, .9
LABEL = dict(forest="negro", desert="branco", walk="anda", run="investe", eat="pasta", dustbath="rola na lama", spar="mede chifre com outro macho", display="ameaça")
INFO = dict(guide="desert", egg=(0x8F887E, 0x4C463F), drops=[("minecraft:leather", 2, 5), ("minecraft:bone", 1, 3)], pt="Rinoceronte", en="Rhinoceros")
WALK, GALLOP = (0, .25, .5, .75), (0, .46, .14, .60)
CYCLE = dict(walk=(1.05, .72, .66, .13, .012, 1.0, 1.6, 20, WALK), run=(.50, .95, .36, .26, .06, 5.0, 1.0, 30, GALLOP), t=1.0, w=8, fight="toss")
# z, y, up, down, half width
ST = dict(t1=(-8.4, 21.5, 4.0, 4.6, 5.0), h0=(-4.6, 22, 8.6, 8.4, 7.6), h1=(2, 22.5, 11.4, 10.0, 9.2), b1=(12, 22.5, 12.4, 11.2, 10.2), b2=(22, 22, 11.8, 11.4, 10.3), b3=(32, 22, 13.6, 11.2, 9.4), b4=(39, 23, 11.8, 11.0, 7.4))
NK = dict(n0=(36.5, 23, 12.2, 11.2, 7.6), n1=(43, 22.5, 9.8, 10.4, 6.8), n2=(50.5, 21.6, 6.6, 9.0, 5.4))
PIV = dict(body=(0, 23.0), neck_1=(36.5, 23), neck_2=(43, 22.5), head=(49.6, 21.6), tail_1=(-7.6, 24.5))


def build(hip=HIP):
    m = D.Model(SP, 1.75, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.62, hs=.62, diag=3, tuck=True, o=(.8, .8)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8, hs=.8, up=-1.0), *seg("body", "hip", "h0", "h1", "torso", diag=1, wb=.8, hs=.8, up=-1.4), box("perine", (9, 10, 6), (0, -5, -4.6), (8, 0, 0), "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"),
                                                 *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", o=(.8, 0), diag=1, wb=.74, hs=.85, up=-.8), box("brisket", (9, 9, 5), (0, -6.4, 37.0), (-18, 0, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "nk0", "n0", "n1", "neck", o=(.4, .6), diag=1, wb=.74, hs=.9), box("vb_hump", (9, 5, 9), (0, 8.6, 5.6), (12, 0, 0), "neck"), box("vb_hump1", (6, 3, 7), (0, 11.0, 4.6), (12, 0, 0), "neck")])
    bone("neck_2", "neck_1", [*seg("neck_2", "nk1", "n1", "n2", "neck", o=(.8, .2), diag=1, wb=.74, hs=.9), box("vb_hump2", (8, 5, 8), (0, 6.0, 2.6), (30, 0, 0), "neck")])
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 40)
    bone("tail_1", "body", [box("tl1", (2, 7, 2), (0, -3.0, 0), (0, 0, 0), "tail", .2)], (14, 0, 0))
    m.add("tail_2", "tail_1", (0, -6.2, 0), (-8, 0, 0), [box("tl2", (2, 6, 1), (0, -2.6, 0), (0, 0, 0), "tail"), box("tuft", (3, 4, 1), (0, -6.4, .4), (0, 0, 0), "hair")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def foot(p, F=0):
    return [box(f"{p}_pad", (6, 3, 7), (0, -1.3, .4), (0, 0, 0), "foot", .1), *[box(f"{p}_nail{n}", (2, 2, 1), (x, -1.9, 3.9 if n == 1 else 3.4), (0, y, 0), "nail", .1) for n, x, y in ((0, -2.2, -28), (1, 0, 0), (2, 2.2, 28))]]


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.2, FY[0], 32.6), (4, 0, 0), [box(f"{p}_sh", (5, 14, 10), (k * 2.0, 2.0, -.4), (8, 0, k * 4), "leg"), box(f"{p}_arm", (7, 9, 8), (k * .4, -4.4, -.2), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.2, 0), (-6, 0, 0), [box(f"{p}_knee", (6, 5, 6), (0, .2, .2), (0, 0, 0), "leg", .15), box(f"{p}_can", (5, 5, 5), (0, -3.4, 0), (0, 0, 0), "leg", .2)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.2, .2), (2, 0, 0), foot(p))


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.0, hip, .4), (-22, 0, 0), [box(f"{p}_th", (6, 15, 12), (k * 1.9, -3.4, .2), (4, 0, k * 4), "leg"), box(f"{p}_kn", (6, 7, 9), (k * .6, -8.6, .2), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.5, 0), (60, 0, 0), [box(f"{p}_gas", (6, 8, 8), (0, -2.0, -.6), (0, 0, 0), "leg"), box(f"{p}_tib", (5, 4, 6), (0, -5.6, 0), (0, 0, 0), "leg", .2)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -6.8, 0), (-42, 0, 0), [box(f"{p}_hock", (5, 5, 6), (0, .2, -.2), (0, 0, 0), "leg", .1), box(f"{p}_can", (5, 6, 5), (0, -3.4, .2), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -5.6, .2), (4, 0, 0), foot(p))


def fit():
    h = HIP; FY[0] = 17.0; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_toe"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0, y=0: {"jaw": [a, y, 0]}
    up = lambda x: max(0.0, x)
    ears = lambda a=0, b=None, f=0, g=None: {"l_ear": [f, -a, 0], "r_ear": [f if g is None else g, (a if b is None else b), 0]}

    class Rhino(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            for n in ("fl", "fr"): knee_forward(self.legs[n])
            self.H = self.legs["bl"].hy

        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(ears(), {"tail_1": [0, 0, 0], "tail_2": [0, 0, 0]}, *[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names])
            extra = {"walk": lambda t: add(self.neck(0, 2.4 * S(2 * t + .2)), ears(14 * S(t), 10 * S(t + .3))), "run": lambda t: add(self.neck(6, 4 + 5 * S(t + .3)), ears(0, 0, -20), {"tail_1": [-80, 0, 0], "tail_2": [-30, 0, 0]})}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """drops the horn and tosses it up"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.0
            k = [(0, f()), (.22, add(f(-.06, 3, fl=(-.05, 0, 0)), n(12, 8), ears(0, 0, -26))), (.36, add(f(-.06, 3, fl=(.12, 0, 0), fr=(-.05, 0, 0)), n(10, 0), ears(0, 0, -30), tl(-30))), (.50, add(f(-.03, -5, fl=(.12, 0, 0), fr=(-.05, 0, 0)), n(-16, -30, 0, 8, 10), ears(0, 0, -20), tl(-40))), (.68, add(f(-.03, -2, fl=(.06, 0, 0)), n(-8, -14, 0, 4, 4), tl(-20))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .42 * T

        def calm(self):
            f, n, tl = self.stand, self.neck, self.tail
            breathe = lambda t: {"body": [.25 * S(t), 0, .35 * S(t)]}
            swish = lambda t, k=1: {f"tail_{i}": [0, 0, k * 16 * S(t - .1 * i)] for i in (1, 2)}
            rest = lambda t: .5 - .5 * math.cos(2 * math.pi * min(1, max(0, (t - .45) / .5)))
            radar = lambda t: ears(34 * S(2 * t), -26 * S(3 * t + .2), 0)                                                                                 # each ear turns on its own
            lk = keyed([(0, n()), (.10, n()), (.22, n(0, -4, 12, 10)), (.38, n(0, -4, 12, 10)), (.52, n(2, 2, -12, -10)), (.70, n(2, 2, -12, -10)), (.84, n()), (1, n())])
            self.put("idle", 8.0, lambda t: add(f(-.02 - .006 * S(2 * t), bl=(.02 * rest(t), 0, 12 * rest(t))), breathe(3 * t), lk(t), radar(t), swish(4 * t)), 100)
            # alert: head up, nose into the wind, both ears working
            self.put("alert", 5.0, lambda t: add(f(0, -1), n(-10, -22 + 3 * S(5 * t), 16 * S(t), 10 * S(t)), ears(40 * S(2 * t), 40 * S(2 * t + .4), -6)), 60)
            paw = lambda t: (-.14 * S(t) * (1 if S(t) > 0 else .4), .12 * up(S(t + .25)), 14 * up(S(t)))
            # threat: horn down, snorts, scrapes the ground with a fore foot
            self.put("display", 3.0, lambda t: add(f(-.05, 3, fr=paw(3 * t)), n(10, 6 + 4 * S(3 * t), 8 * S(t), 6 * S(t)), jaw(4 * up(S(3 * t))), ears(0, 0, -30), tl(-40), swish(3 * t)), 72)
            ck = keyed([(0, f()), (.22, add(f(-.03, 1), n(6, 8))), (.40, add(f(0, -2), n(-10, -18), jaw(14), ears(0, 0, -20))), (.68, add(f(0, -2), n(-6, -10), jaw(9), ears(0, 0, -20))), (1, f())])
            self.put("call", 1.8, lambda t: add(ck(t), {"head": [1.5 * S(9 * t) if .4 < t < .68 else 0, 0, 0]}), 40, False)
            base = f(-.03, 2, fr=(-.05, 0, 0)); dn = self.reach(base, 34)
            crop = lambda t: jaw(6 * up(S(9 * t)), 3 * S(9 * t + .25))
            self.put("eat", 5.6, lambda t: add(base, dn, n(-2 + 2 * S(3 * t), 0, 12 * S(t), 6 * S(t)), crop(t), ears(20 * S(2 * t), 20 * S(2 * t + .4)), swish(4 * t)), 100)
            wt = self.reach(f(-.05, 3, fl=(.04, 0, 0)), 28, gap=-1.0); sip = keyed([(0, wt), (.62, wt), (.74, add(wt, n(-14, -14))), (.88, add(wt, n(-14, -14))), (1, wt)])
            self.put("drink", 5.0, lambda t: add(f(-.05, 3, fl=(.04, 0, 0)), sip(t), jaw(3 + 3 * S(12 * t) if t < .6 else 0), ears(20 * S(2 * t), -20 * S(3 * t)), swish(3 * t)), 80)
            # horns against horns: shoves, twists, steps back
            lo = n(8, 2); sp_ = keyed([(0, add(f(-.03, 1), n(4, 0))), (.12, add(f(-.05, 2, fl=(.05, 0, 0)), lo)), (.20, add(f(-.08, 3, fl=(.14, 0, 0), fr=(-.06, 0, 0), bl=(-.08, 0, 0)), n(6, -8), {"root@pos": [0, 0, -1.6]})), (.32, add(f(-.08, 3, fl=(.14, 0, 0), fr=(-.06, 0, 0), bl=(-.08, 0, 0)), n(6, -6, 0, 12, 18), {"root@pos": [0, 0, -1.8]})),
                                                 (.44, add(f(-.08, 3, fl=(.14, 0, 0), fr=(-.06, 0, 0), bl=(-.08, 0, 0)), n(6, -6, 0, -12, -18), {"root@pos": [0, 0, -1.8]})), (.54, add(f(-.03, 0), n(2, 0))), (.66, add(f(-.05, 2, fr=(.05, 0, 0)), lo)), (.74, add(f(-.08, 3, fr=(.14, 0, 0), fl=(-.06, 0, 0), br=(-.08, 0, 0)), n(4, -14, 0, -6, -8), {"root@pos": [0, 0, -1.8]})),
                                                 (.86, add(f(-.06, 1, fr=(.08, 0, 0)), n(-2, -16, 0, 6, 8), {"root@pos": [0, 0, -1.0]})), (1, add(f(-.03, 1), n(4, 0)))])
            self.put("spar", 5.0, lambda t: add(sp_(t), ears(0, 0, -30), swish(3 * t)), 100)

            # lying on the belly, legs folded; asleep with the chin on the ground; in the mud it rolls from side to side
            def lie(k=0):
                p = {"body": [0, 0, 0]}
                for l, q in (("fl", 1), ("fr", -1)): p.update(fore_world(self.legs[l], -70, 100, 100, roll=-8 * q))
                for l, q in (("bl", 1), ("br", -1)): p.update(self.legs[l].world(-70, 74, -78, -78, roll=-14 * q))
                return p
            ln = lie(); legs = tuple(b for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_")); base_ = self.belly
            ln = add(ln, H.root(-(base_ - .2))); tz = {"tail_1": [-30, 0, 20], "tail_2": [-20, 0, 0]}
            chin = self.reach(ln, 30, gap=.3)
            self.put("rest", 8.0, lambda t: add(ln, breathe(3 * t), lk(t), radar(t), tz), 80)
            self.put("sleep", 6.0, lambda t: add(ln, chin, breathe(t), ears(6 * S(t)), tz), 24)
            roll = keyed([(0, {}), (.14, {"body": [0, 0, 24]}), (.30, {"body": [0, 0, 52]}), (.42, {"body": [0, 0, 44]}), (.56, {"body": [0, 0, -10]}), (.72, {"body": [0, 0, -52]}), (.84, {"body": [0, 0, -42]}), (1, {})])

            def wallow(t):
                """the whole animal turns about its long axis; the feet that come free paddle"""
                a = roll(t).get("body", [0, 0, 0])[2]; p = {k: list(v) for k, v in ln.items()}; k = abs(a) / 52
                p["root"] = [0, 0, a]; p["root@pos"] = [0, p["root@pos"][1] + 7.0 * k * k, 0]
                for l in self.legs: p[self.legs[l].names[1]][0] += k * (26 + 14 * S(8 * t + .25 * len(l))) * (-1 if l[0] == "f" else -1)
                return add(p, n(2 + 4 * S(4 * t), -4, 0, 10 * S(2 * t)), ears(20 * S(6 * t), 20 * S(6 * t)), {"tail_1": [-20, 0, 40 * S(5 * t)]})
            self.put("dustbath", 8.0, wallow, 128)
    return Rhino(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("desert", 1): [(73, 68, 63), (99, 94, 87), (121, 114, 107), (141, 133, 124), (158, 151, 140), (177, 168, 156), (196, 186, 173)],
            ("desert", 0): [(81, 76, 69), (110, 103, 96), (133, 125, 117), (153, 145, 134), (170, 162, 150), (188, 179, 165), (206, 196, 182)],
            ("forest", 1): [(50, 46, 43), (70, 64, 59), (87, 80, 74), (103, 95, 88), (119, 109, 101), (136, 125, 115), (153, 142, 130)],
            ("forest", 0): [(57, 52, 49), (79, 72, 67), (98, 90, 83), (115, 106, 98), (131, 122, 112), (148, 138, 127), (165, 154, 141)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (74, 50, 34)))
    TONE = [(0, 2.4), (.15, 2.5), (.4, 2.9), (.7, 3.3), (.88, 3.8), (1, 4.1)]

    def sexed(self, c):
        k = c.key
        if k[:3] in ("vb_", "vf_"): return (k[:3] == "vb_") != (self.v == "desert")
        return super().sexed(c)

    def mud(self, col, k, x, y, z):
        n = vnoise(x, y, z, 6, 31); return mix(col, (142, 116, 86) if self.v == "desert" else (98, 70, 50), max(0, min(1, k * (.3 + 1.2 * n))) * .5)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role
        T = lambda t, amp=.3: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, v); arc = z + 3.2 * math.sin((v - .1) * 2.6)
            if r == "neck":
                if (arc + 1.0) % 5 < 1: t -= 1.1                                                                                               # deep folds round the neck
            elif abs(arc - 27.5) < .55 or abs(arc - 6.5) < .55 and v > .1: t -= 1.3                                                              # fold behind the shoulder and before the thigh
            elif .25 < v < .8 and 9 < z < 26 and abs(((z + 1.2 * math.sin(y * .4)) % 5.2) - 2.6) < .4 and vnoise(x, y, z, 6, 15) > .42: t -= .6      # ribs
            elif KH.crack(self, x, y, z, 5.5): t -= .8
            return self.mud(T(t), .25 + max(0, .35 - v) * 1.4, x, y, z)
        if r == "tail": return T(2.7, .3)
        if r == "hair": return None if rnd(i, len(c.key)) < .4 and j > rh - 3 and face != "top" else (38, 33, 30)
        if r == "nail": return mul((96, 88, 78), 1.15 if j == 0 else .9)
        if r == "foot": return mul(self.ramp[1], .9) if face == "bottom" else self.mud(T(2.4), .7, x, y, z)
        out = nr[0] * side > -.5; t = interp([(0, 2.4), (8, 2.7), (18, 3.1), (28, 3.7)], y) - (0 if out else .8)
        if y < 14 and (y + .8 * math.sin(z * .8 + x)) % 3.6 < .8: t -= .85
        elif KH.crack(self, x, y, z, 5): t -= .8
        return self.mud(T(t), .2 + max(0, 12 - y) / 22, x, y, z)
