"""InGen Genes, new dinosaur no. 4 - Amargasaurus cazaui. Few sharp blocks.
Identity: a small sauropod with two rows of long spines on a low, arched neck, a skin sail along the lower part of each row and a hump over the hips.
Small details: bare points above the sail, spines bowed backwards and longest in the middle of the neck, broad square muzzle held down to graze, nostrils far back, one thumb claw.
Against the Diplodocus: 10 m instead of 26, short neck held low instead of a bridge, no whip, twin crest instead of small horn spines.
Fact: 9 to 13 m, 2.5 to 4 t, spines of neck and front back forked into a double row, 60 cm on the 8th neck vertebra, single paddle-shaped spines over the hips, snout about 80 cm above the ground at rest.
Disputed: sail (Cerda et al. 2022, bone tissue) or horn sheaths (Schwarz et al. 2007); here a sail with free points.
Guess: colours, longer points of the male, living in herds, bowing the neck at an enemy (Hallett & Wedel 2016 suggest it), the clatter (Paul 1994 suggests it)."""
from kit67 import *
from skin import *
import diplo as K67
SP, HIP, SCALE, QUAD, LIKE = "amargasaurus", 35.0, 1.0, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -14
FY = [27.0]
SHOW = ("walk", "run", "eat", "display", "attack", "idle"); LABEL = dict(display="curva o pescoço e ameaça", attack="estocada de espinhos")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="forest",
    parts=dict(skull=3, jaw=3, tooth=5, spine=8, ribcage=4, pelvis=3, tail=3, forelimb=3, hindlimb=3, egg=1),
    java=["size(10.0, 2.6, 1.9, 0.80, 0.7)", "body(3000, 5.0, 12)", "egg(EggSize.LARGE, 14000, 0x5C6A3C, 0xD8702C)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.STAND)", "strike(8, 26)", "famousFor(SourceType.BONE)", "warns()", "bristles()"],
    pt=("Amargassauro", "Cretáceo Inf. · Herbívoro", "Duas fileiras de espinhos no pescoço. Curva a cabeça e fura quem morde pela frente: dê a volta.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Amargasaurus", "Early Cretaceous · Herbivore", "Two rows of spines on its neck. It bows its head and pricks whoever bites from the front: go around.\n\nDNA: Desert. Fossil bones are 3x more likely to be his."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.45, .60, .70, .14, .010, .9, 2.2, 14, WALK), run=(.70, .80, .56, .19, .018, 1.3, 1.6, 20, WALK), t=1.5, w=9, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-88, 34, .8, .8, .8), t6=(-72, 32.6, 1.6, 1.7, 1.5), t5=(-56, 32.0, 2.8, 3.2, 2.6), t4=(-40, 32.4, 4.6, 5.2, 4.2), t3=(-25, 33.6, 6.8, 8.0, 6.2), t1=(-9, 35, 8.8, 11.0, 8.8),
          h1=(6, 35, 9.6, 13.4, 10.6), b1=(20, 33.6, 9.4, 14.2, 10.8), b2=(31, 32.2, 8.2, 12.0, 9.0), b3=(37, 32, 6.8, 9.0, 6.8))
NK = dict(n0=(33, 32.2, 7.2, 9.6, 6.6), n1=(46, 35.2, 5.2, 6.6, 5.0), n2=(59, 35.8, 4.4, 5.2, 4.2), n3=(71, 33.6, 3.6, 4.2, 3.5))
PIV = dict(body=(0, 35), tail_1=(-9, 35.4), tail_2=(-25, 34), tail_3=(-40, 32.6), tail_4=(-56, 32.1), tail_5=(-72, 32.7), neck_1=(35, 33), neck_2=(46, 35.2), neck_3=(59, 35.8), head=(70.4, 33.8))
# spines of a neck segment: place along it, length of the free bone (px); the longest stand in the middle of the neck
ROWS = dict(body=[(.45, 5), (.95, 6)], neck_1=[(.22, 7), (.72, 9)], neck_2=[(.12, 11), (.50, 12), (.88, 12)], neck_3=[(.28, 11), (.66, 9)])
TILT = dict(body=15, neck_1=17, neck_2=18, neck_3=13)                       # how far the spines lean back from the vertical
SEG = dict(body=("b1", "b2"), neck_1=("n0", "n1"), neck_2=("n1", "n2"), neck_3=("n2", "n3"))


def build(hip=HIP):
    m = D.Model(SP, 4.0, shadow=1.6); S = {**ST, **NK}

    def axis(bone, a, b):
        pz, py = PIV[bone]; A, B = np.array(S[a], float), np.array(S[b], float); L = np.linalg.norm((B - A)[:2]); d = (B - A)[:2] / L
        return A, B, L, d, np.array([-d[1], d[0]]), np.array([pz, py])

    def crest(bone):
        """both rows: a thick lower half inside the sail, a thin free point that bends further back"""
        A, B, L, d, U, o = axis(bone, *SEG[bone]); out = []; R = ROWS[bone]; base = -math.degrees(math.atan2(d[1], d[0])); W = TILT[bone] + base
        for i, (t, h) in enumerate(R):
            p = A + (B - A) * t; q = p[:2] + U * (p[2] - 1.2) - o; lean = lambda a: U * math.cos(math.radians(a)) - d * math.sin(math.radians(a)); low = round(h * .62) + 1; hi = h - low + 2
            c = q + lean(W) * low / 2; e = q + lean(W) * (low - .6); x = 1.9 + .05 * h
            out += pair(f"{bone}_spine{i}", (2, low, 2), (x, c[1], c[0]), (base - W, 0, -7), "spine", .04, at=0)
            xt = x + math.sin(math.radians(7)) * low * .5 + .3
            for sex, more in (("pm", 3), ("pf", 0)):
                g = e + lean(W + 14) * (hi + more) / 2; out += pair(f"{sex}_{bone}_tip{i}", (1, hi + more, 1), (xt, g[1], g[0]), (base - W - 14, 0, -9), "tip", .12, at=1)
            # sail from this spine back to the one before it, and a little past the joint of the neck
            nx = R[i + 1][0] if i + 1 < len(R) else 1.06 if bone != "neck_3" else .90; pv = R[i - 1][0] if i else -.10
            a, b = ((pv + t) / 2 if i else pv), (t + nx) / 2 if i + 1 < len(R) else nx
            w = max(2, round((b - a) * L)); H = max(2, low); mid = A + (B - A) * (a + b) / 2; c = mid[:2] + U * (mid[2] - 1.0) - o + lean(W) * H / 2
            out += pair(f"{bone}_sail{i}", (1, H, w), (x, c[1], c[0]), (base, 0, -7), "sail", -.1 + .03 * (i % 2))
        return out

    def hump(bone, a, b, ts):
        """single row of paddle-shaped spines under thick skin: a low hump with a scalloped edge"""
        A, B, L, d, U, o = axis(bone, a, b); base = -math.degrees(math.atan2(d[1], d[0])); out = []
        for i, (t, h, l) in enumerate(ts):
            p = A + (B - A) * t; q = p[:2] + U * (p[2] + h / 2 - 1.6) - o; out.append(box(f"{bone}{a}_hump{i}", (3 if h > 3 else 2, h, l), (0, q[1], q[0]), (base, 0, 0), "hump", .03 * (i % 2)))
        return out

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0)),
        *crest("body"), *hump("body", "t1", "h1", ((.12, 7, 5), (.46, 7, 6), (.84, 6, 5))), *hump("body", "h1", "b1", ((.18, 5, 5), (.52, 4, 4), (.80, 3, 3)))])
    for i in range(3): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 1, o=(0 if not i else 1.4, 1), ob=6 if not i else 2, ot=0 if not i else 2.4), *crest(f"neck_{i + 1}")])
    bone("head", "neck_3", [
        box("skull", (8, 8, 8), (0, .4, 2.2), (0, 0, 0), "skull"), box("occiput", (6, 6, 3), (0, 0, -2.2), (-18, 0, 0), "skull"), box("cheek", (7, 3, 7), (0, -4.2, 1.7), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 4), (3.9, 3.4, 3.0), (4, 0, 0), "brow"),
        box("forehead", (5, 4, 7), (0, 1.2, 7.0), (22, 0, 0), "nose"), box("snout", (6, 6, 5), (0, -1.1, 7.8), (6, 0, 0), "snout"), box("muzzle", (8, 5, 4), (0, -2.1, 11.8), (6, 0, 0), "muzzle"),
        box("pegs", (7, 1, 1), (0, -4.8, 13.4), (6, 0, 0), "peg", -.05)], (44, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.15 * k, 1.4, 2.7), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -3.4, 4.0), (0, 0, 0), [box("jaw", (6, 3, 6), (0, -1.3, 2.9), (6, 0, 0), "jaw"), box("jawfront", (7, 2, 4), (0, -1.7, 7.2), (4, 0, 0), "jaw"), box("tongue", (3, 1, 6), (0, -.4, 4.4), (6, 0, 0), "tongue")])
    for i, (a, b) in enumerate((("t3", "t1"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 3, o=(0, 3 if i < 4 else 2)), *(hump(f"tail_{i}", a, b, (((.88, 6, 4), (.56, 5, 4), (.24, 4, 4)), ((.80, 3, 4), (.35, 2, 4)))[i - 1]) if i < 3 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.6, FY[0], 28), (8, 0, 0), [box(f"{p}_sh", (8, 17, 11), (k * .2, -3.8, 0), (0, 0, k * -3), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.6, 0), (-13, 0, 0), [box(f"{p}_fore", (7, 13, 8), (0, -5, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (5, 0, 0), [box(f"{p}_hand", (8, 5, 8), (0, -2.2, .2), (0, 0, 0), "foot"), box(f"{p}_thumb", (2, 2, 4), (-k * 3.9, -3.4, 3.6), (12, k * 18, 0), "hoof"),
        *[box(f"{p}_nail{i}", (3, 2, 2), (x, -3.8, 3.7), (0, 0, 0), "hoof") for i, x in enumerate((-2.1, 2.1))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 8.4, hip - 3, -1), (-9, 0, 0), [box(f"{p}_th", (10, 18, 16), (k * .5, -2.8, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (9, 8, 11), (k * .1, -12.2, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -15.4, 0), (15, 0, 0), [box(f"{p}_shank", (8, 13, 9), (0, -5.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.8, 0), (-6, 0, 0), [box(f"{p}_sole", (9, 5, 10), (0, -2.6, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (3, 2, L), (x * k, -4.2, 5.6), (8, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-3.0, 6, 4), (.1, -4, 4), (3.2, -14, 3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """what this animal does with its neck: bows it until the spines point at the enemy, rattles them, shoves"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Amarga(H.Maker):
        def bow(self, k=1.0, y=0.0, roll=0.0):
            """the neck rises at the shoulder and folds over like that of a proud horse: chin to the chest, the longest spines point ahead"""
            return {"neck_1": [-22 * k, y * .2, 0], "neck_2": [56 * k, y * .4, 0], "neck_3": [50 * k, y * .4, roll * .5], "head": [-34 * k, 0, roll]}

        def attack(self):
            f, n, tl, b = self.stand, self.neck, self.tail, self.bow
            k = [(0, f()), (.18, add(f(-.09, 4, fl=(-.05, 0, 0), fr=(.04, 0, 0)), b(.92), tl(-6))), (.36, add(f(-.05, 5, fl=(.16, 0, 0), fr=(-.05, 0, 0)), b(1.1), tl(8))),
                 (.50, add(f(-.03, -2, fl=(.16, 0, 0), fr=(-.05, 0, 0)), b(.5, 10, 6), tl(8))), (.70, add(f(-.02, 0, fr=(-.02, 0, 0)), n(6, 0, -8, -4), tl(2))), (1, f())]
            self.put("attack", 1.1, keyed(k), 30, False); self.hit = .36 * 1.1

        def calm(self):
            super().calm(); f, n, tl, w, b = self.stand, self.neck, self.tail, self.c["w"], self.bow; up = lambda x: max(0.0, x)
            # threat: chin to the chest, spines forward, a slow swing and a fast shiver that makes them clatter
            self.put("display", 3.0, lambda t: add(f(-.035 - .01 * S(2 * t), 2, fl=(.05, 0, 0), fr=(-.03, 0, 0)), b(1 + .05 * S(2 * t), 16 * S(t) + 3.5 * S(15 * t), 4 * S(15 * t + .2)), jaw(5 * up(S(4 * t))), tl(10, w * 2, 2 * t)), 60)
    return Amarga(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(K67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(40, 38, 28), (62, 62, 40), (88, 88, 54), (116, 112, 68), (144, 138, 88), (194, 188, 134), (222, 214, 170)],
            ("forest", 0): [(58, 56, 42), (78, 75, 56), (98, 94, 70), (117, 112, 85), (138, 132, 102), (174, 166, 134), (199, 190, 160)],
            ("desert", 1): [(84, 52, 40), (124, 78, 56), (168, 114, 80), (196, 144, 104), (214, 170, 130), (234, 206, 172), (244, 226, 200)],
            ("desert", 0): [(116, 96, 78), (140, 118, 97), (162, 140, 116), (180, 158, 134), (197, 177, 153), (217, 201, 180), (230, 218, 200)],
            ("arctic", 1): [(38, 44, 58), (56, 66, 84), (80, 92, 112), (106, 118, 136), (138, 150, 164), (196, 204, 210), (224, 230, 233)],
            ("arctic", 0): [(80, 82, 86), (100, 103, 107), (121, 124, 128), (141, 144, 147), (162, 165, 167), (194, 196, 197), (214, 216, 216)]}
    HEADC = {("forest", 1): ((62, 52, 38), (244, 190, 60)), ("forest", 0): ((96, 86, 66), (176, 138, 70)), ("desert", 1): ((86, 52, 42), (248, 206, 84)), ("desert", 0): ((138, 116, 96), (182, 142, 78)),
             ("arctic", 1): ((48, 52, 66), (242, 196, 92)), ("arctic", 0): ((112, 116, 122), (166, 146, 104))}
    # skin of the sail at its root, at its edge, its rays
    SAIL = {("forest", 1): ((214, 78, 34), (246, 188, 66), (128, 38, 28)), ("forest", 0): ((142, 112, 78), (176, 152, 108), (104, 82, 60)), ("desert", 1): ((36, 104, 164), (150, 214, 224), (24, 58, 104)), ("desert", 0): ((150, 134, 124), (190, 178, 164), (114, 98, 90)),
         ("arctic", 1): ((172, 42, 74), (240, 156, 150), (98, 24, 52)), ("arctic", 0): ((138, 128, 138), (180, 172, 178), (102, 96, 106))}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.SAIL[(self.v, int(self.male))]

    def marks(self, s, v, x, y, z):
        """forest: rows of pale spots under a dark back, as on a chital; desert: broad dark bars that thin out downwards; tundra: dark mantle with a ragged edge over a pale flank (negative = lighter)"""
        n = vnoise(x, y, z, 7, 1); k = 1.0 if self.male else .6
        if self.v == "forest":
            row = math.floor(v * 7.5); q = z + (row % 2) * 4; g = math.floor(q / 8)
            if 3 <= row <= 5 and abs(q - g * 8 - 3 - 2 * rnd(g, row, 5)) < 1.3 and .2 < v * 7.5 - row < .8 and rnd(g, row, 6) > .12: return -2.4 * k
            return 1.3 * k if v > .82 + .10 * (n - .5) else -.5
        if self.v == "desert": return 1.9 * k if v > .40 and (z + 5 * (n - .5)) % 14 < 2 + 6 * (v - .40) / .6 else 0
        edge = .60 + .22 * (n - .5) + .06 * math.sin(z / 3.5); return 1.7 * k if v > edge else -1.0 * k if v > .40 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key; sf = face in ("east", "west"); m = self.male; root, edge, ray = self.X; (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r == "sail":
            f = ny                                                                          # 0 at the neck, 1 at the edge
            if not sf: return mul(mix(root, edge, .9 if face == "top" else f), .9)
            if f > .82: return edge if (i + j) % 5 else mul(edge, .86)
            col = mix(root, edge, max(0, f - .45) * .9)
            if f < .22: return mix(self.ramp[2], root, .35)                                     # grows out of the skin of the neck
            return mix(col, ray, .7) if (i + 1) % 3 == 0 else mul(col, 1.05 if (i // 2 + j // 2) % 2 else .95)
        if r in ("spine", "tip"):                                                               # dark at the root, ivory at the free point
            f = ny * .55 + (.45 if r == "tip" else 0); d, l = ((62, 50, 40), (232, 218, 184)) if m else ((84, 74, 62), (204, 190, 160))
            col = mix(d, l, interp([(0, .10), (.35, .35), (.55, .85), (.85, 1), (1, .55)], f)); return mul(col, .9 if (j + i) % 4 == 0 else 1.03)
        if r == "hump":
            if face == "top" or j == 0: return mul(mix(self.ridge, root, .55 if m else .3), 1.08)
            return mix(self.ramp[1], root, (.42 if m else .2) * ny) if (i % 3) else mul(self.ramp[1], .86)
        if r == "leg":
            hi = y - (24 if bone[0] == "b" else 22)
            if hi > 0 and nr[0] * (1 if x > 0 else -1) > -.5: return self.tone(interp(self.TONE, max(.40, min(.8, y / 44))) - self.marks(z, max(.44, min(.8, y / 44)), x, y, z), c, face, i, j, x, y, z, .5)
            fold = y % 5 < 1.1 and (8 < y < 16) and vnoise(x, y, z, 4, 3) > .42                   # skin folds round knee and wrist
            return self.tone(3.2 - .9 * max(0, 1 - y / 14) - (1.0 if fold else 0) + (.8 if nr[0] * (1 if x > 0 else -1) < -.5 else 0), c, face, i, j, x, y, z, .5)
        if r == "skull" and face == "top" and m: return mix(self.ramp[1], root, .45) if 2 <= i < rw - 2 else self.ramp[1]              # crown in the colour of the sail
        if r == "muzzle" and sf and j in (0, 1): return mul(self.ramp[1], 1.0)
        if r == "nose" and sf and nz > .30 and nz < .62 and 1 <= j <= 2: return mul(self.ramp[0], .5)           # nostril far back, below the forehead
        return super().texel(bone, c, face, i, j, rw, rh)
