"""InGen Genes, living animal of the savanna - kangaroos. Head in canguru_head.py.
Body measured on the outlines phylopic.org 624e3d80 (M. Scroggie, hopping) and b1619eda (belly view), both CC0, only to take measurements; 56 model pixels = 1 m (female 1.0 m head and body, tail 76 cm, 1.2 m tall at ease; males a third larger).
Bones of the hind leg: Biewener & co (PMC2408984), femur 80 M^.32, tibia 92 M^.42, metatarsal 40 M^.37 mm; at 35 kg 25, 41 and 15 cm.
Two real species: forest = eastern grey (Macropus giganteus: grassland with bush and savanna; grey-brown, both sexes alike, black tail tip), desert = red kangaroo (Osphranter rufus: open dry land; male rust red, female blue-grey, pale limbs, light tail tip).
Fact (Wikipedia, Red kangaroo, Eastern grey kangaroo; UNSW Fowlers Gap guide): males 1.5 m tall on average, 55-90 kg, females 18-40 kg; cruise by hopping, slow walk on five props (hands, tail, feet); reds hop with the back nearly level; lick their forearms
to cool; males box standing on the tail and kick with both feet; the young leaves the pouch for good at 235 days. Guess: exact shades, alarm stamp drawn from general knowledge."""
from kit67 import *
from skin import *
import canguru_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "kangaroo", 30.0, .2857, .4, True, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = -.28; CUTOUT = ("ear",)
SHOW = ("spar", "run", "walk", "lick"); LENS, LIFT = 44, 1.0; ROOM = 4; SHEET = dict(cam=[-9.4, -8.2, 3.6], target=[0, .15, 1.9], lens=42); PHOTO = ("idle", 0, dict(lens=32, target=[0, .1, 2.35])); CAMS = {"spar": dict(lens=32, target=[0, .3, 2.55]), "run": dict(lens=34, target=[0, .1, 2.6])}
LABEL = dict(forest="cinza do leste, da savana", desert="vermelho, do deserto", walk="anda com cinco apoios", run="pula", spar="boxe entre machos", lick="lambe o braço para se refrescar", attack="coice com os dois pés", call="bate o pé: perigo", eat="pasta")
INFO = dict(guide="desert", egg=(0xA8572F, 0xD9C7AE), drops=[("minecraft:leather", 0, 2)], pt="Canguru", en="Kangaroo")
CYCLE = dict(walk=(1.15, 1, .6, .1, .01, 1, 1, 20, None), run=(.45, 1, .3, .1, .01, 1, 1, 20, None), t=1.0, w=5, fight="kick")
FE, TI, ME = 14.0, 23.0, 13.0
# z, y, up, down, half width
ST = dict(t1=(-6, 29.4, 4.4, 4.9, 3.7), h0=(-1.5, 30, 6.8, 7.4, 5.4), h1=(5, 30.4, 7.6, 9.0, 6.6), b1=(12, 30.2, 6.8, 8.4, 6.3), b2=(19, 29.8, 5.6, 6.6, 5.3), b3=(25, 29.6, 4.7, 5.0, 4.4), b4=(29.6, 30.6, 3.5, 3.7, 3.0))
NK = dict(n0=(26.6, 30.4, 4.0, 4.6, 3.7), n1=(32.4, 35, 3.0, 3.4, 2.8), n2=(36.6, 39, 2.7, 2.9, 2.5))
PIV = dict(body=(0, 30.0), neck_1=(26.6, 30.4), neck_2=(32.4, 35), head=(36.6, 39.4), tail_1=(-4.6, 29.2))
TR, TL = (4.0, 3.3, 2.7, 2.2, 1.6, .9), 8.5
SH = (26.0, 27.0)


def build(hip=HIP):
    m = D.Model(SP, .9, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, **{**dict(wt=.6, wb=.64, hs=.62, diag=3, tuck=True, o=(.6, .6)), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*seg("body", "rump", "t1", "h0", "torso"), *seg("body", "hip", "h0", "h1", "torso"), *seg("body", "belly", "h1", "b1", "torso"), *seg("body", "mid", "b1", "b2", "torso"), *seg("body", "chest", "b2", "b3", "torso"), *seg("body", "breast", "b3", "b4", "torso", o=(.6, 0), diag=1, wb=.8),
        *pair("pm_pec", (3, 5, 6), (2.7, -2.0, 24.6), (8, 0, 10), "torso"), box("pf_lip", (7, 1, 2), (0, -8.9, 11.6), (-34, 0, 0), "pouch")])
    m.add("joey", "body", (0, -8.4, 11.4), (28, 0, 0), fine([*tube_("jh", [(-3, 2.6, -3.0, 2.8), (1, 3.6, -3.4, 3.4), (5, 3.2, -3.0, 3.0)], (0, 0)), *tube_("jm", [(4.6, 2.4, -2.7, 2.2), (9.6, .8, -2.2, 1.5)], (0, 0)), box("pf_jn", (2, 1, 1), (0, .3, 9.6), (0, 0, 0), "joey"),
        *pair("pf_jeye", (1, 2, 2), (2.95, .9, 4.4), (0, -10, 0), "jeye"), *pair("pf_jear", (3, 7, 1), (2.9, 6.0, -.6), (-14, 30, -20), "jear"), *pair("pf_jpaw", (2, 2, 4), (2.6, -3.6, 5.0), (30, 0, 0), "jpaw")], 2, (0, -1.4, .6)))
    bone("neck_1", "body", seg("neck_1", "nk0", "n0", "n1", "neck", diag=1, wb=.8, hs=.76))
    bone("neck_2", "neck_1", seg("neck_2", "nk1", "n1", "n2", "neck", diag=1, hs=.8))
    A, B = PIV["neck_2"], PIV["head"]; KH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 6)
    for i in range(5):
        a, b = TR[i], TR[i + 1]; c = loft(f"tl{i}", (0, 0), (-TL, 0), (a, a, a * .92), (b, b, b * .92), "tail", wt=.6, wb=.6, hs=.62, diag=3 if i < 3 else 0, o=(.9 if i else 0, .3))
        if i > 2: c = [box(f"tl{i}", (4, 4, 10) if i == 3 else (3, 3, 9), (0, 0, -TL / 2 + .1), (0, 0, 0), "tail", -.1 if i == 3 else -.2)]
        if i: m.add(f"tail_{i + 1}", f"tail_{i}", (0, 0, -TL), (0, 0, 0), c)
        else: bone("tail_1", "body", c)
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def tube_(key, S, org):
    out = []
    for i, ((za, ta, ba, wa), (zb, tb, bb, wb)) in enumerate(zip(S, S[1:])): ya, yb = (ta + ba) / 2, (tb + bb) / 2; out += loft(f"pf_{key}{i}", (za, ya), (zb, yb), (ta - ya, ya - ba, wa), (tb - yb, yb - bb, wb), "joey", o=(.4, .4), wt=.62, wb=.8, hs=.66, diag=1)
    return out


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 4.0, SH[1], SH[0]), (24, 0, 0), [*loft(f"{p}_arm", (0, 1.6), (0, -8), (2.4, 2.6, 1.7), (1.5, 1.5, 1.2), "arm", limb=True, o=(.4, .5), hs=.7), *([] if s == "x" else [box(f"pm_{p}_bic", (3, 6, 4), (k * .5, -3.0, .4), (0, 0, 0), "arm")])])
    m.add(f"{p}_lower", f"{p}_upper", (0, -8, 0), (-40, 0, 0), [*loft(f"{p}_for", (0, .4), (0, -9.5), (1.6, 1.6, 1.4), (1.0, 1.0, 1.0), "arm", limb=True, o=(.3, .3), hs=.7), box(f"pm_{p}_fom", (3, 5, 4), (k * .3, -2.6, 0), (0, 0, 0), "arm", .06)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.5, 0), (6, 0, 0), [box(f"{p}_paw", (3, 3, 2), (0, -1.3, 0), (0, 0, 0), "paw", .1), *[box(f"{p}_cl{n}", (1, 3, 1), (x, -3.6, .2), (-8, 0, 0), "claw", -.12) for n, x in enumerate((-1.1, 0, 1.1))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 4.6, hip, 0), (-52, 0, 0), [*loft(f"{p}_th", (0, 3.8), (0, -5), (4.6, 4.6, 2.9), (6.0, 5.6, 3.3), "leg", limb=True, o=(0, .3), hs=.72, wt=.7, wb=.7, diag=3, inner=-k), *loft(f"{p}_kn", (0, -5), (0, -13.8), (6.0, 5.6, 3.3), (2.9, 2.9, 2.3), "leg", limb=True, o=(.3, .3), hs=.72, wt=.7, wb=.7, diag=3, inner=-k)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -FE, 0), (90, 0, 0), [*loft(f"{p}_ca", (0, 1.4), (0, -10), (2.7, 3.5, 2.1), (1.8, 2.0, 1.6), "leg", limb=True, o=(.2, .4), hs=.8, diag=3, inner=-k), *loft(f"{p}_sh", (0, -10), (0, -TI), (1.9, 2.0, 1.6), (1.2, 1.6, 1.2), "leg", limb=True, o=(.4, .8), hs=.7)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -TI, 0), (-128, 0, 0), [box(f"{p}_met", (3, 14, 3), (0, -6.4, .1), (0, 0, 0), "foot"), box(f"{p}_heel", (3, 3, 3), (0, .6, -.3), (0, 0, 0), "foot", -.15)])
    m.add(f"{p}_toe", f"{p}_foot", (0, -ME, 0), (0, 0, 0), [box(f"{p}_t4", (2, 6, 3), (-.2 * k, -2.6, .05), (0, 0, 0), "foot", .08), box(f"{p}_c4", (2, 3, 2), (-.2 * k, -6.4, -.1), (0, 0, 0), "claw", -.2), box(f"{p}_t5", (1, 4, 2), (1.5 * k, -1.8, -.2), (0, 0, 0), "foot"), box(f"{p}_c5", (1, 2, 1), (1.5 * k, -4.4, -.3), (0, 0, 0), "claw", -.1), box(f"{p}_t2", (1, 3, 1), (-1.5 * k, -1.2, -.3), (0, 0, 0), "foot")])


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
    ears = lambda a=0, b=None: {"l_ear": [0, -a, 0], "r_ear": [0, a if b is None else b, 0]}
    SOLE = 1.5                                                                                       # height of the joints of a flat foot

    class Roo(H.Maker):
        def leg(self, n, h, z, up=0, a3=-90, a4=-90, roll=0):
            """hind leg from the height of the hip, the place of the ball of the foot (ahead of the hip) and the world angles of foot and toes (-90 = flat, 0 = hanging)"""
            r = [self.m.parts[f"{n}_{b}"].rot[0] for b in ("upper", "lower", "foot", "toe")]; dz, dy = dirv(a3); az, ay = z - ME * dz, SOLE + up - ME * dy - h
            d = math.hypot(az, ay); top = (FE + TI) * .992
            if d > top: self.far = max(getattr(self, "far", 0), d - top); az, ay, d = az * top / d, ay * top / d, top
            line = math.degrees(math.atan2(-az, -ay)); d = max(d, TI - FE + .4); a1 = line - math.degrees(math.acos(max(-1, min(1, (FE ** 2 + d * d - TI ** 2) / (2 * FE * d)))))
            kz, ky = [FE * v for v in dirv(a1)]; a2 = math.degrees(math.atan2(-(az - kz), -(ay - ky))); a = (a1, a2, a3, a4)
            return {f"{n}_{b}": [a[i] - (a[i - 1] if i else 0) - r[i], 0, roll if i == 0 else 0] for i, b in enumerate(("upper", "lower", "foot", "toe"))}

        def tl(self, h, pitch, elev, y=0, wave=0, floor=True):
            """tail by the angles its joints would like to have (above the horizon, pointing back); where the ground is in the way it lies on it"""
            z, Y = H.rot2(PIV["tail_1"][0], PIV["tail_1"][1] - 30.0, pitch); Y += h; p = {}; e0 = pitch
            for i, e in enumerate(elev):
                low = TR[i + 1] + .15
                if floor and Y + TL * math.sin(math.radians(e)) < low: e = math.degrees(math.asin(max(-1, min(1, (low - Y) / TL))))
                Y += TL * math.sin(math.radians(e)); p[f"tail_{i + 1}"] = [e - e0, y / 5 + wave * S(-.12 * i) / 5, 0]; e0 = e
            return p

        def arms(self, pitch, l, r=None):
            p = {}
            for n, a, k in (("fl", l, 1), ("fr", r or l, -1)):
                sh = self.shoulder(pitch, self.legs[n]); q = fore_world(self.legs[n], *a[:3], roll=k * (a[3] if len(a) > 3 else 0)); q[n + "_upper@pos"] = [0, sh[1], -sh[0]]; p.update(q)
            return p

        def look(self, pitch, nk=0, hd=0, y=0, hy=0, roll=0): return self.neck(nk - pitch, hd - nk, y, hy, roll)

        def pose(self, h, pitch, z, tail, l, r=None, nk=0, hd=0, up=0, a3=-90, a4=-90, br=None, y=0, hy=0, roll=0, ty=0, wave=0, spread=3):
            """everything at once: height of the hip, pitch of the trunk (+ nose down), feet, tail, arms (world angles), neck and head (turned from the model's own bearing)"""
            f = lambda n, a, k: self.leg(n, h, *a, roll=k * spread)
            a = (z, up, a3, a4); return add(H.root(h - 30.0 - (self.H - 30.0)), {"body": [pitch, 0, 0]}, f("bl", a, -1), f("br", br or a, 1), self.tl(h, pitch, tail, ty, wave), self.arms(pitch, l, r), self.look(pitch, nk, hd, y, hy, roll))

        # ---- postures
        REST = dict(h=31, pitch=-50, z=10, tail=(-66, -72, -64, -20, 0), l=(-6, -84, -20, 4), nk=-14, hd=4)
        def ease(self, **k): return self.pose(**{**self.REST, **k})
        def tall(self, **k): return self.pose(**{**dict(h=40, pitch=-70, z=9, tail=(-78, -80, -76, -60, -30), l=(6, -40, 0, 4), nk=-20, hd=2, a3=-66), **k})
        def crawl(self, **k): return self.pose(**{**dict(h=24, pitch=14, z=16, tail=(-48, -62, -50, -14, 0), l=(4, -14, -60), nk=20, hd=20), **k})

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(ears(), {"joey": [0, 0, 0]}); super().put(name, length, lambda t: add(zero, pose(t)), n, loop)

        def ground(self, pose, names):
            """how high these bones are above the ground in that pose"""
            return self.low({**pose, "root@pos": pose["root@pos"]}, names)

        def plant(self, h, pitch, dz=0, spread=3):
            """arms that put the palms on the ground dz ahead of the shoulder: solved like the hind leg, elbow back"""
            sh = H.rot2(SH[0], SH[1] - 30.0, pitch); y = h + sh[1] - 1.9; d = min(math.hypot(dz, y), 17.3); line = math.degrees(math.atan2(-dz, -(-y))); a1 = line + math.degrees(math.acos((64 + d * d - 90.25) / (16 * d)))
            kz, ky = [8 * v for v in dirv(a1)]; az, ay = -math.sin(math.radians(line)) * d, -math.cos(math.radians(line)) * d; a2 = math.degrees(math.atan2(-(az - kz), -(ay - ky)))
            return (a1, a2, -74, spread)

        def make(self):
            put, S_ = self.put, S; P = self.ease; B = lambda t: .5 * S(t)
            # ---- hop: both feet together; the trunk flies on a parabola, tail and trunk nod against the legs
            T, duty, trav = .46, .32, 38.0

            def key(t, K):
                """smooth closed curve through (time, values)"""
                t %= 1; K = [(a, np.array(v, float)) for a, v in K]; n = len(K); K = [(K[(i % n)][0] + (i // n), K[i % n][1]) for i in range(-2, n + 3)]
                for i in range(1, len(K) - 2):
                    (t0, p0), (t1, p1), (t2, p2), (t3, p3) = K[i - 1:i + 3]
                    if t1 <= t <= t2: u = (t - t1) / (t2 - t1); m1, m2 = (p2 - p0) / (t2 - t0) * (t2 - t1), (p3 - p1) / (t3 - t1) * (t2 - t1); return (2 * u ** 3 - 3 * u * u + 1) * p1 + (u ** 3 - 2 * u * u + u) * m1 + (3 * u * u - 2 * u ** 3) * p2 + (u ** 3 - u * u) * m2
            #  ball of the foot ahead of the hip, its height, foot angle, toe angle
            FT = [(0, (19, 0, -74, -84)), (.10, (7.1, 0, -78, -90)), (.21, (-5.9, 0, -56, -90)), (.32, (-19, 0, -22, -66)), (.42, (-24, 5, 14, 10)), (.56, (-13, 9, 0, 8)), (.72, (7, 9, -40, -30)), (.88, (19, 4, -70, -66))]

            def hop(t):
                t %= 1; z, up, a3, a4 = key(t, FT)
                if t < duty: z, up = 19 - trav * t / duty, 0                                             # planted
                h = 35.5 - 4.2 * math.sin(math.pi * t / duty) if t < duty else 35.5 + 6.8 * math.sin(math.pi * (t - duty) / (1 - duty))
                s = math.cos(2 * math.pi * (t - .30)); pt = -17 + 7 * s; e = [-14 - 13 * math.cos(2 * math.pi * (t - .20 - .05 * i)) + g for i, g in enumerate((0, 2, 8, 14, 18))]
                return self.pose(h, pt, z, e, (14 + 9 * s, -84 + 8 * s, -40, 2), nk=-6 - 2 * s, hd=2 - 2 * s, up=max(0, up), a3=a3, a4=a4)
            put("run", T, hop, 24); self.speed["run"] = trav / duty * self.px / T
            # ---- slow walk on five props: hands and tail carry the hindquarters while both feet swing, then the feet carry the rest
            T, duty, trav = 1.15, .62, 24.0; v = trav / duty; off = .50                                    # hands touch down later than the feet

            def amble(t):
                t %= 1; f = t
                if f < duty: z, up, a3, a4 = 24 - trav * f / duty, 0, -90 + 40 * ez(f / duty, .72, 1), -90
                else: k = (f - duty) / (1 - duty); q = k * k * (3 - 2 * k); z, up, a3, a4 = trav * q, 4.5 * math.sin(math.pi * k), -50 - 40 * q, -90 + 26 * math.sin(math.pi * k)
                hv = math.exp(-((((t - .81 + .5) % 1) - .5) / .16) ** 2); h, pt = 24.5 + 3.0 * hv, 13 + 5 * hv
                g = (t - off) % 1; dh = .62
                if g < dh: hz, hu = 8 - v * g, 0
                else: k = (g - dh) / (1 - dh); q = k * k * (3 - 2 * k); hz, hu = 8 - v * dh + v * dh * q, 5 * math.sin(math.pi * k)
                a = self.plant(h - hu, pt, hz, 5)
                return self.pose(h, pt, z, (-46 - 8 * hv, -62 - 4 * hv, -52, -16, 0), a, nk=14 - 4 * hv, hd=14 - 2 * hv, up=up, a3=a3, a4=a4, spread=8)
            put("walk", T, amble, 36); self.speed["walk"] = v * self.px / T
            # ---- at ease
            lk = lambda t, a=30: a * (ez(t, .10, .16) - 2 * ez(t, .36, .43) + ez(t, .66, .72))
            fl = lambda t, a: 24 * math.exp(-((t - a) / .012) ** 2)
            put("idle", 6.0, lambda t: add(P(pitch=-50 + B(3 * t), y=lk(t) * .4, hy=lk(t) * .6, wave=5 * S(2 * t), l=(-6 + B(3 * t), -84, -20, 4)), ears(fl(t, .2) + fl(t, .5), -fl(t, .3) - fl(t, .8)), {"joey": [4 * S(2 * t), 14 * S(t), 0]}), 90)
            put("alert", 4.0, lambda t: add(self.tall(pitch=-70 + B(3 * t), y=lk(t) * .4, hy=lk(t) * .7), ears(-14, 14)), 70)
            put("display", 2.4, lambda t: self.tall(h=43, pitch=-80 + 2 * S(t), a3=-52, l=(-10 + 6 * S(t), -58 + 8 * S(t + .2), -10, 14), r=(-4 - 6 * S(t), -50 - 8 * S(t + .2), -10, 14), nk=-34, hd=-10, ty=6 * S(t)), 40)
            # ---- alarm: both feet strike the ground, twice
            st = lambda t: sum(math.sin(math.pi * (t - a) / .22) if a < t < a + .22 else 0 for a in (.08, .40))
            put("call", 1.2, lambda t: add(self.tall(h=38 + 5 * st(t), up=6 * st(t), a3=-66 + 40 * st(t), a4=-90 + 40 * st(t)), ears(-16, 16)), 48, False)
            # ---- grazing on hands and feet, then up again to chew with the grass in its hands
            def graze(d=0, gap=.5, h=22, pt=20):
                a = self.plant(h, pt, 2 + d, 8); q = dict(h=h, pitch=pt, l=a, z=19, tail=(-48, -62, -50, -14, 0))
                for nk in range(20, 120, 2):
                    p = self.crawl(**q, nk=nk, hd=max(38, nk * .62))
                    if self.ground(p, ("head", "jaw")) <= gap: return p
                raise SystemExit("mouth does not reach the ground")
            g0 = graze(); mixp = lambda a, b, k: {x: [(1 - k) * u + k * w for u, w in zip(a.get(x, [0, 0, 0]), b.get(x, [0, 0, 0]))] for x in {*a, *b}}
            munch = lambda t: P(pitch=-44, h=30, l=(-34, -122 + 3 * S(6 * t), -60, -6), nk=2, hd=20)

            def eat(t):
                k = ez(t, .50, .60) - ez(t, .92, 1); nib = S(10 * t) if t < .5 else 0
                return add(mixp(g0, munch(t), k), {"head": [2.5 * nib, 3 * S(3 * t) * (1 - k), 0]}, jaw(5 + 5 * nib if t < .5 else 6 * max(0, S(16 * t)) * k))
            put("eat", 7.0, eat, 180); d0 = graze(0, -.6, 21, 21)
            put("drink", 3.0, lambda t: add(d0, {"head": [1.2 * S(6 * t), 0, 0]}, jaw(5 + 4 * S(6 * t))), 48)
            # ---- cooling: licks one forearm, then the other
            def lick(t):
                s = 1 if t < .5 else -1; k = ez(t % .5, .03, .09) - ez(t % .5, .41, .47); w = S(8 * t); on = (-6 - 52 * k, -84 - 34 * k - 6 * w * k, -20 - 60 * k, 4 - 16 * k); off_ = (-6 - 14 * k, -84 - 6 * k, -20, 4)
                return add(P(l=on if s > 0 else off_, r=off_ if s > 0 else on, nk=-14 + 26 * k, hd=4 + (34 + 7 * w) * k, y=-3 * s * k, hy=-8 * s * k), jaw((8 + 4 * w) * k))
            put("lick", 6.0, lick, 150)
            # ---- kick: rears back on the tail and strikes with both feet
            K = [(0, (31, -50, 10, 0, -90, -90)), (.18, (37, -76, 7, 0, -70, -90)), (.34, (40, -96, 21, 22, -100, -100)), (.46, (40, -104, 39, 38, -146, -140)), (.54, (40, -104, 40, 38, -148, -150)), (.68, (39, -92, 20, 16, -100, -96)), (.82, (34, -62, 10, 0, -84, -90)), (1, (31, -50, 10, 0, -90, -90))]
            fk = keyed([(a, {"v": list(b[:3]), "w": list(b[3:])}) for a, b in K])

            def kick(t):
                q = fk(t); h, pt, z = q["v"]; up, a3, a4 = q["w"]; k = ez(t, .1, .34) - ez(t, .6, .9)
                return self.pose(h, pt, z, (-66 - 12 * k, -72 - 8 * k, -64 - 12 * k, -20 - 40 * k, -20 * k), (-6 - 40 * k, -84, -20, 10 * k), nk=-14 - 20 * k, hd=4 - 6 * k, up=max(0, up), a3=a3, a4=a4)
            put("attack", .9, kick, 36, False); self.hit = .45
            # ---- boxing, 5 s: blows with both hands, a clinch, a kick, and again
            def box_(t):
                if .60 < t < .78: k = (t - .60) / .18; a = kick(k); w = ez(k, 0, .15) - ez(k, .85, 1)
                else: a, w = None, 0
                s = 10 * t; j = lambda o: max(0, S(s + o)) ** 2; c = ez(t, .34, .40) - ez(t, .54, .60)
                arm = lambda o: (-34 - 34 * j(o) - 20 * c, -112 + 30 * j(o) + 26 * c + 4 * S(3 * s) * c, -70 + 10 * j(o), 8)
                b = self.tall(h=39 + S(2 * s) * .8, pitch=-72 + 3 * S(s) + 4 * c, l=arm(0), r=arm(.5), nk=-44 + 8 * c, hd=-26 + 6 * S(s), roll=5 * S(s), hy=10 * S(s + .2) * (1 - c), ty=6 * S(s / 2), a3=-60)
                return mixp(b, a, w) if a else b
            put("spar", 5.0, box_, 200)
            # ---- lies on its side, propped on an elbow; asleep the head goes down too
            put("rest", 8.0, lambda t: self.lounge(t, lk(t)), 90)
            put("sleep", 6.0, lambda t: self.lounge(2 * t, 0, True), 30)
            print("legs too short by", round(getattr(self, "far", 0), 2)); return {}

        def lounge(self, t, y=0, asleep=False):
            b = .6 * S(4 * t); p = self.pose(30, -18, 26, (0,) * 5, (-46, -100, -90, -14), (-30, -62, -40, 6), up=10, a3=-60, a4=-60, spread=-3)
            p = add(p, self.leg("br", 30, 20, 14, -56, -60, roll=2)); p.update(self.tl(30, -18, (-22, -6, 10, 22, 30), -14, 0, False))
            for b_, v in self.leg("br", 30, 20, 14, -56, -60, roll=2).items(): p[b_] = v
            p = add({k: v for k, v in p.items() if k != "root@pos"}, {"root": [0, 0, -84], "root@pos": [30, 4.3 + .12 * b, 0]}); p.update(self.neck(18, 10, 14, 7))
            if asleep: return p
            p.update({"neck_1": [14, -30, 34], "neck_2": [4, -26, 30]}); R = H.BA.world(self.m, "neck_2", {k: v for k, v in p.items() if "@" not in k}, {"root": p["root@pos"]})[0]
            M = R.T @ D.Model._rot(6 + 2 * S(3 * t), y - 10, 0)                                              # the head is held level whatever the neck does
            p["head"] = [math.degrees(math.atan2(M[2, 1], M[2, 2])) - self.m.parts["head"].rot[0], -math.degrees(math.asin(max(-1, min(1, M[2, 0])))), math.degrees(math.atan2(M[1, 0], M[0, 0]))]; return p
    return Roo(sp)


def dead(mk):
    mk.put("dead", 1.0, lambda t: mk.pose(30, -10, 8, (-4, -8, -8, -4, 0), (10, -30, -20), nk=6, hd=10, up=4, a3=-50, a4=-40), 1)
    return mk.A["dead"]


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(66, 57, 51), (86, 75, 67), (106, 94, 84), (126, 113, 101), (147, 133, 120), (170, 156, 141), (194, 181, 165)],
            ("forest", 0): [(72, 63, 57), (93, 82, 74), (114, 102, 92), (134, 121, 110), (155, 142, 129), (177, 164, 150), (199, 187, 173)],
            ("desert", 1): [(110, 50, 30), (138, 66, 40), (163, 82, 50), (183, 99, 63), (200, 120, 82), (214, 148, 112), (226, 180, 150)],
            ("desert", 0): [(84, 80, 84), (104, 100, 104), (124, 120, 124), (144, 139, 142), (163, 157, 158), (182, 175, 173), (201, 194, 189)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (92, 58, 36))); WHITE = dict(forest=(214, 205, 191), desert=(236, 224, 207))
    TONE = [(0, 6), (.22, 5.6), (.40, 4.6), (.62, 3.7), (.85, 3.0), (1, 2.5)]

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "l_ear", "r_ear"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; W = self.WHITE[self.v]; g = self.ramp
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); red = self.v == "desert"; DK = (52, 44, 40)
        if r == "claw": return mix((40, 35, 33), (92, 82, 74), min(1, max(0, -q[1] / 8)))
        if r == "joey": return (44, 36, 36) if c.key == "pf_jn" else mix(g[4], g[5], rnd(i, j, 3)) if c.key.startswith("pf_jh") else mix(g[4], W, .35)
        if r == "jeye": return (20, 14, 13) if (i, j) != (0, 0) else (220, 214, 206)
        if r == "jear": return (212, 166, 150) if face == "front" and i == 1 else g[4]
        if r == "jpaw": return g[3]
        if r == "pouch": return mix(W, (190, 140, 122), .45)
        if r == "tail":
            d = (int(bone[-1]) - 1) * TL + abs(q[2]); u = nr[1]
            if not red and d > 31 + rnd(i // 2, j // 2) * 3: return mix((40, 35, 33), g[1], .15)
            t = interp([(-1, 5.2), (0, 4.1), (1, 3.0)], u) + (interp([(24, 0), (42, 1.6)], d) if red else interp([(20, 0), (32, -1.2)], d)); return mix(T(t), W, .35 if red and u < -.4 else 0)
        if r == "paw": return mix(DK, T(2), .25) if not red else mix(T(4), DK, .35 if -q[1] > 1 else .1)
        if r == "foot":
            k = (13 if bone.endswith("toe") else 0) - q[1]; d = interp([(6, 0), (17, .75)], k)
            return mix(DK, (120, 100, 88), .3) if nr[1] < -.6 else mix(mix(T(4.4), W, .5 if red else .1), DK, d)
        if r == "arm":
            k = (8 if bone.endswith("lower") else 0) - q[1]
            return mix(T(interp([(0, 3.6), (8, 4.2), (17, 3.4 if not red else 5.2)], k)), W, interp([(4, 0), (12, .5)], k)) if red else mix(T(interp([(0, 3.4), (17, 2.6)], k)), DK, interp([(10, 0), (17, .5)], k))
        if r == "leg":
            if nr[0] * side < -.5: return mix(W, T(5), .4)
            if bone.endswith("upper"): return T(interp([(-13, 4.3), (-4, 3.8), (4, 3.2)], q[1] * -1))
            return mix(T(4.4), W, interp([(0, 0), (20, .45 if red else .12)], -q[1]))
        z_, v = self.spine(bone, y, z); v = max(0, min(1, v)); under = max(0, -nr[1])
        if v < .17 or r == "torso" and v < .27 and under > .5: return mix(W, T(6), .25)
        return T(interp(self.TONE, v), .8)
