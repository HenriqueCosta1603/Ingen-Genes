"""InGen Genes, new dinosaur no. 19 - Argentinosaurus. Few sharp blocks.
Identity: the giant. Thick deep neck that grows out of the chest without a step, shoulders far above the hips, wide barrel on legs set wide apart, tail short for the body.
Small details: broad square snout with peg teeth only in front, hands without a single claw or nail (titanosaurs walked on the bare ends of the hand bones), two rows of low bony knobs along the back.
Against the Mamenchisaurus: neck half as long for its body and twice as thick, snout wide, no thumb claw, no knob on the tail; against the Brachiosaurus: no arch on the nose, wide stance.
Only back vertebrae, sacrum, a rib, a thigh and a calf bone are known (Bonaparte & Coria 1993), so the shape is measured on its close relative Futalognkosaurus, skeletal silhouette by Scott Hartman (PhyloPic, CC BY-NC-SA 3.0; only measured), 7 px of it = 1 model px, brought to 33 m.
Fact: thigh bone about 2.5 m, one back vertebra 1.59 m high, 65 to 80 t; it could hardly walk faster than 2 m/s (Sellers et al. 2013, PLoS ONE); eggs of titanosaurs held about a litre, hatchlings under 1 m.
Disputed: length (30 to 35 m or more) and mass; whether this one had bones in the skin (its relative Mendozasaurus did).
Guess: head, neck and tail (from relatives), colours, herds, how the ground shakes under it."""
from kit67 import *
from skin import *
import diplo as K67
SP, HIP, SCALE, QUAD, LIKE = "argentinosaurus", 42.0, 1.7, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = 40
FY = [47.0]; ROOM = 34; LENS = 44
SHOW = ("walk", "attack", "crane", "run", "display", "idle"); LABEL = dict(attack="pisada", crane="come da copa", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 8, 14), ("minecraft:leather", 6, 12)], guide="desert",
    parts=dict(skull=1, jaw=1, tooth=3, spine=12, ribcage=6, pelvis=6, tail=3, forelimb=3, hindlimb=8, egg=2),
    java=["size(33.0, 8.4, 4.4, 0.95, 1.0)", "body(73000, 2.4, 40)", "egg(EggSize.MEDIUM, 21000, 0xCBB48E, 0x8E6A48)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 15, 8, Defense.STAND)", "strike(17, 40)", "famousFor(SourceType.BONE)", "cranes(4.68, 6.5, 11.96)", "treads()"],
    pt=("Argentinossauro", "Cretáceo Sup. · Herbívoro", "Um dos maiores animais que já andaram na Terra. O chão treme a cada passo e os pequenos saem da frente.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Argentinosaurus", "Late Cretaceous · Herbivore", "One of the largest animals that ever walked. The ground shakes at each step and small ones make way.\n\nDNA: Desert. Fossil bones are 3x more likely to be his."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(3.0, .62, .74, .10, .007, .6, 1.4, 9, WALK), run=(2.0, .72, .66, .12, .010, .8, 1.2, 11, WALK), t=2.3, w=5, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-138, 20.5, .9, .9, .9), t6=(-112, 33.0, 1.4, 1.4, 1.3), t5=(-88, 37.0, 2.2, 2.2, 2.0), t4=(-64, 34.8, 3.8, 3.8, 3.3), t3=(-44, 36.9, 6.0, 6.0, 5.0), t2=(-26, 40.5, 8.7, 8.7, 7.4), t1=(-10, 42.8, 11.2, 12.0, 10.0),
          h1=(4, 42.6, 16.0, 17.2, 13.0), b1=(18, 45.4, 19.4, 20.6, 14.6), b2=(32, 50.6, 21.6, 21.8, 14.2), b3=(42, 57.4, 21.2, 17.0, 11.4))
NK = dict(n0=(42, 59.6, 19.0, 17.6, 10.4), n1=(57, 74.4, 14.4, 14.6, 8.8), n2=(71, 88.0, 12.4, 12.6, 7.4), n3=(85, 102.8, 10.4, 10.6, 6.2), n4=(99, 116.6, 8.4, 8.6, 5.2), n5=(112, 127.4, 6.4, 6.6, 4.4), n6=(126, 136.4, 4.8, 5.0, 3.6))
PIV = dict(body=(0, 42), tail_1=(-10, 43), tail_2=(-26, 40.6), tail_3=(-44, 37), tail_4=(-64, 34.9), tail_5=(-88, 37), tail_6=(-112, 33),
           neck_1=(44, 61), neck_2=(57, 74.4), neck_3=(71, 88), neck_4=(85, 102.8), neck_5=(99, 116.6), neck_6=(112, 127.4), head=(126, 137.2))


def build(hip=HIP):
    m = D.Model(SP, 6.4, shadow=2.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8), **k})

    def ribs(bone, a, b):
        """the long thin ribs of the neck lie along its lower edge and show through the skin"""
        pz, py = PIV[bone]; A, B = np.array(S[a], float), np.array(S[b], float); L = np.linalg.norm((B - A)[:2]); d = (B - A)[:2] / L; U = np.array([-d[1], d[0]]); M_ = (A + B) / 2
        q = M_[:2] - U * M_[3] * .46 - (pz, py); return pair(f"{bone}_rib", (1, 2, L + 1), (M_[4] * .86 + .25, q[1], q[0]), (-math.degrees(math.atan2(d[1], d[0])), math.degrees(math.atan2(B[4] - A[4], L)) * 1, 0), "rib", -.05)

    def knobs():
        """low bones in the skin, two rows beside the ridge of the back, large and small by turns"""
        out = []
        Q = sorted(S[q] for q in ("t1", "h1", "b1", "b2", "b3")); g = lambda n, z: interp([(k[0], k[n]) for k in Q], z)              # noqa: E731
        for i, z in enumerate((-6, 3, 12, 21, 30)):
            a = math.atan2(g(1, z + 3) - g(1, z - 3), 6); up = g(2, z) + .1; w, h, L = (4, 3, 5) if i % 2 == 0 else (3, 3, 3)
            out += pair(f"knob{i}", (w, h, L), (g(4, z) * .40, g(1, z) + up * math.cos(a) - PIV["body"][1], z - up * math.sin(a)), (-math.degrees(a), 0, -14), "scute", 0)
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=5, diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), *knobs()])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 3, o=(8 if not i else 1.4, 1), ob=11 if not i else 2, ot=5 if not i else 4.5 if i < 3 else 2.4, diag=1 if i < 2 else 0), *(ribs(f"neck_{i + 1}", f"n{i}", f"n{i + 1}") if i in (1, 2, 3, 4) else [])])
    bone("head", "neck_6", [
        box("skull", (8, 8, 7), (0, .6, 2.4), (0, 0, 0), "skull"), box("occiput", (7, 7, 3), (0, .0, -1.8), (-14, 0, 0), "skull"),
        *pair("brow", (1, 1, 4), (3.8, 3.5, 3.0), (6, 0, 0), "brow"),
        box("nose", (6, 4, 7), (0, 1.0, 7.0), (22, 0, 0), "nose"), box("snout", (7, 5, 5), (0, -1.1, 7.8), (4, 0, 0), "snout"), box("muzzle", (8, 4, 3), (0, -1.7, 11.0), (6, 0, 0), "muzzle"),
        box("teeth", (7, 1, 3), (0, -4.2, 10.6), (9, 0, 0), "peg", -.05)], (7, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.15 * k, 1.6, 2.9), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.8, 2.6), (0, 0, 0), [box("jaw", (7, 3, 6), (0, -1.5, 2.4), (6, 0, 0), "jaw"), box("jawfront", (7, 2, 5), (0, -2.3, 7.2), (6, 0, 0), "jaw"), box("tongue", (4, 1, 6), (0, -.6, 4.6), (6, 0, 0), "tongue")])
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    """a bare column: five hand bones side by side, no fingers, no nails"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 11.6, FY[0], 42), (12, 0, 0), [box(f"{p}_sh", (10, 26, 16), (k * .2, -8.6, -1.0), (0, 0, k * -3), "leg"), box(f"{p}_arm", (9, 9, 11), (0, -19.6, -.4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -22.4, 0), (-18, 0, 0), [box(f"{p}_fore", (8, 19, 9), (0, -7.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -16.6, 0), (6, 0, 0), [box(f"{p}_hand", (9, 8, 8), (0, -3.4, .2), (0, 0, 0), "foot"), box(f"{p}_pad", (10, 2, 9), (0, -6.5, .4), (0, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 10.6, hip - 2, -1), (-10, 0, 0), [box(f"{p}_th", (11, 23, 20), (k * .6, -4.4, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (10, 11, 13), (k * .1, -17.0, .6), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -21, 0), (16, 0, 0), [box(f"{p}_shank", (9, 16, 10), (0, -6.2, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.6, 0), (-6, 0, 0), [box(f"{p}_sole", (10, 6, 12), (0, -2.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (3, 2, L), (x * k, -4.7, 6.8), (8, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-3.4, 6, 4), (.1, -4, 4), (3.6, -14, 3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """the neck bends mostly at its base and behind the head; walking it is carried low, on the lookout as high as in the skeletal"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    PART = dict(neck_1=.38, neck_2=.26, neck_3=.11, neck_4=.07, neck_5=.08, neck_6=.10)

    class Argen(H.Maker):
        held = 14                                                   # how far below the pose of the skeletal the neck is held at rest

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            a += self.held; h -= self.held
            return {**{n: [a * f, y * f, 0] for n, f in PART.items()}, "head": [h, hy, roll]}

        def gait(self, name):
            self.held = 24; out = super().gait(name); self.held = 14; return out

        def attack(self):
            """rises on its hind legs as far as such a weight can, one fore foot high, and lets it all fall"""
            f, n, tl = self.stand, self.neck, self.tail
            up = add(f(-.02, -6, fl=(.02, .10, 6), fr=(.08, .30, 14)), n(-22, 14), jaw(14), tl(8)); down = add(f(-.05, 3, fl=(.06, 0, 0), fr=(.12, 0, 0)), n(10, 2), jaw(6), tl(-4))
            self.put("attack", 1.9, keyed([(0, f()), (.14, add(f(-.04, 2), n(6, 2), tl(-3))), (.34, up), (.40, up), (.85 / 1.9, down), (.62, add(f(-.05, 2, fl=(.06, 0, 0), fr=(.12, 0, 0)), n(6, 2))), (.80, add(f(-.02, 0, fr=(.06, .05, 8)), n(0, 0))), (1, f())]), 34, False)
            self.hit = .85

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
    return Argen(sp)


LEVEL = 50.6                                                        # bends the neck of the skeletal down to the horizontal


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(K67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(44, 36, 34), (66, 53, 48), (92, 75, 66), (118, 99, 86), (146, 126, 109), (190, 172, 148), (218, 203, 178)],
            ("forest", 0): [(66, 60, 56), (85, 78, 72), (105, 97, 89), (124, 115, 105), (145, 135, 123), (180, 169, 153), (204, 194, 177)],
            ("desert", 1): [(74, 50, 36), (110, 74, 50), (156, 108, 70), (186, 138, 94), (206, 166, 122), (232, 208, 172), (243, 227, 200)],
            ("desert", 0): [(112, 92, 74), (134, 112, 91), (158, 135, 111), (177, 154, 129), (194, 173, 148), (216, 199, 176), (229, 215, 195)],
            ("arctic", 1): [(48, 54, 62), (68, 76, 86), (93, 103, 113), (119, 130, 139), (148, 158, 165), (202, 207, 207), (227, 230, 228)],
            ("arctic", 0): [(86, 86, 86), (105, 105, 105), (126, 126, 125), (145, 145, 143), (166, 166, 163), (197, 196, 191), (217, 216, 210)]}
    # skin of the bony knobs, eye
    HEADC = {("forest", 1): ((150, 134, 112), (214, 160, 70)), ("forest", 0): ((132, 122, 108), (170, 134, 80)), ("desert", 1): ((206, 182, 146), (96, 142, 104)), ("desert", 0): ((186, 168, 142), (118, 128, 88)),
             ("arctic", 1): ((168, 172, 172), (222, 184, 92)), ("arctic", 0): ((152, 152, 149), (168, 148, 100))}
    # throat of the grown animal, only a flush in the female
    THROAT = {("forest", 1): (176, 92, 72), ("forest", 0): (166, 142, 122), ("desert", 1): (196, 104, 64), ("desert", 0): (204, 172, 142), ("arctic", 1): (112, 142, 168), ("arctic", 0): (180, 182, 182)}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.THROAT[(self.v, int(self.male))]

    def marks(self, s, v, x, y, z):
        """forest: thin pale lines down the flank, as on a kudu; desert: dark mantle that ends in a darker band, as on a gazelle; tundra: dark blots that melt together on the back"""
        n = vnoise(x, y, z, 8, 1); k = 1.0 if self.male else .5
        if self.v == "forest":
            w = (s + 4 * (n - .5)) % 13
            return -1.9 * k if .30 < v < .86 + .1 * n and w < 1.5 and vnoise(x, y, z, 5, 3) > .30 else .5 * k if v > .7 else 0
        if self.v == "desert":
            edge = .52 + .10 * (n - .5) + .03 * math.sin(s / 6.0)
            return (1.9 * k if v < edge + .13 else .8 * k) if v > edge else -.6 * k if v > edge - .12 else 0
        b = vnoise(x, y, z, 6, 5); return 1.6 * k if b > .80 - .42 * v and v > .30 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key; sf = face in ("east", "west"); (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "neck" and bone in ("neck_4", "neck_5", "neck_6"):                                    # flush under the upper throat
            s, v = self.spine(bone, y, z); f = dict(neck_4=.35, neck_5=.8, neck_6=1.0)[bone] * (1 if self.male else .5)
            if v < .30 and vnoise(x, y, z, 4, 6) < f: return mul(mix(self.ramp[5], self.X, .85 if v < .2 else .6), 1.04 if (i // 2 + j // 2) % 2 else .96)
        if r == "neck" and face in ("front", "back", "north", "south"):                                          # rims of the plates: skin colour, not belly
            s, v = self.spine(bone, y, z); v = max(.46, min(1, v)); return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z) + .3)
        if r == "torso" or r == "tail" and bone in ("tail_1", "tail_2"):                                # by the true direction of the face: the bevels below lie upside down
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if r == "torso" and z > 38 and abs(x) > 7 and v < .5: return T(3, .3)
            if v < .42 and nr[1] > .6: v = .42
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(z, v, x, y, z))
        if r == "rib": s, v = self.spine(bone, y, z); return T(3.9 if face != "bottom" else 4.6, .3) if (int(s) % 9) else T(2.8, .2)
        if r == "scute": return mul(self.ridge, 1.10 if face == "top" and 0 < i < rw - 1 and 0 < j < rh - 1 else .94 if face == "top" else .78 if j == rh - 1 else .88)
        if r == "foot" and bone[0] == "f" and sf | (face in ("front", "north")) and key.endswith("hand"): return T(3 if i % 3 else 2, 0)     # the hand bones show as ridges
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
