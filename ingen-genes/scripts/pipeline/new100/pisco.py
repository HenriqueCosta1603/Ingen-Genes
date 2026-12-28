"""InGen Genes, living animal of the woods - robin (Erithacus rubecula). Few sharp blocks. Workshop of the birds: ave.py; head in pisco_head.py.
Body, tail and legs measured on one outline of phylopic.org (standing), public domain, only to take measurements; 160 model pixels = 1 m (length 13.5 cm, wings open 21 cm).
Two real kinds, each with its own coat: forest = European robin (E. r. rubecula), in forests and taiga; desert = Tenerife robin, in the jungle (E. r. superbus, of the laurel woods of the Canary Islands:
deeper orange, a wide band of grey, the belly all white, a white ring around the eye).
Fact (Wikipedia): 12.5-14 cm, wings 20-22 cm, 16-22 g; the sexes look alike; follows wild boar and people who dig, for the worms; attacks its own reflection; sings all year, by the light of lamps also at night; its compass is a protein in the eye that needs light (Ritz et al. 2000). Guess: exact shades."""
import ave
from ave import *
from pisco_head import HEAD
SP, SCALE = "robin", .1; HIP = 5.7
SHUT = (0, 0, 0); SHUTX = .24; LIGHT = True; SHADOW = .08
SHOW = ("walk", "fly", "call", "land"); LENS, LIFT = 46, .3
CAMS = dict(fly=dict(cam=[-.75, -.65, .42], target=[0, 0, .14], lens=36), land=dict(cam=[-.75, -.75, .3], target=[0, 0, .18], lens=36))
LABEL = dict(forest="europeu, dos bosques", desert="de Tenerife, anel branco no olho", walk="anda aos pulos", fly="bate as asas", call="canta", land="pousa")
INFO = dict(guide="forest", egg=(0x6E6448, 0xE8742A), drops=[("minecraft:feather", 0, 1)], pt="Pisco-de-peito-ruivo", en="Robin")
CYCLE = dict(walk=(.34, 1.5, .45, .32, .05, .10, 4, 0, 30), run=(.26, 2.0, .38, .45, .08, .14, 8, 0, 40), stalk=(.6, .8, .7, .2, .1, .01, 0, 3, 24), t=.5, tail=(1,), wave=3, strike="peck")
P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=42, bend=(-6, 0), nod=4, head=HEAD, hop=True,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-4.0, .7, 1.0, 1.2, 1.4), h=(-1.8, .4, 2.6, 3.0, 2.8), b1=(1.0, .1, 3.5, 4.5, 3.7), b2=(4.0, .1, 3.5, 4.8, 3.8), b3=(6.2, .5, 3.0, 4.0, 3.3)),
    nk=dict(n0=(5.6, .8, 2.9, 3.6, 2.9), n1=(7.2, 1.4, 2.5, 3.0, 2.6), n2=(8.4, 1.9, 1.9, 2.2, 1.9)),
    piv=dict(body=(0, 0), neck_1=(5.8, .8), neck_2=(7.2, 1.4), head=(8.6, 2.1)),
    wing=dict(at=(2.4, 1.8, 4.6), lead=1.0, bone=(1, 1, 1), curl=5, slot=1,
              seg=[(3, 8, 5, -8), (4, 8, 5, 4), (3, 7, 5, 6)],
              prim=[(.0, -3.6, 78, 5, 3), (.7, -2.8, 63, 6, 3), (1.4, -2.0, 48, 6, 3), (2.0, -1.2, 33, 6, 2), (2.6, -.4, 18, 6, 2)]),
    fold=dict(at=(3.0, 1.4, 5.0), slope=0, yaw=0, roll=0, slabs=[
        ("sh", (1, 4, 4), (.8, -1.0, -1.5), (0, 0, 6), .1), ("cov", (1, 5, 4), (1.0, -1.4, -4.2), (3, 3, 4), .1), ("sec", (1, 4, 4), (.7, -1.2, -6.8), (3, 8, 2), 0), ("pri", (1, 2, 4), (.0, -.8, -9.2), (1, 11, 0), 0)]),
    tail=dict(at=(-3.6, .8), L=8, w=2, n=2, short=(.2, .8), dx=.45, yaw=2.2, root=(3, 2, 3), rest=14, thin=-.08, dy=.3),
    leg=dict(L=(2.4, 3.0, 3.0), rest=(-42, 64, -30), x=1.3, t=1, thin=-.3, pad=(1, 1, 1), claw=(1, 1, -.3),
             thigh=[("th1", (2, 3, 3), (.2, -.9, 0), (0, 0, 0), "trous")],
             shin=[("dr1", (2, 3, 2), (0, -1.1, -.1), (0, 0, 0), "trous", -.1)],
             foot=[("ts", (1, 4, 1), (0, -1.3, 0), (0, 0, 0), "toe", -.2)],
             toes=[("a", -.2, .2, -24, 2), ("b", 0, .3, 2, 2), ("c", .2, .2, 26, 2), ("h", 0, -.2, 0, -2)]),
    seg={2: dict(wb=.70, wt=.50)}, slow=.7, dip=74, squat=.16, sit=.44, tuck=(4, 6, 60, 50), song=1.8, spreads=(),
    air=dict(beat=.18, amp=50, lag=.08, bob=.5, dihedral=8, fanglide=16, fanland=40, tuck=(60, 104, 104, 170), n1=2, n2=0, diveback=(50, 14, 16)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP
    OLIVE = [(58, 48, 34), (74, 62, 44), (90, 76, 54), (106, 91, 65), (122, 106, 77), (138, 121, 90), (154, 137, 104)]
    DARK = [(52, 48, 42), (66, 60, 52), (80, 73, 63), (94, 86, 74), (108, 99, 86), (122, 113, 98), (136, 127, 112)]
    RAMP = {("forest", 1): OLIVE, ("forest", 0): OLIVE, ("desert", 1): DARK, ("desert", 0): DARK}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (34, 22, 18))); FOOT, CLAW = (122, 82, 58), (54, 40, 34)

    def __init__(self, *a):
        super().__init__(*a); self.f = self.v == "forest"
        self.ORANGE = [(176, 78, 26), (200, 92, 30), (220, 108, 38), (234, 124, 50), (242, 142, 68)] if self.f else [(158, 56, 18), (182, 68, 22), (204, 82, 26), (220, 96, 34), (232, 114, 48)]
        self.SLATE = (134, 146, 156) if self.f else (120, 136, 152)
        self.FLIGHT = mix(self.ramp[2], (76, 58, 40), .5); self.TAIL = mix(self.ramp[2], (92, 66, 42), .45)

    def local(self, *a):
        r = super().local(*a); self.q = r[3:6]; return r                               # where the texel sits along the trunk

    def plumage(self, bone, c, face, i, j, w, nr, r):
        n = rnd(i, j, sum(map(ord, c.key))); pv = P["piv"].get(bone, (0, 0)); x, a, u = abs(self.q[0]), self.q[2] + pv[0], self.q[1] + pv[1]
        if r == "trous": return mix((196, 178, 150), self.ramp[4], .3 if n > .5 else 0) if self.f else (222, 214, 200)
        q = -(u - interp([(4, 0), (9, 1.6)], a)) - .25 * x + (n - .5) * .7; k = a - (1.6 if self.f else 2.6) + .35 * min(0, u + 2)                    # q = how far round to the breast, k = how far up from the belly
        if k > 0 and q > .1: return self.ORANGE[max(0, min(4, round(2.1 + (n - .5) * 1.6 + nr[1] * .8)))]
        if k > -1.0 and q > (-1.5 if self.f else -2.0): return mul(self.SLATE, 1 + (n - .5) * .16)
        if q > -.6:
            b = (238, 232, 218) if not self.f else (232, 222, 202)
            return mix(b, (186, 150, 104), .4 * abs(nr[0]) if self.f else .06) if n > .25 else mul(b, .92)
        return self.scallop(3.2 + nr[1] * .7, c, face, i, j, .7, (2, 2))

    def trailing(self, X, n, C): return interp([(0, 6.8), (4, 7.4), (8, 7.2), (12, 6.2)], X)

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        if kind == "lead": return self.ramp[3]
        if kind == "covert": return mix(self.ramp[4], (206, 170, 110), .5) if math.floor(b) == 4 and math.floor(a) % 2 else mul(mix(self.ramp[3], self.FLIGHT, .4), .88 if math.floor(b) % 2 else 1.08)      # small buff tips
        t = mix(self.FLIGHT, (196, 176, 146), .5 if under else 0)
        return mul(t, .78 if (math.floor(a) % 3 == 2 if kind == "second" else b < 1) else 1.08)

    def tailcolor(self, a, b, under, c, i, j): return mul(mix(self.TAIL, (180, 160, 132), .35 if under else 0), .80 if b < 1 else 1.08)

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        col = math.floor((1 - nz) * c.d); row = math.floor(ny * c.h)
        if n == "pri": return mul(self.FLIGHT, 1.12 if row % 2 else .76)
        if n == "sec": return mul(self.FLIGHT, 1.16 if row % 2 else .84)
        if n == "cov" and col == c.d - 1 and row % 2: return mix(self.ramp[4], (206, 170, 110), .5)
        return mul(mix(self.ramp[3], self.FLIGHT, .1 if n == "sh" else .4), (1.05 if (row + col // 2) % 2 else .94) + (rnd(col // 2, row, len(c.key)) - .5) * .1)
