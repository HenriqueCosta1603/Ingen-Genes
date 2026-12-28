"""InGen Genes, living animal of forest and taiga - crow (Corvus corone). Few sharp blocks. Workshop of the birds: ave.py; head in corvo_head.py.
Body and wings measured on the outlines phylopic.org 10fa9 (flying, from below), be215 and 5f73 (standing), all public domain, only to take measurements; 64 model pixels = 1 m (length 47 cm, wings open 93 cm).
Two real races, each with its own coat: forest = carrion crow (C. c. corone, all black with a blue and violet gloss), desert = hooded crow (C. c. cornix, of the cold north and east: ash grey body, black hood, wings and tail).
Fact (Wikipedia; All About Birds): 45-49 cm, wings 84-100 cm, sexes alike, the male a little larger; walks and hops, slow steady wing beats, seldom glides; eats carrion, grain, insects, eggs, waste; hides food and shiny things, works out puzzles, remembers faces for years, brings gifts to those who feed it; several drive an eagle or an owl away together. Guess: exact shades."""
import ave
from ave import *
from corvo_head import HEAD
SP, SCALE = "crow", .25; HIP = 9.0
SHUT = (0, 0, 0); SHUTX = .24; LIGHT = True; SHADOW = .22
SHOW = ("walk", "fly", "call", "land"); LENS, LIFT = 46, .6
CAMS = dict(fly=dict(cam=[-2.6, -2.2, 1.3], target=[0, 0, .42], lens=36), land=dict(cam=[-2.6, -2.6, .8], target=[0, 0, .6], lens=36))
LABEL = dict(forest="corvo-carniceiro, todo preto", desert="gralha-cinzenta, do norte", walk="anda", fly="bate as asas", call="grasna", land="pousa")
INFO = dict(guide="forest", egg=(0x17171C, 0x5A6078), drops=[("minecraft:feather", 0, 2)], pt="Corvo", en="Crow")
CYCLE = dict(walk=(.62, .80, .62, .22, .04, .03, 0, 5, 30), run=(.36, .95, .42, .30, .08, .06, 6, 4, 40), stalk=(.7, .8, .7, .2, .1, .01, 0, 3, 24), t=.7, tail=(1,), wave=3, strike="peck")
P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=30, bend=(2, 2), nod=0, head=HEAD,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-6.2, .4, 1.2, 1.4, 1.7), h=(-2.4, .1, 2.6, 2.9, 2.9), b1=(1.8, -.1, 3.3, 3.8, 3.6), b2=(6, 0, 3.2, 3.9, 3.6), b3=(9.2, .6, 2.6, 3.2, 3.0)),
    nk=dict(n0=(8.6, .9, 2.5, 2.9, 2.8), n1=(11.2, 1.7, 2.1, 2.5, 2.3), n2=(13.4, 2.6, 1.5, 1.9, 1.7)),
    piv=dict(body=(0, 0), neck_1=(8.8, .9), neck_2=(11.2, 1.7), head=(13.2, 2.9)),
    wing=dict(at=(2.6, 2.1, 7.4), lead=1.2, bone=(2, 2, 1), curl=4, slot=1.2,
              seg=[(8, 11, 6, -8), (10, 11, 6, 4), (6, 8, 6, 8)],
              prim=[(.2, -4.4, 74, 9, 3), (1.4, -3.6, 58, 10, 3), (2.6, -2.8, 43, 11, 3), (3.8, -2.0, 29, 12, 3), (4.8, -1.2, 16, 12, 2), (5.6, -.4, 6, 10, 2)]),
    fold=dict(at=(3.0, 1.8, 8.0), slope=2, yaw=0, roll=0, slabs=[
        ("sh", (1, 5, 5), (.9, -1.2, -1.6), (0, 0, 6), .1), ("cov", (1, 6, 7), (1.0, -1.9, -5.8), (4, 2, 4), .1), ("sec", (1, 5, 9), (.6, -2.0, -11.0), (3, 6, 2), .05), ("pri", (1, 4, 9), (.0, -1.8, -16.0), (2, 8, 0), 0), ("tip", (1, 2, 5), (-.9, -1.6, -20.6), (2, 9, 0), 0)]),
    tail=dict(at=(-5.8, .5), L=12, w=3, n=3, short=(.2, .6, 1.4), dx=.6, yaw=2.4, root=(3, 2, 4), rest=6),
    leg=dict(L=(4.0, 5.0, 3.8), rest=(-40, 62, -30), x=1.8, t=1, thin=-.12, pad=(1, 1, 1), claw=(1, 1, -.15),
             thigh=[("th1", (3, 5, 5), (.3, -1.7, 0), (0, 0, 0), "trous")],
             shin=[("dr1", (3, 4, 3), (.1, -1.0, -.2), (0, 0, 0), "trous"), ("dr2", (2, 3, 2), (0, -3.2, -.3), (6, 0, 0), "trous", .1)],
             foot=[("ts", (1, 5, 1), (0, -1.9, 0), (0, 0, 0), "toe", .02)],
             toes=[("a", -.3, .3, -22, 2), ("b", 0, .4, 2, 3), ("c", .3, .3, 26, 2), ("h", 0, -.3, 0, -2)]),
    seg={2: dict(wb=.70, wt=.50)}, slow=.85, dip=66, squat=.16, sit=.42, tuck=(4, 6, 76, 60), song=1.1, spreads=(),
    air=dict(beat=.42, amp=38, lag=.09, bob=.8, dihedral=5, fanglide=20, fanland=44, tuck=(60, 104, 104, 170), n1=2, n2=2, diveback=(50, 14, 16)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP
    BLACK = [(15, 15, 19), (22, 22, 28), (30, 30, 39), (39, 40, 53), (50, 53, 71), (66, 70, 95), (90, 96, 126)]
    GREY = [(74, 72, 73), (92, 90, 91), (112, 110, 111), (132, 130, 130), (150, 148, 147), (168, 166, 164), (188, 186, 183)]
    RAMP = {(v, s): [(15, 15, 19), (22, 22, 28), (30, 30, 39), (39, 40, 53), (50, 53, 71), (66, 70, 95), (90, 96, 126)] for v in ("forest", "desert") for s in (0, 1)}
    HEADC = {k: ((0, 0, 0), (70, 46, 30)) for k in RAMP}; FOOT, CLAW = (44, 44, 50), (26, 26, 30)

    def on(self, R, t, c, i, j, amp=.9, size=(3, 3)):
        old, self.ramp = self.ramp, R; q = self.scallop(t, c, "", i, j, amp, size); self.ramp = old; return q

    def plumage(self, bone, c, face, i, j, w, nr, r):
        if self.v == "desert" and not bone.startswith("neck"):
            x, y, z = w; bib = c.key.startswith("t3") and nr[2] > .15 and rnd(i, j, 5) < .5 + nr[2] * .4                             # the hood runs down into the breast
            if not bib: return self.on(self.GREY, 3.2 + nr[1] * .9, c, i, j, .7)
        gloss = self.on(self.BLACK, 2.2 + max(0, nr[1]) * 1.3 + (.5 if nr[2] > .3 else 0), c, i, j); return mix(gloss, (58, 46, 92), .16 * (rnd(i // 2, j // 2, 3) > .5))

    def trailing(self, X, n, C): return interp([(0, 8.4), (4, 9.6), (12, 10.6), (17, 10.4), (22, 9.4)], X)

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        R = self.BLACK
        if kind == "lead": return self.on(R, 2.4, c, i, j, .7)
        if kind == "covert": row = math.floor(b) // 2; return mix(R[max(0, min(6, round(2.4 + (1.2 if math.floor(b) % 2 else 0) + (rnd(math.floor(a) // 3, row, 4) - .5) * 1.4)))], (50, 44, 96), .18 * (row % 2))
        if kind == "second":
            q = math.floor(a) % 3; t = mix(R[2], (92, 92, 100), .35) if under else mix(R[2], (44, 52, 96), .22); return mul(t, .78 if q == 2 else 1.06)
        t = mix(R[1], (96, 96, 104), .34 if under else .06); return mul(t, .78 if b < 1 else 1.08)

    def tailcolor(self, a, b, under, c, i, j): return mul(mix(self.BLACK[2], (90, 90, 98), .25 if under else 0), .82 if b < 1 else 1.08)

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        R = self.BLACK; s = face in ("east", "west"); col = math.floor((1 - nz) * c.d); row = math.floor(ny * c.h)
        if n in ("pri", "tip"):
            if n == "tip" and s and row == 0 and col > c.d - 2: return None
            return mul(R[1], 1.25 if row % 2 else .92)
        if n == "sec":
            if s and row > c.h - 2 and (col % 3 == 2 or col > c.d - 3): return None
            return mul(mix(R[2], (44, 52, 96), .25), 1.2 if row % 2 else .88)
        if self.v == "desert" and (n == "sh" or n == "cov" and row < 2 + (col // 2) % 2 and col < 5): return self.GREY[max(1, min(6, round(3.2 + (1.1 if row % 2 else 0) + (rnd(col // 2, row // 2, 8) - .5) * 1.3)))]     # grey shoulder feathers lie over the wing
        return mix(R[max(0, min(6, round(2.4 + (1.3 if row % 2 else 0) + (rnd(col // 2, row // 2, len(c.key)) - .5) * 1.4)))], (50, 44, 96), .15)
