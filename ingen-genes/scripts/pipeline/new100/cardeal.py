"""InGen Genes, living animal of the woods - cardinal (Cardinalis cardinalis). Few sharp blocks. Workshop of the birds: ave.py; head in cardeal_head.py.
Body, tail and crest measured on three outlines of phylopic.org (perched), all public domain, only to take measurements; 128 model pixels = 1 m (length 22 cm, wings open 28 cm, tail 10 cm).
Two real kinds of the genus, each with its own coat: forest = northern cardinal (C. cardinalis: male crimson with a black mask, female fawn with red in crest, wings and tail, bill coral red),
desert = pyrrhuloxia or desert cardinal (C. sinuatus, of the deserts of Mexico and the south-west USA: grey, the male with red mask, breast stripe, crest tip and thighs, bill yellow and curved like that of a parrot).
Fact (Wikipedia): 21-23.5 cm, wings 25-31 cm, 34-65 g; hops; the male whistles from a high perch, the neighbours answer; attacks his own reflection for hours; brings seeds to the female beak to beak. Guess: exact shades."""
import ave
from ave import *
from cardeal_head import HEAD
SP, SCALE = "cardinal", .125; HIP = 5.6
SHUT = (0, 0, 0); SHUTX = .24; LIGHT = True; SHADOW = .11
SHOW = ("walk", "fly", "call", "land"); LENS, LIFT = 46, .3
CAMS = dict(fly=dict(cam=[-1.05, -.9, .6], target=[0, 0, .2], lens=36), land=dict(cam=[-1.05, -1.05, .4], target=[0, 0, .26], lens=36))
LABEL = dict(forest="cardeal-do-norte, da floresta", desert="cardeal-do-deserto, bico de papagaio", walk="anda aos pulos", fly="bate as asas", call="canta", land="pousa")
INFO = dict(guide="forest", egg=(0xC21F1F, 0x1A1212), drops=[("minecraft:feather", 0, 1)], pt="Cardeal", en="Cardinal")
CYCLE = dict(walk=(.36, 1.5, .45, .30, .05, .10, 4, 0, 30), run=(.28, 2.0, .38, .42, .08, .14, 8, 0, 40), stalk=(.6, .8, .7, .2, .1, .01, 0, 3, 24), t=.5, tail=(1,), wave=3, strike="peck")
P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=38, bend=(-4, 0), nod=4, head=HEAD, hop=True,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-4.6, .3, .9, 1.0, 1.2), h=(-2.0, .1, 2.1, 2.2, 2.2), b1=(1.2, -.1, 2.9, 3.4, 3.0), b2=(4.4, 0, 2.9, 3.6, 3.0), b3=(6.6, .5, 2.4, 2.9, 2.5)),
    nk=dict(n0=(6.0, .8, 2.3, 2.6, 2.2), n1=(8.0, 1.5, 1.9, 2.2, 1.9), n2=(9.6, 2.1, 1.4, 1.6, 1.4)),
    piv=dict(body=(0, 0), neck_1=(6.2, .8), neck_2=(8.0, 1.5), head=(9.6, 2.2)),
    wing=dict(at=(1.9, 1.7, 5.0), lead=1.0, bone=(1, 1, 1), curl=5, slot=1,
              seg=[(4, 9, 5, -8), (5, 9, 5, 4), (3, 8, 5, 6)],
              prim=[(.0, -3.8, 78, 6, 3), (.7, -3.0, 63, 7, 3), (1.4, -2.2, 48, 7, 3), (2.0, -1.4, 33, 7, 2), (2.6, -.6, 18, 7, 2)]),
    fold=dict(at=(2.4, 1.3, 5.6), slope=0, yaw=0, roll=0, slabs=[
        ("sh", (1, 4, 4), (.7, -1.0, -1.5), (0, 0, 6), .1), ("cov", (1, 5, 5), (.8, -1.5, -4.6), (3, 3, 4), .1), ("sec", (1, 4, 4), (.6, -1.5, -7.6), (3, 7, 2), 0), ("pri", (1, 2, 5), (.0, -1.2, -10.4), (1, 9, 0), 0)]),
    tail=dict(at=(-4.2, .4), L=13, w=2, n=3, short=(.2, .5, 1.1), dx=.45, yaw=1.8, root=(3, 2, 3), rest=17, thin=-.08, dy=.3),
    leg=dict(L=(2.4, 3.0, 2.8), rest=(-42, 66, -32), x=1.2, t=1, thin=-.22, pad=(1, 1, 1), claw=(1, 1, -.28),
             thigh=[("th1", (2, 3, 3), (.2, -.9, 0), (0, 0, 0), "trous")],
             shin=[("dr1", (2, 3, 2), (0, -1.1, -.1), (0, 0, 0), "trous", -.1)],
             foot=[("ts", (1, 4, 1), (0, -1.2, 0), (0, 0, 0), "toe", -.14)],
             toes=[("a", -.2, .2, -24, 2), ("b", 0, .3, 2, 2), ("c", .2, .2, 26, 2), ("h", 0, -.2, 0, -2)]),
    seg={2: dict(wb=.70, wt=.50)}, slow=.7, dip=74, squat=.14, sit=.44, tuck=(4, 6, 60, 50), song=1.5, spreads=(),
    air=dict(beat=.2, amp=48, lag=.08, bob=.5, dihedral=8, fanglide=16, fanland=40, tuck=(60, 104, 104, 170), n1=2, n2=0, diveback=(50, 14, 16)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP
    RED = [(92, 10, 14), (124, 14, 18), (156, 20, 22), (186, 28, 28), (208, 38, 34), (226, 56, 46), (240, 88, 70)]
    FAWN = [(96, 74, 58), (118, 94, 74), (140, 114, 90), (162, 134, 106), (184, 154, 122), (204, 174, 138), (222, 194, 158)]
    GREY = [(74, 68, 66), (94, 88, 86), (114, 107, 104), (134, 127, 123), (154, 147, 142), (174, 167, 161), (194, 188, 181)]
    RAMP = {("forest", 1): RED, ("forest", 0): FAWN, ("desert", 1): GREY, ("desert", 0): GREY}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (58, 28, 18))); FOOT, CLAW = (112, 74, 66), (50, 36, 34)

    def __init__(self, *a):
        super().__init__(*a); self.f = self.v == "forest"; R = self.RED
        self.FLIGHT = mix(R[2], (70, 40, 40), .35) if self.f and self.male else mix(self.ramp[2], R[3], .5 if self.f else .28)                   # wings and tail: dull red, in the female and the desert bird only a tinge
        self.TAIL = mix(R[3], (90, 40, 38), .25) if self.f and self.male else mix(self.ramp[2], R[3], .55 if self.f else .35)
        self.CREST = R if self.f and self.male else [mix(c, d, .62 if self.f else .8 if self.male else .5) for c, d in zip(self.ramp, R)]
        self.MASK = (22, 16, 18) if self.f and self.male else (82, 72, 70) if self.f else R[4] if self.male else self.GREY[4]

    def plumage(self, bone, c, face, i, j, w, nr, r):
        if self.male and bone == "neck_2" and nr[2] > .35 and nr[1] < .5: return mul(self.MASK, 1.1 if self.f else .9)                                       # the mask goes on to the throat
        t = 3.4 + nr[1] * (-.8 if self.f and self.male else -.6); front = nr[2] > .1 and nr[1] < .25
        if not self.f:
            if self.male and (r == "trous" or front and abs(w[0]) < 1.7 / 16 * .9 and rnd(i, j, 6) < .85 or bone.startswith("neck") and nr[2] > .45 and abs(w[0]) < .07): return self.RED[4 if rnd(i, j, 2) > .4 else 3]     # red stripe down the breast, red thighs
        elif not self.male and front and rnd(i, j, 4) > .6: return mix(self.ramp[4], (206, 120, 84), .4)
        return self.scallop(t, c, face, i, j, .8, (2, 2))

    def trailing(self, X, n, C): return interp([(0, 7.6), (4, 8.4), (9, 8.2), (13, 7.2)], X)

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        if kind == "lead": return self.ramp[3]
        if kind == "covert": return mul(mix(self.ramp[3], self.FLIGHT, .45), .86 if math.floor(b) % 2 else 1.08)
        t = mix(self.FLIGHT, (214, 130, 120) if self.f else (206, 150, 140), .45 if under else 0)
        return mul(t, .76 if (math.floor(a) % 3 == 2 if kind == "second" else b < 1) else 1.08)

    def tailcolor(self, a, b, under, c, i, j): return mul(mix(self.TAIL, (220, 140, 130), .3 if under else 0), .80 if b < 1 else 1.08)

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        col = math.floor((1 - nz) * c.d); row = math.floor(ny * c.h)
        if n == "pri": return mul(self.FLIGHT, 1.1 if row % 2 else .74)
        if n == "sec": return mul(self.FLIGHT, 1.14 if row % 2 else .82)
        return mul(mix(self.ramp[3], self.FLIGHT, .2 if n == "sh" else .5), (1.05 if (row + col // 2) % 2 else .94) + (rnd(col // 2, row, len(c.key)) - .5) * .1)
