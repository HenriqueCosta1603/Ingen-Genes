"""InGen Genes, new dinosaur no. 37 - Centrosaurus apertus. Few sharp blocks. Head after the skull (centro_head.py).
Outline measured on the skeletal by S. Hartman (skeletaldrawing.com, 2015, revised 2026), only to take measurements: 1 model pixel = 5 cm = 22.5 px of the drawing.
Identity: one long nose horn that bends forward, two hooks that hang down over the frill from its upper edge and two claws beside them that point at each other.
Against the Styracosaurus: no spikes, horn bent forward; Kosmoceratops: no brow horns, the body higher at the shoulders and a third heavier; Triceratops: half as long.
Fact: about 5 m, 2 to 2.5 t; 76.5 to 75.5 million years ago, Alberta; low brow horns; the hooks grow late (Frederickson and Tumarkin-Deratzian 2014); bonebeds with animals of all ages,
the one at Hilda with a thousand or more, probably drowned when a storm flooded the coastal plain (Eberth et al. 2010).
Guess: colours (bontebok, leopard tortoise, badger), that the males have the longer, more bent horn, and that a herd felt a storm coming and went uphill."""
from kit67 import *
from skin import *
import centro_head as KH
SP, HIP, SCALE, QUAD, LIKE = "centrosaurus", 29.0, .8, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; PITCH = 32
FY = [22.6]
SHOW = ("walk", "run", "scent", "brace", "attack", "display"); LABEL = dict(scent="sente a chuva chegar", brace="aguenta a tempestade no alto", attack="chifrada para cima", display="mostra a gola")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 5)], guide="forest",
    parts=dict(skull=8, jaw=4, tooth=5, spine=4, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(4.8, 1.8, 1.75, 0.70, 0.5)", "body(2200, 7.4, 12)", "armor(4)", "egg(EggSize.MEDIUM, 10000, 0x5A3026, 0xE8D8BC)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 35, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "warns()", "climbs()"],
    pt=("Centrosaurus", "Cretáceo Sup. · Herbívoro", "Manadas morriam em enchentes. Sente a chuva antes de cair e sobe junto ao lugar mais alto.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Centrosaurus", "Late Cretaceous · Herbivore", "Floods drowned whole herds. It smells rain before it falls and climbs to high ground.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.12, .60, .68, .16, .013, 1.2, 2.4, 20, WALK), run=(.42, .78, .43, .23, .033, 2.0, 1.5, 28, TROT), t=1.15, w=6, fight="horns")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-42.5, 12.5, .6, .6, .6), t4=(-33, 14.0, 1.4, 1.2, 1.3), t3=(-25, 17.2, 2.0, 2.2, 2.0), t2=(-18, 21.4, 4.0, 3.8, 3.5), t1=(-10, 24.8, 7.6, 7.4, 6.6),
          h1=(0, 26, 10.6, 12.6, 9.6), b1=(10, 26, 11.8, 13.4, 11.2), b2=(19, 26, 9.8, 11.8, 10.4), b3=(27, 25.4, 6.2, 7.0, 7.6))
NK = dict(n0=(24.5, 25.8, 6.6, 7.4, 7.0), n1=(32.5, 24.8, 5.1, 5.9, 5.5), n2=(39, 23.8, 3.8, 5.0, 4.1))
PIV = dict(body=(0, 29), tail_1=(-10, 25.4), tail_2=(-18, 21.6), tail_3=(-25, 17.4), tail_4=(-33, 14.1), neck_1=(27, 25.4), head=(37.8, 23.4))


def build(hip=HIP):
    m = D.Model(SP, 2.5, shadow=1.05); S = {**ST, **NK}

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
    m.add(f"{p}_upper", None, (k * 8.0, FY[0], 24.5), (30, 0, 0), [box(f"{p}_sh", (6, 14, 10), (0, 1.0, 0), (0, 0, 0), "leg"), box(f"{p}_up", (6, 8, 7), (k * .1, -7.2, .3), (0, 0, 0), "leg", -.08)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.6, 0), (-42, 0, 0), [box(f"{p}_elbow", (5, 6, 6), (k * .1, -1.2, -.4), (0, 0, 0), "leg"), box(f"{p}_fore", (5, 7, 5), (0, -5.8, .2), (0, 0, 0), "leg", -.15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -8.6, .2), (12, 0, 0), [box(f"{p}_palm", (6, 4, 6), (0, -2.0, .5), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3.0, z), (0, k * y, 0), "hoof", .08) for i, (x, z, y) in enumerate(((-2.2, 3.6, 0), (.1, 4.0, 0), (2.4, 3.4, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.0, hip, 0), (-20, 0, 0), [box(f"{p}_th", (7, 16, 13), (k * .4, -3.4, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (6, 9, 9), (k * .3, -11.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -14.0, 0), (38, 0, 0), [box(f"{p}_calf", (5, 8, 7), (k * .1, -2.2, -.4), (0, 0, 0), "leg", .05), box(f"{p}_shank", (5, 7, 5), (0, -7.6, 0), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-18, 0, 0), [box(f"{p}_sole", (7, 4, 8), (0, -2.0, .6), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3.0, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-2.4, 4.4), (0, 4.8), (2.4, 4.4)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a heavy herd animal: hooks upwards with the nose horn, smells the wind, stands out a storm with its head low"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)

    class Centro(H.Maker):
        def attack(self):
            """drops the head, steps in and tears the bent horn upwards"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95
            k = [(0, f()), (.18, add(f(-.07, 5, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(20, 24), tl(-5, 6))), (.34, add(f(-.04, 0, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(6, 8), tl(5))),
                 (.46, add(f(.0, -7, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-20, -20, 0, 5, 12), jaw(10), tl(9, -6))), (.68, add(f(-.02, -1), n(-6, 0, 0, -7, -8), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34 * T

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]

            def step(t, a, b=.14, h=.08, r=18):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # smells the rain: neck stretched forward and up, nose into the wind, sniffs in short bursts, turns slowly from side to side, one forefoot lifted at the end
            g = keyed([(0, n(-16, -14, -6, -8)), (.30, n(-20, -18, -14, -14)), (.46, n(-18, -20, -4, -2, 4)), (.70, n(-20, -18, 14, 14)), (.86, n(-17, -16, 8, 6, -4)), (1, n(-16, -14, -6, -8))])
            self.put("scent", 4.0, lambda t: add(f(.01, -3, fr=step(t, .52)), g(t), n(0, 2.2 * up(S(16 * t)) * up(S(2 * t + .1))), jaw(3 + 3 * up(S(8 * t))), tl(6, 8, t)), 96)
            # stands out the storm: legs apart, head low behind the frill, shifts its weight, shakes the water off once
            sh = lambda t: math.sin(math.pi * (t - .62) / .18) if .62 < t < .80 else 0.0
            self.put("brace", 5.0, lambda t: add(f(-.05 + .01 * S(2 * t), 3, fl=(.05, 0, 0), bl=(-.05, 0, 0)), {"body": [0, 0, 1.4 * S(t) + 5 * sh(t) * S(30 * t)]}, n(15 + 2 * S(2 * t), 14 + 2 * S(2 * t + .2), 4 * S(t), 5 * S(t), -15 * sh(t) * S(30 * t + .1)), tl(-8, 5 + 14 * sh(t), 3 * t)), 150)
            # showing off: chin down, the frill upright, nods and swings it slowly, stamps
            self.put("display", 3.2, lambda t: add(f(-.05, 4, fr=step(t, .10), fl=step(t, .60)), {"body": [0, 3 * S(t), 1.5 * S(t)]}, n(8, 16 + 5 * S(3 * t), 9 * S(t), 12 * S(t + .04), 10 * S(2 * t)), jaw(5 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)
            q = keyed([(0, n()), (.07, n(4, 2, 14, 14)), (.20, n(4, 2, 16, 16, 4)), (.30, n(-4, -4, -13, -12)), (.42, n(-4, -4, -15, -14, -4)), (.50, n(8, 14)), (.62, n(8, 14, 0, 6)), (.70, n(2, 2)), (.80, n(-6, -8)), (.90, n(-6, -8)), (1, n())])
            self.put("idle", 9.0, lambda t: add(f(-.012 - .006 * S(2 * t), fr=step(t, .50, .05, .05) if .5 < t < .64 else (0, 0, 0)), {"body": [.4 * S(3 * t), 0, .5 * S(t)]}, q(t), jaw(5 * up(S(24 * t)) if t < .45 else 0), tl(0, w * 1.4, 3 * t)), 108)
    return Centro(sp)


class Coat(Skin):
    """forest: a bontebok (purple chestnut, white blaze, belly and stockings); desert: a leopard tortoise (straw, broken black rosettes); tundra: a badger (grizzled grey, black below, white face with two black stripes)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(40, 22, 24), (66, 34, 32), (94, 48, 40), (120, 64, 50), (150, 92, 72), (214, 190, 164), (240, 226, 206)],
            ("forest", 0): [(66, 48, 40), (92, 68, 55), (116, 87, 70), (138, 107, 87), (160, 130, 108), (204, 184, 160), (226, 212, 192)],
            ("desert", 1): [(74, 56, 38), (128, 100, 62), (168, 136, 84), (194, 162, 104), (212, 184, 128), (232, 212, 164), (244, 230, 194)],
            ("desert", 0): [(92, 80, 62), (128, 112, 86), (154, 136, 105), (174, 156, 122), (192, 175, 142), (214, 200, 170), (230, 219, 194)],
            ("arctic", 1): [(30, 30, 33), (92, 93, 96), (122, 123, 125), (146, 147, 148), (120, 121, 123), (48, 47, 50), (36, 35, 38)],
            ("arctic", 0): [(62, 58, 56), (112, 108, 104), (136, 131, 126), (156, 151, 145), (138, 133, 128), (92, 87, 83), (78, 74, 71)]}
    HEADC = {("forest", 1): ((0, 0, 0), (214, 150, 58)), ("forest", 0): ((0, 0, 0), (170, 124, 70)), ("desert", 1): ((0, 0, 0), (176, 98, 48)), ("desert", 0): ((0, 0, 0), (150, 104, 66)),
             ("arctic", 1): ((0, 0, 0), (190, 128, 62)), ("arctic", 0): ((0, 0, 0), (156, 116, 78))}
    # frill: ground, second colour, dark
    FR = {("forest", 1): ((168, 62, 44), (242, 214, 160), (44, 30, 40)), ("forest", 0): ((146, 98, 76), (206, 182, 148), (82, 62, 56)), ("desert", 1): ((58, 122, 150), (236, 206, 128), (46, 42, 44)), ("desert", 0): ((138, 138, 122), (206, 186, 142), (92, 82, 68)),
          ("arctic", 1): ((226, 226, 222), (196, 108, 56), (32, 32, 36)), ("arctic", 0): ((186, 182, 176), (158, 122, 96), (84, 79, 76))}
    HORN = {"forest": ((224, 208, 176), (70, 48, 44)), "forestf": ((202, 186, 158), (96, 76, 64)), "desert": ((214, 194, 150), (70, 54, 40)), "desertf": ((200, 184, 150), (100, 84, 66)), "arctic": ((206, 200, 188), (44, 43, 46)), "arcticf": ((192, 187, 178), (88, 84, 80))}
    PAT = {("forest", 1): (240, 228, 208), ("forest", 0): (218, 204, 182), ("desert", 1): (50, 38, 30), ("desert", 0): (112, 94, 72), ("arctic", 1): (232, 231, 226), ("arctic", 0): (204, 200, 193)}

    def pattern(self, s, v, x, y, z, bone):
        P, m = self.PAT[(self.v, int(self.male))], self.male; n = vnoise(x, y, z, 6, 1) - .5
        if self.v == "forest":                                                                    # white rump round the root of the tail, a darker flank above the pale belly
            if bone == "torso" and s < -8.5 + 5 * (v - .5) + 3 * n and v > .3 or bone == "tail" and s > -17 + 3 * n and v > .25: return P
            return self.ramp[1] if .27 < v < .44 + .08 * n and s > -8 and bone in ("torso", "neck") else None
        if self.v == "desert":                                                                    # each big scale is a straw field with a broken black ring
            if v < .22: return None
            if bone == "leg": return P if vnoise(x, y, z, 2.6, 6) > .66 else None
            q = v * 4.4 + (max(0, 9 - abs(x)) / 4.6 if v > .72 else 0); row = math.floor(q); cs = s + (row % 2) * 3.6; ci = math.floor(cs / 7.2); a, b = cs / 7.2 - ci - .5, q - row - .5; d = math.hypot(a, b * .9)
            if d < .13: return P
            return P if .32 < d < .47 and vnoise(x, y, z, 2.4, 8) > (.40 if m else .50) else None
        if bone == "torso" and v > .86 + .06 * n: return self.ramp[1]
        return P if bone == "tail" and s < -34 else None

    def face(self, v, z, x, y):
        P, m = self.PAT[(self.v, int(self.male))], self.male
        if self.v == "forest": return P if z > 11 and v > .62 or z > 19 and v > .34 else None         # white blaze down the snout
        if self.v == "desert": return P if v > .2 and vnoise(x, y, z, 3.0, 6) > .62 else None
        return self.ramp[0] if .40 < v < .84 and z < 21 else P                                       # black stripe through the eye on a white face

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "frill"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.pattern(z, v, x, y, z, r)
            if p: return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03)
            t = interp(self.TONE, v - self.LOW[self.v]); row = math.floor(v * 6); cs = z + (row % 2) * 3.5; ci = math.floor(cs / 7); a, b = cs % 7 - 2 - 2 * rnd(ci, row, 3), (v * 6 - row) * 5 - 2.4
            if .3 < v < .95 and rnd(ci, row, 8) > .3 and abs(a) < 1.4 and abs(b) < 1.4: t += .8 if b < -.3 else -.8                                    # large scales in rows, as on the skin of Chasmosaurus
            return T(t)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(1, (y - 2) / 36)); p = self.pattern(z, v, x, y, z, "leg") if out and y > 14 else None
            if p: return mul(p, .97)
            if y < 13: 
                if self.v == "forest" and y < 11 + 2 * vnoise(x, y, z, 3, 2): return mul(self.PAT[(self.v, int(m))], .97 if (i + j) % 3 else .90)            # white stockings
                return T(.6 if self.v == "arctic" else 1.5, .4)
            return mul(self.ramp[0], .97 if (i + 2 * j) % 5 else 1.12) if self.v == "arctic" and y < 21 + 5 * vnoise(x, y, z, 6, 2) else T(interp(self.TONE, max(v, .5)) + (0 if out or self.v == "arctic" else 1.0), .5)
        if r == "foot" and self.v == "forest": return mul(self.PAT[(self.v, int(m))], .88 if j else .82)
        if r == "foot": return mul(self.ramp[0], .97 if (i + 2 * j) % 5 else 1.12) if self.v == "arctic" else T(1.6 if j else 1.2, .4)
        if r == "hoof": return mul((150, 134, 110) if self.v != "arctic" else (96, 98, 104), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
