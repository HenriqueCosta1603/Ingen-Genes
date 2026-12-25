"""InGen Genes, new dinosaur no. 49 - Shunosaurus. Few sharp blocks; head sculpted on its own in shuno_head.py.
Identity: the sauropod with a club. Small and low, neck short for a sauropod, tail long and strong, at its end a bony club with two spikes in a row on top.
Small details: high spines of the vertebrae show as a low crest of humps over the hips, highest there; dewlap under the short throat; one thumb claw turned aside, three claws on the hind foot.
Against the Camarasaurus: half as heavy, low long head, longer tail; against the Mamenchisaurus: a neck a third as long; against the diplodocids: no whip but a club.
Measured on the outline by Scott Hartman (phylopic.org, only used to take measurements) with 13.02 px of it = 1 model px, proportions of the legs from the skeleton T5402 in Zhang 1988 (fig. 57).
Fact: lower Shaximiao Formation, Sichuan, China, about 160 million years. 9.5 m and 3 t (Paul 2010). About twenty skeletons, 90 % of the bones of the Dashanpu quarry: it lived in numbers. Two rows of teeth that shear past each other,
coarse food (Chatterjee & Zheng 2002). Club of the last vertebrae grown together, two cones of bone about 5 cm long on it (Dong, Peng & Huang 1989). Polished stones found in its belly (Australian Museum).
Disputed: whether stones in the belly helped to grind the food of sauropods (Wings & Sander 2007 doubt it).
Guess: that rivals hit each other's flank with the club, as an ankylosaur did (Arbour et al. 2022), the horn that makes the cones longer, the colours."""
from kit67 import *
from skin import *
import diplo as K67
import argent as A19
import shuno_head as HD
SP, HIP, SCALE, QUAD, LIKE = "shunosaurus", 33.0, .9, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 34; PITCH = 24
FY = [28.0]; ROOM = 24; LENS = 44
SHOW = ("walk", "attack", "gulp"); LABEL = dict(attack="golpe de clava", gulp="engole pedra", headbutt="duelo de caudas", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["forest"], drops=[("minecraft:bone", 4, 7), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=4, jaw=4, tooth=6, spine=8, ribcage=5, pelvis=4, tail=9, forelimb=5, hindlimb=5, egg=2),
    java=["size(9.5, 3.4, 2.0, 0.8, 0.8)", "body(3000, 5.5, 18)", "egg(EggSize.MEDIUM, 13000, 0x9A4A26, 0x2A2020)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 20, Defense.STAND)", "strike(10, 26)", "famousFor(SourceType.BONE)", "sweeps()", "duels()", "grinds()"],
    pt=("Shunossauro", "Jurássico Médio · Herbívoro", "Tem uma clava com espinhos na cauda, e os rivais duelam com ela. Engole pedras para moer a comida.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Shunosaurus", "Middle Jurassic · Herbivore", "Its tail ends in a spiked club, and rivals duel with it. Swallows stones to grind its food.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.55, .60, .71, .12, .008, .7, 2.0, 11, WALK), run=(.95, .72, .60, .15, .014, 1.0, 1.6, 15, WALK), t=1.6, w=8, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-74.5, 27.6, 1.1, 1.1, 1.0), t6=(-66, 28.0, 1.4, 1.4, 1.3), t5=(-55, 28.9, 1.8, 1.9, 1.7), t4=(-42.5, 29.8, 2.6, 2.8, 2.4), t3=(-29.5, 32.0, 4.1, 4.2, 3.6), t2=(-17, 34.4, 6.0, 6.2, 5.0), t1=(-6, 35.0, 7.4, 8.6, 6.8),
          h1=(4, 35.0, 9.2, 13.0, 8.2), b1=(14, 35.6, 10.6, 15.6, 9.5), b2=(25.5, 36.8, 10.8, 15.4, 9.3), b3=(35.0, 39.2, 9.0, 12.4, 7.5))
NK = dict(n0=(39.5, 41.2, 7.6, 9.6, 6.0), n1=(47.2, 44.2, 6.2, 6.8, 4.6), n2=(54, 47.0, 5.5, 5.9, 3.8), n3=(60.6, 50.6, 4.8, 5.1, 3.2), n4=(66.6, 54.5, 4.2, 4.4, 2.7), n5=(71.2, 56.8, 3.6, 3.8, 2.35), n6=(75.6, 57.2, 2.9, 3.3, 2.1))
PIV = dict(body=(0, 33), tail_1=(-6, 35.2), tail_2=(-17, 34.5), tail_3=(-29.5, 32.1), tail_4=(-42.5, 29.8), tail_5=(-55, 28.9), tail_6=(-66, 28.0),
           neck_1=(38.6, 40.8), neck_2=(47.2, 44.2), neck_3=(54, 47.0), neck_4=(60.6, 50.6), neck_5=(66.6, 54.5), neck_6=(71.2, 56.8), head=(76.2, 57.3))


def build(hip=HIP):
    m = D.Model(SP, 6.4, shadow=2.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8, tuck=True), **k})

    def ribs(bone, a, b):
        """the long thin ribs of the neck lie along its lower edge and show through the skin"""
        pz, py = PIV[bone]; A, B = np.array(S[a], float), np.array(S[b], float); L = np.linalg.norm((B - A)[:2]); d = (B - A)[:2] / L; U = np.array([-d[1], d[0]]); M_ = (A + B) / 2
        q = M_[:2] - U * M_[3] * .46 - (pz, py); return pair(f"{bone}_rib", (1, 2, L + 1), (M_[4] * .86 + .05, q[1], q[0]), (-math.degrees(math.atan2(d[1], d[0])), math.degrees(math.atan2(B[4] - A[4], L)) * 1, 0), "rib", -.05)

    def crest(bone, zs):
        """spines of the vertebrae: one row of low humps, highest over the hips, a little higher in the grown male"""
        out = []; Q = sorted(ST.values()); g = lambda n, z: interp([(k[0], k[n]) for k in Q], z); pz, py = PIV[bone]                 # noqa: E731
        for i, (z, h, L) in enumerate(zs):
            a = math.atan2(g(1, z + 2) + g(2, z + 2) - g(1, z - 2) - g(2, z - 2), 4); yy = g(1, z) + g(2, z) - py; e = (-math.degrees(a) + 6, 0, 0)
            out += [box(f"{bone}_crest{i}", (2, h + 2, L), (0, yy + h / 2 - 1.2, z - pz), e, "comb"), box(f"pm_{bone}_crest{i}", (1, 1, L - 1), (0, yy + h + .2, z - pz - .4), e, "comb")]
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=5, diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), box("body_keel", (9, 12, 8), (0, -3.2, 35.4), (24, 0, 0), "torso"), *crest("body", ((30.5, 1, 6), (23.5, 1, 6), (16.5, 1, 6), (9.5, 2, 6), (2.5, 2, 6)))])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 3, o=(8 if not i else 1.4, 1), ob=11 if not i else 2, ot=5 if not i else 4.5 if i < 3 else 2.4, diag=1 if i < 2 else 0), *(ribs(f"neck_{i + 1}", f"n{i}", f"n{i + 1}") if i in (1, 2, 3, 4) else [])])
    a, b = PIV["neck_6"], PIV["head"]; HD.add(m, "neck_6", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    zs = {1: ((-9.5, 2, 5), (-15, 2, 4)), 2: ((-20.5, 2, 4), (-26, 1, 4)), 3: ((-32, 1, 4), (-38, 1, 3))}
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0), *(crest(f"tail_{i}", zs[i]) if i in zs else []), *(club() if i == 6 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def club():
    """the last vertebrae grown together, swollen and flattened a little, two cones one behind the other on top"""
    z = -76.4 - PIV["tail_6"][0]; y = 27.4 - PIV["tail_6"][1]
    return [box("club", (4, 4, 7), (0, y, z), (0, 0, 0), "club"), *pair("clubside", (2, 3, 5), (2.2, y - .1, z - .3), (0, 0, 12), "club"), box("clubend", (3, 3, 2), (0, y - .1, z - 4.0), (0, 0, 0), "club", .03),
            *[q for n, (dz, h) in enumerate(((1.6, 0), (-1.9, .2))) for q in (box(f"cone{n}", (2, 2, 2), (0, y + 2.5, z + dz), (-14, 0, 0), "cone"), box(f"tip{n}", (1, 2, 1), (0, y + 4.1 + h, z + dz - .35), (-14, 0, 0), "conetip"))]]


def fore(m, s, k):
    """slender arm; the hand a tube of five bones with one nail, the claw of the thumb, turned aside to the body"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.9, FY[0], 33.0), (12, 0, 0), [box(f"{p}_sh", (6, 15, 9), (k * .2, -3.4, -.8), (0, 0, k * -3), "leg"), box(f"{p}_arm", (5, 6, 6), (0, -11.4, -.4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -14.2, 0), (-20, 0, 0), [box(f"{p}_elbow", (5, 4, 6), (0, -.4, -.4), (0, 0, 0), "leg", .06), box(f"{p}_fore", (4, 8, 5), (0, -5.0, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -8.7, 0), (8, 0, 0), [box(f"{p}_hand", (5, 5, 5), (0, -2.2, .2), (0, 0, 0), "foot"), box(f"{p}_pad", (6, 2, 6), (0, -4.4, .3), (0, 0, 0), "foot"),
        box(f"{p}_thumb", (2, 2, 4), (-k * 2.9, -3.6, 2.4), (22, k * 30, 0), "hoof")])


def hind(m, s, k, hip):
    """the hind leg is the longer and heavier one"""
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.1, hip - 1, -1), (-12, 0, 0), [box(f"{p}_th", (7, 18, 13), (k * .6, -3.6, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (6, 8, 9), (k * .1, -12.9, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -16.9, 0), (19, 0, 0), [box(f"{p}_knee", (6, 5, 7), (0, -.4, .3), (0, 0, 0), "leg", .06), box(f"{p}_shank", (5, 10, 6), (0, -6.0, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.7, 0), (-7, 0, 0), [box(f"{p}_sole", (6, 5, 8), (0, -2.5, .3), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 2, L), (x * k, -4.0, 4.6), (10, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-1.9, 8, 4), (.2, -6, 3), (2.2, -18, 3)))]])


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
    PART = dict(neck_1=.30, neck_2=.22, neck_3=.16, neck_4=.12, neck_5=.10, neck_6=.10)

    class Shuno(H.Maker):
        held = 12                                                   # how far below the outline the neck is held at rest

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            a += self.held; h -= self.held
            return {**{n: [a * f, y * f, 0] for n, f in PART.items()}, "head": [h, hy, roll]}

        def tail(self, x=0, y=0, t=None, lag=.07):
            """a strong tail: bends most in its front half, the club follows late"""
            w = (.20, .22, .20, .16, .12, .10); return {n: [x * k, (y if t is None else y * 2 * S(t - lag * i)) * k, 0] for i, (n, k) in enumerate(zip(self.tails, w))}

        def gait(self, name):
            self.held = 20; out = super().gait(name); self.held = 12; return out

        def attack(self):
            """rump to the enemy: winds the tail up to its right, then the club comes round at the height of a hunter's knees and flies on to the left"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.5; low = lambda c=-.07: f(c, -2, fl=(.06, 0, 0), fr=(-.03, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); back = n(-4, 6, 60, 26)      # noqa: E731
            k = [(0, f()), (.13, add(low(-.05), body(0, 4), n(-2, 4, 40, 18), tl(4, -60))), (.21, add(low(), body(0, 8), back, tl(6, -104))),
                 (.333, add(low(-.08), body(0, -2), back, tl(-9, 6))), (.42, add(low(), body(0, -9), back, tl(-7, 104))),                                       # tick 10: straight behind it, lowest and fastest here
                 (.55, add(low(-.05), body(0, -7), n(-2, 4, 40, 18), tl(2, 78))), (.78, add(f(-.02, 0), n(0, 0, 10, 4), tl(4, -14))), (1, f())]
            self.put("attack", T, keyed(k), 60, False); self.hit = .333 * T

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; up = lambda x: max(0.0, x); t0 = self.c["t"]
            # threat: rump to the enemy, looks back over its shoulder, club raised and swinging
            self.put("display", 2.8, lambda t: add(f(-.03 + .006 * S(2 * t), -2, fl=(.05, 0, 0), fr=(-.03, 0, 0)), body(0, -3 * S(t)), n(-8, 8, 62 + 5 * S(t + .2), 26), jaw(8 * up(S(3 * t))), tl(11, 52, t)), 48)
            # duel: beside the rival, head to tail with it; the club swings out and thuds against the flank on its left
            a = lambda y, b, c=-.03: add(f(c, 0, fl=(-.04, 0, 0), fr=(.05, 0, 0), bl=(.04, 0, 0), br=(-.04, 0, 0)), body(0, b, b * .4), n(-6, 6, -26, -10), tl(5, y))                       # noqa: E731
            self.put("headbutt", 2.0, keyed([(0, a(0, 0)), (.20, a(-52, 6)), (.30, a(-60, 7, -.04)), (.425, a(82, -8, -.04)), (.48, a(70, -6)), (.70, a(20, -1)), (1, a(0, 0))]), 60, False)
            # gulp: picks a pebble from the ground, lifts it as high as the neck goes and swallows it in two jerks
            base = f(-.05, 2, fl=(.06, 0, 0), fr=(-.06, 0, 0)); dn = self.reach(base, 52); hi = lambda d=0, e=0: n(-26 + d, -22 + e)                                                    # noqa: E731
            pick = keyed([(0, f()), (.14, add(base, dn, jaw(3))), (.20, add(base, dn, jaw(16))), (.26, add(base, dn, jaw(4))), (.31, add(base, dn, {"head": [3, 6, 0]}, jaw(3))),
                          (.50, add(f(-.01, -2), hi(), jaw(9))), (.57, add(f(-.01, -2), hi(7, 10), jaw(2))), (.63, add(f(-.01, -2), hi(-2, -4), jaw(7))), (.70, add(f(-.01, -2), hi(8, 11), jaw(1))), (.80, add(f(-.01, -1), hi(6, 8), jaw(1))), (1, f())])
            self.put("gulp", 5.0, lambda t: add(pick(t), tl(0, w, t)), 100, False)
    return Shuno(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(A19.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (92, 84, 74)
    RAMP = {("forest", 1): [(27, 21, 22), (46, 32, 29), (96, 48, 30), (146, 72, 38), (182, 102, 54), (212, 158, 100), (236, 214, 180)],
            ("forest", 0): [(48, 41, 39), (68, 56, 50), (100, 74, 58), (130, 94, 70), (154, 116, 86), (186, 154, 118), (212, 192, 162)],
            ("desert", 1): [(38, 30, 27), (68, 52, 42), (120, 90, 64), (164, 128, 90), (190, 156, 115), (222, 200, 165), (242, 231, 210)],
            ("desert", 0): [(68, 59, 52), (92, 79, 68), (128, 108, 88), (156, 134, 109), (174, 153, 127), (203, 187, 163), (222, 211, 193)],
            ("arctic", 1): [(38, 33, 36), (57, 48, 49), (84, 67, 58), (150, 100, 50), (188, 132, 64), (212, 168, 104), (230, 206, 166)],
            ("arctic", 0): [(66, 61, 61), (84, 77, 75), (106, 95, 87), (138, 115, 88), (160, 136, 104), (186, 166, 135), (206, 192, 168)]}
    HEADC = {("forest", 1): ((58, 38, 32), (206, 150, 72)), ("forest", 0): ((86, 70, 60), (170, 130, 78)), ("desert", 1): ((76, 58, 46), (204, 152, 76)), ("desert", 0): ((104, 88, 74), (172, 138, 86)),
             ("arctic", 1): ((66, 74, 84), (196, 150, 84)), ("arctic", 0): ((92, 94, 98), (164, 138, 94))}
    THROAT = {k: v[2] for k, v in RAMP.items()}
    BONY = {"forest": ((120, 104, 88), (206, 192, 164)), "desert": ((128, 112, 92), (214, 202, 176)), "arctic": ((104, 102, 102), (196, 190, 178))}

    def marks(self, s, v, x, y, z):
        """forest: a red panda (russet, black below and on the legs, ringed tail, pale face), it lives where the bones were found; desert: a Nubian ibex (sand, dark line above a white belly, dark stripe along the back, black and
        white shins); tundra: a golden snub-nosed monkey (dark mantle with golden hair in it, golden flanks and neck, blue grey face), from the snowy mountains of Sichuan"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 3, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        if self.v == "forest":
            f = 1.0 if m else .9; e = .33 + .10 * (n - .5) + (.10 if 28 < z < 42 else 0)
            if z < -13:
                k = (z + 2.5 * (n - .5)) % 10.5
                return to(4.9 - .5 * b if k < 3.4 else 2.5 + .5 * b, f) if z > -64 else to(1.2, f)
            if v < e: return to(.6 + .7 * b, f)
            if v < e + .07 and b > .45: return to(1.5, f)
            return to(3.0 + .7 * (n - .5) - (.9 if v > .88 else 0) + (.6 if b > .74 else 0), f)
        if self.v == "desert":
            f = 1.0 if m else .85
            if v > .93 + .03 * (n - .5): return to(1.1, f)
            if z > 40 and v < .20 + .05 * n: return to(1.4, f)                                         # dark beard line under the neck
            if -22 < z < 38:
                e = .30 + .05 * (n - .5)
                if v < e: return to(5.8, f)
                if v < e + .075: return to(1.0 + .4 * b, f)
            return to(5.2 if z < -20 and v < .32 else 3.3 + .7 * (n - .5) + (.6 if b > .75 else 0) - (1.8 if z < -66 else 0), f)
        f = 1.0 if m else .9; e = interp([(-70, .10), (-30, .30), (-10, .52), (14, .58), (34, .62), (46, .74), (60, .86), (74, .94)], z) + .12 * (n - .5)
        if v > e: return to(3.5 if m and b > .77 and v < e + .28 else .9 + .6 * b, f)
        if v > e - .06 and b > .5: return to(2.3, f)
        return to(5.3 if v < .16 and z < 36 else 4.0 + .7 * (n - .5), f)

    def face(self, c, x, y, z, v):
        """the pattern on the head: takes the finished tone and lays the marks of the face over it"""
        r = self.ramp; k = .8 if self.male else .55
        if self.v == "forest":
            if 4 < z < 10.5 and y < .6 - .1 * z and y > -7: return mix(c, r[2], k)                    # the tear mark
            if z > 11 and v < .86 or v < .62 and z > -3 or 3 < z < 11 and .8 < v < .97: return mix(c, r[6], k * .85)
            return mix(c, r[3], k * .8)
        if self.v == "desert":
            if v > .80 or 9.5 < z < 14 and v > .3: return mix(c, r[1], k * .75)
            return mix(c, r[6], k * .7) if v < .3 or z > 21 else mix(c, r[3], .3)
        blue = (120, 138, 152) if self.male else (134, 142, 148)
        if z > 3 + 3 * abs(v - .5): return mix(c, blue, k * .85)
        return mix(c, r[4] if v < .8 else r[1], k * .8)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and bone in ("head", "jaw") and r != "hoof" or r == "tongue": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r in ("club", "cone", "conetip"):
            A, B = self.BONY[self.v]
            if r == "club": return mul(mix(self.ramp[1 if self.v != "desert" else 2], A, .7), (1.12 if face == "top" else .82 if face == "bottom" else .98) * (.84 if rnd(i // 2, j // 2, len(key), 7) > .66 else 1))
            return mul(B if r == "conetip" else mix(A, B, .5), 1.06 if face in ("top", "east") else .92)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if v < .42 and nr[1] > .6: v = .42                                                      # ledges in the pale part stay in the shade
            return T(max(.3, min(6, interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(s, v, x, y, z))), .45)
        if r == "comb":
            t = interp(self.TONE, max(0, min(1, .95 - self.LOW[self.v]))) - self.marks(z, .95, x, y, z); return mul(T(max(.4, min(6, t)), .3), 1.12 if face == "top" else .84 if j == rh - 1 else .97)
        if r == "rib":
            s, v = self.spine(bone, y, z); t = interp(self.TONE, max(0, .46 - self.LOW[self.v])) - self.marks(s, .46, x, y, z); return mul(T(max(.4, min(6, t)), .3), 1.03 if face != "bottom" else .9)
        if r in ("leg", "foot"):
            v = max(.44, min(.8, y / 46)); fold = .4 if y % 5 < 1.1 and 6 < y < 15 and vnoise(x, y, z, 4, 3) > .42 else 0; inn = .4 if nr[0] * side < -.5 else 0; low = max(0, min(1, (23 - y + 5 * (vnoise(x, y, z, 6, 2) - .5)) / 7))
            up = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(min(z, 32), v, x, y, z); dn = 1.0
            if self.v == "desert": dn = 5.6 if 9.5 < y < 12.5 or 2.6 < y < 5 else 1.0 if y < 16 else 3.0; inn = 0
            if self.v == "arctic": dn = 1.6
            if self.v == "forest": dn = .7
            if not m: dn = dn * .8 + .6
            return T(max(.3, min(6, up * (1 - low) + dn * low + inn - fold)), .45)
        return super().texel(bone, c, face, i, j, rw, rh)
