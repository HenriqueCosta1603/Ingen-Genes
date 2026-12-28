"""InGen Genes, living animal of the savanna - African elephants. Few sharp blocks. Head, ears and trunk in elefante_head.py.
Body measured on the outlines phylopic.org 62398ac0 (S. Traver, public domain) and 910d853a (Chuanixn Yu, public domain), only to take measurements; 16 model pixels = 1 m in the bull.
Two real kinds: desert = African bush elephant (Loxodonta africana; bulls 3.2 m at the shoulder and 6 t, cows 2.6 m and 3 t), forest = African forest elephant (Loxodonta cyclotis; smaller, round ears, straight tusks, darker).
Identity: high shoulder, dip in the middle of the back, high hips and a sloping rump; column legs; ears as large as the head; four nails in front and three behind (five and four in the forest elephant).
Fact: never leaves the ground with all feet, not even at 25 km/h (Hutchinson et al. 2003); sleeps mostly standing (Gravett et al. 2017); throws dust over itself; spreads its ears and shakes its head before a charge.
Guess: exact shades, how much red dust lies on it."""
from kit67 import *
from skin import *
import elefante_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "elephant", 37.0, .8125, 1.6, True, "brachiosaurus"            # drawn in the size of the cow: 51 px = 2.6 m
SHUT = (0, 0, 0); SHUTX = .55; DEADNECK = 0; CUTOUT = ("ear", "hair"); DIPS = ("drink",)
FY = [34.0]
SHOW = ("walk", "eat", "dustbath", "display"); LENS, LIFT = 44, .95
LABEL = dict(forest="da floresta", desert="da savana", eat="come com a tromba", dustbath="banho de poeira", display="abre as orelhas e ameaça", call="barrito", run="investe")
INFO = dict(guide="desert", egg=(0x7C7771, 0xB87C50), drops=[("minecraft:leather", 2, 5), ("minecraft:bone", 1, 3)], pt="Elefante-africano", en="African Elephant")
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.40, .56, .70, .10, .006, .8, 1.6, 12, WALK), run=(.80, .70, .54, .14, .010, 1.4, 1.4, 16, WALK), t=1.0, w=6, fight="charge")
# z, y, up, down, half width
ST = dict(t1=(-13.0, 36, 5.0, 9.0, 7.0), h0=(-8, 36, 10.0, 13.0, 9.6), h1=(0, 35, 14.4, 15.0, 10.6), b1=(10, 34, 14.0, 15.8, 11.6), b2=(20, 34, 14.2, 15.0, 11.4), b3=(30, 35, 15.8, 14.6, 10.2), b4=(38, 36.5, 13.0, 12.0, 8.0))
NK = dict(n0=(33, 37, 13.5, 12.0, 8.4), n1=(43, 40, 10.0, 11.0, 7.0))
PIV = dict(body=(0, 37.0), neck_1=(35, 38), head=(41.5, 41.5), tail_1=(-11.6, 42.5))


def build(hip=HIP):
    m = D.Model(SP, 2.7, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.62, hs=.62, diag=3, tuck=True, o=(1, 1)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8, hs=.8, up=-1.6), *seg("body", "hip", "h0", "h1", "torso", diag=1, wb=.8, hs=.8, up=-2.4), box("perine", (12, 16, 8), (0, -10, -7.0), (8, 0, 0), "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", o=(1, 0), diag=1, wb=.74, hs=.85, up=-1.2), box("brisket", (12, 13, 6), (0, -7.6, 36.4), (-24, 0, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck", "n0", "n1", "neck", o=(.4, 0), diag=1, wb=.72, hs=.95))
    A, B = PIV["neck_1"], PIV["head"]; KH.add(m, "neck_1", (0, B[1] - A[1], B[0] - A[0]), 4)
    # tail: thin, wire hair at the end
    bone("tail_1", "body", [box("tl1", (3, 9, 3), (0, -4.0, 0), (0, 0, 0), "tail")], (12, 0, 0))
    m.add("tail_2", "tail_1", (0, -8, 0), (-8, 0, 0), [box("tl2", (2, 9, 2), (0, -4.0, 0), (0, 0, 0), "tail")])
    m.add("tail_3", "tail_2", (0, -8, 0), (-2, 0, 0), [box("tl3", (1, 4, 1), (0, -1.6, 0), (0, 0, 0), "tail", .15), box("tuft", (1, 7, 3), (0, -5.4, 0), (0, 0, 0), "hair"), box("tuft2", (3, 6, 1), (0, -5.0, 0), (0, 0, 0), "hair")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def nails(p, F, B, z0, hw, n):
    out = []
    for tag, n in (("vb_", n), ("vf_", n + 1)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 2 * hw / n; out.append(box(f"{tag}{p}_nail{i}", (1 if n > 4 or i in (0, n - 1) and n > 3 else 2, 2, 1), (x, -B, z0 + F), (0, 0, 0), "nail", .06))
    return out


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.2, FY[0], 31), (8, 0, 0), [box(f"{p}_sh", (6, 16, 12), (k * .3, -1, -.5), (0, 0, 0), "leg"), box(f"{p}_up", (8, 13, 10), (0, -8.0, -.2), (0, 0, 0), "leg", -.05)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -13.0, 0), (-12, 0, 0), [box(f"{p}_elbow", (7, 7, 9), (0, -.6, -.4), (0, 0, 0), "leg", .12), box(f"{p}_fore", (7, 12, 7), (0, -7.4, 0), (0, 0, 0), "leg", .1), box(f"{p}_wrist", (7, 5, 8), (0, -12.4, .2), (0, 0, 0), "leg", .2)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -14.0, 0), (4, 0, 0), [box(f"{p}_ank", (7, 5, 7), (0, -1.6, .3), (0, 0, 0), "foot", .15), box(f"{p}_pad", (8, 4, 9), (0, -4.6, .8), (0, 0, 0), "foot", .1), box(f"{p}_pad2", (10, 3, 6), (0, -5.0, .6), (0, 0, 0), "foot", -.1), *nails(p, 4.5, 5.4, .8, 4.0, 4)])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.8, hip, -1.0), (-8, 0, 0), [box(f"{p}_th", (7, 20, 13), (k * .8, -4.0, .2), (0, 0, 0), "leg"), box(f"{p}_kn", (7, 12, 11), (k * .2, -13.4, .4), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -18.0, .4), (18, 0, 0), [box(f"{p}_cap", (7, 7, 8), (0, -.6, .4), (0, 0, 0), "leg", .15), box(f"{p}_shank", (6, 12, 7), (0, -6.8, -.2), (0, 0, 0), "leg", .15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.0, 0), (-10, 0, 0), [box(f"{p}_ank", (7, 5, 7), (0, -1.4, -.3), (0, 0, 0), "foot", .1), box(f"{p}_pad", (7, 4, 9), (0, -4.4, .6), (0, 0, 0), "foot", .1), box(f"{p}_pad2", (8, 3, 6), (0, -4.8, .2), (0, 0, 0), "foot", .1), *nails(p, 4.5, 5.2, .6, 3.5, 3)])


def fit():
    h = HIP; FY[0] = 34.0; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)
    tr = lambda *a, y=0, z=0: {f"trunk_{i + 1}": [v, y / 6 * (1 + .25 * i), z / 6] for i, v in enumerate(a)}          # + = the trunk goes back and under, - = forward and up

    def ears(a, b=None, f=0):
        """a = spread of the left ear, b = of the right one, f = the outer half"""
        b = a if b is None else b; return {"l_ear": [0, a, 0], "r_ear": [0, -b, 0], "l_ear2": [0, -a * .25 + f, 0], "r_ear2": [0, b * .25 - f, 0]}

    def sway(t, k=1, lag=.09): return {f"trunk_{i + 1}": [k * .8 * S(2 * t - lag * i), 0, k * 2.2 * S(t - lag * i)] for i in range(6)}
    fan = lambda t, n, a=16: ears(a * up(S(n * t)) ** 1.5, None, 8 * S(n * t - .15))                                       # slow fanning: cools the blood

    class Elephant(H.Maker):
        def put(self, name, length, pose, n=16, loop=True):
            zero = add(tr(0, 0, 0, 0, 0, 0), ears(0))
            extra = {"walk": lambda t: add(sway(t, 1.6), fan(t, 1, 10)), "run": lambda t: add(ears(50 + 4 * S(2 * t)), tr(4, 14, 26, 30, 24, 20), sway(2 * t, .6))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def attack(self):
            """lowers the head and drives the tusks up, ears out, trunk rolled under"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.1; roll = tr(6, 18, 30, 34, 28, 22)
            k = [(0, f()), (.20, add(f(-.03, 2, fl=(-.04, 0, 0)), n(4, 10), roll, ears(48), tl(-10))), (.36, add(f(-.04, 1, fl=(.10, 0, 0), fr=(-.03, 0, 0)), n(6, 12), roll, ears(52), tl(-20))),
                 (.50, add(f(-.01, -4, fl=(.10, 0, 0), fr=(-.03, 0, 0)), n(-8, -16, 0, 4, 6), roll, ears(44), jaw(10), tl(-24))), (.72, add(f(-.01, -1), n(-2, 0), tr(2, 8, 12, 12, 10, 8), ears(30))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .40 * T

        def calm(self):
            f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            breathe = lambda t: {"body": [.25 * S(t), 0, .3 * S(t)]}
            swish = lambda t, k=1: {f"tail_{i}": [0, 0, k * 14 * S(t - .1 * i)] for i in (1, 2, 3)}
            shift = lambda t: .5 - .5 * math.cos(2 * math.pi * min(1, max(0, (t - .45) / .5)))
            lk = keyed([(0, n()), (.10, n()), (.22, n(0, 0, 8, 10)), (.38, n(0, 0, 8, 10)), (.52, n(0, 2, -8, -10)), (.70, n(0, 2, -8, -10)), (.84, n()), (1, n())])
            # idle: shifts its weight, fans the ears, the trunk swings, its tip feels about
            self.put("idle", 9.0, lambda t: add(f(-.006 - .003 * S(2 * t), bl=(.03 * shift(t), 0, 10 * shift(t))), breathe(3 * t), lk(t), fan(t, 4), sway(3 * t, 1.4), {"trunk_6": [10 * S(5 * t), 0, 0]}, swish(5 * t)), 108)
            # alert: head up, ears out, the tip of the trunk held up into the wind like a periscope
            per = tr(-22, -34, -36, -30, -6, 40)
            self.put("alert", 5.0, lambda t: add(f(0, -1), n(-4, -4, 5 * S(t), 6 * S(t)), ears(44 + 2 * S(2 * t)), per, {"trunk_5": [0, 16 * S(2 * t), 0], "trunk_6": [8 * S(6 * t), 20 * S(2 * t - .1), 0]}, tl(-14)), 60)

            def step(t, a, b=.16, h=.10, r=10):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # threat: ears wide open, head high, then shakes it so that the ears clap against the neck
            shake = lambda t: math.exp(-((t - .62) / .13) ** 2)
            self.put("display", 4.0, lambda t: add(f(-.005, -1.5, fr=step(t, .10)), n(-5, -6 + 5 * shake(t), 0, 22 * shake(t) * S(9 * t), 12 * shake(t) * S(9 * t + .1)), ears(54 - 20 * shake(t) * (.5 + .5 * S(9 * t)), 54 - 20 * shake(t) * (.5 - .5 * S(9 * t))),
                     tr(4, 8, 10, 6, 0, -10), {f"trunk_{i + 1}": [0, 0, 9 * shake(t) * S(9 * t - .1 * i)] for i in range(6)}, tl(-22)), 96)
            # trumpet: trunk thrown up in an S, mouth open
            blow = tr(-34, -34, -22, 12, 34, 26)
            ck = keyed([(0, f()), (.18, add(f(-.02, 1), n(4, 6), tr(6, 10, 10, 8, 6, 0), ears(20))), (.36, add(f(0, -3), n(-10, -14), blow, jaw(20), ears(52))), (.72, add(f(0, -3), n(-10, -12), blow, jaw(17), ears(52))), (1, f())])
            self.put("call", 2.6, lambda t: add(ck(t), {"trunk_6": [0, 0, 6 * S(14 * t) if .36 < t < .72 else 0], "head": [1.2 * S(14 * t) if .36 < t < .72 else 0, 0, 0]}), 52, False)
            # grazing: wraps the trunk round a tuft, tears it off with a swing, curls it into the mouth, chews
            down, grab, mouth = tr(-4, 0, 2, 4, 10, 24), tr(-8, -4, 2, 6, 22, 46), tr(34, 34, 46, 50, 46, 30)
            gz = keyed([(0, add(down, n(4, 4))), (.10, add(grab, n(7, 5))), (.17, add(grab, n(7, 5), tr(-14, -4, 0, 0, 0, 0))), (.23, add(grab, n(7, 5), tr(4, 2, 0, 0, 0, 0))), (.40, add(mouth, n(-2, -6), jaw(16))), (.50, add(mouth, n(-2, -6), jaw(12))), (.56, add(mouth, n(-2, -4), jaw(2))), (.74, add(tr(2, 4, 6, 6, 6, 10), n(1, 0))), (.92, add(down, n(4, 4))), (1, add(down, n(4, 4)))])
            self.put("eat", 5.6, lambda t: add(f(-.004, .5), gz(t), jaw(4 + 4 * S(9 * t) if .58 < t < .95 else 0), fan(t, 2), swish(3 * t)), 100)
            # drinking: sucks the trunk full, blows it into the mouth with the head up
            sip = tr(-2, -2, 0, 2, 6, 10)
            dk = keyed([(0, add(sip, n(6, 6))), (.34, add(sip, n(6, 6))), (.52, add(mouth, n(-6, -14), jaw(18))), (.76, add(mouth, n(-6, -14), jaw(18))), (.94, add(sip, n(6, 6))), (1, add(sip, n(6, 6)))])
            self.put("drink", 5.0, lambda t: add(f(-.006, 1), dk(t), {"trunk_5": [1.5 * S(16 * t) if t < .34 else 0, 0, 0]}, fan(t, 2)), 80)
            # dust bath: gathers earth in the curl of the trunk, swings it up and throws it over its back; ticks: scoop 24, throw 56 (GeneAnimalEntity)
            pre, throw = tr(10, 14, 16, 16, 30, 40), tr(-40, -58, -60, -52, -30, -10)
            du = keyed([(0, add(grab, n(7, 5))), (.10, add(grab, n(7, 5), tr(-12, -4, 0, 0, 0, 0))), (.20, add(grab, n(7, 5), tr(4, 2, 0, 0, 0, 0))), (.30, add(grab, n(7, 5), tr(-12, -4, 0, 0, 0, 0))), (.42, add(pre, n(3, 4))), (.56, add(throw, n(-10, -14), ears(26))), (.66, add(throw, n(-8, -12), tr(4, 6, 8, 10, 16, 24), ears(10))), (.88, add(tr(0, 2, 4, 6, 10, 20), n(3, 3))), (1, add(grab, n(7, 5)))])
            self.put("dustbath", 5.0, lambda t: add(f(-.006, .5), du(t), swish(3 * t)), 100)
            # asleep on its feet, the trunk limp on the ground
            self.put("sleep", 6.0, lambda t: add(f(-.012), n(7 + .5 * S(t), 7), tr(2, -2, -2, 4, -24, -50), ears(4 + 2 * S(t)), breathe(t)), 24)
    return Elephant(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("desert", 1): [(62, 58, 55), (86, 82, 78), (106, 102, 97), (124, 119, 113), (140, 135, 128), (157, 151, 143), (174, 168, 158)],
            ("desert", 0): [(70, 65, 61), (96, 91, 86), (117, 111, 105), (135, 129, 122), (151, 145, 136), (168, 161, 151), (184, 177, 166)],
            ("forest", 1): [(45, 42, 42), (64, 60, 59), (80, 75, 73), (95, 89, 86), (110, 103, 99), (126, 119, 113), (142, 134, 127)],
            ("forest", 0): [(51, 48, 47), (72, 67, 65), (89, 83, 80), (105, 98, 94), (121, 113, 108), (137, 129, 122), (153, 144, 135)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (112, 74, 40)))
    TONE = [(0, 2.9), (.15, 2.7), (.4, 2.9), (.7, 3.3), (.88, 4.0), (1, 4.4)]

    def sexed(self, c):
        k = c.key
        if k[:3] in ("vb_", "vf_"):
            if (k[:3] == "vb_") != (self.v == "desert"): return True
            return k[3:5] == "m_" and not self.male or k[3:5] == "f_" and self.male
        return super().sexed(c)

    def earth(self, col, k, x, y, z):
        """red earth of the savanna lies on whatever faces up; the forest one only has a trace of brown mud"""
        n = vnoise(x, y, z, 7, 31); k = max(0, min(1, k * (.35 + 1.1 * n)))
        return mix(col, (158, 112, 76) if self.v == "desert" else (92, 72, 54), k * (.55 if self.v == "desert" else .35))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "tusks", "jaw", "l_lid", "r_lid") or "ear" in bone or "trunk" in bone: return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role
        T = lambda t, amp=.28: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, v)
            if KH.crack(self, x, y, z, 5.5): t -= .9
            fold = abs(((z + 1.5 * math.sin(y * .35)) % 6) - 3)
            if (22 < z < 27 or 5 < z < 10) and .15 < v < .6 and fold < .6: t -= .8                               # loose folds behind the elbow and before the thigh
            if r == "neck" and fold < .6: t -= .8
            return self.earth(T(t), max(0, (v - .35) * 1.3), x, y, z)
        if r == "tail": return T(2.8 - (.8 if j % 3 == 0 else 0), .3)
        if r == "hair": return None if rnd(i, len(c.key)) < .5 and j > rh - 3 and face not in ("top",) else mul((34, 30, 28), 1.2 if (i + j) % 3 == 0 else 1)
        if r == "nail": return mul((176, 160, 136), (.84 if j == rh - 1 else 1.05 if j == 0 else 1) * (.82 if i == 0 and rw > 1 else 1))
        if r == "foot":
            if face == "bottom": return mul(self.ramp[2], .8)
            return T(2.6 - (.9 if (y + .7 * math.sin(x + z)) % 3 < .8 else 0), .3)
        if r == "leg":
            out = nr[0] * side > -.5; t = interp([(0, 2.5), (14, 2.8), (26, 3.0), (40, 3.4), (50, 4.0)], y) - (0 if out else .8)
            if y < 24 and (y + .9 * math.sin(z * .8 + x)) % 4 < .9: t -= .95                                   # rings of folds down the column
            elif KH.crack(self, x, y, z, 5.0): t -= .9
            return self.earth(T(t), max(0, (y - 24) / 34), x, y, z)
        return T(2.6)
