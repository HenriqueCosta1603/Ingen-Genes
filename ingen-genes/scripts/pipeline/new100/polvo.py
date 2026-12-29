"""InGen Genes, living animal of the sea - octopus. Few sharp blocks. Head in polvo_head.py.
Body measured on the outlines phylopic.org f400b519 (M. Michaud, CC0), fe5e4006, 85a4f59d and f060bcc7 (public domain), only to take measurements: mantle as long as head and web together, the web reaching a quarter of the way down the arms, arms three to four times the mantle.
Two real kinds, forest = common octopus (Octopus vulgaris, warm and mild seas: mantle up to 25 cm, arms up to 1 m, 9 kg), arctic = Antarctic octopus (Pareledone, cold seas: smaller, purplish, warty).
Fact (Wikipedia; Garrett & Rosenthal 2012, Science 335:848): hunts at dusk, crabs above all; lives in a den and gathers stones and shells; swims by jets of water, mantle first, and tires quickly; both kinds have nearly the same gene for a nerve channel, but the Antarctic one edits the RNA so that it closes 14 times as fast in the cold.
Guess: exact shades. Drawn life size."""
from kit67 import *
from skin import *
from niger_head import tube
import polvo_head as KH, types
from gen_theropods61 import S, add, keyed
SP, HIP, SCALE, SHADOW, LIKE = "octopus", 9.0, .2, .34, "brachiosaurus"
SHUT = (0, .2, 0); SHUTX = .55; CUTOUT = ("cups",); DIPS = ("dive", "display", "attack", "ink", "hide", "swim"); MOODS = ("show", "dark", "plain")
SHOW = ("walk", "dive", "display", "attack"); LENS, LIFT = 40, .8; CAMS = {}
LABEL = dict(forest="comum, dos mares mornos", arctic="da Antártida", walk="anda no fundo", dive="nada a jato", display="fica pálido e se abre", attack="salta e envolve a presa")
INFO = dict(guide="forest", egg=(0x9A5A38, 0xE2C9A6), drops=[("minecraft:ink_sac", 0, 2)], pt="Polvo", en="Octopus")
AZ = (22, 67, 113, 158); ARMS = [(f"{s}{i + 1}", k * a) for i, a in enumerate(AZ) for s, k in (("l", 1), ("r", -1))]                     # name, degrees off straight ahead, + towards +x
SEG = (9, 9, 10, 10, 9, 8); RAD = (4.0, 3.3, 2.7, 2.1, 1.5, .95); RING, DROP = 4.2, 1.6                                                    # lengths and half widths of the arm bones; where they start, off the middle of the crown
FLAT = [RAD[i] * .72 + .35 for i in range(1, 6)] + [.7]                                                                                    # height of the joints of an arm that lies on the ground


def pitches(y0, H=FLAT):
    hs = [y0, *H]; return [math.degrees(math.asin(max(-1, min(1, (a - b) / l)))) for a, b, l in zip(hs, hs[1:], SEG)]


def chain(az, heads, pit):
    """bone angles of one arm: every part points along heads[i] (off az) and pit[i] (+ = down), never rolled"""
    out = [(pit[0], -(az + heads[0]), 0)]; R = ry(math.radians(heads[0])) @ rx(math.radians(pit[0]))
    for h, p in zip(heads[1:], pit[1:]):
        Q = ry(math.radians(h)) @ rx(math.radians(p)); out.append(euler(R.T @ Q)); R = Q
    return out


REST = {n: chain(a, (0,) * 6, pitches(HIP - DROP)) for n, a in ARMS}


def build(hip=HIP):
    m = D.Model(SP, .4, shadow=SHADOW)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [box("crown", (10, 5, 10), (0, .2, 0), (0, 0, 0), "torso"), box("crown2", (8, 7, 8), (0, .4, 0), (0, 45, 0), "torso", -.1), box("mouth", (3, 1, 3), (0, -3.0, 0), (0, 45, 0), "beak")])
    KH.add(m, "body", (0, 2.2, -1.2))
    m.add("mantle", "head", (0, 4.2, -3.4), (14, 0, 0), [*tube("mt", MT, "mantle", diag=3, wt=.56, wb=.6, hs=.52), box("wart1", (2, 1, 2), (3.4, 9.0, -8), (0, 20, 0), "wart"), box("wart2", (2, 1, 2), (-3.4, 9.0, -8), (0, -20, 0), "wart"), box("wart3", (2, 1, 2), (0, 9.2, -13), (0, 45, 0), "wart"), box("wart4", (2, 1, 2), (0, 8.0, -4), (0, 45, 0), "wart")])
    m.add("siphon", "head", (3.6, 1.2, -3.6), (0, 0, 0), [box("si1", (4, 4, 4), (.6, 0, -.6), (0, -60, 0), "siphon"), box("si2", (3, 3, 4), (2.6, .2, -.2), (0, -80, 0), "siphon", .05)])
    for n, az in ARMS:
        a = math.radians(az); at = (RING * math.sin(a), -DROP, RING * math.cos(a)); par = "body"
        for i, (L, r) in enumerate(zip(SEG, RAD)):
            o = min(2.0, r * .7); w, h, l = 2 * r, 2 * r * .84, L + o; q = lambda v: max(1, round(v)); c = (L + o) / 2 - o * .45; t = .05 * (i % 2) + .02 * (int(n[1]) % 2); k = f"{n}{i}"
            cube = [box(f"{k}a", (q(w), q(h * .6), q(l)), (0, 0, c), (0, 0, 0), "arm", t)]
            if i < 5: cube.append(box(f"{k}b", (q(w * .58), q(h), q(l)), (0, 0, c), (0, 0, 0), "arm", t))
            if i == 0: cube += [box(f"{k}w", (12, 1, 9), (0, .9, 4.6), (0, 0, 0), "web", t), box(f"{k}x", (9, 1, 5), (0, .7, 9.8), (0, 0, 0), "web", t)]
            if i < 5: cube.append(box(f"{k}s", (q(w * .8) + 2 - (i > 2), 1, q(l)), (0, -h / 2 - .1, c), (0, 0, 0), "cups", t))
            if n in ("l2", "r2", "l3", "r3") and i == 1: cube += [box(f"pm_{k}{j}", (2, 1, 2), (0, -h / 2 - .6, 3 + 4 * j), (0, 0, 0), "bigcup", .1) for j in (0, 1)]                 # males: a few very large suckers
            m.add(f"{n}_{i + 1}", par, at, REST[n][i], cube); par, at = f"{n}_{i + 1}", (0, 0, L)
    return m


#      z, top, bottom, half width
MT = [(-26, 3.0, -3.8, 4.0), (-23, 6.2, -6.8, 7.6), (-16.5, 8.8, -8.6, 10.2), (-9, 8.6, -8.0, 10.2), (-3, 6.4, -6.0, 8.2), (1.6, 4.4, -4.4, 6.0)]


def fit():
    m = settle(build()); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Octo(sp)


class Octo:
    def __init__(self, sp): self.sp, self.m, self.c, self.A, self.speed, self.hit = sp, fit()[0], {}, {}, {}, 0

    def put(self, name, length, pose, n=16, loop=True):
        zero = {b: [0, 0, 0] for b in self.m.order}; zero["root"] = [0, 0, 0]; zero["root@pos"] = [0, 0, 0]; bones = {}
        for i in range(n + 1):
            p = pose(i / n); sc = {b: p.pop(b) for b in [b for b in p if b.endswith("@scale")]}
            for b, v in add(zero, p).items():
                b, ch = (b[:-4], "position") if b.endswith("@pos") else (b, "rotation"); bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
            for b, v in sc.items(): bones.setdefault(b[:-6], {}).setdefault("scale", {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 3) for x in v]
        self.A[name] = {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}

    def make(self): clips(self); return {}


def arm(n, heads, pit):
    """what has to be added to the resting angles"""
    az = dict(ARMS)[n]; return {f"{n}_{i + 1}": [(v - r + 180) % 360 - 180 for v, r in zip(a, b)] for i, (a, b) in enumerate(zip(chain(az, heads, pit), REST[n]))}


def tip(az, heads, pit, k=5):
    x, z = RING * math.sin(math.radians(az)), RING * math.cos(math.radians(az))
    for L, h, p in list(zip(SEG, heads, pit))[:k]: a = math.radians(az + h); x += L * math.cos(math.radians(p)) * math.sin(a); z += L * math.cos(math.radians(p)) * math.cos(a)
    return x, z


BEND = (1, .7, .1, -.6, -1.1, -1.6)
_memo = {}


def reach(az, pit, to, side):
    """headings that bring the fifth joint over the point `to`: a swing of the whole arm and a bow in it"""
    from scipy.optimize import least_squares
    key = (az, side); f = lambda v: [a - b for a, b in zip(tip(az, [v[0] + v[1] * side * b for b in BEND], pit), to)]
    s = least_squares(f, _memo.get(key, (0, 30)), bounds=((-80, 6), (80, 95)), x_scale=20); _memo[key] = np.clip(s.x, (-79, 7), (79, 94)); return [s.x[0] + s.x[1] * side * b for b in BEND]


def clips(k):
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a)); PH = {n: ((i // 2) * 3 / 8 + (i % 2) * .5) % 1 for i, (n, a) in enumerate(ARMS)}; side = lambda n: (1 if n[0] == "l" else -1) * (1 if n[1] in "12" else -1)
    y0 = HIP - DROP; low = pitches(y0); rho = math.hypot(*tip(0, (0,) * 6, low)) * .84
    breath = lambda t, n=1, a=.05: {"mantle@scale": [1 + a * S(n * t), 1 + a * S(n * t), 1 - a * .4 * S(n * t)], "siphon": [0, 14 * S(n * t - .2), 0], "siphon@scale": [1 - .12 * S(n * t - .2)] * 3}
    root = lambda y=0, z=0: {"root@pos": [0, y, z]}

    def stand(t, up=0, r=1.0, curl=40, wave=10, lift=lambda n: 0, move=lambda n: (0, 0)):
        """on eight arms: up = how much higher the crown is, r = how far out the arms are set, curl = how the tips wind up"""
        p = root(up)
        for n, az in ARMS:
            q = lift(n); H = [h + q * w for h, w in zip(FLAT, (1.5, 4, 6.5, 7, 6, 5))]; pit = pitches(y0 + up, H); d = move(n); a = math.radians(az)
            he = reach(az, pit, (rho * r * math.sin(a) + d[0], rho * r * math.cos(a) + d[1]), side(n)); he[5] -= side(n) * curl; he[4] -= side(n) * curl * .45; w = wave * S(t + PH[n]); he[4] += w * .5; he[5] += w * 1.6
            p.update(arm(n, he, pit))
        return p

    def crawl(name, T, stroke, duty, up, lean, amp, n):
        def pose(t):
            d, l = {}, {}
            for a, _ in ARMS:
                u = (t + PH[a]) % 1
                if u < duty: d[a], l[a] = (0, stroke * (.5 - u / duty)), 0
                else: v = (u - duty) / (1 - duty); d[a], l[a] = (0, stroke * (ez(v, 0, 1) - .5)), S(v / 2)
            return add(stand(t, up + .5 * S(2 * t), .92, 30, 8, lambda a: l[a], lambda a: d[a]), {"head": [lean + 1.5 * S(2 * t), 0, 2 * S(t)], "mantle": [2.5 * S(2 * t - .15), 3 * S(t - .1), 0]}, breath(t, 2, amp))
        k.put(name, T, pose, n); k.speed[name] = stroke / (T * duty) * SCALE / 16
    crawl("walk", 1.1, 21, .62, 0, -3, .04, 32); crawl("run", .55, 26, .56, 2, 6, .06, 28); crawl("stalk", 2.6, 13, .72, -3, -6, .03, 36)

    idle_ = lambda t: add(stand(t, -.8 + .3 * S(t), .94, 55, 16), {"head": [-4 + 1.5 * S(2 * t), 5 * S(t), 0], "mantle": [2 * S(4 * t), 0, 0]})
    k.put("idle", 6.0, lambda t: add(idle_(t), breath(t, 4)), 60)
    k.put("alert", 4.0, lambda t: add(stand(t, 7, .74, 40, 10), {"head": [-14, 14 * S(t), 0], "mantle": [10 + 2 * S(3 * t), 0, 0]}, breath(t, 5)), 48)

    # den: wound up in itself, only the eyes look over the arms
    def ball(t, w=6, up=-3.6):
        p = root(up)
        for n, az in ARMS:
            s = 1 if n[0] == "l" else -1; o = 5 * S(t + PH[n]) * w / 6; H = [h + 1.0 * (int(n[1]) % 2) for h in FLAT]; pit = pitches(y0 + up, H); he = [18 * s, 62 * s, 104 * s, 142 * s, 184 * s + o, 236 * s + 2 * o]; p.update(arm(n, he, pit))
        return p
    k.put("rest", 8.0, lambda t: add(ball(t), {"head": [-6, 6 * S(t), 0], "mantle": [-4 + 1.5 * S(4 * t), 0, 0]}, breath(t, 5)), 64)
    k.put("sleep", 6.0, lambda t: add(ball(t, 1, -4.2), {"head": [-2, 0, 4], "mantle": [-8 + S(2 * t), 0, 0]}, breath(t, 2, .04)), 30)

    def trail(open_, t=0, w=6, flip=180):
        """arms in front of the crown, in a bundle; open_ = how far they stand apart"""
        p = {"root": [0, flip, 0]}
        for n, az in ARMS:
            a = math.radians(az); th = 9 + open_; W = [w * j * S(t - .09 * j + .1 * PH[n]) / 5 for j in range(6)]; he, pit = [], []
            for j in range(6): b = th * (1.15 - .22 * j); he.append(math.degrees(math.atan2(math.sin(a), .0001)) / 90 * abs(math.sin(a)) * b * 1.0 - az); pit.append(-math.cos(a) * b * .8 + W[j])
            p.update(arm(n, he, pit))
        return p
    # one jet: the mantle draws in, the arms close and shoot back; then it fills again and they open a little
    def jet(t): c = ez(t, 0, .22) * (1 - ez(t, .35, 1)); return add(trail(30 * (1 - c), t, 5), {"head": [-8, 0, 0], "mantle": [-10, 0, 0], "root@pos": [0, -1.5, 0]}, {"mantle@scale": [1.08 - .20 * c, 1.08 - .20 * c, 1 + .06 * c], "siphon@scale": [1 + .3 * c] * 3})
    k.put("dive", .9, jet, 27); k.put("swim", .9, jet, 27)

    # makes itself big: web spread like an umbrella, tips wound up, mantle high
    def brolly(t, q):
        p = root(5 * q)
        for n, az in ARMS: s = side(n); w = 3 * S(2 * t + PH[n]); p.update(arm(n, [0, 0, 6 * s * q, 24 * s * q, 60 * s * q, 110 * s * q], [low[0] * (1 - q) + (16 + w) * q, low[1] * (1 - q) + (20 + w) * q, low[2] * (1 - q) + 28 * q, low[3] * (1 - q) + 14 * q, low[4] - 10 * q, low[5] - 30 * q]))
        return p
    k.put("display", 2.0, lambda t: add(brolly(t, 1), {"head": [-16, 4 * S(t), 3 * S(t)], "mantle": [20 + 2 * S(2 * t), 0, 0]}, breath(t, 3, .08)), 40)

    # pounce: gathers itself, shoots forward with the arms wide open and shuts them over the prey
    def leap(t):
        o = ez(t, .14, .34) * (1 - ez(t, .38, .56)); shut = ez(t, .38, .56) * (1 - ez(t, .74, 1)); q = o + shut; p = root(-3 * ez(t, 0, .14) * (1 - ez(t, .14, .3)) + 7 * o + 1.5 * shut)
        for n, az in ARMS:
            f = math.cos(math.radians(az)); s = side(n); A = [6 - 18 * f, 4 - 20 * f, 2 - 16 * f, 0, -6, -10]; B = [24, 44, 62, 80, 96, 110]
            pit = [l * (1 - q) + a * o + b * shut for l, a, b in zip(low, A, B)]; p.update(arm(n, [-az * .25 * q * (abs(az) < 100), *[0] * 3, 14 * s * (1 - q), 40 * s * (1 - q)], pit))
        return add(p, {"head": [-10 * ez(t, 0, .14) * (1 - q) + 12 * q, 0, 0], "mantle": [14 * o - 8 * shut, 0, 0]}, {"mantle@scale": [1 - .12 * o] * 2 + [1 + .05 * o]})
    k.put("attack", .9, leap, 36, False); k.hit = .40

    # prey under the web; the arms pass it to the beak
    def feed(t):
        p = root(-1.5)
        for n, az in ARMS:
            u = PH[n]; w = S(3 * t + u); H = [h + 1.2 * max(0, w) * g for h, g in zip(FLAT, (1, 2, 2, 1, 1, 1))]; pit = pitches(y0 - 1.5, H); s = side(n); he = [10 * s, 50 * s + 10 * w, 100 * s + 14 * w, 140 * s + 10 * w, 170 * s, 200 * s + 20 * w]; p.update(arm(n, he, pit))
        return add(p, {"head": [-8 + 3 * S(6 * t), 5 * S(t), 0], "mantle": [6 + 2 * S(6 * t), 0, 0]}, breath(t, 5, .06))
    k.put("eat", 3.0, feed, 54)
    k.put("sniff", 4.0, lambda t: add(stand(t, -2, .98, 30, 34, lambda n: .35 * max(0, S(3 * t + PH[n])) * (n[1] in "12")), {"head": [-6, 10 * S(t), 0], "mantle": [3 * S(3 * t), 0, 0]}, breath(t, 4)), 60)       # feels into every crack with the arms
    k.put("call", 1.0, lambda t: add(stand(t, -2.5 * S(t / 2), .94, 50, 10), {"head": [-8 * S(t / 2), 0, 0]}, breath(t, 2, .10)), 30, False)
    k.put("drink", 2.0, lambda t: add(idle_(t), breath(t, 2)), 24)

    # out of its den: only the eyes and the ends of two arms
    k.put("hide", 6.0, lambda t: add(ball(t, 8, -6.5), {"head": [-22, 14 * S(t), 0], "mantle": [-26, 0, 0]}, breath(t, 4, .04)), 48)


def dead(k):
    def p(t):
        q = {"root@pos": [0, -5.0, 0]}
        for n, az in ARMS: s = side = 1 if (int(n[1]) + (n[0] == "l")) % 2 else -1; q.update(arm(n, [0, 14 * s, 34 * s, 22 * s, -10 * s, -46 * s], pitches(HIP - DROP - 5.0)))
        return add(q, {"head": [10, 0, 16], "mantle": [-24, 10, 0]}, {"mantle@scale": [1.12, .74, 1.0]})
    k.put("dead", 1.0, p, 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP; mood = None
    RAMP = {**{("forest", s): [(74, 34, 24), (102, 50, 32), (130, 68, 44), (156, 88, 58), (178, 110, 76), (200, 138, 102), (222, 170, 134)] for s in (0, 1)},
            **{("arctic", s): [(52, 28, 40), (74, 40, 54), (98, 55, 68), (122, 72, 82), (146, 92, 98), (170, 116, 118), (196, 146, 144)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (214, 170, 60)))
    BELLY = dict(forest=(236, 212, 184), arctic=(222, 196, 198))
    SHOWN = [(188, 178, 164), (204, 196, 182), (218, 211, 198), (228, 222, 211), (236, 231, 222), (242, 239, 232), (248, 246, 241)]                  # deimatic: white as chalk
    DARK = dict(forest=[(48, 14, 12), (64, 19, 15), (82, 26, 19), (100, 34, 24), (118, 44, 30), (136, 56, 38), (156, 72, 50)], arctic=[(30, 12, 26), (42, 17, 35), (54, 23, 44), (68, 31, 54), (82, 40, 64), (98, 51, 76), (116, 66, 90)])
    PLAIN = [(118, 118, 118), (146, 146, 146), (174, 174, 174), (198, 198, 198), (216, 216, 216), (232, 232, 232), (246, 246, 246)]                  # takes the colour of what it sits on

    def cols(self): return self.ramp if self.mood is None else self.SHOWN if self.mood == "show" else self.DARK[self.v] if self.mood == "dark" else self.PLAIN

    def skin(self, t, x, y, z, i, j, c, face, big=5.0):
        """patches divided by darker grooves, pale spots in them; the colour cells show as single dots"""
        R = self.cols(); a = vnoise(x, y, z, big, 3); b = vnoise(x + 40, y, z, big * .5, 5); net = abs(a - .5); amp = .5 if self.mood == "show" else 1.6 if self.mood == "plain" else 1.0
        t += amp * (-1.3 if net < .045 else .9 if b > .70 else 0) + amp * (a - .5) * 1.6; r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j)
        t += amp * (.8 if r > .95 else -.9 if r < .07 else 0)
        return R[max(0, min(6, round(t)))]

    def under(self, n):
        if self.mood == "plain": return mul((226, 226, 226), .92 + .1 * n)
        return mul(self.BELLY[self.v] if self.mood != "dark" else mix(self.BELLY[self.v], self.DARK[self.v][5], .35), .92 + .1 * n)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if bone in ("head", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r == "beak": return (34, 24, 22)
        if r in ("cups", "bigcup"):
            if r == "bigcup": return (250, 236, 214) if face != "bottom" else (190, 140, 120)
            along = round(-q[2] + 40)                                                                                                       # two rows of suckers: the rim is notched between them
            if face in ("east", "west", "front", "back"): return mul(self.under(n), .96) if along % 3 else None
            edge = i in (0, rw - 1)
            if edge: return mul(self.under(n), 1.02) if along % 3 else None
            if face == "top": return self.under(n)
            hole = along % 3 == 1 and (i == 1 or i == rw - 2) and rw > 3
            return (150, 98, 86) if hole and self.mood != "plain" else mul(self.under(n), 1.04 if along % 3 else .84)
        if r == "siphon": return (58, 34, 34) if c.key == "si2" and face == "front" and 0 < i < rw - 1 and 0 < j < rh - 1 else self.skin(4.0, x, y, z, i, j, c, face)
        if r == "wart": return self.skin(5.6 if self.mood is None else 5.0, x, y, z, i, j, c, face)
        if r == "mantle":
            v = (y - self.MID(z)) / 8; t = interp([(-1, 5.2), (-.4, 4.2), (.2, 3.0), (1, 2.3)], v); return self.skin(t, x, y, z, i, j, c, face, 6.0)
        if r == "torso": return self.under(n) if nr[1] < -.6 else self.skin(3.0, x, y, z, i, j, c, face)
        if r == "web":
            if nr[1] < -.4: return mul(self.under(n), .94)
            if self.mood == "show" and (face in ("front", "back", "east", "west")): return (70, 34, 30)                                    # dark rim round the pale web
            return self.skin(3.2, x, y, z, i, j, c, face)
        # arms: dark above, paler to the sides
        if nr[1] < -.6: return self.under(n)
        s = int(bone[-1]); L = sum(SEG[:s - 1]) - q[2]; bar = (L / 6.0) % 1 < .42                                                          # faint bars across the arms
        t = 2.6 + .12 * s + (.7 if nr[1] < .5 else 0) - (.8 if bar and self.mood != "show" else 0); return self.skin(t, x, y, z, i, j, c, face, 4.0)

    @staticmethod
    def MID(z): return 14.5 + .25 * max(0, -z - 4)
