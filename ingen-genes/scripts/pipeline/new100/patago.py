"""InGen Genes, new dinosaur no. 35 - Patagotitan. Few sharp blocks; head sculpted on its own in patago_head.py.
Identity: the titan with the long neck. Neck of ten metres that rises straight from the chest, withers high above the hips, back that falls in one line to the tail, slim limbs like columns.
Small details: tall bones of the first tail joints stand up under the skin as a comb of low humps; hands without a single claw.
Against the Argentinosaurus: neck longer and a third thinner, trunk narrower, no bony knobs in the skin (none were found), limbs slimmer; against the Mamenchisaurus: neck carried steep, not level, wide stance, no thumb claw.
Measured on the skeletal of Patagotitan by Scott Hartman (skeletaldrawing.com, only used to take measurements), 9.2 px of it = 1 model px.
Fact (Carballido et al. 2017, Proc. R. Soc. B): Chubut, about 101 million years; bones of at least six grown animals in one spot, from three separate times: they kept coming back to that place. Teeth of meat eaters lay among them.
Disputed: length, 37 m in the first paper, 31 m (Paul), about 28 m in the skeletal by Hartman, used here because its thigh bone comes out at the 2.4 m of the fossil; mass, 69 t at first, 57 t in Otero, Carballido & Moreno 2020, used here.
Guess: head (no skull known), hands and feet (from relatives), colours, that they walked to that place in single file and wore a trail."""
from kit67 import *
from skin import *
import diplo as K67
import argent as A19
import patago_head as HD
SP, HIP, SCALE, QUAD, LIKE = "patagotitan", 42.0, 1.6, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 40; PITCH = 22
FY = [43.0]; ROOM = 34; LENS = 44
SHOW = ("walk", "attack", "crane", "drink", "muster", "idle"); LABEL = dict(muster="chama a manada", attack="pisada", crane="come da copa", drink="bebe", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 7, 13), ("minecraft:leather", 6, 11)], guide="desert",
    parts=dict(skull=1, jaw=1, tooth=4, spine=11, ribcage=6, pelvis=5, tail=6, forelimb=6, hindlimb=7, egg=2),
    java=["size(28.0, 7.4, 3.6, 0.95, 1.0)", "body(57000, 2.6, 38)", "egg(EggSize.MEDIUM, 21000, 0xC9BFA6, 0x7A6450)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 14, 9, Defense.STAND)", "strike(16, 38)", "famousFor(SourceType.BONE)", "cranes(4.5, 5.62, 10.53)", "treads()", "trails()"],
    pt=("Patagotitan", "Cretáceo Inf. · Herbívoro", "A manada volta sempre ao mesmo lugar para beber, em fila, e abre uma trilha no chão.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Patagotitan", "Early Cretaceous · Herbivore", "The herd always returns to one place to drink, in single file, and wears a trail.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(2.8, .62, .74, .10, .007, .6, 1.6, 9, WALK), run=(1.9, .72, .66, .12, .010, .8, 1.3, 11, WALK), t=2.3, w=6, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-121, 19.0, .8, .8, .8), t6=(-103, 26.6, 1.2, 1.2, 1.1), t5=(-84, 33.6, 2.1, 2.1, 1.8), t4=(-64, 35.6, 3.3, 3.3, 2.8), t3=(-45, 36.5, 5.3, 5.3, 4.2), t2=(-27, 39.4, 8.0, 8.0, 6.2), t1=(-11, 41.6, 10.4, 11.0, 8.6),
          h1=(3, 40.6, 13.8, 15.0, 11.2), b1=(18, 43.4, 18.4, 19.2, 13.0), b2=(32, 47.6, 20.0, 21.0, 12.6), b3=(43, 53.4, 19.6, 16.4, 9.8))
NK = dict(n0=(43, 55.2, 17.0, 14.4, 9.0), n1=(56, 67.6, 12.0, 12.2, 7.0), n2=(70, 82.0, 9.6, 9.8, 5.7), n3=(84, 98.6, 8.0, 8.2, 4.8), n4=(97, 114.4, 6.6, 6.8, 4.1), n5=(108, 126.0, 5.5, 5.7, 3.5), n6=(118, 133.8, 4.5, 4.7, 3.0))
PIV = dict(body=(0, 42), tail_1=(-11, 42), tail_2=(-27, 39.5), tail_3=(-45, 36.6), tail_4=(-64, 35.6), tail_5=(-84, 33.6), tail_6=(-103, 26.6),
           neck_1=(45, 56.8), neck_2=(56, 67.6), neck_3=(70, 82.0), neck_4=(84, 98.6), neck_5=(97, 114.4), neck_6=(108, 126.0), head=(118.6, 134.4))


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
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=5, diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), *comb("body", ((27, 1, 7), (17, 1, 7), (7, 1, 7), (-3, 2, 7)))])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 3, o=(8 if not i else 1.4, 1), ob=11 if not i else 2, ot=5 if not i else 4.5 if i < 3 else 2.4, diag=1 if i < 2 else 0), *(ribs(f"neck_{i + 1}", f"n{i}", f"n{i + 1}") if i in (1, 2, 3, 4) else [])])
    a, b = PIV["neck_6"], PIV["head"]; HD.add(m, "neck_6", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0), *(comb("tail_1", ((-14, 2, 7), (-22, 2, 6))) if i == 1 else comb("tail_2", ((-31, 2, 6), (-39, 1, 5))) if i == 2 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    """a bare column: five hand bones side by side, no fingers, no nails"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 9.6, FY[0], 43), (12, 0, 0), [box(f"{p}_sh", (8, 24, 13), (k * .2, -7.4, -1.0), (0, 0, k * -3), "leg"), box(f"{p}_arm", (7, 8, 9), (0, -17.8, -.4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -20.4, 0), (-18, 0, 0), [box(f"{p}_elbow", (7, 6, 8), (0, -.6, -.4), (0, 0, 0), "leg", .06), box(f"{p}_fore", (6, 14, 7), (0, -8.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -15.0, 0), (6, 0, 0), [box(f"{p}_hand", (7, 7, 7), (0, -3.0, .2), (0, 0, 0), "foot"), box(f"{p}_pad", (8, 2, 8), (0, -5.7, .4), (0, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 9.0, hip - 2, -1), (-10, 0, 0), [box(f"{p}_th", (9, 21, 17), (k * .6, -4.0, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (8, 11, 11), (k * .1, -16.4, .6), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -20.6, 0), (16, 0, 0), [box(f"{p}_knee", (8, 6, 9), (0, -.4, .3), (0, 0, 0), "leg", .06), box(f"{p}_shank", (7, 12, 8), (0, -8.0, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.2, 0), (-6, 0, 0), [box(f"{p}_sole", (8, 6, 10), (0, -2.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 2, L), (x * k, -4.7, 5.8), (8, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-2.7, 6, 4), (.1, -4, 4), (2.9, -14, 3)))]])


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

    class Patago(H.Maker):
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
            # muster: before the herd sets off; neck up, a look back over each shoulder, a deep call
            self.put("muster", 4.0, lambda t: add(f(-.006 + .004 * S(2 * t), -1), n(-12 + 3 * S(2 * t), 14, 46 * S(t), 26 * S(t)), jaw(13 * up(S(2 * t + .1))), tl(4, w * 1.4, t)), 40)
            # crane: the neck lies level and straight; the game points it at each plant (DinoGeoModel), here only the head picks
            pick = keyed([(0, n(LEVEL - 14, 20)), (.16, add(n(LEVEL - 14, 16), jaw(22))), (.28, n(LEVEL - 14, 22)), (.40, n(LEVEL - 18, 14, 0, 4, 6)), (.52, n(LEVEL - 14, 20)), (1, n(LEVEL - 14, 20))])
            self.put("crane", 2.6, lambda t: add(f(-.012 - .004 * S(t), 1, fl=(.05, 0, 0), fr=(-.05, 0, 0)), pick(t), jaw(7 * up(S(5 * t))) if t > .5 else jaw(), tl(0, w, t)), 40)
            p = add(f(-.012, 1, fl=(.05, 0, 0), fr=(-.05, 0, 0)), n(LEVEL - 14, 20)); rot = {b: v for b, v in p.items() if "@" not in b}; pos = {b[:-4]: v for b, v in p.items() if b.endswith("@pos")}
            P_ = lambda b, c: sum(BA.corners(self.m, b, c, rot, pos).values()) / 8
            m_ = P_("head", next(c for c in self.m.parts["head"].cubes if c.key == "lip")); q = self.m.world("neck_1")[1]; g = SCALE / 16; dz, dy = -m_[2] + q[2], -m_[1] + q[1]
            print("cranes: neck base", round(-q[2] * g, 2), "ahead", round(-q[1] * g, 2), "up, reach", round(math.hypot(dz, dy) * g, 2), "slope", round(math.degrees(math.atan2(dy, dz)), 1))
    return Patago(sp)


LEVEL = 50.6                                                        # bends the neck of the skeletal down to the horizontal


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(A19.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (112, 98, 80)
    RAMP = {("forest", 1): [(44, 35, 27), (66, 52, 38), (94, 74, 53), (122, 98, 71), (152, 126, 94), (196, 174, 138), (222, 206, 174)],
            ("forest", 0): [(64, 56, 47), (84, 74, 62), (106, 94, 79), (127, 114, 97), (149, 135, 116), (184, 170, 148), (207, 195, 174)],
            ("desert", 1): [(50, 42, 38), (80, 66, 56), (122, 100, 80), (168, 130, 92), (196, 160, 120), (232, 218, 192), (246, 238, 220)],
            ("desert", 0): [(82, 71, 61), (109, 95, 81), (138, 120, 101), (168, 145, 119), (190, 169, 143), (218, 205, 184), (233, 224, 207)],
            ("arctic", 1): [(28, 31, 38), (42, 46, 55), (60, 65, 76), (84, 90, 101), (122, 129, 139), (190, 196, 201), (226, 230, 232)],
            ("arctic", 0): [(52, 54, 60), (69, 72, 79), (90, 94, 101), (113, 117, 124), (144, 148, 154), (194, 198, 201), (221, 224, 225)]}
    HEADC = {("forest", 1): ((78, 60, 42), (196, 142, 62)), ("forest", 0): ((92, 80, 64), (170, 126, 70)), ("desert", 1): ((84, 72, 62), (206, 158, 74)), ("desert", 0): ((112, 98, 84), (178, 142, 84)),
             ("arctic", 1): ((34, 37, 45), (176, 120, 72)), ("arctic", 0): ((64, 67, 74), (150, 112, 78))}
    THROAT = {("forest", 1): (204, 184, 148), ("forest", 0): (184, 170, 148), ("desert", 1): (222, 206, 178), ("desert", 0): (212, 199, 178), ("arctic", 1): (226, 230, 232), ("arctic", 0): (212, 216, 218)}

    def marks(self, s, v, x, y, z):
        """Three animals of Patagonia. forest: a kodkod, the small cat of the southern rain forest (rows of dark spots, rings on the tail, lines along the neck);
        desert: a mara (peppered grey, dark rump with a white belt below it); tundra: a Commerson's dolphin (black head, flippers and tail, white between them)"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 5, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        if self.v == "forest":
            k = 1.0 if m else .55
            if z < -40: return to(.7, k) if (z + 2.5 * n) % 11 < 4.2 and v > .22 else 0
            if v < .30: return 0
            u = (s if z > 46 else z) / 6.4; w = v * 7.5 + .8 * (n - .5); row = math.floor(w); u += .5 * (row % 2) + .35 * (n - .5); d = math.hypot((u % 1 - .5) * 1.15, w - row - .5)
            if z > 46 and v > .78: return to(.7, k) if (v * 26 + 1.2 * n) % 3 < 1.2 and b > .3 else 0
            return to(.6, k) if d < .20 + .16 * v * (.5 + b) else -.25 if d < .45 else 0
        if self.v == "desert":
            k = 1.0 if m else .6; e = (9 if z > -12 else 3) + 5 * (n - .5); pep = .5 if vnoise(x, y, z, 2, 7) > .62 else 0
            if z < e:
                if v > .56 + .05 * (n - .5): return to(.3 + .5 * b, k)
                if v > .40: return to(6.0, .9 * k + .1) if z > -58 else 0
            return pep + (.7 * k if z < e + 9 and v > .7 and b > .45 else 0)
        w = self.WHITE(s, v, z, n); lo, hi = (.7, 5.7) if m else (1.8, 4.9)
        return to(hi - .12 * (b > .6) if w else lo + .4 * (b > .7))

    @staticmethod
    def WHITE(s, v, z, n):
        if z > 46: return z < 88 + 10 * (n - .5) - 16 * (v - .5) or v < .34 and z > 98       # white neck base, black above, white throat
        back = 4 - 26 * max(0, .62 - v) / .62 + 7 * (n - .5) + (10 if v > .8 else 0)         # the black of the tail runs forward on the back
        return z > back or v < .16 and z > -40

    def face(self, c, x, y, z, v):
        """the pattern on the head: takes the finished tone and lays the marks of the face over it"""
        r = self.ramp; m = self.male; n = vnoise(x, y, z, 4, 4)
        if self.v == "forest":
            if v > .72 and z < 16 and (x + .6 * n) % 3 < 1.0: return mix(c, r[0], .75 if m else .4)                      # lines over the crown
            if x > 2.8 and z < 17 and (abs(y + .2 - .14 * z) < .7 or abs(y + 3.6 - .10 * z) < .6): return mix(c, r[0], .75 if m else .4)      # two lines on the cheek
            return mix(c, r[5], .45) if v < .55 and z > 9 else c
        if self.v == "desert": return mix(c, r[5], .6 if m else .4) if v < .40 else mix(c, r[1], .35) if z > 15 else c
        return mix(c, r[5 if m else 4], .85) if v < .14 else mix(c, r[0 if m else 1], .72)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and bone in ("head", "jaw") or r == "tongue" or r == "hlid": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west")
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r == "comb":
            t = 2.0 - self.marks(z, .95, x, y, z); return mul(T(max(.4, min(6, t)), .3), 1.08 if face == "top" else .86 if j == rh - 1 else .97)
        if r == "rib": s, v = self.spine(bone, y, z); return mul(T(max(.5, interp(self.TONE, .34) - self.marks(s, .34, x, y, z)), .3), 1.05 if face != "bottom" else .9)
        if r in ("leg", "foot") and self.v == "arctic": return T((1.0 if self.male else 2.0) + (.5 if nr[0] * side < -.5 else 0) - .4 * (y % 5 < 1.1 and 8 < y < 18), .4)
        return super().texel(bone, c, face, i, j, rw, rh)
