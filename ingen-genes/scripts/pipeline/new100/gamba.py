"""InGen Genes, living animal of forest and dry scrub - skunks. Few sharp blocks. Head in gamba_head.py.
Body measured on the outlines phylopic.org 11fa3ad4, 4a78cd1b (Mephitis mephitis) and e8073427, 81c3670c (Conepatus), all M. Michaud, CC0, only to take measurements; 80 model pixels = 1 m in the female (head and body 45 cm, tail 28 cm with its hair).
Two real kinds: forest = striped skunk (Mephitis mephitis: white cap that parts into two broad stripes, thin white line on the face, tail black mixed with white), desert = striped hog-nosed skunk, the jaritataca of the Brazilian caatinga (Conepatus semistriatus: two narrow stripes, long bare nose, tail white after a black root).
Identity: small head carried low, back rising to the rump, short legs with long front claws, and a tail like a bottle brush.
Fact (Wikipedia, both species): 52-77 cm in all, 1.8-4.5 kg, males a tenth larger; two glands beside the anus, each with 15 ml of musk, sprayed several metres, that burns the eyes for a while; insects, larvae, worms, mice, eggs, fruit; mostly at night;
before it sprays it stamps with the fore feet and raises the tail, then it turns its rear to the enemy. Guess: exact shades."""
from kit67 import *
from skin import *
import gamba_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "skunk", 8.0, .2, .26, True, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .42; DEADNECK = 0; CUTOUT = ("plume",)
FY = [7.6]
SHOW = ("walk", "display", "spit", "dig"); LENS, LIFT = 40, 1.0; CAMS = {}
LABEL = dict(forest="listrado, da floresta", desert="jaritataca, da caatinga", walk="anda", display="bate os pés: aviso", spit="espirra o fedor", dig="cava atrás de larvas")
INFO = dict(guide="forest", egg=(0x1B1819, 0xECE8E0), drops=[("minecraft:bone", 0, 1), ("minecraft:string", 0, 1)], pt="Gambá", en="Skunk")
WALK, ROTARY = (0, .25, .5, .75), (0, .42, .12, .54)
CYCLE = dict(walk=(.70, .85, .64, .20, .015, 1.4, 4.0, 24, WALK), run=(.42, 1.25, .38, .32, .06, 6.0, 1.0, 34, ROTARY), t=1.0, w=6, fight="bite")
# z, y, up, down, half width
ST = dict(t1=(-4.6, 10.8, 2.8, 3.0, 2.8), h0=(-2.6, 11.2, 4.9, 5.0, 4.5), h1=(1.6, 11.6, 6.7, 6.4, 5.6), b1=(7, 11.4, 6.4, 6.4, 5.7), b2=(12, 10.8, 5.5, 6.0, 5.2), b3=(16.5, 10.2, 4.6, 5.4, 4.6), b4=(19.6, 10.0, 3.8, 4.5, 3.9))
NK = dict(n0=(18, 10.2, 3.8, 4.4, 3.8), n1=(21.6, 10.0, 3.1, 3.6, 3.3), n2=(24.4, 9.8, 2.6, 3.0, 2.9))
PIV = dict(body=(0, 8.0), neck_1=(18, 10.2), neck_2=(21.6, 10.0), head=(24.6, 9.8), tail_1=(-4.2, 11.6))
TL = (5.0, 5.4, 5.4, 5.0)                                                                                                # lengths of the tail bones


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
    core, hair = ((3, 3), (4, 4), (4, 4), (3, 3)), (9, 14, 15, 12)
    for n in range(4):
        L = TL[n]; at = [box(f"tl{n}", (*core[n], round(L) + 1), (0, 0, -L / 2 + .3), (0, 0, 0), "tail", .1 - .02 * n)]
        at += [box(f"pl{n}_{q}", (hair[n] - (q % 2), 1, round(L) + (4 if n == 3 else 2)), (0, 0, -L / 2 - (2 if n == 3 else .8)), (0, 0, 45 * q), "plume", -.3 - .01 * n) for q in range(4)]
        if n == 0: bone("tail_1", "body", at, (-24, 0, 0))
        else: m.add(f"tail_{n + 1}", f"tail_{n}", (0, 0, -TL[n - 1]), ((6, 2, -8)[n - 1], 0, 0), at)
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
    tail = lambda a, b=0, c=0, d=0, y=0: {"tail_1": [a, y, 0], "tail_2": [b, y * .9, 0], "tail_3": [c, y * .8, 0], "tail_4": [d, y * .6, 0]}

    class Skunk(H.Maker):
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
            """a short lunge and a bite"""
            f, n = self.stand, self.neck; T = .7; up = tail(60, 12, 8, 4)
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
            self.put("alert", 4.0, lambda t: add(f(0, -4), lk(t), breathe(5 * t), ears(8), tail(34, 6, -4, -8), sway(t, .5)), 60)
            UP = tail(96, 14, 12, 16)
            # the warning: back arched, tail straight up with every hair on end, and both fore feet drum on the ground
            def warn(t):
                s = max(0, S(4 * t)); return add(f(.02, 6 - 7 * s, fl=(.04, .20 * s, 14 * s), fr=(.04, .20 * s, 14 * s)), n(10 + 6 * s, -16, 6 * S(t)), ears(-24), UP, tail(4 * S(4 * t), 2 * S(4 * t - .1), 2 * S(4 * t - .2), 3 * S(4 * t - .3)))
            self.put("display", 1.6, warn, 70)
            st = keyed([(0, f()), (.18, add(f(0, -8, fl=(.06, .34, 20), fr=(.06, .34, 20)), n(4, -10), UP)), (.28, add(f(-.05, 5), n(12, -14), UP)), (.46, add(f(0, -8, fl=(.06, .34, 20), fr=(.06, .34, 20)), n(4, -10), UP)), (.56, add(f(-.05, 5), n(12, -14), UP)), (1, f())])
            self.put("call", 1.2, st, 50, False)
            # rear to the enemy, tail thrown over the back, looks round and lets go
            bend = lambda k: {"body": [0, 0, 0]}
            def aim(k, s=0): return add(f(-.02 + .03 * k, 13 * k - 2 * s, fl=(.05 * k, 0, 0), fr=(.05 * k, 0, 0)), n(-6 * k, 0, 62 * k, 44 * k, 8 * k), tail(112 * k + 6 * s, 24 * k, 22 * k, 18 * k), ears(-30 * k))
            sq = keyed([(0, aim(0)), (.26, aim(1)), (.38, aim(1, 1)), (.46, aim(1, -.6)), (.54, aim(1, 1)), (.62, aim(1, -.6)), (.82, aim(1)), (1, aim(0))])
            self.put("spit", 1.2, sq, 60)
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
    return Skunk(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {(v, s): [(196, 190, 180), (208, 203, 194), (218, 214, 205), (227, 223, 215), (235, 232, 225), (242, 240, 234), (248, 247, 243)] for v in ("forest", "desert") for s in (0, 1)}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (30, 24, 24)))
    DARKS = dict(forest=[(15, 13, 15), (20, 18, 20), (26, 23, 25), (33, 29, 31), (41, 36, 38), (51, 45, 46), (63, 56, 56)], desert=[(20, 16, 14), (27, 22, 19), (35, 28, 24), (44, 35, 30), (54, 44, 37), (66, 54, 46), (80, 67, 57)])

    def sexed(self, c): return c.key.startswith("hg_") and self.v != "desert" or super().sexed(c)

    def black(self, t, c, face, i, j, amp=1.0):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i // 2, j // 2); t += .8 * amp if r > .84 else -.7 * amp if r < .16 else 0
        return self.DARKS[self.v][max(0, min(6, round(t)))]

    def white(self, c, face, i, j):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j // 2); return self.ramp[max(0, min(6, round(4.4 + 3 * (r - .5))))]

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; ax = abs(x); hog = self.v == "desert"
        if r == "claw": return mix((70, 62, 56), (170, 158, 138), nz) if face in ("east", "west") or i % 2 == 0 else None
        if r in ("plume", "tail"):
            d = sum(TL[:int(bone[-1]) - 1]) + abs(q[2])                                                                    # along the tail
            if r == "tail": return self.white(c, face, i, j) if hog and d > 6 else self.black(2, c, face, i, j)
            if face not in ("top", "bottom"): return None
            k = sum(map(ord, c.key)); a = abs(i - (rw - 1) / 2) / (rw / 2); strand = rnd(k, i, 3); jag = rnd(k, i * 2 > rw, j // 2, 7)
            if a > .98 - .42 * jag: return None
            if bone == "tail_4":
                e = (d - sum(TL[:3])) / 9.0
                if e > .62 + .38 * strand - .35 * a: return None
            if hog: return self.white(c, face, i, j) if d > 5.5 + 2.5 * strand else self.black(2.5, c, face, i, j)
            w = .16 + .34 * a + (.28 if bone == "tail_4" else 0); return self.white(c, face, i, j) if strand < w else self.black(1.8 + 1.6 * a, c, face, i, j)
        if r == "paw": return self.black(1.6, c, face, i, j) if face != "bottom" else (62, 50, 48)
        if r == "leg": return self.black(2.8, c, face, i, j)
        v = self.spine(bone, y, z)[1]; jit = (rnd(int(z * .9), 5) - .5) * .5
        if hog: c0, e, out = interp([(-4, 1.5), (8, 1.6), (18, 1.0), (24, .9)], z), .80, 2.6
        else: c0, e, out = interp([(-5, 2.6), (2, 2.4), (9, 1.6), (14, .5), (16, -1), (26, -1)], z), interp([(-4, .58), (4, .68), (14, .80), (24, .74)], z), 99
        if v > e + jit * .05 and c0 + jit < ax < c0 + jit + out: return self.white(c, face, i, j)
        return self.black(3.0 if v > .25 else 2.0, c, face, i, j)
