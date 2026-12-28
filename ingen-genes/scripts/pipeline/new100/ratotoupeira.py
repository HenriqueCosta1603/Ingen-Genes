"""InGen Genes, living animal under the savanna - mole-rats that live like ants. Few sharp blocks. Head in ratotoupeira_head.py.
Body measured on the outlines phylopic.org 7a7d8226 (S. Traver) and c0fc2e77 (Heterocephalus glaber) and 5fcd5060 (J. Thorley, Fukomys), all CC0, only to take measurements.
Two real kinds, both with one queen and a colony of workers: forest = naked mole-rat (Heterocephalus glaber, dry grassland of East Africa), desert slot = Damaraland mole-rat (Fukomys damarensis, sands of the Kalahari).
Identity: a sausage of loose pink skin in folds, four ivory teeth outside the lips, hardly any eyes, no ears, thin legs, a bare tail. The other kind: plump, brown fur, a white patch on the crown, a short tail.
Fact (Wikipedia, ADW): naked: 8-10 cm, 30-35 g, the queen up to 80 g and longer; colony of 75-80; runs backwards as fast as forwards; digs with its teeth in a chain, the last one kicks the earth out of the hole; tubers; no drinking;
18 minutes without oxygen; no pain from acid and hot pepper; lives over 37 years. Damaraland: 14-20 cm, tail 2-3 cm, 100-280 g, a dozen in a colony, fawn to nearly black, always a white patch on the head. Guess: exact shades. Drawn twice life size."""
from kit67 import *
from skin import *
import ratotoupeira_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "naked_mole_rat", 4.6, .125, .15, True, "brachiosaurus"
SHUT = (0, .1, 0); SHUTX = .3; DEADNECK = 0; CUTOUT = ("whisk",); DIPS = ("hide", "burrow", "lurk")
FY = [4.4]
SHOW = ("walk", "dig", "scuff", "eat"); LENS, LIFT = 42, .8; CAMS = {}
LABEL = dict(forest="pelado", desert="de Damaraland", walk="anda", dig="cava com os dentes", scuff="passa a terra para trás", toss="joga a terra para fora", eat="rói o tubérculo", shove="a rainha empurra", hide="entra na terra", lurk="espia do buraco", call="pia")
INFO = dict(guide="forest", egg=(0xE8B4A4, 0xB87468), drops=[], pt="Rato-toupeira-pelado", en="Naked Mole-rat")
WALK, ROTARY = (0, .25, .5, .75), (0, .10, .5, .58)
CYCLE = dict(walk=(.36, 1.05, .62, .22, .02, 1.2, 3.0, 22, WALK), run=(.24, 1.7, .46, .30, .05, 3.0, 2.0, 28, WALK), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-10.2, 6.5, 2.0, 2.6, 2.1), h0=(-8.0, 6.8, 3.5, 3.9, 3.4), h1=(-3.8, 7.0, 4.3, 4.3, 4.3), b1=(2.4, 6.8, 4.0, 4.1, 4.2), b2=(7.8, 6.5, 3.5, 3.6, 3.7), b3=(11.2, 6.4, 3.2, 3.3, 3.4))
NK = dict(n0=(10.2, 6.4, 3.2, 3.3, 3.4), n1=(12.4, 6.4, 3.0, 3.1, 3.2), n2=(14.2, 6.4, 3.0, 3.0, 3.1))
PIV = dict(body=(0, 4.6), neck_1=(10.2, 6.4), neck_2=(12.4, 6.4), head=(14.6, 6.4), tail_1=(-9.6, 6.3))
TL = (3.2, 3.2, 3.0, 2.8)                                                                                                # lengths of the tail bones
FOLDS = (-6.6, -3.0, .6, 4.0, 6.8, 9.2)                                                                                  # where the skin hangs in folds


def build(hip=HIP):
    m = D.Model(SP, .7, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.66, hs=.60, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso", wt=.50, wb=.72), *seg("body", "breast", "b2", "b3", "torso", wb=.76, o=(.5, 0)), *folds(seg)])
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", hs=.7))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", hs=.62, wt=.52, wb=.74))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 6)
    for n in range(4):
        L, w = TL[n], (2, 2, 1, 1)[n]; at = [box(f"tl{n}", (w, w, round(L) + 1), (0, 0, -L / 2 + .2), (0, 0, 0), "tail", (.0, -.2, .15, -.02)[n])]
        if n == 0: bone("tail_1", "body", at, (-10, 0, 0))
        else: m.add(f"tail_{n + 1}", f"tail_{n}", (0, 0, -TL[n - 1]), ((-4, -4, 6)[n - 1], 0, 0), at)
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def folds(seg):
    """a roll of loose skin that stands a little out of the trunk, half a block thick"""
    def at(z):
        ks = [ST[k] for k in ("t1", "h0", "h1", "b1", "b2", "b3")]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= z <= b[0]: t = (z - a[0]) / (b[0] - a[0]); return [a[q] + (b[q] - a[q]) * t for q in range(5)]
    out = []
    for n, z in enumerate(FOLDS):
        _, y, up, dn, w = at(z); y -= PIV["body"][1]; tilt = (-1) ** n * 5 + 6
        for s, k in (("l", 1), ("r", -1)): out.append(box(f"fold{n}{s}", (1, max(3, round(dn + up * .3)), 1), (k * (w - .34), y - dn * .22, z), (tilt, 0, k * -4), "torso", -.12))
    return out


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 2.5, FY[0], 8.8), (20, 0, 0), [box(f"{p}_sh", (2, 3, 3), (k * .6, .4, -.2), (-6, 0, k * 8), "leg", .1), box(f"{p}_arm", (2, 3, 2), (k * .6, -1.1, .1), (-8, 0, k * 4), "leg", -.1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -2.2, 0), (-28, 0, 0), [box(f"{p}_for", (2, 3, 2), (k * .2, -.8, .1), (0, 0, 0), "leg", .0)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -1.9, 0), (8, 0, 0), [box(f"{p}_paw", (2, 1, 2), (k * .2, -.3, .5), (0, 0, 0), "paw", .1), *fine([box(f"{p}_c{n}", (1, 1, 2), (k * .4 + n * 1.5, -.9, 3.6), (8, 8 * n, 0), "claw", -.1) for n in (-1, 0, 1)], 2)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 2.5, hip, -5.0), (-30, 0, 0), [box(f"{p}_th", (3, 4, 4), (k * .8, -.2, .3), (6, 0, k * 6), "leg"), box(f"{p}_kn", (2, 2, 3), (k * .5, -1.8, .4), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -2.3, 0), (62, 0, 0), [box(f"{p}_gas", (2, 3, 2), (k * .3, -1.0, 0), (4, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -2.3, 0), (-30, 0, 0), [box(f"{p}_can", (2, 2, 2), (k * .2, -.4, 0), (0, 0, 0), "paw", .05)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -.9, 0), (-2, 0, 0), [box(f"{p}_paw", (2, 1, 4), (k * .3, -.2, 1.0), (0, k * 6, 0), "paw", .1), *fine([box(f"{p}_c{n}", (1, 1, 2), (k * .8 + n * 1.5, -.6, 6.6), (8, 8 * n, 0), "claw", -.1) for n in (-1, 0, 1)], 2)])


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

    class MoleRat(H.Maker):
        FLOOR = .02

        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            self.H = self.legs["bl"].hy

        def shoulder(self, pitch, leg): return (0, 0) if leg.name[0] == "b" else super().shoulder(pitch, leg)
        def gait(self, name): return vault(self, name)

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(*[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names], tail(0))
            extra = {"walk": lambda t: tail(2, 1, 2 * S(2 * t), 2 * S(2 * t), 6 * S(t)), "run": lambda t: tail(8 + 4 * S(t), 2, 2, 2, 4 * S(t))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """gapes and shears with all four teeth"""
            f, n = self.stand, self.neck; T = .6
            k = [(0, f()), (.12, add(f(-.06), n(-14, -4), jaw(20))), (.22, add(f(-.04, 2, fl=(.3, .1, 0), fr=(.2, 0, 0)), n(8, -4), jaw(42))), (.30, add(f(-.06, 3, fl=(.3, 0, 0), fr=(.2, 0, 0)), n(12, 0), jaw(0))), (.42, add(f(-.04, 2, fl=(.2, 0, 0)), n(4, 0, 10, 6), jaw(4))), (.6, f())]
            self.put("attack", T, keyed(k), 24, False); self.hit = .30

        def calm(self):
            f, n = self.stand, self.neck
            breathe = lambda t, k=1: {"body": [.5 * k * S(t), 0, 0]}
            sway = lambda t, k=1: tail(1 * k * S(2 * t), 1 * k * S(2 * t), 1 * k * S(2 * t), 1 * k * S(2 * t), 6 * k * S(t))
            sn = keyed([(0, n(8, 4)), (.14, n(12, 6, 16, 14)), (.28, n(8, 4, -14, -12)), (.38, n(-8, -8)), (.48, n(-12, -10, 14, 12)), (.62, n(-12, -10, -14, -12)), (.74, n(8, 4, -8, -6)), (.88, n(12, 6, 10, 8)), (1, n(8, 4))])
            self.put("idle", 6.0, lambda t: add(f(-.012), breathe(6 * t), sn(t), n(1.4 * S(26 * t)), sway(t)), 110)
            lk = keyed([(0, n(-20, -12)), (.12, n(-20, -12, 20, 16)), (.38, n(-22, -14, 20, 16)), (.50, n(-20, -12, -20, -16)), (.80, n(-22, -14, -20, -16)), (1, n(-20, -12))])
            self.put("alert", 4.0, lambda t: add(f(0, -7), lk(t), breathe(6 * t), sway(t, .4)), 70)
            self.put("display", 1.6, lambda t: add(f(.02, -6), n(-12, -8, 5 * S(t)), jaw(30 + 8 * S(5 * t)), sway(t)), 50)                         # soldier: shows its teeth
            sq = lambda t: max(0, S(3 * t)) ** 2 * (t < .9)
            self.put("call", 1.0, lambda t: add(f(0, -3 * sq(t)), n(-12 * sq(t), -6 * sq(t)), jaw(18 * sq(t)), sway(t, .5)), 40, False)
            b0 = f(-.12, 7, fl=(.30, 0, 0), fr=(.22, 0, 0)); dn = self.reach(b0, 8, gap=.2)

            def dig(t):
                """the teeth bite into the wall of earth, the hands hand it on"""
                s = 14 * t; q = lambda o: (.30 + .20 * S(s / 2 + o), .10 * max(0, S(s / 2 + o + .25)), 24 * S(s / 2 + o)); return add(f(-.12, 7, fl=q(0), fr=q(.5)), dn, n(4 * S(s), 0, 5 * S(2 * t), 5 * S(2 * t)), jaw(16 + 14 * S(s + .2)), sway(t))
            self.put("dig", 4.0, dig, 200)

            def scuff(t):
                """stands on its hands, both hind feet rake the earth out behind"""
                s = 6 * t; hop = max(0, S(s)); q = (-.10 - .34 * hop, .10 + .34 * hop, -30 * hop); return add(f(-.06 + .02 * hop, 5 + 5 * hop, bl=q, br=q), n(-6, -4, 3 * S(2 * t)), tail(26 + 14 * hop, 6, 4, 4, 6 * S(2 * t)))
            self.put("scuff", 3.0, scuff, 150)

            def toss(t):
                """the last of the chain, its rump in the mouth of the hole: throws the earth up and out"""
                s = 6 * t; hop = max(0, S(s)); q = (-.16 - .40 * hop, .06 + .52 * hop, -50 * hop); return add(f(-.10, 8 + 12 * hop, bl=q, br=q), n(-10, -8, 3 * S(2 * t)), tail(40 + 18 * hop, 8, 6, 6, 8 * S(2 * t)))
            self.put("toss", 3.0, toss, 150)
            # queen against a lazy worker: nose to nose, she pushes it backwards
            def shove(t):
                k = .5 + .5 * S(3 * t - .25); return add(f(-.06, 2, fl=(.10 - .22 * k, 0, 0), fr=(.10 - .22 * k, 0, 0), bl=(-.05 - .22 * k, 0, 0), br=(-.05 - .22 * k, 0, 0)), {"body@pos": [0, 0, -1.6 * k]}, n(-4 - 6 * k, 4, 5 * S(3 * t)), jaw(8 * k), sway(t))
            self.put("shove", 2.0, shove, 80)
            e0 = f(-.12, 6, fl=(.36, .10, 10), fr=(.36, .10, 10)); ed = self.reach(e0, 14, gap=1.2)
            self.put("eat", 4.0, lambda t: add(e0, ed, n(2 * S(16 * t), 0, 6 * S(2 * t), 6 * S(2 * t)), jaw(10 + 9 * S(16 * t)), sway(t)), 200)
            ln = add(f(-.46), {"body": [0, 0, 0]}); tz = tail(-2, 0, 0, 0, 26)
            lz = keyed([(0, n(2, -6)), (.2, n(2, -6, 14, 10)), (.45, n(2, -6, 14, 10)), (.6, n(3, -5, -10, -8)), (.85, n(3, -5, -10, -8)), (1, n(2, -6))])
            self.put("rest", 8.0, lambda t: add(ln, breathe(6 * t), lz(t), tz), 90)
            self.put("sleep", 6.0, lambda t: add(ln, breathe(2 * t, 1.6), n(4, -4, 22, 18), tz), 24)

            def hide(t):
                """head first into the ground"""
                s = 7 * t; q = lambda o: (.30 + .28 * S(s + o), .18 * max(0, S(s + o + .25)), 26 * S(s + o)); k = ez(t, .22, .97)
                return add(f(-.10, 6, fl=q(0), fr=q(.5)), n(26, 14), jaw(14 + 10 * S(2 * s)), H.root(-25 * k), {"root": [50 * ez(t, .10, .4) - 40 * ez(t, .7, 1), 0, 0], "body": [0, 4 * S(s), 3 * S(s)]}, tail(-4, 0, 0, 0, 14 * S(4 * t)))
            self.put("hide", 1.2, hide, 40)
            self.put("burrow", 2.0, lambda t: add(f(), H.root(-26)), 4)
            self.put("lurk", 3.0, lambda t: add(f(0, 0, fl=(.3, .3, 20), fr=(.3, .3, 20)), {"root": [-30, 0, 0]}, n(84, 40, 18 * S(t), 16 * S(t)), tail(-34), H.root(-12.0 + 1.0 * S(2 * t))), 70)
    return MoleRat(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {**{("forest", s): [(150, 88, 82), (178, 110, 100), (202, 134, 122), (220, 156, 142), (232, 174, 158), (240, 190, 174), (246, 206, 190)] for s in (0, 1)},
            **{("desert", s): [(50, 38, 32), (68, 51, 41), (88, 66, 52), (110, 83, 64), (132, 102, 80), (154, 122, 98), (176, 144, 118)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (12, 8, 8)))
    HAND = dict(forest=(236, 180, 166), desert=(192, 150, 134))

    def fur(self, t, c, face, i, j, amp=1.0): return self.tone(t, c, face, i, j, i, j, len(c.key), amp)

    def bare(self, bone, c, face, i, j, z, v=.5):
        """skin: greyish rose above, pale below, blood shining through here and there"""
        base = self.tone(interp([(0, 4.7), (.35, 4.3), (.7, 3.5), (1, 3.0)], v), c, face, i, j, i, j, len(c.key), .22); h = rnd(int(z * .34), int(v * 2.4), 17)
        return mix(base, (226, 128, 124), .12) if h > .74 else mix(base, (178, 142, 144), .10) if h < .22 and v > .5 else base

    def skin_(self, t, bone, c, face, i, j, z): return self.fur(t, c, face, i, j, .8) if self.v == "desert" else self.bare(bone, c, face, i, j, z)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; fur = self.v == "desert"
        if r == "claw": return (236, 220, 204)
        if r == "tail": return mul(self.HAND[self.v], (.86 if int(abs(q[2])) % 2 else 1.0)) if not fur else self.fur(2.6, c, face, i, j)
        if r == "paw": return mul(self.HAND[self.v], .86 if face == "bottom" else .94 + .1 * rnd(i, j))
        if r == "leg": return self.fur(3.2, c, face, i, j) if fur else mul(self.bare(bone, c, face, i, j, z), .90 if j % 3 == 1 and rnd(j, len(c.key)) < .7 else 1)
        v = self.spine(bone, y, z)[1]
        if fur: return self.fur(interp([(0, 4.6), (.3, 3.9), (.6, 2.9), (1, 2.3)], v), c, face, i, j)
        base = self.bare(bone, c, face, i, j, z, v)
        if c.key.startswith("fold"): return mul(base, 1.05)
        # wrinkles run round the body, wavy, broken, with light on the roll beside them
        wave = z + .7 * math.sin(v * 4); k = wave % 2.6
        if bone[:4] == "neck": k = (wave * 1.4) % 2.6
        if face in ("top", "bottom", "east", "west"):
            if k < .9 and not (.0 < v - .3 * rnd(int(wave / 2.6), 5) < .12): return mul(base, .84)
            if k < 1.7: return mul(base, 1.04)
        return base
