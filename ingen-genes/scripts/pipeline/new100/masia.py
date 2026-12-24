"""InGen Genes, new dinosaur no. 34 - Masiakasaurus knopfleri. Few sharp blocks; outline measured on the skeletal by S. Hartman (skeletaldrawing.com, 2012, revised 2024),
used only to take measurements. 1 model pixel = 1.53 cm = 20 px of the drawing.
Identity: a small light runner with a stiff, almost level neck, very short arms with four fingers, a long low tail, and a mouth like no other: the front teeth of both jaws point forward.
Against the Coelophysis: shorter, higher head, forward teeth, deeper chest, longer shins; against the Compsognathus: twice as long, thicker neck; against the Velociraptor: no feathers, no sickle claw.
Fact: about 2 m (2.2 m on this drawing) and 20 kg; Maevarano Formation, Madagascar, 70 to 66 million years ago, semi-arid with a long dry season; front teeth to seize, back teeth to cut
(Carrano et al. 2002, 2011); slow growth, adult after eight to ten years (Lee and O'Connor 2013). Food is not known: insects, small animals, fish and fruit were proposed.
Guess: colours (after three animals of Madagascar: panther chameleon, ring-tailed lemur, Verreaux's sifaka), the ridge on the nape, picking prey out of the ground and out of cracks, picking berries."""
from kit67 import *
from skin import *
import raptor as R67, masia_head as MH
from fold import fold
SP, HIP, SCALE = "masiakasaurus", 30.7, .245
SHUT = (0, 0, 0); SHUTX = .38; PITCH = 16
SHOW = ("walk", "run", "pluck", "attack", "idle", "call"); LABEL = dict(run="corre", pluck="fisga bicho na toca", attack="espeta e puxa", idle="escuta o chão", call="chama")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 0, 2), ("minecraft:leather", 0, 1)],
    parts=dict(skull=2, jaw=6, tooth=7, claw=2, spine=5, ribcage=3, pelvis=3, hindlimb=7, forelimb=3, tail=5, egg=1),
    java=["size(2.2, 0.85, 0.5, 0.88, 0.35)", "body(20, 10.8, 4)", "egg(EggSize.SMALL, 7000, 0x3A6E58, 0xE4DCC0)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 60, 60, Defense.FLEE)", "strike(4, 14)", "famousFor(SourceType.TOOTH)", "plucks()"],
    pt=("Masiakasaurus", "Cretáceo Sup. · Carnívoro", "Os dentes da frente apontam para fora: com eles fisga insetos, traças na pedra e frutinhas.\n\nDNA: Deserto. O dente fóssil é 3x mais provável de ser dele."),
    en=("Masiakasaurus", "Late Cretaceous · Carnivore", "Its front teeth point forward: they hook insects, silverfish in stone and berries.\n\nDNA: Desert. Fossil teeth are 3x more likely to be his."))
CYCLE = dict(walk=(.60, .82, .62, .18, .03, .022, 0, 2.5, 32), run=(.32, 1.15, .28, .34, .09, .045, 6, 1.5, 48), stalk=(.95, .85, .70, .20, .18, .006, 5, 1.5, 24),
             t=.85, tail=(1, .6, .4, .3), wave=4.5, strike="snap")
# z, y, up, down, half width; 20 px of the drawing = 1 px
ST = dict(t6=(-84, 26.0, .5, .5, .5), t5=(-72, 28.4, .8, .8, .7), t4=(-58, 30.2, 1.1, 1.1, .9), t3=(-42, 30.7, 1.5, 1.6, 1.2), t2=(-25, 30.5, 2.4, 2.6, 1.7), t15=(-14, 30.9, 3.4, 4.1, 2.4), t1=(-6, 30.2, 5.0, 6.2, 3.1),
          h1=(3, 30.0, 6.1, 9.0, 3.5), b1=(12, 29.5, 7.0, 9.6, 3.9), b2=(21, 29.6, 6.9, 8.2, 3.6), b3=(28.4, 30.6, 5.4, 6.8, 2.7))
NK = dict(n0=(27, 31.6, 4.4, 4.8, 2.6), n1=(33.6, 33.4, 2.8, 3.0, 2.1), n2=(40, 35.9, 2.8, 2.7, 1.9), n3=(46.6, 37.9, 2.8, 2.7, 1.8))
PIV = dict(body=(0, 30.7), tail_1=(-6, 30.4), tail_2=(-14, 30.8), tail_3=(-25, 30.5), tail_4=(-42, 30.7), neck_1=(28, 32.0), neck_2=(33.4, 33.4), neck_3=(39.8, 35.9), head=(46.8, 38.0))


def build(hip=HIP):
    m = D.Model(SP, .9, shadow=.45); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 7, 4), (3.1, -1.2, 22.6), (-26, 8, 0), "torso"), *pair("ilium", (1, 4, 9), (2.6, 2.6, 1.6), (0, 0, -8), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)), box("pm_nape2", (1, 1, 6), (0, 4.1, 2.8), (-21, 0, 0), "nape")])
    bone("neck_3", "neck_2", [*seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .6)), box("pm_nape3", (1, 1, 6), (0, 4.0, 3.0), (-17, 0, 0), "nape")])
    MH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t3", "t2", "tail", o=(0, 1), wb=.92))
    bone("tail_4", "tail_3", [*[c for n, a, b in (("tail4", "t4", "t3"), ("tail5", "t5", "t4"), ("tail6", "t6", "t5")) for c in rod(n, a, b)]])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


def arm(m, s, k):
    """short: hardly reaches below the chest; four fingers with small claws"""
    m.add(f"{s}_arm", "body", (k * 3.0, -4.8, 25.0), (34, 0, k * 4), [box(f"{s}_upper", (2, 7, 3), (0, -2.6, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -5.9, 0), (-58, 0, 0), [box(f"{s}_lower", (2, 5, 2), (0, -2.0, 0), (0, 0, 0), "arm", -.1)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.2, 0), (18, 0, 0), [
        box(f"{s}_palm", (1, 2, 3), (0, -.7, 0), (0, 0, 0), "arm", .1),
        *[c for i, (z, a, L) in enumerate(((1.35, -20, 1), (.45, -6, 2), (-.45, 5, 2), (-1.35, 18, 1))) for c in (
            box(f"{s}_f{i}", (1, L + 1, 1), (0, -1.4 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.12 - .01 * i),
            box(f"{s}_c{i}", (1, 1, 1), (0, -2.1 - L * math.cos(math.radians(a)), z + .15 - (L + .6) * math.sin(math.radians(a))), (a + 12, 0, 0), "claw", -.2))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.7, hip, 0), (-34, 0, 0), [
        box(f"{s}_th1", (4, 10, 9), (k * .5, -2.8, -.3), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 8, 6), (k * .4, -9.0, .1), (-3, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -12.5, 0), (66, 0, 0), [box(f"{s}_calf", (3, 8, 4), (k * .2, -2.8, -.7), (4, 0, 0), "thigh", -.1), box(f"{s}_shank", (2, 9, 2), (0, -9.6, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14.0, 0), (-48, 0, 0), [box(f"{s}_meta", (2, 10, 2), (0, -3.8, 0), (0, 0, 0), "foot", -.06), box(f"{s}_hallux", (1, 1, 2), (-k * .9, -6.0, -1.3), (-18, 0, 0), "claw", -.1)])
    t = [box(f"{s}_pad", (3, 1, 3), (0, -.5, .1), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * .9, 20, 4), ("4", k * .9, -20, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5, 0), (0, ya, 0), "foot", {"3": .04, "2": .02, "4": 0}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .6) + (0, -.6, 0), (6, ya, 0), "claw", -.14)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -8.0, 0), (16, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """careful and exact: listens, takes aim, one short stab of the head, a twist and a pull"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Masia(GL.Light):
        def attack(self):
            """opens wide, stabs with the front teeth, pulls back with a twist; lands on tick 4"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; T = .64
            f = keyed([(0, s(0)), (.15, add(s(-.05, (-.06, .05)), n(-30, 34), body(-6), jaw(38), arms(10, 8, 12), tail(4))), (.31, add(s(-.12, (.24, -.15)), n(34, -44), body(12), jaw(5), arms(26, 8, 22, 10), tail(-6))),
                       (.44, add(s(-.12, (.18, -.12)), n(24, -26, 6, 10, 26), body(9, 3), jaw(3), arms(22, 6, 20), tail(-4))), (.62, add(s(-.06, (-.04, .03)), n(-24, 24, -4, -8, -18), body(-6), jaw(4), arms(10), tail(5))), (1, s(0))])
            self.put("attack", T, lambda t: add(f(t), tail(0, 4, t)), 26, False); self.hit = .31 * T; self.pluck()

        def pluck(self):
            """listens with a tilted head low over the ground, pushes the front teeth in, works them left and right, pulls, throws the catch up and snaps it"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; base = s(-.18, (.18, -.12)); low = self.reach(base, 42, gap=-3, jaws=22); dn = add(base, low, tail(-.4 * low["body"][0]))
            hear = add(s(-.14, (.14, -.09)), body(low["body"][0] * .7), n(20, 8, 6, 8, 34), tail(-6)); shut = add(dn, jaw(-19))
            up = add(s(-.04, (-.02, .02)), body(-8), n(-24, -2), tail(6))
            f = keyed([(0, s(0)), (.10, hear), (.24, hear), (.31, dn), (.36, shut), (.41, add(shut, n(0, 0, 5, 8, 16))), (.46, add(shut, n(0, 0, -5, -8, -16))), (.51, add(shut, n(0, 0, 4, 7, 14))), (.56, add(shut, n(2, -4), s(-.02))),
                       (.63, add(s(-.10, (-.06, .05)), body(2), n(-6, 10), jaw(3), arms(14, 8, 12), tail(4))), (.71, add(up, jaw(4))), (.76, add(up, n(-6, -6), jaw(34))), (.81, add(up, n(6, 10), jaw(2))), (.86, add(up, jaw(12))), (.90, add(up, jaw(1))), (1, s(0))])
            self.put("pluck", 2.2, lambda t: add(f(t), tail(0, 5, 2 * t)), 66, False)

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: looks round in jerks, lowers the head and turns one ear to the ground, scrapes the front teeth clean with a hand-high foot
            look = keyed([(0, n()), (.05, n(-5, 5, 14, 22)), (.14, n(-5, 5, 14, 22)), (.16, n(-5, 5, -14, -26, 8)), (.25, n(-5, 5, -14, -26, 8)), (.29, n()), (.36, n(30, 6, 5, 6, 30)), (.44, n(30, 6, 5, 6, 32)), (.47, n(30, 6, -5, -6, -30)), (.55, n(30, 6, -5, -6, -30)), (.60, n(-4, 2)),
                          (.66, n(8, 8, 18, 24, 24)), (.82, n(8, 8, 18, 24, 24)), (.87, n()), (1, n())])

            def idle(t):
                k = min(1, 2.2 * wave(t, .63, .85)); q = S(44 * t) * (1 if .69 < t < .79 else 0)
                legs = add(self.kick(.36 * k + .02 * q, .62 * k, -20 * k + 14 * q * k, -20 * k, -.02 * k), body(-6 * k, 0, -5 * k)) if k > 0 else s(-.02 + .012 * S(2 * t) - .06 * wave(t, .30, .60))
                return add(legs, body(8 * wave(t, .30, .60)), breathe(4 * t), look(t), tail(3 * k - 5 * wave(t, .30, .60), w, 2 * t), arms(3 * S(2 * t), 0, 4 * S(2 * t)), jaw(10 * k))
            self.put("idle", 9.5, idle, 190)
            # call: short clicks, the teeth of both jaws tapped together, head low and stretched forward
            f = keyed([(0, s(0)), (.16, add(s(-.06), n(10, -8), body(4))), (.28, add(s(-.02, (.06, -.05)), n(8, -16), body(-3), jaw(16), tail(5))), (.80, add(s(-.02, (.06, -.05)), n(6, -14), body(-3), jaw(16), tail(5))), (1, s(0))])
            self.put("call", 1.5, lambda t: add(f(t), jaw(14 * max(0, S(8 * t)) * wave(t, .24, .84)), n(-4 * S(8 * t) * wave(t, .24, .84)), tail(0, 5, 2 * t)), 48, False)
            # threat: shows the forward teeth, low in front, the head weaves
            self.put("display", 1.8, lambda t: add(s(-.12 + .02 * S(2 * t), (.12, -.10)), body(8, 4 * S(t)), n(-14 + 5 * S(2 * t), 4, 7 * S(t), 12 * S(t)), jaw(34 + 5 * S(3 * t)), arms(18, 18, 6), tail(5, 14, 2 * t)), 40)
    return Masia(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .82; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": .02, "desert": .04, "arctic": 0}
    # three animals of Madagascar. forest: panther chameleon (male green with rust bars and a pale line on the flank, female peach); desert: ring-tailed lemur; tundra: Verreaux's sifaka
    RAMP = {("forest", 1): [(30, 60, 50), (40, 84, 66), (54, 108, 80), (78, 132, 92), (118, 156, 106), (178, 190, 134), (214, 214, 170)],
            ("forest", 0): [(88, 54, 42), (118, 76, 58), (146, 98, 74), (168, 118, 90), (188, 144, 114), (210, 178, 148), (226, 202, 176)],
            ("desert", 1): [(78, 66, 57), (102, 87, 75), (126, 109, 94), (150, 132, 114), (178, 160, 140), (216, 204, 186), (236, 228, 212)],
            ("desert", 0): [(102, 84, 68), (124, 104, 85), (144, 123, 101), (163, 141, 118), (184, 164, 141), (210, 194, 172), (224, 212, 192)],
            ("arctic", 1): [(170, 170, 172), (200, 200, 200), (218, 217, 215), (229, 228, 225), (237, 236, 233), (243, 242, 240), (248, 248, 246)],
            ("arctic", 0): [(160, 154, 146), (186, 180, 172), (202, 196, 187), (213, 208, 199), (222, 217, 209), (231, 227, 220), (238, 235, 229)]}
    # ridge, eye; leg
    X = {("forest", 1): ((186, 92, 54), (214, 168, 74), (70, 104, 78)), ("forest", 0): ((132, 84, 62), (186, 132, 72), (138, 98, 78)),
         ("desert", 1): ((58, 50, 46), (214, 140, 52), (92, 82, 76)), ("desert", 0): ((96, 80, 68), (188, 132, 68), (120, 104, 92)),
         ("arctic", 1): ((74, 52, 42), (222, 176, 64), (62, 58, 60)), ("arctic", 0): ((122, 98, 82), (190, 156, 84), (92, 86, 86))}
    HEADC = {k: v[:2] for k, v in X.items()}; LEG = {k: v[2] for k, v in X.items()}; EXTRA = {k: (v[0], v[1], v[2]) for k, v in X.items()}
    # cap, pale parts, tip of the snout, shade round the eye
    FACE = {("forest", 1): ((44, 92, 70), (196, 202, 150), (96, 140, 100), (50, 88, 66)), ("forest", 0): ((132, 86, 66), (216, 188, 158), (176, 128, 100), (120, 82, 64)),
            ("desert", 1): ((84, 72, 64), (230, 222, 208), (64, 56, 52), (92, 80, 72)), ("desert", 0): ((116, 98, 82), (218, 206, 188), (98, 84, 74), (118, 102, 88)),
            ("arctic", 1): ((74, 50, 40), (240, 239, 236), (58, 54, 56), (82, 76, 76)), ("arctic", 0): ((124, 98, 80), (230, 226, 218), (98, 92, 92), (122, 114, 110))}
    BAR = {1: (146, 70, 46), 0: (104, 64, 50)}; LINE = {1: (208, 216, 184), 0: (232, 206, 180)}
    RING = {1: ((46, 41, 40), (232, 226, 214)), 0: ((84, 72, 62), (212, 198, 178))}; PATCH = {1: (86, 56, 42), 0: (150, 122, 102)}

    def marks(self, s, v, x, y, z): return 0

    def over(self, bone, s, v, x, y, z):
        """what is painted over the ramp; None = nothing"""
        m = int(self.male); f = .93 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 4, 1) - .5
        if self.v == "forest":
            if .50 < v < .64 and -9 < s < 33: return mul(self.LINE[m], f) if m or math.floor(s) % 5 != 0 else None                    # the pale line, broken in the female
            w = 9 if bone != "tail_4" else 7; q = (s + 5 * n + (1 - v) * 2) % w
            if v > .20 + .12 * n and q < (3.4 if m else 2.6) * min(1, (v - .1) / .4): return mul(mix(self.BAR[m], self.ramp[1], .12 if q > .8 else .45), f)
            return None
        if self.v == "desert":
            if s < -16:
                a, b = self.RING[m]; q = (-s - 16) % 9; return mul(a if q < 5 or s < -78 else b, f * (1.0 if v > .3 else 1.06))              # ringed tail
            if v > .74 + .10 * n and s < 26: return mul(mix(self.ramp[1], (150, 104, 74), .45 if m else .3), f)                             # warm brown back
            return None
        if 21 + 5 * n < s < 31 and v < .42 + .2 * n: return mul(self.PATCH[m], f)                                                 # dark breast between the arms
        if v > .86 and s < -8: return mul(mix(self.ramp[1], self.PATCH[m], .3), f)
        return None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); K_ = (self.v, m)
        if r == "nape": return mul(mix(self.ridge, self.ramp[0], .45 if i % 2 else 0) if face in ("east", "west") else self.ridge, .9 if (i + j) % 2 else 1.06)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .93 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); p = self.over(bone, s, max(0, min(1, v)), x, y, z)
            if p is not None: return p
        out = nr[0] * (1 if x > 0 else -1)
        if r == "thigh" and out > -.5:
            if self.v == "arctic" and "calf" not in c.key and y > 13 + 5 * vnoise(x, y, z, 3, 3) and z > -2 + 3 * vnoise(x, y, z, 3, 4): return mul(self.PATCH[m], f)      # dark thigh of the sifaka
            if self.v == "forest" and (y + z * .5 + 4 * vnoise(x, y, z, 4, 1)) % 7 < (2.4 if m else 1.6): return mul(mix(self.BAR[m], self.ramp[2], .35), f)
        if r == "arm": return mul(self.PATCH[m], f) if self.v == "arctic" else mul(mix(self.ramp[3], self.LEG[K_], .4 if ny > .4 else .75), f * (1 if out > -.4 else .9))
        if r in ("shin", "foot"): return mul(self.LEG[K_], (1.14 if j % 2 else .93) * (.85 if face == "bottom" else 1))
        return super().texel(bone, c, face, i, j, rw, rh)
