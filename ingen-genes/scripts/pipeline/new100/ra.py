"""InGen Genes, workshop of the frogs (dart frogs, glass frogs): body, head, limbs and clips. A species module brings its measures and its coat:
SP, HIP, SCALE, SHADOW, FY, ST, NK, PIV, TH, SH, ARM, FA, TOES, FTOES, HEAD (measures of ra_head) and may set DISC (width of the toe discs), RIDERS (tadpoles on the back).
Fact (general anatomy): no tail, no neck; two long folded hind legs with an extra long ankle bone that lies flat on the ground, five toes behind and four in front, knees and elbows out to the sides; the hump of the back is the hip joint; breathes with the throat;
travels in leaps: pushes off with both hind legs, folds them in the air and lands on its hands."""
import sys
from kit67 import *
from skin import *
import ra_head as KH


def strut(key, dx, dy, w, d, role, extra=1.2, inflate=0.0):
    L = math.hypot(dx, dy); return box(key, (w, round(L + extra), d), (dx / 2, -dy / 2, 0), (0, 0, -math.degrees(math.atan2(dx, dy))), role, inflate)


def toes(M, p, k, T, y, z0, x0=0):
    out = []; w = getattr(M, "DISC", 2)
    for i, (L, a) in enumerate(T):
        r = math.radians(a); at = lambda q: (k * (x0 + math.sin(r) * q), y, z0 + math.cos(r) * q)
        out.append(box(f"{p}_t{i}", (1, 1, L), at(L / 2), (0, -a * k, 0), "toe", .02 * i - .08)); out.append(box(f"{p}_d{i}", (w, 1, w), at(L), (0, -a * k, 0), "disc", .012 * i - .05))
    return out


def build(M, hip):
    m = D.Model(M.SP, .3, shadow=M.SHADOW); S = {**M.ST, **M.NK}; PIV = M.PIV

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]; return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.56, wb=.66, hs=.56, diag=3, tuck=True, o=(.6, .6)), **k})
    N = list(M.ST); up = [seg("body", f"tr{i}", a, b, "torso", **(dict(diag=0, wb=.8, hs=.8) if i == 0 else {})) for i, (a, b) in enumerate(zip(N, N[1:]))]
    if getattr(M, "GLASS", 0):                                                                                             # what lies inside is drawn before the see-through skin
        m.add("body", None, (0, hip, 0), (0, 0, 0), M.organs()); m.add("heart", "body", M.HEART, (0, 0, 0), M.heart()); m.add("hide", "body", (0, 0, 0), (0, 0, 0), [c for s in up for c in s])
    else: m.add("body", None, (0, hip, 0), (0, 0, 0), [c for s in up for c in s])
    if getattr(M, "EGGS", None): m.add("joey", None, (0, 0, 0), (0, 0, 0), eggs(M))
    if getattr(M, "RIDERS", 0): m.add("joey", "body", (0, 0, 0), (0, 0, 0), riders(M))
    a, b = PIV["body"], PIV["neck_1"]; m.add("neck_1", "body", (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), seg("neck_1", "nk0", "n0", "n1", "torso", diag=1, hs=.7))
    A, B = PIV["neck_1"], PIV["head"]; KH.add(m, "neck_1", (0, B[1] - A[1], B[0] - A[0]), M.HEAD)
    for s, k in (("l", 1), ("r", -1)): fore(M, m, s, k); hind(M, m, s, k, hip)
    return m


def riders(M):
    """tadpoles that stick to the back, heads forward"""
    out = []
    for i, (x, z, a) in enumerate(((0, 14.5, 0), (2.6, 11, 14), (-2.6, 10.4, -12), (.4, 7.4, 6), (3.0, 5.4, -8), (-2.8, 4.6, 10))):
        y = interp([(q[0], q[1] + q[2]) for q in M.ST.values()], z) - M.PIV["body"][1] - .22 * abs(x) + 1.0; r = math.radians(a)
        out += fine([box(f"pm_tp{i}", (4, 3, 5), (0, 0, 0), (-6, -a, 0), "tadpole"), box(f"pm_tq{i}", (1, 2, 7), (-math.sin(r) * 5.5, .2, -math.cos(r) * 5.5), (-6, 10 - a, 0), "tadtail", -.1)], 2, (x, y, z))
    return out


def eggs(M):
    """a clutch in clear jelly, stuck to the leaf beside the father: the embryos first, the jelly over them"""
    x0, z0, R = M.EGGS; P = [(0, 0)] + [(math.cos(a) * 3.1, math.sin(a) * 3.1) for a in (math.pi / 3 * i for i in range(6))] + [(math.cos(a) * 6.0, math.sin(a) * 6.0) for a in (math.pi / 5 * i + .2 for i in range(10))]
    return [*[box(f"pm_eg{i}", (2, 1, 2), (x0 + x, 1.3 + .013 * i, z0 + z), (0, 37 * i, 0), "egg") for i, (x, z) in enumerate(P)], box("pm_jel1", (2 * R, 2, 2 * R - 4), (x0, 1.35, z0), (0, 0, 0), "jelly"), box("pm_jel2", (2 * R - 4, 2, 2 * R), (x0, 1.35, z0), (0, 0, 0), "jelly", .06)]


def core(M, key, dx, dy):
    """the bone inside a see-through limb"""
    return [strut(key, dx, dy, 1, 1, "bone", -.6, -.12)] if getattr(M, "GLASS", 0) else []


def fore(M, m, s, k):
    p = "f" + s; X, Z = M.SH; (ux, uy), (lx, ly) = M.ARM; w = M.FA
    m.add(f"{p}_upper", None, (k * X, M.FY[0], Z), (34, 0, 0), [*core(M, f"{p}_c1", k * ux, uy), strut(f"{p}_arm", k * ux, uy, w, w, "leg", 1.6, .1)])
    m.add(f"{p}_lower", f"{p}_upper", (k * ux, -uy, 0), (-58, 0, 0), [*core(M, f"{p}_c2", k * lx, ly), strut(f"{p}_for", k * lx, ly, w, w, "leg", 1.2)])
    m.add(f"{p}_foot", f"{p}_lower", (k * lx, -ly, 0), (24, 0, 0), [box(f"{p}_paw", (2, 1, 2), (0, -.5, .3), (0, 0, 0), "paw", .1), *toes(M, p, k, M.FTOES, -.6, .6)])


def hind(M, m, s, k, hip):
    p = "b" + s; (x0, dx, dy, w), (sx, sy, sw), (tl, ta) = M.TH; a = getattr(M, "FOLD", (-98, 156))
    m.add(f"{p}_upper", None, (k * x0, hip, 0), (a[0], 0, 0), [*core(M, f"{p}_c1", k * dx, dy), strut(f"{p}_th", k * dx, dy, w, w, "leg", 1.8, .05)])
    m.add(f"{p}_lower", f"{p}_upper", (k * dx, -dy, 0), (a[1], 0, 0), [*core(M, f"{p}_c2", k * sx, sy), strut(f"{p}_tib", k * sx, sy, sw, sw, "leg", .4, .1)])
    r = math.radians(ta)
    m.add(f"{p}_foot", f"{p}_lower", (k * sx, -sy, 0), (-a[0] - a[1], 0, 0), [box(f"{p}_tar", (2, 2, tl + 1), (k * math.sin(r) * (tl / 2 + .5), .35, math.cos(r) * (tl / 2 + .5)), (3, -ta * k, 0), "leg", -.05), *toes(M, p, k, M.TOES, -.6, math.cos(r) * tl, math.sin(r) * tl)])


def fit(M):
    h = M.HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(10):
        m = build(M, h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; M.FY[0] -= b
    m = settle(build(M, h)); m.finalize(); m.scale = M.SCALE; m.bone_scale = {"sac": (.002, .002, .002)}
    return m, h


def dead(M, mk):
    """limp, the legs half stretched"""
    P = {"head": [-6, 0, 0], "jaw": [6, 0, 0]}
    for s, q in (("l", 1), ("r", -1)): P.update({f"b{s}_upper": [40, 0, 12 * q], f"b{s}_lower": [-50, 0, 0], f"b{s}_foot": [40, 0, 0], f"f{s}_upper": [30, 0, 10 * q], f"f{s}_foot": [-20, 0, 0]})
    b = {n: {"rotation": {"0": v, "1": v}} for n, v in P.items()}; b["sac"] = {"scale": {"0": [.002] * 3, "1": [.002] * 3}}
    return {"animation_length": 1.0, "loop": True, "bones": b}


def maker(M, sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    from leg4 import fore_world, vault
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda k: k * k * (3 - 2 * k))((t - a) / (b - a))
    hump = lambda t, a, b, c, d: ez(t, a, b) * (1 - ez(t, c, d))

    def ky(t, K):
        for (a, p), (b, q) in zip(K, K[1:]):
            if t <= b: k = ez(t, a, b); return [u + (v - u) * k for u, v in zip(p, q)] if isinstance(p, tuple) else p + (q - p) * k
        return K[-1][1]
    sac = lambda k: {"sac@scl": [k] * 3}

    class Frog(H.Maker):
        FLOOR = .0

        def put(self, name, length, pose, n=16, loop=True):
            zero = {**{b: [0, 0, 0] for l in self.legs.values() for b in l.names}, "sac@scl": [.002] * 3, **KH.shot(0, self.rz)}; super().put(name, length, lambda t: add(zero, pose(t)), n, loop)

        def tail(self, *a, **k): return {}

        def clear(self, a): pass

        @property
        def rz(self): return 1 if H.BA.world(self.m, "head", {}, {"root": [0, 0, 1]})[1][2] < H.BA.world(self.m, "head", {}, {})[1][2] else -1

        def gait(self, name): return self.hop(name)

        def limb(self, l, pitch, a):
            sh = self.shoulder(pitch, self.legs[l]); q = fore_world(self.legs[l], *a[:3], roll=(a[3] if len(a) > 3 else 0) * (1 if l[1] == "l" else -1)); q[l + "_upper@pos"] = [0, sh[1], -sh[0]]; return q

        def hop(self, name):
            """pushes off with both hind feet, folds them in the air, lands on its hands"""
            T, dist, duty, high, up, wing = M.HOPS[name]; back = dist * duty; R0 = -.10 * self.H

            # up = how high the hip is when the feet leave the ground, wing = how far the legs stretch behind it (0 to 1)
            def rise(t):
                if t < duty: return ky(t, [(0, R0), (duty * .38, up * .72), (duty, up)])
                k = (t - duty) / (1 - duty); return up * (1 - k) + R0 * k + high * 4 * k * (1 - k)
            w1 = .35 + .65 * wing; HEEL = 24 + 38 * wing
            pitch = lambda t: ky(t, [(0, 3.0), (duty * .1, 3.0), (duty, -20.0 * w1), (.55, -12.0 * w1), (.82, 9.0 * w1), (1, 3.0)])
            hindl = lambda t, z, a: self.legs["bl"].solve(z, 0, a, rise(t), self.shoulder(pitch(t), self.legs["bl"]))
            joint = lambda q: {k[3:]: v for k, v in q.items() if "@" not in k}
            fk = lambda *a: joint(self.limb("bl", 0, a)); J = [(duty, joint(hindl(duty, -back, HEEL))), *([(duty + .10, fk(78, 88, 150)), (duty + .23, fk(-10, 100, 165, 40)), (duty + .32, fk(-80, 104, 90, 25))] if wing > .5 else []), (duty + (1 - duty) * .64, fk(-95, 75, 25 * w1)), (1, joint(hindl(1, 0, 0)))]

            def pose(t):
                r, p = rise(t), pitch(t); g = (t + .14) % 1; fb = dist * .20; f0 = 4 + 3 * wing; legs = []                      # the hands touch down before the feet
                for n in ("bl", "br"):
                    sh = self.shoulder(p, self.legs[n])
                    if t < duty: q = {n + k[2:]: v for k, v in hindl(t, -back * t / duty, HEEL * ez(t, duty * .62, duty)).items()}
                    else:
                        (t0, A), (t1, B) = next((u, v) for u, v in zip(J, J[1:]) if t <= v[0] + 1e-6); k = ez(t, t0, t1); q = {f"{n}_{e}": [u + (v - u) * k for u, v in zip(A[e], B[e])] for e in A}; q[n + "_upper@pos"] = [0, sh[1], -sh[0]]
                    legs.append(q)
                if g < .20: fz, fu, fa = f0 - fb * g / .20, 0, 14 * ez(g, .1, .20)
                else: fz, fu, fa = ky(g, [(.20, (f0 - fb, 0, 14)), (.42, (-6, up + 5 * w1, 50 * w1)), (.70, (-3, up + 6 * w1, 40 * w1)), (.93, (f0, 4 * w1, 0)), (1, (f0, 0, 0))])
                return add(H.root(r), {"body": [p, 0, 0]}, *legs, *[self.legs[n].solve(fz, fu, fa, r, self.shoulder(p, self.legs[n])) for n in ("fl", "fr")], self.neck(0, -p * .6))
            self.put(name, T, pose, 26); self.speed[name] = dist * self.px / T
            return pose

        def attack(self):
            f, n = self.stand, self.neck; T = .5
            self.put("attack", T, lambda t: add(keyed([(0, f()), (.3, f(-.10, 3)), (.55, f(.10, -6)), (1, f())])(t), n(0, 8 * hump(t, .2, .5, .6, 1)), jaw(30 * hump(t, .1, .36, .48, .6))), 24, False); self.hit = .26

        def low_(self, y, spread=0):
            """the belly comes down between the folded legs"""
            return self.stand(y, 5, bl=(-.43, 0, 0), br=(-.43, 0, 0))

        def calm(self):
            f, n = self.stand, self.neck
            gulp = lambda t: {"jaw": [1.6 * abs(S(t)), 0, 0]}                                                              # the throat pumps the air
            breathe = lambda t: {"body": [.4 * S(t), 0, 0]}
            look = lambda *k: keyed([(0, k[0]), *[(p, q) for i, q in enumerate(k) for p in ((i / len(k) + .015), ((i + 1) / len(k) - .05))], (1, k[0])])
            tap = lambda t, a: 1.0 * max(0, S(12 * t)) * (a < t < a + .25)                                                          # the long middle toe drums while it waits for prey
            toe = lambda t: f(br=(0, .16 * tap(t, .15), 0), bl=(0, .16 * tap(t, .60), 0))
            self.put("idle", 6.0, lambda t: add(toe(t), breathe(2 * t), gulp(9 * t), look(n(), n(-2, 0, 14, 8), n(0, 3, 6), n(-3, 0, -16, -8), n())(t)), 144)
            self.put("alert", 4.0, lambda t: add(f(.14, -12), gulp(8 * t), look(n(-4, 6), n(-4, 4, 20, 8), n(-4, 6, -18, -8))(t)), 80)
            self.put("bask", 8.0, lambda t: add(self.low_(-.36), breathe(3 * t), gulp(8 * t)), 100)
            pb = lambda t: abs(S(2 * t))                                                                                    # push-ups: who is the stronger one
            self.put("display", 2.4, lambda t: add(f(-.22 + .46 * pb(t), -4 - 10 * pb(t), bl=(-.25, 0, 0), br=(-.25, 0, 0)), n(-6, 4 * pb(t))), 60)
            song = lambda t: hump(t, .04, .18, .86, .98) * (.9 + .10 * S(M.TRILL * t))
            self.put("call", M.SONG, lambda t: add(f(.06 * hump(t, 0, .1, .9, 1), -12 * hump(t, 0, .1, .9, 1)), n(-4 * hump(t, 0, .1, .9, 1)), sac(1.0 * song(t))), round(M.SONG * 30), False)
            out = lambda t: hump(t, .20, .275, .30, .40)
            lean = lambda t: hump(t, .02, .16, .42, .60); snap = lambda t: hump(t, .20, .27, .32, .44)
            munch = lambda t: 8 * max(0, S(12 * t)) * (.46 < t < .9)
            self.put("lash", 2.0, lambda t: add(keyed([(0, f()), (.14, f(-.12, 6)), (.20, f(-.12, 6)), (.275, f(.04, 5)), (.46, f(-.02, 0)), (1, f())])(t), n(0, 8 * snap(t)), KH.shot(out(t), self.rz), jaw(20 * snap(t) + munch(t))), 80)
            peck = lambda t: sum(hump(t, a, a + .05, a + .07, a + .14) for a in (.12, .55)); tongue = lambda t: .7 * sum(hump(t, a, a + .05, a + .06, a + .10) for a in (.12, .55))
            self.put("eat", 3.0, lambda t: add(keyed([(0, f(-.02, 2)), (.10, f(-.10, 10)), (.18, f(-.08, 18)), (.30, f(0, 0)), (.53, f(-.10, 10)), (.61, f(-.08, 18)), (.73, f(0, 0)), (1, f(-.02, 2))])(t), n(6 * peck(t), 17 * peck(t)), KH.shot(tongue(t), self.rz), jaw(26 * peck(t) + 7 * max(0, S(16 * t)) * (.28 < t < .50 or .72 < t < .96))), 120)
            self.put("drink", 4.0, lambda t: add(self.low_(-.55), breathe(3 * t), gulp(8 * t)), 80)                                # no mouthful: it soaks water up through the skin of the belly
            # kicks: both legs drawn up, thrown back, a long glide
            def swim(t):
                P = 3; k = ky(t, [(0, 0.0), (.30, 1.0), (.52, 0.0), (1, 0.0)]); fold, back_ = (-84, 66, 10, 0), (66, 84, 82, 10)
                a = [v + (u - v) * k for u, v in zip(fold, back_)]; b = [58 + 40 * -k * .4, 66 - 30 * k, 74 - 20 * k, 10 + 14 * k]
                return add({"body": [P + 3 * k, 0, 0], "root@pos": [0, 1.2 * k, 0]}, *[self.limb(l, P + 3 * k, a) for l in ("bl", "br")], *[self.limb(l, P + 3 * k, b) for l in ("fl", "fr")], n(0, 8))
            self.put("swim", 1.0, swim, 36)
            up = {"root": [-90, 0, 0], "root@pos": [0, M.CLING[0], self.rz * M.CLING[1]]}; grip = f(-.30, 6)
            self.put("cling", 6.0, lambda t: add(grip, up, breathe(2 * t), gulp(9 * t), look(n(-4, 4), n(-4, 4, 14, 6), n(-4, 4, -14, -6))(t)), 120)
            if getattr(M, "HANG", 0):                                                                                       # upside down under a leaf
                over = {"root": [0, 0, 180], "root@pos": [0, M.HANG, 0]}; beat = lambda t: {"heart@scl": [1 + .22 * max(0, S(12 * t))] * 3}
                self.put("hang", 6.0, lambda t: add(self.low_(-.50), over, breathe(2 * t), gulp(8 * t), beat(t)), 150)
            st = lambda p: (lambda u: (.7 * (.5 - u / .7) if u < .7 else .7 * (ez(u, .7, 1) - .5), 0 if u < .7 else .3 * math.sin(math.pi * (u - .7) / .3), 0))(p % 1)
            self.put("clamber", 1.0, lambda t: add(f(-.26, 6, **{l: st(t + o) for l, o in zip(("bl", "fl", "br", "fr"), H.WALK)}), up, n(-4, 4, -5 * S(t)), {"body": [0, 5 * S(t), 0]}), 34)
            # wrestling: upright, arms round the other, one pushes and the other gives way
            push = lambda t: S(2 * t) + .4 * S(5 * t + .2)

            def wrestle(t):
                P = -36 + 7 * push(t); arm = (-128 + 10 * S(3 * t), -96 + 8 * S(3 * t + .3), -60, 16); r = 1.0 + .6 * S(4 * t); b = add(H.root(r), {"body": [P, 0, 0]}, *[self.legs[l].solve(z, 0, 0, r, self.shoulder(P, self.legs[l])) for l, z in (("bl", 2 + 1.5 * push(t)), ("br", -3))])
                return add(b, self.limb("fl", P, arm), self.limb("fr", P, (arm[0] + 14 * S(3 * t), *arm[1:])), n(10, 20), {"body": [0, 5 * S(3 * t), 5 * S(2 * t + .2)]}, sac(.25 * abs(S(4 * t))))
            self.put("spar", 4.0, wrestle, 120)
            self.put("rest", 8.0, lambda t: add(self.low_(-.52), breathe(3 * t), gulp(8 * t), look(n(), n(0, 0, 8, 4), n(0, 0, -8, -4))(t)), 100)
            self.put("sleep", 6.0, lambda t: add(self.low_(-.60), breathe(2 * t), n(4, 6)), 30)
    return Frog(sp)
