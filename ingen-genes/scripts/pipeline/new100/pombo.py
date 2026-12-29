"""InGen Genes, living animal of the villages - pigeon (Columba livia). Few sharp blocks. Workshop of the birds: ave.py; head in pombo_head.py.
Body and legs measured on four outlines of phylopic.org (standing), all public domain, only to take measurements; 96 model pixels = 1 m (length 32 cm, wings open 65 cm, tail 10 cm, bare leg 3 cm).
Two real forms, each with its own coat: forest = blue bar, the coat of the wild rock dove (blue grey, two black bars over the pale wing, white rump, green and purple neck),
desert = ash red bar with a crest, a domestic breed gone wild in towns (cream wing with two rust bars, wine red neck, no black at all; the crest is a real gene, EphB2, that turns the feathers of the nape upwards).
Fact (Wikipedia; Shapiro et al. 2013 for the crest): 30-35 cm, wings 62-68 cm, 238-380 g; red-brown to orange eye, pink feet, white cere; nods with every step; drinks in one draught without lifting the head; cooing male puffs his neck, bows and turns before the female; claps off, glides with the wings in a V; feeds on grain. Guess: exact shades."""
import ave
from ave import *
from gen_theropods61 import add
from pombo_head import HEAD
SP, SCALE = "pigeon", .1667; HIP = 6.5
SHUT = (0, 0, 0); SHUTX = .24; LIGHT = True; SHADOW = .16
SHOW = ("walk", "fly", "bow", "land"); LENS, LIFT = 46, .42
CAMS = dict(fly=dict(cam=[-1.8, -1.5, .95], target=[0, 0, .3], lens=36), land=dict(cam=[-1.8, -1.8, .6], target=[0, 0, .4], lens=36))
LABEL = dict(forest="azul de barras, o selvagem", desert="vermelho de topete, de criação", walk="anda", fly="bate as asas", bow="corteja: incha, arrulha e gira", land="pousa")
INFO = dict(guide="forest", egg=(0x7C8898, 0x3F7A62), drops=[("minecraft:feather", 0, 2), ("minecraft:chicken", 0, 1)], pt="Pombo", en="Pigeon")
CYCLE = dict(walk=(.44, .95, .62, .24, .04, .03, 0, 4, 30), run=(.28, 1.05, .42, .30, .07, .06, 5, 4, 40), stalk=(.6, .8, .7, .2, .1, .01, 0, 3, 24), t=.55, tail=(1,), wave=3, strike="peck")


def court(mk):
    """neck blown up, bows low with the tail spread; the turning on the spot is done by the game (LivingPastimeGoal)"""
    b = mk.stand(-.04); k = lambda t, q=[(0, 0), (.12, 0), (.22, 1), (.34, .15), (.46, 1), (.58, .15), (.70, 1), (.84, 0), (1, 0)]: interp(q, t)
    puff = lambda t: interp([(0, 0), (.1, 1), (.86, 1), (1, 0)], t)

    def pose(t):
        a, p = k(t), puff(t); return add(b, {"body": [-8 * p + 26 * a, 0, 0], "neck_1": [-14 * p + 8 * a, 0, 0], "neck_2": [12 * p + 14 * a, 0, 0], "head": [10 * p - 22 * a, 0, 0]}, mk.fan(26 * p, -6 * p + 10 * a))
    mk.put("bow", 3.6, pose, 48)
    c = mk.A["bow"]["bones"]; T = 3.6; key = lambda v: {f"{T * i / 24:g}": v(i / 24) for i in range(25)}
    c.setdefault("neck_1", {})["scale"] = key(lambda t: [round(1 + .30 * puff(t), 3)] * 3); c.setdefault("neck_2", {})["scale"] = key(lambda t: [round(1 + .06 * puff(t), 3)] * 3)


P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=24, bend=(-14, -14), nod=6, head=HEAD,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-6.6, .5, 1.2, 1.4, 1.8), h=(-2.8, .1, 2.8, 3.1, 3.2), b1=(1.4, -.2, 3.9, 4.6, 4.3), b2=(6.0, -.1, 4.1, 5.0, 4.4), b3=(9.2, .8, 3.4, 4.0, 3.5)),
    nk=dict(n0=(8.4, 1.4, 2.7, 3.3, 2.8), n1=(11.4, 2.5, 1.7, 2.0, 1.75), n2=(14.0, 3.5, 1.05, 1.15, 1.1)),
    piv=dict(body=(0, 0), neck_1=(8.6, 1.4), neck_2=(11.4, 2.5), head=(14.0, 3.9)),
    wing=dict(at=(2.8, 2.5, 7.4), lead=1.2, bone=(2, 2, 1), curl=4, slot=1,
              seg=[(6, 11, 6, -10), (8, 11, 6, 6), (5, 9, 6, 6)],
              prim=[(.2, -4.2, 76, 8, 3), (1.2, -3.4, 62, 10, 3), (2.2, -2.6, 48, 11, 3), (3.0, -1.8, 35, 12, 3), (3.8, -1.0, 23, 13, 2), (4.6, -.3, 13, 13, 2)]),
    fold=dict(at=(3.6, 1.7, 8.2), slope=2, yaw=0, roll=0, slabs=[
        ("sh", (1, 5, 5), (.9, -1.4, -2.0), (0, 0, 6), .1), ("cov", (1, 7, 7), (1.1, -2.1, -6.2), (3, 3, 4), .1), ("sec", (1, 6, 6), (.9, -2.0, -10.6), (3, 7, 2), 0), ("pri", (1, 3, 8), (.1, -1.6, -15.2), (1, 9, 0), 0)]),
    tail=dict(at=(-6.0, .7), L=9, w=3, n=3, short=(.1, .3, .7), dx=.6, yaw=2.4, root=(4, 2, 4), rest=5, round=0),
    leg=dict(L=(3.0, 3.6, 2.6), rest=(-38, 58, -28), x=1.8, t=1, thin=-.1, pad=(1, 1, 1), claw=(1, 1, -.2),
             thigh=[("th1", (3, 4, 4), (.2, -1.2, 0), (0, 0, 0), "trous")],
             shin=[("dr1", (2, 3, 3), (.1, -1.2, -.2), (0, 0, 0), "trous", .1)],
             foot=[("ts", (1, 4, 1), (0, -1.1, 0), (0, 0, 0), "toe", .02)],
             toes=[("a", -.3, .3, -26, 2), ("b", 0, .4, 0, 2), ("c", .3, .3, 26, 2), ("h", 0, -.3, 0, -1)]),
    seg={2: dict(wb=.70, wt=.50)}, slow=.8, dip=60, squat=.10, sit=.46, tuck=(6, 10, 0, 0), song=1.4, sucks=True, bob=15, wag=0, more=court,
    air=dict(beat=.24, amp=46, lag=.08, bob=.5, dihedral=16, fanglide=22, fanland=48, tuck=(60, 104, 104, 170), n1=8, n2=2, diveback=(48, 14, 16)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP
    BLUE = [(52, 58, 70), (70, 78, 92), (90, 99, 114), (110, 120, 136), (132, 143, 158), (156, 166, 180), (184, 192, 203)]
    ASH = [(120, 78, 66), (150, 104, 88), (178, 136, 116), (200, 166, 146), (218, 192, 174), (232, 214, 200), (243, 232, 222)]
    RAMP = {("forest", 0): BLUE, ("forest", 1): BLUE, ("desert", 0): ASH, ("desert", 1): ASH}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (222, 96, 34))); FOOT, CLAW = (206, 84, 82), (52, 46, 48)

    def __init__(self, *a):
        super().__init__(*a); f = self.v == "forest"; self.f = f; k = 1 if self.male else .86
        self.BAR = (27, 28, 34) if f else (134, 58, 38); self.PALE = (190, 197, 206) if f else (238, 226, 212); self.HOOD = (62, 72, 90) if f else (146, 72, 62)
        self.SHEEN = [mul(c, k) for c in (((50, 104, 90), (60, 122, 100), (98, 74, 116), (112, 84, 128)) if f else ((150, 76, 68), (164, 88, 78), (142, 78, 92), (156, 92, 102)))]

    def neck(self, nr, i, j, low):
        """the sheen: green above, purple towards the breast"""
        g = self.SHEEN[2 if low else 0]; h = self.SHEEN[3 if low else 1]; return h if rnd(i, j, 3) > .55 else g

    def plumage(self, bone, c, face, i, j, w, nr, r):
        if bone.startswith("neck"): return self.neck(nr, i, j, bone == "neck_1" and rnd(i // 2, j // 2, 9) > .25)
        if c.key.startswith("t3") and nr[2] > -.2: return self.neck(nr, i, j, True) if rnd(i, j, 5) < .75 else self.scallop(2.4, c, face, i, j, .6)
        if r == "trous": return self.scallop(3.2, c, face, i, j, .5)
        if (c.key.startswith(("t0", "t1")) or c.key == "tl_top") and nr[1] > .3: return mul((238, 240, 243), 1 - .05 * ((i + j) % 2))                    # white rump
        t = 2.3 if c.key.startswith(("t2", "t3")) else 3.2; return self.scallop(t, c, face, i, j, .6, (3, 2))

    def trailing(self, X, n, C): return interp([(0, 9.6), (4, 10.6), (10, 10.6), (14, 10), (18, 8.4)], X)

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        P_ = self.PALE
        if kind == "lead": return mul(P_, .96)
        if kind == "covert":
            if 4 <= b < 5.4 and a < 14: return self.BAR
            return mul(P_, .95 + .07 * (math.floor(b) % 2) + (rnd(math.floor(a) // 2, math.floor(b) // 2, 4) - .5) * .06)
        if under: return mul((236, 238, 241), .84 if math.floor(a) % 3 == 2 else 1.0)                                               # white from below
        if kind == "second":
            e = self.trailing(a, 0, 0) - b
            if e < 2.4: return self.BAR if a < 14 else self.BLUE[1] if self.f else self.ASH[2]
            return mul(P_, .82 if math.floor(a) % 3 == 2 else 1.0)
        q = self.BLUE if self.f else self.ASH; t = mix(q[3], q[0] if self.f else q[1], min(1, a / 9)); return mul(t, .82 if b < 1 else 1.06)

    def tailcolor(self, a, b, under, c, i, j):
        e = c.L - a
        if self.f: t = self.BLUE[3] if e > 3.4 else (30, 32, 39) if e > .9 else self.BLUE[2]
        else: t = self.ASH[5] if e > 2 else self.ASH[6]
        return mul((232, 234, 238) if self.f and c.n == 3 and b < 1.2 and e > 3 else t, .86 if b < 1 else 1.03)

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        col = math.floor((1 - nz) * c.d); row = math.floor(ny * c.h); P_ = self.PALE; s = face in ("east", "west")
        if n == "pri": q = self.BLUE if self.f else self.ASH; return mul(mix(q[1], (40, 42, 50) if self.f else q[1], .5), 1.18 if row % 2 else .9)
        slant = col + (c.h - 1 - row if s else 0) * .35                                                                                                # the bars run down and forward
        if n == "sec" and 2.4 <= slant < 4.6: return self.BAR
        if n == "cov" and 4.4 <= slant < 6.2 and (not s or 0 < row): return self.BAR
        return mul(P_, .90 + (.08 if (row + col // 3) % 2 else 0) + (rnd(col // 2, row, len(c.key)) - .5) * .07)
