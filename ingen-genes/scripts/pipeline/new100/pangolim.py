"""InGen Genes, living animal of the savanna - pangolins. Head in pangolim_head.py.
Body measured on the outlines phylopic.org edf21703 (T. M. Keesey, walking on its hind legs) and f628f6fe (S. Traver), both CC0, only to take measurements; 80 model pixels = 1 m (female about 50 cm head and body along the back and 42 cm of tail, 38 cm tall as it walks).
Two real species: desert = Temminck's ground pangolin (Smutsia temminckii: savanna and dry country; broad scales, olive brown with pale edges, walks on its hind legs), forest = white-bellied pangolin (Phataginus tricuspis: jungle and the
woods beside it; smaller, darker, scales with three points, white belly, climbs trees and holds on with its tail).
Fact (Wikipedia, Ground pangolin, White-bellied pangolin): eats ants and termites only, no teeth, tongue 25-70 cm; rolls up with the scales outwards, hisses, the edges of the scales cut; males 10-50 % heavier; the young rides on the base of
its mother's tail and slips under her when she rolls up; sleeps in burrows. Guess: exact shades, number of scales (fewer and larger than in life)."""
from kit67 import *
from skin import *
import pangolim_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "pangolin", 13.0, .2, .3, True, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = .22; CUTOUT = ("scale", "jscale"); DIPS = ("dig", "eat", "drink", "lash", "curl", "cling", "clamber")
SHOW = ("curl", "walk", "dig", "lash"); LENS, LIFT = 50, .8; SHEET = dict(cam=[-5.6, -4.9, 2.6], target=[0, .15, .9], lens=42); CAMS = {n: dict(lens=40, target=[0, -.35, .75]) for n in ("dig", "lash", "walk")}; PHOTO = ("idle", 0, {})
LABEL = dict(forest="de barriga branca, da floresta", desert="terrestre, da savana", walk="anda em duas patas", run="foge", curl="enrola e vira uma bola", dig="cava e lambe formigas", lash="língua comprida", clamber="sobe no tronco")
INFO = dict(guide="desert", egg=(0x7A6242, 0xCDB98C), drops=[("minecraft:armadillo_scute", 0, 1)], pt="Pangolim", en="Pangolin")
CYCLE = dict(walk=(.8, 1, .6, .1, .01, 1, 1, 20, None), run=(.45, 1, .5, .1, .01, 1, 1, 20, None), t=1.0, w=5, fight="bite")
FE, TI, ME, SOLE = 6.6, 5.4, 3.0, 1.6
# z, y, up, down, half width
ST = dict(t1=(-10.5, 12.0, 4.6, 4.4, 4.6), h0=(-5, 16.0, 7.0, 7.6, 7.2), h1=(1, 19.6, 8.8, 9.4, 8.4), b1=(8, 21.6, 9.0, 8.8, 8.2), b2=(14, 21.8, 8.0, 7.2, 7.0), b3=(18, 20.8, 6.8, 5.8, 5.6))
NK = dict(n0=(17, 21.2, 6.8, 5.8, 5.6), n1=(21, 18.8, 5.0, 4.4, 4.3), n2=(24.6, 15.6, 3.6, 3.2, 3.4))
PIV = dict(body=(0, 13.0), neck_1=(17, 20.6), neck_2=(21, 18.4), head=(24.0, 15.9), tail_1=(-9, 12.0))
TW, TH, TL = (5.0, 4.9, 4.7, 4.2, 3.4, 2.2), (4.3, 3.9, 3.5, 3.0, 2.4, 1.6), 8.2                     # tail: half widths, half heights, length of a piece
SH = (14.0, 17.5)


def leaf(key, at, nr, along, size, role="scale", inflate=0.0):
    """one scale, with 2 x 2 texels on every model pixel: lies on the plane with that normal, its root towards `along`"""
    N, A = np.array(nr, float), np.array(along, float); N /= np.linalg.norm(N); A -= N * (A @ N); A /= np.linalg.norm(A)
    return fine([box(key, (size[0] * 2, 1, size[1] * 2), np.array(at, float) * 2, euler(np.column_stack([np.cross(N, A), N, A])), role, inflate + .15)], 2)[0]


def shingle(key, line, first, step, rows, across, org=(0, 0), role="scale", bone0=None):
    """rows of overlapping scales on a body whose cross-sections are line = [(z, y, up, down, half width)]; across(row) = angles from the ridge (degrees), size = (width, length)"""
    out = []; L = [0]
    for a, b in zip(line, line[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    at = lambda s, i: interp([(l, q[i]) for l, q in zip(L, line)], s)
    for r in range(rows):
        s = first + step * r; e = .9; hi, lo = min(L[-1], s + e), max(0, s - e); dz, dy = at(hi, 0) - at(lo, 0), at(hi, 1) - at(lo, 1); n = math.hypot(dz, dy); A = np.array([0, dy / n, dz / n]); U = np.array([0, dz / n, -dy / n])      # A: towards the head
        ang, (w, l) = across(r)
        for q, f in enumerate(ang):
            a = math.radians(f); X, H = at(s, 4) + .3, .3 + at(s, 2 if abs(f) < 90 else 3); x, u = X * math.sin(a), H * math.cos(a); nr = np.array([math.sin(a) / X, 0, 0]) + U * math.cos(a) / H; nr /= np.linalg.norm(nr)
            sl = (at(hi, 4) - at(lo, 4)) / (hi - lo) * abs(math.sin(a)) + (at(hi, 2) - at(lo, 2)) / (hi - lo) * abs(math.cos(a)); t = math.atan(sl) - math.radians(9)              # follows the taper; its free edge stands off
            A2 = A * math.cos(t) + nr * math.sin(t); N2 = nr * math.cos(t) - A * math.sin(t); P_ = np.array([x, at(s, 1) - org[1], at(s, 0) - org[0]]) + U * u + N2 * .12
            out.append(leaf(f"{key}{r}_{q}", P_, N2, A2, (w, l), role, .05 * ((q + r) % 3)))
    return out


def fan(n, step, odd):
    k = [(i - (n - 1) / 2) * step for i in range(n)]; return [a for a in k] if odd else [a for a in ((i - n / 2) * step for i in range(n + 1))]


def build(hip=HIP):
    m = D.Model(SP, .4, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), [v * .89 for v in A[2:]], [v * .89 for v in B[2:]], role, **{**dict(wt=.56, wb=.64, hs=.62, diag=3, tuck=True, o=(.5, .5)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    T = [ST[k] for k in ("t1", "h0", "h1", "b1", "b2", "b3")]
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso", diag=1), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso", diag=1),
        *shingle("sb", T, 2.4, 3.9, 8, lambda r: (fan(7 if 1 < r < 7 else 5, 30 if r > 1 else 36, r % 2), (5 if 1 < r < 7 else 4, 7)), PIV["body"])])
    bone("neck_1", "body", [*seg("neck_1", "nk0", "n0", "n1", "neck", diag=1, hs=.8), *shingle("sn", [NK["n0"], NK["n1"]], 2.6, 4, 1, lambda r: (fan(6, 34, 0), (4, 6)), PIV["neck_1"])])
    bone("neck_2", "neck_1", [*seg("neck_2", "nk1", "n1", "n2", "neck", diag=1, hs=.8), *shingle("so", [NK["n1"], NK["n2"]], 1.6, 4, 1, lambda r: (fan(5, 36, 1), (4, 6)), PIV["neck_2"])])
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 38)
    for i in range(5):
        a, b = (0, 0, TH[i], TH[i], TW[i]), (-TL, 0, TH[i + 1], TH[i + 1], TW[i + 1])
        c = [*loft(f"ta{i}", (.4, 0), (-TL, 0), a[2:], b[2:], "tail", diag=1, wt=.7, wb=.8, hs=.7, o=(0, .3)), *shingle(f"st{i}_", [b, a], 1.4, 4.1, 2, lambda r, i=i: ([-92, -46, 0, 46, 92] if (r + i) % 2 else [-70, -23, 23, 70], (max(3, round(TW[i])), 6)))]
        if i == 4: c.append(leaf("tip", (0, .3, -TL - .8), (0, 1, .1), (0, 0, 1), (3, 5)))
        if i: m.add(f"tail_{i + 1}", f"tail_{i}", (0, 0, -TL), (0, 0, 0), c)
        else: bone("tail_1", "body", c)
    m.add("joey", "tail_2", (0, TH[1] + .3, -3.2), (0, 0, 0), joey())
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def joey():
    """the young one, flat on the base of the tail, head towards its mother"""
    L = [(-9, .9, .7, .7, .8), (-5, 1.4, 1.2, 1.2, 1.5), (-1, 2.0, 1.9, 1.7, 2.3), (3, 2.0, 1.7, 1.6, 1.9), (6, 1.5, 1.0, 1.0, 1.1), (8.4, .9, .5, .6, .6)]; out = []
    for i, (a, b) in enumerate(zip(L, L[1:])): out += loft(f"pf_j{i}", a[:2], b[:2], a[2:], b[2:], "jface" if i == 4 else "joey", o=(.3, .3), wt=.7, wb=.8, hs=.7)
    for c in out:
        if c.key[:5] == "pf_j3": c.inflate += .08
    out += [*shingle("pf_js", L[:5], 3.2, 2.9, 4, lambda r: ([-60, 0, 60] if r % 2 else [-32, 32], (3 if r else 2, 4)), role="jscale"), *pair("pf_jeye", (1, 1, 1), (1.0, 1.7, 6.4), (0, 0, 0), "jeye"), *pair("pf_jleg", (1, 2, 2), (2.5, .5, 2.4), (20, 0, 20), "jface")]
    return out


def fore(m, s, k):
    p = "f" + s; pl = lambda n, x, y, z, w, l: leaf(f"{p}_s{n}", (k * x, y, z), (k, .16, .02), (0, 1, .07), (w, l), inflate=.05 * n)
    m.add(f"{p}_upper", None, (k * 4.6, SH[1], SH[0]), (16, 0, 0), [*loft(f"{p}_arm", (0, 2.0), (0, -5.6), (2.6, 2.6, 1.8), (1.9, 1.9, 1.6), "leg", limb=True, o=(.4, .5), hs=.8, inner=-k, diag=3), pl(0, 2.2, .2, .2, 5, 6), pl(1, 2.1, -3.0, .1, 4, 6)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -5.6, 0), (-46, 0, 0), [*loft(f"{p}_for", (0, .4), (0, -5.0), (2.0, 2.0, 1.7), (1.5, 1.6, 1.4), "leg", limb=True, o=(.3, .3), hs=.8), pl(2, 1.95, -1.6, .1, 4, 5)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.0, 0), (20, 0, 0), [box(f"{p}_paw", (3, 3, 3), (0, -.8, 0), (0, 0, 0), "paw", .1), *[box(f"{p}_cl{n}", (1, l, 1), (x, -2.0 - l / 2, .3), (-10, 0, 0), "claw", -.1) for n, (x, l) in enumerate(((-1.1, 3), (0, 4), (1.1, 3)))], *[box(f"{p}_ct{n}", (1, 2, 1), (x, -2.3 - l, -.35), (24, 0, 0), "claw", -.2) for n, (x, l) in enumerate(((-1.1, 3), (0, 4), (1.1, 3)))]])


def hind(m, s, k, hip):
    p = "b" + s
    pl = lambda n, x, y, z, w, l: leaf(f"{p}_s{n}", (k * x, y, z), (k, .14, .02), (0, 1, .07), (w, l), inflate=.05 * n)
    m.add(f"{p}_upper", None, (k * 4.0, hip, 0), (-30, 0, 0), [*loft(f"{p}_th", (0, 3.0), (0, -6.8), (4.2, 4.4, 2.9), (2.9, 3.0, 2.4), "leg", limb=True, o=(.2, .4), hs=.76, diag=3, inner=-k), pl(0, 3.3, .6, 1.6, 5, 7), pl(1, 3.3, .2, -2.0, 5, 7), pl(3, 3.1, -3.4, .2, 5, 7)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -FE, 0), (62, 0, 0), [*loft(f"{p}_ca", (0, .8), (0, -TI), (2.6, 2.7, 2.3), (2.1, 2.2, 2.1), "leg", limb=True, o=(.3, .5), hs=.8, diag=3), pl(2, 2.7, -1.6, 0, 5, 6)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -TI, 0), (-122, 0, 0), [box(f"{p}_met", (4, 6, 3), (0, -1.1, -.1), (0, 0, 0), "foot", .08)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -ME, 0), (0, 0, 0), [*[box(f"{p}_c{n}", (1, 2, 1), (x, -1.4, -.7), (0, 0, 0), "claw") for n, x in enumerate((-1.4, 0, 1.4))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(6):
        m = build(h); a = low(m, "bl_foot")
        if abs(a) < .005: break
        h -= a
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    from gait57 import dirv
    from leg4 import fore_world
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda k: k * k * (3 - 2 * k))((t - a) / (b - a))
    mixp = lambda a, b, k: {x: [(1 - k) * u + k * w for u, w in zip(a.get(x, [0, 0, 0]), b.get(x, [0, 0, 0]))] for x in {*a, *b}}

    class Pango(H.Maker):
        def leg(self, n, h, z, up=0, a3=-90, roll=0):
            """hind leg from the height of the hip, the place of the ball of the foot (ahead of the hip) and the world angle of the foot (-90 = flat)"""
            r = [self.m.parts[f"{n}_{b}"].rot[0] for b in ("upper", "lower", "foot", "toe")]; dz, dy = dirv(a3); az, ay = z - ME * dz, SOLE + up - ME * dy - h
            d = math.hypot(az, ay); top = (FE + TI) * .992
            if d > top: self.far = max(getattr(self, "far", 0), d - top); az, ay, d = az * top / d, ay * top / d, top
            line = math.degrees(math.atan2(-az, -ay)); d = max(d, 2.0); a1 = line - math.degrees(math.acos(max(-1, min(1, (FE ** 2 + d * d - TI ** 2) / (2 * FE * d)))))
            kz, ky = [FE * v for v in dirv(a1)]; a2 = math.degrees(math.atan2(-(az - kz), -(ay - ky))); a = (a1, a2, a3, a3)
            return {f"{n}_{b}": [a[i] - (a[i - 1] if i else 0) - r[i], 0, roll if i == 0 else 0] for i, b in enumerate(("upper", "lower", "foot", "toe"))}

        def tl(self, h, pitch, elev, y=0, wave=0, floor=True):
            """tail by the angles its pieces would like to have (above the horizon, pointing back); where the ground is in the way it lies on it"""
            z, Y = H.rot2(PIV["tail_1"][0], PIV["tail_1"][1] - PIV["body"][1], pitch); Y += h; p = {}; e0 = pitch
            for i, e in enumerate(elev):
                low = TH[i + 1] + .8
                if floor and Y + TL * math.sin(math.radians(e)) < low: e = math.degrees(math.asin(max(-1, min(1, (low - Y) / TL))))
                Y += TL * math.sin(math.radians(e)); p[f"tail_{i + 1}"] = [e - e0, y / 5 + wave * S(-.10 * i) / 5, 0]; e0 = e
            return p

        def arms(self, pitch, l, r=None):
            p = {}
            for n, a, k in (("fl", l, 1), ("fr", r or l, -1)):
                sh = self.shoulder(pitch, self.legs[n]); q = fore_world(self.legs[n], *a[:3], roll=k * (a[3] if len(a) > 3 else 0)); q[n + "_upper@pos"] = [0, sh[1], self.rz * sh[0]]; p.update(q)
            return p

        def pose(self, h=12.4, pitch=0, z=1.0, tail=(-4, 2, 4, 4, 2), l=(24, -74, 22, -6), r=None, nk=0, hd=0, up=0, a3=-90, br=None, y=0, hy=0, ty=0, wave=0, spread=2, sway=0, twist=0):
            """everything at once: height of the hip, pitch of the trunk (+ nose down), feet, tail, arms (world angles), neck and head (added to the rest pose, level with the world)"""
            f = lambda n, a, k: self.leg(n, h, *a, roll=k * spread); a = (z, up, a3)
            return add(H.root(h - self.H), {"body": [pitch, twist, sway]}, f("bl", a, -1), f("br", br or a, 1), self.tl(h, pitch, tail, ty, wave), self.arms(pitch, l, r), self.neck(nk - pitch, hd - nk, y, hy))

        def put(self, name, length, pose, n=16, loop=True):
            zero = add({"joey": [0, 0, 0]}, KH.shot(0, 1)); super().put(name, length, lambda t: add(zero, pose(t)), n, loop)

        def ground(self, pose, names): return self.low(pose, names)

        def reachd(self, gap=.3, **k):
            """bends the neck until the mouth is this far from the ground"""
            for nk in range(-20, 120, 2):
                p = self.pose(**k, nk=nk, hd=min(34, nk * .55))
                if self.ground(p, ("head", "jaw")) <= gap: return p
            raise SystemExit("mouth does not reach the ground")

        def make(self):
            self.rz = 1 if H.BA.world(self.m, "head", {}, {"root": [0, 0, 1]})[1][2] < H.BA.world(self.m, "head", {}, {})[1][2] else -1
            put, P = self.put, self.pose; B = lambda t: .5 * S(t); lk = lambda t, a=26: a * (ez(t, .10, .16) - 2 * ez(t, .36, .43) + ez(t, .66, .72))
            # ---- on its hind legs, tail held off the ground as a counterweight, hands folded under the chest
            def stroll(T, duty, trav, h, lift, lean, name):
                def foot(f):
                    f %= 1
                    if f < duty: return trav * (.5 - f / duty) + 1.0, 0, -90 + 26 * ez(f / duty, .7, 1)
                    k = (f - duty) / (1 - duty); q = k * k * (3 - 2 * k); return trav * (q - .5) + 1.0, lift * math.sin(math.pi * k), -64 - 26 * q + 12 * math.sin(math.pi * k)

                def pose(t):
                    a, b = foot(t), foot(t + .5); s = S(t + .10)
                    return self.pose(h=h + .35 * S(2 * t + .1), pitch=lean + 1.2 * S(2 * t), z=a[0], up=a[1], a3=a[2], br=b, tail=(-2 + S(2 * t), 3, 5, 4, 2), l=(26 + 5 * S(2 * t), -80 + 4 * S(2 * t), 26, -8), nk=lean - 4 + 2 * S(2 * t + .2), hd=lean - 6, y=-3 * s, hy=5 * S(t + .25), twist=4 * s, sway=3.0 * s, ty=-14 * s)
                put(name, T, pose, 24); self.speed[name] = trav / duty * self.px / T
            stroll(.72, .62, 10.0, 11.9, 2.4, 2, "walk"); stroll(.42, .52, 12.5, 11.6, 3.2, 10, "run")
            put("idle", 6.0, lambda t: P(pitch=B(2 * t), nk=-6 + 5 * S(2 * t), hd=-8 + 6 * S(3 * t), y=lk(t) * .5, hy=lk(t) * .6, tail=(-16, -14, -6, 0, 2), wave=6 * S(t), l=(24 + 3 * S(2 * t), -74 + 4 * S(2 * t), 22 + 6 * S(3 * t), -6)), 90)
            put("alert", 4.0, lambda t: P(pitch=-30 + B(2 * t), z=2.0, nk=-34, hd=-38 + 3 * S(4 * t), y=lk(t) * .4, hy=lk(t) * .7, tail=(-46, -18, -2, 0, 2), l=(2, -76, 0, -4)), 70)
            put("display", 2.4, lambda t: P(pitch=-24 + 2 * S(t), z=2.0, nk=-24, hd=-26, tail=(-40, -14, 0, 4, 6), ty=26 * S(t), l=(-14, -50, -10, 6)), 40)
            put("call", 1.2, lambda t: add(P(pitch=-6 * ez(t, 0, .2) * (1 - ez(t, .75, 1)), nk=-10, hd=-14, tail=(-16, -14, -6, 0, 2)), jaw(9 * ez(t, .1, .25) * (1 - ez(t, .7, .9)))), 30, False)
            # ---- opens the ground with one hand after the other, then the tongue goes in
            d0 = self.reachd(h=10.6, pitch=26, z=0.0, tail=(-14, -6, 0, 0, 0), l=(4, -30, -10, 2), gap=2.6)
            d1 = self.reachd(h=10.6, pitch=26, z=0.0, tail=(-14, -6, 0, 0, 0), l=(20, -50, -20, 2), gap=.2)
            scr = lambda p: (lambda u: (-34 + 44 * u, -78 + 50 * u - 24 * math.sin(math.pi * u), -52 + 60 * u, 2))(.5 - .5 * math.cos(2 * math.pi * p))
            flick = lambda t, f: max(0, S(f * t)) ** .8

            def dig(t):
                k = ez(t, .46, .54) - ez(t, .93, 1); a = add(self.pose(h=10.6, pitch=26 + S(16 * t), z=0.0, tail=(-14, -6, 0, 0, 0), wave=5 * S(4 * t), l=scr(8 * t), r=scr(8 * t + .5)), {b: d0[b] for b in ("neck_1", "neck_2", "head")})
                a.update({b: [d0[b][0], 3 * S(4 * t), 0] for b in ("neck_1", "neck_2")}); q = flick(t, 24) * k
                return add(mixp(a, d1, k), KH.shot(q, self.rz, -6), jaw(5 * k), {"head": [0, 6 * S(3 * t) * k, 0]})
            put("dig", 8.0, dig, 200)
            put("eat", 4.0, lambda t: add(d1, KH.shot(flick(t, 12), self.rz, -6), jaw(5), {"head": [0, 6 * S(2 * t), 0]}), 120)
            put("drink", 3.0, lambda t: add(d1, KH.shot(.35 * flick(t, 12), self.rz, 0), jaw(5)), 60)
            # ---- from the hand or after a silverfish: leans forward, the tongue is out for a moment
            out = lambda t: ez(t, .24, .30) * (1 - ez(t, .31, .44)) + .5 * ez(t, .5, .55) * (1 - ez(t, .56, .64)) + .5 * ez(t, .7, .75) * (1 - ez(t, .76, .84))
            put("lash", 2.0, lambda t: (lambda k: add(P(pitch=10 * k, nk=-14 * k, hd=-22 * k, tail=(-16 + 8 * k, -14 + 8 * k, -4, 0, 2)), KH.shot(out(t), self.rz, -2), jaw(7 * min(1, 2 * out(t)))))(ez(t, 0, .2) * (1 - ez(t, .85, 1))), 80)
            # ---- rolled up: nose under the belly, legs drawn in, tail over everything
            c0 = self.ball(); put("curl", 4.0, lambda t: self.ball(2 * t), 60)
            put("rest", 8.0, lambda t: self.ball(3 * t), 60); put("sleep", 6.0, lambda t: self.ball(2 * t), 40)
            # ---- lashes out with the tail, whose edges cut
            sw = keyed([(0, {"v": [0, 0, 0]}), (.3, {"v": [-34, 10, 10]}), (.5, {"v": [44, -8, 14]}), (.72, {"v": [-10, 4, 4]}), (1, {"v": [0, 0, 0]})])
            put("attack", .7, lambda t: (lambda v: P(ty=2.2 * v[0], twist=v[1], tail=(-16 + v[2], -14 + v[2], -6, 0, 2), pitch=4))(sw(t)["v"]), 28, False); self.hit = .35
            # ---- the climber: flat on the trunk of a tree, tail pressed against the bark; root turns about the ground point
            up = {"root": [-90, 0, 0], "root@pos": [0, 6, self.rz * 24]}
            def grip(t, go=0):
                f = lambda p: (lambda u: (9 * (.5 - u / .7) if u < .7 else 9 * (ez(u, .7, 1) - .5), 0 if u < .7 else 2.0 * math.sin(math.pi * (u - .7) / .3)))(p % 1) if go else (0, 0)
                a, b = f(t), f(t + .5); c, d = f(t + .25), f(t + .75)
                arm = lambda q: self.plant(6.2 - q[1], 26, 1.5 + q[0], 8)
                return add(self.pose(h=6.2, pitch=26, z=a[0], up=a[1], br=(b[0], b[1], -90), tail=(-2, 0, 0, 0, 0), l=arm(c), r=arm(d), nk=14, hd=-10, spread=12, wave=5 * go), up)
            put("cling", 6.0, lambda t: add(grip(0), {"head": [3 * S(2 * t), lk(t) * .5, 0], "body": [.4 * S(2 * t), 0, 0]}), 80)
            put("clamber", .8, lambda t: add(grip(t, 1), {"head": [0, 6 * S(t), 0]}), 32)
            print("legs too short by", round(getattr(self, "far", 0), 2)); return {}

        def plant(self, h, pitch, dz=0, spread=3):
            """arms that put the palms on the ground dz ahead of the shoulder"""
            sh = H.rot2(SH[0], SH[1] - PIV["body"][1], pitch); y = h + sh[1] - 2.6; a, b = 5.6, 5.0; d = max(1.2, min(math.hypot(dz, y), (a + b) * .99)); line = math.degrees(math.atan2(-dz, y)); a1 = line + math.degrees(math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d)))))
            kz, ky = [a * v for v in dirv(a1)]; az, ay = -math.sin(math.radians(line)) * d, -math.cos(math.radians(line)) * d; return (a1, math.degrees(math.atan2(-(az - kz), -(ay - ky))), -70, spread)

        def ball(self, t=0, pt=24, nk=(60, 72, 60), tv=(-126, -58, -30, -30, -40)):
            b = S(t); p = self.pose(h=11.5, pitch=0, z=6.5, up=3.6, a3=-100, l=(20, 80, 40, -10), spread=-4)
            p.update({"neck_1": [nk[0] + .6 * b, 0, 0], "neck_2": [nk[1], 0, 0], "head": [nk[2], 0, 0]}); p.update({f"tail_{i + 1}": [a - (.5 * b if i else 0), 0, 0] for i, a in enumerate(tv)}); p["body"] = [pt, 0, .5 * b]
            p["root@pos"] = [0, 0, 0]; low = self.low(p, [x for x in self.m.order if self.m.parts[x].cubes and x != "joey" and x[:6] != "tongue"]); p["root@pos"] = [0, -low, 0]; return p
    return Pango(sp)


def dead(mk):
    mk.put("dead", 1.0, lambda t: mk.pose(h=11, pitch=6, z=3, tail=(-10, -4, 0, 0, 0), l=(10, -30, -20), nk=10, hd=10), 1)
    return mk.A["dead"]


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    #          root of the scale ... free edge
    RAMP = {("desert", 1): [(66, 52, 38), (88, 70, 50), (110, 89, 63), (131, 108, 77), (151, 127, 93), (173, 150, 112), (198, 178, 138)],
            ("desert", 0): [(72, 58, 43), (95, 77, 56), (117, 96, 70), (138, 115, 85), (158, 134, 101), (180, 157, 121), (204, 185, 147)],
            ("forest", 1): [(46, 37, 31), (63, 51, 41), (81, 66, 51), (100, 82, 61), (119, 98, 71), (140, 117, 83), (165, 141, 100)],
            ("forest", 0): [(51, 41, 34), (69, 56, 45), (88, 71, 55), (107, 88, 66), (127, 105, 77), (148, 124, 89), (173, 149, 108)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (20, 16, 15)))
    FACE = dict(desert=[(72, 62, 58), (100, 87, 79), (127, 111, 99), (152, 135, 119), (174, 157, 139)], forest=[(96, 74, 68), (129, 102, 93), (160, 132, 119), (190, 164, 148), (214, 193, 176)])
    BELLY = dict(desert=[(150, 131, 113), (170, 150, 130), (188, 169, 148)], forest=[(196, 180, 160), (216, 202, 183), (231, 220, 204)])

    def gap(self, c, face, i, j):
        """the hide between the scales: the shade of the next row below"""
        return self.ramp[1 if rnd(i // 2, j // 2, sum(map(ord, c.key))) > .4 else 0]

    def plate(self, c, face, i, j, rw, rh, nz, young=0):
        """one scale: dark and grooved at the root, pale along the free edge; nz = 0 at its front end"""
        w, g, three = c.w, self.ramp, self.v == "forest" and c.w >= 6
        def cut(k):
            """texels missing on either side, k texels from the free edge: rounded to a point, or three points"""
            q = ((3, 2, 1, 1) if w >= 9 else (2, 1, 1) if w >= 7 else (2, 1) if w >= 5 else (1,) if w >= 3 else ()); return q[k] if k < len(q) else 0
        def there(i, k):
            e = min(i, w - 1 - i)
            if not three: return e >= cut(k)
            return k > 2 or abs(i - (w - 1) / 2) <= k + .6 or 1 <= k and e <= k - 1 or k == 2
        if face in ("top", "bottom"):
            k, e = j, min(i, w - 1 - i)
            if not there(i, k): return None
            rim = k == 0 or not there(i, k - 1) or not there(min(i, w - 1 - i) - 1, k) if e else True
            t = 5.7 if rim and k < 5 else interp([(1, 4.4), (4, 3.4), (8, 2.2), (13, 1.2)], k) - (.8 if i % 2 and k > 1 else 0) - (.5 if rim else 0)
            t += (rnd(sum(map(ord, c.key)), 5) - .5) * 1.0; return mix(g[max(0, min(6, round(t)))], (232, 214, 190), .4 * young)
        if face == "back": return g[4] if there(i, 0) else None
        if face == "front": return g[1]
        return g[3] if there(0, i if face == "west" else rw - 1 - i) else None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid") or bone[:6] == "tongue": return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; W = self.BELLY[self.v]; F_ = self.FACE[self.v]; n2 = rnd(sum(map(ord, c.key)), ord(face[0]), i // 2, j // 2)
        if r == "scale": return self.plate(c, face, i, j, rw, rh, nz)
        if r == "jscale": return self.plate(c, face, i, j, rw, rh, nz, 1)
        if r == "claw": return mix((204, 190, 160), (120, 102, 80), min(1, max(0, 1 + q[1] / 7 * -1) if q[1] < 0 else .5)) if bone[0] == "f" else (196, 182, 152)
        if r == "jeye": return (16, 12, 12)
        if r == "jface": return mix(F_[3], (232, 200, 186), .4)
        if r == "joey": return mix(self.ramp[3], (232, 200, 186), .3)
        if r in ("paw", "foot"): return F_[1 if n2 > .3 else 2] if nr[1] > -.6 else F_[2]
        side = 1 if x > 0 else -1
        if r == "leg":
            if nr[0] * side < -.4 or bone.endswith("lower") and nr[2] < -.6: return W[0 if n2 > .4 else 1]
            return self.gap(c, face, i, j)
        if r == "tail": return self.ramp[2 if (int(abs(q[2])) + (i // 2) % 2 * 2) % 4 else 4] if nr[1] < -.7 else self.gap(c, face, i, j)
        _, v = self.spine(bone, y, z)
        if v < .30 and nr[1] < .2 or v < .42 and nr[1] < -.5: return W[min(2, int(n2 * 3))]                       # bare belly with a thin fur
        return self.gap(c, face, i, j)
