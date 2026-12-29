"""InGen Genes, living animal of the open sea - immortal jelly. Few sharp blocks, see-through. Bell and tentacles from medusa.py.
Two real kinds: forest = immortal jelly (Turritopsis dohrnii, Mediterranean, today in warm and temperate seas all over the world; bell to 4.5 mm, as tall as it is wide, 80 to 90 white tentacles);
desert slot = crimson jelly (T. rubra, New Zealand; larger, more red).
Fact (AMNH; Wikipedia; Piraino 1996): thin even wall, thicker at the top; bright red stomach, a cross when seen from above; the young one has 8 tentacles. Hurt, starved or old it shrinks to a ball (cyst) on the
ground, sends out runners, and grows into a colony of polyps, from which small jellies bud, all of them the same animal.
Guess: exact shades, timing, look of the ball. Drawn far larger than life: the real one is smaller than a fingernail."""
from medusa import *
import medusa as MD, sys
SP, SCALE, SHADOW, LIKE = "immortal_jelly", .30, .1, "brachiosaurus"
N, PAN, TEN, SPREAD = 12, [(5, 12), (8, 56), (9, 84)], [5, 5, 6], 10
DISC = 3.5
HIP = 34; CUTOUT = ("bell", "curtain", "disc", "frill", "whisk", "mat", "nil"); MOODS = ()
DIPS = ("walk", "run", "stalk", "idle", "alert", "swim", "dive", "rush", "rest", "sleep", "eat", "display", "flop", "attack", "call", "drink", "sniff", "cower", "regress", "colony", "bud")
SHOW = ("dive", "rest", "regress", "colony"); LENS, LIFT = 42, .8; CAMS = {}
LABEL = dict(forest="imortal", desert="carmesim", dive="nada batendo o sino", rest="afunda de tentáculos abertos", regress="encolhe em vez de morrer", colony="colônia de pólipos no fundo")
INFO = dict(guide="forest", egg=(0xDDE9EE, 0xD8301E), drops=[("minecraft:slime_ball", 0, 1)], pt="Água-viva-imortal", en="Immortal Jelly")
STALK = [(0, 0, 11, 0, 0), (4.5, 1.5, 8, 10, 1), (-4, 3, 9, -9, 2), (-2, -5, 7, -5, 3), (3.5, -4.5, 9.5, 7, 4)]                                  # x, z, height, lean, number


def build(hip=HIP):
    m = D.Model(SP, .4, shadow=SHADOW)
    m.add("body", None, (0, hip, 0), (0, 0, 0), fine([box("nil", (18, 12, 18), (0, -6, 0), (0, 0, 0), "nil")], 2))                                                      # nothing to see: the tools want a body
    m.add("dome", "body", (0, 0, 0), (0, 0, 0), fine([box("jelly", (13, 3, 13), (0, -2.6, 0), (0, 0, 0), "jelly"), box("jelly2", (9, 2, 9), (0, -1.2, 0), (0, 45, 0), "jelly", .05)], 2))
    MD.bell(m, sys.modules[__name__], 0)
    lobe = lambda k, dx, dz, h=6: box(k, (3, h, 3), (dx, -h / 2 - .4, dz), (0, 0, 0), "belly")
    m.add("jaw", "body", (0, -3.4, 0), (0, 0, 0), fine([box("maw", (4, 8, 4), (0, -4, 0), (0, 0, 0), "belly"), lobe("l0", 3, 0), lobe("l1", -3, 0), lobe("l2", 0, 3), lobe("l3", 0, -3),
          box("lip0", (7, 4, 1), (0, -9.6, 0), (0, 45, 0), "frill"), box("lip1", (7, 4, 1), (0, -9.6, 0), (0, -45, 0), "frill")], 2))
    # the ball that is left when it shrinks, and the colony that grows from it (scaled away in every other clip)
    m.add("cyst", "body", (0, -15, 0), (0, 0, 0), fine([box("cy0", (16, 9, 16), (0, 3, 0), (0, 0, 0), "cyst"), box("cy1", (12, 13, 12), (0, 3.4, 0), (0, 0, 0), "cyst"), box("cy2", (7, 5, 7), (0, 3.4, 0), (0, 0, 0), "core", .05)], 2))
    m.add("colony", "body", (0, -15, 0), (0, 0, 0), fine([box("mat", (28, 1, 28), (0, .4, 0), (0, 0, 0), "mat")], 2))
    for x, z, h, a, k in STALK:
        m.add(f"s{k}a", "colony", (x, .5, z), (0, 0, a), fine([box(f"st{k}", (2, round(2 * h), 2), (0, h / 2, 0), (0, 0, 0), "stalk")], 2))
        m.add(f"s{k}b", f"s{k}a", (0, h - .3, 0), (0, 30 * k, -a / 2), fine([box(f"hd{k}", (5, 7, 5), (0, 1.6, 0), (0, 0, 0), "polyp"), box(f"tp{k}", (3, 2, 3), (0, 3.6, 0), (0, 0, 0), "polyp", .02),
              box(f"wa{k}", (18, 10, 1), (0, 3.2, 0), (0, 45, 0), "whisk"), box(f"wb{k}", (18, 10, 1), (0, 3.2, 0), (0, -45, 0), "whisk")], 2))
        if k in (0, 2, 4): m.add(f"bud{k}", f"s{k}a", (0, h * .55, 0), (0, 0, 0), fine([box(f"bd{k}", (6, 5, 6), (2, .4, 0), (0, 0, 0), "bud"), box(f"bc{k}", (2, 2, 2), (2, .5, 0), (0, 0, 0), "core", .05)], 2))
    return m


def fit():
    m = settle(build()); m.finalize(); m.scale = SCALE; m.nested = True
    return m, HIP


def maker(sp): return Jelly(sp)
GONE = [.001, .001, .001]; BIG = 1.35
AWAY = {"cyst@scale": GONE, "colony@scale": GONE}


class Jelly(Drifter):
    def __init__(self, sp): super().__init__(sys.modules[__name__], sp)
    def make(self): clips(self); return {}
    def put(self, name, length, pose, n=16, loop=True): super().put(name, length, lambda t: {**AWAY, **pose(t)}, n, loop)


def beat(k, t, a, trail, sway=4):
    """a deep bell shuts at the rim, quickly, and opens slowly"""
    q = lambda t: (lambda t: ez(t, 0, .30) if t < .34 else 1 - ez(t, .34, .95))(t % 1); c, late = q(t), q(t - .16)
    return add(k.ring((a * .06 * c, a * .34 * c, a * .42 * c), (-26 + trail * (late - .35), -14 + trail * .5 * (q(t - .26) - .35), 16 + trail * .5 * (q(t - .36) - .35)), sway, t), {"jaw": [5 * S(t), 0, 4 * S(t + .3)], "root@pos": [0, 1.4 * (q(t - .08) - .4), 0]})


def clips(k):
    k.put("dive", 1.2, lambda t: beat(k, t, 44, 34), 24)
    k.put("rush", .8, lambda t: beat(k, t, 58, 44), 20)
    k.put("swim", 1.2, lambda t: beat(k, t, 36, 26), 24)
    out = lambda t, o, w=5: add(k.ring((0, -3 + 2 * S(t), -8 + 4 * S(t + .1)), (-o, -o * .30, o * .55), w, t), {"jaw": [6 * S(t), 0, 5 * S(t + .3)]})
    k.put("rest", 8.0, lambda t: out(t, 78), 48); k.put("sleep", 8.0, lambda t: out(t, 52, 3), 40); k.put("idle", 6.0, lambda t: out(t, 60), 40)
    for n in ("walk", "run", "stalk"): k.put(n, 1.2, lambda t: beat(k, t, 36, 26), 24); k.speed[n] = .5
    k.put("alert", 3.0, lambda t: out(t, 30, 7), 24); k.put("sniff", 4.0, lambda t: out(t, 60, 8), 32); k.put("display", 2.0, lambda t: beat(k, t, 20, 16, 8), 24)

    def eat(t):
        g = lambda i: max(0, math.cos(math.radians(360 / N * i))); p = .5 + .5 * S(t - .25)
        return add(k.ring(lambda i: (0, 12 * g(i) * p, 40 * g(i) * p), lambda i: (-60 + 120 * g(i) * p, -18 + 60 * g(i) * p, 30 + 30 * g(i) * p), 4, t), {"jaw": [-26 * p + 4 * S(4 * t), 0, 0], "jaw@scale": [1 + .15 * p, 1 + .3 * p, 1 + .15 * p]})
    k.put("eat", 3.0, eat, 36)
    k.put("flop", 3.0, lambda t: (lambda c: add(k.ring((2, 10 + 8 * c, -62 + 14 * c), (-10, -4, 0), 1, t), {"root@pos": [0, -23.5, 0], "jaw@scale": [1.2, .6, 1.2], "root@scale": [1.05, .8, 1.05]}))(max(0, S(2 * t)) ** 2), 36)
    k.put("cower", 2.0, lambda t: k.ring((4, 26, 44), (-20, 20, 40), 2, t), 16)
    k.put("attack", .8, lambda t: beat(k, t, 36, 50), 16, False); k.hit = .4
    k.put("call", 1.0, lambda t: beat(k, t, 20, 16), 16, False); k.put("drink", 2.0, lambda t: out(t, 40), 16)
    k.put("regress", 8.0, lambda t: shrink(k, t), 64, False)
    k.put("colony", 6.0, lambda t: colony(t, 1), 48); k.put("bud", 3.0, lambda t: colony(t, 1 + .5 * ez(t, 0, .5), 12), 36)


FLOOR = -(HIP - 15)
def shrink(k, t):
    """bell crumples, tentacles are taken in, a ball is left; then runners, then stalks"""
    a, b, c, d = ez(t, 0, .30), ez(t, .18, .45), ez(t, .55, .78), ez(t, .66, 1); s = max(.001, 1 - b); fold = .5 + .5 * S(t * 9)
    p = k.ring((4 * a, 30 * a + 8 * a * fold, 46 * a), (20 * a, 50 * a, 50 * a), 3 * (1 - a), t); p.pop("c0a@scale", None)
    for i in range(N): p[f"c{i}a@scale"] = [s, max(.001, s * (1 - .3 * a)), s]
    for q in "abc":
        for i in range(N): p[f"t{i}{q}@scale"] = [1, 1, max(.05, 1 - .62 * a)]
    return add(p, {"root@pos": [0, FLOOR * ez(t, 0, .42), 0], "cyst@pos": [0, 8 * (1 - ez(t, .40, .54)), 0]}) | {"dome@scale": [s] * 3, "jaw@scale": [max(.001, 1 - .5 * a - .5 * b)] * 3, "cyst@scale": [max(.001, ez(t, .15, .42) * (1 - c) * (1 + .06 * S(t * 6)))] * 3, "colony@scale": [max(.001, BIG * ez(t, .52, .74)), max(.001, BIG * d), max(.001, BIG * ez(t, .52, .74))]}


def colony(t, buds, wild=7):
    p = {"root@pos": [0, FLOOR, 0], "dome@scale": GONE, "jaw@scale": GONE, "cyst@scale": GONE, "colony@scale": [BIG] * 3}
    for i in range(N): p[f"c{i}a@scale"] = GONE
    for x, z, h, a, k in STALK:
        o = k * .21; p[f"s{k}a"] = [wild * S(t + o), 0, wild * .8 * S(t + o + .3)]; p[f"s{k}b"] = [wild * S(t + o - .15), 6 * S(t + o), wild * S(t + o + .1)]
        g = .5 + .5 * S(2 * t + o); p[f"s{k}b@scale"] = [1 + .10 * g, 1 - .08 * g, 1 + .10 * g]
        if k in (0, 2, 4): u = buds * (1 + .12 * S(3 * t + o)); p[f"bud{k}@scale"] = [u, u, u]
    return p


def dead(k):
    k.put("dead", 1.0, lambda t: add(k.ring((2, 10, -62), (-10, -4, 0), 0, 0), {"root@pos": [0, -23.5, 0], "jaw@scale": [1.2, .6, 1.2]}), 1); return k.A["dead"]


class Coat(Glass):
    HIP = HIP; M = sys.modules[__name__]
    RAMP = dict.fromkeys([(v, s) for v in ("forest", "desert") for s in (0, 1)], [(255, 255, 255)] * 7); HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (0, 0, 0)))
    #             bell             canal            rim             tentacle         red: dark, middle, light
    C = dict(forest=((212, 230, 240, 66), (238, 246, 250, 130), (246, 250, 252, 205), (250, 248, 244, 225), (138, 14, 16), (212, 38, 26), (250, 106, 60)),
             desert=((240, 176, 170, 84), (250, 196, 186, 140), (240, 150, 140, 215), (252, 226, 216, 225), (104, 6, 26), (176, 14, 42), (232, 62, 74)))
    def red(self, f, n):
        d, m, l = self.C[self.v][4:]; f = max(0, min(1, f + .22 * (n - .5))); a, b, u = (d, m, f * 2) if f < .5 else (m, l, f * 2 - 1); return tuple(round(a[i] + (b[i] - a[i]) * u) for i in range(3)) + (255,)

    def bell(self, ring, sec, u, rad, nz, top, n):
        b, ca, rim, te = self.C[self.v][:4]; lip = ring == 2 and nz > .88
        if lip: return (*rim[:3], 235 if int((u + 1) * 4) % 2 else 200)
        if sec % 3 == 0 and abs(u) * rad * .27 < .30 and rad > 3: return ca                                                                        # four canals
        if top and sec in (2, 3) and (ring == 1 and nz > .3 or ring == 2 and nz < .35) and abs(u) < .5: return (255, 255, 255, 150)                # light on the glass
        return (*b[:3], round(b[3] * (.86 + .28 * n) * (1.5 if ring == 0 else 1.2 if ring == 1 else 1)))

    def strand(self, sec, i, down, n, rw):
        k = 3; w = rw / k; s = int(i / w); r = rnd(sec, s, 7); long = (.72 + .28 * r) * sum(TEN); x = (i % w) - w / 2 + .7 * S(down * .07 + r); te = self.C[self.v][3]
        if down > long: return None
        if down < 1.2 and abs(x) < 1.3: return self.red(.62, n)                                                                                  # red bulb at the root
        knob = down > long - .9
        if abs(x) > (1.0 if knob else .75): return None
        return (255, 255, 250, 250) if knob else (*te[:3], round(te[3] * (1 - .25 * down / long)))

    def disc(self, r, a, n): return None

    def inner(self, r, c, k, p, face, n):
        b, ca, rim, te = self.C[self.v][:4]; nx, ny, nz = k
        if r == "nil": return None
        if r == "jelly": return (*b[:3], round(40 + 18 * n))
        if r == "belly": return self.red(.85 if face == "top" else .25 + .5 * ny + (.18 if (int(nx * c.w * 2) + int(nz * c.d * 2)) % 3 == 0 else 0), n)
        if r == "frill": return None if ny < .22 + .2 * S(nx * 2.5) else (*te[:3], 225) if ny < .6 else self.red(.8, n)
        if r == "core": return self.red(.55, n)
        if r == "cyst": return (*((236, 208, 190) if self.v == "forest" else (240, 176, 170)), 255 if n > .9 else round(120 + 60 * n))
        if r == "mat":
            if face not in ("top", "bottom"): return None
            x, z = (nx - .5) * 14, (nz - .5) * 14
            for sx, sz, h, a, q in STALK:                                                                                                         # runners from the middle to every stalk, and past it
                L = math.hypot(sx, sz) or 1; t = max(0, min(1.6, (x * sx + z * sz) / L / L)); d = math.hypot(x - t * sx + .5 * S(t * 1.3), z - t * sz + .5 * S(t * 1.1 + .2))
                if d < .6 or math.hypot(x - sx, z - sz) < 1.4: return (206, 158, 118, 255) if n > .4 else (176, 126, 92, 255)
            return None
        if r == "stalk": return ((214, 170, 128, 255) if int(ny * c.h) % 6 else (170, 118, 84, 255))
        if r == "polyp": return (255, 226, 210, 255) if c.h < 4 else self.red(.35 + .5 * ny, n) if 0 < ny < .98 and n > .12 else (238, 120, 92, 255)
        if r == "bud": return (*rim[:3], round(96 + 60 * n))
        if r == "whisk":                                                                                                                          # the crown of tentacles of a polyp
            x, y = (nx - .5) * 9, ny * 5
            for a in (1.0, 2.6, 4.2):
                if abs(x) > 1.2 and abs(y - (1.2 + a * .7) - (abs(x) - 1.2) * (a - 1.6) * .32) < .34: return (255, 246, 240, 245) if abs(x) > 3.6 else (250, 214, 200, 235)
            return None
        return b
