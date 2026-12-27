"""InGen Genes, new dinosaur no. 78 - Dreadnoughtus. Few sharp blocks; head sculpted on its own in dread_head.py.
Identity: the fortress. A neck as deep as a door is high, half of the animal, that grows out of the shoulders without a step; chest wide and deep in front, back that falls to the hips, short tail with a strong root.
Small details: two broad breast plates under the skin, folds across the root of the neck, low humps on the first tail joints, hands without a claw, big curved claw on the first toe.
Against the Patagotitan and the Argentinosaurus: neck twice as thick for its length, tail a third shorter, chest wider than the hips, head high and arched instead of long and flat.
Measured on the skeletal of Dreadnoughtus by Scott Hartman (skeletaldrawing.com, only used to take measurements), 8 px of it = 1 model px.
Fact (Lacovara et al. 2014, Sci. Rep.): Santa Cruz, about 76 to 70 million years; thigh 1.91 m, upper arm 1.60 m, shoulder blade 1.74 m, a neck vertebra 1.13 m long; the first chevrons of the tail end in broad paddles, an anchor for muscle; the animal was still growing; name: fears nothing.
Disputed: length, 26 m in the first paper, 22.5 m in the skeletal by Hartman, used here because its thigh bone comes out at the 1.9 m of the fossil; mass, 59 t at first, 34 to 49 t in later work, 40 t used here.
Guess: head (only a piece of upper jaw known), hands, colours, that it put its flank between a hunter and the hunted."""
from kit67 import *
from skin import *
import diplo as K67
import argent as A19
import dread_head as HD
SP, HIP, SCALE, QUAD, LIKE = "dreadnoughtus", 39.0, 1.3, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 40; PITCH = 30
FY = [37.5]; ROOM = 34; LENS = 44
SHOW = ("walk", "bulwark", "swat"); LABEL = dict(bulwark="vira a muralha", swat="varre com a cauda", attack="pisada", crane="come da copa", drink="bebe", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 6, 12), ("minecraft:leather", 6, 11)], guide="desert",
    parts=dict(skull=1, jaw=2, tooth=2, spine=9, ribcage=7, pelvis=7, tail=9, forelimb=8, hindlimb=8, egg=1),
    java=["size(22.5, 5.6, 3.5, 0.95, 1.0)", "body(40000, 2.8, 36)", "egg(EggSize.MEDIUM, 20000, 0x3C4048, 0xD8D2C2)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 14, 9, Defense.STAND)", "strike(16, 38)", "famousFor(SourceType.BONE)", "cranes(3.82, 4.45, 8.96)", "treads()", "bulwarks()"],
    pt=("Dreadnoughtus", "Cretáceo Sup. · Herbívoro", "Não teme nada: põe o corpo entre o caçador e quem ele persegue, até você.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Dreadnoughtus", "Late Cretaceous · Herbivore", "Fears nothing: it puts its flank between a hunter and the hunted, even you.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(2.8, .62, .74, .10, .007, .6, 1.6, 9, WALK), run=(1.9, .72, .66, .12, .010, .8, 1.3, 11, WALK), t=2.3, w=6, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-112, 12.4, .6, .6, .6), t6=(-100, 20.9, 1.0, 1.0, 1.1), t5=(-84, 26.8, 1.5, 1.5, 1.8), t4=(-64, 28.4, 2.2, 2.4, 2.9), t3=(-45, 32.0, 3.8, 4.1, 4.6), t2=(-27, 36.0, 6.0, 6.4, 7.0), t1=(-10, 38.2, 8.0, 10.4, 10.0),
          h1=(3, 39.2, 10.8, 14.6, 13.0), b1=(18, 39.6, 16.6, 20.2, 16.2), b2=(33, 44.0, 19.8, 22.6, 16.6), b3=(45, 50.4, 20.0, 19.0, 13.4))
NK = dict(n0=(45.5, 53.6, 17.4, 14.6, 12.2), n1=(57, 65.4, 12.6, 12.4, 9.4), n2=(72, 80.2, 10.8, 10.6, 7.8), n3=(86.4, 95.3, 9.3, 9.1, 6.7), n4=(100.8, 107.6, 7.8, 7.7, 5.7), n5=(116, 118.0, 6.0, 5.8, 4.7), n6=(134.5, 125.8, 4.3, 4.5, 3.5))
PIV = dict(body=(0, 39), tail_1=(-10, 39), tail_2=(-27, 36.2), tail_3=(-45, 32.1), tail_4=(-64, 28.4), tail_5=(-84, 26.8), tail_6=(-100, 20.9),
           neck_1=(47, 55.0), neck_2=(57, 65.4), neck_3=(72, 80.2), neck_4=(86.4, 95.3), neck_5=(100.8, 107.6), neck_6=(116, 118.0), head=(137.6, 126.4))


def build(hip=HIP):
    m = D.Model(SP, 6.4, shadow=2.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8, tuck=True), **k})

    def ribs(bone, a, b):
        """the long thin ribs of the neck lie along its lower edge and show through the skin"""
        pz, py = PIV[bone]; A, B = np.array(S[a], float), np.array(S[b], float); L = np.linalg.norm((B - A)[:2]); d = (B - A)[:2] / L; U = np.array([-d[1], d[0]]); M_ = (A + B) / 2
        q = M_[:2] - U * M_[3] * .46 - (pz, py); return pair(f"{bone}_rib", (1, 2, L + 1), (M_[4] * .86 + .25, q[1], q[0]), (-math.degrees(math.atan2(d[1], d[0])), math.degrees(math.atan2(B[4] - A[4], L)) * 1, 0), "rib", -.05)

    def comb(bone, zs):
        """the tall spines of the vertebrae as soft humps on the midline, higher in the grown male"""
        out = []; Q = sorted(ST.values()); g = lambda n, z: interp([(k[0], k[n]) for k in Q], z); pz, py = PIV[bone]                 # noqa: E731
        for i, (z, h, L) in enumerate(zs):
            a = math.atan2(g(1, z + 3) + g(2, z + 3) - g(1, z - 3) - g(2, z - 3), 6); y = g(1, z) + g(2, z) - py
            out += [box(f"{bone}_comb{i}", (2, h + 1, L), (0, y + h / 2 - 1.3, z - pz), (-math.degrees(a) + 7, 0, 0), "comb"), box(f"pm_{bone}_comb{i}", (1, 1, L - 2), (0, y + h - .3, z - pz - .5), (-math.degrees(a) + 11, 0, 0), "comb")]
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=5, diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), *comb("body", ((27, 1, 7), (17, 1, 7), (7, 1, 7), (-3, 1, 7))), *pair("sternal", (9.6, 16, 9), (4.4, -.4, 49.6), (-12, 20, 0), "torso", .1)])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 3, o=(8 if not i else 1.4, 1), ob=11 if not i else 2, ot=5 if not i else 4.5 if i < 3 else 2.4, diag=1 if i < 2 else 0), *(ribs(f"neck_{i + 1}", f"n{i}", f"n{i + 1}") if i in (1, 2, 3, 4) else [])])
    a, b = PIV["neck_6"], PIV["head"]; HD.add(m, "neck_6", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0), *(comb("tail_1", ((-14, 2, 7), (-22, 2, 6))) if i == 1 else comb("tail_2", ((-31, 1, 6), (-38, 1, 5))) if i == 2 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    """a bare column: five hand bones side by side, no fingers, no nails"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 12.0, FY[0], 41.5), (12, 0, 0), [box(f"{p}_sh", (9, 22, 14), (k * .3, -5.8, -1.0), (0, 0, k * -3), "leg"), box(f"{p}_arm", (8, 8, 9), (0, -15.8, -.4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -18.6, 0), (-18, 0, 0), [box(f"{p}_elbow", (8, 6, 8), (0, -.6, -.4), (0, 0, 0), "leg", .06), box(f"{p}_fore", (7, 11, 7), (0, -7.0, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.0, 0), (6, 0, 0), [box(f"{p}_hand", (8, 7, 7), (0, -3.0, .2), (0, 0, 0), "foot"), box(f"{p}_pad", (9, 2, 8), (0, -5.7, .4), (0, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 10.2, hip - 1, 0), (-10, 0, 0), [box(f"{p}_th", (10, 22, 17), (k * .6, -4.6, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (9, 11, 12), (k * .1, -17.0, .6), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -21.6, 0), (16, 0, 0), [box(f"{p}_knee", (9, 6, 10), (0, -.4, .3), (0, 0, 0), "leg", .06), box(f"{p}_shank", (8, 9, 9), (0, -6.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-6, 0, 0), [box(f"{p}_sole", (9, 6, 11), (0, -2.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, h, L), (x * k, -5.4 + h / 2, 6.6), (12, k * yaw, 0), "hoof") for i, (x, yaw, L, h) in enumerate(((-3.0, 8, 6, 3), (.1, -4, 5, 2), (3.1, -14, 4, 2)))]])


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
    PART = dict(neck_1=.32, neck_2=.27, neck_3=.13, neck_4=.09, neck_5=.09, neck_6=.10)

    class Dread(H.Maker):
        held = 8                                                    # how far below the pose of the skeletal the neck is held at rest

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            a += self.held; h -= self.held
            return {**{n: [a * f, y * f, 0] for n, f in PART.items()}, "head": [h, hy, roll]}

        def gait(self, name):
            self.held = 15; out = super().gait(name); self.held = 8; return out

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
            # bulwark: it stands across, legs wide, neck high and bent to its left, where the hunter is; a call, then a stamp with the left fore foot (tick 56 of 80)
            brace = lambda y=0, p=0, a=(0, 0, 0): f(-.02 + y, p, fl=(.03 + a[0], a[1], a[2]), fr=(-.03, 0, 0), bl=(-.03, 0, 0), br=(.03, 0, 0))
            L = 1                                                       # a turn to the left: plus for the tail, minus for the neck
            self.put("bulwark", 4.0, keyed([(0, add(brace(), n(-13, 20, 34 * -L, 22 * -L), tl(7, 12 * L))), (.14, add(brace(-.006, -2), n(-19, 12, 38 * -L, 26 * -L), jaw(26), tl(9, -10 * L))), (.34, add(brace(-.006, -2), n(-18, 14, 24 * -L, 30 * -L), jaw(22), tl(9, 12 * L))), (.46, add(brace(), n(-14, 20, 30 * -L, 24 * -L), tl(6, -8 * L))),
                (.60, add(brace(0, -4, (.05, .14, 12)), n(-18, 18, 36 * -L, 24 * -L), jaw(6), tl(8, 8 * L))), (.70, add(brace(-.03, 2, (.02, 0, 0)), n(-6, 16, 38 * -L, 24 * -L), jaw(14), tl(3, 14 * L))), (.82, add(brace(-.01, 0), n(-12, 20, 36 * -L, 22 * -L), tl(7, -6 * L))), (1, add(brace(), n(-13, 20, 34 * -L, 22 * -L), tl(7, 12 * L)))]), 48)
            # swat: the tail, lifted and drawn back to the right, comes round to the left at the height of a hunter (tick 16)
            self.put("swat", 1.8, keyed([(0, add(brace(), n(-13, 20, 34 * -L, 22 * -L), tl(7, 12 * L))), (.26, add(brace(-.02, 1), n(-6, 16, 44 * -L, 26 * -L), jaw(10), tl(10, -66 * L))), (.36, add(brace(-.03, 1), n(-4, 16, 40 * -L, 24 * -L), jaw(16), tl(0, 10 * L))), (.45, add(brace(-.02, 0), n(-8, 18, 26 * -L, 20 * -L), jaw(18), tl(-4, 96 * L))), (.60, add(brace(), n(-10, 18, 28 * -L, 22 * -L), tl(0, 80 * L))), (1, add(brace(), n(-13, 20, 34 * -L, 22 * -L), tl(7, 12 * L)))]), 36, False)
            # crane: the neck lies level and straight; the game points it at each plant (DinoGeoModel), here only the head picks
            pick = keyed([(0, n(LEVEL - 8, 20)), (.16, add(n(LEVEL - 8, 16), jaw(22))), (.28, n(LEVEL - 8, 22)), (.40, n(LEVEL - 12, 14, 0, 4, 6)), (.52, n(LEVEL - 8, 20)), (1, n(LEVEL - 8, 20))])
            self.put("crane", 2.6, lambda t: add(f(-.012 - .004 * S(t), 1, fl=(.05, 0, 0), fr=(-.05, 0, 0)), pick(t), jaw(7 * up(S(5 * t))) if t > .5 else jaw(), tl(0, w, t)), 40)
            p = add(f(-.012, 1, fl=(.05, 0, 0), fr=(-.05, 0, 0)), n(LEVEL - 8, 20)); rot = {b: v for b, v in p.items() if "@" not in b}; pos = {b[:-4]: v for b, v in p.items() if b.endswith("@pos")}
            P_ = lambda b, c: sum(BA.corners(self.m, b, c, rot, pos).values()) / 8
            m_ = P_("head", next(c for c in self.m.parts["head"].cubes if c.key == "lip")); q = self.m.world("neck_1")[1]; g = SCALE / 16; dz, dy = -m_[2] + q[2], -m_[1] + q[1]
            print("cranes: neck base", round(-q[2] * g, 2), "ahead", round(-q[1] * g, 2), "up, reach", round(math.hypot(dz, dy) * g, 2), "slope", round(math.degrees(math.atan2(dy, dz)), 1))
    return Dread(sp)


LEVEL = 45.0                                                        # bends the neck of the skeletal down to the horizontal


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(A19.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (112, 98, 80)
    RAMP = {("forest", 1): [(24, 24, 28), (40, 40, 45), (72, 72, 76), (120, 119, 120), (164, 162, 158), (204, 201, 193), (230, 227, 218)],
            ("forest", 0): [(58, 54, 50), (78, 73, 68), (102, 96, 90), (128, 121, 113), (152, 144, 135), (180, 172, 161), (204, 196, 184)],
            ("desert", 1): [(74, 48, 32), (112, 72, 44), (150, 98, 58), (180, 126, 80), (206, 164, 118), (236, 222, 198), (248, 240, 224)],
            ("desert", 0): [(100, 80, 62), (128, 103, 80), (154, 126, 98), (174, 147, 118), (194, 172, 145), (220, 206, 184), (235, 226, 208)],
            ("arctic", 1): [(28, 31, 36), (42, 46, 53), (60, 65, 73), (86, 92, 101), (128, 134, 142), (206, 208, 206), (234, 235, 231)],
            ("arctic", 0): [(62, 64, 68), (80, 82, 87), (100, 103, 108), (122, 125, 130), (150, 153, 157), (200, 201, 199), (222, 222, 218)]}
    HEADC = {("forest", 1): ((40, 40, 45), (150, 104, 60)), ("forest", 0): ((78, 73, 68), (140, 104, 66)), ("desert", 1): ((96, 90, 84), (124, 82, 48)), ("desert", 0): ((116, 108, 100), (116, 82, 54)),
             ("arctic", 1): ((40, 43, 50), (166, 122, 78)), ("arctic", 0): ((78, 80, 85), (142, 108, 76))}
    THROAT = {("forest", 1): (40, 40, 45), ("forest", 0): (92, 86, 80), ("desert", 1): (236, 222, 198), ("desert", 0): (220, 206, 184), ("arctic", 1): (206, 208, 206), ("arctic", 0): (200, 201, 199)}

    def marks(self, s, v, x, y, z):
        """Three animals of Patagonia. forest: a black-necked swan (pale body with grey quills, black neck with a ragged edge, white line through the eye);
        desert: a guanaco (rust back, white belly with a clean edge, grey face); tundra: a Magellanic penguin (dark back, white below, two dark bands across the throat)"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 5, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        up = max(0.0, z - 50)                                                                    # how far up the neck, along z
        if self.v == "forest":
            e = 62 - 16 * (v - .5) + 7 * (n - .5) + 5 * (b - .5)                                 # the black of the neck ends on the shoulder in tongues
            if z > e: return to(.7 + .9 * n * (v > .5), 1.0 if m else .8)
            q = (z * .9 + 16 * v + 2 * n) % 7.5                                                  # rows of soft grey crescents like covert feathers, denser towards the back
            t0 = 5.7 - 2.2 * max(0, v - .5) - (1.5 * (.3 + v) if q < 1.3 and v > .25 else 0)
            if z < -30: t0 -= 1.4 * min(1, (-30 - z) / 40)
            return to(t0, 1.0 if m else .8)
        if self.v == "desert":
            edge = .40 + .05 * (n - .5) + .05 * math.sin(s / 9.0) - (.06 if z > 50 else 0)
            if v < edge: return to(6.0 - .5 * (b < .3), .95 if m else .8)
            if v < edge + .06: return to(3.9, .8)
            return to(2.2 - .9 * max(0, v - .72) / .28 + .7 * (n - .5) + (.5 if vnoise(x, y, z, 2, 7) > .7 else 0), .9)
        white = v < .46 + .05 * (n - .5) + (.10 if z > 56 else 0) - (.14 if z < -14 else 0)
        for a, w in ((60, 6.5), (76, 5.0)):                                                      # the two bands cross the front of the neck and run up into the dark
            if abs(z - a - 16 * (v - .2)) < w * .5 + 1.2 * (n - .5): return to(.9, 1.0 if m else .7)
        if z < 50 and .30 < v < .37 and z > -8: return to(1.0, .9 if m else .6)                   # the line along the flank
        return to(5.8 - .4 * (b < .25) if white else 1.3 + .9 * n, 1.0 if m else .85)

    def face(self, c, x, y, z, v):
        """the pattern on the head: takes the finished tone and lays the marks of the face over it"""
        r = self.ramp; m = self.male; n = vnoise(x, y, z, 4, 4)
        if self.v == "forest":                                                                   # black, a white line from the brow to the nape, dark red flush on the snout of the male
            c = mix(c, r[0 if m else 1], .78)
            if x > 3 and z < 9 and abs(y - 7.4 - .12 * (z - 4)) < 1.1: return mix(c, r[6], .85)
            return mix(c, (104, 50, 44), .38 if m else .15) if z > 17 and v > .45 else c
        if self.v == "desert": return mix(c, self.HEADC[("desert", int(m))][0], .62) if v > .34 and z > -3 else mix(c, r[6], .5) if v < .34 else c
        if v < .30 and z < 17: return mix(c, r[6], .75)                                          # white throat, and a white line from the brow round the cheek
        if (abs(math.hypot(z - 5, y - 1.5) - 8.6) < 1.0) and z < 9: return mix(c, r[6 if m else 5], .8)
        return mix(c, r[0 if m else 1], .72)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and bone in ("head", "jaw") or r == "tongue" or r == "hlid": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west")
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r == "comb":
            t = 2.0 - self.marks(z, .95, x, y, z); return mul(T(max(.4, min(6, t)), .3), 1.08 if face == "top" else .86 if j == rh - 1 else .97)
        if r == "rib": s, v = self.spine(bone, y, z); return mul(T(max(.5, interp(self.TONE, .34) - self.marks(s, .34, x, y, z)), .3), 1.05 if face != "bottom" else .9)
        if key.startswith("sternal") or key == "breast_b" and z > 48: return mul(T(interp(self.TONE, .2) - self.marks(z, .2, x, y, z), .4), max(.74, min(.95, .8 + .012 * (y - 34) - .006 * abs(x))))
        if r == "torso" and abs(x) > 7 and z > 38:                                              # the bevels of the shoulder carry the pattern on
            s, v = self.spine(bone, y, z); v = max(.02, min(1, v)); return mul(T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(z, v, x, y, z)), .84 + .16 * min(1, v / .45))
        if r in ("leg", "foot") and self.v != "desert" and (self.v == "arctic" or y < 20 + 5 * vnoise(x, y, z, 4, 9)): return T((1.0 if self.male else 2.0) + (.5 if nr[0] * side < -.5 else 0) - .4 * (y % 5 < 1.1 and 8 < y < 18), .4)
        t = super().texel(bone, c, face, i, j, rw, rh)
        if r == "torso" and bone == "body" and face != "bottom":                                # the low edges of the flank lie in the shade of the body, or they flash white between the plates
            s, v = self.spine(bone, y, z); return mul(t, .74 + .26 * max(0, min(1, v / .45)))
        return t
