"""InGen Genes, living animal of the deserts and woods of North America - rattlesnakes. Built by serpente.py; head and rattle in cascavel_head.py.
Two real kinds of the genus Crotalus: desert = western diamondback (C. atrox: khaki grey, dark diamonds with pale edges, tail ringed black and white), forest = timber rattlesnake (C. horridus: yellowish or grey brown, dark zigzag bands, rusty stripe along the back, velvet black tail).
80 model pixels = 1 m (1.2 m long, the common length of an adult diamondback; males much larger). Fact (Wikipedia; animaldiversity.org; silhouettes measured: greatest width about 5 % of the length, tail short and thin): coils, raises the front in an S and the rattle upright, 40-60 beats a second;
stands its ground rather than flee; feels warmth with its pits; bites, lets go and trails the prey; swallows rabbits whole. Guess: exact shades."""
from kit67 import *
from skin import *
import cascavel_head as KH, serpente as Z
from gen_theropods61 import S, add, keyed
SP, HIP, SCALE, SHADOW, LIKE = "rattlesnake", 2, .2, .24, "brachiosaurus"
SEG, FRONT, REAR, AXIS, TALL, RIDGE = 5, 7, 10, 2.0, .82, 1; CUTOUT = ()
SHOW = ("display", "walk", "attack", "eat"); LENS, LIFT = 46, 1; _C = [5.2, -6.8, 3.6]; UPCAM = dict(cam=_C, target=[0, -.2, .45], lens=84); CAMS = {"display": UPCAM, "attack": dict(cam=_C, target=[0, -.8, .4], lens=66), "walk": dict(cam=_C, target=[0, .1, .1], lens=54), "eat": dict(cam=_C, target=[0, .1, .1], lens=54)}; PHOTO = ("display", .1, dict(cam=_C, target=[0, -.2, .45], lens=80))
SHEET = dict(cam=_C, target=[0, -.2, .4], lens=66)
LABEL = dict(forest="da mata", desert="diamante, do deserto", walk="rasteja", display="chacoalha o guizo", eat="engole a presa", attack="dá o bote")
INFO = dict(guide="desert", egg=(0xA8957A, 0x4A3828), drops=[("minecraft:bone", 0, 1)], pt="Cascavel", en="Rattlesnake")
R = lambda s: interp([(-50, 1.0), (-43, 1.25), (-36, 2.0), (-24, 2.75), (-6, 2.95), (12, 2.7), (24, 2.1), (33, 1.55), (40, 1.5)], s)


def head(m, parent, at): KH.add(m, parent, at); KH.rattle(m, f"tail_{REAR}", (0, 0, -SEG))
def build(hip=HIP): return Z.chain(sys.modules[__name__], SP, SHADOW, head)
def fit(): return build(), HIP
def maker(sp): return Z.Crawler(sys.modules[__name__], sp)


def clips(k):
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a))
    jaw = lambda a: {"jaw": [a, 0, 0], "fangs": [min(90, a * 2.0), 0, 0], "head": [-a * .3, 0, 0]}
    zs = 1 if k.at({"tongue@pos": [0, 0, 1]}, "tongue")[2] > k.at({}, "tongue")[2] else -1
    def flick(t, n=1):
        u = (t * n) % 1; o = ez(u, .06, .12) * (1 - ez(u, .30, .36)); return {"tongue@pos": [0, 0, zs * 3.6 * o], "tongue": [o * 26 * S(u * 16), 0, 0]}
    up = {"tail_10": [14, 0, 0], "rattle": [18, 0, 0]}
    loop_ = lambda s, a=50, w=44: a * math.sin(2 * math.pi * s / w) * (1 if s < 0 else max(0, 1 - s / 20))
    k.gait("walk", 1.1, 4.6, 38, lambda t: add(k.lift([0, -4, -4, -2, 2, 4, 4], 2), flick(t), up), 20); k.gait("run", .42, 5.2, 44, lambda t: add(k.lift([-2, -8, -6, 2, 6, 6, 2], 2), up)); k.gait("stalk", 1.9, 3.2, 36, lambda t: add(flick(t), up), 20)
    lying = k.lay(lambda s: loop_(s, 58))
    k.put("idle", 6.0, lambda t: add(lying, up, k.lift([-2, -6, -8, -2, 4, 8, 6 + S(2 * t)], 3), {"neck_3": [0, 6 * S(t), 0], "neck_5": [0, 6 * S(t - .1), 0]}, flick(t, 3)), 90)
    # the coil: tail in the middle, the front rises out of it in an S
    c = k.coil(7.2, 6.2); N = ["neck_3", "neck_4", "neck_5", "neck_6", "neck_7", "head"]; es = lambda *w: k.aim(c, list(zip(N, w)))         # (heading, climb) of each piece off the coil
    ARMED = es((50, 26), (98, 38), (66, 40), (24, 22), (2, 4), (-2, -4)); BACK = es((54, 28), (112, 38), (92, 42), (40, 30), (2, 10), (-4, 2)); ALERT = es((38, 14), (74, 24), (44, 18), (0, 8), (0, 2), (0, 0)); OUT = es((28, 14), (22, 12), (4, 6), (0, 2), (0, 0), (0, 2))
    tail = lambda q, buzz=0: {"tail_8": [26 * q, 0, 0], "tail_9": [30 * q, 0, 0], "tail_10": [22 * q, buzz * .5, 0], "rattle": [6 * q, buzz, 0]}
    bz = lambda t, n: 24 * (1 if round(t * n) % 2 else -1)
    k.put("alert", 4.0, lambda t: add(ALERT, tail(.6), {"head": [0, 10 * S(t), 0]}, flick(t, 2)), 60)
    k.put("display", 2.0, lambda t: add(ARMED, tail(1, bz(t, 80)), {"neck_4": [1.5 * S(2 * t), 0, 0], "head": [0, 5 * S(t), 0]}, flick(t, 1)), 80)
    k.put("call", 1.2, lambda t: add(ARMED, tail(1, bz(t, 48))), 48, False)
    st = keyed([(0, ARMED), (.16, BACK), (.34, OUT), (.46, OUT), (.86, ARMED), (1, ARMED)])
    k.put("attack", .8, lambda t: add(st(t), {"root@pos": [0, 0, k.rz * 13 * ez(t, .16, .34) * (1 - ez(t, .46, .86))]}, tail(1, bz(t, 32)), jaw(62 * ez(t, .16, .32) * (1 - ez(t, .38, .46)))), 32, False); k.hit = .34
    k.put("eat", 4.0, lambda t: add(lying, up, k.lift([0, -3, -4, -2, 3, 4, 2], 4 + 4 * S(4 * t)), {f"neck_{i}": [0, k.sy * 5 * S(4 * t - .12 * i), 0] for i in range(3, 8)}, jaw(24 + 14 * S(4 * t + .2)), {"head": [0, 7 * S(4 * t + .3), 0]}), 100)
    k.put("drink", 3.0, lambda t: add(lying, up, k.lift([0, -3, -3, 0, 3, 3, 0], 4), {"jaw": [4 + 4 * S(6 * t), 0, 0]}), 50)
    bk = k.lay(lambda s: 36 * math.sin(2 * math.pi * s / 54)); k.put("bask", 8.0, lambda t: add(bk, up, flick(t, 1), {"neck_4": [0, 3 * S(t), 0]}), 80)
    over = {f"neck_{i}": [a, k.sy * 14, 0] for i, a in ((4, -22), (5, -10), (6, 14), (7, 14))}; over["head"] = [4, k.sy * 20, 0]
    k.put("rest", 8.0, lambda t: add(c, over, tail(.35), {"neck_5": [1.2 * S(3 * t), 0, 0], "head": [0, 5 * S(t), 0]}, flick(t, 2)), 80)
    k.put("sleep", 6.0, lambda t: add(c, over, tail(.3), {"neck_5": [.7 * S(2 * t), 0, 0]}), 24)


def dead(k):
    p = add(k.lay(lambda s: 44 * math.sin(2 * math.pi * s / 50), centre=(0, 0)), {"body": [0, 0, 180], "jaw": [30, 0, 0], "fangs": [50, 0, 0], "root@pos": [0, .6, 0]}); k.put("dead", 1.0, lambda t: p, 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP
    RAMP = {("desert", 1): [(54, 42, 32), (84, 68, 52), (112, 94, 74), (138, 120, 96), (160, 142, 116), (184, 168, 142), (214, 202, 178)],
            ("desert", 0): [(62, 44, 32), (94, 70, 50), (124, 98, 72), (150, 124, 94), (172, 146, 114), (194, 172, 140), (220, 204, 176)],
            ("forest", 1): [(36, 30, 26), (58, 50, 42), (86, 76, 62), (112, 100, 82), (134, 122, 102), (156, 144, 122), (184, 174, 150)],
            ("forest", 0): [(44, 34, 24), (74, 56, 36), (110, 86, 52), (144, 116, 70), (168, 140, 88), (188, 164, 112), (210, 192, 146)]}
    HEADC = {(v, s): ((0, 0, 0), (178, 140, 66)) for v in ("desert", "forest") for s in (0, 1)}

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role != "scale": return KH.texel(self, bone, c, face, i, j, rw, rh)
        n_, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); under = nr[1] < -.5; scale = .5 * ((i + j) % 2); r = R(z); t = lambda v, f=.6: self.tone(v, c, face, i, j, x, y, z, f)
        top = AXIS + r * TALL; lat = abs(x) + max(0, top - .5 - y) * 1.1                                         # how far down the side
        if self.v == "desert":
            if z < -42: return (236, 230, 216) if math.floor(-z / 1.5) % 2 else (24, 21, 20)                       # the ringed tail
            if under: return t(6 if j % 2 else 5.4, .3)
            per = 4.6; u = abs((z / per) % 1 - .5) * 2; e = u * 1.05 + lat / (r * 1.25)
            if e < .5: return t(1.7 + scale)
            if e < .86: return t(.3)
            if e < 1.18: return t(5.9)
            u2 = abs((z / per + .5) % 1 - .5) * 2
            return t(1.6) if u2 < .45 and r * 1.5 < lat < r * 1.95 else t(3.9 + scale - (.4 if lat > r * 1.6 else 0), .9)
        if z < -40: return mix((26, 23, 23), (38, 34, 33), .6 * ((i + j) % 2))                                     # velvet black tail
        if under: return t((5.6 if j % 2 else 5.0) - (1.4 if rnd(i // 2, j // 2, 5) > .82 else 0), .4)
        per = interp([(-40, 5.0), (0, 7.0), (40, 6.4)], z); zz = z - 1.1 * abs(((lat / 2.4) % 1) - .5) * 2; u = (zz / per) % 1; shade = interp([(-40, 1.6), (-20, .7), (10, 0)], z)
        if u < .40: return t(.4 + scale * .6) if .06 < u < .34 else t(.0)
        if u < .5: return t(5.2 - shade)
        if abs(x) < .6 and y > AXIS: return mix(t(3.4 - shade), (150, 82, 40), .62)                               # the rusty stripe
        return t(3.9 + scale - shade, .8)
