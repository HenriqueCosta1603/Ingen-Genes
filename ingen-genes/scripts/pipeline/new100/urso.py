"""InGen Genes, living animal of forest and mountain - brown bears. Few sharp blocks. Head in urso_head.py.
Body measured on the outlines phylopic.org 1cddcd20 (K. Caspar), 0cd82109 (xgirouxb) and c7fbe213 (M. Michaud), all public domain or CC0, only to take measurements; 30 model pixels = 1 m in the female (1.0 m at the hump, 1.55 m nose to rump).
Two real kinds: forest = European brown bear (Ursus arctos arctos: even warm brown, low hump, rounder ears), arctic = grizzly (U. a. horribilis: high hump, silver-tipped hair on back and shoulders, dark legs, very long pale claws).
Identity: hump of muscle over the shoulders higher than the rump, dished face, walks on the whole sole with toes turned in, stands up to look and smell, tail hidden in the fur.
Fact (San Diego Zoo fact sheet; IUCN): head and body 1-2.8 m, up to 1.5 m at the shoulder, tail 6-20 cm, claws 5-10 cm, males 1.2-2.2 times the weight; digs roots, eats berries, honey and spawning salmon, sleeps five to seven months in a den without eating;
threat = head low, ears back, huffing, blows with the fore paws on the ground and a charge that often stops short. Guess: exact shades."""
from kit67 import *
from skin import *
import urso_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "brown_bear", 17.0, .5333, .75, True, "brachiosaurus"
SHUT = (0, .2, -.42); SHUTX = .42; DEADNECK = 0; CUTOUT = ()
FY = [18.0]
SHOW = ("walk", "attack", "watch", "catch"); LENS, LIFT = 40, .95; CAMS = {"watch": dict(lens=29, target=[0, .5, 1.75]), "attack": dict(lens=33, target=[0, .2, 1.3]), "rip": dict(lens=29, target=[0, .5, 1.75])}
LABEL = dict(forest="europeu, da floresta", arctic="grizzly, da neve e da montanha", walk="anda", run="corre", display="ameaça", watch="de pé, farejando", attack="patada", rip="abre a colmeia", catch="pesca", rub="se coça na árvore", rest="descansa")
INFO = dict(guide="forest", egg=(0x7A5636, 0x33241B), drops=[("minecraft:bone", 1, 2), ("minecraft:leather", 0, 2)], pt="Urso-pardo", en="Brown Bear")
WALK, ROTARY = (0, .25, .5, .75), (0, .42, .12, .54)
CYCLE = dict(walk=(1.05, .86, .66, .17, .015, 1.4, 4.5, 22, WALK), run=(.52, 1.25, .38, .28, .06, 6.0, 1.0, 34, ROTARY), t=1.3, w=2, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-6.6, 19.6, 4.2, 6.0, 5.2), h0=(-3.6, 19.8, 6.4, 8.0, 7.2), h1=(3, 20.2, 8.4, 9.0, 8.4), b1=(10, 20.4, 9.0, 9.4, 8.9), b2=(15.5, 20.6, 9.0, 8.6, 8.7), b3=(20.5, 21.2, 10.8, 8.4, 8.4), b35=(25, 21.4, 10.4, 8.0, 7.8), b4=(29.5, 21.6, 7.0, 7.2, 6.6))
NK = dict(n0=(26, 21.8, 7.2, 7.4, 6.8), n1=(31.5, 22.0, 5.7, 6.4, 5.9), n2=(36, 22.4, 4.6, 5.2, 5.0))
PIV = dict(body=(0, 17.0), neck_1=(26, 21.8), neck_2=(31.5, 22.0), head=(36.4, 22.6), tail_1=(-6.8, 22.0))


def build(hip=HIP):
    m = D.Model(SP, 1.4, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.62, hs=.60, diag=3, tuck=True, o=(.6, .6)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    P0 = lambda z, y: (0, y - 17.0, z)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=3, wb=.8), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "hmp", "b3", "b35", "torso", wt=.52), *seg("body", "breast", "b35", "b4", "torso", wb=.76, wt=.52, o=(.6, 0)),
                                                 *loft("gz_a", (14.5, 11.6), (20.5, 13.2), (1.6, 1, 4.4), (3.4, 1, 4.9), "hump", o=(.3, .3), wt=.7, side=False), *loft("gz_b", (20.5, 13.2), (25, 13.0), (3.4, 1, 4.9), (3.0, 1, 4.6), "hump", o=(.3, .3), wt=.7, side=False), *loft("gz_c", (25, 13.0), (31, 9.6), (3.0, 1, 4.6), (1.6, 1, 4.0), "hump", o=(.3, .3), wt=.7, side=False)])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", hs=.66))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", hs=.66))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 12)
    bone("tail_1", "body", [box("tl1", (4, 5, 3), (0, -1.8, .3), (0, 0, 0), "tail")], (-8, 0, 0))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.0, FY[0], 25.0), (20, 0, 0), [box(f"{p}_sh", (6, 12, 10), (k * 1.3, .9, -.6), (-10, 0, -k * 5), "leg"), box(f"{p}_arm", (7, 8, 8), (k * .6, -5.4, .2), (-8, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -8.0, 0), (-28, 0, 0), [box(f"{p}_for", (7, 10, 7), (k * .2, -3.2, .3), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.4, 0), (8, 0, 0), [box(f"gz_{p}_cl", (7, 1, 2), (-k * .5, -1.95, 8.2), (22, -5 * k, 0), "claw", -.06), box(f"{p}_paw", (7, 3, 8), (-k * .1, -1.2, 1.8), (0, -5 * k, 0), "paw", .1), box(f"{p}_cl", (7, 1, 2), (-k * .4, -1.6, 6.6), (14, -5 * k, 0), "claw", -.05)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.0, hip, 0), (-30, 0, 0), [box(f"{p}_th", (7, 13, 11), (k * 1.0, -1.2, .4), (8, 0, -k * 4), "leg"), box(f"{p}_kn", (7, 7, 8), (k * .8, -6.0, .4), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -7.6, 0), (62, 0, 0), [box(f"{p}_gas", (7, 9, 7), (k * .3, -3.2, -.1), (4, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, 0), (-30, 0, 0), [box(f"{p}_can", (6, 4, 6), (0, -.6, 0), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -2.2, 0), (-2, 0, 0), [box(f"{p}_paw", (7, 3, 11), (-k * .1, -.4, 1.9), (0, -7 * k, 0), "paw", .05), box(f"{p}_cl", (6, 1, 2), (-k * .7, -1.0, 7.9), (6, -7 * k, 0), "claw", -.05)])


def fit():
    h = HIP; FY[0] = 18.0; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes if c.role != "claw" for p in m.cube_corners(b, c).values())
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

    class Bear(H.Maker):
        FLOOR = .015

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], ears(0))
            low = {"walk": (12, -6), "run": (8, -10)}.get(name)                                                        # carries the head below the hump
            super().put(name, length, lambda t: add(zero, pose(t), self.neck(*low) if low else {}), n, loop)

        def attack(self):
            """half rears up and strikes with one paw, the weight of the body behind it"""
            f, n = self.stand, self.neck; T = 1.0
            up = lambda y, p, a, b: f(y, p, fl=a, fr=b)
            k = [(0, f()), (.18, add(f(-.12, 3), n(-6, 4), jaw(12), ears(-30))),
                 (.36, add(up(-.10, -30, (.30, .62, -30), (.55, 1.25, -70)), {"body": [0, -10, -6]}, n(26, -12, 8), jaw(34), ears(-40))),
                 (.44, add(up(-.10, -26, (.30, .55, -30), (.95, 1.10, -50)), {"body": [0, -2, 0]}, n(24, -12), jaw(36), ears(-40))),
                 (.54, add(up(-.08, -6, (.25, .22, 0), (.75, .22, 40)), {"body": [0, 12, 8]}, n(14, -8, -8), jaw(28), ears(-40))),
                 (.64, add(up(-.10, 3, (.20, 0, 0), (.45, 0, 0)), {"body": [0, 8, 4]}, n(12, -4), jaw(14), ears(-30))),
                 (.80, add(up(-.05, 2, (.10, 0, 0), (.25, 0, 0)), n(6, 0), jaw(6), ears(-10))), (1.0, f())]
            self.put("attack", T, keyed(k), 44, False); self.hit = .52

        def upright(self, a=-74, arms=(-30, -62, -30), thigh=-34, spread=9):
            hp = {**self.legs["bl"].world(thigh, 24, -30, 0, roll=-spread), **self.legs["br"].world(thigh, 24, -30, 0, roll=spread)}
            r = -min(-q[1] for b in ("bl_toe",) for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, hp, {"root": (0, 0, 0)}).values()); p = add(hp, H.root(r), {"body": [a, 0, 0]})
            for l, k in (("fl", 1), ("fr", -1)): p = add(p, self.arm(l, a, arms if not isinstance(arms, dict) else arms[l], 6 * k))
            return p

        def arm(self, l, a, w, roll=0): sh = self.shoulder(a, self.legs[l]); q = fore_world(self.legs[l], *w, roll=roll); q[l + "_upper@pos"] = [0, sh[1], -sh[0]]; return q

        def lie(self, fo, hi, roll=0, back=12):
            p = {}
            for l, k in (("fl", 1), ("fr", -1)): p.update(fore_world(self.legs[l], *fo, roll=-8 * k))
            for l, k in (("bl", 1), ("br", -1)): p.update(self.legs[l].world(*hi, roll=-back * k))
            low = min(-q[1] for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_") or b == "body" for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, p, {"root": (0, 0, 0)}).values())
            return add(p, H.root(-low), {"body": [0, 0, 0]})

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.35 * k * S(t), 0, 0]}
            flick = lambda t: {"l_ear": [14 * max(0, S(3 * t)) ** 6, 0, 0], "r_ear": [14 * max(0, S(2 * t + .4)) ** 6, 0, 0]}
            sn = keyed([(0, n(8, 2)), (.14, n(22, 2, 12, 8)), (.28, n(24, 0, -12, -8)), (.38, n(2, -4)), (.48, n(-6, -8, 20, 14)), (.62, n(-6, -8, 20, 14)), (.70, n(-6, -6, -20, -14)), (.86, n(-6, -6, -20, -14)), (1, n(8, 2))])
            self.put("idle", 8.0, lambda t: add(f(-.012), breathe(4 * t), sn(t), flick(t)), 90)
            lk = keyed([(0, n(-14, 2)), (.12, n(-14, 2, 22, 16)), (.38, n(-14, 0, 22, 16)), (.50, n(-14, 2, -22, -16)), (.80, n(-14, 0, -22, -16)), (1, n(-14, 2))])
            self.put("alert", 4.0, lambda t: add(f(0, -3), lk(t), breathe(3 * t), n(0, 2.5 * S(12 * t)), ears(10)), 60)
            # stands up to see and smell farther: no threat, but it looks like one
            wt = keyed([(0, n(52, 14)), (.16, n(52, 10, 20, 14)), (.36, n(48, 8, 24, 16)), (.52, n(52, 14, -20, -14)), (.78, n(48, 8, -24, -16)), (1, n(52, 14))])
            self.put("watch", 8.0, lambda t: add(self.upright(-74 + 1.2 * S(3 * t)), {"body": [0, 7 * S(t), 1.5 * S(2 * t)]}, wt(t), n(0, 3 * S(16 * t)), ears(8), jaw(3 + 3 * S(4 * t))), 130)
            # threat: head low, ears flat, huffs, and slaps the ground with one paw after the other
            slap = lambda t: (.20 * max(0, S(2 * t)), .30 * max(0, S(2 * t)) ** .8, -24 * max(0, S(2 * t))); s2 = lambda t: slap(t + .25)
            self.put("display", 2.0, lambda t: add(f(-.05, 3, fl=slap(t), fr=s2(t)), n(20, -10, 9 * S(t), 6 * S(t)), jaw(14 + 12 * max(0, S(4 * t))), ears(-46), {"body": [0, 3 * S(t), 2 * S(t)]}), 60)
            rt = keyed([(0, f()), (.22, add(f(-.02, -3), n(4, -4), jaw(8), ears(-20))), (.38, add(f(-.06, 2), n(10, -22), jaw(38), ears(-44))), (.74, add(f(-.06, 2), n(12, -22), jaw(34), ears(-44))), (1, f())])
            self.put("call", 1.8, lambda t: add(rt(t), jaw(5 * S(12 * t) if .34 < t < .76 else 0), n(0, 0, 5 * S(3 * t) if .34 < t < .76 else 0)), 60, False)
            b0 = f(-.20, 11, fl=(.30, 0, 0), fr=(.30, 0, 0)); dn = self.reach(b0, 54, gap=1.0)

            def dig(t):
                if t < .56:
                    s = 6 * t / .5; q = lambda o: (.42 + .30 * S(s + o), .20 * max(0, S(s + o + .25)), 30 * S(s + o)); return add(f(-.20, 11, fl=q(0), fr=q(.5)), dn, n(2 * S(2 * s)), {"body": [0, 0, 1.6 * S(s)]})
                k = ez(t, .56, .60) - ez(t, .94, 1); return add(b0, dn, n(-6 * k + 3 * k * S(5 * t), 0, 0, 0, 8 * k * S(3 * t)), jaw(k * (7 + 7 * S(16 * t))))
            self.put("dig", 8.0, dig, 200)
            self.put("eat", 4.0, lambda t: add(b0, dn, n(-5 + 3 * S(3 * t), 0, 5 * S(t), 0, 8 * S(2 * t)), jaw(7 + 7 * S(10 * t)), flick(t)), 90)
            def rip(t):
                s = 4 * t; w = lambda o: (-128 - 18 * S(s + o), -140 + 24 * S(s + o - .15), -112 + 34 * S(s + o - .2))
                return add(self.upright(-74, dict(fl=w(0), fr=w(.5))), {"body": [2 * S(2 * s), 3 * S(s), 2 * S(s)]}, n(20, 6 + 5 * S(2 * s), 5 * S(s)), jaw(8 + 8 * S(3 * s)))
            self.put("rip", 3.0, rip, 110)

            def rub(t):                                                                                                 # its back against a trunk, up and down
                b = S(3 * t); q = self.upright(-86 + 2 * b, (-18, -46, -20), -34 - 9 * b)
                return add(q, {"body": [0, 5 * S(3 * t + .25), 3 * S(3 * t + .1)]}, n(44, -8 + 6 * b, 12 * S(t), 0, 8 * S(3 * t + .2)), jaw(10 + 5 * b), ears(-12))
            self.put("rub", 6.0, rub, 140)
            # fishing: waits with the nose over the water, then plunges the head in and comes up with a salmon
            w0 = f(-.14, 8, fl=(.24, 0, 0), fr=(.14, 0, 0)); nose = self.reach(w0, 46, gap=4.5); deep = n(26, 10)
            self.put("angle", 5.0, lambda t: add(w0, nose, breathe(3 * t), n(0, 0, 7 * S(t), 5 * S(t)), flick(t), jaw(2)), 60)
            ck = keyed([(0, add(w0, nose, jaw(2))), (.12, add(w0, nose, n(-14, -4), jaw(26))), (.22, add(f(-.24, 15, fl=(.46, 0, 0), fr=(.34, 0, 0)), nose, deep, jaw(34))), (.30, add(f(-.24, 15, fl=(.46, 0, 0), fr=(.34, 0, 0)), nose, deep, jaw(9))),
                        (.44, add(w0, n(4, -14), jaw(9))), (.52, add(w0, n(2, -14, 14, 12), jaw(9))), (.60, add(w0, n(2, -14, -14, -12), jaw(9))), (.68, add(w0, n(2, -14, 8, 8), jaw(9))), (.80, add(w0, n(2, -26), jaw(22))), (.88, add(w0, n(2, -18), jaw(4))), (1, add(w0, nose, jaw(2)))])
            self.put("catch", 2.4, ck, 70, False)
            ln = self.lie((44, -86, -4), (-74, 70, -70, 0))
            base = f(-.18, 11, fl=(.24, 0, 0), fr=(.32, 0, 0)); lap = self.reach(base, 44, gap=-.4)
            self.put("drink", 3.0, lambda t: add(base, lap, n(1.5 * S(6 * t)), jaw(4 + 4 * S(6 * t)), flick(t)), 60)
            lz = keyed([(0, n(4, 0)), (.2, n(2, 0, 18, 12)), (.45, n(2, 0, 18, 12)), (.6, n(10, 0, -10, -8)), (.85, n(10, 0, -10, -8)), (1, n(4, 0))])
            self.put("rest", 8.0, lambda t: add(ln, breathe(3 * t), lz(t), flick(t)), 80)
            chin = self.reach(ln, 8, gap=.2)
            self.put("sleep", 8.0, lambda t: add(ln, chin, breathe(2 * t, 1.6), n(0, 0, 26, 16)), 30)
    return Bear(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(50, 33, 23), (68, 45, 30), (90, 60, 38), (112, 76, 47), (133, 92, 57), (154, 110, 70), (176, 131, 88)],
            ("forest", 0): [(60, 41, 28), (82, 56, 37), (107, 74, 48), (130, 92, 60), (152, 111, 73), (173, 131, 90), (194, 153, 110)],
            ("arctic", 1): [(36, 26, 21), (48, 35, 27), (62, 46, 35), (80, 61, 46), (104, 82, 62), (140, 118, 92), (182, 164, 138)],
            ("arctic", 0): [(42, 30, 24), (57, 42, 32), (75, 56, 42), (97, 74, 55), (124, 99, 74), (160, 137, 107), (200, 183, 156)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (92, 56, 30)))

    def sexed(self, c): return c.key.startswith("gz_") and self.v != "arctic" or super().sexed(c)

    def fur(self, t, c, face, i, j, amp=1.0):
        """tufts of hair: two pixels wide, three long, each a little lighter at its lower end"""
        k = sum(map(ord, c.key)); o = int(rnd(k, i // 2, 3) * 3); a, b = (i // 2, (j + o) // 3) if face not in ("top", "bottom") else (i // 2, (j + o) // 3)
        r = rnd(k, ord(face[0]), a, b); t += amp * ((r - .5) * 1.3 + (.35 if (j + o) % 3 == 2 else 0))
        return self.ramp[max(0, min(6, round(t)))]

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; gz = self.v == "arctic"
        if r == "claw":
            if c.key.startswith("gz_"): nz = 1
            elif gz: nz *= .7
            lo, hi = ((150, 134, 108), (226, 212, 182)) if gz else ((40, 32, 27), (120, 100, 76))
            return mix(lo, hi, nz) if face in ("east", "west") or i % 2 == 0 else None
        if r == "paw":
            if face == "bottom": return (52, 40, 36)
            return mul(self.ramp[0], .85) if face == "front" and i % 2 == 1 and j > 0 else self.fur(.9, c, face, i, j, .8)
        if r == "tail": return self.fur(2.4, c, face, i, j)
        if r == "leg":
            t = interp([(3, .7), (9, 1.3), (16, 2.6), (22, 3.4)], y)
            return self.silver(self.fur(t, c, face, i, j), c, face, i, j, y - 6) if gz else self.fur(t, c, face, i, j)
        if r == "hump": t = 4.2
        else:
            v = self.spine(bone, y, z)[1]; t = interp([(0, 1.0), (.22, 1.8), (.5, 3.0), (.8, 3.7), (1, 3.9)], v)
            if r == "neck": t += .3
        return self.silver(self.fur(t, c, face, i, j), c, face, i, j, y) if gz else self.fur(t, c, face, i, j)

    def silver(self, col, c, face, i, j, y):
        """the pale tips of the guard hairs, thickest on hump and back"""
        p = interp([(14, 0), (22, .16), (28, .42), (33, .55)], y); r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j // 2, 8)
        return mix(col, self.ramp[6], .75 if r < p * .5 else .4) if r < p else col
