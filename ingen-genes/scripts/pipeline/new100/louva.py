"""InGen Genes, living animal of the reef - mantis shrimps. Few sharp blocks. Head in louva_head.py.
Body measured on the outlines phylopic.org da459264 (side) and 9ab896a7 (Squilla, from above), both CC0, only to take measurements: the shield covers the front quarter, eight free rings and a tail fan follow, highest in the middle.
Two real kinds, forest = peacock mantis shrimp (Odontodactylus scyllarus: 3-18 cm, green, orange legs, leopard spots on the sides of the shield, club red), desert slot = purple spot mantis shrimp (Gonodactylus smithii: up to 9 cm, dark green,
yellow paddles, a purple spot with a white ring on the inside of each arm that it shows when it threatens).
Fact (Wikipedia; ADW; Patek & Caldwell 2005; Green & Patek 2015): the club hits at more than 80 km/h with up to 1500 N, and the bubble that collapses behind it hits again; breaks snails, crabs and aquarium glass; U-shaped burrow in loose ground by the reef, 3-40 m;
fights for a burrow are blows on the rolled-up tail shield, and whoever strikes more often wins. Guess: exact shades; females browner. Drawn three times life size."""
from kit67 import *
from skin import *
from niger_head import tube
import louva_head as KH
from gen_theropods61 import S, add, keyed
SP, HIP, SCALE, SHADOW, LIKE = "mantis_shrimp", 8.0, .18, .13, "brachiosaurus"
SHUT = (0, 0, 0); CUTOUT = ("scale", "flap", "uro", "tel"); DIPS = ("lurk", "hide", "swim", "dive")
SHOW = ("walk", "attack", "display", "coil"); LENS, LIFT = 40, .8; CAMS = {}
LABEL = dict(forest="pavão", desert="de mancha roxa", walk="anda no fundo", attack="soco", display="mostra as manchas e ameaça", coil="escudo de cauda", lurk="espia da toca", swim="nada")
INFO = dict(guide="forest", egg=(0x2E8A62, 0xE8602C), drops=[("minecraft:prismarine_crystals", 0, 1)], pt="Camarão-louva-a-deus", en="Mantis Shrimp")
PZ = 4.0                                                                                                   # z of the middle of the body bone
CAR = [(1.0, 13.0, 5.4, 5.0), (6, 13.2, 4.8, 5.3), (12, 12.6, 5.2, 4.7), (17.6, 11.0, 6.6, 3.4)]              # shield: z, top, bottom, half width
RING = [(1.4, 3.4, 12.8, 5.4, 4.7), (-1.8, 3.4, 13.4, 5.2, 5.0), (-5.0, 3.4, 13.8, 5.0, 5.2)]                 # free rings of the chest: front edge, length, top, bottom, half width
ABD = [(4.0, 14.0, 5.2, 5.4), (4.0, 14.1, 5.2, 5.6), (4.0, 14.0, 5.2, 5.7), (4.0, 13.7, 5.2, 5.7), (4.0, 13.2, 5.2, 5.5), (3.4, 12.4, 5.4, 5.1)]
LEGS = [("w1", 3.6), ("w2", .2), ("w3", -3.2)]; LX, LY, L1, L2 = 3.9, 6.6, 4.6, 6.4
ARM, FORE = 9.0, 7.6; SHO = (4.3, 6.6, 8.6)                                                                  # merus, propodus; shoulder


def ring(key, z, L, top, bot, w, org):
    """one plate, open at the back over the next"""
    return tube(key, [(z - L - .5, top + .15, bot, w + .15), (z, top - .35, bot + .2, w - .25)], "ring", org, wt=.62, wb=.9, hs=.62, diag=1, o=(.1, .1))


def leg(foot, hy):
    """foot = (x, z) off the hip, on the ground; heading, pitch of the thigh, pitch of the shin"""
    x, y, z = foot; h = math.atan2(x, z); d = math.hypot(x, z); drop = hy - y; r = min(L1 + L2 - .05, math.hypot(d, drop)); base = math.atan2(drop, d)
    a = math.acos(max(-1, min(1, (L1 * L1 + r * r - L2 * L2) / (2 * L1 * r)))); b = math.acos(max(-1, min(1, (L2 * L2 + r * r - L1 * L1) / (2 * L2 * r))))
    return math.degrees(h), math.degrees(base - a), math.degrees(base + b)


def legrot(k, foot, hy=LY): h, p, q = leg((k * foot[0], foot[1], foot[2]), hy); return [p, -h, 0], [q - p, 0, 0]


STAND = {"w1": (5.6, .5, 2.6), "w2": (6.0, .5, .2), "w3": (5.6, .5, -2.4)}


def armrot(k, mh, mp, fold, roll=0):
    """mh = arm outwards, mp = arm down, fold = angle between arm and forearm (0 = straight out, 160 = folded underneath)"""
    A = ry(math.radians(k * mh)) @ rx(math.radians(mp)) @ rz(math.radians(-k * roll)); B = A @ rx(math.radians(fold)); return list(euler(A)), list(euler(A.T @ B))


REST_ARM = (14, 6, 152, 0)


def build(hip=HIP):
    m = D.Model(SP, .4, shadow=SHADOW); o = (PZ, hip); cub = []
    cub += tube("car", CAR, "car", o, wt=.6, wb=.8, hs=.6, diag=3)
    for i, (z, L, t, b, w) in enumerate(RING): cub += ring(f"th{i}", z, L, t, b, w, o)
    cub += [box("core", (7, 5, 15), (0, -1.0, 2), (0, 0, 0), "under")]
    m.add("body", None, (0, hip, PZ), (0, 0, 0), cub)
    KH.add(m, "body", (0, 9.6 - hip, 16.6 - PZ))
    for n, z in LEGS:
        for s, k in (("l", 1), ("r", -1)):
            a, b = legrot(k, STAND[n]); m.add(f"{s}_{n}a", "body", (LX * k, LY - hip, z - PZ), a, [box(f"{s}{n}a", (2, 2, 5), (0, 0, L1 / 2 - .2), (0, 0, 0), "leg")])
            m.add(f"{s}_{n}b", f"{s}_{n}a", (0, 0, L1), b, [box(f"{s}{n}b", (1, 1, 5), (0, 0, 2.2), (0, 0, 0), "leg", .15), box(f"{s}{n}c", (1, 1, 2), (0, 0, L2 - 1.0), (0, 0, 0), "foot", -.05)])
    for s, k in (("l", 1), ("r", -1)):
        a, b = armrot(k, *REST_ARM)
        m.add(f"{s}_arm", "body", (SHO[0] * k, SHO[1] - hip, SHO[2] - PZ), a, [box(f"{s}hip", (3, 3, 4), (-.2 * k, .3, .2), (0, 0, 0), "merus"), box(f"{s}mer", (3, 4, 9), (0, .3, ARM / 2 + .3), (0, 0, 0), "merus"), box(f"{s}mer2", (2, 5, 6), (0, .2, ARM / 2 + .8), (0, 0, 0), "merus", .05), box(f"{s}car", (3, 3, 3), (0, 0, ARM + .3), (35, 0, 0), "wrist")])
        m.add(f"{s}_fore", f"{s}_arm", (0, 0, ARM), b, [box(f"{s}pro", (2, 3, 7), (0, .3, 3.8), (0, 0, 0), "fore"), box(f"{s}pro2", (3, 2, 5), (0, .5, 3.6), (0, 0, 0), "fore", -.05)])
        m.add(f"{s}_club", f"{s}_fore", (0, 0, FORE), (0, 0, 0), [box(f"{s}cl1", (3, 4, 4), (0, -.3, .4), (0, 0, 0), "club", .15), box(f"{s}cl2", (4, 3, 3), (0, -.3, .4), (0, 0, 0), "club", .1), box(f"{s}cl3", (3, 3, 5), (0, -.3, .4), (0, 0, 0), "club", .05), box(f"{s}dac", (1, 1, 5), (0, -1.6, -2.4), (-6, 0, 0), "dac")])
    par, z0, y0 = "body", -8.0, 9.4
    for i, (L, t, b, w) in enumerate(ABD):
        n = f"tail_{i + 1}"; pz, py = (PZ, hip) if i == 0 else (z0 + ABD[i - 1][0], y0)
        q = ring(f"ab{i}", z0 + .4, L, t, b, w, (z0, y0)); q.append(box(f"abu{i}", (8, 2, round(L) + 1), (0, b + .6 - y0, -L / 2), (0, 0, 0), "under"))
        if i == 5: q += pair("ridge", (1, 1, 4), (2.2, t - y0 + .1, -1.8), (-4, 0, 0), "spine")
        m.add(n, par, (0, y0 - py, z0 - pz), (0, 0, 0), q)
        if i < 5: m.add(f"paddle_{i + 1}", n, (0, b - y0 + .6, -L / 2), (-24, 0, 0), [*pair(f"pa{i}", (4, 5, 1), (2.7, -2.4, 0), (0, 0, 8), "flap"), *pair(f"pb{i}", (3, 1, 2), (2.6, -.1, 0), (0, 0, 0), "leg")])
        par, z0 = n, z0 - L
    m.add("telson", "tail_6", (0, 0, -ABD[5][0]), (-14, 0, 0), [box("te1", (8, 2, 6), (0, 1.0, -2.6), (0, 0, 0), "tel"), box("te2", (6, 3, 5), (0, .9, -2.4), (0, 0, 0), "tel", .05), box("te3", (2, 1, 6), (0, 2.6, -2.8), (0, 0, 0), "spine"), box("te4", (8, 1, 3), (0, .6, -6.4), (0, 0, 0), "tel")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_fan", "tail_6", (3.4 * k, -1.4, -ABD[5][0] + .6), (-16, 0, 0), [box(f"{s}ub", (3, 2, 4), (.4 * k, 0, -1.2), (0, k * -20, 0), "leg"), box(f"{s}ua", (5, 1, 9), (2.6 * k, -.1, -6.2), (0, k * -32, k * -8), "uro"), box(f"{s}ui", (4, 1, 7), (.2 * k, -.6, -5.6), (0, k * -8, 0), "uro", .05)])
    return m


def fit():
    m = settle(build()); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Shrimp(sp)


class Shrimp:
    def __init__(self, sp): self.sp, self.m, self.c, self.A, self.speed, self.hit = sp, fit()[0], {}, {}, {}, 0

    def put(self, name, length, pose, n=16, loop=True):
        zero = {b: [0, 0, 0] for b in self.m.order}; zero["root"] = [0, 0, 0]; zero["root@pos"] = [0, 0, 0]; bones = {}
        for i in range(n + 1):
            for b, v in add(zero, pose(i / n)).items(): b, ch = (b[:-4], "position") if b.endswith("@pos") else (b, "rotation"); bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
        self.A[name] = {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}

    def make(self): clips(self); return {}


wrap = lambda v: (v + 180) % 360 - 180
ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a))


def feet(up=0, move=lambda n, k: (0, 0, 0), wide=1.0):
    """all six legs on the ground while the body is `up` higher"""
    p = {"root@pos": [0, up, 0]}
    for n, _ in LEGS:
        for s, k in (("l", 1), ("r", -1)):
            d = move(n, k); f = STAND[n]; r0 = legrot(k, f); r1 = legrot(k, (f[0] * wide + d[0], f[1] + d[1], f[2] + d[2]), LY + up)
            for b, a, z in zip("ab", r1, r0): p[f"{s}_{n}{b}"] = [wrap(u - v) for u, v in zip(a, z)]
    return p


def tuck(a=1):
    """legs drawn in under the body, for swimming"""
    p = {}
    for i, (n, _) in enumerate(LEGS):
        for s, k in (("l", 1), ("r", -1)): p[f"{s}_{n}a"] = [18 * a, -k * 20 * a, 0]; p[f"{s}_{n}b"] = [52 * a, 0, 0]
    return p


def arms(l, r=None):
    p = {}
    for s, k, v in (("l", 1, l), ("r", -1, r or l)):
        for b, u, w in zip(("arm", "fore"), armrot(k, *v), armrot(k, *REST_ARM)): p[f"{s}_{b}"] = [wrap(x - y) for x, y in zip(u, w)]
    return p


def lookout(t, k=1):
    """each eye goes its own way, in jerks, and rolls"""
    l = keyed([(0, {"e": [0, 0, 0]}), (.08, {"e": [14, 20, 10]}), (.30, {"e": [14, 20, 10]}), (.36, {"e": [-18, -12, -8]}), (.62, {"e": [-18, -8, -8]}), (.70, {"e": [6, 34, 14]}), (.92, {"e": [6, 34, 14]}), (1, {"e": [0, 0, 0]})])
    r = keyed([(0, {"e": [0, 0, 0]}), (.18, {"e": [0, 0, 0]}), (.24, {"e": [-20, -26, -12]}), (.46, {"e": [-20, -26, -12]}), (.52, {"e": [18, 10, 8]}), (.80, {"e": [18, 4, 8]}), (.86, {"e": [-6, -30, 6]}), (1, {"e": [0, 0, 0]})])
    return {"l_eye": [k * v for v in l(t % 1)["e"]], "r_eye": [k * v for v in r(t % 1)["e"]]}


def feel(t, n=2, a=1): return {f"{s}_ant": [a * 7 * S(n * t + o), a * 9 * S(n * t * 1 + o + .3), 0] for s, o in (("l", 0), ("r", .4))}


def fan(up=0, open_=0, t=0): return {"telson": [up, 0, 0], **{f"{s}_fan": [up * .8, -k * open_, 0] for s, k in (("l", 1), ("r", -1))}}


def oars(t, n, a=1, base=0):
    """the paddles under the tail beat one pair after the other, the hindmost first"""
    return {f"paddle_{i + 1}": [base + a * 30 * S(n * t + i * .16), 0, 0] for i in range(5)}


def tail(*a, y=0): return {f"tail_{i + 1}": [a[min(i, len(a) - 1)], y, 0] for i in range(6)}


def clips(k):
    PH = {("w1", 1): 0, ("w2", -1): .06, ("w3", 1): .12, ("w1", -1): .5, ("w2", 1): .56, ("w3", -1): .62}
    calm = lambda t, n=1: add(lookout(t), feel(t, 2 * n), oars(t, 4 * n, .5), {"l_scale": [0, 5 * S(2 * n * t), 0], "r_scale": [0, -5 * S(2 * n * t + .2), 0]})

    def crawl(name, T, stroke, duty, up, lean, n):
        def mv(t):
            def f(w, s):
                u = (t + PH[(w, s)]) % 1
                if u < duty: return 0, 0, stroke * (.5 - u / duty)
                v = (u - duty) / (1 - duty); return 0, 1.5 * S(v / 2), stroke * (ez(v, 0, 1) - .5)
            return f
        k.put(name, T, lambda t: add(feet(up + .25 * S(2 * t), mv(t)), {"body": [lean, 0, 1.6 * S(t)]}, tail(.6 * S(2 * t), y=1.5 * S(t)), oars(t, 2 if name != "run" else 1, .8), feel(t, 1), lookout(t, .5), arms(REST_ARM), fan(2 * S(t))), n); k.speed[name] = stroke / (T * duty) * SCALE / 16
    crawl("walk", .8, 5.2, .6, 0, 0, 24); crawl("run", .42, 6.4, .55, .4, -2, 20); crawl("stalk", 1.6, 4.0, .72, -1.0, 2, 32)
    k.put("idle", 6.0, lambda t: add(feet(.15 * S(2 * t)), calm(t, 2), tail(.5 * S(2 * t)), fan(3 * S(t), 4 * S(t))), 96)
    k.put("alert", 4.0, lambda t: add(feet(1.4), {"body": [-12, 0, 0]}, tail(3.0), calm(t, 3), arms((18, 14, 138, 0)), fan(6, 8)), 72)

    # the front half out of its hole, clubs ready
    k.put("lurk", 6.0, lambda t: add({"root@pos": [0, -4.4 + .3 * S(2 * t), -9], "body": [-50 + 1.5 * S(t), 0, 0], "head": [26, 0, 0]}, tail(-7), tuck(.6), arms((16, 22, 142, 0)), lookout(t), feel(t, 5), {"l_scale": [0, 6 * S(4 * t), 0], "r_scale": [0, -6 * S(4 * t), 0]}), 96)
    k.put("hide", 6.0, lambda t: add({"root@pos": [0, -13.6 + .2 * S(2 * t), -9], "body": [-44, 0, 0], "head": [30, 0, 0]}, tail(-7), tuck(.6), lookout(t), feel(t, 2, .5)), 64)
    k.put("rest", 8.0, lambda t: add(feet(-1.6, wide=1.06), {"body": [1, 0, 0]}, tail(-1.4), calm(t, 2), fan(-4, 6)), 96)
    k.put("sleep", 6.0, lambda t: add(feet(-2.4, wide=1.1), {"body": [2, 0, 0], "l_eye": [46, 0, 22], "r_eye": [46, 0, -22]}, tail(-2.2 + .2 * S(t)), oars(t, 2, .25), {"l_ant": [16, 0, 0], "r_ant": [16, 0, 0]}, fan(-6)), 36)

    # swims with the paddles, stretched out
    def swim(n, T, a): k.put(n, T, lambda t: add({"root@pos": [0, 3 + .4 * S(t), 0], "body": [2 * S(t), 0, 0]}, tuck(), arms((8, -4, 164, 0)), oars(t, 1, a * 1.5, 14), tail(1.5 * S(t - .1), 1.5 * S(t - .2), 2 * S(t - .3)), {"l_ant": [-6, 16, 0], "r_ant": [-6, -16, 0], "l_scale": [0, 34, 0], "r_scale": [0, -34, 0], "l_eye": [18, 0, 0], "r_eye": [18, 0, 0]}, fan(4 * S(t - .3))), 20)
    swim("swim", .5, .9); swim("dive", .36, 1.2)

    # meral spread: rears up, arms out wide with the spots to the front, paddles open
    k.put("display", 2.0, lambda t: add(feet(2.2), {"body": [-24 + 2 * S(t), 3 * S(t), 0]}, tail(5.4), arms((70 + 3 * S(2 * t), 4, 112 + 4 * S(4 * t), 0)), {"l_scale": [-10, -14, 0], "r_scale": [-10, 14, 0], "l_eye": [-6, 0, 6 * S(t)], "r_eye": [-6, 0, 6 * S(t)]}, feel(t, 4), oars(t, 4, .6), fan(12, 16)), 48)

    # the blow: cocked for a moment, then out within a single tick; the other club follows
    def hit(t):
        def one(a, b): q = ez(t, a, a + .10); s = 1 if t >= b else 0; back = ez(t, b + .12, b + .34); return (14 - 6 * q, 6 + 16 * q - 18 * s * (1 - back) - 16 * q * back, 152 + 14 * q * (1 - s) - s * (1 - back) * 158 - 0 * back, 0)
        q = ez(t, 0, .16) * (1 - ez(t, .7, 1)); j = (t >= .30) * (1 - ez(t, .32, .7))
        return add(feet(.8 * q, lambda n, s: (0, 0, 0)), {"root@pos": [0, 0, 2.2 * j], "body": [-7 * q + 5 * j, 0, 0]}, tail(1.8 * q), arms(one(.06, .30), one(.12, .38)), {"l_eye": [16 * q, 0, 0], "r_eye": [16 * q, 0, 0], "l_ant": [-20 * j, 0, 0], "r_ant": [-20 * j, 0, 0]}, fan(8 * j, 10 * j))
    k.put("attack", .9, hit, 45, False); k.hit = .29

    # rolled up on its back, the armoured tail between it and the other
    def coil(t): w = S(2 * t); return add({"root@pos": [0, 3.2, -3], "body": [-62 + w, 0, 0], "head": [30, 0, 0]}, {f"tail_{i + 1}": [-a, 0, 0] for i, a in enumerate((14, 24, 34, 38, 36, 30))}, tuck(1.3), arms((10, 30, 150, 0)), fan(-4 + 2 * w, 18), oars(t, 2, .3), lookout(t, .6), feel(t, 3))
    k.put("coil", 3.0, coil, 40)

    # hammers at what it holds, then passes it to the mouth
    def feed(t):
        u = (t * 4) % 1; h = (t < .5) * (ez(u, .30, .36) * (1 - ez(u, .45, .8))); c = ez(u, .02, .28) * (1 - ez(u, .30, .32)) * (t < .5); m_ = ez(t, .52, .58) * (1 - ez(t, .95, 1))
        return add(feet(-.4), {"body": [8, 0, 0], "head": [6 * m_ * abs(S(6 * t)), 0, 0]}, arms((12, 26 - 8 * h, 140 + 14 * c - 74 * h, 0), (12, 26, 140 - 26 * m_ + 8 * S(5 * t) * m_, 0)), tail(-1), calm(t, 2))
    k.put("eat", 4.0, feed, 96)
    k.put("sniff", 4.0, lambda t: add(feet(-.6), {"body": [7, 6 * S(t), 0]}, tail(-1), feel(t, 8, 1.6), lookout(t), oars(t, 6, .5), {"l_scale": [8 * S(2 * t), 10 * S(4 * t), 0], "r_scale": [8 * S(2 * t + .5), -10 * S(4 * t), 0]}), 80)
    k.put("dig", 3.0, lambda t: add(feet(-.4 + .3 * S(4 * t), lambda n, s: (0, 0, .9 * S(4 * t + (s > 0) * .5))), {"body": [14 + 5 * S(4 * t), 6 * S(2 * t), 0]}, arms((16, 34 + 10 * S(4 * t), 120 - 26 * S(4 * t), 0)), tail(1 + S(2 * t)), oars(t, 8, 1.4), lookout(t, .6)), 72)       # carries the ground out in its folded arms and blows with the paddles
    k.put("call", 1.0, lambda t: add(feet(-.5 * S(t / 2)), {"body": [-4 * S(t / 2), 0, .8 * S(12 * t)]}, feel(t, 3), oars(t, 3)), 40, False)                 # rumbles
    k.put("drink", 2.0, lambda t: add(feet(0), calm(t, 1)), 32)


def dead(k):
    k.put("dead", 1.0, lambda t: add({"root@pos": [0, -1.2, 0], "body": [0, 0, 74]}, tail(9), tuck(1.6), arms((30, 30, 110, 0)), {"l_eye": [50, 0, 20], "r_eye": [50, 0, -20]}), 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP
    RAMP = {("forest", 1): [(10, 52, 44), (16, 78, 60), (24, 106, 76), (38, 134, 88), (66, 160, 98), (110, 186, 112), (166, 210, 140)],
            ("forest", 0): [(38, 48, 26), (56, 68, 34), (76, 90, 42), (98, 110, 52), (124, 132, 64), (154, 156, 84), (190, 186, 118)],
            ("desert", 1): [(8, 34, 26), (12, 50, 36), (18, 68, 46), (28, 88, 56), (44, 108, 64), (74, 132, 80), (120, 162, 108)],
            ("desert", 0): [(20, 36, 22), (30, 52, 30), (42, 70, 38), (58, 88, 48), (78, 108, 58), (106, 132, 76), (146, 162, 106)]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (0, 0, 0)))
    LIMB = dict(forest=[(232, 104, 34), (214, 74, 30), (244, 138, 60)], desert=[(58, 112, 72), (90, 132, 70), (206, 194, 96)])
    CLUB = dict(forest=[(206, 44, 28), (240, 104, 52), (250, 196, 150)], desert=[(186, 34, 30), (222, 76, 48), (244, 176, 140)])
    SCALEC = dict(forest=((240, 120, 44), (206, 40, 32)), desert=((236, 206, 70), (184, 150, 40)))
    EYE_ = dict(forest=((120, 128, 190), (232, 156, 170), (60, 120, 150)), desert=((96, 146, 112), (226, 214, 130), (70, 110, 70)))
    BLUE = dict(forest=(36, 104, 190), desert=(36, 110, 120))

    @property
    def EYEC(self): return self.EYE_[self.v]

    def shell(self, t, x, y, z, i, j, c, face): return self.tone(t, c, face, i, j, x, y, z, .8)

    def under(self, n): return mul((206, 208, 150) if self.v == "forest" else (150, 170, 110), .86 + .16 * n)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if bone == "head" or bone[2:] in ("eye", "ant", "scale"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); L = self.LIMB[self.v]
        if r == "car":
            h = (y - 5) / 8; t = interp([(0, 5.0), (.3, 4.2), (.7, 2.8), (1, 2.0)], h)
            if self.v == "forest" and .08 < h < .74 and z > 4.4 and abs(nr[0]) > .4:                                                          # leopard spots: pale with a dark ring
                gz, gy = z / 3.4 + .5 * (math.floor(y / 2.7) % 2), y / 2.7; d = math.hypot((gz % 1 - .5) * 3.4, (gy % 1 - .5) * 2.7)
                if d < .75: return (244, 238, 214)
                if d < 1.45: return (62, 32, 26)
            if z < 2.4: t -= 1.0
            return self.shell(t, x, y, z, i, j, c, face)
        if r == "ring":
            if nr[2] > .8 or nr[2] < -.8: return mul(self.ramp[1], .9)
            lo = ny if face in ("east", "west") else 0; back = nz if face in ("top", "bottom", "east", "west") else 0; t = interp([(5, 4.8), (8, 3.8), (11, 3.0), (14, 2.0)], y)
            edge = nz * c.d < 1
            if edge: return mul(self.ramp[0] if self.v == "forest" else self.ramp[1], 1.0)                                                       # dark hind rim of each plate
            if nz * c.d < 2: t += 1.3
            if y < 6.8 and self.v == "forest": return mul(L[0], .9 + .16 * n)                                                                  # orange corners
            if self.v == "desert" and vnoise(x, y, z, 3, 4) > .72: t += 1.4                                                                     # pale speckles
            return self.shell(t, x, y, z, i, j, c, face)
        if r == "under": return self.under(n)
        if r == "leg": return mul(L[0], (1.06 if nr[1] > 0 else .84) * (.93 + .12 * n))
        if r == "foot": return mul(L[2], 1.05)
        if r in ("merus", "wrist"):
            inner = (nr[0] < -.5) if bone[0] == "l" else (nr[0] > .5)
            if r == "merus" and inner and c.key.endswith("mer"):                                                                              # the spot it shows
                d = math.hypot(-q[2] - ARM / 2 - .3, -q[1] - .3)
                if d < 1.5: return (122, 34, 128) if self.v == "desert" else (246, 236, 220)
                if d < 2.5: return (246, 244, 238) if self.v == "desert" else (150, 60, 40)
            if self.v == "forest": return mul(mix(self.ramp[4], L[0], .25 if not inner else .55), .88 + .16 * n) if r == "merus" else mul(self.BLUE["forest"], 1 + .2 * n)
            return mul(self.ramp[4], .88 + .18 * n)
        if r == "fore": return mul(mix(self.CLUB[self.v][1], self.ramp[5], .35), .9 + .14 * n)
        if r == "dac": return mul(self.CLUB[self.v][2], .95 + .1 * n)
        if r == "club":
            a, b, w = self.CLUB[self.v]; v = nr[1]; hot = (i in (1, 2) and j == 1)
            return w if hot and face in ("front", "east", "west") else mul(b if v > .3 else a, .92 + .14 * n)
        if r == "flap":
            if face in ("front", "back"):
                if j == rh - 1 and i % 2: return None
                return mul(L[1] if j < 2 else mix(L[0], (250, 214, 160), .5), .92 + .14 * n)
            return mul(L[1], .9)
        if r == "spine": return mul(self.ramp[5], .95 + .1 * n)
        if r == "tel":
            if nr[1] < -.5: return mul(self.under(n), .9)
            if c.key == "te4":
                if face in ("top", "bottom") and nz * c.d < 1 and i % 2: return None
                return mul(L[0] if self.v == "forest" else (190, 60, 50), .95 + .12 * n)
            return self.shell(2.4 + (1.6 if abs(x) > 2.6 else 0), x, y, z, i, j, c, face)
        if r == "uro":
            if face not in ("top", "bottom"): return mul(self.CLUB[self.v][0], .9)
            end = nz * c.d
            if end < 1: return None if i % 2 or i in (0, rw - 1) else mul(self.CLUB[self.v][0], 1.0)
            if end < 3: return mul(self.CLUB[self.v][0], .9 + .16 * n)                                                                          # red fringe
            if end < 6: return mul(self.BLUE[self.v], .9 + .2 * n)
            return mul(self.ramp[4], .9 + .16 * n)
        return self.ramp[3]
