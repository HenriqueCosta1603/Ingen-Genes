"""InGen Genes, new dinosaur no. 9 - Mamenchisaurus. Few sharp blocks.
Identity: almost half of the animal is neck. High shoulders, back falling to the hips, trunk short, tail short and carried low, tiny deep head on top.
Small details: short snout with spatula teeth along the whole jaw, nostrils high in front of the eyes, long cervical ribs showing as a seam along the neck, a small knob at the end of the tail, one thumb claw.
Against the Brachiosaurus: neck twice as long for its body, no arch on the nose, arms not longer than the legs; against the Diplodocus: shoulders high, no whip, no spines.
Measured on the skeletal of M. youngi by Scott Hartman (ZDM 0083, 15 m; skeletaldrawing.com), 8.25 px of it = 1 model px; here at the size of M. hochuanensis (about 21 m, neck 9.3 m).
Fact: 18 or 19 neck vertebrae, light and full of air; ribs of the neck overlap several vertebrae; the neck bends mostly at its base and near the head (Christian et al. 2013, PLoS ONE).
Disputed: the knob of four fused tail vertebrae (ZDM 0126) may not be of this genus, and nobody knows what it was for; how high the neck was held.
Guess: colours, herds, standing in one place and letting the neck do the walking (Christian et al. suggest it for M. youngi), what falls down feeding others."""
from kit67 import *
from skin import *
import diplo as K67
SP, HIP, SCALE, QUAD, LIKE = "mamenchisaurus", 41.0, 1.2, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = 40
FY = [38.0]; ROOM = 34; LENS = 44
SHOW = ("walk", "run", "crane", "eat", "display", "idle"); LABEL = dict(crane="come sem sair do lugar", eat="come no chão", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["forest"], drops=[("minecraft:bone", 5, 10), ("minecraft:leather", 4, 8)], guide="forest",
    parts=dict(skull=2, jaw=2, tooth=5, spine=10, ribcage=4, pelvis=3, tail=4, forelimb=3, hindlimb=3, egg=1),
    java=["size(21.0, 6.0, 3.0, 0.95, 1.0)", "body(16000, 4.0, 18)", "egg(EggSize.LARGE, 18000, 0x5A6A48, 0xC8B070)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 25, 15, Defense.STAND)", "strike(10, 30)", "famousFor(SourceType.BONE)", "cranes(3.15, 4.32, 9.7)"],
    pt=("Mamenchissauro", "Jurássico Sup. · Herbívoro", "Quase metade dele é pescoço. Come parado, só movendo o pescoço, e o que cai da copa alimenta outros.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Mamenchisaurus", "Late Jurassic · Herbivore", "Almost half of it is neck. It feeds without a step, moving only its neck, and what falls down feeds others.\n\nDNA: Forest. Fossil bones are 3x more likely to be his."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(2.15, .62, .72, .12, .008, .6, 1.6, 11, WALK), run=(1.20, .72, .60, .15, .014, .9, 1.3, 14, WALK), t=1.9, w=6, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-126, 21.8, .9, .9, .9), t6=(-104, 27.4, 1.3, 1.3, 1.2), t5=(-82, 30.4, 2.0, 2.0, 1.7), t4=(-60, 35.0, 3.5, 3.5, 2.8), t3=(-40, 40.4, 6.2, 6.4, 4.8), t2=(-23, 42.6, 9.8, 10.2, 7.2), t1=(-9, 42.4, 11.6, 13.6, 9.4),
          h1=(5, 41, 14.6, 18.6, 10.8), b1=(20, 42.6, 18.0, 20.0, 11.2), b2=(33, 48.5, 19.6, 19.6, 9.8), b3=(43, 56.0, 18.4, 15.6, 7.6))
NK = dict(n0=(39.5, 55, 17.0, 15.0, 7.4), n1=(54, 73.4, 12.2, 12.4, 6.2), n2=(70, 94.2, 9.4, 9.4, 5.2), n3=(87, 115.2, 7.8, 7.8, 4.4), n4=(103, 133.6, 6.2, 6.2, 3.8), n5=(117, 147.6, 4.6, 4.8, 3.3), n6=(130, 157.4, 3.9, 4.1, 3.0))
PIV = dict(body=(0, 41), tail_1=(-9, 43), tail_2=(-23, 43), tail_3=(-40, 40.6), tail_4=(-60, 35.2), tail_5=(-82, 30.5), tail_6=(-104, 27.5),
           neck_1=(42, 57), neck_2=(54, 73.4), neck_3=(70, 94.2), neck_4=(87, 115.2), neck_5=(103, 133.6), neck_6=(117, 147.6), head=(129.6, 157.6))


def build(hip=HIP):
    m = D.Model(SP, 6.4, shadow=2.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8), **k})

    def ribs(bone, a, b):
        """the long thin ribs of the neck lie along its lower edge and show through the skin"""
        pz, py = PIV[bone]; A, B = np.array(S[a], float), np.array(S[b], float); L = np.linalg.norm((B - A)[:2]); d = (B - A)[:2] / L; U = np.array([-d[1], d[0]]); M_ = (A + B) / 2
        q = M_[:2] - U * M_[3] * .46 - (pz, py); return pair(f"{bone}_rib", (1, 2, L + 1), (M_[4] * .86 + .25, q[1], q[0]), (-math.degrees(math.atan2(d[1], d[0])), math.degrees(math.atan2(B[4] - A[4], L)) * 1, 0), "rib", -.05)

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=5, diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1)])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 3, o=(0 if not i else 1.4, 1), ob=6 if not i else 2, ot=5 if not i else 4.5 if i < 3 else 2.4, diag=1 if i < 2 else 0), *(ribs(f"neck_{i + 1}", f"n{i}", f"n{i + 1}") if i in (1, 2, 3, 4) else [])])
    bone("head", "neck_6", [
        box("skull", (7, 8, 7), (0, .8, 2.6), (0, 0, 0), "skull"), box("occiput", (6, 6, 3), (0, .2, -1.6), (-14, 0, 0), "skull"),
        *pair("brow", (1, 1, 4), (3.3, 3.6, 3.2), (4, 0, 0), "brow"),
        box("nose", (5, 4, 6), (0, 1.9, 7.6), (28, 0, 0), "nose"), box("snout", (6, 5, 5), (0, -.9, 8.0), (8, 0, 0), "snout"), box("muzzle", (5, 4, 3), (0, -1.6, 11.2), (12, 0, 0), "muzzle"),
        box("teeth", (5, 1, 7), (0, -3.9, 8.8), (9, 0, 0), "peg", -.05)], (12, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.65 * k, 1.8, 3.1), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.8, 2.6), (0, 0, 0), [box("jaw", (6, 3, 6), (0, -1.5, 2.6), (6, 0, 0), "jaw"), box("jawfront", (5, 2, 5), (0, -2.1, 7.2), (6, 0, 0), "jaw"), box("tongue", (3, 1, 6), (0, -.6, 4.6), (6, 0, 0), "tongue")])
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0),
            *([box("knob", (4, 4, 7), (0, -4.7, -18.4), (-14, 0, 0), "knob"), box("knob2", (3, 3, 3), (0, -6.0, -22.6), (-14, 0, 0), "knob")] if i == 6 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.8, FY[0], 44), (10, 0, 0), [box(f"{p}_sh", (8, 20, 12), (k * .2, -7.4, -1.0), (0, 0, k * -3), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -17.6, 0), (-15, 0, 0), [box(f"{p}_fore", (7, 17, 8), (0, -6.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -14.4, 0), (5, 0, 0), [box(f"{p}_hand", (8, 6, 8), (0, -2.6, .2), (0, 0, 0), "foot"), box(f"{p}_thumb", (2, 2, 4), (-k * 3.9, -4.0, 3.6), (12, k * 18, 0), "hoof"),
        *[box(f"{p}_nail{i}", (3, 2, 2), (x, -4.7, 3.7), (0, 0, 0), "hoof") for i, x in enumerate((-2.1, 2.1))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 8.6, hip - 2, -1), (-9, 0, 0), [box(f"{p}_th", (9, 21, 17), (k * .5, -4.2, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (8, 10, 11), (k * .1, -16.0, .6), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -20, 0), (15, 0, 0), [box(f"{p}_shank", (8, 16, 9), (0, -6.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -14.0, 0), (-6, 0, 0), [box(f"{p}_sole", (9, 6, 11), (0, -2.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (3, 2, L), (x * k, -4.7, 6.2), (8, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-3.0, 6, 4), (.1, -4, 4), (3.2, -14, 3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """the neck bends mostly at its base and behind the head; walking it is carried at about 25 degrees, resting at 35, on the lookout at 45"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    PART = dict(neck_1=.38, neck_2=.26, neck_3=.11, neck_4=.07, neck_5=.08, neck_6=.10)

    class Mamen(H.Maker):
        held = 14                                                   # how far below the pose of the skeletal the neck is held at rest

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            a += self.held; h -= self.held
            return {**{n: [a * f, y * f, 0] for n, f in PART.items()}, "head": [h, hy, roll]}

        def gait(self, name):
            self.held = 24; out = super().gait(name); self.held = 14; return out

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; up = lambda x: max(0.0, x); t0 = self.c["t"]
            # threat: neck as high as it goes, turned a little to the side, tail sweeping, now and then a stamp
            foot = lambda t: up(S(2 * t)) if t < .5 else 0
            self.put("display", 2.4 * t0, lambda t: add(f(-.01, -3, fr=(.05 * foot(t), .11 * foot(t), 10 * foot(t))), n(-20 + 3 * S(2 * t), 20, 12 * S(t), 8 * S(t)), jaw(10 * up(S(3 * t))), tl(8, w * 5, t)), 40)
            # crane: the neck lies level and straight; the game points it at each plant (DinoGeoModel), here only the head picks
            pick = keyed([(0, n(LEVEL - 14, 20)), (.16, add(n(LEVEL - 14, 16), jaw(22))), (.28, n(LEVEL - 14, 22)), (.40, n(LEVEL - 18, 14, 0, 4, 6)), (.52, n(LEVEL - 14, 20)), (1, n(LEVEL - 14, 20))])
            self.put("crane", 2.6, lambda t: add(f(-.012 - .004 * S(t), 1, fl=(.05, 0, 0), fr=(-.05, 0, 0)), pick(t), jaw(7 * up(S(5 * t))) if t > .5 else jaw(), tl(0, w, t)), 40)
            p = add(f(-.012, 1, fl=(.05, 0, 0), fr=(-.05, 0, 0)), n(LEVEL - 14, 20)); rot = {b: v for b, v in p.items() if "@" not in b}; pos = {b[:-4]: v for b, v in p.items() if b.endswith("@pos")}
            P_ = lambda b, c: sum(BA.corners(self.m, b, c, rot, pos).values()) / 8
            m_ = P_("head", next(c for c in self.m.parts["head"].cubes if c.key == "muzzle")); q = self.m.world("neck_1")[1]; g = SCALE / 16; dz, dy = -m_[2] + q[2], -m_[1] + q[1]
            print("cranes: neck base", round(-q[2] * g, 2), "ahead", round(-q[1] * g, 2), "up, reach", round(math.hypot(dz, dy) * g, 2), "slope", round(math.degrees(math.atan2(dy, dz)), 1))
    return Mamen(sp)


LEVEL = 58.0                                                        # bends the neck of the skeletal down to the horizontal


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(K67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(38, 50, 36), (58, 74, 50), (84, 100, 66), (112, 124, 84), (138, 146, 104), (182, 178, 138), (214, 206, 168)],
            ("forest", 0): [(58, 60, 50), (76, 78, 64), (95, 96, 79), (114, 114, 94), (135, 133, 111), (172, 166, 141), (198, 190, 165)],
            ("desert", 1): [(96, 52, 30), (134, 74, 42), (182, 120, 74), (208, 154, 104), (222, 178, 132), (238, 212, 176), (246, 230, 204)],
            ("desert", 0): [(120, 90, 68), (144, 112, 86), (172, 140, 110), (190, 160, 130), (204, 178, 150), (222, 202, 178), (234, 218, 198)],
            ("arctic", 1): [(44, 54, 66), (62, 76, 90), (88, 104, 118), (116, 132, 145), (146, 160, 170), (200, 208, 211), (226, 231, 232)],
            ("arctic", 0): [(84, 87, 90), (104, 107, 110), (125, 128, 130), (145, 148, 149), (166, 168, 168), (196, 198, 197), (216, 218, 216)]}
    HEADC = {("forest", 1): ((58, 72, 50), (236, 178, 58)), ("forest", 0): ((86, 86, 68), (180, 140, 72)), ("desert", 1): ((140, 82, 48), (86, 150, 92)), ("desert", 0): ((150, 118, 90), (120, 132, 84)),
             ("arctic", 1): ((66, 78, 92), (232, 190, 84)), ("arctic", 0): ((108, 112, 115), (168, 148, 100))}
    # throat of the grown animal, only a flush in the female
    THROAT = {("forest", 1): (198, 104, 44), ("forest", 0): (168, 146, 112), ("desert", 1): (74, 128, 140), ("desert", 0): (196, 170, 142), ("arctic", 1): (196, 150, 84), ("arctic", 0): (186, 180, 168)}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.THROAT[(self.v, int(self.male))]

    def marks(self, s, v, x, y, z):
        """forest: dark rings that break up the neck and fade on the trunk; desert: net of pale lines round dark patches, as on a giraffe; tundra: dark mantle, pale cloud on the flank"""
        n = vnoise(x, y, z, 7, 1); k = 1.0 if self.male else .55; neck = min(1, max(.35, (y - 48) / 30))
        if self.v == "forest":
            w = (s + 5 * (n - .5) + 3 * v) % 17
            if v > .30 and w < 2.2 + 4.5 * v: return 1.8 * k * neck
            return -.4 if w < 4.4 + 4.5 * v and v > .4 else 0
        if self.v == "desert":
            if v < .30: return 0
            q = (s / 9.0, v * (3.0 if y > 62 else 4.6)); c = (math.floor(q[0]), math.floor(q[1])); ds = []
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    a, b = c[0] + i, c[1] + j; ds.append(math.hypot(q[0] - a - .15 - .7 * rnd(a, b, 1, x > 0), q[1] - b - .15 - .7 * rnd(a, b, 2, x > 0)))
            ds.sort(); return (-1.2 if ds[1] - ds[0] < .17 else 1.35) * k
        edge = .60 + .24 * (n - .5) + .05 * math.sin(s / 4.0); return 1.7 * k if v > edge else -1.0 * k if v > .38 and vnoise(x, y, z, 9, 4) > .5 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key; sf = face in ("east", "west"); (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "neck" and bone in ("neck_4", "neck_5", "neck_6"):                                    # flush under the upper throat
            s, v = self.spine(bone, y, z); f = dict(neck_4=.35, neck_5=.8, neck_6=1.0)[bone] * (1 if self.male else .5)
            if v < .30 and vnoise(x, y, z, 4, 6) < f: return mul(mix(self.ramp[5], self.X, .85 if v < .2 else .6), 1.04 if (i // 2 + j // 2) % 2 else .96)
        if r == "torso" or r == "tail" and bone in ("tail_1", "tail_2"):                                # by the true direction of the face: the bevels below lie upside down
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if r == "torso" and z > 35 and abs(x) > 5 and v < .5: return T(3, .3)
            if v < .42 and nr[1] > .6: v = .42
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(z, v, x, y, z))
        if r == "rib": s, v = self.spine(bone, y, z); return T(3.9 if face != "bottom" else 4.6, .3) if (int(s) % 9) else T(2.8, .2)
        if r == "knob": return T(1.2 if j == 0 or face == "top" else 2.0, .5)
        if r == "leg":
            hi = y - 26
            if hi > 0 and nr[0] * side > -.5: return self.tone(interp(self.TONE, max(.40, min(.8, y / 60))) - self.marks(z, max(.44, min(.8, y / 60)), x, y, z) * .7, c, face, i, j, x, y, z, .5)
            fold = y % 5 < 1.1 and 8 < y < 18 and vnoise(x, y, z, 4, 3) > .42
            return self.tone(3.1 - .9 * max(0, 1 - y / 14) - (1.0 if fold else 0) + (.8 if nr[0] * side < -.5 else 0), c, face, i, j, x, y, z, .5)
        if r == "nose": return mul(self.ramp[0], .55) if sf and j == 1 and a in (3, 4) else T(2.0 if face == "top" else 2.4, .3)       # nostril high up
        if r == "muzzle" and sf and j in (0, 1): return T(2.6, .3)
        if r == "peg": return (228, 218, 190) if i % 2 == 0 else (150, 126, 100)
        if key == "skull" and sf:
            E = {(2, 2): (16, 11, 10), (3, 2): self.eye, (4, 2): mul(self.eye, 1.05), (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .8), (4, 3): mul(self.eye, .76)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 5 and 1 <= j <= 4 and not (a in (1, 5) and j in (1, 4)): return self.ramp[1]                                   # skin round the eye: just a shade darker than the head
            return T(2 if j < 2 else 2.8 if j < 7 else 3.6, .2)
        return super().texel(bone, c, face, i, j, rw, rh)
