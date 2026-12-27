"""InGen Genes, new dinosaur no. 64 - Nasutoceratops titusi. Few sharp blocks. Head after the skull (nasuto_head.py).
Body measured on the skeletal drawing of the describers with its 1 m bar (Sampson et al. 2013, fig. 1c, by L. Panzarin; the same outline is phylopic.org ef275bb4, CC BY 3.0), only to take measurements; 1 model pixel = 5 cm.
Identity: the horns of a bull, forward and turned up, over a short swollen nose; round plain frill; a high arched back.
Against the Kosmoceratops: horns forward, not sideways, no fringe; Einiosaurus and Centrosaurus: horns over the eyes, none on the nose, no spikes; Triceratops: half as long, blunt nose without a horn.
Fact: 4.5 m, 1.5 t; Kaiparowits Formation, southern Utah, 76 million years ago, wet lowland with swamps and ponds; skull, one foreleg, some vertebrae and three pieces of skin with round scales up to 11 mm; hind legs and tail
unknown, after its relatives. The describers read the horns as signals and as weapons against rivals.
Guess: that it thrashed bushes and carried the plants on its horns as moose, red deer and bulls do, wrestling with locked horns, and the colours (banteng with the bill of a hornbill, longhorn cattle with a collared lizard, smew)."""
from kit67 import *
from skin import *
import nasuto_head as KH
import kosmo
SP, HIP, SCALE, QUAD, LIKE = "nasutoceratops", 24.4, .8, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; DIPS = ("thrash",); PITCH = 34
FY = [18.6]
LENS, LIFT = 45, .86
SHOW = ("walk", "thrash", "lock"); LABEL = dict(thrash="enfeita os chifres num arbusto", lock="trava os chifres e empurra", attack="chifrada para cima", display="mostra os chifres")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="desert",
    parts=dict(skull=8, jaw=3, tooth=5, spine=4, ribcage=3, pelvis=2, tail=2, forelimb=4, hindlimb=3, egg=1),
    java=["size(4.5, 1.6, 1.6, 0.70, 0.5)", "body(1500, 7.4, 12)", "armor(3)", "egg(EggSize.MEDIUM, 9500, 0x4A3024, 0xE0A03C)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "warns()", "locks(1.98)", "adorns(1.9)"],
    pt=("Nasutoceratops", "Cretáceo Sup. · Herbívoro", "Chifres de touro. Enfeita-os com plantas para impressionar rivais. Ofereça flores, ou use a tesoura.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Nasutoceratops", "Late Cretaceous · Herbivore", "Horns of a bull. Decks them with plants to impress rivals. Offer flowers, or use shears.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.08, .54, .68, .15, .013, 1.2, 2.4, 20, WALK), run=(.41, .72, .43, .22, .033, 2.0, 1.5, 28, TROT), t=1.1, w=6, fight="horns")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-36.5, 11.4, .6, .6, .6), t4=(-29, 12.8, 1.3, 1.2, 1.2), t3=(-21.5, 15.2, 2.3, 2.2, 2.0), t2=(-14.5, 18.6, 3.6, 3.8, 3.3), t1=(-7.5, 21.8, 6.0, 8.0, 6.0),
          h1=(0, 23.0, 7.7, 12.4, 8.3), b1=(8.4, 23.4, 8.3, 13.4, 9.6), b2=(16, 22.8, 7.0, 12.4, 9.0), b3=(22.5, 20.8, 4.9, 8.4, 6.9))
NK = dict(n0=(20, 21.2, 5.6, 8.2, 6.6), n1=(27, 19.8, 4.9, 6.0, 5.4), n2=(33, 18.9, 4.2, 4.8, 4.2))
PIV = dict(body=(0, 24.4), tail_1=(-7.5, 22.2), tail_2=(-14.5, 18.8), tail_3=(-21.5, 15.4), tail_4=(-29, 12.9), neck_1=(21.5, 20.8), head=(31.8, 18.8))


def build(hip=HIP):
    m = D.Model(SP, 2.3, shadow=.95); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.72 if side else .95, wb=.70 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1)])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(1, 1)), *seg("neck_1", "neck2", "n1", "n2", "neck", o=(2, 0))])
    A, B = PIV["neck_1"], PIV["head"]; KH.add(m, "neck_1", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n == 1, o=(0, 2 if n < 3 else 1)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.8, FY[0], 19.6), (30, 0, 0), [box(f"{p}_sh", (5, 12, 9), (0, 1.0, 0), (0, 0, 0), "leg"), box(f"{p}_up", (5, 7, 6), (k * .1, -6.2, .3), (0, 0, 0), "leg", -.08)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.2, 0), (-42, 0, 0), [box(f"{p}_elbow", (4, 5, 5), (k * .1, -1.0, -.4), (0, 0, 0), "leg"), box(f"{p}_fore", (4, 7, 4), (0, -5.0, .2), (0, 0, 0), "leg", -.05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, .2), (12, 0, 0), [box(f"{p}_palm", (5, 4, 5), (0, -1.9, .4), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (1 if i == 2 else 2, 2, 2), (k * x, -2.8, z), (0, k * y, 0), "hoof", .08) for i, (x, z, y) in enumerate(((-1.7, 3.1, 0), (.4, 3.5, 0), (2.2, 2.9, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.0, hip, -.6), (-20, 0, 0), [box(f"{p}_th", (6, 14, 11), (k * .4, -3.0, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 8, 8), (k * .3, -10.0, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.4, 0), (38, 0, 0), [box(f"{p}_calf", (5, 7, 6), (k * .1, -1.9, -.4), (0, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 6, 4), (0, -6.6, 0), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.4, 0), (-18, 0, 0), [box(f"{p}_sole", (5, 4, 7), (0, -1.9, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.9, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-2.0, 4.0), (0, 4.4), (2.0, 4.0)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """horns like those of a bull: hooks upwards, locks heads as the Kosmoceratops does, rakes through a bush and carries it off"""
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)

    class Nasuto(type(kosmo.maker(sp))):
        def attack(self):
            """chin to the chest, both points forward, steps in and throws the head up"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95
            k = [(0, f()), (.18, add(f(-.07, 5, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(18, 26), tl(-5, 6))), (.34, add(f(-.04, 0, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(6, 14), tl(5))),
                 (.46, add(f(.0, -7, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-22, -22, 0, 5, 12), jaw(10), tl(9, -6))), (.68, add(f(-.02, -1), n(-6, 0, 0, -7, -8), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34 * T

        def clear(self, a):
            if a is not self.A.get("thrash"): super().clear(a)              # the horns go into the bush, down to the ground

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]

            def step(t, a, b=.12, h=.08, r=18):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # "thrash": kneels a little, horns into the plants, three rakes from side to side with the head rolling, tears upwards, holds the load high and shakes it straight; DinoAdornGoal.java keeps the same times (ticks: rakes 22, 36, 50; tears 55)
            g = keyed([(0, n()), (.12, n(12, 24)), (.20, n(15, 30, 14, 16, 16)), (.275, n(16, 34, 0, 0, -4)), (.36, n(15, 30, -16, -18, -18)), (.45, n(16, 34, 0, 0, 4)), (.53, n(15, 30, 16, 18, 18)), (.625, n(17, 36, 0, 0, 0)),
                       (.72, n(-22, -20, 0, 0, 8)), (.78, n(-20, -16, 6, 6, -12)), (.83, n(-20, -16, -6, -6, 12)), (.88, n(-18, -14, 3, 3, -5)), (.94, n(-12, -10)), (1, n())])
            low = keyed([(0, f()), (.14, f(-.03, 4, fl=(.10, 0, 0), fr=(-.04, 0, 0))), (.62, f(-.03, 4, fl=(.10, 0, 0), fr=(-.04, 0, 0))), (.72, f(.0, -4, fl=(.10, 0, 0), fr=(-.04, 0, 0))), (.88, f(0, -2)), (1, f())])
            self.put("thrash", 4.0, lambda t: add(low(t), {"body": [0, 3 * S(3 * t) * (1 if .12 < t < .62 else 0), 0]}, g(t), jaw(4 * up(S(5 * t))), tl(4, 14, 3 * t)), 120)
            # showing off: turns the head so that both horns are seen from the side, swings them slowly, tosses them, stamps
            self.put("display", 3.2, lambda t: add(f(-.02, 0, fr=step(t, .10), fl=step(t, .60)), {"body": [0, 3 * S(t), 1.5 * S(t)]}, n(-2, 6 + 3 * S(2 * t), 14 * S(t), 18 * S(t + .04), 9 * S(2 * t)), n(0, -14 * up(S(2 * t + .72)) ** 6), jaw(6 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)
    return Nasuto(sp)


class Coat(Skin):
    """forest: a banteng, the wild ox of the wet woods (the bull almost black, the cow chestnut, both with white stockings, white rump and pale muzzle), frill like the bill of a great hornbill;
    desert: longhorn cattle (cream, torn rust red patches and flecks), frill of a collared lizard; tundra: a smew (white with thin black cracks, black back and mask; the female grey with a chestnut cap and white cheeks)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(28, 23, 23), (50, 37, 33), (68, 50, 42), (86, 64, 53), (108, 82, 67), (144, 114, 92), (170, 142, 118)],
            ("forest", 0): [(66, 34, 22), (106, 56, 34), (134, 74, 44), (158, 93, 57), (180, 114, 74), (206, 150, 108), (220, 174, 136)],
            ("desert", 1): [(74, 44, 34), (176, 152, 124), (202, 182, 152), (220, 203, 174), (232, 218, 192), (242, 231, 210), (247, 240, 224)],
            ("desert", 0): [(84, 62, 52), (168, 150, 128), (190, 173, 150), (207, 191, 168), (219, 205, 184), (229, 218, 200), (236, 228, 213)],
            ("arctic", 1): [(24, 25, 29), (176, 181, 187), (202, 206, 210), (220, 223, 226), (232, 234, 236), (242, 243, 243), (248, 248, 247)],
            ("arctic", 0): [(52, 52, 57), (92, 95, 101), (112, 115, 121), (131, 134, 139), (152, 154, 158), (190, 191, 192), (214, 214, 212)]}
    HEADC = {("forest", 1): ((0, 0, 0), (196, 118, 44)), ("forest", 0): ((0, 0, 0), (150, 96, 50)), ("desert", 1): ((0, 0, 0), (190, 124, 48)), ("desert", 0): ((0, 0, 0), (160, 112, 62)),
             ("arctic", 1): ((0, 0, 0), (178, 58, 44)), ("arctic", 0): ((0, 0, 0), (140, 78, 56))}
    # frill: ground, second colour, dark
    FR = {("forest", 1): ((204, 84, 36), (240, 184, 62), (34, 27, 27)), ("forest", 0): ((170, 102, 62), (206, 168, 104), (74, 48, 38)), ("desert", 1): ((58, 150, 142), (236, 188, 92), (36, 32, 34)), ("desert", 0): ((134, 158, 144), (212, 182, 128), (88, 74, 66)),
          ("arctic", 1): ((236, 238, 240), (236, 238, 240), (24, 25, 29)), ("arctic", 0): ((150, 90, 62), (206, 206, 204), (88, 60, 50))}
    HORN = {"forest": ((224, 208, 170), (58, 46, 40)), "forestf": ((198, 182, 150), (86, 70, 58)), "desert": ((236, 220, 188), (74, 54, 44)), "desertf": ((214, 200, 172), (104, 86, 72)), "arctic": ((198, 200, 200), (40, 42, 48)), "arcticf": ((182, 184, 184), (74, 76, 82))}
    LOW = dict(forest=.0, desert=.0, arctic=.0)
    WHITE = {("forest", 1): (240, 226, 198), ("forest", 0): (228, 210, 184)}
    RUST = {1: (150, 66, 38), 0: (168, 106, 74)}

    def patch(self, x, y, z):
        """torn patches of a longhorn, not the same on both sides; flecks at their edge"""
        k = vnoise(x + 40, y, z, 9.5, 5) * .72 + vnoise(x, y, z, 3.4, 9) * .28; c = self.RUST[int(self.male)]
        if k > .545: return c if k > .57 or rnd(math.floor(x * 1.3), math.floor(y * 1.3), math.floor(z * 1.3)) > .4 else None
        return mix(c, self.ramp[3], .25) if k > .47 and rnd(math.floor(x), math.floor(y), math.floor(z)) > .86 else None

    def crack(self, x, y, z):
        return abs(vnoise(x, y * .8, z, 7.5, 13) - .5) < .022

    def pattern(self, s, v, x, y, z, bone):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5
        if self.v == "forest":
            d = math.hypot((s + 8) / 5.6, (v - .52) / .36) + .5 * n                                        # the white rump
            return self.WHITE[(self.v, int(m))] if bone in ("torso", "tail") and d < 1 else self.ramp[1] if bone in ("torso", "neck") and v > .94 else None
        if self.v == "desert": return self.patch(x, y, z)
        if bone == "neck" and not m: return (128, 74, 52) if v > .52 + .1 * n else self.ramp[5] if v > .16 else None
        if v > .84 + .06 * n and bone in ("torso", "tail"): return self.ramp[0] if m else self.ramp[1]             # black back
        if m and bone == "torso" and v > .30:                                                                 # two thin lines down the shoulder, as on the drake
            for c in (20.0, 14.6):
                if abs(s - c - 9 * (v - .55) ** 2 * 3 + n) < .55: return self.ramp[0]
        return (self.ramp[0] if m else self.ramp[1]) if self.crack(x, y, z) and .15 < v else None

    def face(self, v, z, x, y):
        m = self.male; n = vnoise(x, y, z, 5, 2) - .5
        if self.v == "forest": return self.WHITE[(self.v, int(m))] if z > 20.5 + 3 * n + 2 * (v - .5) else self.ramp[0] if z > 17.6 + 3 * n + 2 * (v - .5) and m else None
        if self.v == "desert": return None if abs(x) < 2.2 + n or z > 21 else mix(self.RUST[int(m)], self.ramp[0], .25) if math.hypot(z - 6.4, y - 3) < 4.2 else self.patch(x * 1.4 + 9, y * 1.4, z * 1.4)
        d = math.hypot((z - 9.0) / 6.0, (y - 2.6) / 4.2)
        if m: return self.ramp[0] if d + .3 * n < 1 or self.crack(x * 1.6, y * 1.6, z * 1.6) else None
        return (128, 74, 52) if y > -2.6 + 2 * n else self.ramp[5]

    def jaw(self, z, x, y):
        if self.v == "forest": return self.WHITE[(self.v, int(self.male))] if z > 17 else None
        return self.patch(x * 1.4 + 9, y * 1.4, z * 1.4) if self.v == "desert" else self.ramp[5]

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "frill"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.pattern(z, v, x, y, z, r)
            if p: return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03)
            t = interp(self.TONE, v - self.LOW[self.v]); row = math.floor(v * 6); cs = z + (row % 2) * 3.5; ci = math.floor(cs / 7); a, b = cs % 7 - 2 - 2 * rnd(ci, row, 3), (v * 6 - row) * 5 - 2.4
            if .3 < v < .95 and rnd(ci, row, 8) > .3 and abs(a) < 1.4 and abs(b) < 1.4: t += .8 if b < -.3 else -.8                                    # large scales in rows, round scales are known from its foreleg
            return T(t)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(1, (y - 2) / 36)); p = self.pattern(z, v, x, y, z, "leg") if out and y > 14 else None
            if p: return mul(p, .97)
            g = math.floor(y / 5.5); h2 = z + (g % 2) * 3; w = math.floor(h2 / 6); sc = .8 if out and y > 13 and rnd(w, g, 5) > .35 and abs(h2 % 6 - 3) < 1.5 and abs(y % 5.5 - 2.7) < 1.4 else 0      # large scales
            if self.v == "forest" and y < 11.5 + 2 * vnoise(x, y, z, 3, 2): return mul(self.WHITE[(self.v, int(m))], .97 if (i + j) % 3 else .90)       # white stockings
            if self.v == "desert" and self.patch(x, y, z): return self.patch(x, y, z)
            return T(interp(self.TONE, max(v, .5)) + (0 if out else .8) + (sc if y % 5.5 > 2.4 else -sc), .5)
        if r == "foot": return mul(self.WHITE[(self.v, int(m))], .88 if j else .82) if self.v == "forest" else T(2.6 if j else 2.2, .4)
        if r == "hoof": return mul((92, 78, 66) if self.v != "arctic" else (62, 64, 70), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
