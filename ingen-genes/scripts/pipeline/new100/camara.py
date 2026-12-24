"""InGen Genes, new dinosaur no. 42 - Camarasaurus. Few sharp blocks; head sculpted on its own in camara_head.py.
Identity: the square head. Short and tall box of a skull with a bent nose, thick rather short neck that rises from high shoulders, deep barrel of a trunk, tail short for a sauropod.
Small details: forked spines of the vertebrae show as two low rows of humps side by side from the neck to the withers, with a furrow between them; one big thumb claw turned aside, three flat claws on the hind foot.
Against the Brachiosaurus: smaller, fore legs hardly longer, no dome on the head; against the Patagotitan: thick neck, big head; against the Mamenchisaurus and the diplodocids: short tail and neck, teeth all along the mouth.
Measured on the skeletal of BYU 9047 (C. lewisi) by Scott Hartman (skeletaldrawing.com, only used to take measurements), 13.8 px of it = 1 model px; widths from the top view of C. supremus by G. Bivens.
Fact: Morrison Formation, western United States, 155-145 million years, the most common sauropod there. About 14 m along the spine. Bite almost four times as strong as that of Diplodocus (Button et al. 2016);
teeth of adults worn by coarse, woody food, those of the young by soft food (Fiorillo 1998); each tooth lasted some 62 days (D'Emic et al. 2013); teeth record trips of 300 km between lowland and hills (Fricke et al. 2011).
Disputed: how high the neck was held; whether C. lewisi is a genus of its own (Cathetosaurus).
Guess: that the young stood below the grown ones and ate the soft leaves that fell, that it took cactus, the colours."""
from kit67 import *
from skin import *
import diplo as K67
import argent as A19
import camara_head as HD
SP, HIP, SCALE, QUAD, LIKE = "camarasaurus", 37.0, 1.2, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 34; PITCH = 15
FY = [33.0]; ROOM = 34; LENS = 44
SHOW = ("walk", "attack", "crunch", "crop", "display", "idle"); LABEL = dict(attack="pisada", crunch="quebra o galho", crop="mastiga cacto", drink="bebe", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 5, 9), ("minecraft:leather", 4, 8)], guide="desert",
    parts=dict(skull=4, jaw=4, tooth=9, spine=8, ribcage=5, pelvis=4, tail=5, forelimb=5, hindlimb=5, egg=2),
    java=["size(14.0, 5.6, 2.6, 0.93, 1.0)", "body(14000, 4.6, 20)", "egg(EggSize.MEDIUM, 17000, 0xB98A62, 0x4A3A34)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 22, Defense.STAND)", "strike(16, 36)", "famousFor(SourceType.TOOTH)", "prunes(6.78, 4.12, 5.78, 1.24)"],
    pt=("Camarassauro", "Jurássico Sup. · Herbívoro", "A mordida quebra galhos inteiros e até cactos. As folhas macias que caem são dos filhotes.\n\nDNA: Badlands. O dente fóssil é 3x mais provável de ser dele."),
    en=("Camarasaurus", "Late Jurassic · Herbivore", "Its bite snaps whole branches and even cactus. The soft leaves that fall feed its young.\n\nDNA: Badlands. Fossil teeth are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(2.0, .62, .72, .11, .008, .6, 1.6, 10, WALK), run=(1.25, .72, .62, .14, .012, .9, 1.3, 13, WALK), t=1.9, w=6, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-86, 21.8, .7, .7, .7), t6=(-75, 24.2, 1.1, 1.1, 1.0), t5=(-58.5, 24.8, 1.7, 1.7, 1.5), t4=(-44.8, 27.0, 2.7, 2.7, 2.3), t3=(-29.9, 31.8, 4.4, 4.4, 3.7), t2=(-17.4, 35.5, 6.5, 6.6, 5.4), t1=(-6, 37.0, 8.6, 10.0, 8.4),
          h1=(4, 37.5, 10.0, 14.0, 10.2), b1=(15, 38.4, 12.2, 16.2, 12.0), b2=(26, 41.6, 11.9, 15.0, 11.8), b3=(35.0, 46.0, 11.4, 12.4, 9.2))
NK = dict(n0=(38.2, 49.7, 8.8, 8.8, 7.4), n1=(43.8, 54.8, 6.9, 6.9, 5.8), n2=(49.6, 60.2, 5.4, 5.5, 4.5), n3=(55.8, 65.1, 4.5, 4.6, 3.7), n4=(62.5, 71.1, 3.8, 3.8, 3.1), n5=(67.6, 75.1, 3.3, 3.4, 2.6), n6=(73.9, 77.9, 2.4, 3.0, 1.95))
PIV = dict(body=(0, 37), tail_1=(-6, 37.4), tail_2=(-17.4, 35.6), tail_3=(-29.9, 31.9), tail_4=(-44.8, 27.0), tail_5=(-58.5, 24.8), tail_6=(-75, 24.2),
           neck_1=(37.5, 49.0), neck_2=(43.8, 54.8), neck_3=(49.6, 60.2), neck_4=(55.8, 65.1), neck_5=(62.5, 71.1), neck_6=(67.6, 75.1), head=(74.7, 78.6))


def build(hip=HIP):
    m = D.Model(SP, 6.4, shadow=2.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8, tuck=True), **k})

    def ribs(bone, a, b):
        """the long thin ribs of the neck lie along its lower edge and show through the skin"""
        pz, py = PIV[bone]; A, B = np.array(S[a], float), np.array(S[b], float); L = np.linalg.norm((B - A)[:2]); d = (B - A)[:2] / L; U = np.array([-d[1], d[0]]); M_ = (A + B) / 2
        q = M_[:2] - U * M_[3] * .46 - (pz, py); return pair(f"{bone}_rib", (1, 2, L + 1), (M_[4] * .86 + .05, q[1], q[0]), (-math.degrees(math.atan2(d[1], d[0])), math.degrees(math.atan2(B[4] - A[4], L)) * 1, 0), "rib", -.05)

    def fork(bone, zs):
        """the forked spines of the vertebrae: two rows of low humps with a furrow between them, higher in the grown male"""
        out = []; Q = sorted([*(ST.values() if bone == "body" else NK.values())]); g = lambda n, z: interp([(k[0], k[n]) for k in Q], z); pz, py = PIV[bone]                 # noqa: E731
        for i, (z, h, L, x) in enumerate(zs):
            a = math.atan2(g(1, z + 2) - g(1, z - 2), 4); up = g(2, z); zz, yy = z - math.sin(a) * up - pz, g(1, z) + math.cos(a) * up - py; e = (-math.degrees(a) + 5, 0, 7)
            out += [*pair(f"{bone}_fork{i}", (2, h + 1, L), (x, yy + h / 2 - 1.2, zz), e, "comb"), *pair(f"pm_{bone}_fork{i}", (1, 1, L - 2), (x, yy + h - .3, zz - .4), e, "comb")]
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=5, diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), box("body_keel", (12, 15, 9), (0, -3.6, 35.6), (22, 0, 0), "torso"), *fork("body", ((32, 1, 5, 1.7), (25, 1, 5, 1.6), (18, 1, 5, 1.3))), box("body_sp0", (2, 2, 6), (0, 11.6, 10.6), (9, 0, 0), "comb"), box("body_sp1", (2, 2, 6), (0, 9.7, 3.2), (13, 0, 0), "comb")])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 3, o=(8 if not i else 1.4, 1), ob=11 if not i else 2, ot=5 if not i else 4.5 if i < 3 else 2.4, diag=1 if i < 2 else 0), *(ribs(f"neck_{i + 1}", f"n{i}", f"n{i + 1}") if i in (1, 2, 3, 4) else []), *(fork(f"neck_{i + 1}", FORK[i]) if i < 4 else [])])
    a, b = PIV["neck_6"], PIV["head"]; HD.add(m, "neck_6", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


FORK = {0: ((38.6, 1, 4, 1.7),), 1: ((45.0, 1, 5, 1.6),), 2: ((51.5, 1, 5, 1.5),), 3: ((58.0, 1, 5, 1.4),)}


def fore(m, s, k):
    """slender arm; the hand a tube of five bones with one nail, the big claw of the thumb, turned aside to the body"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.6, FY[0], 33.5), (12, 0, 0), [box(f"{p}_sh", (7, 18, 10), (k * .2, -4.6, -.8), (0, 0, k * -3), "leg"), box(f"{p}_arm", (6, 7, 8), (0, -13.6, -.4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -17.0, 0), (-20, 0, 0), [box(f"{p}_elbow", (6, 5, 7), (0, -.4, -.4), (0, 0, 0), "leg", .06), box(f"{p}_fore", (5, 10, 6), (0, -5.8, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.3, 0), (8, 0, 0), [box(f"{p}_hand", (6, 6, 6), (0, -2.6, .2), (0, 0, 0), "foot"), box(f"{p}_pad", (7, 2, 7), (0, -5.2, .3), (0, 0, 0), "foot"),
        box(f"{p}_thumb", (2, 2, 5), (-k * 3.5, -4.2, 2.8), (22, k * 30, 0), "hoof")])


def hind(m, s, k, hip):
    """the hind leg is the massive one"""
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.6, hip - 1, -1), (-12, 0, 0), [box(f"{p}_th", (8, 20, 15), (k * .6, -4.0, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (7, 9, 10), (k * .1, -14.6, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -19.2, 0), (19, 0, 0), [box(f"{p}_knee", (7, 5, 8), (0, -.4, .3), (0, 0, 0), "leg", .06), box(f"{p}_shank", (6, 11, 7), (0, -6.9, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.0, 0), (-7, 0, 0), [box(f"{p}_sole", (7, 5, 9), (0, -2.6, .3), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 2, L), (x * k, -4.1, 5.2), (10, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-2.4, 8, 4), (.1, -6, 4), (2.5, -18, 3)))]])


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

    class Camara(H.Maker):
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
            # crunch: the jaws close round a branch, press three times, a twist of the head and it breaks; then it chews with its whole head
            def bite(base, h, wide):
                """base = bend of the neck, h = slope of the head"""
                B = lambda a=0, dh=0, y=0, hy=0, roll=0: n(base + a, h + dh, y, hy, roll)                          # noqa: E731
                return keyed([(0, n(0, 0)), (.10, add(B(0, -4), jaw(4))), (.16, add(B(3, -6), jaw(wide))), (.21, add(B(6, 0), jaw(9))), (.27, add(B(6, 1, 0, 0, 3), jaw(10))), (.31, add(B(5, 2, 0, 0, -4), jaw(7))), (.35, add(B(6, 1, 2, 4, 5), jaw(8))),
                              (.40, add(B(4, 3, 3, 7, 12), jaw(6))), (.45, add(B(2, 4, -4, -9, -15), jaw(5))), (.50, add(B(-7, 6, -7, -12, -6), jaw(3))), (.58, add(B(-6, 2, -3, -4), jaw(2))), (.90, add(B(-5, 2), jaw(2))), (1, n(0, 0))])
            chew = lambda t: up(S(4 * (t - .58) / .32)) if .58 < t < .90 else 0
            brace = lambda t: add(f(-.012 * up(S(t / 2)), 1.5 * up(S(t / 2)), fl=(.05, 0, 0), fr=(-.05, 0, 0)), tl(1, w * .8, t))
            for name, base, h in (("crunch", 12, -22), ("crop", CROP[0], CROP[1])):
                P = bite(base, h, 26); self.put(name, 5.0, lambda t, P=P: add(brace(t), P(t), {"jaw": [9 * chew(t), 0, 0]}, {"head": [0, 2.5 * S(2 * (t - .58) / .32) if .58 < t < .90 else 0, 0]}), 100, False)
                p = add(brace(.27), P(.27)); rot = {b: v for b, v in p.items() if "@" not in b}; pos = {b[:-4]: v for b, v in p.items() if b.endswith("@pos")}
                m_ = sum(BA.corners(self.m, "head", next(c for c in self.m.parts["head"].cubes if c.key == "peg"), rot, pos).values()) / 8; g = SCALE / 16
                print(name, "mouth", round(-m_[2] * g, 2), "ahead", round(-m_[1] * g, 2), "up")
    return Camara(sp)


CROP = (74, -40)                                                    # neck and head for the top of a cactus


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(A19.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (98, 86, 72)
    RAMP = {("forest", 1): [(38, 27, 22), (60, 42, 32), (88, 63, 46), (146, 112, 78), (176, 140, 101), (210, 182, 143), (232, 212, 178)],
            ("forest", 0): [(62, 52, 45), (82, 69, 59), (104, 88, 74), (138, 119, 98), (158, 139, 115), (188, 170, 144), (208, 193, 168)],
            ("desert", 1): [(31, 28, 29), (50, 42, 41), (104, 58, 42), (160, 84, 52), (188, 114, 72), (222, 184, 134), (240, 218, 176)],
            ("desert", 0): [(70, 61, 56), (92, 79, 70), (124, 101, 84), (152, 122, 98), (170, 142, 115), (200, 178, 148), (219, 203, 176)],
            ("arctic", 1): [(30, 27, 27), (47, 41, 39), (68, 59, 54), (102, 89, 78), (148, 131, 111), (194, 178, 152), (222, 210, 188)],
            ("arctic", 0): [(66, 62, 59), (84, 79, 74), (104, 97, 90), (128, 119, 109), (152, 142, 129), (184, 174, 158), (206, 198, 183)]}
    HEADC = {("forest", 1): ((70, 50, 38), (206, 150, 70)), ("forest", 0): ((92, 78, 66), (172, 132, 76)), ("desert", 1): ((56, 47, 45), (214, 128, 62)), ("desert", 0): ((102, 87, 76), (178, 126, 80)),
             ("arctic", 1): ((58, 50, 46), (188, 164, 96)), ("arctic", 0): ((94, 88, 82), (160, 146, 104))}
    THROAT = {k: v[2] for k, v in RAMP.items()}

    def marks(self, s, v, x, y, z):
        """Three animals of the land where its bones lie. forest: an elk (dark mane on neck, belly and legs, tan body, cream rump with a dark edge);
        desert: a chuckwalla (black fore part, brick red back with specks, pale tail); tundra: a wolverine (dark, a pale band from the shoulder over the flank to the root of the tail)"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 3, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        if self.v == "forest":
            f = 1.0 if m else .85
            e = 37 + 9 * (n - .5) + 7 * (.5 - v)                                                    # edge of the mane, lower on the throat side
            if z > e: return to(1.3 + .5 * b + (.5 if v > .8 else 0), f)
            rump = -4 + 5 * (n - .5) - 7 * max(0, .5 - v)
            if z < rump: return to(5.5, f) if z > rump - 15 and v > .16 else to(4.2 if z < rump - 17 else 1.6, f) if v > .16 else to(4.9, f)
            if z < rump + 3: return to(1.8, f)
            return to(1.6 + .4 * b, f) if v < .22 + .1 * (n - .5) else to(3.3 + .5 * (n - .5) - (.7 if v > .86 else 0), f)
        if self.v == "desert":
            f = 1.0 if m else .75; e = 29 + 10 * (n - .5) + 6 * (v - .5)
            if z > e: return to(.7 + .4 * b, f)
            if z > e - 5 and b > .45: return to(1.0, f)
            tl = -14 + 9 * (n - .5)
            if z < tl: return to(5.3 - (.6 if b > .6 else 0) - (1.5 if not m and (z + 3 * n) % 11 < 4 and v > .3 else 0), f)
            if z < tl + 7 and b > .5: return to(4.6, f)
            return to(4.4 if v < .24 else 2.9 + .4 * (n - .5) + (1.7 if b > .72 else -1.0 if b < .22 else 0), f)
        f = 1.0 if m else .85; mid = interp([(-40, .74), (-14, .74), (4, .66), (22, .52), (36, .40), (46, .34)], z) + .06 * (n - .5); w = interp([(-40, .0), (-30, .12), (-6, .17), (16, .13), (34, .10), (44, 0)], z)
        d = abs(v - mid)
        if d < w: return to(4.9 - (.8 if d > w - .04 and b > .5 else 0), f)
        return to((.9 if v > mid else 1.6) + .5 * b, f)

    def face(self, c, x, y, z, v):
        """the pattern on the head: takes the finished tone and lays the marks of the face over it"""
        r = self.ramp; m = self.male
        if self.v == "forest": return mix(c, r[1], .62 if m else .4) if v > .3 else mix(c, r[2], .5 if m else .3)
        if self.v == "desert": return mix(c, r[0 if v > .3 else 1], .75 if m else .4)
        if .66 < v < .9 and -2 < z < 13 and x > 2.2: return mix(c, r[4], .55 if m else .35)          # pale band over the brow and the temple
        return mix(c, r[1], .62 if m else .4)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and bone in ("head", "jaw") and r != "hoof" or r == "tongue": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if v < .42 and nr[1] > .6: v = .42                                                      # ledges in the pale part stay in the shade
            return T(max(.3, min(6, interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(s, v, x, y, z))), .45)
        if r == "comb":
            t = interp(self.TONE, max(0, min(1, .95 - self.LOW[self.v]))) - self.marks(z, .95, x, y, z); return mul(T(max(.4, min(6, t)), .3), 1.12 if face == "top" else .84 if j == rh - 1 else .97)
        if r == "rib":
            s, v = self.spine(bone, y, z); t = interp(self.TONE, max(0, .46 - self.LOW[self.v])) - self.marks(s, .46, x, y, z); return mul(T(max(.4, min(6, t)), .3), 1.03 if face != "bottom" else .9)
        if r in ("leg", "foot"):
            v = max(.44, min(.8, y / 52)); fold = .4 if y % 5 < 1.1 and 7 < y < 17 and vnoise(x, y, z, 4, 3) > .42 else 0; inn = .5 if nr[0] * side < -.5 else 0; low = max(0, min(1, (26 - y + 5 * (vnoise(x, y, z, 6, 2) - .5)) / 8))
            up = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(z, v, x, y, z)
            dn = {"forest": 1.4 if m else 1.7, "desert": (.8 if bone[0] == "f" else 1.9) if m else 1.7, "arctic": 1.0 if m else 1.4}[self.v]
            return T(max(.3, min(6, up * (1 - low) + dn * low + inn - fold)), .45)
        return super().texel(bone, c, face, i, j, rw, rh)
