"""InGen Genes, living animal of savanna and badlands - black vulture (Coragyps atratus). Few sharp blocks. Workshop of the birds: ave.py; head in urubu_head.py.
Body, legs and wings measured on the outlines phylopic.org of Coragyps atratus (walking, and two gliding from below), all public domain, only to take measurements; 64 model pixels = 1 m (length 62 cm, wings open 1.5 m, bare leg 7.8 cm).
Two real kinds share the model, each with its own coat: forest = black vulture (Coragyps atratus, of the savanna: glossy black, grey wrinkled head, whitish legs, a white patch at the root of the primaries),
desert = turkey vulture (Cathartes aura, of dry open country: brownish black, bare red head, ivory bill, flight feathers silver from below; its longer tail and wings are not shown).
Fact (Wikipedia): 56-74 cm, wings 1.33-1.67 m, tail short and square, 16-21 cm; both sexes alike; no voice box, so it only hisses and grunts; soars high, flaps in short bursts; feeds in groups on carrion; stands with open wings in the sun; whitens its legs with its own droppings to cool them; vomits when it is disturbed. Guess: exact shades."""
import ave
from ave import *
from urubu_head import HEAD
from gen_theropods61 import S, add, keyed
SP, SCALE = "black_vulture", .25; HIP = 14.0
SHUT = (0, 0, 0); SHUTX = .3; LIGHT = True; SHADOW = .32
SHOW = ("glide", "walk", "eat", "bask"); LENS, LIFT = 46, .9
CAMS = dict(glide=dict(cam=[-4.0, -3.2, -1.1], target=[0, 0, .55], lens=36), bask=dict(cam=[-3.2, -3.4, 1.4], target=[0, 0, .35], lens=36))
LABEL = dict(forest="urubu-preto, da savana", desert="urubu-de-cabeça-vermelha, das terras secas", glide="plana", walk="anda", eat="arranca carniça", bask="abre as asas no sol")
INFO = dict(guide="forest", egg=(0x1B1B1E, 0x8A8780), drops=[("minecraft:feather", 1, 2), ("minecraft:bone", 0, 1)], pt="Urubu", en="Vulture")
CYCLE = dict(walk=(.78, .80, .64, .24, .04, .04, 0, 6, 30), run=(.42, .95, .42, .32, .09, .09, 8, 5, 40), stalk=(.8, .8, .7, .2, .1, .01, 0, 3, 24), t=.95, tail=(1,), wave=3, strike="peck")


def sunning(mk):
    """back to the sun, both wings hung out flat"""
    b = mk.stand(.02); w = keyed([(0, mk.neck(-4, 0, 0, 0)), (.3, mk.neck(-4, 0, 14, 30)), (.5, mk.neck(-4, 0, 14, 30)), (.6, mk.neck(-2, 2, -10, -24)), (.9, mk.neck(-2, 2, -10, -24)), (1, mk.neck(-4, 0, 0, 0))])
    mk.put("bask", 6, lambda t: add(b, {"body": [-16 + S(2 * t), 0, 0], "neck_1": [8, 0, 0], "neck_2": [6, 0, 0]}, w(t), mk.wing((2 + 1.5 * S(2 * t), -8 + S(2 * t - .1), -9 + S(2 * t - .2)), (6, 4, 0), (-30, 0, 0)), mk.fan(26, 2)), 48)


P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=36, bend=(-10, -14), nod=6, head=HEAD,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-7.6, .8, 1.9, 2.0, 2.6), h=(-3, .3, 4.2, 4.4, 4.2), b1=(2.6, 0, 5.2, 5.8, 5.2), b2=(8.4, 0, 5.2, 6.0, 5.3), b3=(12.4, .8, 4.0, 4.6, 4.2)),
    nk=dict(n0=(11.6, 1.4, 3.3, 3.5, 3.4), n1=(15.0, 2.4, 2.1, 2.3, 2.0), n2=(19.4, 3.4, 1.5, 1.7, 1.5)),
    piv=dict(body=(0, 0), neck_1=(11.8, 1.4), neck_2=(15.0, 2.4), head=(19.2, 3.6)),
    wing=dict(at=(3.8, 3.4, 10.0), lead=1.6, bone=(3, 2, 2), curl=4, slot=1.4,
              seg=[(10, 17, 10, -8), (13, 18, 9, 4), (9, 14, 9, 6)],
              prim=[(.2, -6.6, 80, 13, 4), (1.8, -5.4, 66, 13, 4), (3.4, -4.4, 52, 14, 4), (4.8, -3.4, 39, 14, 4), (6.2, -2.4, 26, 15, 3), (7.4, -1.4, 14, 15, 3), (8.4, -.5, 4, 14, 3)]),
    fold=dict(at=(4.4, 3.0, 11.0), slope=2, yaw=0, roll=0, slabs=[
        ("sh", (2, 7, 7), (.9, -2.2, -2.4), (0, 0, 6), .1), ("cov", (2, 9, 9), (1.1, -3.1, -8.0), (4, 2, 4), 0), ("sec", (1, 9, 11), (1.0, -3.4, -13.8), (3, 6, 2), .1), ("pri", (1, 6, 9), (.4, -2.8, -18.6), (2, 8, 0), 0), ("tip", (1, 3, 5), (-.6, -2.4, -23.4), (2, 9, 0), 0)]),
    tail=dict(at=(-7.0, 1.0), L=11, w=4, n=3, short=(.2, .5, 1.0), dx=.8, yaw=2.6, root=(5, 3, 5), rest=6, round=0),
    leg=dict(L=(5.0, 7.0, 5.4), rest=(-42, 60, -24), x=2.7, t=1, thin=.05, pad=(2, 1, 2), claw=(1, 1, 0),
             thigh=[("th1", (5, 7, 7), (.3, -2.2, 0), (0, 0, 0), "trous")],
             shin=[("dr1", (4, 6, 5), (.2, -1.6, -.2), (0, 0, 0), "trous"), ("dr2", (3, 4, 3), (0, -4.6, -.4), (6, 0, 0), "trous", .1), ("kn", (2, 2, 2), (0, -6.6, 0), (0, 0, 0), "tars")],
             foot=[("ts", (2, 6, 2), (0, -2.6, 0), (0, 0, 0), "tars", -.25)],
             toes=[("a", -.6, .6, -20, 3), ("b", 0, .8, 2, 5), ("c", .6, .6, 22, 4), ("h", 0, -.6, 0, -1)]),
    seg={2: dict(wb=.70, wt=.50)}, tears=True, slow=1.2, dip=62, squat=.22, sit=.34, tuck=(10, 10, 60, 60), spreads=("bask",), more=sunning,
    air=dict(beat=.46, amp=32, lag=.09, bob=.9, dihedral=6, spy=1, fanglide=34, fanland=50, tuck=(56, 92, 92, 165)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP
    RAMP = {**{("forest", s): [(14, 14, 16), (21, 21, 24), (29, 29, 33), (38, 38, 44), (49, 50, 58), (63, 65, 75), (82, 85, 97)] for s in (0, 1)},
            **{("desert", s): [(22, 17, 15), (32, 25, 21), (44, 34, 28), (58, 45, 36), (76, 59, 46), (98, 77, 59), (124, 99, 76)] for s in (0, 1)}}
    HEADC = {k: ((0, 0, 0), (74, 48, 32)) for k in RAMP}
    NUDE = dict(forest=[(46, 45, 48), (62, 61, 64), (80, 78, 81), (100, 98, 100), (122, 120, 120)], desert=[(96, 26, 30), (130, 38, 40), (164, 54, 52), (190, 76, 70), (212, 108, 98)])

    def __init__(self, *a):
        super().__init__(*a); self.FOOT, self.CLAW = ((190, 188, 180), (40, 38, 38)) if self.v == "forest" else ((200, 158, 146), (46, 40, 38))

    def nude(self, i, j, k, t=2.0):
        """bare skin in folds that run round the neck"""
        q = (j + (rnd(i // 3, k, 5) > .6)) % 3; return self.NUDE[self.v][max(0, min(4, round(t + (-1.3 if q == 0 else .7 if q == 1 else 0) + (rnd(i, j, k) - .5) * .9)))]

    def plumage(self, bone, c, face, i, j, w, nr, r):
        if r == "tars": return mul(self.FOOT, (1.08 if (j + (face == "north")) % 2 else .92) * (1.0 if rnd(i, j // 2, 7) > .3 else .84))
        if bone == "neck_2": return self.nude(i, j, len(c.key))
        if r == "trous": return self.scallop(2.0, c, face, i, j, .7)
        if bone == "neck_1": return self.scallop(1.6, c, face, i, j, .9, (2, 3))                                                 # the ruff
        t = self.scallop(2.0 + max(0, nr[1]) * .8, c, face, i, j, .9); return mix(t, (44, 48, 84), .16) if self.v == "forest" and nr[1] > .1 and rnd(i // 2, j // 2, 3) > .5 else t

    def trailing(self, X, n, C): return interp([(0, 14.5), (6, 16), (16, 17.6), (23, 17), (30, 14)], X)

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        R = self.ramp; F = self.v == "forest"
        if kind == "lead": return self.scallop(2.2, c, face, i, j, .7)
        if kind == "covert": row = math.floor(b) // 3; return R[max(0, min(6, round(2.0 + (1.4 if math.floor(b) % 3 == 2 else 0) + (rnd(math.floor(a) // 3, row, 4) - .5) * 1.6)))]
        if kind == "second":
            if under and b < 7: return self.scallop(1.5, c, face, i, j, .9)
            q = math.floor(a) % 3; t = mix(R[1], (188, 184, 178), (.10 if F else .56) if under else .05); return mul(t, .82 if q == 2 else 1.05)
        L = c.L; k = max(0, min(1, (L * .66 - a) / 3)); t = mix(R[1], (226, 224, 218) if F else (190, 186, 180), (k * (.86 if under else .42) if F else (.56 if under else .10 * k)))
        return mul(t, .80 if b < 1 else 1.06 if not F or k < .5 or math.floor(b) % 2 else .94)                                        # white roots of the primaries

    def tailcolor(self, a, b, under, c, i, j): return mul(mix(self.ramp[1], (170, 166, 160), (.10 if self.v == "forest" else .42) if under else .04), .80 if b < 1 else 1.08)

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        R = self.ramp; s = face in ("east", "west"); col = math.floor((1 - nz) * c.d); row = math.floor(ny * c.h)
        if n in ("pri", "tip"):
            if n == "tip" and s and row == 0 and col > c.d - 3: return None
            return mul(R[1], 1.22 if row % 2 else .88)
        if n == "sec":
            if s and row > c.h - 2 - (col > 6) and (col % 3 == 2 or col > c.d - 4): return None
            return mul(R[2 if row < 3 else 1], 1.18 if row % 2 else .9)
        brown = self.v == "desert"; t = 1.9 + (1.7 if row % 3 == 2 and brown else 1.2 if row % 3 == 2 else 0) + (rnd(col // 3, row // 3, len(c.key)) - .5) * 1.6; return R[max(0, min(6, round(t)))]
