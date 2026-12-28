"""InGen Genes, living animal of the flower fields - hummingbird. Few sharp blocks. Workshop of the birds: ave.py; head in beijaflor_head.py.
Body, wings and tail measured on three outlines of phylopic.org (perched and hovering), public domain, only to take measurements; 320 model pixels = 1 m.
Two real species: forest = ruby-throated hummingbird (Archilochus colubris, 8.5 cm: green, throat of the male ruby red or black according to the light, belly greyish white, short forked tail, white tips to that of the female),
desert = swallow-tailed hummingbird (Eupetomena macroura, the beija-flor-tesoura of Brazil, 16 cm, nearly half of it tail: blue head and breast, green body, deeply forked blue tail; in savannas and jungles).
Fact (Wikipedia): up to 80 wing beats a second, forwards and backwards alike; 2-9 g; drives others from its flowers; sleeps cold and stiff on chilly nights. What shines is a picture of its own (MOODS: sheen) that the game lights up according to the angle of view (SheenLayer). Guess: exact shades."""
import ave
from ave import *
from beijaflor_head import HEAD
SP, SCALE = "hummingbird", .05; HIP = 4.0; MOODS = ("sheen",)
SHUT = (0, 0, 0); SHUTX = .24; LIGHT = True; SHADOW = .06
SHOW = ("hover", "fly", "idle", "call"); LENS, LIFT = 46, .3
CAMS = dict(fly=dict(cam=[-.38, -.34, .22], target=[0, 0, .07], lens=36), hover=dict(cam=[-.38, -.34, .16], target=[0, 0, .07], lens=36))
LABEL = dict(forest="beija-flor-rubi", desert="beija-flor-tesoura", hover="parado no ar", fly="voa", call="chama", idle="pousado")
INFO = dict(guide="forest", egg=(0x1F8A4C, 0xC81E3C), drops=[("minecraft:feather", 0, 1)], pt="Beija-flor", en="Hummingbird")
CYCLE = dict(walk=(.5, 1.6, .6, .4, .05, .06, 2, 0, 16), run=(.4, 2.0, .5, .5, .06, .1, 4, 0, 20), stalk=(.6, .5, .7, .15, .1, .01, 0, 3, 14), t=.5, tail=(1,), wave=3, strike="peck")


def more(mk):
    from gen_theropods61 import S, add, root
    T = .1; tuck = mk.legs(60, 100, 100, 160)
    def beat(t, a=46): return mk.wing((-.75 * a * S(t) + 14, -.2 * a * S(t - .06), -.25 * a * S(t - .1)), (-.85 * a * S(t) + 6, -.1 * a * S(t - .06), 0), (34 * S(t + .25), 14 * S(t + .22), 18 * S(t + .2)))
    mk.fly("hover", T, lambda t: add(root(.25 * S(t)), mk.level(-46, 4, 4, 6), tuck, beat(t), mk.fan(16, -8)), 12)           # the trunk upright, the wings beat to and fro in a flat eight


P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=36, bend=(-4, 0), nod=2, head=HEAD, hop=True, more=more, height=.4,
    # along the trunk: z, y, up, down, half width
    st=dict(t0=(-4.4, .1, .8, .9, 1.0), h=(-2.4, .1, 1.6, 1.8, 1.7), b1=(.4, 0, 2.3, 2.7, 2.4), b2=(3.0, .1, 2.4, 2.9, 2.5), b3=(5.0, .4, 2.0, 2.4, 2.1)),
    nk=dict(n0=(4.6, .6, 1.9, 2.2, 1.9), n1=(6.2, 1.2, 1.7, 1.9, 1.7), n2=(7.4, 1.7, 1.4, 1.5, 1.4)),
    piv=dict(body=(0, 0), neck_1=(4.8, .6), neck_2=(6.2, 1.2), head=(7.5, 1.9)),
    wing=dict(at=(1.6, 1.4, 3.8), lead=.8, bone=(1, 1, 1), curl=2, slot=0,
              seg=[(2, 5, 2, -6), (2, 5, 2, 2), (3, 5, 2, 4)],
              prim=[(.0, -2.4, 62, 6, 3), (.6, -1.9, 47, 7, 3), (1.2, -1.4, 34, 8, 3), (1.8, -.9, 21, 9, 3), (2.2, -.4, 9, 9, 3)]),
    fold=dict(at=(1.9, .9, 3.8), slope=0, yaw=0, roll=0, slabs=[
        ("sh", (1, 3, 3), (.5, -.6, -1.1), (0, 0, 6), 0), ("cov", (1, 3, 4), (.6, -.9, -3.4), (3, 3, 4), 0), ("sec", (1, 2, 4), (.35, -.8, -6.0), (4, 7, 2), -.05), ("pri", (1, 2, 5), (-.1, -.6, -9.4), (3, 9, 0), -.15)]),
    tail=dict(at=(-4.0, .1), L=8, w=2, n=2, short=(-4, -10), dx=.5, yaw=3.2, root=(2, 2, 2), rest=38, thin=-.14, dy=.2, round=0),
    leg=dict(L=(1.4, 1.6, 1.4), rest=(-40, 62, -30), x=1.0, t=1, thin=-.3, pad=(1, 1, 1), claw=(1, 1, -.34),
             thigh=[("th1", (2, 2, 2), (0, -.7, 0), (0, 0, 0), "trous")],
             shin=[("dr1", (1, 2, 1), (0, -.7, 0), (0, 0, 0), "trous")],
             foot=[("ts", (1, 2, 1), (0, -.7, 0), (0, 0, 0), "toe", -.25)],
             toes=[("a", -.2, .2, -24, 1.4), ("b", 0, .3, 2, 1.4), ("c", .2, .2, 26, 1.4), ("h", 0, -.2, 0, -1.4)]),
    seg={2: dict(wb=.70, wt=.50)}, slow=.6, dip=60, squat=.1, sit=.12, tuck=(4, 6, 60, 50), song=.8, spreads=(),
    air=dict(beat=.1, amp=52, lag=.06, bob=.3, dihedral=8, fanglide=10, fanland=16, fanfly=4, tuck=(60, 104, 104, 170), n1=2, n2=0, diveback=(50, 14, 16)))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP; mood = None
    GREEN = [(14, 52, 36), (18, 72, 44), (24, 94, 52), (34, 116, 60), (50, 138, 68), (76, 158, 78), (110, 178, 94)]
    BLUE = [(16, 22, 70), (20, 32, 96), (26, 42, 122), (34, 54, 146), (46, 70, 168), (66, 94, 188), (96, 124, 204)]
    RAMP = {("forest", 1): GREEN, ("forest", 0): GREEN, ("desert", 1): GREEN, ("desert", 0): GREEN}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (30, 20, 18))); FOOT, CLAW = (58, 46, 44), (30, 24, 24)

    def __init__(self, *a):
        super().__init__(*a); self.f = self.v == "forest"; self.FLIGHT = (62, 52, 54)

    def glint(self, n, blue=False): return ((70, 110, 255) if n > .4 else (150, 70, 255) if n > .15 else (40, 220, 255)) if blue else ((90, 255, 130) if n > .45 else (255, 214, 80) if n > .18 else (50, 240, 220))

    def local(self, *a):
        r = super().local(*a); self.q = r[3:6]; return r

    def plumage(self, bone, c, face, i, j, w, nr, r):
        n = rnd(i, j, sum(map(ord, c.key))); pv = P["piv"].get(bone, (0, 0)); x, a, u = abs(self.q[0]), self.q[2] + pv[0], self.q[1] + pv[1]; sheen = self.mood == "sheen"
        q = -(u - interp([(3, 0), (8, 1.4)], a)) - .3 * x + (n - .5) * .5                               # how far round to the belly
        if r == "trous": return None if sheen else (232, 230, 222)                                      # white tufts at the ankles
        if self.f and q > .5:
            if self.male and a > 5.6: return ((255, 40, 60) if n > .3 else (255, 96, 48)) if sheen else mul((66, 14, 24), .85 + .4 * n)
            if sheen: return None
            b = (222, 220, 208); return mix(b, self.GREEN[4], .35) if self.male and x > 1.4 and n > .4 else mul(b, .92 + .1 * n)
        blue = not self.f and a > 2.6 + (n - .5) * 1.2
        if sheen: return self.glint(n, blue)
        ramp = self.BLUE if blue else self.GREEN; t = 3 + nr[1] * .8 + (n - .5) * 1.5 - (0 if self.male or self.f else .4)
        return ramp[max(0, min(6, round(t)))]

    def trailing(self, X, n, C): return 4.8

    def wingcolor(self, kind, a, b, under, c, face, i, j):
        if kind in ("lead", "covert"):
            if self.mood == "sheen": return self.glint(rnd(i, j, 7)) if kind == "covert" and not under else None
            return self.GREEN[3 if (i + j) % 2 else 2]
        if self.mood == "sheen": return None
        return mul(mix(self.FLIGHT, (120, 108, 108), .35 if under else 0), .8 if (math.floor(a) % 3 == 2 if kind == "second" else b < 1) else 1.12)

    def tailcolor(self, a, b, under, c, i, j):
        if self.f:
            L = (5, 6, 7)[c.n]
            if a > L: return None
            if self.mood == "sheen": return self.glint(rnd(i, j, 3)) if c.n == 0 and not under else None
            if c.n == 0: return self.GREEN[3 if b < 1 else 4]
            if not self.male and a > L - 2: return (236, 234, 226)                                             # white tips of the female
            return mul((44, 36, 52), .85 if b < 1 else 1.1)
        if self.mood == "sheen": return self.glint(rnd(i, j, 3), True)
        return self.BLUE[(2 if b < 1 else 3) - (0 if self.male else 1)]

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        row = math.floor(ny * c.h); g = n in ("sh", "cov")
        if self.mood == "sheen": return self.glint(rnd(i, j, 5)) if g else None
        if g: return self.GREEN[max(0, min(6, round(3 + (rnd(i, j, len(c.key)) - .5) * 1.8)))]
        return mul(self.FLIGHT, 1.12 if row % 2 else .82)
