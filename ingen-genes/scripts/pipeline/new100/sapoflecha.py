"""InGen Genes, living animal of the jungle - poison dart frogs, on the frog workshop ra.py. 200 model pixels = 1 m, drawn four times as large as they are (4.5 cm become 18 cm), or nobody would see them.
Two real kinds: forest = blue dyeing dart frog (Dendrobates tinctorius "azureus": sky blue back with black spots, no two alike, limbs azure, belly darker blue), desert = golden poison frog (Phyllobates terribilis: one even golden yellow, black eyes, a little longer).
Fact (Animal Diversity Web, D. azureus and P. terribilis): 3-4.5 cm and 4.7-5.5 cm, females larger and plumper, males with larger toe discs; hunched back; out by day, bold, always moving in short leaps; ants, mites, beetles, termites are their food and the source of their poison, those raised by people have none; males call, both sexes wrestle for their place;
the father keeps the eggs moist and carries the tadpoles on his back to water; the golden one never climbs, drums with its middle toe before it strikes, does push-ups to show rank, and the Embera rub their darts on its back. Guess: exact spots and shades."""
import sys
from kit67 import *
from skin import *
import ra, ra_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "dart_frog", 7.0, .08, .05, True, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = .32; DEADNECK = 0; CUTOUT = (); DIPS = ("cling", "clamber", "swim", "spar", "eat")
SHOW = ("run", "lash", "call", "spar"); PHOTO = ("idle", 0, {}); LENS, LIFT = 50, .5; SHEET = dict(cam=[-5.2, -3.6, 1.7], target=[0, -.7, .85], lens=36); CAMS = {"run": dict(lens=30, target=[0, 0, .9]), "clamber": dict(lens=36, target=[0, 0, .8])}
LABEL = dict(forest="azul, de manchas", desert="dourado, o mais venenoso", walk="anda", run="aos saltinhos", lash="língua grudenta", call="canta com o papo cheio", spar="luta de machos")
INFO = dict(guide="forest", egg=(0x2A62D8, 0x0C1024), drops=[("minecraft:slime_ball", 0, 1)], pt="Sapo-ponta-de-flecha", en="Poison Dart Frog")
CYCLE = dict(walk=(.56, 1.7, .62, .34, .03, 1.5, 5.0, 14, (0, .5, .5, 0)), run=(.42, 1, .24, .2, .05, 1, 1, 20, None), t=1.0, w=0, fight="bite")
HOPS = dict(run=(.50, 90.0, .30, 9.0, 6.5, 1), walk=(.52, 34.0, .42, 2.2, 3.0, .25)); TRILL, SONG = 9, 2.0; CLING = (6, 24); RIDERS = 1; DISC = 2; FY = [9.0]
# z, y, up, down, half width
ST = dict(v=(-4.4, 5.9, 2.2, 2.2, 2.4), r0=(-1, 7.0, 3.3, 3.6, 3.8), r1=(5, 8.9, 4.4, 4.9, 4.7), m=(12, 10.4, 4.2, 5.2, 4.9), c=(19, 11.4, 3.7, 4.6, 4.6))
NK = dict(n0=(17.5, 11.3, 3.7, 4.4, 4.6), n1=(23.5, 12.2, 3.3, 3.8, 4.5))
PIV = dict(body=(0, 7.0), neck_1=(18, 11.2), head=(22, 12.2))
TH = ((3.0, 7.0, 11.0, 3), (-.6, 13.0, 3), (7, 22)); SH = (3.2, 18.5); ARM = ((3.8, 4.4), (.8, 5.6)); FA = 2
TOES = [(3, -34), (5, -8), (8, 12), (6, 32), (4, 58)]; FTOES = [(2, -44), (4, -10), (5, 14), (3, 44)]
HEAD = dict(pitch=-6, up=[(-5, 6.0, -3.4, 8.8), (3, 6.6, -3.2, 9.4), (10, 6.2, -3.0, 8.8), (16, 4.8, -2.8, 7.0), (21, 3.0, -2.6, 4.9), (23.6, 1.4, -2.5, 3.4)], lo=[(-4, -3.2, -8.0, 8.4), (5, -3.1, -7.2, 9.0), (12, -2.9, -6.2, 7.8), (18, -2.7, -5.0, 5.6), (22.4, -2.5, -3.9, 3.6)],
            jaw=(0, -1.6, -1.0), eye=(10.2, 3.9, 10.4, 6, 6, 10), sac=(-7.0, 9, 13), nose=(3.2, 1.6, 21.8), ear=(-.2, 2.6, 1.8))
ME = sys.modules[__name__]


def build(hip=HIP): return ra.build(ME, hip)
def fit(): return ra.fit(ME)
def maker(sp): return ra.maker(ME, sp)
def dead(mk): return ra.dead(ME, mk)


class Coat(Skin):
    HIP = HIP; TRUNK = [(a, b, c, d) for a, b, c, d, _ in sorted(ST.values())]; NECK = []; HEAD = HEAD
    #        back (7 steps dark to light), limbs (7), spots, belly, sac
    LOOK = {("forest", 1): (((26, 78, 186), (36, 98, 206), (50, 120, 222), (66, 142, 234), (88, 164, 242), (118, 186, 248), (156, 208, 252)), ((12, 26, 104), (16, 36, 128), (20, 46, 150), (26, 58, 172), (34, 72, 192), (48, 90, 208), (72, 116, 222)), (9, 10, 24), (30, 70, 176), (74, 134, 222)),
            ("desert", 1): (((176, 104, 8), (200, 128, 12), (222, 152, 18), (240, 178, 28), (250, 198, 44), (255, 214, 72), (255, 228, 116)), ((172, 104, 10), (196, 128, 14), (218, 150, 20), (236, 174, 30), (246, 192, 46), (252, 206, 72), (255, 220, 110)), (150, 92, 14), (240, 184, 52), (255, 220, 104))}
    LOOK[("forest", 0)] = LOOK[("forest", 1)]; LOOK[("desert", 0)] = LOOK[("desert", 1)]
    RAMP = {k: v[0] for k, v in LOOK.items()}; HEADC = {k: ((0, 0, 0), (20, 14, 12)) for k in LOOK}

    @property
    def look(self): return self.LOOK[self.v, int(self.male)]

    def shade(self, t, c, face, i, j, amp=1.0, limb=0):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j); return self.look[limb][max(0, min(6, round(t + (r - .5) * .8 * amp)))]

    def spot(self, x, y, z, cell, size, k=0):
        """irregular round spots, each at its own place; the pattern of the female is another one"""
        k += 0 if self.male else 50; X, Y, Z = x / cell, y / cell * .8, z / cell; best = 9
        for a in range(-1, 2):
            for b in range(-1, 2):
                for d in range(-1, 2):
                    u, v, w = math.floor(X) + a, math.floor(Y) + b, math.floor(Z) + d
                    s = .55 + .75 * rnd(u, v, w, k + 4); best = min(best, math.dist((X, Y, Z), (u + rnd(u, v, w, k + 1), v + rnd(u, v, w, k + 2), w + rnd(u, v, w, k + 3))) / s)
        return best + (vnoise(x, y, z, cell * .35, k + 9) - .5) * .22 < size

    def iris(self, i, j, rw, rh, west):
        if (i, j) == ((1, 1) if west else (rw - 2, 1)): return (236, 240, 250)
        d = math.hypot(i - (rw - 1) / 2, j - (rh - 1) / 2)
        return (8, 7, 10) if d < 2.4 else (34, 26, 22) if self.v == "forest" else (44, 26, 12)

    def coat(self, part, x, y, z, c, face, i, j, nr):
        """the head, in half pixels of its own"""
        back, limb, dark, belly, sac = self.look; T = lambda t, k=1.0: self.shade(t, c, face, i, j, k); blue = self.v == "forest"
        if part == "sac": return mix(sac, (255, 255, 255), .22 * max(0, nr[1] + .3)) if (i + j) % 4 else mix(sac, back[2], .3)
        if part == "nostril": return dark if blue else (120, 70, 14)
        if part == "socket": return T(1.6, .3) if blue else T(2.4, .3)
        if part in ("throat", "lip"):
            if part == "lip" and nr[1] > -.4: return T(3.6 if blue else 4.2, .6)
            return dark if blue and self.spot(x, 0, z, 9, .26, 7) else mix(belly, back[4], .25 + .1 * rnd(i, j, 4))
        if part == "ear": return T(2.4)
        t = 3.4 + 1.2 * max(0, nr[1]); 
        if part == "lid": return T(4)
        if blue and part in ("head", "bulge") and (y > 1.0) and self.spot(x + 40, y * .5, z, 8.4, .42, 3): return mix(dark, back[0], .12 * rnd(i, j, 9))
        return T(t + (.8 if part == "bulge" else 0), .7)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "sac") or bone[:6] == "tongue": return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); r = c.role; back, limb, dark, belly, sac = self.look; blue = self.v == "forest"
        T = lambda t, k=1.0, l=0: self.shade(t, c, face, i, j, k, l)
        if r == "tadpole": return (240, 240, 236) if face == "front" and j == 1 and i in (0, rw - 1) else (84, 62, 46) if (i + j) % 3 else (112, 86, 62)
        if r == "tadtail": return (58, 52, 56) if j else (84, 76, 80)
        if r == "disc": return mix(T(5, .4, 1), (190, 200, 230) if blue else (255, 236, 170), .25)
        if r in ("toe", "paw"): return T(3.4 if blue else 3.6, .6, 1)
        if r == "leg":
            t = 3.0 + 1.3 * nr[1]
            if blue and self.spot(x * 1.0 + 9, y, z, 4.4, .24, 21): return mix(dark, limb[0], .25)
            return T(t, .8, 1)
        z_, v = self.spine(bone, y, z); v = max(0, min(1, v))
        if v < .26 and nr[1] < .2: return dark if blue and self.spot(x, 0, z, 6, .2, 31) else mix(belly, back[4], .15 + .15 * rnd(i, j, 8))
        t = interp([(.2, 2.6), (.5, 3.2), (.8, 4.0), (1, 4.6)], v)
        if blue:
            if v > .42 and self.spot(x, y * .7, z, 5.6, .44, 1): return mix(dark, back[0], .14 * rnd(i, j, 9))
            return T(t, .8) if v > .36 else mix(T(t), T(3, .5, 1), .5)
        return mix(T(t, .7), dark, .28) if vnoise(x, y, z, 3.2, 5) > .74 else T(t, .7)
