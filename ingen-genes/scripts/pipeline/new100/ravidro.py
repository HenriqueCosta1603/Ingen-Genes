"""InGen Genes, living animal of the jungle - glass frogs, on the frog workshop ra.py. 258 model pixels = 1 m, drawn five times as large as they are (2.6 cm become 14 cm).
Two real kinds: forest = northern glass frog (Hyalinobatrachium fleischmanni: lime green back with faint yellow dots), desert = reticulated glass frog (H. valerioi: large yellow spots in a green net, as if it carried the eggs it guards).
Fact (Taboada et al. 2022, Science; Wikipedia, H. valerioi; National Geographic): 24-26 mm; belly skin and muscle clear, liver and gut wrapped in white mirrors, golden eyes; asleep by day upside down under broad leaves with nearly nine tenths of the red cells packed into the liver, which makes it 34-61% clearer;
awake by night on leaves over streams; the males call with a high peep, sit by the eggs on the underside of the leaf and wet them, the reticulated one day and night. Guess: exact dots; the heart is shown red (in both it lies partly under white tissue)."""
import sys
from kit67 import *
from skin import *
import ra, ra_head as KH
SP, HIP, SCALE, SHADOW, QUAD, LIKE = "glass_frog", 7.0, .062, .04, True, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = .75; DEADNECK = 0; CUTOUT = (); DIPS = ("cling", "clamber", "swim", "spar", "eat", "hang")
SHOW = ("run", "hang", "call", "lash"); PHOTO = ("idle", 0, dict(cam=[-5.0, -3.0, .75], target=[0, -.35, .85], lens=48)); LENS, LIFT = 50, .5; SHEET = dict(cam=[-5.2, -3.6, .75], target=[0, -.7, .85], lens=36); CAMS = {"call": dict(lens=34, target=[0, -.5, .95]), "lash": dict(lens=34, target=[0, -.8, .8]), "run": dict(lens=30, target=[0, 0, .9]), "clamber": dict(lens=36, target=[0, 0, .8]), "hang": dict(lens=38, target=[0, -.6, 1.6])}
LABEL = dict(forest="verde-limão", desert="reticulada", walk="anda", run="aos saltos", lash="língua grudenta", call="assobia de noite", hang="dorme debaixo da folha")
INFO = dict(guide="forest", egg=(0x9BD44A, 0xF2E45C), drops=[("minecraft:slime_ball", 0, 1)], pt="Rã-de-vidro", en="Glass Frog")
CYCLE = dict(walk=(.56, 1.7, .62, .34, .03, 1.5, 5.0, 14, (0, .5, .5, 0)), run=(.42, 1, .24, .2, .05, 1, 1, 20, None), t=1.0, w=0, fight="bite")
HOPS = dict(run=(.54, 120.0, .28, 13.0, 7.5, 1), walk=(.60, 30.0, .46, 2.0, 2.8, .2)); TRILL, SONG = 3, 1.2; CLING = (6, 24); DISC = 2; FY = [8.0]; GLASS = 1; HANG = 41; EGGS = (17, 4, 9); HEART = (0, 1.0, 13.6)
# z, y, up, down, half width
ST = dict(v=(-4, 6.0, 1.9, 2.0, 2.4), r0=(-1, 6.8, 2.7, 3.1, 4.0), r1=(5, 8.0, 3.4, 4.3, 5.4), m=(12, 9.0, 3.3, 4.6, 5.8), c=(19, 9.8, 3.0, 4.0, 5.2))
NK = dict(n0=(17.5, 9.7, 3.0, 3.9, 5.2), n1=(23.5, 10.4, 2.7, 3.3, 5.2))
PIV = dict(body=(0, 7.0), neck_1=(18, 9.6), head=(22, 10.4))
TH = ((3.0, 8.0, 12.0, 2), (-.6, 14.6, 2), (7, 24)); SH = (4.0, 18.5); ARM = ((4.6, 4.0), (.8, 5.6)); FA = 2
TOES = [(3, -36), (5, -10), (8, 12), (6, 34), (4, 60)]; FTOES = [(3, -46), (5, -12), (6, 14), (4, 44)]
HEAD = dict(pitch=-4, up=[(-5, 5.2, -3.0, 10.2), (3, 5.8, -2.9, 11.4), (9, 5.4, -2.8, 10.8), (14, 4.2, -2.7, 8.8), (17.6, 2.6, -2.6, 6.2), (19.4, 1.2, -2.5, 4.4)], lo=[(-4, -2.9, -7.0, 9.8), (5, -2.8, -6.2, 10.8), (11, -2.7, -5.2, 9.4), (15.4, -2.6, -4.2, 6.8), (18.4, -2.5, -3.5, 4.6)],
            jaw=(0, -1.4, -1.0), eye=(9.8, 5.3, 8.6, 7, 6, 30), bulge=7, sac=(-6.0, 8, 13), nose=(3.0, 1.4, 17.4))
ME = sys.modules[__name__]


def organs():
    """gut and liver in their white mirrors, the thin backbone over them; z ahead of the hip, y over it"""
    return [box("gut1", (7, 4, 6), (0, .3, 4.4), (0, 0, 0), "gut"), box("gut2", (5, 3, 5), (.5, -.4, 1.4), (0, 14, 0), "gut", -.1), box("liver", (6, 3, 4), (-.4, .8, 9.2), (0, 0, 0), "liver"), box("spine", (1, 1, 20), (0, 3.2, 9), (-7, 0, 0), "bone", -.1)]


def heart(): return [box("heart", (3, 3, 3), (0, 0, 0), (0, 0, 40), "heart", -.2)]
def build(hip=HIP): return ra.build(ME, hip)
def fit(): return ra.fit(ME)
def maker(sp): return ra.maker(ME, sp)
def dead(mk): return ra.dead(ME, mk)


class Coat(Skin):
    HIP = HIP; TRUNK = [(a, b, c, d) for a, b, c, d, _ in sorted(ST.values())]; NECK = []; HEAD = HEAD
    #        back (7 steps dark to light), limbs, spots, belly
    LOOK = {("forest", 1): (((74, 138, 40), (96, 164, 50), (118, 188, 60), (138, 206, 74), (158, 220, 92), (180, 232, 116), (204, 242, 146)), (150, 214, 104), (232, 240, 120), (206, 236, 196)),
            ("desert", 1): (((50, 104, 34), (64, 126, 40), (80, 146, 46), (98, 164, 54), (118, 182, 66), (140, 198, 84), (164, 212, 104)), (170, 204, 92), (246, 220, 56), (222, 232, 186))}
    LOOK[("forest", 0)] = LOOK[("forest", 1)]; LOOK[("desert", 0)] = LOOK[("desert", 1)]
    RAMP = {k: v[0] for k, v in LOOK.items()}; HEADC = {k: ((0, 0, 0), (20, 14, 12)) for k in LOOK}

    @property
    def look(self): return self.LOOK[self.v, int(self.male)]

    def shade(self, t, c, face, i, j, amp=1.0):
        r = rnd(sum(map(ord, c.key)), ord(face[0]), i, j); return self.look[0][max(0, min(6, round(t + (r - .5) * .8 * amp)))]

    def spot(self, x, y, z, cell, size, k=0):
        """round spots, each at its own place"""
        k += 0 if self.male else 50; X, Y, Z = x / cell, y / cell * .6, z / cell; best = 9
        for a in range(-1, 2):
            for b in range(-1, 2):
                for d in range(-1, 2):
                    u, v, w = math.floor(X) + a, math.floor(Y) + b, math.floor(Z) + d
                    s = .7 + .5 * rnd(u, v, w, k + 4); best = min(best, math.dist((X, Y, Z), (u + .2 + .6 * rnd(u, v, w, k + 1), v + .2 + .6 * rnd(u, v, w, k + 2), w + .2 + .6 * rnd(u, v, w, k + 3))) / s)
        return best < size

    def iris(self, i, j, rw, rh, west):
        if (i, j) == ((2, 1) if west else (rw - 3, 1)): return (250, 250, 244)
        if j == rh // 2 and 1 < i < rw - 2 or abs(j - (rh - 1) / 2) < 1 and abs(i - (rw - 1) / 2) < 1.2: return (18, 14, 10)      # a level slit in gold
        return (238, 200, 78) if (i + j) % 3 else (212, 166, 48)

    def green(self, x, y, z, t, c, face, i, j, cell):
        """the back: faint dots on lime green, or large yellow spots in a green net"""
        if self.v == "desert": return mix(self.look[2], (255, 240, 120), .3 * rnd(i, j, 3)) if self.spot(x, y, z, cell, .46, 5) else self.shade(t, c, face, i, j, .8)
        return self.look[2] if self.spot(x, y, z, cell * .8, .19, 5) else self.shade(t, c, face, i, j, .8)

    def coat(self, part, x, y, z, c, face, i, j, nr):
        """the head, in half pixels of its own"""
        back, limb, dot, belly = self.look; t = 3.6 + 1.2 * max(0, nr[1])
        if part == "sac": return (*mix(belly, (255, 255, 255), .35 * max(0, nr[1] + .4)), 130)
        if part == "nostril": return back[0]
        if part in ("socket", "lid"): return self.shade(4.6, c, face, i, j, .3)
        if part == "throat": return (*belly, 120)
        if part == "lip": return (*mix(belly, back[5], .55), 205)
        if part == "head" and y < .6 and nr[1] < .5: return (*mix(self.shade(t, c, face, i, j), belly, .35), 215)
        return self.green(x + 40, y, z, t + (.6 if part == "bulge" else 0), c, face, i, j, 7.5)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; back, limb, dot, belly = self.look; N = rnd(sum(map(ord, c.key)), ord(face[0]), i, j)
        if r == "bone": return (232, 244, 214)
        if r == "gut": return mix((250, 250, 246), (214, 222, 214), N)
        if r == "liver": return mix((226, 206, 196), (170, 62, 54), (.1 + .3 * N))
        if r == "heart": return mix((214, 26, 34), (150, 10, 22), N)
        if r == "egg": return (70, 104, 52) if self.v == "forest" else (120, 128, 48)
        if r == "jelly": return (222, 246, 226, 88)
        if bone in ("head", "jaw", "l_lid", "r_lid", "sac") or bone[:6] == "tongue": return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r == "disc": return mix(dot, limb, .35)
        if r in ("toe", "paw"): return (*mix(limb, dot, .2 + .2 * N), 215)
        if r == "leg":
            top = max(0, nr[1]); a = 128 + 70 * top
            return (*(mix(self.look[2], limb, .2) if self.v == "desert" and self.spot(x + 9, y, z, 4.6, .30, 21) else mix(limb, back[3], .15 + .3 * N)), a)
        z_, v = self.spine(bone, y, z); v = max(0, min(1, v))
        if v < .30 or nr[1] < -.5: return (*mix(belly, (255, 255, 255), .2 * N), 62)                                  # a window
        if v < .57: return (*mix(limb, belly, .4 + .3 * N), 118)
        if v < .68: return (*self.shade(3.4, c, face, i, j), 190)
        return self.green(x, y, z, interp([(.6, 3.2), (.85, 4.0), (1, 4.6)], v), c, face, i, j, 4.6)
