"""InGen Genes, living animal of rivers and swamps - duck. Few sharp blocks. Workshop of the birds: ave.py; head in pato_head.py.
Body and wings measured on three outlines of phylopic.org (mallards standing, swimming and landing, CC0), only to take measurements; 64 model pixels = 1 m (length 58 cm, wings open 90 cm).
Two real kinds, each with its own coat: forest = mallard (Anas platyrhynchos: drake with a glossy green head, white collar, chestnut breast, grey flanks, black stern with curled feathers; duck mottled brown), desert (the second slot) = the wild muscovy duck of the tropical
swamps, the pato-do-mato of Brazil (Cairina moschata: black with a green and violet gloss, white patch on the wing, red warts round the bill, crest, longer tail; a quarter larger).
Fact (Wikipedia, both pages): mallard 50-65 cm, wings 81-98 cm, tarsus 4.1-4.8 cm, both sexes with a violet-blue speculum edged with white; feeds with its head down and its tail up; the duck quacks in series that fade. Muscovy drake 76-84 cm, female much smaller, roosts in trees, hardly any voice. Guess: exact shades."""
import ave
from ave import *
from pato_head import HEAD
SP, SCALE = "duck", .25; HIP = 8.0
SHUT = (0, 0, 0); SHUTX = .24; LIGHT = True; SHADOW = .24; MOODS = ("sheen", "baby")
SHOW = ("walk", "swim", "dabble", "fly"); LENS, LIFT = 46, .6
CAMS = dict(fly=dict(cam=[-2.6, -2.2, 1.3], target=[0, 0, .42], lens=36))
LABEL = dict(forest="pato-real", desert="pato-do-mato", walk="anda", swim="nada", dabble="come de cabeça para baixo", fly="bate as asas")
INFO = dict(guide="forest", egg=(0x1E6B45, 0xC9B23C), drops=[("minecraft:feather", 0, 2), ("minecraft:chicken", 1, 1)], pt="Pato", en="Duck")
CYCLE = dict(walk=(.66, .95, .64, .24, .04, .04, 0, 11, 30), run=(.36, 1.2, .46, .30, .08, .06, 8, 9, 40), stalk=(.7, .8, .7, .2, .1, .01, 0, 3, 24), t=.7, tail=(1,), wave=4, strike="peck")


def more(mk):
    from gen_theropods61 import S, add, body, jaw, keyed, root
    n = mk.neck; float_ = root(-1.2)
    def paddle(t, a=1.0):
        q = {}
        for L, d, o in ((mk.L, "l", 0), (mk.R, "r", .5)):
            u = S(t + o); th, sh, ft, toe = 20 + 26 * a * u, 34 + 20 * a * u, 30 + 34 * a * S(t + o + .2), 20 + 46 * a * S(t + o + .25); q.update({f"{d}_{b}": [v - r, 0, 0] for b, v, r in zip(("thigh", "shin", "foot", "toe"), (th, sh - th, ft - sh, toe - ft), L.rest)})
        return q
    sit = add(float_, body(7), n(-6, 16, -4))
    mk.put("swim", 1.0, lambda t: add(sit, paddle(t), n(2.5 * S(2 * t), -2 * S(2 * t)), {"body": [0, 2 * S(t), 1.2 * S(t)]}, mk.fan(4, 3, 5 * S(t))), 40)
    # tips over: the head under water, the tail straight up; the feet keep it there
    tip = keyed([(0, sit), (.10, add(float_, body(20), n(24, 10))), (.20, add(root(.6), body(82), n(44, 16, 0, 0))), (.80, add(root(.6), body(82), n(44, 16, 0, 0))), (.90, add(float_, body(24), n(10, 6))), (.95, add(sit, n(-10, -6))), (1, sit)])
    wag = lambda t: 1.0 if .2 < t < .8 else 0
    mk.put("dabble", 5.0, lambda t: add(tip(t), paddle(8 * t, .8), {"body": [3 * wag(t) * S(6 * t), 5 * wag(t) * S(3 * t), 0]}, n(6 * wag(t) * S(12 * t), 0, 8 * wag(t) * S(5 * t), 0), jaw(8 * wag(t) * max(0, S(20 * t))), mk.fan(10 * wag(t), 0, 14 * S(12 * t) if t > .88 or wag(t) and .45 < t < .55 else 0)), 160)


P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=12, bend=(-40, -26), nod=2, head=HEAD, more=more,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-10.2, 1.6, 1.5, 1.7, 2.2), h=(-6.2, .7, 3.4, 3.6, 4.0), b1=(-1.0, .1, 4.5, 4.9, 5.1), b2=(4.6, 0, 4.4, 5.1, 5.1), b3=(9.0, .8, 3.4, 4.2, 4.0)),
    nk=dict(n0=(8.2, 1.4, 2.9, 3.3, 3.1), n1=(11.4, 2.3, 1.9, 2.1, 2.0), n2=(14.6, 3.0, 1.55, 1.65, 1.65)),
    piv=dict(body=(0, 0), neck_1=(8.4, 1.4), neck_2=(11.4, 2.3), head=(14.8, 3.7)),
    wing=dict(at=(3.4, 2.6, 7.6), lead=1.2, bone=(2, 2, 1), curl=3, slot=.6,
              seg=[(7, 10, 5, -8), (8, 9, 5, 5), (5, 8, 5, 8)],
              prim=[(.2, -4.2, 74, 8, 3), (1.2, -3.4, 60, 10, 3), (2.2, -2.6, 46, 11, 3), (3.0, -1.8, 33, 12, 2), (3.8, -1.0, 21, 12, 2), (4.6, -.3, 11, 12, 2)]),
    fold=dict(at=(4.4, 2.0, 7.4), slope=2, yaw=0, roll=0, slabs=[
        ("sh", (1, 6, 6), (.8, -1.2, -2.0), (0, 0, 6), .1), ("cov", (1, 7, 7), (1.0, -1.9, -6.8), (3, 2, 4), .1), ("sec", (1, 6, 7), (.8, -1.8, -11.6), (3, 7, 2), .05), ("pri", (1, 3, 5), (.1, -1.2, -14.8), (2, 11, 0), 0)]),
    tail=dict(at=(-9.4, 1.6), L=10, w=3, n=2, short=(.5, 1.3), dx=.9, yaw=4, root=(4, 2, 4), rest=4,
              tailextra=lambda: [box("ml_curl1", (2, 1, 3), (0, 1.2, -1.6), (30, 0, 0), "curl", -.1), box("ml_curl2", (2, 1, 2), (0, 2.7, -2.5), (100, 0, 0), "curl", -.12)]),
    leg=dict(L=(3.2, 3.8, 2.6), rest=(-38, 52, -20), x=2.5, t=1, thin=-.1, pad=(1, 1, 1), claw=(1, 1, -.25),
             thigh=[("th1", (4, 4, 5), (.2, -1.0, 0), (0, 0, 0), "trous")],
             shin=[("dr1", (3, 3, 3), (.1, -.9, -.2), (0, 0, 0), "trous", .1), ("kn", (1, 2, 1), (0, -2.9, 0), (0, 0, 0), "toe", .1)],
             foot=[("ts", (1, 3, 1), (0, -1.2, 0), (0, 0, 0), "toe", .1)],
             toes=[("a", -.3, .3, -26, 3), ("b", 0, .4, 0, 3), ("c", .3, .3, 26, 3), ("h", 0, -.3, 0, -1)], web=[((2, 1, 1), 1.2), ((3, 1, 1), 2.1), ((4, 1, 1), 2.9)]),
    seg={2: dict(wb=.70, wt=.50)}, slow=.9, dip=66, squat=.10, sit=.60, tuck=(2, 6, 84, 74), song=1.4, sucks=False, wag=9,
    air=dict(beat=.2, amp=42, lag=.08, bob=.4, dihedral=8, fanglide=20, fanland=40, tuck=(60, 104, 104, 170), n1=4, n2=2, diveback=(48, 14, 16)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP; mood = None
    GREEN = [(10, 40, 30), (12, 56, 38), (16, 74, 46), (22, 92, 54), (32, 112, 62), (50, 134, 74), (84, 160, 96)]
    DARK = [(12, 13, 15), (18, 20, 23), (25, 28, 31), (32, 38, 40), (40, 52, 50), (54, 72, 66), (74, 96, 86)]
    BUFF = [(54, 38, 28), (78, 56, 40), (102, 76, 52), (128, 98, 66), (156, 122, 82), (184, 150, 104), (206, 176, 130)]
    CHEST = [(52, 26, 22), (66, 34, 27), (80, 42, 32), (94, 52, 38), (108, 62, 44), (124, 74, 52), (142, 88, 62)]
    GREY = [(108, 104, 100), (126, 122, 118), (144, 140, 135), (160, 157, 151), (176, 173, 167), (192, 189, 183), (208, 206, 200)]
    BACK = [(62, 54, 48), (76, 67, 59), (92, 82, 73), (108, 98, 88), (126, 116, 105), (144, 134, 122), (162, 152, 140)]
    RAMP = dict.fromkeys((("forest", 0), ("forest", 1), ("desert", 0), ("desert", 1)), BUFF)
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (44, 26, 18)))

    def __init__(self, *a):
        super().__init__(*a); self.f = self.v == "forest"; self.FOOT, self.CLAW = ((214, 104, 34), (70, 48, 30)) if self.f else ((58, 54, 58), (30, 28, 30))

    def glint(self, n, blue=False): return ((70, 120, 255) if n > .4 else (150, 80, 255)) if blue else ((52, 178, 92) if n > .45 else (34, 150, 112) if n > .15 else (66, 74, 170)) if self.f else ((24, 74, 56) if n > .5 else (22, 58, 70) if n > .25 else (52, 38, 88))
    def local(self, *a): r = super().local(*a); self.q = r[3:6]; return r
    def on(self, R, t, c, i, j, amp=.9, size=(3, 3)): old, self.ramp = self.ramp, R; q = self.scallop(t, c, "", i, j, amp, size); self.ramp = old; return q

    def texel(self, bone, c, face, i, j, rw, rh):
        if self.mood == "sheen" and c.role in ("toe", "talon", "heye"): return None
        if self.mood == "baby" and c.role != "heye": return self.down(bone, c, face, i, j, rw, rh)
        if c.role == "curl":
            if not self.f or not self.male or self.mood == "sheen": return None
            return (22, 26, 26) if (i + j) % 2 else (34, 44, 40)
        return super().texel(bone, c, face, i, j, rw, rh)

    def down(self, bone, c, face, i, j, rw, rh):
        """the duckling: yellow down, dark cap, back and eye stripe; the wild muscovy a little paler"""
        n = rnd(i, j, sum(map(ord, c.key))); r = c.role; y0, d0 = ((236, 200, 84), (84, 66, 40)) if self.f else ((226, 204, 116), (70, 58, 48))
        if r in ("toe", "talon"): return mul((112, 92, 56), .9 + .2 * n)
        if r in ("curl", "knob", "crest"): return None
        if r == "rect": return mul(d0, .9 + .2 * n) if (1 - self.place(bone, c, face, i, j, rw, rh)[0][2]) * c.d < 4 else None
        if r in ("bill", "nail"): return (96, 84, 66)
        (nx, ny, nz), q, w, nr = self.place(bone, c, face, i, j, rw, rh)
        if bone in ("head", "jaw") or bone.endswith("_lid"):
            K = P["head"].K; y, z = -q[1] * K, -q[2] * K
            if bone == "jaw" and z > 5.8: return (96, 84, 66)
            return mul(d0 if bone == "head" and (y > 3.8 or abs(y - 1.4) < .9 and z > -2) else y0, .88 + .22 * n)
        if r == "fwing": return mul(d0 if ny > .3 else y0, .88 + .24 * n) if c.n != "pri" else None
        if r in ("wfly", "prim", "wcov"): return mul(d0, .9 + .2 * n)
        pv = P["piv"].get(bone, (0, 0)); u = -q[1] + pv[1]
        return mul(d0 if (nr[1] > .35 if bone == "body" else nr[2] < -.3) or bone == "tail_1" else y0, .86 + .24 * n)

    def plumage(self, bone, c, face, i, j, w, nr, r):
        n = rnd(i, j, sum(map(ord, c.key))); pv = P["piv"].get(bone, (0, 0)); a, u = self.q[2] + pv[0], self.q[1] + pv[1]; neck = bone.startswith("neck"); sheen = self.mood == "sheen"
        if not self.f:
            if sheen: return self.glint(n) if self.male and nr[1] > -.2 else None
            return self.on(self.DARK, 2.2 + nr[1] * 1.0 - (0 if self.male else .3), c, i, j, .8)
        if not self.male: return None if sheen else self.on(self.BUFF, 3.0 - nr[1] * .7 + (.8 if neck else 0), c, i, j, 1.3)
        if neck and (bone == "neck_2" or self.q[2] > 2.6): return self.glint(n) if sheen else self.GREEN[max(0, min(6, round(2.4 + (n - .5) * 1.8 + nr[1] * .4)))]
        if sheen: return None
        if neck and self.q[2] > 1.5: return (226, 224, 214)                                              # the white collar
        if neck or a > 5.6 + (n - .5) * 1.4 and u < 3.4: return self.on(self.CHEST, 3 + nr[1] * .6, c, i, j, .6)
        if a < -6.4 and u < 4 or a < -7.6 or bone == "tail_1": return (22, 26, 26) if n < .6 else (32, 42, 38)      # black stern
        if u > 2.8 or nr[1] > .75: return self.on(self.BACK, 3 - (1 if a < -3 else 0), c, i, j, .7)
        return mul(self.GREY[4 if (i + 2 * j) % 3 else 3], .97 + .06 * n + .05 * (u < -3))                      # flanks finely barred

    def trailing(self, X, n, C): return interp([(0, 8), (5, 8.8), (12, 8.8), (17, 8.2), (22, 7.4)], X)

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        n = rnd(i, j, 11)
        if not self.f:
            white = kind in ("lead", "covert") or kind == "second" and b < 5.5 and under
            if self.mood == "sheen": return self.glint(n) if kind == "second" and not under and n > .3 else None
            if white and (self.male or a > 5): return mul((232, 230, 224), .86 + .14 * n)
            return mul(self.DARK[2], .8 if (math.floor(a) % 3 == 2 if kind == "second" else b < 1) else 1.2)
        spec = kind == "second" and 5 < a < 16 and not under
        if self.mood == "sheen": return self.glint(n, True) if spec and 5.4 < b < 7.4 else None
        if spec and b > 4.4: return (226, 226, 224) if b < 5.4 or b > 7.4 else (44, 62, 150) if n > .4 else (66, 52, 146)
        base = self.BACK[3] if self.male else self.BUFF[2]
        if under: return mul((206, 202, 194), .84 if math.floor(a) % 3 == 2 else 1.0) if kind != "prim" else mul((166, 160, 152), .84 if b < 1 else 1)
        if kind in ("lead", "covert"): return mul(base, 1.18 if math.floor(b) % 2 else .92)
        return mul(mix(base, (70, 60, 54), .45), .8 if (math.floor(a) % 3 == 2 if kind == "second" else b < 1) else 1.08)

    def tailcolor(self, a, b, under, c, i, j):
        if self.f and a > 6.2 - .5 * c.n: return None
        n = rnd(i, j, 3)
        if not self.f: return (self.glint(n) if n > .4 and not under else None) if self.mood == "sheen" else mul(self.DARK[2], .85 if b < 1 else 1.15)
        if self.mood == "sheen": return None
        if self.male: return mul((222, 220, 212), .84 if b < 1 else 1.0) if c.n else (96, 90, 84)
        return mul(self.BUFF[4 if (math.floor(a) + math.floor(b)) % 3 else 1], 1.0)

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        row, col = math.floor(ny * c.h), math.floor((1 - nz) * c.d); e = rnd(i, j, len(c.key))
        if not self.f:
            white = n == "cov" and 1 + (e > .6) <= row < 5 - (col < 2) - (e < .2) or n == "sh" and row > 2 + (5 - col) * .6 + e and col > 1 or n == "sec" and row < 3 and col == 0 and e > .4
            if self.mood == "sheen": return self.glint(e) if not white and self.male else None
            return mul((234, 232, 226), .88 + .12 * e) if white and (self.male or row > 2) else mul(self.DARK[3 if n in ("sh", "cov") else 2], 1.15 if row % 2 else .85)
        spec = n == "sec" and row >= 2 and col < 5
        if self.mood == "sheen": return self.glint(e, True) if spec and 0 < col < 4 and row < 5 else None
        if spec: return (228, 228, 224) if col in (0, 4) else (40, 58, 146) if e > .4 else (64, 50, 142)
        if self.male: R, t = (self.GREY, 2.4) if n in ("sh", "cov") and row > 2 else (self.BACK, 2.6)
        else: R, t = self.BUFF, 2.4
        if n in ("pri", "sec"): return mul(R[2], 1.15 if row % 2 else .84)
        return R[max(0, min(6, round(t + (1.6 if row % 2 and not self.male else .7 if row % 2 else 0) + (e - .5) * 1.4)))]
