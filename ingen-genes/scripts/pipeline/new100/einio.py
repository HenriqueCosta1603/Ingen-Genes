"""InGen Genes, new dinosaur no. 52 - Einiosaurus procurvicornis. Few sharp blocks. Head after the skull (einio_head.py).
No whole skeleton is known: trunk, tail and legs measured on the outline of a close relative by S. Hartman (Xenoceratops, phylopic.org), brought to 4.5 m; 1 model pixel = 5 cm.
Identity: a horn on the nose that folds over forward like a can opener, no horns over the eyes, two long straight spikes on the frill.
Against the Centrosaurus: spikes instead of hooks, a tenth smaller, a third lighter; Styracosaurus: two spikes, not six; Pachyrhinosaurus: a horn, not a boss.
Fact: 4.5 m, 1.3 t; Two Medicine Formation, Montana, about 75 million years ago, a warm, dry coastal plain with a harsh dry season; two bonebeds with at least 15 animals of different ages and nothing else in them,
read as herds that died of drought at the last pools (Rogers 1990); grew fast for three to five years, young came in yearly batches (Reizner 2010).
Guess: that they dug for water with the bent horn, as elephants do with their tusks, that horn shape goes with sex, and the colours (mandrill, mouflon, common loon)."""
from kit67 import *
from skin import *
import einio_head as KH
SP, HIP, SCALE, QUAD, LIKE = "einiosaurus", 25.4, .8, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20; DIPS = ("delve",); PITCH = 32
FY = [19.8]
LENS, LIFT = 45, .86                                              # room below for the digging head in the pictures
SHOW = ("walk", "delve", "attack"); LABEL = dict(delve="cava um poço com o chifre", attack="chifrada para cima", display="mostra a gola")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 4), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=8, jaw=4, tooth=5, spine=4, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=4, egg=1),
    java=["size(4.5, 1.6, 1.5, 0.70, 0.5)", "body(1300, 7.8, 11)", "armor(3)", "egg(EggSize.MEDIUM, 9500, 0x7A4A32, 0xE6D6B4)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 28, 32, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "warns()", "delves(1.8)"],
    pt=("Einiossauro", "Cretáceo Sup. · Herbívoro", "Na seca, cava um poço com o chifre curvo e a manada toda bebe. O poço seca depois.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Einiosaurus", "Late Cretaceous · Herbivore", "In a drought it digs a well with its bent horn and the whole herd drinks.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.05, .54, .68, .15, .013, 1.2, 2.4, 20, WALK), run=(.40, .72, .43, .22, .033, 2.0, 1.5, 28, TROT), t=1.1, w=6, fight="horns")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-37.5, 14.0, .6, .6, .6), t4=(-28.5, 15.4, 1.3, 1.2, 1.2), t3=(-20.5, 17.6, 2.2, 2.0, 1.9), t2=(-13.5, 20.4, 4.0, 3.2, 3.2), t1=(-6.5, 22.6, 6.8, 6.8, 5.8),
          h1=(1.5, 23.2, 8.6, 11.8, 8.2), b1=(10.5, 23.4, 9.8, 12.2, 9.6), b2=(19, 23.2, 9.2, 11.4, 9.0), b3=(26, 22.6, 6.4, 7.6, 6.8))
NK = dict(n0=(23.5, 22.8, 6.4, 7.6, 6.5), n1=(30, 22.4, 5.4, 6.4, 5.3), n2=(36, 21.6, 4.2, 5.2, 4.1))
PIV = dict(body=(0, 25.4), tail_1=(-6.8, 23.0), tail_2=(-13.5, 20.6), tail_3=(-20.5, 17.8), tail_4=(-28.5, 15.5), neck_1=(25, 22.8), head=(34.6, 21.4))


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
    m.add(f"{p}_upper", None, (k * 6.9, FY[0], 22.5), (30, 0, 0), [box(f"{p}_sh", (5, 12, 9), (0, 1.0, 0), (0, 0, 0), "leg"), box(f"{p}_up", (5, 7, 6), (k * .1, -6.2, .3), (0, 0, 0), "leg", -.08)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.2, 0), (-42, 0, 0), [box(f"{p}_elbow", (4, 5, 5), (k * .1, -1.0, -.4), (0, 0, 0), "leg"), box(f"{p}_fore", (4, 7, 4), (0, -5.0, .2), (0, 0, 0), "leg", -.05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, .2), (12, 0, 0), [box(f"{p}_palm", (5, 4, 5), (0, -1.8, .5), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (1 if i == 2 else 2, 2, 2), (k * x, -2.8, z), (0, k * y, 0), "hoof", .08) for i, (x, z, y) in enumerate(((-1.7, 3.1, 0), (.4, 3.5, 0), (2.2, 2.9, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.0, hip, 0), (-20, 0, 0), [box(f"{p}_th", (6, 14, 11), (k * .4, -3.0, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 8, 8), (k * .3, -10.0, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.2, 0), (38, 0, 0), [box(f"{p}_calf", (5, 7, 6), (k * .1, -1.9, -.4), (0, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 6, 4), (0, -6.6, 0), (0, 0, 0), "leg", .05)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.3, 0), (-18, 0, 0), [box(f"{p}_sole", (6, 4, 7), (0, -1.9, .6), (0, 0, 0), "foot"),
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
    """a herd animal of dry country: smells for water, digs for it with the bent horn, hooks upwards at a hunter"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}
    up = lambda x: max(0.0, x)

    class Einio(H.Maker):
        def attack(self):
            """drops the head, steps in and tears the bent horn upwards"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95
            k = [(0, f()), (.18, add(f(-.07, 5, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(20, 24), tl(-5, 6))), (.34, add(f(-.04, 0, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(6, 8), tl(5))),
                 (.46, add(f(.0, -7, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-20, -20, 0, 5, 12), jaw(10), tl(9, -6))), (.68, add(f(-.02, -1), n(-6, 0, 0, -7, -8), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 36, False); self.hit = .34 * T

        def clear(self, a):
            if a is not self.A.get("delve"): super().clear(a)              # the horn goes into the ground

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]

            def step(t, a, b=.14, h=.08, r=18):
                q = ((t - a) % 1) / b; return (0, h * math.sin(math.pi * q), r * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            # smells the rain: neck stretched forward and up, nose into the wind, sniffs in short bursts, turns slowly from side to side, one forefoot lifted at the end
            g = keyed([(0, n(-16, -14, -6, -8)), (.30, n(-20, -18, -14, -14)), (.46, n(-18, -20, -4, -2, 4)), (.70, n(-20, -18, 14, 14)), (.86, n(-17, -16, 8, 6, -4)), (1, n(-16, -14, -6, -8))])
            self.put("scent", 4.0, lambda t: add(f(.01, -3, fr=step(t, .52)), g(t), n(0, 2.2 * up(S(16 * t)) * up(S(2 * t + .1))), jaw(3 + 3 * up(S(8 * t))), tl(6, 8, t)), 96)
            # "delve": digs a well. Forelegs bent, head low and chin tucked, so that the bend of the horn is the lowest point; drives it in, drags it back towards the chest, throws the soil aside, once in every third of the clip;
            # DinoDelveGoal.java keeps the same times
            def pull(t):
                q = (3 * t) % 1; side = (1, -1, .4)[min(2, int(3 * t))]; on = min(1, 9 * t, 9 * (1 - t))
                return add(keyed([(0, n(-9, 14)), (.16, n(-20, 18)), (.32, n(2, 38)), (.48, n(5, 58)), (.64, n(-1, 82)), (.80, n(-14, 14, 8 * side, 12 * side, 18 * side)), (1, n(-9, 14))])(q), {"body": [2.4 * math.sin(2 * math.pi * (q - .1)) * on, 0, 0]})
            self.put("delve", 4.2, lambda t: add(f(-.085 - .02 * S(3 * t + .1), 9, fl=(.10, 0, 0), fr=(.03, 0, 0), bl=(-.05, 0, 0), br=(.03, 0, 0)), pull(t), jaw(2), tl(3 + 3 * S(3 * t), 8, 3 * t)), 126)
            # showing off: chin down, the frill upright, nods and swings it slowly, stamps
            self.put("display", 3.2, lambda t: add(f(-.05, 4, fr=step(t, .10), fl=step(t, .60)), {"body": [0, 3 * S(t), 1.5 * S(t)]}, n(8, 16 + 5 * S(3 * t), 9 * S(t), 12 * S(t + .04), 10 * S(2 * t)), jaw(5 * up(S(4 * t))), tl(8, 12, 2 * t)), 64)
            q = keyed([(0, n()), (.07, n(4, 2, 14, 14)), (.20, n(4, 2, 16, 16, 4)), (.30, n(-4, -4, -13, -12)), (.42, n(-4, -4, -15, -14, -4)), (.50, n(8, 14)), (.62, n(8, 14, 0, 6)), (.70, n(2, 2)), (.80, n(-6, -8)), (.90, n(-6, -8)), (1, n())])
            self.put("idle", 9.0, lambda t: add(f(-.012 - .006 * S(2 * t), fr=step(t, .50, .05, .05) if .5 < t < .64 else (0, 0, 0)), {"body": [.4 * S(3 * t), 0, .5 * S(t)]}, q(t), jaw(5 * up(S(24 * t)) if t < .45 else 0), tl(0, w * 1.4, 3 * t)), 108)
    return Einio(sp)


class Coat(Skin):
    """forest: a mandrill (olive brown, blue ribbed cheeks, red ridge on the snout, lilac and blue rump); desert: a mouflon (rust red, pale saddle, black chest and flank line, white stockings and muzzle);
    tundra: a common loon (black back with rows of white squares, white below, black head, striped collar, red eye)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(34, 32, 24), (62, 57, 38), (84, 77, 50), (108, 99, 64), (136, 124, 82), (178, 160, 116), (206, 190, 150)],
            ("forest", 0): [(54, 50, 42), (82, 76, 62), (102, 95, 77), (122, 114, 93), (146, 137, 114), (178, 168, 142), (200, 190, 166)],
            ("desert", 1): [(42, 26, 22), (104, 54, 34), (136, 72, 42), (162, 92, 54), (184, 118, 76), (222, 196, 162), (242, 228, 204)],
            ("desert", 0): [(70, 52, 42), (120, 88, 66), (146, 110, 82), (166, 130, 98), (184, 151, 120), (210, 190, 162), (228, 214, 192)],
            ("arctic", 1): [(22, 24, 28), (34, 37, 42), (44, 47, 53), (56, 60, 66), (118, 122, 126), (222, 224, 224), (240, 241, 240)],
            ("arctic", 0): [(56, 58, 62), (74, 77, 81), (90, 93, 97), (106, 109, 113), (142, 145, 147), (196, 197, 196), (214, 215, 213)]}
    HEADC = {("forest", 1): ((0, 0, 0), (196, 128, 48)), ("forest", 0): ((0, 0, 0), (160, 116, 66)), ("desert", 1): ((0, 0, 0), (214, 158, 66)), ("desert", 0): ((0, 0, 0), (176, 136, 82)),
             ("arctic", 1): ((0, 0, 0), (176, 44, 36)), ("arctic", 0): ((0, 0, 0), (136, 72, 62))}
    # frill: ground, second colour, dark
    FR = {("forest", 1): ((92, 142, 200), (198, 48, 42), (48, 62, 122)), ("forest", 0): ((122, 138, 154), (160, 92, 80), (82, 88, 106)), ("desert", 1): ((178, 84, 44), (244, 230, 200), (44, 28, 26)), ("desert", 0): ((166, 122, 90), (218, 204, 178), (92, 70, 58)),
          ("arctic", 1): ((30, 38, 42), (236, 238, 236), (24, 34, 38)), ("arctic", 0): ((82, 86, 90), (194, 196, 195), (66, 70, 74))}
    HORN = {"forest": ((222, 204, 158), (72, 52, 38)), "forestf": ((200, 184, 148), (100, 82, 64)), "desert": ((206, 178, 132), (66, 48, 38)), "desertf": ((194, 174, 140), (104, 84, 68)), "arctic": ((206, 208, 206), (52, 56, 62)), "arcticf": ((186, 188, 186), (92, 95, 99))}
    LOW = dict(forest=.0, desert=.0, arctic=-.06)

    def pattern(self, s, v, x, y, z, bone):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; A, B, C = self.FR[(self.v, int(m))]; k = 1 if m else .6
        if self.v == "forest":                                                                     # lilac rump, blue at its rim; golden flecks in the olive
            d = s + 5 + 4 * abs(v - .5)
            if bone == "torso" and d < 0 + 2 * n and v > .3 or bone == "tail" and s > -15 + 2 * n and v > .3: return mix((172, 116, 150) if m else (150, 128, 134), A, 1 if d > -2.4 and bone == "torso" else .25)
            return mix(self.ramp[3], (206, 164, 74), .6 * k) if v > .45 and bone in ("torso", "neck") and vnoise(x, y, z, 1.7, 9) > .74 else None
        if self.v == "desert":
            if bone == "neck" and v < .40 + .2 * n or bone == "torso" and s > 22 and v < .42: return self.ramp[0]          # black chest
            if bone == "torso" and .20 < v < .31 + .06 * n and s > -3: return self.ramp[0]                                 # line between flank and belly
            if bone == "torso" and v < .20: return self.ramp[6]
            if bone == "torso" and ((s - 9) / 7.0) ** 2 + ((v - .70) / .20) ** 2 < 1 + 1.2 * n: return mix(self.ramp[5], self.ramp[6], .4)      # saddle
            return self.ramp[6] if bone in ("torso", "tail") and s < -5.6 + 2 * n and s > -15 and .3 < v < .72 else None
        if bone == "neck": return B if .22 < v < .80 and 26 < s < 30.5 and math.floor(y / 1.1 + .2 * s) % 2 else self.ramp[5] if v < .22 else self.ramp[0]
        if bone == "torso" and v < .30 + .05 * n: return self.ramp[6]
        if bone in ("torso", "tail") and v > .42:                                                  # rows of white squares, smaller towards the tail and the neck
            if v > .92: q, g = x, 3.2
            else: q, g = y, 3.2
            w = interp([(-34, .8), (-14, 1.1), (2, 1.8), (14, 1.8), (26, 1.0)], s)
            return mix(self.ramp[1], B, .95 * (1 if m else .8)) if (s + (math.floor(q / g) % 2) * 1.6) % 3.4 < w and q % g < w else None
        return None

    def face(self, v, z, x, y):
        m = self.male; A, B, C = self.FR[(self.v, int(m))]
        if self.v == "forest":
            if z < 13: return None
            return B if v > .74 or z > 26 and v > .52 else (A if math.floor((y + z * .42) / 1.25) % 2 else mix(A, C, .75)) if .16 < v <= .74 and z < 27 else None      # blue ribs beside a red ridge
        if self.v == "desert": return self.ramp[6] if z > 21 + 5 * (v - .5) or (y - 8) ** 2 + (z - 9.8) ** 2 < 15 and x > 4.5 and y < 8 else self.ramp[0] if z > 17.6 + 5 * (v - .5) else None
        return mix(self.ramp[0], (24, 58, 52), .5) if m else self.ramp[1]

    def jaw(self, z, x, y):
        if self.v == "forest": return (216, 170, 70) if self.male and z < 22 else None            # yellow beard
        return self.ramp[6] if self.v == "desert" else self.ramp[1]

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
            g = math.floor(y / 5.5); h2 = z + (g % 2) * 3; w = math.floor(h2 / 6); sc = .8 if out and y > 13 and rnd(w, g, 5) > .35 and abs(h2 % 6 - 3) < 1.5 and abs(y % 5.5 - 2.7) < 1.4 else 0      # large scales
            if y < 13: 
                if self.v == "desert" and y < 11 + 2 * vnoise(x, y, z, 3, 2): return mul(self.ramp[6], .97 if (i + j) % 3 else .90)                         # white stockings
                return T(.6 if self.v == "arctic" else 1.5, .4)
            return mul(self.ramp[0], .97 if (i + 2 * j) % 5 else 1.12) if self.v == "arctic" and y < 21 + 5 * vnoise(x, y, z, 6, 2) else T(interp(self.TONE, max(v, .5)) + (0 if out or self.v == "arctic" else 1.0) + (sc if y % 5.5 > 2.4 else -sc), .5)
        if r == "foot" and self.v == "desert": return mul(self.ramp[6], .88 if j else .82)
        if r == "foot": return mul(self.ramp[0], .97 if (i + 2 * j) % 5 else 1.12) if self.v == "arctic" else T(1.6 if j else 1.2, .4)
        if r == "hoof": return mul((150, 134, 110) if self.v != "arctic" else (96, 98, 104), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
