"""InGen Genes, living animal of cold coasts - penguin. Few sharp blocks. Workshop of the birds: ave.py (one pair of stiff wings, P["flipper"]); head in pinguim_head.py. 64 model pixels = 1 m (70 cm tall).
Two real kinds, each with its own coat: arctic (snow and ice) = Adelie penguin (Pygoscelis adeliae: black and white, black head, white ring round the eye, long brush of a tail), forest (stony and mild shores) = Magellanic penguin
(Spheniscus magellanicus, the one that drifts to the beaches of Brazil: two black bands across the breast, white band round the face, dark mottled feet).
Fact (Wikipedia; Australian Antarctic Program; SeaWorld): Adelie about 70 cm and 3-6 kg, Magellanic 61-76 cm and 2.7-6.5 kg, males a little larger; swims 4-8 km/h with bursts, leaps out of the water while it swims and up on to the ice, slides on its belly over snow, builds a nest of pebbles,
Magellanic in burrows or under bushes; chicks in grey down. Guess: exact shades, length of the flipper (about 19 cm)."""
import ave
from ave import *
from pinguim_head import HEAD
SP, SCALE = "penguin", .25; HIP = 6.4
SHUT = (0, 0, 0); SHUTX = .24; LIGHT = True; SHADOW = .26; MOODS = ("baby",)
SHOW = ("walk", "slide", "dive", "display"); LENS, LIFT = 46, .6
LABEL = dict(forest="pinguim-de-magalhães", arctic="pinguim-de-adélia", walk="anda", slide="desliza de barriga", dive="nada", display="chama a fêmea")
INFO = dict(guide="arctic", egg=(0x1B1D26, 0xF0EFEA), drops=[("minecraft:feather", 0, 2)], pt="Pinguim", en="Penguin")
CYCLE = dict(walk=(.50, 1.5, .62, .20, .02, .03, 0, 9, 16), run=(.32, 1.7, .54, .26, .03, .05, 6, 11, 22), stalk=(.7, .8, .7, .2, .1, .01, 0, 3, 12), t=.8, tail=(1,), wave=4, strike="peck")
PITCH = 80


def more(mk):
    from gen_theropods61 import S, add, body, jaw, keyed
    n, s, fold, fan = mk.neck, mk.stand, mk.fold, mk.fan; r1, r2 = P["bend"]
    root = lambda y=0, z=0: {"root": [0, y, z]}
    def roll(name, a, out):                                                                            # waddles: rocks over the foot it stands on, flippers held off
        c = mk.A[name]; T = c["animation_length"]; B = c["bones"]
        for b, f in (("body", 1), ("head", -.9)):
            for k in list(B[b]["rotation"]): B[b]["rotation"][k][2] = round(B[b]["rotation"][k][2] + f * a * math.sin(2 * math.pi * (float(k) / T - .07)), 2)
        for d, g in (("l", 1), ("r", -1)): B[f"{d}_fold"] = {"rotation": {k: [0, round(g * (out + 7 * math.sin(2 * math.pi * float(k) / T) * g), 2), 0] for k in B["body"]["rotation"]}}
    roll("walk", 8, 16); roll("run", 11, 34)
    flat = lambda b=0, h=0, y=0: {**body(PITCH - b), "neck_1": [-14 - r1, y, 0], "neck_2": [-16 - r2, y, 0], "head": [-(PITCH - b) + 30 + r1 + r2 + h - (PITCH - P["headrest"] - r1 - r2) * 0, y, 0]}          # belly down, head up
    legs = lambda t, a, up=0: {k: v for d in "lr" for k, v in mk.legs(*(q + a * S(t + (.5 if d == "r" else 0)) for q in (84, 90, 96)), 165 + up).items() if k.startswith(d)}
    # on its belly over the snow, pushed by the toes
    push = lambda t: max(0, S(t))
    mk.put("slide", .9, lambda t: add(root(2.2 + .3 * S(t), 14), flat(0, 0), body(1.2 * S(t), 0, 2 * S(t)), legs(t, 14), fold(30 + 12 * S(t), 8 * S(t)), fan(4, -30)), 32)
    # flies under water: slow strokes of the stiff wings, feet and tail steer
    long_ = lambda: {**body(PITCH), "neck_1": [-4 - r1, 0, 0], "neck_2": [-4 - r2, 0, 0], "head": [-PITCH + 8 + r1 + r2, 0, 0]}
    beat = lambda t: {f"{d}_fold": [0, g * 62, g * (38 * S(t))] for d, g in (("l", 1), ("r", -1))}
    mk.put("dive", .7, lambda t: add(root(3.5 - .6 * S(t + .25), 14), long_(), body(2.5 * S(t + .2)), legs(t, 3, 14), beat(t), fan(3, -34)), 28)
    # rests on the water like a low boat
    mk.put("swim", 1.6, lambda t: add(root(-1.5 + .3 * S(2 * t), 10), flat(14, -6), body(0, 2 * S(t), 2 * S(t)), legs(2 * t, 26), fold(16 + 6 * S(2 * t), 6 * S(2 * t)), fan(3, -20)), 40)
    # bill to the sky, flippers beating slowly
    up = keyed([(0, s(0)), (.12, add(s(.01), body(4), n(-6, -44))), (.88, add(s(.01), body(4), n(-6, -44))), (1, s(0))]); w = lambda t: max(0, min(1, t / .12, (1 - t) / .12))
    mk.put("display", 3.2, lambda t: add(up(t), fold(w(t) * (52 + 18 * S(6 * t))), jaw(w(t) * (7 + 6 * S(12 * t))), {"head": [0, 0, 7 * w(t) * S(2 * t)]}), 96)
    mk.put("call", 1.5, lambda t: add(up(t), fold(w(t) * (30 + 14 * S(3 * t))), jaw(w(t) * (9 + 7 * S(8 * t)))), 60, False)
    # a deep bow: stiff as it is, the bill reaches the ground only when the back lies almost level
    base = s(-.04); low = lambda l, a, h: add(base, body(l), n(a, h)); B = min(((abs(mk.head_low(low(l, a, h)) - .5) + abs(l - 58) * .02 + abs(l + a + h - 62) * .02, l, a, h) for l in range(50, 74, 4) for a in range(10, 70, 6) for h in range(-50, 40, 10)))[1:]
    dn, nk, top = low(*B), low(B[0] - 6, B[1] - 14, B[2] + 4), low(16, -4, -30)
    c = keyed([(0, nk), (.06, add(dn, jaw(18))), (.12, dn), (.17, nk), (.23, add(dn, jaw(18))), (.29, dn), (.40, add(top, jaw(16))), (.46, top), (.52, add(top, jaw(12))), (.58, top), (.74, add(base, body(4))), (.86, add(base, body(4), n(0, 0, 10, 24))), (1, nk)])
    mk.put("eat", 4.0, lambda t: add(c(t), fold(14 + 4 * S(3 * t))), 90)
    c2 = keyed([(0, dn), (.2, add(dn, jaw(8))), (.32, dn), (.5, add(base, body(2), n(-6, -34))), (.72, add(base, body(2), n(-6, -34))), (.92, dn), (1, dn)])
    mk.put("drink", 3.4, lambda t: add(c2(t), fold(12)), 60)
    # sleeps and rests on its belly
    lie = lambda t, h: add(root(2.0 + .25 * S(t), 8), flat(4, h), mk.legs(84, 90, 96, 165), fold(10), fan(2, -28))
    look = keyed([(0, n()), (.25, n()), (.28, n(0, 0, 14, 30)), (.55, n(0, 0, 14, 30)), (.58, n(0, 0, -12, -24)), (.84, n(0, 0, -12, -24)), (.87, n()), (1, n())])
    mk.put("rest", 8, lambda t: add(lie(3 * t, 0), look(t)), 64)
    mk.put("sleep", 5, lambda t: add(lie(t, 0), n(34, -14)), 24)


P = dict(sp=SP, scale=SCALE, shadow=SHADOW, hip=HIP, pitch=PITCH, bend=(5, 5), nod=0, head=HEAD, more=more, flipper=True,
    # along the trunk (upwards when it stands): z, y (the back), up, down, half width
    st=dict(t0=(-5.6, 1.6, 2.2, 2.6, 3.0), h=(-1.8, .8, 4.6, 5.6, 5.4), b1=(5.4, .2, 5.4, 7.0, 6.5), b2=(14.0, .2, 5.2, 6.6, 6.1), b3=(21.4, .6, 4.2, 4.9, 5.0)),
    nk=dict(n0=(20.4, .7, 4.0, 4.6, 4.6), n1=(26.0, 1.0, 3.3, 3.6, 3.7), n2=(31.4, 1.2, 2.6, 2.7, 2.8)),
    piv=dict(body=(0, 0), neck_1=(20.8, .7), neck_2=(26.0, 1.0), head=(32.2, 1.6)),
    wing=dict(at=(4, 2, 7), lead=1, slot=1),
    fold=dict(at=(5.3, .4, 21.2), slope=-3, yaw=7, roll=4, slabs=[("f1", (1, 3, 5), (.2, 0, -1.6), (0, 0, 0), .1), ("f2", (1, 4, 6), (.3, -.1, -6.4), (0, 0, 0), .05), ("f3", (1, 3, 4), (.3, .2, -11.2), (4, 0, 0), 0)]),
    tail=dict(at=(-5.0, 2.4), L=9, w=2, n=2, short=(.8, 2), dx=.8, yaw=5, root=(3, 2, 3), rest=34, thin=-.2),
    leg=dict(L=(2.2, 2.4, 1.4), rest=(-44, 62, -18), x=2.9, t=1, thin=0, pad=(3, 1, 2), claw=(1, 1, -.2),
             thigh=[("th1", (4, 4, 4), (0, -.6, 0), (0, 0, 0), "trous")], shin=[("dr1", (3, 3, 3), (0, -1.0, 0), (0, 0, 0), "trous", .05)], foot=[("ts", (2, 2, 2), (0, -.6, 0), (0, 0, 0), "toe", -.1)],
             toes=[("a", -.8, .6, -18, 4), ("b", 0, .8, 0, 5), ("c", .8, .6, 18, 4)], web=[((3, 1, 2), 2), ((4, 1, 2), 3.4)], webthin=-.2),
    seg={1: dict(wb=.72, wt=.6), 2: dict(wb=.72, wt=.6), 3: dict(wb=.7, wt=.6)}, slow=1.0, dip=60, squat=.05, sit=.10, tuck=(6, 6, 60, 40), song=1.4, sucks=False, wag=6, preen=(14, 20, 40, 50), peck=.8,
    air=dict(beat=.4, amp=30))


def build(hip=HIP): return ave.build(P, hip)
def fit(): return ave.fit(P)
def maker(sp): return ave.maker(P)
def post(mk): ave.post(mk, P)
def dead(mk): return ave.dead(mk, P)


class Coat(ave.Coat):
    P = P; HIP = HIP; mood = None
    COAL = [(14, 15, 20), (22, 24, 31), (30, 33, 43), (40, 44, 57), (54, 59, 75), (74, 80, 98), (100, 106, 124)]
    SLATE = [(24, 23, 25), (34, 33, 36), (45, 44, 47), (58, 56, 59), (74, 71, 73), (94, 90, 90), (118, 113, 111)]
    RAMP = {("arctic", 1): COAL, ("arctic", 0): COAL, ("forest", 1): SLATE, ("forest", 0): SLATE}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (66, 36, 24))); CLAW = (34, 32, 34)
    WHITE = (240, 240, 236)

    def __init__(self, *a): super().__init__(*a); self.f = self.v == "forest"; self.FOOT = (66, 58, 60) if self.f else (222, 168, 156)
    def local(self, *a): r = super().local(*a); self.q = r[3:6]; return r

    def texel(self, bone, c, face, i, j, rw, rh):
        n = rnd(i, j, sum(map(ord, c.key))); r = c.role
        if r == "toe":
            if face == "bottom": return mul((38, 34, 36), .9 + .2 * n)
            if self.f and n > .72: return mul((196, 140, 132), .95)                                                          # dark feet with pink blotches
            return mul(self.FOOT, .9 + .2 * n)
        if self.mood == "baby" and r in ("torso", "neck", "trous", "fwing", "rect"):
            q = super().texel(bone, c, face, i, j, rw, rh)
            if q is None: return None
            return mul((92, 88, 88) if not self.f else (124, 108, 94) if r in ("fwing", "rect") or self.q[1] > -1.5 else (176, 164, 148), .84 + .3 * n)
        return super().texel(bone, c, face, i, j, rw, rh)

    def plumage(self, bone, c, face, i, j, w, nr, r):
        n = rnd(i, j, sum(map(ord, c.key))); pv = P["piv"].get(bone, (0, 0)); a, u = self.q[2] + pv[0], self.q[1] + pv[1]; x = abs(self.q[0])         # a along the trunk, u towards the back
        W = mul(self.WHITE, (.95 if (j + i // 2) % 3 else .9) + .05 * n - (.06 if a < 2 else 0)); B = self.scallop(2.2 + nr[1] * .8, c, "", i, j, .8, (3, 3)); neck = bone.startswith("neck")
        if abs(nr[2]) > .75: W = mul(W, .74)                                                                                 # the ledges between the slabs of the trunk face the sky on an upright bird: no white lines
        elif u < -1 and nr[1] > -.6 and x < 3.6: W = mul(W, .84)
        if r == "trous": return W if nr[2] > -.4 or nr[1] < .3 else B
        if bone == "tail_1": return B
        if not self.f:                                                                                                       # Adelie: the black of the head ends in a point on the throat
            edge = -.6 + .5 * (n > .6) + (max(0, 6 - a) * .2)
            if a > 25.6 - (1.5 if x < 1 and u < -1 else 0) - (1 if n > .7 else 0): return B
            return B if u > edge + (.8 if a > 18 else 0) else W
        edge = .4 + .5 * (n > .6)                                                                                             # Magellanic: a broad collar and a thin horseshoe that runs down the flanks
        if u > edge: return B
        if a > 28.4: return W if x < 2.4 or u < -.2 else B
        if 23.4 + .4 * (n > .5) < a: return B
        arch = 20.4 - .07 * x * x
        if u < -1 and arch - .8 < a < arch + .8 or x > 4.2 and 2 < a < 19 and -2.7 < u < -1.2: return mul(self.ramp[1], .9 + .2 * n)
        if a < 17 and n > .985: return self.ramp[2]                                                                           # single dark spots, each bird its own
        return W

    def foldcolor(self, n, x, y, z, c, face, i, j, rw, rh, nx, ny, nz):
        e = rnd(i, j, len(c.key)); outer = face == ("east" if c.k > 0 else "west"); B = self.ramp[2 if (i + j) % 3 else 1]
        rear = ny > .9 if face in ("east", "west") else face == "top"
        if rear: return mul(self.WHITE, .92 + .06 * e)                                                                         # white trailing edge
        if face in ("east", "west") and not outer: return mul((232, 226, 220), .92 + .08 * e) if n != "f3" or e > .5 else mul(B, 1.2)
        return mul(B, .95 + .15 * e)

    def tailcolor(self, a, b, under, c, i, j): return mul(self.ramp[1], .85 if b < 1 else 1.12)
