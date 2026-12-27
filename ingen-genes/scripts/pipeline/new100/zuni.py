"""InGen Genes, new dinosaur no. 71 - Zuniceratops christopheri. Few sharp blocks. Head after the skull (zuni_head.py).
Body measured on the outline phylopic.org a3e00647 (N. Tamura, T. M. Keesey, CC0) set to 3.3 m, checked against the mounted skeleton of the Arizona Museum of Natural History, only to take measurements; 80 model pixels = 3 m.
Identity: small and slender for a horned one, a long low snout, two horns over the eyes and none on the nose, a thin plain frill with two large windows.
Against the Protoceratops: horns, longer legs; Nasutoceratops: a third of its weight, long low snout, straight thin horns; Chasmosaurus: a third of its size, no nose horn, no points on the frill.
Fact: 3 to 3.5 m, 1 m at the hips, 100 to 250 kg; Moreno Hill Formation, New Mexico, 90 million years ago, wet lowland forest with trees 18 m tall; the oldest horned dinosaur with horns over the eyes in North America;
bones of several, together in one old logjam; the horns of the young were shorter. Its describer thinks that the shearing teeth went through wood as thick as an arm.
Guess: that several together gnawed down a young tree to reach its leaves, and the colours (saola with the breast of a trogon, blackbuck with a motmot, red-necked phalarope)."""
from kit67 import *
from skin import *
import zuni_head as KH
import kosmo
SP, HIP, SCALE, QUAD, LIKE = "zuniceratops", 25.6, .6, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; DIPS = ("gnaw",); PITCH = 30
FY = [20.0]
LENS, LIFT = 45, .86
SHOW = ("walk", "gnaw", "run"); LABEL = dict(gnaw="rói o tronco até derrubar a árvore", lock="trava os chifres e empurra", attack="chifrada", display="mostra os chifres", run="corre")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 1, 3), ("minecraft:leather", 1, 2)], guide="desert",
    parts=dict(skull=8, jaw=4, tooth=6, spine=3, ribcage=3, pelvis=3, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(3.3, 1.2, 0.95, 0.70, 0.5)", "body(170, 9.0, 12)", "armor(1)", "egg(EggSize.SMALL, 7500, 0x5A4030, 0xB8C48C)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 32, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.TOOTH)", "warns()", "noses(4.3)", "locks(1.45)", "fells(1.72)"],
    pt=("Zuniceratops", "Cretáceo Sup. · Herbívoro", "Pequeno, com dois chifres. O grupo rói uma árvore nova até ela cair. As folhas são deles, a madeira é sua.\n\nDNA: Badlands. O dente fóssil é 3x mais provável de ser dele."),
    en=("Zuniceratops", "Late Cretaceous · Herbivore", "Small, with two horns. A group gnaws down a young tree: they eat the leaves, you keep the wood.\n\nDNA: Badlands. Fossil teeth are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(.92, .56, .68, .15, .013, 1.2, 2.4, 20, WALK), run=(.36, .78, .43, .22, .033, 2.0, 1.5, 28, TROT), t=1.1, w=6, fight="horns")
# z, y, up, down, half width; 26.7 px = 1 m
ST = dict(t5=(-39, 20.2, .6, .6, .6), t4=(-31, 22.0, 1.4, 1.3, 1.2), t3=(-23, 23.6, 2.4, 2.4, 2.0), t2=(-15, 24.7, 3.7, 4.0, 3.0), t1=(-7.5, 24.9, 5.4, 7.2, 4.8),
          h1=(0, 24.6, 7.0, 10.0, 6.6), b1=(9.5, 24.4, 7.8, 11.0, 7.9), b2=(18.5, 23.8, 7.4, 10.4, 7.4), b3=(25.5, 22.6, 5.4, 7.2, 5.6))
NK = dict(n0=(23, 22.8, 5.6, 7.0, 5.4), n1=(29, 22.6, 4.7, 5.4, 4.4), n2=(34.5, 22.8, 4.0, 4.4, 3.5))
PIV = dict(body=(0, 25.6), tail_1=(-7.5, 25.2), tail_2=(-15, 24.8), tail_3=(-23, 23.7), tail_4=(-31, 22.1), neck_1=(24.5, 22.8), head=(33.5, 22.8))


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
    m.add(f"{p}_upper", None, (k * 5.4, FY[0], 21.6), (28, 0, 0), [box(f"{p}_sh", (4, 11, 8), (0, .8, 0), (0, 0, 0), "leg"), box(f"{p}_up", (4, 7, 5), (k * .1, -5.6, .3), (0, 0, 0), "leg", -.08)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -8.8, 0), (-40, 0, 0), [box(f"{p}_elbow", (3, 5, 4), (k * .1, -1.0, -.3), (0, 0, 0), "leg", .12), box(f"{p}_fore", (3, 8, 3), (0, -5.6, .2), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.0, .2), (12, 0, 0), [box(f"{p}_palm", (4, 3, 4), (0, -1.5, .4), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.1, z), (0, k * y, 0), "hoof", .08) for i, (x, z, y) in enumerate(((-1.5, 2.6, 0), (-.1, 3.0, 0), (1.4, 2.6, -18)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 4.8, hip, -.6), (-20, 0, 0), [box(f"{p}_th", (5, 14, 10), (k * .3, -3.0, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (4, 8, 7), (k * .2, -10.0, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.4, 0), (40, 0, 0), [box(f"{p}_calf", (4, 7, 5), (k * .1, -1.9, -.4), (0, 0, 0), "leg", -.05), box(f"{p}_shank", (3, 7, 3), (0, -7.0, 0), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-20, 0, 0), [box(f"{p}_sole", (4, 3, 6), (0, -1.5, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.1, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.4, 3.4), (0, 3.9), (1.4, 3.4)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """thrusts with both horns, locks heads as the Kosmoceratops does, gnaws at a trunk with the head on its side"""
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)

    class Zuni(type(kosmo.maker(sp))):
        def attack(self):
            """chin to the chest, both points forward, steps in and throws the head up"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95
            k = [(0, f()), (.18, add(f(-.07, 5, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(18, 26), tl(-5, 6))), (.34, add(f(-.04, 0, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(6, 14), tl(5))),
                 (.46, add(f(.0, -7, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-22, -22, 0, 5, 12), jaw(10), tl(9, -6))), (.68, add(f(-.02, -1), n(-6, 0, 0, -7, -8), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34 * T

        def clear(self, a):
            if a is not self.A.get("gnaw"): super().clear(a)                # the beak goes down to the foot of the trunk

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]

            def step(t, a, b=.12, h=.08, r=18):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # "gnaw" (loop of 48 ticks): head on its side round the trunk, three bites, a pull, the same on the other side; DinoFellGoal.java keeps the same times (ticks: bites 5, 10, 15, pull 20; 29, 34, 39, 44)
            def gnaw(t):
                h = 1 if t < .5 else -1; u = (t % .5) * 2; e = min(1, u / .12, (1 - u) / .12); e = e * e * (3 - 2 * e)
                bite = sum(max(0, 1 - abs(u - c) / .09) for c in (.12, .33, .54)); shut = sum(max(0, 1 - abs(u - c) / .07) for c in (.21, .42, .63)); pull = max(0, 1 - abs(u - .83) / .13)
                return add(f(-.02 - .05 * pull, 3 - 2 * pull, fl=(.05, 0, 0), fr=(-.05, 0, 0)), {"body": [0, 0, 1.5 * h * e]},
                           n(20 + 3 * shut - 3 * pull, -50 + 4 * shut - 6 * pull, 4 * h * e, 5 * h * e + 4 * h * pull, 38 * h * e), jaw(20 * min(1, bite)), tl(3 + 3 * pull, 9, t))
            self.put("gnaw", 2.4, gnaw, 72)
            # showing off: turns the head so that both horns are seen from the side, swings them slowly, tosses them, stamps
            self.put("display", 3.2, lambda t: add(f(-.02, 0, fr=step(t, .10), fl=step(t, .60)), {"body": [0, 3 * S(t), 1.5 * S(t)]}, n(-2, 6 + 3 * S(2 * t), 14 * S(t), 18 * S(t + .04), 9 * S(2 * t)), n(0, -14 * up(S(2 * t + .72)) ** 6), jaw(6 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)
    return Zuni(sp)


class Coat(Skin):
    """forest: a saola, the wild ox of the wet mountain woods (chocolate brown, black line on the back, white strokes on the face, pale rump band and white socks), frill of a trogon (green, white bar, red);
    desert: a blackbuck (the buck black above and white below with a white ring round the eye, the doe fawn), frill of a motmot (turquoise, black, rust); tundra: a red-necked phalarope
    (slate grey with ochre lines along the back, rust red neck, white throat and belly; in the bird the female is the bright one, here it is the male)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(30, 22, 20), (58, 36, 28), (80, 49, 35), (102, 63, 44), (124, 80, 57), (160, 112, 82), (190, 148, 116)],
            ("forest", 0): [(48, 36, 30), (84, 60, 46), (108, 78, 60), (128, 95, 74), (148, 114, 90), (178, 146, 120), (202, 176, 150)],
            ("desert", 1): [(20, 18, 20), (32, 28, 29), (45, 38, 37), (60, 49, 45), (78, 63, 55), (226, 218, 204), (244, 239, 229)],
            ("desert", 0): [(96, 68, 44), (146, 106, 70), (170, 127, 86), (188, 146, 102), (204, 165, 122), (234, 218, 194), (244, 235, 218)],
            ("arctic", 1): [(38, 43, 51), (60, 68, 79), (78, 87, 99), (96, 106, 118), (120, 130, 141), (222, 226, 228), (242, 244, 244)],
            ("arctic", 0): [(62, 66, 72), (92, 97, 104), (112, 118, 125), (130, 136, 142), (150, 156, 161), (216, 219, 220), (234, 236, 236)]}
    HEADC = {("forest", 1): ((0, 0, 0), (150, 84, 40)), ("forest", 0): ((0, 0, 0), (130, 84, 48)), ("desert", 1): ((0, 0, 0), (196, 110, 44)), ("desert", 0): ((0, 0, 0), (150, 96, 52)),
             ("arctic", 1): ((0, 0, 0), (120, 62, 38)), ("arctic", 0): ((0, 0, 0), (104, 70, 50))}
    # frill: ground, second colour, dark
    FR = {("forest", 1): ((34, 122, 82), (204, 44, 44), (20, 44, 40)), ("forest", 0): ((104, 112, 84), (178, 112, 92), (62, 58, 48)), ("desert", 1): ((44, 176, 184), (190, 92, 46), (18, 20, 26)), ("desert", 0): ((120, 158, 150), (186, 130, 88), (90, 68, 52)),
          ("arctic", 1): ((176, 74, 40), (236, 238, 238), (38, 43, 51)), ("arctic", 0): ((168, 128, 104), (222, 224, 224), (78, 82, 88))}
    HORN = {"forest": ((112, 96, 82), (30, 25, 24)), "forestf": ((128, 112, 96), (56, 47, 42)), "desert": ((150, 128, 100), (44, 36, 32)), "desertf": ((164, 144, 116), (88, 72, 58)), "arctic": ((120, 122, 124), (30, 33, 38)), "arcticf": ((140, 142, 144), (66, 70, 76))}
    WHITE = {1: (240, 236, 226), 0: (226, 220, 206)}
    OCHRE = {1: (206, 148, 72), 0: (176, 146, 108)}; NAPE = {1: (170, 70, 38), 0: (166, 126, 104)}

    def pattern(self, s, v, x, y, z, bone):
        m = int(self.male); n = vnoise(x, y, z, 6, 1) - .5
        if self.v == "forest":
            if v > .95 and bone != "leg": return self.ramp[0]                                                  # black line on the back
            if bone in ("torso", "tail") and abs(s + 9.5 + 5 * (v - .6) + 1.5 * n) < 1.0 and v > .30: return self.WHITE[m]    # the band round the rump
            return None
        if self.v == "desert": return self.WHITE[m] if v < .36 + .07 * n and bone != "leg" else None           # sharp white belly
        if bone == "neck" and .30 < v < .88 + .1 * n: return self.NAPE[m]
        if bone in ("torso", "tail"):
            if v < .34 + .10 * n: return self.ramp[6]
            for c, w in ((.90, .035), (.70, .03)):                                                            # two ochre lines on each side
                if abs(v - c - .02 * math.sin(s * .35)) < w: return self.OCHRE[m]
        return None

    def face(self, v, z, x, y):
        m = int(self.male); n = vnoise(x, y, z, 5, 2) - .5
        if self.v == "forest":                                                                                # white strokes of the saola: over the eye, on the cheek, at the lips
            if abs(y - 6.5 - .12 * (z - 10)) < .7 and 7 < z < 16: return self.WHITE[m]
            if abs(y + .6 + .3 * (z - 12)) < .7 and 9 < z < 16: return self.WHITE[m]
            return self.WHITE[m] if z > 19.5 and v < .42 else self.ramp[0] if z > 20 + n else None
        if self.v == "desert": return self.WHITE[m] if math.hypot((z - 10.4) / 4.4, (y - 3.8) / 3.6) < 1 or z > 20.2 + n and v < .7 or v < .18 else None
        if math.hypot((z - 12.6) / 1.8, (y - 5.4) / 1.6) < 1: return self.ramp[6]                             # white spot before the eye
        return self.ramp[6] if v < .34 + .1 * n else self.NAPE[m] if z < 6 and v < .8 else None

    def jaw(self, z, x, y):
        return self.WHITE[int(self.male)] if self.v == "desert" or self.v == "forest" and z > 15 else self.ramp[6] if self.v == "arctic" else None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid", "frill", "horns"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; m = int(self.male)
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.pattern(z, v, x, y, z, r)
            if p: return mul(p, .95 if rnd(i // 2, j // 2, len(c.key)) < .3 else 1.03)
            t = interp(self.TONE, v); t = min(t, 4.2) if self.v != "forest" else t
            row = math.floor(v * 6); cs = z + (row % 2) * 3.5; ci = math.floor(cs / 7); a, b = cs % 7 - 2 - 2 * rnd(ci, row, 3), (v * 6 - row) * 5 - 2.4
            if .3 < v < .95 and rnd(ci, row, 8) > .3 and abs(a) < 1.4 and abs(b) < 1.4: t += .7 if b < -.3 else -.7      # large scales in rows
            return T(t)
        if r == "leg":
            out = nr[0] * side > -.5; g = math.floor(y / 5.5); h2 = z + (g % 2) * 3; w = math.floor(h2 / 6)
            sc = .7 if out and y > 13 and rnd(w, g, 5) > .35 and abs(h2 % 6 - 3) < 1.5 and abs(y % 5.5 - 2.7) < 1.4 else 0
            n = vnoise(x, y, z, 3, 2)
            if self.v == "forest" and 2.5 < y < 6.5 + 1.5 * n: return mul(self.WHITE[m], .96 if (i + j) % 3 else .9)      # socks
            if self.v == "desert" and (not out or y < 9 and nz * (rh if rh < 3 else 1) > .6 and face != "north"): return mul(self.WHITE[m], .95 if (i + j) % 3 else .9)
            if self.v == "arctic" and y < 12 + 2 * n: return T(1.4 if (y % 3) < 1 else 2.2, .3)
            return T(min(4.2, interp(self.TONE, max(.5, min(1, (y - 2) / 36))) + (0 if out else .6) + (sc if y % 5.5 > 2.4 else -sc)), .5)
        if r == "foot": return T(1.4 if j else 1.0, .3)
        if r == "hoof": return mul((62, 54, 48) if self.v != "arctic" else (44, 48, 56), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
