"""InGen Genes, living animal of the open sea - crystal jelly. Few sharp blocks, see-through. Bell and tentacles from medusa.py.
Two real kinds: forest = crystal jelly (Aequorea victoria, Pacific coast of North America; bell to about 10 cm, clear as glass, up to 100 canals from the stomach to the rim, up to 150 tentacles); desert slot = belt jelly (A. coerulescens, larger - a dinner plate -, more canals, a breath of blue).
Fact (Wikipedia; NSea zooplankton for the shape of the genus): saucer that is thick in the middle and thin at the rim, stomach half as wide as the bell, white gonads along the canals; the rim makes blue light that GFP turns into green; swallows jellies half its own size.
Guess: exact shades, timing of the beat. Drawn five times life size (belt jelly three times)."""
from medusa import *
import medusa as MD, sys
SP, SCALE, SHADOW, LIKE = "crystal_jelly", .25, .1, "brachiosaurus"
N, PAN, TEN, SPREAD = 12, [(7, 9), (7, 32), (6, 66)], [8, 8, 10], 8
DISC = 3.5
HIP = 34; CUTOUT = ("bell", "curtain", "disc", "frill"); MOODS = ("glow",)
DIPS = ("walk", "run", "stalk", "idle", "alert", "swim", "dive", "rush", "rest", "sleep", "eat", "display", "flop", "attack", "call", "drink", "sniff", "cower")
SHOW = ("dive", "rest", "eat", "flop"); LENS, LIFT = 42, .8; CAMS = {}
LABEL = dict(forest="cristal", desert="cristal azul", dive="nada batendo o sino", rest="afunda de tentáculos abertos", eat="engole", flop="fora da água")
INFO = dict(guide="forest", egg=(0xDCEEF4, 0x5CF09A), drops=[("minecraft:slime_ball", 0, 1)], pt="Água-viva-cristal", en="Crystal Jelly")


def build(hip=HIP):
    m = D.Model(SP, .4, shadow=SHADOW)
    m.add("body", None, (0, hip, 0), (0, 0, 0), fine([box("jelly", (18, 3, 18), (0, -3.4, 0), (0, 0, 0), "jelly"), box("jelly2", (12, 2, 12), (0, -5.6, 0), (0, 45, 0), "jelly", .05)], 2))
    m.add("sub", "body", (0, -3.5, 0), (0, 0, 0), fine([box("sub", (46, 1, 46), (0, 0, 0), (0, 0, 0), "disc")], 2))
    MD.bell(m, sys.modules[__name__], 0)
    m.add("jaw", "body", (0, -3.6, 0), (0, 0, 0), fine([box("lip0", (14, 11, 1), (0, -5.5, 0), (0, 0, 0), "frill"), box("lip1", (1, 11, 14), (0, -5.5, 0), (0, 0, 0), "frill"), box("lip2", (12, 9, 1), (0, -4.5, 0), (0, 45, 0), "frill"), box("lip3", (12, 9, 1), (0, -4.5, 0), (0, -45, 0), "frill")], 2))
    return m


def fit():
    m = settle(build()); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Jelly(sp)


class Jelly(Drifter):
    def __init__(self, sp): super().__init__(sys.modules[__name__], sp)
    def make(self): clips(self); return {}


def beat(k, t, a, trail, sway=4):
    """shut in a third of the clip, open slowly; the tentacles follow late"""
    q = lambda t: (lambda t: ez(t, 0, .30) if t < .34 else 1 - ez(t, .34, .95))(t % 1); c, late = q(t), q(t - .16)
    return add(k.ring((a * .10 * c, a * .50 * c, a * .34 * c), (trail * (late - .35), trail * .5 * (q(t - .26) - .35), trail * .5 * (q(t - .36) - .35)), sway, t), {"jaw": [6 * S(t), 0, 5 * S(t + .3)], "root@pos": [0, 1.2 * (q(t - .08) - .4), 0]})


def clips(k):
    k.put("dive", 1.6, lambda t: beat(k, t, 38, 26), 24)
    k.put("rush", .9, lambda t: beat(k, t, 52, 34), 20)
    k.put("swim", 1.6, lambda t: beat(k, t, 30, 20), 24)
    # sinks with every tentacle held out: a net that falls
    out = lambda t, o, w=5: add(k.ring((-2 + S(t), -5 + 2 * S(t), -7 + 3 * S(t + .1)), (-o, -o * .35, o * .30), w, t), {"jaw": [8 * S(t), 0, 6 * S(t + .3)]})
    k.put("rest", 8.0, lambda t: out(t, 46), 48); k.put("sleep", 8.0, lambda t: out(t, 30, 3), 40); k.put("idle", 6.0, lambda t: out(t, 16), 40)
    for n in ("walk", "run", "stalk"): k.put(n, 1.6, lambda t: beat(k, t, 30, 20), 24); k.speed[n] = .5
    k.put("alert", 3.0, lambda t: out(t, 8, 7), 24); k.put("sniff", 4.0, lambda t: out(t, 24, 8), 32); k.put("display", 2.0, lambda t: beat(k, t, 16, 12, 8), 24)

    # the tentacles on one side carry it in, the mouth reaches over
    def eat(t):
        g = lambda i: max(0, math.cos(math.radians(360 / N * i - 0))); p = .5 + .5 * S(t - .25)
        return add(k.ring(lambda i: (0, 14 * g(i) * p, 34 * g(i) * p), lambda i: (10 + 50 * g(i) * p, 10 + 46 * g(i) * p, 6 + 30 * g(i) * p), 4, t), {"jaw": [-34 * p + 4 * S(4 * t), 0, 0], "jaw@scale": [1 + .25 * p, 1 + .3 * p, 1 + .25 * p]})
    k.put("eat", 3.0, eat, 36)
    # no water: a clear flat cake, now and then it tries to beat
    k.put("flop", 3.0, lambda t: (lambda c: add(k.ring((3, -9 + 8 * c, -30 + 14 * c), (-54, -14, -4), 1, t), {"root@pos": [0, -19.5, 0], "jaw@scale": [1.2, .35, 1.2], "root@scale": [1.05, 1, 1.05]}))(max(0, S(2 * t)) ** 2), 36)
    k.put("cower", 2.0, lambda t: k.ring((6, 26, 44), (30, 24, 20), 2, t), 16)
    k.put("attack", .8, lambda t: beat(k, t, 30, 40), 16, False); k.hit = .4
    k.put("call", 1.0, lambda t: beat(k, t, 16, 12), 16, False); k.put("drink", 2.0, lambda t: out(t, 16), 16)


def dead(k):
    k.put("dead", 1.0, lambda t: add(k.ring((3, -9, -30), (-54, -14, -4), 0, 0), {"root@pos": [0, -19.5, 0], "jaw@scale": [1.2, .35, 1.2]}), 1); return k.A["dead"]


class Coat(Glass):
    HIP = HIP; M = sys.modules[__name__]
    RAMP = dict.fromkeys([(v, s) for v in ("forest", "desert") for s in (0, 1)], [(255, 255, 255)] * 7); HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (0, 0, 0)))
    #             bell            canal           rim             stomach          tentacle
    C = dict(forest=((206, 228, 238, 74), (238, 246, 250, 150), (240, 250, 252, 214), (224, 236, 242, 128), (232, 244, 250, 205)),
             desert=((122, 178, 236, 92), (196, 224, 252, 160), (170, 208, 250, 220), (150, 194, 240, 140), (176, 212, 250, 210)))

    def lines(self): return 4 if self.v == "forest" else 6                                                                                       # canals in one sector
    def g(self, c, a=None): return (*c[:3], c[3] if a is None else a)

    def bell(self, ring, sec, u, rad, nz, top, n):
        b, ca, rim, st, te = self.C[self.v]; L = self.lines(); at = abs(((u + 1) / 2 * L) % 1 - .5) * 2 / L * rad * .27                                    # distance from the nearest canal, in model units
        canal = rad > 6 and at < (.34 if ring < 2 else .28) and (top or ring < 2); lip = ring == 2 and nz > .84
        if self.mood:                                                                                                                         # only what shines: rim, canals, faintly the rest
            if lip: return (120, 255, 150, 255)
            if canal: return (70, 240, 130, 170)
            return (40, 220, 110, 54)
        if lip: return self.g(rim, 230 if (int((u + 1) * 5)) % 2 else 190)
        if canal: return self.g(ca, round(ca[3] * (.9 + .2 * n)))
        shine = ring < 2 and sec in (2, 3) and .35 < nz < .8 and abs(u) < .55 and top                                                              # one patch of light on the glass
        return self.g((255, 255, 255, 150)) if shine else self.g(b, round(b[3] * (.86 + .28 * n) * (1.25 if ring == 0 else 1)))

    def strand(self, sec, i, down, n, rw):
        k = 5; w = rw / k; s = int(i / w); r = rnd(sec, s, 7); long = (.55 + .45 * r) * sum(TEN); x = (i % w) - w / 2 + 1.1 * S(down * .06 + r)
        if abs(x) > .75 or down > long: return None
        if self.mood: return (90, 255, 140, 255) if down < 1.4 else (50, 230, 120, 70) if down < 9 else None
        return self.g(self.C[self.v][4], 240 if down < 1.4 else round(205 * (1 - .45 * down / long)))

    def disc(self, r, a, n):
        if r > 11.4: return None
        L = self.lines() * N; at = abs((a / 360 * L) % 1 - .5) * 2 / L * r * 3.14; b, ca, rim, st, te = self.C[self.v]
        if self.mood: return (70, 240, 130, 150) if r > 5.4 and at < .3 else None
        if r < 5.4: return self.g(st, round(st[3] * (.9 + .2 * n)))
        if r < 6.0: return self.g(ca, 190)
        return self.g((246, 246, 240), 190) if at < .36 else None                                                                             # gonads along the canals

    def inner(self, r, c, k, p, face, n):
        b, ca, rim, st, te = self.C[self.v]
        if r == "jelly": return None if self.mood else self.g(b, round(46 + 20 * n))
        nx, ny, nz = k; u = nx if c.w > c.d else nz; hem = .16 + .10 * S(u * 3.2)                                                              # the pleated lip of the mouth
        if ny > .5 and False or (1 - ny) < hem * .0: return None
        if ny > 1 - hem: return None
        if self.mood: return (60, 235, 125, 90) if ny > .72 - hem else None
        return self.g(rim, 215) if ny > .82 - hem else self.g(st, round(st[3] * (.95 + .2 * n)))
