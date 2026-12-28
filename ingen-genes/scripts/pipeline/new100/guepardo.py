"""InGen Genes, living animal of the savanna - cheetahs. Few sharp blocks. Head in guepardo_head.py.
Body measured on the outlines phylopic.org 6290407d (nicubunu), 1b25ddef (M. Speight) and b660d937 (M. Michaud), all public domain, only to take measurements; 43.6 model pixels = 1 m in the female (0.78 m at the shoulder).
Two real kinds: forest = Southern/East African cheetah (Acinonyx jubatus jubatus, savanna and bush: golden, solid black spots), desert = Saharan cheetah (A. j. hecki: somewhat smaller, nearly white, spots that fade from dark on the spine to pale brown on the legs, tear marks often missing).
Identity: deep chest and tucked belly, long thin legs, small round head, short rough mane on the nape, long tail with rings and a white tip.
Fact (Wikipedia, Cheetah): 67-94 cm at the shoulder, head and body 1.1-1.5 m, tail 60-80 cm, 21-65 kg, males larger; the back bends and stretches with every bound; two moments in the air per stride; stalks to 60 m, chases for some 170 m and up to a minute, trips the prey with the dewclaw,
then pants for 20-30 minutes beside it; success 25-40 %; keeps watch from high places; purrs, chirps like a bird; cannot roar. Guess: exact shades."""
from kit67 import *
from skin import *
import guepardo_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "cheetah", 25.0, .367, .5, True, "brachiosaurus"
SHUT = (0, 0, -.45); DEADNECK = 0; CUTOUT = ("ear", "mane", "hair")
FY = [23.0]
SHOW = ("walk", "run", "stalk", "watch"); LENS, LIFT = 42, .9
LABEL = dict(forest="da savana", desert="do Saara", walk="anda", run="dispara", stalk="espreita", watch="vigia do alto", pant="ofega depois da corrida", eat="come")
INFO = dict(guide="forest", egg=(0xDDB070, 0x2A201C), drops=[("minecraft:bone", 0, 2)], pt="Guepardo", en="Cheetah")
WALK, ROTARY = (0, .25, .5, .75), (0, .38, .88, .50)                                                # bl, fl, br, fr; rotary gallop: left hind, right hind, stretched in the air, right fore, left fore, gathered in the air
CYCLE = dict(walk=(.95, .72, .64, .12, .010, 1.0, 1.2, 26, WALK), run=(.42, 1.10, .21, .30, .05, 2.0, .6, 40, ROTARY), stalk=(1.3, .80, .66, .10, .004, .6, .8, 24, WALK), t=1.0, w=10, fight="swipe")
# z, y, up, down, half width
ST = dict(t1=(-5.6, 26.4, 2.8, 3.8, 2.4), h0=(-2.8, 26.2, 5.0, 5.4, 3.7), h1=(3, 26.4, 5.6, 5.8, 4.2), b1=(10, 26.4, 5.6, 5.4, 4.0), b2=(18, 26, 6.2, 7.4, 4.2), b3=(26, 26, 7.6, 8.2, 4.1), b4=(32, 26.4, 6.8, 6.4, 3.5))
NK = dict(n0=(30.2, 27.6, 5.4, 6.2, 3.4), n1=(35.4, 30.2, 4.2, 4.6, 3.0), n2=(40.4, 33.0, 3.4, 3.6, 2.7))
PIV = dict(body=(0, 25.0), chest=(13.0, 27.0), neck_1=(30.2, 27.6), neck_2=(35.4, 30.2), head=(40.6, 33.4), tail_1=(-5.4, 27.4))


def build(hip=HIP):
    m = D.Model(SP, .8, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.62, hs=.62, diag=3, tuck=True, o=(.6, .6)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8, hs=.8, up=-.5), *seg("body", "hip", "h0", "h1", "torso", diag=1, wb=.8, hs=.8), *seg("body", "belly", "h1", "b1", "torso", o=(.6, 1.0)), *seg("body", "loin", "b1", "b2", "torso", o=(1.0, -3.0), diag=1)])
    bone("chest", "body", [*seg("chest", "mid", "b1", "b2", "torso", o=(-2.0, .6)), *seg("chest", "chest", "b2", "b3", "torso"), *seg("chest", "breast", "b3", "b4", "torso", o=(.6, 0), diag=1, wb=.74, hs=.85), box("brisket", (5, 9, 5), (0, -4.2, 16.9), (-26, 0, 0), "torso")])
    bone("neck_1", "chest", [*seg("neck_1", "nk0", "n0", "n1", "neck", o=(.6, .6), diag=1, hs=.8), box("vb_m_mane1", (2, 3, 7), (0, 5.2, 1.6), (-26, 0, 0), "mane")])
    bone("neck_2", "neck_1", [*seg("neck_2", "nk1", "n1", "n2", "neck", o=(.6, .6), diag=1, hs=.8), box("vb_m_mane2", (2, 2, 6), (0, 4.6, 2.0), (-29, 0, 0), "mane")])
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 6)
    bone("tail_1", "body", [box("tl1", (3, 3, 9), (0, 0, -3.8), (0, 0, 0), "tail", .15)], (-48, 0, 0))
    m.add("tail_2", "tail_1", (0, 0, -7.8), (10, 0, 0), [box("tl2", (3, 3, 9), (0, 0, -3.8), (0, 0, 0), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -7.8), (26, 0, 0), [box("tl3", (3, 3, 9), (0, 0, -3.8), (0, 0, 0), "tail", .1)])
    m.add("tail_4", "tail_3", (0, 0, -7.8), (26, 0, 0), [box("tl4", (3, 3, 7), (0, 0, -3.0), (0, 0, 0), "tail", .3), box("tl5", (2, 2, 2), (0, .2, -7.0), (0, 0, 0), "tail", .25)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def paw(p):
    return [box(f"{p}_paw", (3, 2, 5), (0, -.7, .8), (0, 0, 0), "paw", .3)]


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 2.7, FY[0], 29.6), (22, 0, 0), [box(f"{p}_sh", (3, 11, 7), (k * 1.0, .6, -.2), (-10, 0, k * 5), "leg"), box(f"{p}_arm", (3, 6, 5), (k * .3, -5.4, .2), (-12, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -8.0, 0), (-28, 0, 0), [box(f"{p}_for", (3, 7, 4), (0, -2.2, .2), (0, 0, 0), "leg"), box(f"{p}_for2", (3, 6, 3), (0, -7.6, .1), (0, 0, 0), "leg", -.15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.2, 0), (6, 0, 0), [box(f"{p}_wr", (3, 5, 3), (0, -1.8, .1), (0, 0, 0), "leg", -.05), *[box(f"{p}_paw", (3, 2, 5), (0, -4.8, .9), (0, 0, 0), "paw", .3)]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 2.5, hip, 0), (-26, 0, 0), [box(f"{p}_th", (4, 11, 9), (k * .9, -2.8, 0), (6, 0, k * 3), "leg"), box(f"{p}_kn", (3, 6, 6), (k * .5, -7.6, .2), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.0, 0), (68, 0, 0), [box(f"{p}_gas", (3, 7, 5), (0, -2.4, -.6), (4, 0, 0), "leg"), box(f"{p}_tib", (3, 6, 3), (0, -7.8, 0), (0, 0, 0), "leg", -.15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-36, 0, 0), [box(f"{p}_hock", (3, 4, 4), (0, .2, -.3), (0, 0, 0), "leg", -.05), box(f"{p}_can", (3, 7, 3), (0, -4.2, 0), (0, 0, 0), "leg", -.2)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -7.4, 0), (-6, 0, 0), paw(p))


def fit():
    h = HIP; FY[0] = 23.0; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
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
    jaw = lambda a=0, y=0: {"jaw": [a, y, 0]}
    up = lambda x: max(0.0, x)
    ears = lambda a=0, b=None, f=0: {"l_ear": [f, -a, -abs(a) * .5], "r_ear": [f, a if b is None else b, abs(a if b is None else b) * .5]}                    # a = turned back

    class Cat(H.Maker):
        FLOOR = .015
        CROUCH = {"stalk": .20}

        def __init__(self, sp):
            super().__init__(sp); self.bend_ = 0.0
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy; self.C = (PIV["chest"][0], PIV["chest"][1])

        # ---- the spine: + = back arched (hind and fore legs gathered), - = stretched
        def arch(self, name, t): return 5.0 - 11.0 * math.cos(2 * math.pi * (t - .40)) if name == "run" else 0.0

        def bow(self): a = self.bend_; return {"body": [-a, 0, 0], "chest": [2 * a, 0, 0], **{n: [-a / 2, 0, 0] for n in self.necks}}

        def shoulder(self, pitch, leg):
            z, y = leg.hz, leg.hy - self.by
            if leg.name[0] == "b": nz, ny = H.rot2(z, y, pitch); return (nz - z) * 0, (ny - y) * 0                                  # the hips are the middle of every turn
            a = self.bend_; cz, cy = self.C[0], self.C[1] - PIV["body"][1]; dz, dy = H.rot2(z - cz, y - cy, 2 * a); nz, ny = H.rot2(cz + dz, cy + dy, pitch - a)
            return nz - z, ny - y

        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(ears(), {"chest": [0, 0, 0]}, *[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names])
            extra = {"walk": lambda t: add(self.neck(0, 1.6 * S(2 * t + .2)), {f"tail_{i}": [0, 5 * S(t - .1 * i), 0] for i in (1, 2, 3, 4)}),
                     "run": lambda t: add(self.neck(20, -10), ears(30), {"tail_1": [44 + 8 * S(t + .1), 4 * S(t), 0], "tail_2": [-6 + 6 * S(t), 4 * S(t - .1), 0], "tail_3": [-22 + 8 * S(t - .1), 0, 0], "tail_4": [-14 + 10 * S(t - .2), 0, 0]}),
                     "stalk": lambda t: add(self.neck(38, -34), ears(-6), {"tail_1": [6, 0, 0], "tail_4": [0, 10 * S(2 * t), 0]})}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """hooks with the dewclaw of a fore paw, then the bite"""
            f, n = self.stand, self.neck; T = .7
            k = [(0, f()), (.22, add(f(-.06, -6, fr=(.02, .30, 40)), n(-4, 0), jaw(6), ears(40))), (.42, add(f(-.09, -2, fr=(.44, .30, -20)), n(6, -4, -6), jaw(16), ears(50))), (.56, add(f(-.12, 5, fr=(.30, .02, 0)), n(18, -6, 6), jaw(24), ears(50))), (.70, add(f(-.10, 4, fr=(.22, 0, 0)), n(16, -4), jaw(2), ears(40))), (1, f())]
            self.put("attack", T, keyed(k), 30, False); self.hit = .46 * T

        def sit(self, a=-33):
            """haunches on the ground, fore legs upright"""
            low = 0
            for _ in range(1):
                hp = lambda r: {**self.legs["bl"].world(-78, 62, -70, -70, roll=-8), **self.legs["br"].world(-78, 62, -70, -70, roll=8)}
                p = hp(0); lo = lambda y: min(-q[1] for b in ("bl_foot", "bl_toe", "body") for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, {**p, "body": [a, 0, 0]}, {"root": (0, y, 0)}).values())
                r = -lo(0)
            sh = {l: self.shoulder(a, self.legs[l]) for l in ("fl", "fr")}
            return add(p, H.root(r), {"body": [a, 0, 0]}, *[self.legs[l].solve(-9.5, 0, 0, r, sh[l]) for l in ("fl", "fr")])

        def calm(self):
            f, n, tl = self.stand, self.neck, self.tail
            breathe = lambda t, k=1: {"body": [.25 * k * S(t), 0, 0], "chest": [-.5 * k * S(t), 0, 0]}
            swish = lambda t, k=1: {f"tail_{i}": [2 * i * k * S(2 * t - .1 * i), 9 * k * S(t - .13 * i), 0] for i in (1, 2, 3, 4)}
            flick = lambda t, a: 34 * math.exp(-((t - a) / .012) ** 2)
            lk = keyed([(0, n()), (.10, n()), (.18, n(0, 0, 22, 18)), (.36, n(0, 0, 22, 18)), (.46, n(-3, 2, -26, -20)), (.66, n(-3, 2, -26, -20)), (.78, n()), (1, n())])
            self.put("idle", 7.0, lambda t: add(f(-.012 - .003 * S(3 * t)), breathe(4 * t), lk(t), ears(flick(t, .3), flick(t, .55)), swish(2 * t)), 100)
            self.put("alert", 4.0, lambda t: add(f(0, -1), n(-14, 10, 18 * S(t), 14 * S(t)), breathe(4 * t), ears(-8), {"tail_4": [0, 14 * S(3 * t), 0]}), 50)
            # threat: crouches, ears flat, hisses and slaps the ground with both fore paws
            crl = lambda t: keyed([(0, (0, 0, 0)), (.30, (0, 0, 0)), (.40, (.10, .20, 20)), (.47, (.20, 0, 0)), (.62, (.20, 0, 0)), (.76, (0, 0, 0)), (1, (0, 0, 0))])
            sl = lambda t: (.0, 0, 0) if t < .30 or t > .76 else (.10, .22 * math.sin(math.pi * (t - .30) / .17), 20) if t < .47 else (.10, 0, 0)
            self.put("display", 2.4, lambda t: add(f(-.20 + (.05 if .3 < t < .47 else 0), 4 - (8 if .3 < t < .47 else 0), fl=sl(t), fr=sl(t)), n(22, -18, 0, 0, 0), jaw(22 + 8 * S(4 * t)), ears(70, None, -20), swish(3 * t, 1.6)), 60)
            # chirp: short, head thrown up, jaw snaps open twice
            ck = keyed([(0, f()), (.20, add(f(), n(-8, 0))), (.30, add(f(), n(-14, -6), jaw(20))), (.42, add(f(), n(-10, -2), jaw(2))), (.55, add(f(), n(-14, -6), jaw(20))), (.68, add(f(), n(-10, 0), jaw(2))), (1, f())])
            self.put("call", 1.2, ck, 30, False)
            # panting after the sprint: stands with hanging head, flanks pumping
            self.put("pant", 1.2, lambda t: add(f(-.03 - .008 * S(3 * t), 1, fl=(.05, 0, 0), bl=(-.05, 0, 0)), breathe(3 * t, 6), n(24, -8 + 2 * S(3 * t)), jaw(20 + 4 * S(3 * t)), ears(24), swish(t, .4)), 40)
            # sits on a high place and keeps watch
            st = self.sit(); up_ = n(34, 6)
            wk = keyed([(0, n()), (.12, n(0, 0, 30, 24)), (.34, n(0, 0, 30, 24)), (.48, n(-4, 0, 0, 0)), (.60, n(0, 0, -34, -26)), (.84, n(0, 0, -34, -26)), (1, n())]); tsit = {"tail_1": [62, 20, 0], "tail_2": [14, 26, 0], "tail_3": [-10, 30, 0], "tail_4": [-14, 30, 0]}
            self.put("watch", 8.0, lambda t: add(st, up_, wk(t), breathe(4 * t), ears(flick(t, .28), flick(t, .7)), tsit, {"tail_4": [0, 16 * S(3 * t), 0]}), 100)

            # lying like a sphinx; asleep with the chin on the ground
            def lie():
                p = {}
                for l, k in (("fl", 1), ("fr", -1)): p.update(fore_world(self.legs[l], 46, -84, -84, roll=-4 * k))
                for l, k in (("bl", 1), ("br", -1)): p.update(self.legs[l].world(-76, 70, -80, -80, roll=-14 * k))
                return p
            ln = lie(); lows = min(-q[1] for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_") or b in ("body", "chest") for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, ln, {"root": (0, 0, 0)}).values())
            sh = max(0, 0); ln = add(ln, {"body": [0, 0, 0]}, H.root(-lows)); tz = {"tail_1": [40, 14, 0], "tail_2": [-4, 20, 0], "tail_3": [-20, 26, 0], "tail_4": [-24, 30, 0]}
            # eating: lying before the prey, tears, looks round
            dn = self.reach(ln, 30, gap=.6); base = add(ln, tz)
            et = keyed([(0, dn), (.08, add(dn, jaw(18))), (.13, add(dn, n(3), jaw(2))), (.20, add(dn, n(-8, -4, 0, 10, 14), jaw(2))), (.26, add(dn, jaw(18))), (.31, add(dn, n(3), jaw(2))), (.38, add(dn, n(-9, -4, 0, -10, -14), jaw(2))), (.44, dn), (.54, add(dn, n(-46, 6, 14, 10))), (.78, add(dn, n(-46, 6, -16, -14))), (.90, add(dn, n(-20))), (1, dn)])
            self.put("eat", 4.8, lambda t: add(base, et(t), jaw(5 * up(S(14 * t))) if .5 < t < .86 else {}, ears(8), swish(2 * t, .5)), 96)
            base = f(-.40, 6, fl=(.06, 0, 0), fr=(.12, 0, 0)); lap = self.reach(base, 24, gap=-.4)
            self.put("drink", 3.6, lambda t: add(base, lap, n(1.2 * S(8 * t)), jaw(5 + 5 * S(8 * t)), ears(10 * S(2 * t)), swish(2 * t, .4)), 60)
            self.put("rest", 8.0, lambda t: add(ln, breathe(4 * t), lk(t), ears(flick(t, .4), flick(t, .8)), tz, {"tail_4": [0, 12 * S(4 * t), 0]}), 80)
            chin = self.reach(ln, 6, gap=.2)
            self.put("sleep", 6.0, lambda t: add(ln, chin, breathe(2 * t), ears(16), tz), 24)
            self.gait("stalk")
    return Cat(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(155, 115, 72), (178, 134, 84), (197, 150, 95), (211, 165, 107), (222, 179, 120), (231, 193, 139), (240, 210, 162)],
            ("forest", 0): [(162, 124, 80), (185, 144, 94), (203, 160, 105), (217, 175, 119), (227, 188, 133), (236, 203, 151), (243, 218, 173)],
            ("desert", 1): [(166, 140, 106), (188, 162, 126), (206, 181, 145), (219, 197, 163), (229, 210, 180), (237, 221, 195), (244, 232, 210)],
            ("desert", 0): [(172, 148, 114), (194, 170, 134), (212, 189, 154), (224, 204, 172), (233, 216, 188), (240, 226, 202), (246, 236, 217)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (198, 128, 44))); WHITE = dict(forest=(243, 231, 208), desert=(248, 241, 226))
    TONE = [(0, 6), (.16, 5.6), (.30, 4.4), (.50, 3.4), (.75, 2.9), (.92, 2.2), (1, 1.9)]

    def sexed(self, c):
        k = c.key
        if k[:3] == "vb_": return k[3:5] == "m_" and not self.male
        return super().sexed(c)

    def spot(self, u, v, k, s, r, jit=.3):
        """solid round spots on a jittered grid; every second row is shifted"""
        b = math.floor(v / s)
        for dv in (-1, 0, 1):
            q = b + dv; o = .5 * (q % 2); a = math.floor(u / s - o)
            for du in (-1, 0, 1):
                p = a + du; cu, cv = (p + o + .5 + (rnd(p, q, k, 1) - .5) * 2 * jit) * s, (q + .5 + (rnd(p, q, k, 2) - .5) * 2 * jit) * s
                if math.hypot(u - cu, v - cv) < r * (.85 + .3 * rnd(p, q, k, 3)): return True
        return False

    def dark(self, y):
        """colour of the spots: black in the savanna; in the Sahara dark on the spine, pale brown on the legs"""
        return (36, 27, 23) if self.v == "forest" else mix((172, 134, 98), (78, 56, 44), max(0, min(1, (y - 10) / 20)))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; W = self.WHITE[self.v]
        T = lambda t, amp=.3: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "mane": return None if j == 0 and face in ("east", "west") and rnd(i, 3) < .4 else mix(T(2.4), (120, 96, 70), .35) if i % 2 else T(3)
        if r == "tail":
            k = int(bone[-1]); d = (k - 1) * 7.8 + (-q[2])                                                                                     # pixels from the root
            d = (k - 1) * 7.8 + abs(q[2]); low = nr[1] < -.5
            if d > 29.0: return W
            if d > 17.5: return self.dark(26) if (d - 17.5) % 4 < 1.9 else mix(W, T(4), .4)                                                       # four rings, white tip
            if not low and self.spot(d, y * 0 + (q[0] if abs(nr[1]) > .5 else q[1]) + 9, side + 3, 3.6, 1.15): return self.dark(28)
            return mix(W, T(4), .3) if low else T(3.2)
        if r == "paw": return mul(self.ramp[2], .5) if face == "bottom" else mul(T(4), .72) if face == "front" and rh - 1 == j and i % 2 else T(4.4)
        leg = r == "leg"; inner = leg and nr[0] * side < -.5
        if leg: v = .55 if y > 12 else .5; vv = interp([(0, 4.6), (10, 4.0), (24, 3.3)], y)
        else: v = max(0, min(1, self.spine(bone if bone != "chest" else "body", y, z)[1])); vv = interp(self.TONE, v)
        if c.key == "brisket": return mix(W, T(3.6), .6)
        if inner or not leg and v < .17: return mix(W, T(5), .3)
        flat = abs(nr[1]) > .72; u_, w_ = (z, y) if abs(nr[0]) >= abs(nr[2]) or flat else (x * side + 50, y)
        if flat: w_ = y + (4.4 - x * side)                                                                                                     # the pattern runs on over the back
        S_ = (4.1, 1.02) if not leg else (3.6, .86) if y > 11 else (3.2, .66)
        if (not leg or y > 3) and self.spot(u_, w_, side, *S_): return mix(self.dark(y), self.ramp[2], .0 if v > .3 else .25)
        if r == "neck" and v > .86: vv -= .5
        return T(vv)
