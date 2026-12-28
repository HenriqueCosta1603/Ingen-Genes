"""InGen Genes, living animal of the mountains - golden eagle (Aquila chrysaetos). Few sharp blocks. Workshop of the birds: ave.py; head in aguia_head.py.
Body and wings measured on the outlines phylopic.org 7779 (gliding, from above) and b2b67, b1c1 (perched), all public domain, only to take measurements; 48 model pixels = 1 m (length 85 cm, wings open 2.1 m).
Two real races, each with its own coat: forest = European (A. c. chrysaetos: the palest, broad golden nape), desert = Berkut of Central Asia (A. c. daphanea: the largest and darkest, reddish nape).
Fact (Wikipedia; All About Birds): 66-100 cm, wings 1.8-2.34 m, females a quarter to a third heavier; dark brown with a golden crown and nape, lighter band over the closed wing, grey bars in tail and flight feathers, yellow feet and cere, legs feathered down to the toes;
soars with the wings lifted in a shallow V and the fingers spread, stoops at more than 240 km/h on hares and marmots, carries up to its own half; nests on cliffs, returns every year. Guess: exact shades, the pace of its walk."""
import ave
from ave import *
from aguia_head import HEAD
SP, SCALE = "golden_eagle", .3333; HIP = 14.0
SHUT = (0, 0, 0); SHUTX = .31; LIGHT = True; SHADOW = .4
SHOW = ("glide", "fly", "land", "eat"); LENS, LIFT = 44, 1.0
CAMS = dict(glide=dict(cam=[-5.6, -4.4, 3.2], target=[0, 0, .75], lens=36), fly=dict(cam=[-5.6, -4.4, 2.6], target=[0, 0, .9], lens=34), land=dict(cam=[-5.2, -5.4, 1.6], target=[0, 0, 1.2], lens=34))
LABEL = dict(forest="europeia, das montanhas", desert="berkut, da Ásia", glide="plana", fly="bate as asas", land="pousa", eat="arranca pedaços")
INFO = dict(guide="forest", egg=(0x3A2719, 0xC98F45), drops=[("minecraft:feather", 1, 3), ("minecraft:bone", 0, 1)], pt="Águia-real", en="Golden Eagle")
CYCLE = dict(walk=(.92, .80, .66, .22, .05, .03, 0, 5, 30), run=(.46, .95, .42, .30, .08, .06, 8, 4, 40), stalk=(.9, .8, .7, .2, .1, .01, 0, 3, 24), t=1.1, tail=(1,), wave=3, strike="peck")
P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=46, bend=(16, 14), nod=2, head=HEAD,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-8, .4, 1.9, 2.0, 2.4), h=(-3, .0, 3.9, 4.2, 4.2), b1=(3, -.2, 4.8, 5.2, 5.2), b2=(9, .0, 4.7, 5.4, 5.2), b3=(13.6, .8, 3.7, 4.2, 4.2)),
    nk=dict(n0=(12.6, 1.2, 3.5, 3.9, 3.9), n1=(16.4, 2.2, 3.0, 3.2, 3.2), n2=(19.2, 3.2, 2.5, 2.6, 2.7)),
    piv=dict(body=(0, 0), neck_1=(12.8, 1.2), neck_2=(16.4, 2.2), head=(19.0, 3.4)),
    wing=dict(at=(3.6, 3.0, 10.6), lead=1.6, bone=(3, 2, 2), curl=5, slot=1.4,
              seg=[(12, 17, 10, -8), (15, 17, 9, 3), (9, 12, 9, 9)],                                                          # arm, forearm, hand: length, chord, coverts, turn back
              prim=[(.2, -6.4, 78, 13, 4), (1.6, -5.4, 66, 14, 4), (3.0, -4.6, 54, 15, 4), (4.4, -3.8, 43, 16, 4), (5.6, -3.0, 32, 17, 4), (6.8, -2.2, 22, 18, 3), (7.8, -1.4, 13, 17, 3), (8.6, -.6, 5, 15, 3)]),
    fold=dict(at=(4.4, 2.6, 11.4), slope=2, yaw=0, roll=0, slabs=[
        ("sh", (2, 7, 7), (.9, -2.0, -2.2), (0, 0, 6), .1), ("cov", (2, 9, 9), (1.1, -2.9, -8.0), (4, 2, 4), 0), ("sec", (1, 8, 12), (1.0, -3.0, -14.6), (3, 6, 2), .1), ("pri", (1, 6, 12), (.4, -2.6, -20.6), (2, 8, 0), 0), ("tip", (1, 3, 7), (-.7, -2.4, -27.4), (2, 9, 0), 0)]),
    tail=dict(at=(-7.4, .6), L=15, w=4, n=3, short=(.3, .8, 1.6), dx=.75, yaw=2.6, root=(5, 3, 6), rest=9),
    leg=dict(L=(6.4, 7.4, 4.6), rest=(-42, 62, -26), x=2.9, t=1, thin=.12, pad=(2, 1, 2), claw=(1, 2, .05),
             thigh=[("th1", (5, 7, 7), (.3, -2.4, 0), (0, 0, 0), "trous"), ],
             shin=[("dr1", (5, 6, 6), (.2, -1.2, -.3), (0, 0, 0), "trous"), ("dr2", (4, 5, 4), (0, -4.6, -.7), (6, 0, 0), "trous")],
             foot=[("ts", (2, 5, 2), (0, -2.2, 0), (0, 0, 0), "tars", .3)],
             toes=[("a", -.7, .6, -20, 3), ("b", 0, .8, 2, 4), ("c", .7, .6, 24, 3), ("h", 0, -.6, 0, -2)]),
    seg={2: dict(wb=.70, wt=.50)}, tears=True, slow=1.15, dip=62, squat=.24, sit=.10, tuck=(6, 6, 82, 74),
    air=dict(beat=.62, amp=34, lag=.09, bob=1.1, dihedral=9, spy=1, glideback=(0, 0, 0), fanglide=30, fanland=52, tuck=(56, 92, 92, 165)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP
    RAMP = {("forest", 1): [(38, 26, 19), (54, 37, 26), (73, 51, 35), (94, 67, 46), (120, 88, 60), (152, 116, 80), (184, 148, 106)], ("forest", 0): [(40, 28, 21), (57, 40, 29), (77, 55, 39), (99, 72, 51), (126, 94, 66), (157, 122, 87), (188, 153, 112)],
            ("desert", 1): [(26, 18, 15), (39, 27, 21), (54, 37, 28), (71, 49, 36), (94, 66, 47), (124, 89, 62), (154, 116, 82)], ("desert", 0): [(29, 21, 17), (43, 30, 24), (59, 42, 32), (77, 55, 41), (101, 73, 53), (130, 96, 69), (160, 123, 89)]}
    HEADC = {k: ((0, 0, 0), (206, 132, 44) if k[0] == "forest" else (188, 112, 40)) for k in RAMP}
    GOLD = dict(forest=((190, 136, 68), (226, 176, 98)), desert=((160, 96, 46), (198, 130, 66))); FOOT, CLAW = (232, 184, 52), (34, 31, 33)

    def plumage(self, bone, c, face, i, j, w, nr, r):
        x, y, z = w; v = nr[1]
        if r == "tars": return self.fur(4.6, c, face, i, j, .5)
        if r == "trous": return self.scallop(3.0, c, face, i, j, .8)
        if bone.startswith("neck"):
            back = nr[2] < .25 and (nr[1] > -.3); G = self.GOLD[self.v]
            if back: n = rnd(i // 2, j // 3, len(c.key)); return mul(mix(self.ramp[3], G[1] if (j + i // 2) % 4 == 0 else G[0], .62 + .3 * n), .95 + .08 * n)
        return self.scallop(2.0 if nr[2] > .2 else 2.4, c, face, i, j, .9)

    def trailing(self, X, n, C): return interp([(0, 13.5), (6, 15.4), (16, 17), (25, 16.6), (30, 15)], X)

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        R = self.ramp
        if kind == "lead": return self.scallop(3.2 if not under else 2.0, c, face, i, j, .7)
        if kind == "covert":                                                                                                 # tawny band over the middle of the wing
            row = math.floor(b) // 3; t = 2.4 + ((1.7 if rnd(math.floor(a) // 2, row, 7) > .25 else .4) if 4 <= b < 8 - (math.floor(a) // 3) % 2 else 0) + (.9 if math.floor(b) % 3 == 2 else 0) + (rnd(math.floor(a) // 3, row, 4) - .5) * 1.6; return R[max(0, min(6, round(t)))]
        if kind == "second":
            if under and b < 7: return self.scallop(1.7, c, face, i, j, .9)
            q = math.floor(a) % 3; bar = math.floor(b + a * .25) % 5 < 2; e = self.trailing(a, 0, 0) - b
            if e < 3: return mul(R[0], 1.0 if q else .86)                                                                    # dark hem
            t = mix(R[1], (150, 138, 124), (.42 if under else .20) if not bar else (.14 if under else 0)); return mul(t, .86 if q == 2 else 1.04)
        t = mix(R[1], (160, 148, 134), max(0, (.62 if under else .26) * (1 - a / 8)) * (.55 if math.floor(a) % 4 < 2 else 1)); return mul(mix(t, (22, 18, 17), min(1, a / 10) * .7), .82 if b < 1 else 1.05)

    def tailcolor(self, a, b, under, c, i, j):
        L = c.L; e = L - a
        if e < 4: return mul(self.ramp[0], 1.0 if b >= 1 else 1.15)
        bar = (math.floor(a) + c.n) % 4 < 2; return mul(mix(self.ramp[1], (156, 144, 130), (.30 if bar else .62) * (1.0 if under else .75)), .86 if b < 1 else 1.03)

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        R = self.ramp; s = face in ("east", "west"); col = math.floor((1 - nz) * c.d); row = math.floor(ny * c.h)
        if n in ("pri", "tip"):
            if n == "tip" and s and row == 0 and col > c.d - 3: return None
            return mul(mix(R[0], (22, 18, 17), .5), 1.25 if row % 2 else .95)
        if n == "sec":
            if s and row > c.h - 2 - (col > 6) and (col % 3 == 2 or col > c.d - 4): return None
            return mul(R[2 if row < 3 else 1], 1.15 if row % 2 else .9)
        band = n == "cov" and 2 + (col // 3) % 2 <= row < 6 + (col // 2) % 2 and rnd(col // 2, row // 2, 9) > .22; t = 2.6 + (1.5 if band else 0) + (1.0 if row % 3 == 2 else 0) + (rnd(col // 3, row // 3, len(c.key)) - .5) * 1.6; return R[max(0, min(6, round(t)))]
