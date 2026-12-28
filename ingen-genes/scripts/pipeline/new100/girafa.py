"""InGen Genes, living animal of the savanna - giraffes. Few sharp blocks. Head in girafa_head.py.
Body measured on the outline phylopic.org a0b3548c (S. Traver, public domain) and 7a0981e5 (M. Speight, public domain), only to take measurements; 20 model pixels = 1 m in the cow.
Two real kinds: desert = reticulated giraffe (Giraffa reticulata, dry Somalia and northern Kenya: large liver-coloured polygons, thin white lines), forest = Masai giraffe (Giraffa tippelskirchi, wooded savanna of Kenya and Tanzania: jagged vine-leaf blotches down to the hooves).
Identity: neck of 2 m and more, high withers and a back that falls to the tail, thin legs longer than the trunk is deep, short upright mane, tail with a long black tassel.
Fact (Wikipedia, Giraffe): 4.3 to 5.7 m, bulls 1190 kg, cows 830 kg; walks with both legs of a side almost together, gallops with the hind feet round the fore feet; spreads the fore legs to drink; bulls strike with the neck; cows kick for their calves; tongue 45 cm; sleeps lying with the head on the hip.
Guess: exact shades."""
from kit67 import *
from skin import *
import girafa_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "giraffe", 40.0, .80, 1.0, True, "brachiosaurus"             # drawn in the size of the cow: 88 px = 4.4 m
SHUT = (0, 0, 0); SHUTX = .55; DEADNECK = -30; CUTOUT = ("ear", "hair", "mane"); DIPS = ("drink",)
FY = [36.0]
SHOW = ("walk", "eat", "drink", "spar"); LENS, LIFT = 40, 1.0
LABEL = dict(forest="Masai", desert="reticulada", walk="anda", eat="come folhas com a língua", drink="abre as pernas e bebe", spar="briga de pescoço", run="galopa", sleep="dorme com a cabeça no quadril")
INFO = dict(guide="desert", egg=(0xE6CFA2, 0x8A4420), drops=[("minecraft:leather", 1, 4), ("minecraft:bone", 1, 2)], pt="Girafa", en="Giraffe")
PACE, GALLOP = (0, .14, .5, .64), (0, .52, .12, .64)
CYCLE = dict(walk=(1.45, .64, .64, .10, .008, 1.0, 1.2, 16, PACE), run=(.72, .78, .32, .22, .060, 3.0, .8, 30, GALLOP), t=1.0, w=8, fight="kick")
# z, y, up, down, half width
ST = dict(t1=(-5.4, 37.5, 3.6, 4.4, 3.2), h0=(-2.6, 38, 6.6, 6.6, 5.2), h1=(2.5, 39.5, 8.0, 8.0, 5.9), b1=(8, 40, 8.8, 8.6, 6.5), b2=(13, 42, 10.4, 9.8, 6.7), b3=(18, 43.5, 11.3, 11.0, 6.1), b4=(23, 44.8, 7.6, 7.6, 4.2))
NK = dict(n0=(17.0, 47.0, 7.6, 9.2, 4.7), n1=(22.6, 55.2, 5.2, 5.8, 3.6), n2=(27.2, 63.2, 3.9, 4.1, 2.9), n3=(31.0, 71.0, 3.2, 3.3, 2.4), n4=(34.0, 78.4, 2.7, 2.8, 2.1))
PIV = dict(body=(0, 40.0), neck_1=(17.6, 48), neck_2=(22.6, 55.2), neck_3=(27.2, 63.2), neck_4=(31.0, 71.0), head=(34.4, 79.0), tail_1=(-5.4, 41.0))


def build(hip=HIP):
    m = D.Model(SP, 4.4, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.60, wb=.62, hs=.62, diag=3, tuck=True, o=(.8, .8)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)

    def mane(bone_, key, a, b, k0=0, k1=1):
        """upright brush along the back of the neck"""
        pz, py = PIV[bone_]; A, B = S[a], S[b]; dz, dy = B[0] - A[0], B[1] - A[1]; L = math.hypot(dz, dy); n = (-dy / L, dz / L)                                                    # z, y of the back side
        P = lambda k: (A[0] + dz * k + n[0] * (A[2] + (B[2] - A[2]) * k + .8) - pz, A[1] + dy * k + n[1] * (A[2] + (B[2] - A[2]) * k + .8) - py); p, q = P(k0), P(k1); l = math.hypot(q[0] - p[0], q[1] - p[1])
        return box(key, (1, 3, l + .6), (0, (p[1] + q[1]) / 2, (p[0] + q[0]) / 2), (-math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), 0, 0), "mane")
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1, wb=.8, hs=.8, up=-.8), *seg("body", "hip", "h0", "h1", "torso", diag=1, wb=.8, hs=.8, up=-1.0), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"),
                                                 *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", o=(.8, 0), diag=1, wb=.74, hs=.85), box("brisket", (6, 9, 4), (0, 1.4, 20.6), (8, 0, 0), "torso")])
    for i, (a, b) in enumerate(zip("0123", "1234")):
        n = f"neck_{i + 1}"; bone(n, f"neck_{i}" if i else "body", [*seg(n, f"nk{i}", "n" + a, "n" + b, "neck", o=(.8, .6), diag=3 if i < 3 else 1), mane(n, f"mane{i}", "n" + a, "n" + b, .25 if i == 0 else 0)])
    A, B = PIV["neck_4"], PIV["head"]; KH.add(m, "neck_4", (0, B[1] - A[1], B[0] - A[0]), 32)
    bone("tail_1", "body", [box("tl1", (2, 8, 2), (0, -3.6, 0), (0, 0, 0), "tail", .15)], (10, 0, 0))
    m.add("tail_2", "tail_1", (0, -7.2, 0), (-7, 0, 0), [box("tl2", (1, 8, 1), (0, -3.6, 0), (0, 0, 0), "tail", .3)])
    m.add("tail_3", "tail_2", (0, -7.2, 0), (-2, 0, 0), [box("tuft", (1, 10, 3), (0, -4.6, 0), (0, 0, 0), "hair"), box("tuft2", (3, 9, 1), (0, -4.2, 0), (0, 0, 0), "hair")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def hoof(p):
    return [box(f"{p}_fet", (3, 3, 3), (0, 0, 0), (0, 0, 0), "foot", .05), box(f"{p}_pas", (2, 3, 2), (0, -1.6, .5), (-20, 0, 0), "foot", .3), box(f"{p}_hoof", (3, 2, 4), (0, -2.7, .9), (0, 0, 0), "hoof", .1)]


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 4.0, FY[0], 18.6), (0, 0, 0), [box(f"{p}_sh", (4, 13, 8), (k * .7, 2.4, .2), (6, 0, k * 5), "leg"), box(f"{p}_arm", (4, 9, 6), (k * .1, -6.4, -.2), (0, 0, 0), "leg", .1), box(f"{p}_arm2", (3, 9, 4), (0, -14.0, 0), (0, 0, 0), "leg", .15)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -19.0, 0), (0, 0, 0), [box(f"{p}_knee", (4, 5, 4), (0, .2, .3), (0, 0, 0), "leg", -.1), box(f"{p}_can", (2, 12, 3), (0, -7.2, 0), (0, 0, 0), "leg", .15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.6, 0), (0, 0, 0), hoof(p))


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 3.5, hip, 0), (-28, 0, 0), [box(f"{p}_th", (5, 14, 10), (k * .4, -3.6, .4), (6, 0, k * 3), "leg"), box(f"{p}_kn", (4, 9, 8), (k * .1, -9.4, -.1), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.5, 0), (68, 0, 0), [box(f"{p}_gas", (4, 8, 6), (0, -2.6, -.9), (4, 0, 0), "leg"), box(f"{p}_tib", (3, 7, 4), (0, -8.0, 0), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.5, 0), (-38, 0, 0), [box(f"{p}_hock", (3, 5, 4), (0, .3, -.3), (0, 0, 0), "leg", .15), box(f"{p}_can", (2, 16, 3), (0, -8.8, .2), (0, 0, 0), "leg", .15)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -17.3, .2), (-2, 0, 0), hoof(p))


def fit():
    h = HIP; FY[0] = 36.0; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_toe"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    from leg4 import Leg4, knee_forward, fore_world, vault
    jaw = lambda a=0, y=0: {"jaw": [a, y, 0]}
    up = lambda x: max(0.0, x)
    ears = lambda a=0, b=None, f=0: {"l_ear": [0, a, f], "r_ear": [0, -(a if b is None else b), -f]}                    # + = turned back
    tongue = lambda out=0, a=0, b=0, y=0: {"tongue@pos": [0, 0, -out], "tongue": [a, y, 0], "tongue_2": [b, y, 0]}

    class Giraffe(H.Maker):
        def __init__(self, sp):
            super().__init__(sp)
            for n in ("bl", "br"): self.legs[n] = Leg4(self.m, n)
            for n in ("fl", "fr"): knee_forward(self.legs[n])
            self.H = self.legs["bl"].hy

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            w, v = (.34, .28, .22, .16), (.60, .18, .12, .10); b = max(0, a - 40); a -= b                                  # far down it bends mostly at its root
            return {**{f"neck_{i + 1}": [a * w[i] + b * v[i], y * w[i], 0] for i in range(4)}, "head": [h, hy, roll]}

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(ears(), tongue(), {"tail_1": [0, 0, 0], "tail_2": [0, 0, 0], "tail_3": [0, 0, 0]}, *[{b: [0, 0, 0]} for l in self.legs.values() for b in l.names])
            extra = {"walk": lambda t: add(self.neck(2.2 * S(2 * t + .1)), ears(8 * up(S(t)) ** 3)), "run": lambda t: add(self.neck(6 + 7 * S(t + .30), 4 - 4 * S(t + .22)), {"tail_1": [-70, 0, 0], "tail_2": [-40, 0, 0], "tail_3": [30, 0, 8 * S(2 * t)]}, ears(30))}.get(name, lambda t: {})
            super().put(name, length, lambda t: add(zero, pose(t), extra(t)), n, loop)

        def gait(self, name): return vault(self, name)

        def attack(self):
            """kick with a fore leg: lifted, thrust out and down"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.1
            k = [(0, f()), (.20, add(f(-.02, -2, fr=(-.02, .22, 40)), n(-8, 6), ears(40))), (.36, add(f(-.02, -5, fr=(.46, .30, -34)), n(-14, 8), ears(50), tl(-10))), (.50, add(f(-.035, 1, fr=(.34, .02, 0)), n(6, 0), ears(50))), (.72, add(f(-.03, 0, fr=(.16, .10, 20)), n(2, 0), ears(20))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .40 * T

        def splay(self, pitch):
            """fore legs straight and spread, the trunk tipped forward; the hind legs carry on as usual"""
            p = self.stand(0, pitch); sh = {l: self.shoulder(pitch, self.legs[l]) for l in ("fl", "fr")}; leg = self.legs["fl"]; s = math.degrees(math.acos(1 + sh["fl"][1] / (leg.hy - 1.5)))
            for l, k in (("fl", 1), ("fr", -1)):
                up_, lo, ft = self.legs[l].names; p[up_] = [-6, 0, -k * s]; p[lo] = [0, 0, 0]; p[ft] = [6, 0, k * s]; p[up_ + "@pos"] = [0, sh[l][1], -sh[l][0]]
            return p

        def calm(self):
            f, n, tl = self.stand, self.neck, self.tail
            breathe = lambda t: {"body": [.2 * S(t), 0, .25 * S(t)]}
            swish = lambda t, k=1: {f"tail_{i}": [0, 0, k * 12 * S(t - .1 * i)] for i in (1, 2, 3)}
            rest = lambda t: .5 - .5 * math.cos(2 * math.pi * min(1, max(0, (t - .45) / .5)))
            cud = lambda t, k=1: jaw(k * (4 + 4 * S(t)), k * 5 * S(t + .25))                                                                 # grinds sideways
            flick = lambda t, a: 40 * math.exp(-((t - a) / .012) ** 2)
            lk = keyed([(0, n()), (.10, n()), (.22, n(0, 0, 14, 10)), (.38, n(0, 0, 14, 10)), (.52, n(1, 3, -14, -12)), (.70, n(1, 3, -14, -12)), (.84, n()), (1, n())])
            self.put("idle", 9.0, lambda t: add(f(-.006 - .002 * S(2 * t), bl=(.02 * rest(t), 0, 14 * rest(t))), breathe(3 * t), lk(t), cud(12 * t, 1 if t < .4 or .72 < t < .95 else 0), ears(6 * S(2 * t) + flick(t, .3) + flick(t, .62), 6 * S(2 * t + .3) + flick(t, .46)), swish(5 * t)), 120)
            self.put("alert", 5.0, lambda t: add(f(), n(-10, 6, 26 * S(t), 10 * S(t)), ears(-18), tl(-6)), 50)

            def step(t, a, b=.16, h=.12, r=30):
                q = ((t - a) % 1) / b; return (.02 * math.sin(math.pi * q), h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # threat: head up, ears back, stamps with a fore hoof
            self.put("display", 3.0, lambda t: add(f(-.01, -1.5, fr=[a + b for a, b in zip(step(t, .10), step(t, .34))], fl=step(t, .64)), n(-10, 4 + 5 * S(2 * t), 5 * S(t), 4 * S(t)), ears(48), tl(-20), swish(3 * t, 1.4)), 72)
            # snort: tosses the head
            ck = keyed([(0, f()), (.22, add(f(-.01), n(8, 10), ears(30))), (.40, add(f(0, -1), n(-10, -14), jaw(12), ears(40))), (.62, add(f(0, -1), n(-4, 6), jaw(6), ears(20))), (1, f())])
            self.put("call", 1.8, ck, 36, False)
            # browsing: stretches up, the tongue wraps round a twig, the head pulls back and strips the leaves, chews
            hi, pull = add(n(-14, -30)), add(n(-4, -20, 0, 0, 6))
            bz = keyed([(0, add(hi, ears(10))), (.08, add(hi, jaw(14), tongue(6.5, -8, -10))), (.15, add(hi, n(-2), jaw(15), tongue(8.0, -14, -34, 14))), (.22, add(hi, n(-2), jaw(13), tongue(7.0, -10, -70, 22))), (.31, add(pull, jaw(5), tongue(2.0, 0, -30, 8))), (.38, add(pull, n(2, 4), jaw(1), tongue(0))),
                        (.42, add(n(0, -8), jaw(1))), (.84, add(n(-2, -10), jaw(1))), (1, add(hi, ears(10)))])
            self.put("eat", 5.6, lambda t: add(f(-.004, -.6 - .4 * S(t)), bz(t), cud(16 * t) if .43 < t < .84 else {}, ears(8 * S(3 * t)), swish(3 * t)), 112)
            # drinking: spreads the fore legs, the lips reach the water; comes up now and then with a jerk
            low = self.splay(19); dn = self.reach(low, 62, gap=-1.2)
            sip = keyed([(0, dn), (.62, dn), (.72, add(dn, n(-46, -14), jaw(6))), (.86, add(dn, n(-46, -14), jaw(2))), (1, dn)])
            self.put("drink", 5.0, lambda t: add(low, sip(t), jaw(3 + 3 * S(12 * t) if t < .6 else 0), ears(14 + 8 * S(3 * t)), swish(3 * t)), 80)
            # necking: swings the neck out and hammers the head against the rival beside it (to the left); braced fore legs
            br = lambda b=0: add(f(-.03, 0), body_(0, b)); sw = lambda y, a=0, r=0: n(a, 8, y, y * .35, r)
            body_ = lambda y=0, r=0: {"body": [0, y, r]}
            sp_ = keyed([(0, add(f(-.02), sw(0, 4))), (.14, add(f(-.03), body_(0, -3), sw(-58, 30, -10))), (.22, add(f(-.03), body_(0, -3), sw(-62, 34, -12))), (.32, add(f(-.03), body_(0, 4), sw(64, 14, 16))), (.36, add(f(-.03), body_(0, 4), sw(56, 10, 12))), (.52, add(f(-.02), sw(6, -6))),
                         (.62, add(f(-.03, 1), body_(0, -2), sw(-30, 62, 0))), (.74, add(f(-.03, -1), body_(0, 4), sw(58, 6, 14))), (.79, add(f(-.03, -1), body_(0, 3), sw(48, 6, 10))), (1, add(f(-.02), sw(0, 4)))])
            self.put("spar", 5.0, lambda t: add(sp_(t), ears(34), swish(3 * t)), 100)

            # lying: fore legs folded under the breast, hind legs to one side, neck upright; asleep with the head laid back on the hip
            def lie():
                p = {}
                for l, k in (("fl", 1), ("fr", -1)): p.update(fore_world(self.legs[l], -72, 98, 96, roll=-6 * k))
                for l, k in (("bl", 1), ("br", -1)): p.update(self.legs[l].world(-74, 74, -84, -84, roll=-14 * k))
                return p
            ln = lie(); lows = lambda y: min(-q[1] for b in self.m.order if b[:3] in ("fl_", "fr_", "bl_", "br_") or b == "body" for c in self.m.parts[b].cubes for q in H.BA.corners(self.m, b, c, {k: v for k, v in ln.items() if "@" not in k}, {"root": (0, y, 0)}).values())
            d = -lows(0); ln = add(ln, H.root(d)); tz = {"tail_1": [-50, 0, 26], "tail_2": [-24, 0, 0], "tail_3": [-10, 0, 0]}
            self.put("rest", 8.0, lambda t: add(ln, breathe(3 * t), lk(t), cud(14 * t), ears(6 * S(2 * t) + flick(t, .5)), tz), 80)
            curl = {"neck_1": [-4, -23, 0], "neck_2": [59, -72, 0], "neck_3": [70, -55, 0], "neck_4": [4, -18, 0], "head": [-74, -11, 0]}       # found by search: the head comes to lie on the hip
            self.put("sleep", 6.0, lambda t: add(ln, curl, breathe(t), ears(20), tz), 24)
    return Giraffe(sp)


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("desert", 1): [(70, 32, 18), (92, 42, 22), (112, 52, 26), (130, 62, 30), (146, 73, 36), (162, 86, 44), (176, 100, 54)],
            ("desert", 0): [(88, 42, 22), (112, 54, 27), (134, 67, 33), (152, 79, 39), (168, 92, 46), (182, 106, 56), (194, 120, 68)],
            ("forest", 1): [(48, 28, 20), (62, 36, 24), (76, 45, 29), (90, 54, 34), (104, 64, 40), (118, 75, 47), (132, 87, 56)],
            ("forest", 0): [(68, 40, 26), (86, 51, 32), (104, 63, 39), (120, 75, 46), (136, 88, 55), (150, 101, 65), (164, 115, 77)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (66, 40, 26)))
    LIGHT = {"desert": [(196, 172, 134), (214, 193, 156), (228, 210, 176), (238, 223, 193), (246, 234, 208)], "forest": [(172, 138, 92), (192, 158, 110), (208, 177, 130), (221, 193, 148), (232, 208, 166)]}

    def __init__(self, *a): super().__init__(*a); self.ground = self.LIGHT[self.v]

    def sexed(self, c):
        k = c.key
        if k[:3] == "vb_": return k[3:5] == "m_" and not self.male or k[3:5] == "f_" and self.male
        return super().sexed(c)

    def cell(self, x, y, z, s):
        """distance to the border of the blotch this place lies in (pixels), and a number of that blotch"""
        P_ = (x / s, y / s, z / s); I = [math.floor(v) for v in P_]; b = []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    c = (I[0] + i, I[1] + j, I[2] + k); q = [c[a] + .12 + .76 * rnd(*c, 50 + a) for a in range(3)]; b.append((sum((u - v) ** 2 for u, v in zip(P_, q)), c))
        b.sort(); return (math.sqrt(b[1][0]) - math.sqrt(b[0][0])) * s, rnd(*b[0][1], 77)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear") or "tongue" in bone: return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; g = self.ground
        L = lambda t: g[max(0, min(4, round(t + (vnoise(x, y, z, 5, 4) - .5) * 1.4 + (rnd(i // 2, j // 2, len(c.key)) - .5) * .5)))]
        if r == "hoof": return mul((74, 60, 50), .8 if face == "bottom" else 1.2 if j == 0 else 1)
        if r == "hair": return None if face != "top" and rnd(i, len(c.key), 3) < .4 and j > rh - 4 else mul((36, 28, 25), 1.25 if (i + j) % 3 == 0 else 1)
        if r == "mane": return None if face in ("east", "west") and j == 0 and rnd(i, len(c.key)) < .35 else mul(self.ramp[3 if (i // 2) % 2 else 2], 1.0 if j else .82)
        if r == "tail": return L(2)
        leg = r in ("leg", "foot"); ret = self.v == "desert"
        s = (5.6 if y > 24 else 4.4) if leg else (6.6 if r == "neck" else 7.6); s *= 1.08 if ret else 1.0
        if leg and (nr[0] * side < -.5 and y > 6): return L(3)                                                                                  # plain inner side
        v = self.spine(bone, y, z)[1] if not leg else .5
        if ret and leg and y < 17 - 3 * vnoise(x, y, z, 6, 3): return L(3 if y > 5 else 2.4)                                                       # white stockings
        d, k = self.cell(x * (.6 if leg else 1), y, z, s)
        w = .72 if ret else .35 + 5.0 * max(0, abs(vnoise(x, y, z, 2.1, 12) - .5) - .06)
        if not leg: w += max(0, .14 - v) * 7
        if d < w: return L(2.8 if v > .3 else 3.4)
        t = 2.6 + (k - .5) * 1.8 + min(1.0, (v - .4) * 1.2) + (-.7 if d > w + 2.2 else .3)                                                              # darker in the middle of the blotch
        return self.tone(t, c, face, i, j, x, y, z, .35)
