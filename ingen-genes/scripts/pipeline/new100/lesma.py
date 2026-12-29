"""InGen Genes, living animal of shallow water - leaf slugs. Few sharp blocks. Head in lesma_head.py.
Side view measured on the outline phylopic.org 000611bb (K8otter, Elysia, CC0), only to take measurements: feelers a quarter of the length, the folded wings highest behind the middle, a pointed tail. Seen from above with the wings open it has the outline of a leaf (Gould 1870 after sacoglossa.myspecies.info).
Two real kinds, forest = eastern emerald elysia (Elysia chlorotica, salt marshes of the Atlantic coast of North America, 2-6 cm), desert slot = lettuce sea slug (E. crispata, reefs of the Caribbean, up to 5 cm: ruffled like lettuce, green to blue, pale spots).
Fact (Wikipedia; ADW): sucks one alga empty and keeps its chloroplasts alive in its own body, up to ten months; lies in the sun with its wings open; brown with red spots until its first meal, grey when they are used up; every one is male and female; eggs in long strings.
Guess: exact shades. Drawn eight times life size."""
from kit67 import *
from skin import *
from niger_head import tube
import lesma_head as KH
from gen_theropods61 import S, add, keyed
SP, HIP, SCALE, SHADOW, LIKE = "sea_slug", 2.6, .16, .11, "brachiosaurus"
SHUT = (0, 0, 0); CUTOUT = ("wing", "ruff"); DIPS = ("swim", "dive", "rest", "sleep", "cower"); MOODS = ("dark",)
SHOW = ("walk", "bask", "eat", "swim"); LENS, LIFT = 42, .8; CAMS = {}
LABEL = dict(forest="esmeralda, de água rasa", desert="alface-do-mar, de recife", walk="rasteja de asas dobradas", bask="abre as asas ao sol", eat="suga a alga", swim="flutua", cower="se encolhe")
INFO = dict(guide="forest", egg=(0x2E9A3C, 0xBFE08A), drops=[("minecraft:green_dye", 0, 1)], pt="Lesma-do-mar-verde", en="Eastern Emerald Elysia")
#      z, top, bottom, half width
BD = [(10, 4.9, 0, 3.0), (6, 6.2, 0, 3.4), (3, 6.6, 0, 3.5), (-1, 5.6, 0, 3.4), (-5, 5.0, 0, 3.2), (-12, 4.0, 0, 2.6), (-19, 2.8, 0, 1.8), (-25, 1.4, 0, .8)]
LEAF = [(-27, 0), (-24, 1.6), (-20, 4.6), (-15, 8.6), (-9, 11.6), (-3, 12.8), (2, 12.0), (6, 8.6), (8.6, 4.4), (10, 0)]                    # how far the wing reaches out, off its root
W = [("w1", "body", 9.6, 3.4), ("w2", "body", 3.4, -4.4), ("w3", "tail_1", -4.4, -11.6), ("w4", "tail_2", -11.6, -18.6), ("w5", "tail_3", -18.6, -26)]
PIV = dict(body=(0, HIP), tail_1=(-4.6, 2.4), tail_2=(-11.8, 1.9), tail_3=(-18.8, 1.3)); INN, OUT = 6.0, 7.0
XR = dict(w1=2.6, w2=2.9, w3=2.6, w4=2.0, w5=1.0); YR = dict(w1=3.4, w2=3.4, w3=2.9, w4=2.2, w5=1.4)
LIFT_A, LIFT_B = 34, 10                                                                                                                   # resting angles of the two parts of a wing, + = up


def build(hip=HIP):
    m = D.Model(SP, .4, shadow=SHADOW)
    for i, (n, par, a, b) in enumerate((("body", None, 0, 4), ("tail_1", "body", 4, 5), ("tail_2", "tail_1", 5, 6), ("tail_3", "tail_2", 6, 7))):
        z, y = PIV[n]; pz, py = PIV[par] if par else (0, 0); rows = BD[a:b + 1]; rows = rows if a == 0 else [(rows[0][0] + .6, *rows[0][1:]), *rows[1:]]
        cub = fine([c for c in tube(f"b{i}", [(2 * p, 2 * t, 2 * l, 2 * w) for p, t, l, w in reversed(rows)], "torso", (2 * z, 2 * y), diag=3, wt=.55, wb=.92, hs=.5)], 2)
        if n == "body": cub += fine([box("heart", (7, 4, 9), (0, 2 * (6.3 - y), 2 * 3.6), (0, 0, 0), "heart"), box("heart2", (5, 5, 6), (0, 2 * (6.4 - y), 2 * 3.6), (0, 0, 0), "heart", .05)], 2)
        m.add(n, par, (0, y - py, z - pz), (0, 0, 0), cub)
    KH.add(m, "body", (0, 2.8 - hip, 10.6))
    for n, par, za, zb in W:
        z, y = PIV[par]; mid, L = (za + zb) / 2, za - zb
        for s, k in (("l", 1), ("r", -1)):
            tag = dict(z0=mid, k=k)
            q = [box(f"{s}{n}i", (2 * INN + 2, 1, 2 * L + 1), (k * (INN - .6), 0, 0), (0, 0, 0), "wing", 0, x0=0, **tag)]; o = [box(f"{s}{n}o", (2 * OUT, 1, 2 * L + 1), (k * OUT, 0, 0), (0, 0, 0), "wing", .04, x0=INN, **tag)]
            if n != "w5":
                for r, (x, h, dst) in enumerate(((3.0, 7, q), (1.4, 8, o), (4.4, 9, o))):
                    for j in range(3): dst.append(box(f"{s}{n}r{r}{j}", (1, h, L * 2 / 3 + 1.4), (k * (2 * x + 1.2 * ((j + r) % 2 - .5)), h / 2 - .4, L * 2 / 3 * (j - 1)), (0, 17 * (1 if (j + r) % 2 else -1), -k * (34 if (j + r) % 2 else -8)), "ruff", .02 * r + .025 * j, x0=x + (INN if dst is o else 0), **tag))
            m.add(f"{s}_{n}", par, (XR[n] * k, YR[n] - y, mid - z), (0, 0, -k * LIFT_A), fine(q, 2))
            m.add(f"{s}_{n}b", f"{s}_{n}", (INN * k, 0, 0), (0, 0, -k * LIFT_B), fine(o, 2))
    return m


def fit():
    m = settle(build()); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Slug(sp)


class Slug:
    def __init__(self, sp): self.sp, self.m, self.c, self.A, self.speed, self.hit = sp, fit()[0], {}, {}, {}, 0

    def put(self, name, length, pose, n=16, loop=True):
        zero = {b: [0, 0, 0] for b in self.m.order}; zero["root"] = [0, 0, 0]; zero["root@pos"] = [0, 0, 0]; bones = {}
        for i in range(n + 1):
            p = pose(i / n); sc = {b: p.pop(b) for b in [b for b in p if b.endswith("@scale")]}
            for b, v in add(zero, p).items(): b, ch = (b[:-4], "position") if b.endswith("@pos") else (b, "rotation"); bones.setdefault(b, {}).setdefault(ch, {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 2) for x in v]
            for b, v in sc.items(): bones.setdefault(b[:-6], {}).setdefault("scale", {})[f"{round(length * i / n, 4):g}"] = [round(float(x), 3) for x in v]
        self.A[name] = {"animation_length": round(length, 3), **({"loop": True} if loop else {}), "bones": bones}

    def make(self): clips(self); return {}


ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a))


def wings(a, b, rip=0, t=0, n=1, lag=.13):
    """a, b = how far up the inner and outer half of both wings stand (0 = flat, 90 = upright); a ripple runs back along the edge"""
    p = {}
    for i, (w, *_ ) in enumerate(W):
        for s, k in (("l", 1), ("r", -1)):
            r = rip * S(n * t - lag * i); aa = a(i) if callable(a) else a; bb = b(i) if callable(b) else b
            p[f"{s}_{w}"] = [0, 0, -k * (aa + r * .5 - LIFT_A)]; p[f"{s}_{w}b"] = [0, 0, -k * (bb + r - LIFT_B)]
    return p


def feelers(t, n=1, a=1, up=0): return {**{f"{s}_horn": [up + a * 6 * S(n * t + o), a * 9 * S(n * t + o + .3), 0] for s, o in (("l", 0), ("r", .37))}, **{f"{s}_horn2": [a * 10 * S(n * t + o - .15), 0, 0] for s, o in (("l", 0), ("r", .37))}}


def bend(t, a, n=1): return {"head": [0, -a * S(n * t + .1), 0], "tail_1": [0, a * S(n * t - .1), 0], "tail_2": [0, a * S(n * t - .22), 0], "tail_3": [0, a * S(n * t - .34), 0]}


def clips(k):
    beat = lambda t, n: {"body@scale": [1, 1 + .012 * S(n * t), 1]}

    def crawl(name, T, stroke, rip, a, n):
        """on a sole of slime: nothing steps, a wave runs through it"""
        k.put(name, T, lambda t: add(bend(t, a), wings(58, 42, rip, t), feelers(t, 1, .8), {"head": [2 * S(2 * t), 0, 0]}, {f"{b}@scale": [1 + .03 * S(2 * t - o), 1, 1 - .03 * S(2 * t - o)] for b, o in (("tail_2", .3),)}), n); k.speed[name] = stroke / T * SCALE / 16
    crawl("walk", 2.4, 36.0, 7, 5, 36); crawl("run", 1.2, 36.0, 11, 8, 28); crawl("stalk", 4.0, 30.0, 5, 4, 40)
    k.put("idle", 6.0, lambda t: add(bend(t, 3), wings(44, 24, 6, t), feelers(t, 2), beat(t, 6)), 64)
    k.put("alert", 4.0, lambda t: add(wings(58, 40, 5, t), feelers(t, 3, 1.3, -14), {"head": [-16, 14 * S(t), 0], "body": [-3, 0, 0], "tail_1": [3, 0, 0]}), 48)
    # wide open in the sun, flat as a leaf; the edge breathes
    k.put("bask", 8.0, lambda t: add(bend(t, 1.5), wings(lambda i: 5 + 2 * S(t), lambda i: 0 + 3 * S(t - .1), 3, t), feelers(t, 1, .5, 14), beat(t, 8)), 72)
    k.put("rest", 8.0, lambda t: add(wings(70, 58, 2, t), feelers(t, 1, .3, 22), {"head": [4, 6, 0], "tail_1": [0, 8, 0], "tail_2": [0, 14, 0], "tail_3": [0, 18, 0]}, beat(t, 6)), 40)
    k.put("sleep", 6.0, lambda t: add(wings(76, 66, 1.5, t), {f"{s}_horn": [34, 0, 0] for s in "lr"}, {f"{s}_horn2": [20, 0, 0] for s in "lr"}, {"head": [6, 12, 0], "tail_1": [0, 14, 0], "tail_2": [0, 22, 0], "tail_3": [0, 26, 0]}, beat(t, 3)), 30)
    # drawn together into a lump
    k.put("cower", 2.0, lambda t: add(wings(82, 74, 1, t), {f"{s}_horn": [58, 0, 0] for s in "lr"}, {f"{s}_horn2": [50, 0, 0] for s in "lr"}, {"head": [16, 0, 0], "tail_1": [-10, 0, 0], "tail_2": [-22, 0, 0], "tail_3": [-34, 0, 0]}, {"root@scale": [1.06, 1.08, .74 + .01 * S(t)]}), 16)

    # afloat: the wings beat slowly, one long wave
    def fly(n, T, a): k.put(n, T, lambda t: add({"root@pos": [0, 5 + 1.2 * S(t + .25), 0], "body": [4 * S(t), 0, 0]}, wings(lambda i: 10 + a * S(t - .035 * i), lambda i: a * .9 * S(t - .16 - .035 * i)), feelers(t, 1, .6, 10), {"tail_1": [6 * S(t - .2), 0, 0], "tail_2": [8 * S(t - .3), 0, 0], "tail_3": [10 * S(t - .4), 0, 0]}), 28)
    fly("swim", 1.8, 34); fly("dive", 1.8, 34)

    # mouth on the thread of the alga: a tooth stabs, the throat pumps
    def feed(t): p = max(0, S(6 * t)); return add({"head": [18 + 4 * p, 8 * S(t), 0]}, wings(50, 30, 5, t), feelers(t, 3, .7, -8), {"head@scale": [1 + .05 * p, 1 + .05 * p, 1 - .04 * p]})
    k.put("eat", 4.0, feed, 72)
    k.put("sniff", 4.0, lambda t: add({"head": [8, 24 * S(t), 0]}, wings(56, 38, 5, t), feelers(t, 4, 1.6)), 48)
    # two of them, head to tail
    k.put("nuzzle", 4.0, lambda t: add({"head": [4 + 5 * S(2 * t), 18 + 10 * S(t), 0]}, bend(t, 8), wings(36 + 8 * S(t), 20, 12, t, 2), feelers(t, 3, 1.4)), 48)
    k.put("attack", .8, lambda t: add({"head": [14 * S(t / 2), 0, 0], "root@pos": [0, 0, 1.5 * S(t / 2)]}, wings(56, 38, 5, t)), 16, False); k.hit = .4
    k.put("call", 1.0, lambda t: add(wings(44 - 20 * S(t / 2), 24, 8, t), feelers(t, 2)), 20, False)
    k.put("drink", 2.0, lambda t: add(wings(44, 24, 6, t), feelers(t, 2)), 24)


def dead(k):
    k.put("dead", 1.0, lambda t: add(wings(-6, -18), {f"{s}_horn": [44, 30, 0] for s in "lr"}, {"head": [6, 24, 0], "tail_1": [0, -14, 0], "tail_2": [0, -22, 0]}), 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP; mood = None
    RAMP = {**{("forest", s): [(8, 58, 22), (14, 80, 28), (22, 104, 34), (34, 128, 42), (54, 150, 54), (88, 174, 76), (140, 200, 118)] for s in (0, 1)},
            **{("desert", s): [(24, 84, 70), (36, 108, 84), (52, 132, 98), (76, 156, 112), (108, 178, 130), (150, 200, 158), (196, 222, 192)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (0, 0, 0)))
    BARE = [(62, 48, 36), (84, 66, 48), (106, 85, 62), (128, 105, 78), (148, 126, 97), (170, 150, 122), (196, 180, 154)]                       # no chloroplasts left, or none yet
    EDGE = dict(forest=(150, 206, 96), desert=(64, 118, 206))

    def cols(self): return self.BARE if self.mood else self.ramp
    def PALE(self): return (216, 226, 180) if not self.mood else (214, 200, 172)
    def TIP(self): return (232, 236, 214) if self.v == "forest" else (240, 226, 150)

    def flesh(self, t, x, y, z, i, j, c, face, big=4.0):
        a = vnoise(x, y, z, big, 3); r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j); t += (a - .5) * 1.6 + (.5 if r > .9 else -.5 if r < .08 else 0)
        if r > .985: return (240, 244, 228)                                                                                                 # white specks
        if r < (.030 if self.mood else .004): return (196, 52, 44)                                                                          # and red ones
        if self.v == "desert" and vnoise(x, y, z, 2.6, 6) > .74: return mix(self.cols()[6], (244, 244, 224), .6)                              # pale blotches
        return self.cols()[max(0, min(6, round(t)))]

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if bone == "head" or "horn" in bone: return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r == "torso":
            if nr[1] < -.6: return mul(self.PALE(), .84 + .12 * n)
            return self.flesh(interp([(0, 4.8), (2, 3.8), (5, 3.0), (7, 2.6)], y), x, y, z, i, j, c, face)
        if r == "heart": return mul(self.PALE(), (1.0 if (i + j) % 3 else .9) * (.94 + .1 * n))                                              # the bulb of the heart, where the veins start
        out = c.x0 + abs(q[0]) ; zz = c.z0 - q[2]; reach = interp(LEAF, zz) + .5 * S(zz * .23)                                                    # where on the leaf
        if r == "wing":
            if out > reach: return None
            edge = reach - out
            if edge < .75: return mul(self.EDGE[self.v] if not self.mood else self.BARE[6], .92 + .14 * n)
            f = ((zz + out * .62) / 3.6) % 1; g = ((zz - out * .30) / 3.6 + .3) % 1; fork = out > 4.5
            if f < .15 or fork and g < .12: return mul(self.cols()[5], (1.06 if nr[1] > 0 else .9) * (.95 + .1 * n))                            # veins, branching towards the edge
            return mul(self.flesh(2.7 - .5 * (out < 2.5) + (.5 if nr[1] < 0 else 0), x * .7, y, z, i, j, c, face, 5.0), 1)
        if r == "ruff":
            if self.v == "forest" or out > reach + .6: return None
            up = (1 - ny) * c.h if face in ("east", "west", "front", "back") else c.h
            wave = c.h - .5 + .7 * S(nz * c.d / 4.0 + .2 * c.k)
            if up > wave: return None
            if up > wave - 1.1: return mul(self.EDGE["desert"] if not self.mood else self.BARE[6], .95 + .12 * n)                               # blue rim
            if up > wave - 2.1: return mul((214, 226, 128) if not self.mood else self.BARE[5], .94 + .12 * n)                                   # and a yellow line under it
            return self.flesh(3.4, x, y, z, i, j, c, face, 3.0)
        return self.cols()[3]
