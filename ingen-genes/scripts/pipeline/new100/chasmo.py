"""InGen Genes, new dinosaur no. 47 - Chasmosaurus belli. Few sharp blocks. Head after the skull (chasmo_head.py).
Outline measured on the skeletal by S. Hartman (skeletaldrawing.com, 2018, revised 2022), only to take measurements: 1 model pixel = 5 cm = 23 px of the drawing.
Identity: the longest, broadest frill for its size, three-cornered, with two huge openings under skin, carried as a flat shield over the neck; short horns, light body, high withers.
Against the Kosmoceratops: no fringe, no sideways horns; Centrosaurus: frill twice as long, no hooks, small nose horn that bends back; Triceratops: half as long, openings in the frill.
Fact: 4.3 to 4.8 m, 1.5 to 2 t; Alberta, 76.5 to 75.5 million years ago; skin with large scales up to 5.5 cm in level rows among small ones; the frill was too full of holes to be a shield, so most
read it as a signal; a calf 1.5 m long, about three years old, drowned in a river with its skin on (Currie et al. 2016).
Guess: colours (zebra duiker, black-backed jackal, barnacle goose), the longer horns of the male, and that blood shot into the skin over the openings so that two false eyes lit up."""
from kit67 import *
from skin import *
import chasmo_head as KH
SP, HIP, SCALE, QUAD, LIKE = "chasmosaurus", 28.0, .8, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; PITCH = 36
FY = [21.0]
SHOW = ("walk", "run", "eat", "blush", "attack", "display"); LABEL = dict(eat="come", blush="acende a gola", attack="chifrada para cima", display="mostra a gola")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 5)], guide="forest",
    parts=dict(skull=8, jaw=4, tooth=5, spine=4, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(4.6, 1.7, 1.75, 0.70, 0.5)", "body(1700, 7.0, 10)", "armor(3)", "egg(EggSize.MEDIUM, 9800, 0x8A5A2E, 0xC8483A)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)", "strike(5, 20)", "famousFor(SourceType.BONE)", "warns()", "blushes()"],
    pt=("Chasmosaurus", "Cretáceo Sup. · Herbívoro", "Enche a gola de sangue e dois olhos falsos acendem. O caçador se assusta, mas aprende o truque.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Chasmosaurus", "Late Cretaceous · Herbivore", "Blood floods its frill and two false eyes light up. Hunters jump back, but they learn the trick.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.12, .60, .68, .16, .013, 1.2, 2.4, 20, WALK), run=(.42, .78, .43, .23, .033, 2.0, 1.5, 28, TROT), t=1.15, w=6, fight="horns")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-41.5, 14.0, .6, .6, .6), t4=(-31, 14.6, 1.1, 1.1, 1.2), t3=(-22, 18.4, 2.5, 2.5, 2.3), t2=(-14.5, 22.2, 4.3, 4.6, 3.8), t1=(-6.5, 24.6, 5.5, 8.2, 6.4),
          h1=(0, 25.4, 7.2, 11.2, 8.6), b1=(10, 25, 11.0, 12.2, 10.0), b2=(19, 25, 10.2, 11.6, 9.3), b3=(26.5, 24.8, 7.8, 8.0, 7.2))
NK = dict(n0=(24, 24.8, 7.4, 8.2, 6.8), n1=(31.5, 24.6, 5.8, 6.0, 5.3), n2=(38, 23.8, 3.8, 4.6, 4.0))
PIV = dict(body=(0, 28), tail_1=(-6.5, 25), tail_2=(-14.5, 22.4), tail_3=(-22, 18.6), tail_4=(-31, 14.7), neck_1=(26.5, 24.8), head=(37.6, 24.1))


def build(hip=HIP):
    m = D.Model(SP, 2.4, shadow=1.0); S = {**ST, **NK}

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
    m.add(f"{p}_upper", None, (k * 7.0, FY[0], 23.6), (30, 0, 0), [box(f"{p}_sh", (6, 14, 10), (0, 1.0, 0), (0, 0, 0), "leg"), box(f"{p}_up", (5, 8, 7), (k * .1, -7.2, .3), (0, 0, 0), "leg", -.08)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.6, 0), (-42, 0, 0), [box(f"{p}_elbow", (5, 6, 6), (k * .1, -1.2, -.4), (0, 0, 0), "leg"), box(f"{p}_fore", (5, 7, 5), (0, -5.8, .2), (0, 0, 0), "leg", -.15)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -8.6, .2), (12, 0, 0), [box(f"{p}_palm", (6, 4, 6), (0, -2.0, .5), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3.0, z), (0, k * y, 0), "hoof", .08) for i, (x, z, y) in enumerate(((-2.2, 3.6, 0), (.1, 4.0, 0), (2.4, 3.4, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.4, hip, 0), (-20, 0, 0), [box(f"{p}_th", (7, 16, 13), (k * .4, -3.4, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 9, 9), (k * .3, -11.4, .4), (0, 0, 0), "leg")])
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
    """a light horned herd animal: hooks upwards with the nose horn, bows until the frill stands upright and lights up"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)

    class Chasmo(H.Maker):
        def attack(self):
            """drops the head, steps in and tears the bent horn upwards"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95
            k = [(0, f()), (.18, add(f(-.07, 5, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(16, 22), tl(-5, 6))), (.34, add(f(-.04, 0, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(6, 8), tl(5))),
                 (.46, add(f(.0, -7, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-7, -13, 0, 5, 12), jaw(10), tl(9, -6))), (.68, add(f(-.02, -1), n(-6, 0, 0, -7, -8), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34 * T

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; add_ = lambda a, b: tuple(p + q for p, q in zip(a, b))                                # noqa: E731

            def step(t, a, b=.14, h=.08, r=18):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # the frill floods with blood: chin on the chest, so that the whole shield stands upright towards the hunter, legs braced; the false eyes sway slowly and jerk now and then
            jerk = lambda t: max(0.0, S(3 * t + .15)) ** 8                                                                                                            # noqa: E731
            self.put("blush", 3.0, lambda t: add(f(-.07 + .008 * S(2 * t), 4, fl=(.05, 0, 0), fr=add_(step(t, .62, .14, .10), (-.03, 0, 0))), {"body": [0, 2.5 * S(t), 1.2 * S(t)]}, n(9 + 1.5 * S(2 * t), 24 + 3 * S(2 * t + .2) - 7 * jerk(t), 5 * S(t), 7 * S(t + .05), 6 * S(t + .1)), jaw(4 * up(S(4 * t))), tl(10, 14, 2 * t)), 60)
            # showing off: chin down, the frill upright, nods and swings it slowly, stamps
            self.put("display", 3.2, lambda t: add(f(-.05, 4, fr=step(t, .10), fl=step(t, .60)), {"body": [0, 3 * S(t), 1.5 * S(t)]}, n(8, 16 + 5 * S(3 * t), 9 * S(t), 12 * S(t + .04), 10 * S(2 * t)), jaw(5 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)
            q = keyed([(0, n()), (.07, n(4, 2, 14, 14)), (.20, n(4, 2, 16, 16, 4)), (.30, n(-4, -4, -13, -12)), (.42, n(-4, -4, -15, -14, -4)), (.50, n(8, 14)), (.62, n(8, 14, 0, 6)), (.70, n(2, 2)), (.80, n(-6, -8)), (.90, n(-6, -8)), (1, n())])
            self.put("idle", 9.0, lambda t: add(f(-.012 - .006 * S(2 * t), fr=step(t, .50, .05, .05) if .5 < t < .64 else (0, 0, 0)), {"body": [.4 * S(3 * t), 0, .5 * S(t)]}, q(t), jaw(5 * up(S(24 * t)) if t < .45 else 0), tl(0, w * 1.4, 3 * t)), 108)
    return Chasmo(sp)


class Coat(Skin):
    """forest: a zebra duiker (golden chestnut, black bars that hang from the back, dark legs with pale rings); desert: a black-backed jackal (tawny, silver and black saddle); tundra: a barnacle goose (grey back barred with black, white belly, black neck, cream face)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); lit = False
    RAMP = {("forest", 1): [(58, 32, 22), (112, 62, 32), (148, 88, 44), (176, 112, 60), (194, 134, 82), (222, 182, 134), (236, 208, 170)],
            ("forest", 0): [(72, 50, 38), (112, 80, 54), (138, 104, 74), (158, 124, 92), (176, 144, 112), (204, 180, 150), (222, 204, 180)],
            ("desert", 1): [(66, 38, 24), (142, 84, 44), (176, 112, 64), (196, 136, 86), (212, 162, 114), (232, 206, 172), (242, 226, 202)],
            ("desert", 0): [(84, 62, 46), (134, 100, 72), (160, 126, 94), (178, 146, 113), (194, 166, 134), (218, 198, 170), (232, 218, 196)],
            ("arctic", 1): [(28, 30, 36), (96, 104, 114), (124, 132, 142), (148, 155, 163), (176, 181, 186), (222, 223, 220), (236, 236, 232)],
            ("arctic", 0): [(58, 56, 56), (108, 106, 104), (132, 130, 128), (152, 149, 146), (174, 171, 167), (208, 205, 199), (222, 219, 213)]}
    HEADC = {("forest", 1): ((0, 0, 0), (206, 152, 66)), ("forest", 0): ((0, 0, 0), (164, 122, 72)), ("desert", 1): ((0, 0, 0), (190, 146, 70)), ("desert", 0): ((0, 0, 0), (158, 122, 76)),
             ("arctic", 1): ((0, 0, 0), (150, 104, 60)), ("arctic", 0): ((0, 0, 0), (140, 106, 74))}
    # frill at rest: skin over the openings, second colour, dark bars
    FR = {("forest", 1): ((172, 96, 72), (222, 178, 112), (62, 36, 32)), ("forest", 0): ((156, 116, 92), (196, 164, 126), (88, 64, 52)), ("desert", 1): ((190, 148, 96), (226, 194, 134), (74, 54, 46)), ("desert", 0): ((176, 148, 114), (206, 182, 146), (104, 82, 66)),
          ("arctic", 1): ((168, 146, 144), (214, 200, 188), (44, 46, 54)), ("arctic", 0): ((162, 148, 142), (196, 184, 174), (82, 80, 80))}
    # full of blood: iris of the false eye, ground around it, rim
    LIT = {("forest", 1): ((250, 206, 70), (214, 40, 36), (44, 92, 186)), ("forest", 0): ((226, 186, 104), (186, 82, 62), (108, 112, 140)), ("desert", 1): ((40, 172, 178), (246, 158, 42), (206, 66, 40)), ("desert", 0): ((112, 160, 156), (222, 160, 88), (176, 104, 72)),
           ("arctic", 1): ((240, 236, 222), (206, 28, 52), (120, 22, 60)), ("arctic", 0): ((222, 212, 200), (180, 78, 84), (126, 70, 86))}
    HORN = {"forest": ((216, 196, 158), (70, 50, 42)), "forestf": ((200, 184, 154), (98, 78, 62)), "desert": ((206, 184, 146), (58, 44, 38)), "desertf": ((198, 182, 150), (98, 80, 66)), "arctic": ((200, 194, 182), (40, 40, 46)), "arcticf": ((190, 184, 174), (84, 80, 78))}
    PAT = {("forest", 1): (40, 26, 24), ("forest", 0): (82, 58, 46), ("desert", 1): (46, 42, 44), ("desert", 0): (98, 84, 74), ("arctic", 1): (30, 31, 37), ("arctic", 0): (74, 70, 70)}
    PALE = {("arctic", 1): (240, 226, 190), ("arctic", 0): (214, 200, 176), ("desert", 1): (214, 210, 202), ("desert", 0): (196, 186, 172)}

    def pattern(self, s, v, x, y, z, bone):
        K_ = (self.v, int(self.male)); P, m = self.PAT[K_], self.male; n = vnoise(x, y, z, 6, 1) - .5
        if self.v == "forest":                                                                    # bars hang from the back and taper to a point, wider over the rump
            if v > .95: return P if s < 8 and bone == "torso" else None
            k = math.floor((s + 60) / 5.4); w = (1.5 + (.5 if s < 4 else 0)) * (1 if m else .8); low = .38 + .22 * rnd(k, 7) + (.10 if s > 14 else 0); d = abs((s + 60 + 1.2 * n + 2.2 * (v - .6)) % 5.4 - 2.7)
            return P if v > low and d < w * min(1, (v - low) / .22) * .62 + .15 and -30 < s < (15 if bone == "leg" else 27) else None
        if self.v == "desert":                                                                    # saddle: broad on the withers, a point on the tail, silver streaks in the black
            low = interp([(-34, .9), (-20, .66), (-6, .66), (8, .60), (20, .50), (27, .62), (34, .86)], s) + .10 * n
            if v < low: return None
            g = vnoise(x * 1.6, y * 2.0, z * .45, 2.6, 12); return self.PALE[K_] if g > (.60 if m else .56) and v > low + .05 else mix(P, self.ramp[1], .25) if v < low + .06 else P
        if bone == "neck": return P if v > .10 else None
        if bone == "torso" and s > 23 + 2 * n and v > .12: return P
        if bone == "tail" and s < -15 + 2 * n: return P
        if v < .50 + .05 * n + (.12 if bone == "leg" else 0): return None
        q = (s + 60 - 5 * (v - .5)) % 5.6                                                       # feathers of the goose: black bar with a white edge
        return P if q < 1.5 else (self.ramp[6] if m else self.ramp[5]) if q < 2.4 else None

    def face(self, v, z, x, y):
        K_ = (self.v, int(self.male)); P = self.PAT[K_]
        if self.v == "forest": return self.ramp[1] if z > 13 and v > .55 else P if z > 20 and v > .34 else None                    # dusky nose
        if self.v == "desert": return self.PALE[K_] if v < .42 and z < 14 else None                                        # pale cheek and throat
        return self.PALE[K_] if z > -1 else P

    def chin(self, z):
        return self.PALE[(self.v, int(self.male))] if self.v == "arctic" else None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "frill"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        if self.lit: return None
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; m = self.male; P = self.PAT[(self.v, int(m))]
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                                                       # noqa: E731
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.pattern(z, v, x, y, z, r)
            if p: return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03)
            t = interp(self.TONE, v - self.LOW[self.v]); row = math.floor(v * 6); cs = z + (row % 2) * 3.5; ci = math.floor(cs / 7); a, b = cs % 7 - 2 - 2 * rnd(ci, row, 3), (v * 6 - row) * 5 - 2.4
            if .3 < v < .95 and rnd(ci, row, 8) > .3 and abs(a) < 1.4 and abs(b) < 1.4: t += .8 if b < -.3 else -.8                                    # large scales in level rows, as on its fossil skin
            return T(t)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(1, (y - 2) / 36))
            if self.v == "forest":                                                                 # dark legs with a pale ring over the foot
                if y < 6: return T(4.6, .3)
                if y < 13 + 3 * vnoise(x, y, z, 4, 2) and out: return mul(P, .97 if (i + j) % 3 else 1.15)
            if self.v == "arctic" and y < 12 + 2 * vnoise(x, y, z, 4, 2): return mul(P, .97 if (i + 2 * j) % 5 else 1.15)
            if y < 13: return T(2.2 if self.v == "desert" else 1.5, .4)
            p = self.pattern(z, min(1, (y - 12.8) / 23), x, y, z, "leg") if out else None
            return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03) if p else T(interp(self.TONE, max(v, .5)) + (0 if out else 1.0), .8)
        if r == "foot": return mul(P, .97 if (i + 2 * j) % 5 else 1.15) if self.v != "desert" else T(2.0 if j else 1.6, .4)
        if r == "hoof": return mul((150, 134, 110) if self.v != "arctic" else (96, 98, 104), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
