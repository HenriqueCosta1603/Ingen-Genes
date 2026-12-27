"""InGen Genes, new dinosaur no. 80 - Diabloceratops eatoni. Few sharp blocks. Head after the skull (diablo_head.py).
Only the skull is known. Body measured on the skeletal of its near relative Albertaceratops by S. Hartman (skeletaldrawing.com), only to take measurements, set to 4.5 m: 1 model pixel = 5 cm = 31.4 px of the drawing.
Identity: the "devil's horned face": two long spikes that rise from the top of the frill and bend outwards, two upright horns over the eyes, a short deep face, a spike on each cheek; a high arched back.
Against the Einiosaurus: horns over the eyes, no hook on the nose, spikes that bend out; Styracosaurus: two spikes, not six; Nasutoceratops: a tall narrow frill, horns up and not forward; Kosmoceratops: no fringe.
Fact: about 4.5 m, 1.3 t; Wahweap Formation, southern Utah, 81 million years ago, rivers and lakes; one of the oldest of its family (Kirkland and DeBlieux 2010, dates after Beveridge et al. 2022); one complete skull.
Guess: that it caught shots with the frill and the spikes and threw them back, the shield that a frill was long thought to be, and the colours (red river hog with a crimson rosella, sable antelope with a vermilion flycatcher, ringed seal with a red-throated loon)."""
from kit67 import *
from skin import *
import diablo_head as KH
SP, HIP, SCALE, QUAD, LIKE = "diabloceratops", 26.0, .8, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; PITCH = 32
FY = [20.4]
LENS, LIFT = 45, .86
SHOW = ("walk", "shield", "parry"); LABEL = dict(shield="avança com a gola de escudo", parry="devolve a flecha", attack="chifrada para cima", display="mostra a gola")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="desert",
    parts=dict(skull=8, jaw=4, tooth=5, spine=3, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(4.5, 1.7, 1.6, 0.70, 0.5)", "body(1300, 7.2, 12)", "armor(4)", "egg(EggSize.MEDIUM, 9500, 0x6A2018, 0xE8C8A0)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "warns()", "parries()"],
    pt=("Diabloceratops", "Cretáceo Sup. · Herbívoro", "Cara de diabo, gola de escudo. Entra na frente de quem é alvejado e devolve flechas e bolas de fogo.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Diabloceratops", "Late Cretaceous · Herbivore", "Face of a devil, frill for a shield. Steps in front of whoever is shot at and throws arrows and fireballs back.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.08, .54, .68, .15, .013, 1.2, 2.4, 20, WALK), run=(.41, .72, .43, .22, .033, 2.0, 1.5, 28, TROT), t=1.1, w=6, fight="horns")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-37, 11.2, .6, .6, .6), t4=(-29.5, 11.4, 1.3, 1.2, 1.2), t3=(-22, 13.0, 2.4, 2.3, 2.0), t2=(-15, 17.2, 4.4, 4.0, 3.3), t1=(-8, 22.0, 6.2, 7.4, 5.9),
          h1=(0, 23.6, 8.8, 11.8, 8.2), b1=(9, 23.8, 9.8, 13.0, 9.5), b2=(17, 23.2, 9.4, 11.8, 8.9), b3=(24, 21.8, 7.2, 8.4, 6.9))
NK = dict(n0=(21.5, 22.2, 7.6, 8.4, 6.6), n1=(28.5, 21.4, 5.8, 5.6, 5.3), n2=(35, 21.0, 4.4, 4.8, 4.2))
PIV = dict(body=(0, 26.0), tail_1=(-8, 22.6), tail_2=(-15, 17.6), tail_3=(-22, 13.2), tail_4=(-29.5, 11.5), neck_1=(23, 21.6), head=(33.8, 20.8))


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
    m.add(f"{p}_upper", None, (k * 6.8, FY[0], 20.6), (30, 0, 0), [box(f"{p}_sh", (5, 12, 9), (0, 1.0, 0), (0, 0, 0), "leg"), box(f"{p}_up", (5, 8, 6), (k * .1, -6.7, .3), (0, 0, 0), "leg", -.08)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.2, 0), (-42, 0, 0), [box(f"{p}_elbow", (4, 5, 5), (k * .1, -1.0, -.4), (0, 0, 0), "leg"), box(f"{p}_fore", (4, 8, 4), (0, -5.4, .2), (0, 0, 0), "leg", -.05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -8.4, .2), (12, 0, 0), [box(f"{p}_palm", (5, 4, 5), (0, -1.9, .4), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (1 if i == 2 else 2, 2, 2), (k * x, -2.8, z), (0, k * y, 0), "hoof", .08) for i, (x, z, y) in enumerate(((-1.7, 3.1, 0), (.4, 3.5, 0), (2.2, 2.9, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.0, hip, -.6), (-20, 0, 0), [box(f"{p}_th", (6, 14, 11), (k * .4, -3.0, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 8, 8), (k * .3, -10.7, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -13.2, 0), (38, 0, 0), [box(f"{p}_calf", (5, 7, 6), (k * .1, -1.9, -.4), (0, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 7, 4), (0, -7.0, 0), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.2, 0), (-18, 0, 0), [box(f"{p}_sole", (5, 4, 7), (0, -1.9, .5), (0, 0, 0), "foot"),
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
    """the frill is its shield: chin to the chest it walks at whoever shoots, and with a jerk of the head throws the shot back"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)

    class Diablo(H.Maker):
        def attack(self):
            """chin to the chest, steps in and throws both horns up"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95
            k = [(0, f()), (.18, add(f(-.07, 5, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(16, 24), tl(-5, 6))), (.34, add(f(-.04, 0, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(6, 12), tl(5))),
                 (.46, add(f(.0, -7, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-20, -20, 0, 5, 10), jaw(10), tl(9, -6))), (.68, add(f(-.02, -1), n(-6, 0, 0, -7, -8), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34 * T

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail; walk = self.A["walk"]

            def step(t, a, b=.12, h=.08, r=18):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # "shield": its walk, but with the chin on the chest: the frill stands upright, spikes and horns forward, and sways over the ground behind it
            self.shield(walk)
            # "parry": crouches behind the frill, meets the shot on tick 4 with a jerk up and to the side, looks after it over the horns (DinoParryGoal.java keeps the same times)
            k = [(0, add(f(-.05, 3), n(10, 26))), (.10, add(f(-.09, 6, fl=(-.04, 0, 0), fr=(.05, 0, 0)), n(16, 32, 8, 8, 8), tl(-4, 6))), (.25, add(f(-.01, -6, fl=(.09, 0, 0), fr=(-.03, 0, 0)), n(-14, -10, -16, -18, -24), jaw(12), tl(10, -16))),
                 (.45, add(f(-.01, -4, fl=(.09, 0, 0), fr=(-.03, 0, 0)), n(-12, -8, -12, -14, -16), jaw(6), tl(6, -8))), (.72, add(f(-.03, 1), n(2, 10, 2, 2, 2), tl(0, 4))), (1, add(f(-.05, 3), n(10, 26)))]
            self.put("parry", .8, keyed(k), 32, False)
            # showing off: chin down, so that the frill with its spikes stands upright, swings it slowly from side to side, tosses it twice, stamps
            self.put("display", 3.2, lambda t: add(f(-.04, 3, fr=step(t, .10), fl=step(t, .60)), {"body": [0, 3 * S(t), 1.5 * S(t)]}, n(8, 24 + 3 * S(4 * t), 10 * S(t), 14 * S(t + .04), 14 * S(2 * t)), n(0, -16 * up(S(2 * t + .72)) ** 6), jaw(6 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)

        def shield(self, walk):
            L = walk["animation_length"]; n = self.neck
            keys = {b + ("@pos" if ch == "position" else "@scl" if ch == "scale" else ""): sorted((float(t) / L, r) for t, r in k.items()) for b, c in walk["bones"].items() for ch, k in c.items()}
            step = lambda t: {b: [float(np.interp(t, [q[0] for q in k], [q[1][i] for q in k])) for i in range(3)] for b, k in keys.items()}
            self.put("shield", L * 2, lambda t: add(step(2 * t % 1), n(10 + S(4 * t), 26 + 2 * S(4 * t), 5 * S(t), 7 * S(t), 5 * S(t + .1)), self.tail(4)), 48)
    return Diablo(sp)


class Coat(Skin):
    """forest: a red river hog (rust red, white crest along the back, dark legs, black and white face), frill of a crimson rosella; desert: a sable antelope (the bull black, the cow chestnut, white belly and
    white stripes down the face), frill of a vermilion flycatcher; tundra: a ringed seal (dark back, pale rings on grey, silver belly), frill and throat with the rust red of a red-throated loon"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(52, 24, 18), (96, 42, 24), (134, 60, 31), (164, 80, 41), (188, 104, 58), (208, 140, 92), (222, 174, 130)],
            ("forest", 0): [(62, 38, 28), (98, 60, 42), (124, 80, 56), (146, 98, 70), (166, 120, 90), (190, 152, 120), (208, 178, 148)],
            ("desert", 1): [(20, 18, 19), (32, 28, 28), (45, 38, 36), (60, 50, 46), (80, 67, 60), (206, 192, 170), (232, 222, 202)],
            ("desert", 0): [(52, 30, 22), (86, 50, 34), (112, 68, 46), (134, 85, 58), (156, 106, 76), (210, 190, 162), (228, 212, 188)],
            ("arctic", 1): [(30, 32, 36), (52, 55, 60), (74, 78, 84), (98, 102, 108), (126, 130, 134), (170, 172, 172), (202, 203, 200)],
            ("arctic", 0): [(52, 52, 54), (76, 76, 78), (98, 98, 100), (120, 120, 121), (144, 143, 142), (178, 176, 172), (204, 201, 195)]}
    HEADC = {("forest", 1): ((0, 0, 0), (206, 146, 58)), ("forest", 0): ((0, 0, 0), (168, 118, 62)), ("desert", 1): ((0, 0, 0), (200, 104, 44)), ("desert", 0): ((0, 0, 0), (162, 108, 58)),
             ("arctic", 1): ((0, 0, 0), (170, 58, 42)), ("arctic", 0): ((0, 0, 0), (136, 82, 60))}
    # frill: ground, second colour, dark
    FR = {("forest", 1): ((176, 32, 40), (66, 104, 172), (40, 22, 26)), ("forest", 0): ((140, 74, 56), (112, 116, 134), (62, 42, 38)), ("desert", 1): ((214, 48, 32), (242, 132, 66), (28, 22, 23)), ("desert", 0): ((178, 108, 74), (206, 156, 110), (86, 54, 42)),
          ("arctic", 1): ((112, 118, 128), (166, 58, 40), (38, 41, 47)), ("arctic", 0): ((130, 131, 134), (142, 96, 78), (74, 74, 78))}
    HORN = {"forest": ((226, 210, 174), (54, 40, 36)), "forestf": ((204, 188, 156), (88, 70, 58)), "desert": ((198, 184, 158), (30, 26, 27)), "desertf": ((206, 190, 162), (90, 70, 58)), "arctic": ((206, 206, 202), (46, 49, 56)), "arcticf": ((188, 188, 186), (82, 83, 88))}
    LOW = dict(forest=.0, desert=.0, arctic=.0)
    WHITE = {1: (236, 228, 212), 0: (216, 206, 190)}

    def rings(self, x, y, z):
        """pale rings, one in a cell, as on a ringed seal"""
        c = 6.2; row = math.floor(y / c); q = z + (row % 2) * c / 2 + (9 if x > 0 else 0); col = math.floor(q / c); r = 1.9 + 1.0 * rnd(col, row, 6)
        d = math.hypot(q % c - c / 2 - 1.2 * (rnd(col, row, 2) - .5), y % c - c / 2 - 1.2 * (rnd(col, row, 4) - .5)); return abs(d - r) < .62

    def pattern(self, s, v, x, y, z, bone):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; W = self.WHITE[int(m)]
        if self.v == "forest": return None if bone == "leg" or v < .90 else W if v > .94 and abs(x) < 1.9 + n and s > -16 else self.ramp[1] if abs(x) < 4.2 + 2 * n else None
        if self.v == "desert": return W if bone == "torso" and v < .20 + .09 * n else None                                  # white belly with a sharp edge
        if bone == "neck" and m and v < .34 + .1 * n: return self.FR[("arctic", 1)][1]                                       # the red throat of the loon
        if v > .88 + .06 * n: return self.ramp[0]
        return self.ramp[5 if m else 4] if bone != "leg" and v > .26 and self.rings(x, y, z) else None

    def face(self, v, z, x, y):
        m = self.male; n = vnoise(x, y, z, 5, 2) - .5; W = self.WHITE[int(m)]
        if self.v == "forest":                                                              # black mask, white brow and white cheek stripe
            if z > 11 + 2 * n: return self.ramp[0] if m else self.ramp[1]
            if 3.5 < z < 10 and 5.4 < y < 7.4 and abs(x) > 5 or abs(y + 4.6 - .3 * z + n) < 1.0 and z > 1: return W
            return None
        if self.v == "desert":                                                              # white stripe from the eye to the mouth, white muzzle
            if z > 21.5 + 2 * n: return W
            return W if abs(y - (1.4 - .42 * (z - 9))) < 1.15 and z > 9 or z > 9 and v < .16 else None
        return self.ramp[0] if v > .74 + .1 * n and z > 4 else None

    def jaw(self, z, x, y):
        if self.v == "forest": return self.ramp[0] if z > 12 and self.male else self.ramp[1] if z > 12 else None
        return self.WHITE[int(self.male)] if self.v == "desert" else self.FR[("arctic", int(self.male))][1] if z < 9 else None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "frill"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.pattern(z, v, x, y, z, r)
            if p: return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03)
            t = interp(self.TONE, v - self.LOW[self.v]); row = math.floor(v * 6); cs = z + (row % 2) * 3.5; ci = math.floor(cs / 7); a, b = cs % 7 - 2 - 2 * rnd(ci, row, 3), (v * 6 - row) * 5 - 2.4
            if .3 < v < .95 and rnd(ci, row, 8) > .3 and abs(a) < 1.4 and abs(b) < 1.4: t += .8 if b < -.3 else -.8                                    # large scales in rows, as on the skin of its relatives
            return T(t)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(1, (y - 2) / 36)); p = self.pattern(z, v, x, y, z, "leg") if out and y > 14 else None
            if p: return mul(p, .97)
            g = math.floor(y / 5.5); h2 = z + (g % 2) * 3; w = math.floor(h2 / 6); sc = .8 if out and y > 13 and rnd(w, g, 5) > .35 and abs(h2 % 6 - 3) < 1.5 and abs(y % 5.5 - 2.7) < 1.4 else 0      # large scales
            if self.v == "forest" and y < 12.5 + 3 * vnoise(x, y, z, 3, 2): return T(.7 if m else 1.2, .4)                    # dark legs
            return T(interp(self.TONE, max(v, .5)) + (0 if out else .8) + (sc if y % 5.5 > 2.4 else -sc), .5)
        if r == "foot": return T(1.0 if j else .7, .4) if self.v == "forest" else T(2.4 if j else 2.0, .4)
        if r == "hoof": return mul((92, 78, 66) if self.v != "arctic" else (62, 64, 70), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
