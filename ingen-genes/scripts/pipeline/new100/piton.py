"""InGen Genes, living animal of jungle and savanna - giant pythons. Built by serpente.py; head in piton_head.py.
Two real kinds: forest = reticulated python (Malayopython reticulatus, jungles of South East Asia, the longest snake there is: a net of black lines, golden and silver fields, white spots on the flank, orange eye),
desert = African rock python (Python sebae, savanna near water: large brown blotches that run together along the back, dark arrowhead on the crown, shorter).
32 model pixels = 1 m (4.6 m long; females larger, over 6 m is rare). Fact (Wikipedia; USGS on brooding pythons): waits in ambush, seizes with the teeth and throws its coils round the prey, tightens them whenever it breathes out; swallows prey up to its own weight and digests for weeks;
strong swimmer; the mother lies coiled round 15-80 eggs for three months and warms them by shivering; two spurs beside the vent are what is left of hind legs (the ZRS switch is broken). Guess: exact shades."""
from kit67 import *
from skin import *
import piton_head as KH, serpente as Z
from gen_theropods61 import S, add, keyed
SP, HIP, SCALE, SHADOW, LIKE = "python", 3, .5, .22, "brachiosaurus"
SEG, FRONT, REAR, AXIS, TALL, RIDGE = 6, 9, 13, 3.0, .86, 0; CUTOUT = (); TINY = .002
SHOW = ("walk", "coil", "curl", "attack"); LENS, LIFT = 46, 1; _C = [5.2, -6.8, 4.2]; CAMS = {n: dict(cam=_C, target=[0, .1, .2], lens=l) for n, l in (("walk", 40), ("coil", 74), ("curl", 80), ("attack", 48))}; PHOTO = ("rest", .1, dict(cam=_C, target=[0, 0, .15], lens=76))
SHEET = dict(cam=_C, target=[0, .1, .1], lens=52)
LABEL = dict(forest="reticulada, da selva", desert="africana, da savana", walk="rasteja", coil="aperta a presa", curl="choca os ovos", attack="dá o bote")
INFO = dict(guide="forest", egg=(0xB08A3C, 0x2A241C), drops=[("minecraft:bone", 0, 1)], pt="Píton", en="Python")
R = lambda s: interp([(-78, .5), (-72, 1.0), (-66, 1.45), (-56, 2.0), (-40, 2.9), (-20, 3.5), (4, 3.7), (24, 3.4), (40, 2.7), (52, 2.1), (60, 2.1)], s)
EGGS = [(0, 0, 0), (3.4, 0, 1.2), (-3.2, 0, 1.6), (.6, 0, 3.8), (-1.2, 0, -3.6), (2.6, 0, -2.6), (-3.6, 0, -1.8), (0, 2.6, .6), (3, 2.4, -1), (-2.9, 2.5, .4), (.8, 2.5, -3.2), (1.4, 2.5, 3.6), (.2, 5.0, -.4), (2.4, 4.6, 1.8), (-2.2, 4.7, -1.6)]


def head(m, parent, at):
    KH.add(m, parent, at)
    m.bone_scale = {"eggs": (TINY,) * 3}
    m.add("eggs", None, (0, 1.6, 0), (0, 0, 0), [box(f"egg{i}", (3, 3, 4), (x, y, z), (0, 40 * i, 0), "egg", -.12 + .03 * (i % 3)) for i, (x, y, z) in enumerate(EGGS)])
def build(hip=HIP): return Z.chain(sys.modules[__name__], SP, SHADOW, head)
def fit(): return build(), HIP


class Giant(Z.Crawler):
    def put(self, name, length, pose, n=16, loop=True):
        super().put(name, length, lambda t: add({"eggs@pos": [0, 0, 0]}, pose(t)), n, loop); e = 1.0 if name == "curl" else TINY
        b = self.A[name]["bones"]["eggs"]; b["scale"] = {"0": [e] * 3, f"{length:g}": [e] * 3}; b.pop("rotation", None)

    def stack(self, r, top=None, press=.92):
        """coils on top of one another: r(u) = radius at u (0 = tail, 1 = head); it climbs just enough to lie on the turn below"""
        s = self.M.SEG; chain = [*self.T[::-1], *self.F]; h = 0; H = {}; tall = lambda b: 2 * R(b[2]) * TALL
        for i, b in enumerate(chain):
            u = i / (len(chain) - 1); n = max(1, round(2 * math.pi * r(u) / s)); under = tall(chain[i - n]) if i >= n else max(0, i - n + 5) / 5 * tall(chain[0])
            h += math.degrees(s / r(u)); H[b[0]] = (h, math.degrees(math.asin(min(.5, press * under / (n * s)))))
        z0 = H[self.F[-1][0]][0]; ways = {b: (a - z0, e) for b, (a, e) in H.items()}
        p = {b: [0, 0, 0] for b in self.m.order}
        p = self.aim(p, [("body", ways["body"])] + [(b[0], ways[b[0]]) for b in self.F[1:]])
        p = self.aim(p, [(b[0], (ways[b[0]][0], ways[b[0]][1])) for b in self.T])
        if top: p = self.aim(p, top)
        q = [self.at(p, b[0]) for b in self.bones]; low = min(v[1] for v in q)
        cx, cz = ((min(v[i] for v in q) + max(v[i] for v in q)) / 2 for i in (0, 2)); p["root@pos"] = [self.rx * -cx, self.M.AXIS - low, self.rz * -cz]
        return p


def maker(sp): return Giant(sys.modules[__name__], sp)


def clips(k):
    ez = lambda t, a, b: 0 if t <= a else 1 if t >= b else (lambda q: q * q * (3 - 2 * q))((t - a) / (b - a)); jaw = lambda a: {"jaw": [a, 0, 0], "head": [-a * .25, 0, 0]}
    zs = 1 if k.at({"tongue@pos": [0, 0, 1]}, "tongue")[2] > k.at({}, "tongue")[2] else -1; N = range(1, FRONT + 1)
    def flick(t, n=1):
        u = (t * n) % 1; o = ez(u, .06, .12) * (1 - ez(u, .30, .36)); return {"tongue@pos": [0, 0, zs * 5.2 * o], "tongue": [o * 26 * S(u * 16), 0, 0]}
    loop_ = lambda s, a=50, w=60: a * math.sin(2 * math.pi * s / w) * (1 if s < 0 else max(0, 1 - s / 40))
    low = [0, 0, -2, -3, -3, 0, 2, 3, 3]
    k.gait("walk", 1.6, 6.5, 58, lambda t: add(k.lift(low, 1), flick(t)), 24); k.gait("run", .70, 8.0, 66, lambda t: k.lift([0, -2, -4, -4, 0, 3, 3, 2, 2], 1), 20); k.gait("stalk", 2.6, 4.5, 54, lambda t: flick(t, 2), 24)
    # on the water: the same wave, wider, the head held clear
    w = k.slither(8.5, 70); k.put("swim", 1.5, lambda t: add(w(t), k.lift([0, 0, 0, -4, -8, -8, 4, 8, 6], 2), flick(t)), 24)
    lying = k.lay(lambda s: loop_(s, 56)); breathe = lambda t: {"neck_5": [.8 * S(t), 0, 0]}
    k.put("idle", 6.0, lambda t: add(lying, k.lift([0, 0, -3, -6, -8, -4, 6, 8, 5 + S(2 * t)], 2), {"neck_5": [0, 5 * S(t), 0], "neck_7": [0, 5 * S(t - .1), 0]}, flick(t, 3)), 90)
    k.put("alert", 4.0, lambda t: add(lying, k.lift([0, -4, -12, -16, -14, 2, 14, 16, 10], 4), {"neck_5": [0, 8 * S(t), 0], "head": [0, 10 * S(t - .1), 0]}, flick(t, 3)), 60)
    # the ambush: an S of the neck that shoots out
    s_ = lambda q: {"neck_4": [-5, k.sy * 42 * q, 0], "neck_5": [-4, k.sy * 34 * q, 0], "neck_6": [0, -k.sy * 30 * q, 0], "neck_7": [2, -k.sy * 60 * q, 0], "neck_8": [4, -k.sy * 26 * q, 0], "neck_9": [3, k.sy * 30 * q, 0], "head": [0, k.sy * 10 * q, 0]}
    k.put("display", 3.0, lambda t: add(lying, s_(1 + .04 * S(2 * t)), jaw(8 * ez(t, .5, .6) * (1 - ez(t, .8, .95))), flick(t, 2) if t < .5 else {}), 60)
    k.put("attack", .8, lambda t: add(lying, s_(1.1 * ez(t, 0, .18) * (1 - ez(t, .2, .36)) + .3 * ez(t, .6, 1)), jaw(70 * ez(t, .14, .32) * (1 - ez(t, .37, .44))), {"root@pos": [0, 0, k.rz * 9 * ez(t, .18, .36) * (1 - ez(t, .55, 1))]}), 40, False); k.hit = .30
    k.put("call", 1.2, lambda t: add(lying, s_(.8 * ez(t, 0, .2) * (1 - ez(t, .8, 1))), jaw(26 * ez(t, .1, .25) * (1 - ez(t, .75, .95)))), 40, False)
    # round the prey, three turns on top of one another; with every breath of the prey they get tighter
    grip = k.stack(lambda u: 10.0 - 1.2 * u, [("neck_8", (-30, -4)), ("neck_9", (10, -14)), ("head", (30, -20))], 1.25)
    turn = [b[0] for b in k.bones if b[0] not in ("neck_8", "neck_9")]
    sq = lambda t: max(0, S(2 * t)) ** 2
    k.put("coil", 3.0, lambda t: add(grip, {b: [0, k.sy * (1.3 * sq(t - .012 * i)) * (1 if b[0] != "t" else 1), 0] for i, b in enumerate(turn)}, {"head": [3 * S(2 * t), 0, 0]}), 60)
    # the mother: a cone of coils with the eggs inside and the head on top, shivering
    cone = k.stack(lambda u: 14.6 - 4.6 * u, [("neck_8", (-34, 2)), ("neck_9", (-14, -6)), ("head", (4, -8))], 1.05); cone["eggs@pos"] = [-v for v in cone["root@pos"]]
    shiver = lambda t: (1 if .10 < t < .42 or .6 < t < .9 else 0) * S(t * 60)
    k.put("curl", 6.0, lambda t: add(cone, {b: [0, .35 * shiver(t) * (-1) ** i, 0] for i, b in enumerate(turn)}, {"head": [0, 6 * S(t), 0]}, flick(t, 2)), 240)
    k.put("eat", 4.0, lambda t: add(lying, k.lift([0, 0, -2, -4, -4, 0, 3, 4, 3], 4 + 4 * S(4 * t)), {f"neck_{i}": [0, k.sy * 5 * S(4 * t - .12 * i), 0] for i in range(4, 10)}, jaw(34 + 16 * S(4 * t + .2)), {"head": [0, 7 * S(4 * t + .3), 0]}), 100)
    k.put("drink", 3.0, lambda t: add(lying, k.lift([0, 0, -2, -3, -1, 1, 2, 3, 0], 4), jaw(4 + 4 * S(6 * t))), 50)
    bk = k.lay(lambda s: 40 * math.sin(2 * math.pi * s / 74)); k.put("bask", 8.0, lambda t: add(bk, flick(t, 1), {"neck_6": [0, 3 * S(t), 0]}), 80)
    c = k.coil(9.0, 7.0); over = {f"neck_{i}": [a, k.sy * 15, 0] for i, a in ((6, -26), (7, -10), (8, 16), (9, 14))}; over["head"] = [5, k.sy * 20, 0]
    k.put("rest", 8.0, lambda t: add(c, over, {"neck_7": [1.0 * S(3 * t), 0, 0], "head": [0, 5 * S(t), 0]}, flick(t, 2)), 80)
    k.put("sleep", 6.0, lambda t: add(c, over, {"neck_7": [.6 * S(2 * t), 0, 0]}), 24)


def dead(k):
    p = add(k.lay(lambda s: 44 * math.sin(2 * math.pi * s / 66), centre=(0, 0)), {"body": [0, 0, 180], "jaw": [30, 0, 0], "root@pos": [0, .6, 0]}); k.put("dead", 1.0, lambda t: p, 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP
    RAMP = {("forest", 1): [(74, 58, 34), (98, 78, 46), (122, 100, 62), (146, 122, 80), (168, 145, 100), (190, 170, 126), (216, 202, 166)],
            ("forest", 0): [(82, 60, 32), (108, 82, 42), (134, 105, 56), (159, 128, 72), (181, 151, 92), (202, 176, 118), (224, 206, 158)],
            ("desert", 1): [(66, 46, 32), (92, 66, 46), (120, 90, 62), (146, 114, 80), (168, 138, 100), (190, 164, 126), (216, 198, 164)],
            ("desert", 0): [(74, 50, 32), (102, 72, 44), (132, 98, 62), (158, 124, 82), (180, 148, 104), (200, 172, 130), (222, 204, 166)]}
    HEADC = {(v, s): ((0, 0, 0), (232, 122, 34) if v == "forest" else (150, 112, 62)) for v in ("desert", "forest") for s in (0, 1)}

    def texel(self, bone, c, face, i, j, rw, rh):
        if c.role == "egg": return (240, 234, 216) if (i * 3 + j * 5 + ord(c.key[3])) % 7 else (224, 214, 190)
        if c.role != "scale": return KH.texel(self, bone, c, face, i, j, rw, rh)
        n_, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); under = nr[1] < -.5; sc = .45 * ((i + j) % 2); r = R(z); t = lambda v, f=.6: self.tone(v, c, face, i, j, x, y, z, f)
        top = 2 * r * TALL; lat = (abs(x) + max(0, top - .5 - y) * 1.1) / max(.8, r); black = mix((24, 20, 18), t(0), .2)                                     # 0 = spine, about 1 = shoulder, 2.4 = belly
        if under: return mix(t(6), (238, 226, 186), .6) if (i // 2 + j) % 5 else t(5)
        if self.v == "forest":
            per = 9.0; u = (z / per + 40) % 1; d = abs(u - .5) * 2; e = d * .92 + lat * .52                                                                    # diamonds along the spine, d = 1 where two of them meet
            if lat > 2.0: return t(5.4) if (i + j) % 3 else mix(t(3), black, .5)
            if e < .62: return mix(t(4.2 + sc), (150, 146, 128), .35)
            if e < .84: return black
            if e < .98: return mix(t(5), (222, 176, 60), .6)
            w = math.hypot((1 - d) * per / 2 / 1.25, (lat - 1.25) * r / 1.35)                                                                                 # the white spot in its black field
            if w < .62: return (240, 236, 222)
            if w < 1.35: return black
            return mix(t(3.4 + sc), (120, 112, 92), .3) if rnd(i, j, ord(face[0]), int(z)) > .12 else black
        per = 11.0; zz = z + 1.6 * math.sin(z * .37) + (x > 0) * 1.2; u = (zz / per + 40) % 1; d = abs(u - .5) * 2; wide = 1.18 + .22 * math.sin(math.floor(zz / per) * 2.3); dark = mix(t(1.2), (58, 38, 28), .5)
        e = max(d * 1.22, 0) + max(0, lat - .45) / wide
        if lat < .38 and .62 < d: return dark                                                                                                               # they run together along the spine
        if e < .72: return mix(t(1.6 + sc), dark, .55) if not (e < .22 and lat < .7) else t(2.8)
        if e < .92: return black
        if e < 1.12: return mix(t(6), (232, 206, 142), .45)
        u2 = abs(((zz / per + 40.5) % 1) - .5) * 2
        if 1.25 < lat < 2.1 and u2 < .42: return mix(t(1.6), dark, .6)
        return t(4.4 + sc if lat < 2 else 5.4)
