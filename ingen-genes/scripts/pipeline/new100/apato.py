"""InGen Genes, new dinosaur no. 53 - Apatosaurus louisae. Few sharp blocks; head sculpted on its own in apato_head.py.
Identity: the neck. Deep and broad, three-cornered in section with the flat side down, on each side of it a row of thick bosses, the ends of the ribs of the neck; very heavy bones all over; hips highest; a tail of 82 vertebrae that ends in a whip.
Small details: tiny head with a squared snout, forked spines of the vertebrae show as two low ridges with a furrow on the neck, one big thumb claw turned aside, three claws on the hind foot.
Against the Diplodocus: neck twice as thick, half as long again as the trunk, no horn spines on the back; against the Camarasaurus: hips above the shoulders, long low head, whip; against the Mamenchisaurus: neck short and thick.
Measured on the skeletal of CM 3018 by Scott Hartman (phylopic.org, only used to take measurements), 14.14 px of it = 1 model px = 8.1 cm.
Fact: Morrison Formation, western United States, about 152 million years. 21 to 23 m, most estimates 16 to 22 t (up to 38 t in volumetric models); grew up in ten to twenty years.
Fought with the neck: bosses, huge ribs and a sheltered trough for windpipe and vessels fit blows of the neck down or sideways into a rival (Taylor, Wedel, Naish & Engh 2015); elephant seals do so today. A hypothesis, not a proof.
Disputed: the crack of the whip (Myhrvold & Currie 1997: faster than sound; Conti et al. 2022: the skin would not have borne it; Baron 2020: a feeler to keep in touch).
Guess: horn on the bosses, larger in the male; that a blow floors a hunter; the colours."""
from kit67 import *
from skin import *
import diplo as K67
import argent as A19
import shuno as S49
import apato_head as HD
SP, HIP, SCALE, QUAD, LIKE = "apatosaurus", 42.0, 1.3, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 30; PITCH = 30
FY = [35.5]; ROOM = 30; LENS = 44
SHOW = ("walk", "attack", "headbutt"); LABEL = dict(attack="pescoçada", headbutt="duelo de pescoços", display="estala a cauda")
INFO = dict(clade="SAUROPOD", regions=["badlands"], drops=[("minecraft:bone", 6, 11), ("minecraft:leather", 5, 9)], guide="forest",
    parts=dict(skull=2, jaw=2, tooth=5, spine=9, ribcage=6, pelvis=4, tail=8, forelimb=5, hindlimb=6, egg=2),
    java=["size(22.0, 5.4, 3.2, 0.93, 1.0)", "body(21000, 4.2, 26)", "egg(EggSize.LARGE, 18500, 0x5F6E7C, 0xE8E2D4)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 25, 16, Defense.STAND)", "strike(16, 40)", "famousFor(SourceType.BONE)", "smashes()"],
    pt=("Apatossauro", "Jurássico Sup. · Herbívoro", "Os machos duelam a pescoçadas, e uma delas derruba um caçador. Estala a cauda como chicote.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Apatosaurus", "Late Jurassic · Herbivore", "Rivals slam their necks together, and one blow floors a hunter. Cracks its tail like a whip.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(2.2, .62, .72, .11, .008, .6, 1.6, 10, WALK), run=(1.35, .72, .62, .14, .012, .9, 1.3, 13, WALK), t=2.0, w=7, fight="stamp")
# z, y, up, down, half width
ST = dict(t10=(-151, 14.0, .5, .5, .5), t9=(-139, 26.3, .5, .5, .5), t8=(-127, 29.8, .5, .5, .5), t7=(-113, 30.3, .6, .6, .6), t6=(-95, 30.5, 1.0, 1.0, 1.0), t5=(-75, 31.0, 1.7, 1.8, 1.6), t4=(-56, 32.2, 2.8, 2.7, 2.5), t3=(-38, 35.4, 5.0, 4.8, 4.0), t2=(-22, 39.6, 8.4, 8.4, 6.2), t1=(-8, 41.2, 11.2, 12.6, 8.6),
          h1=(4, 41.0, 15.0, 17.0, 11.0), b1=(16, 40.6, 16.4, 20.2, 13.0), b2=(29, 40.8, 15.4, 19.8, 12.8), b3=(39, 42.0, 13.0, 15.6, 10.8))
NK = dict(n0=(43, 43.2, 11.6, 12.0, 9.6), n1=(53, 45.6, 9.0, 9.0, 7.8), n2=(64, 48.3, 7.4, 7.5, 6.9), n3=(75, 51.6, 6.0, 6.1, 5.8), n4=(85, 54.2, 5.2, 5.2, 4.7), n5=(94, 56.0, 4.1, 4.0, 3.5), n6=(100, 55.8, 3.0, 3.2, 2.5))
PIV = dict(body=(0, 42), tail_1=(-8, 41.4), tail_2=(-22, 39.6), tail_3=(-38, 35.4), tail_4=(-56, 32.2), tail_5=(-75, 31.0), tail_6=(-95, 30.5), tail_7=(-113, 30.3), tail_8=(-127, 29.8), tail_9=(-139, 26.3),
           neck_1=(42, 43.0), neck_2=(53, 45.6), neck_3=(64, 48.3), neck_4=(75, 51.6), neck_5=(85, 54.2), neck_6=(94, 56.0), head=(100.6, 56.0))


def build(hip=HIP):
    m = D.Model(SP, 9.0, shadow=3.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8, tuck=True), **k})

    def bosses(bone, a, b, n, size):
        """ends of the ribs of the neck: thick knobs along both lower edges, turned out and down, capped with horn; larger in the grown male. Two low ridges on top, the forked spines, with a furrow between them"""
        pz, py = PIV[bone]; A, B = np.array(S[a], float), np.array(S[b], float); L = np.linalg.norm((B - A)[:2]); d = (B - A)[:2] / L; U = np.array([-d[1], d[0]]); pit = -math.degrees(math.atan2(d[1], d[0])); out = []
        for i in range(n):
            M_ = A + (B - A) * ((i + .55) / n); w, dn, up = M_[4], M_[3], M_[2]; q = M_[:2] - U * dn * .72 - (pz, py); e = q - U * size * .62
            out += [*pair(f"{bone}_boss{i}", (size, size, L / n * .94), (w * .86, q[1] + .5, q[0]), (pit, 0, 38), "boss"), *pair(f"pf_{bone}_tip{i}", (size - 1, 1, L / n * .56), (w * .86 + size * .36, e[1] + .7, e[0]), (pit, 0, 38), "knob"),
                    *pair(f"pm_{bone}_tip{i}", (size - 1, 2, L / n * .66), (w * .86 + size * .40, e[1] + .4, e[0]), (pit, 0, 38), "knob")]
        q = (A + B)[:2] / 2 + U * (A[2] + B[2]) / 2 - (pz, py); return out + pair(f"{bone}_ridge", (2, 2, L), ((A[4] + B[4]) * .13, q[1] - .3, q[0]), (pit - math.degrees(math.atan2(B[2] - A[2], L)), 0, 0), "comb")

    def crest(bone, zs):
        """spines of the vertebrae: one row of low humps, highest over the hips, a little higher in the grown male"""
        out = []; Q = sorted(ST.values()); g = lambda n, z: interp([(k[0], k[n]) for k in Q], z); pz, py = PIV[bone]                 # noqa: E731
        for i, (z, h, L) in enumerate(zs):
            a = math.atan2(g(1, z + 2) + g(2, z + 2) - g(1, z - 2) - g(2, z - 2), 4); yy = g(1, z) + g(2, z) - py; e = (-math.degrees(a) + 6, 0, 0)
            out += [box(f"{bone}_crest{i}", (3, 3, L), (0, yy + h / 2 - 1.2, z - pz), e, "comb")]
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=5, diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), box("body_keel", (12, 15, 9), (0, -8.0, 38.6), (24, 0, 0), "torso"), *crest("body", ((25, .6, 7), (17.5, 1, 7), (10, 1, 7), (2.5, 1, 7)))])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 4, **(dict(wt=.52, wb=.92) if i else {}), o=(8 if not i else 1.4, 1), ob=11 if not i else 2, ot=5 if not i else 4.5 if i < 3 else 2.4, diag=1 if i < 2 else 0), *(bosses(f"neck_{i + 1}", f"n{i}", f"n{i + 1}", 2, (4, 4, 3, 3)[i - 1]) if i in (1, 2, 3, 4) else [])])
    a, b = PIV["neck_6"], PIV["head"]; HD.add(m, "neck_6", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    zs = {1: ((-5, 1, 7), (-12.5, 1, 7)), 2: ((-20, 1, 7), (-27.5, .6, 7))}
    for i in range(1, 10):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", f"t{i + 1}", f"t{i}", "tail", i < 4, o=(0, 3 if i < 4 else 2 if i < 6 else .6), diag=1 if i < 3 else 0), *(crest(f"tail_{i}", zs[i]) if i in zs else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    """very stout arm; the hand a tube of five bones with one nail, the claw of the thumb, turned aside to the body"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 9.6, FY[0], 34.0), (12, 0, 0), [box(f"{p}_sh", (8, 20, 13), (k * .3, -3.4, -.8), (0, 0, k * -3), "leg"), box(f"{p}_arm", (7, 8, 9), (0, -14.2, -.4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -17.6, 0), (-20, 0, 0), [box(f"{p}_elbow", (7, 5, 8), (0, -.6, -.4), (0, 0, 0), "leg", .06), box(f"{p}_fore", (6, 11, 7), (0, -6.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.4, 0), (8, 0, 0), [box(f"{p}_hand", (7, 6, 7), (0, -2.8, .2), (0, 0, 0), "foot"), box(f"{p}_pad", (8, 2, 8), (0, -5.4, .3), (0, 0, 0), "foot"),
        box(f"{p}_thumb", (2, 3, 6), (-k * 3.8, -4.0, 3.4), (22, k * 30, 0), "hoof")])


def hind(m, s, k, hip):
    """the hind leg is the longer and heavier one"""
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 8.2, hip - 1, -1), (-12, 0, 0), [box(f"{p}_th", (10, 23, 18), (k * .8, -4.2, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (8, 10, 12), (k * .2, -16.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -21.4, 0), (19, 0, 0), [box(f"{p}_knee", (8, 6, 9), (0, -.4, .3), (0, 0, 0), "leg", .06), box(f"{p}_shank", (7, 13, 8), (0, -7.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.6, 0), (-7, 0, 0), [box(f"{p}_sole", (9, 6, 11), (0, -3.0, .3), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 3, L), (x * k, -4.6, 6.4), (10, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-2.8, 8, 5), (.2, -6, 4), (3.1, -18, 3)))]])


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

    class Apato(H.Maker):
        held = 8                                                    # how far below the outline the neck is held at rest

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            a += self.held; h -= self.held
            return {**{n: [a * f, y * f, 0] for n, f in PART.items()}, "head": [h, hy, roll]}

        def tail(self, x=0, y=0, t=None, lag=.07, whip=0):
            """stiff at its root, the last third thin and loose: every joint follows the one before it, the whip last"""
            w = (.16, .16, .15, .13, .12, .11, .10, .10, .10); return {n: [x * k * (1 if i < 5 else .5), (y if t is None else y * 2 * S(t - lag * i)) * k * (1 + whip * i / 8), 0] for i, (n, k) in enumerate(zip(self.tails, w))}

        def gait(self, name):
            self.held = 16; out = super().gait(name); self.held = 8; return out

        def attack(self):
            """lifts neck and chest, one forefoot off the ground, and crashes the neck down on the enemy before it"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.7
            k = [(0, f()), (.12, add(f(-.05, 3), n(6, 2), tl(-3, 8))), (.27, add(f(-.03, -9, fl=(.08, .20, 12), fr=(.02, 0, 0), bl=(.03, 0, 0), br=(-.03, 0, 0)), n(-52, 22, 6), jaw(8), tl(10, 10))),
                 (.333, add(f(-.03, -8, fl=(.09, .18, 10), fr=(.02, 0, 0), bl=(.03, 0, 0), br=(-.03, 0, 0)), n(-48, 6, 4), jaw(10), tl(9, 4))), (.40, add(f(-.08, 5, fl=(.10, 0, 0), fr=(.0, 0, 0), bl=(.03, 0, 0), br=(-.03, 0, 0)), n(34, -30, 0), jaw(3), tl(-6, -6))),
                 (.47, add(f(-.09, 5, fl=(.10, 0, 0)), n(30, -24, 0), tl(-4, -8))), (.62, add(f(-.06, 3, fl=(.08, 0, 0)), n(26, -16, 0), tl(0, -4))), (1, f())]
            self.put("attack", T, keyed(k), 68, False); self.hit = .40 * T

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; up = lambda x: max(0.0, x)
            # threat: neck high towards the enemy, the tail runs from side to side and cracks at its end, once in the middle of the clip and once at its end (DinoGuardGoal keeps the same time)
            self.put("display", 2.4, lambda t: add(f(-.02, -4, fr=(.03, .05 * up(S(t)), 0)), body(0, 1.6 * S(t)), n(-24 + 3 * S(2 * t), 26, 7 * S(t), 5 * S(t)), jaw(9 * up(S(2 * t))), tl(9, 46, t, .115, 1.7)), 48)
            # duel: face to face, neck beside neck; swings it up and away, then crashes it sideways and down into the neck of the rival on its left
            a = lambda x, y, r=0, h=0, c=-.03: add(f(c, 0, fl=(-.02, 0, 0), fr=(.04, 0, 0), bl=(.03, 0, 0), br=(-.03, 0, 0)), body(0, y * .10, r), n(x, h, y, y * .3), tl(-x * .15, -y * .5))      # noqa: E731
            self.put("headbutt", 2.0, keyed([(0, a(0, 0)), (.18, a(-26, 26, -3, 10)), (.31, a(-32, 34, -4, 14, -.02)), (.425, a(12, -15, 5, -10, -.06)), (.50, a(8, -7, 3, -6, -.05)), (.70, a(-3, 3)), (1, a(0, 0))]), 60, False)
    return Apato(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(S49.Coat):
    """forest: a nilgai (the bull slate blue, the cow tawny, white throat, two white rings above each foot); desert: a gerenuk (cinnamon saddle with a sharp edge, pale flanks, white belly, white round the eye);
    tundra: a ribbon seal (dark, with broad white bands round neck, shoulder and rump; the cow pale with fainter bands)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (84, 78, 72)
    RAMP = {("forest", 1): [(30, 34, 42), (48, 56, 68), (68, 79, 93), (90, 102, 116), (116, 126, 136), (186, 188, 184), (230, 228, 218)],
            ("forest", 0): [(66, 52, 42), (98, 76, 58), (130, 100, 74), (156, 124, 92), (178, 148, 114), (212, 192, 162), (232, 220, 198)],
            ("desert", 1): [(58, 36, 26), (98, 58, 38), (134, 80, 48), (170, 112, 70), (200, 150, 104), (228, 200, 162), (246, 236, 216)],
            ("desert", 0): [(84, 64, 50), (118, 90, 68), (146, 114, 86), (172, 140, 108), (194, 166, 134), (220, 202, 174), (236, 226, 208)],
            ("arctic", 1): [(22, 20, 22), (36, 33, 35), (50, 46, 47), (64, 59, 59), (84, 78, 76), (206, 202, 194), (238, 236, 230)],
            ("arctic", 0): [(74, 70, 68), (96, 91, 87), (116, 110, 105), (134, 128, 121), (152, 146, 138), (196, 191, 182), (218, 214, 206)]}
    HEADC = {("forest", 1): ((60, 68, 80), (120, 84, 50)), ("forest", 0): ((118, 92, 70), (116, 82, 52)), ("desert", 1): ((120, 76, 50), (92, 58, 38)), ("desert", 0): ((138, 108, 82), (104, 74, 52)),
             ("arctic", 1): ((44, 40, 42), (128, 100, 70)), ("arctic", 0): ((108, 102, 97), (118, 96, 74))}
    THROAT = {k: v[2] for k, v in RAMP.items()}
    BONY = {"forest": ((86, 90, 96), (214, 204, 180)), "desert": ((142, 100, 70), (226, 206, 170)), "arctic": ((70, 64, 64), (206, 198, 184))}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 9, 1); b = vnoise(x, y, z, 4, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q: t - q                          # noqa: E731
        if self.v == "forest":
            if 74 < s < 94 and v < .60 + .1 * (n - .5): return to(6.0)                                  # white bib
            if v < .13 and -30 < s < 40: return to(5.6)
            if v > .90 and s > -30: return to(1.3)                                                     # dark mane
            return to(interp([(0, 3.6), (.3, 3.2), (.7, 2.7), (1, 2.0)], v) + .8 * (n - .5) - (.7 if b > .74 else 0) - (1.6 if s < -80 else 0))
        if self.v == "desert":
            e = interp([(-150, .2), (-40, .46), (0, .60), (30, .60), (50, .62), (100, .66)], s) + .05 * (n - .5)
            if v > e: return to(2.0 + .5 * (n - .5) + (.5 if b > .78 else 0) - (1.6 if s < -70 else 0))
            if v > e - .035: return to(4.6)
            if v < .24 + .04 * n and -40 < s < 44: return to(6)
            if v < .24 and s >= 44: return to(5.3)
            return to(3.6 + .5 * (n - .5) - (.5 if b > .78 else 0))
        w = 3.0 * (n - .5)
        for c, h2, sl in ((72, 5.2, 0), (-13, 7.0, 10)):                                               # rings round the neck and in front of the tail
            if abs(s + w + sl * (v - .5) - c) < h2: return to(5.9 if b < .86 else 5.1)
        r = math.hypot((s - 31 + .5 * w) / 14, (v - .42) / .46)
        if .74 < r < 1.06: return to(5.9 if b < .86 else 5.1)                                          # ring round the shoulder
        return to(interp([(0, 3.2), (.5, 2.4), (1, 1.4)], v) + .7 * (n - .5) + (.7 if b > .78 and v > .3 else 0))

    def face(self, c, x, y, z, v):
        r = self.ramp; eye = (y - 2.4) ** 2 + (z - 7.4) ** 2
        if self.v == "forest":
            if z > 24 and v < .75: return mix(c, r[6], .8)                                              # white lips and chin
            return mix(c, r[6], .75) if v < .25 or (y + 2) ** 2 + (z - 11) ** 2 < 3.2 else mix(c, r[1], .35)      # two pale spots on the cheek in the bull
        if self.v == "desert":
            if eye < 20 and x > 3 or v < .3: return mix(c, r[6], .8)
            return mix(c, r[2], .6) if v > .62 else mix(c, r[4], .4)
        return mix(c, r[2], .6)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role
        if r in ("boss", "knob"):
            nr = self.place(bone, c, face, i, j, rw, rh)[3]; A, B = self.BONY[self.v]
            if not self.male: A, B = mix(A, self.ramp[3], .5), mix(B, self.ramp[4], .35)
            col = mix(self.ramp[2], A, .8) if r == "boss" else mix(A, B, .55 if self.male else .4)
            return mul(col, (1.08 if nr[1] > .5 else .84 if nr[1] < -.5 else .98) * (.92 if rnd(i // 2, j // 2, len(c.key), 7) > .7 else 1))
        if r in ("leg", "foot"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)      # noqa: E731
            n = vnoise(x, y, z, 6, 2); v = max(.40, min(.8, y / 58)); low = max(0, min(1, (28 - y + 6 * (n - .5)) / 7)); fold = .5 if y % 5 < 1.1 and 7 < y < 20 and vnoise(x, y, z, 4, 3) > .42 else 0; inn = .4 if nr[0] * side < -.5 else 0
            up = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(min(z, 34) if z > 14 else max(z, -4), v, x, y, z)
            dn = 5.8 if self.v == "forest" and (7.5 < y < 10 or 12.5 < y < 15) else 1.2 if self.v == "forest" else 4.0 if self.v == "desert" else 1.6
            return T(max(.3, min(6, up * (1 - low) + dn * low + inn - fold)))
        return super().texel(bone, c, face, i, j, rw, rh)
