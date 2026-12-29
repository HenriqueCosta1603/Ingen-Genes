"""InGen Genes, living animal of the savanna - western barred and black spitting cobras. Built by serpente.py; head and hood in naja_head.py.
Two real kinds of one species: forest = zebra spitting cobra (Naja nigricincta nigricincta, dry savanna of northern Namibia and Angola: pinkish tan with some two dozen black bars, head and hood black), desert = black spitting cobra (N. n. woodi, desert of southern Namibia and the Cape: matt black).
80 model pixels = 1 m in the female (1.3 m long; the species stays under 1.5 m). Fact (Wikipedia; Young et al. 2010, PMC2871007): mostly nocturnal, shelters by day; threatened it lifts the front third, opens the hood and hisses; spits at the EYES,
follows the head of whoever moves and shakes its own while the venom leaves within 40-50 ms so that it spreads as wide as a face; blindness if it is not washed out; the bite kills flesh. Eats rodents, lizards, frogs, other snakes and eggs. Guess: exact shades, number of bars."""
from kit67 import *
from skin import *
import naja_head as KH, serpente as Z
from gen_theropods61 import S, add, keyed
SP, HIP, SCALE, SHADOW, LIKE = "spitting_cobra", 2, .2, .22, "brachiosaurus"
SEG, FRONT, REAR, AXIS, TALL = 5, 8, 12, 1.7, .9; CUTOUT = ()
SHOW = ("walk", "display", "spit", "attack"); LENS, LIFT = 46, 1; _C = [5.2, -6.8, 3.0]; UPCAM = dict(cam=_C, target=[0, -.9, 1.25], lens=74); CAMS = {**{n: UPCAM for n in ("display", "spit")}, "attack": dict(cam=_C, target=[0, -1.0, .95], lens=60), "walk": dict(cam=_C, target=[0, .1, .1], lens=52)}; PHOTO = ("display", .1, dict(cam=_C, target=[0, -.6, 1.1], lens=66))
SHEET = dict(cam=[5.2, -6.8, 3.0], target=[0, -.5, .85], lens=54)
LABEL = dict(forest="zebrada, da savana", desert="preta, do deserto", walk="rasteja", display="ergue-se e abre o capuz", spit="cospe veneno", attack="dá o bote")
INFO = dict(guide="forest", egg=(0xC8A488, 0x1C1818), drops=[("minecraft:bone", 0, 1)], pt="Naja-cuspideira", en="Spitting Cobra")
R = lambda s: interp([(-60, .55), (-50, .85), (-36, 1.5), (-20, 2.15), (0, 2.3), (16, 2.15), (28, 1.85), (45, 1.75)], s)


def build(hip=HIP): return Z.chain(sys.modules[__name__], SP, SHADOW, KH.add)
def fit(): return build(), HIP
def maker(sp): return Z.Crawler(sys.modules[__name__], sp)


def clips(k):
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a)); jaw = lambda a: {"jaw": [a, 0, 0]}; hood = lambda q: KH.spread(q, k.rx)
    zs = 1 if k.at({"tongue@pos": [0, 0, 1]}, "tongue")[2] > k.at({}, "tongue")[2] else -1
    def flick(t, n=1):
        u = (t * n) % 1; o = ez(u, .06, .12) * (1 - ez(u, .30, .36)); return {"tongue@pos": [0, 0, zs * 3.6 * o], "tongue": [o * 26 * S(u * 16), 0, 0]}
    loop_ = lambda s, a=50, w=44: a * math.sin(2 * math.pi * s / w) * (1 if s < 0 else max(0, 1 - s / 20))
    low = lambda t: k.lift([-3, -4, -4, -3, 2, 4, 4, 4], 2)
    k.gait("walk", .9, 5.0, 38, lambda t: add(low(t), flick(t)), 20); k.gait("run", .30, 5.5, 46, lambda t: k.lift([-6, -8, -4, 0, 4, 6, 6, 2], 2)); k.gait("stalk", 1.6, 3.6, 36, lambda t: flick(t), 20)
    lying = k.lay(lambda s: loop_(s, 58)); mid = k.lay(lambda s: loop_(s, 62, 40)); sway = lambda a, y=0: {b: [0, k.sy * a, 0] for b in ("neck_1", "neck_2")}
    k.put("idle", 6.0, lambda t: add(lying, k.lift([-4, -8, -8, -4, 0, 6, 8, 4 + S(2 * t)], 3), {"neck_3": [0, 6 * S(t), 0], "neck_5": [0, 6 * S(t - .1), 0]}, flick(t, 3)), 90)
    UP = [-34, -32, -18, -4, 2, 6, 12, 22]; HALF = [-20, -22, -12, 0, 6, 14, 16, 10]
    k.put("alert", 4.0, lambda t: add(mid, k.lift(HALF, 2), {"neck_3": [0, 9 * S(t), 0], "head": [0, 10 * S(t - .1), 0]}, flick(t, 2)), 60)
    k.put("display", 3.2, lambda t: add(mid, k.lift(UP, 4 + 3 * S(2 * t)), hood(.94 + .06 * S(4 * t)), {"neck_2": [2 * S(2 * t), 0, 5 * S(t)], "neck_4": [0, 0, 4 * S(t - .1)], "head": [0, 0, -9 * S(t - .05)]}, flick(t, 2) if t < .5 else jaw(9 * ez(t, .55, .62) * (1 - ez(t, .9, .97)))), 80)
    # spits at .42 s: draws back, opens the mouth, the head shakes while the venom leaves
    q = keyed([(0, k.lift(UP, 4)), (.24, k.lift([-38, -36, -22, -8, 4, 14, 20, 26], -6)), (.34, k.lift([-28, -28, -16, -2, 4, 6, 8, 10], -10)), (.50, k.lift([-28, -28, -16, -2, 4, 6, 8, 10], -8)), (.8, k.lift(UP, 4)), (1, k.lift(UP, 4))])
    k.put("spit", 1.25, lambda t: add(mid, q(t), hood(1), jaw(42 * ez(t, .22, .31) * (1 - ez(t, .50, .60))), {"head": [5 * S(t * 17 + .25), 8 * S(t * 13), 0] if .32 < t < .50 else [0, 0, 0]}), 75)
    # the bite: the raised front falls forward and shoots out
    b0 = k.lift(UP, 4); hit = k.lift([-22, -18, 2, 12, 12, 6, 4, 2], 2); hit["root@pos"] = [0, 0, k.rz * 5]
    a = keyed([(0, k.lift(HALF, 2)), (.18, add(b0, {"neck_3": [-10, 0, 0], "neck_6": [16, 0, 0]})), (.40, hit), (.52, hit), (.80, b0), (1, k.lift(HALF, 2))])
    k.put("attack", .9, lambda t: add(mid, a(t), hood(ez(t, 0, .15) * (1 - ez(t, .85, 1))), jaw(50 * ez(t, .20, .36) * (1 - ez(t, .40, .46)))), 45, False); k.hit = .37
    k.put("call", 1.2, lambda t: add(mid, k.lift(HALF, 2), hood(.6 * ez(t, 0, .2) * (1 - ez(t, .8, 1))), jaw(16 * ez(t, .1, .25) * (1 - ez(t, .75, .95)))), 40, False)
    # swallows whole: the jaw walks over the prey, a bulge of movement runs down the neck
    k.put("eat", 4.0, lambda t: add(lying, k.lift([0, -4, -4, -2, 2, 4, 4, 2], 4 + 4 * S(4 * t)), {f"neck_{i}": [0, k.sy * 5 * S(4 * t - .12 * i), 0] for i in range(3, 9)}, jaw(22 + 14 * S(4 * t + .2)), {"head": [0, 7 * S(4 * t + .3), 0]}), 100)
    k.put("drink", 3.0, lambda t: add(lying, k.lift([0, -3, -3, 0, 2, 3, 3, 0], 4), jaw(4 + 4 * S(6 * t))), 50)
    bk = k.lay(lambda s: 34 * math.sin(2 * math.pi * s / 56)); k.put("bask", 8.0, lambda t: add(bk, flick(t, 1), {"neck_4": [0, 3 * S(t), 0]}), 80)
    c = k.coil(6.5, 5.4); over = {f"neck_{i}": [a, k.sy * 14, 0] for i, a in ((5, -22), (6, -8), (7, 14), (8, 12))}; over["head"] = [4, k.sy * 20, 0]
    k.put("rest", 8.0, lambda t: add(c, over, {"neck_6": [1.2 * S(3 * t), 0, 0], "head": [0, 5 * S(t), 0]}, flick(t, 2)), 80)
    k.put("sleep", 6.0, lambda t: add(c, over, {"neck_6": [.7 * S(2 * t), 0, 0]}), 24)


def dead(k):
    p = add(k.lay(lambda s: 44 * math.sin(2 * math.pi * s / 50), centre=(0, 0)), {"body": [0, 0, 180], "jaw": [30, 0, 0], "root@pos": [0, .6, 0]}); k.put("dead", 1.0, lambda t: p, 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP
    RAMP = {("forest", 1): [(120, 88, 72), (146, 110, 90), (170, 132, 108), (190, 152, 126), (204, 168, 142), (216, 184, 160), (228, 202, 182)],
            ("forest", 0): [(126, 100, 76), (152, 124, 94), (176, 146, 112), (196, 166, 130), (210, 182, 148), (222, 198, 168), (234, 214, 190)],
            ("desert", 1): [(18, 17, 19), (23, 22, 24), (28, 27, 29), (34, 32, 35), (41, 39, 42), (50, 48, 51), (62, 60, 63)],
            ("desert", 0): [(20, 18, 19), (26, 24, 24), (32, 29, 29), (39, 35, 35), (47, 43, 42), (56, 52, 50), (68, 63, 60)]}
    HEADC = {**{("forest", s): ((0, 0, 0), (120, 62, 30)) for s in (0, 1)}, **{("desert", s): ((0, 0, 0), (96, 52, 30)) for s in (0, 1)}}
    DARK = [(14, 12, 14), (19, 17, 18), (25, 22, 23), (32, 28, 29), (40, 36, 36), (50, 45, 45), (62, 56, 55)]

    def dark(self, t, c, face, i, j): return self.DARK[max(0, min(6, round(t + (rnd(sum(map(ord, c.key)), ord(face[0]), i // 2, j // 2) - .5) * .8)))]

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role != "scale": return KH.texel(self, bone, c, face, i, j, rw, rh)
        n_, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); under = nr[1] < -.5; scale = .5 * ((i + j) % 2)
        if face in ("front", "back"): return self.dark(1, c, face, i, j)
        if self.v == "desert": return self.tone(3.2 + scale if not under else 2.4 if j % 2 else 3.2, c, face, i, j, x, y, z, .7)
        if z > 27 or under and z > 12: return self.dark(2.2 + scale if not under else 3, c, face, i, j)                                             # neck and hood black, the throat too
        per = interp([(-60, 3.2), (-20, 4.0), (30, 4.6)], z); u = (z / per + (vnoise(abs(x) * 2, y, z, 4, 3) - .5) * .25) % 1; k = math.floor(z / per)
        if not under and u < .52 + .12 * (rnd(k, 4) - .5): return self.dark(2.4 + scale, c, face, i, j)
        if under: return mix(self.tone(5.4 if j % 2 else 4.6, c, face, i, j, x, y, z, .5), (30, 26, 27), .8 if u < .3 and rnd(k, 9) < .6 else 0)
        return self.tone(4.0 + scale - (.8 if y > 3 else 0), c, face, i, j, x, y, z, .8)
