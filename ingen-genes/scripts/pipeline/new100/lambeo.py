"""InGen Genes, new dinosaur no. 24 - Lambeosaurus lambei. Few sharp blocks; outline measured on the skeletal by S. Hartman
(skeletaldrawing.com), used only to take measurements.
Identity: the hatchet: a thin tall blade of bone above and in front of the eyes and a spur that points up and backwards, over a long narrow face with a square bill.
Small details: back nearly level from the shoulders to the hips and highest over the hips, neck hanging in a deep curve, long low tail, mitten hands, three hoofed toes, plain small scales (no shields, unlike Corythosaurus).
Against the Corythosaurus: hatchet instead of a helmet, a metre shorter, longer face, no hump over the shoulders, tail longer and lower. Against the Parasaurolophus: blade instead of a tube.
Fact: about 7 m and 2.6 to 3.4 t, femur 1.02 m, scales of 7 to 9 mm all alike, crest hollow, mostly a resonator for the voice, grows late in life; tail stiffened by tendons; low browser.
Disputed: whether small crests are females or young ones. Hypothesis: young ones called higher than the adults (Weishampel 1981).
Guess: colours, calls answered between adults and young, coming to a horn."""
from kit67 import *
from skin import *
import lambeo_head as LH
SP, HIP, SCALE, QUAD, LIKE = "lambeosaurus", 37.5, .80, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [24.4]
SHOW = ("walk", "run", "call", "display", "attack", "eat"); LABEL = dict(call="chama e responde", display="mostra a crista", attack="pisa com as mãos", eat="come no chão")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=7, jaw=4, tooth=6, spine=4, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=1),
    java=["size(7.0, 2.4, 1.5, 0.85, 0.7)", "body(2900, 9.2, 7)", "egg(EggSize.LARGE, 11500, 0x7A4630, 0xE6D2AE)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 45, Defense.FLEE)", "strike(7, 26)", "famousFor(SourceType.BONE)", "answers()"],
    pt=("Lambeossauro", "Cretáceo Sup. · Herbívoro", "Crista oca em forma de machadinha. Quem se perde chama e a manada responde. Toque um chifre de cabra e ele vem.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Lambeosaurus", "Late Cretaceous · Herbivore", "A hollow crest like a hatchet. A lost one calls and the herd answers. Blow a goat horn and they come to you.\n\nDNA: Badlands. Fossil bones are 3x more likely to be his."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.18, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.52, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.2, w=5, fight="hooves")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-66, 33.9, 1.5, 1.5, .9), t4=(-54, 35.4, 2.7, 2.6, 1.6), t3=(-36, 37.2, 4.5, 4.8, 2.9), t2=(-18, 38.2, 6.4, 10.2, 4.7), t1=(-7, 38.2, 7.3, 14.6, 6.3),
          h1=(5, 37.4, 8.5, 18.4, 7.3), b1=(18, 36.4, 9.0, 17.6, 7.5), b2=(28, 33.8, 7.4, 13.2, 6.2))
NK = dict(n0=(25, 34, 8.6, 12.6, 5.3), n1=(36, 30.9, 5.9, 6.6, 3.7), n2=(43, 32.4, 4.5, 5.6, 3.1), n3=(50, 36.6, 3.0, 3.6, 2.5))
PIV = dict(body=(0, 37.5), tail_1=(-7, 38.4), tail_2=(-18, 38.4), tail_3=(-36, 37.4), tail_4=(-54, 35.4), neck_1=(28, 32.6), neck_2=(36, 31), head=(49.6, 37.0))
PITCH = 22


def build(hip=HIP):
    m = D.Model(SP, 2.8, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def frill(bone, key, a, b, h, up=0):
        """thin fold of skin along the spine"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; za, ya, zb, yb = A[0], A[1] + A[2], B[0], B[1] + B[2]; an = -math.degrees(math.atan2(yb - ya, zb - za))
        return [box(key, (1, h + 3, math.hypot(zb - za, yb - ya) + 1), (0, (ya + yb) / 2 - py + h / 2 - 1.5 + up, (za + zb) / 2 - pz), (an, 0, 0), "frill")]

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0), diag=3),
        *frill("body", "frill1", "t1", "h1", 1), *frill("body", "frill2", "h1", "b1", 1), *frill("body", "frill3", "b1", "b2", 1)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(0, 1), diag=1) + frill("neck_1", "frill4", "n0", "n1", 1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 1), ob=2.2, diag=1) + seg("neck_2", "neck3", "n2", "n3", "neck", o=(1, 0), wt=.84, diag=1))
    A, B = PIV["neck_2"], PIV["head"]; LH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), diag=3), *frill("tail_1", "frill6", "t2", "t1", 1)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", True, o=(0, 3)), *frill("tail_2", "frill7", "t3", "t2", 1)])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), box("tailtip", (1, 2, 10), (0, 32.9 - 35.4, -70.4 + 54), (-7, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 4.7, FY[0], 31.0), (22, 0, 0), [box(f"{p}_sh", (4, 13, 7), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 5, 5), (0, -8, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.4, 0), (-34, 0, 0), [box(f"{p}_fore", (3, 12, 4), (0, -5.0, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.8, .1), (12, 0, 0), [box(f"{p}_mitt", (3, 6, 4), (0, -2.6, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (3, 2, 2), (0, -4.6, 1.8), (0, 0, 0), "hoof", .04), box(f"{p}_pinky", (1, 3, 1), (k * 1.8, -1.8, -1.2), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.5, hip - 1, -1), (-24, 0, 0), [box(f"{p}_th", (6, 18, 13), (k * .4, -4.2, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (5, 8, 8), (k * .2, -13.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -16.9, 0), (50, 0, 0), [box(f"{p}_calf", (5, 9, 7), (k * .1, -3.2, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 9, 5), (0, -10, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (4, 8, 5), (0, -3.2, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (6, 3, 6), (0, -7.4, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.1, -16, 4), (-2.1, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -7.6, 2.4])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (2, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.4, 0), (-26, 0, 0), c)


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Lambeo(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # contact call: two notes with the head thrown up and forward, then it holds still and listens, head turned
            k = keyed([(0, f()), (.12, add(f(-.03, 2), n(12, 4), tl(-3))), (.20, add(f(-.01, -4), n(-24, -10), jaw(15), tl(6))), (.34, add(f(-.01, -4), n(-27, -12), jaw(18), tl(7))), (.40, add(f(-.02, -1), n(-12, -4), jaw(4), tl(3))),
                       (.47, add(f(0, -5), n(-28, -14), jaw(19), tl(8))), (.64, add(f(0, -5), n(-30, -14), jaw(20), tl(8))), (.72, add(f(0, -2), n(-18, -6, 14, 16), tl(4))), (.90, add(f(0, -2), n(-18, -6, 16, 20), tl(4))), (1, f())])
            on = lambda t: .21 < t < .34 or .47 < t < .64
            self.put("call", 3.0, lambda t: add(k(t), n(0, 1.3 * S(18 * t), 0, 0, 0) if on(t) else n(), jaw(3 * S(9 * t) if on(t) else 0), tl(0, w, t)), 50, False)
            # shows the hatchet from the side: neck arched, head turned to one flank and the other
            self.put("display", 3.4, lambda t: add(f(-.02, -4), n(-22 + 5 * S(2 * t), 24 + 6 * S(2 * t), 30 * S(t), 34 * S(t), 8 * S(t)), jaw(4 + 4 * S(2 * t)), tl(8, 18, t)), 40)
    return Lambeo(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: a bongo (chestnut, thin white stripes down the flanks); desert: a gemsbok (grey fawn, black band low on the flank, white belly, masked face); tundra: a reindeer (grey brown, pale neck and mantle)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(48, 26, 20), (76, 40, 28), (108, 58, 38), (134, 76, 48), (160, 100, 66), (204, 166, 124), (228, 204, 170)],
            ("forest", 0): [(68, 50, 38), (92, 70, 52), (116, 90, 68), (134, 107, 82), (154, 128, 102), (190, 166, 138), (212, 194, 168)],
            ("desert", 1): [(78, 66, 56), (112, 96, 82), (146, 128, 110), (170, 152, 132), (192, 176, 156), (226, 216, 200), (242, 236, 224)],
            ("desert", 0): [(106, 88, 70), (134, 114, 92), (160, 140, 114), (180, 160, 133), (198, 180, 154), (222, 208, 186), (236, 226, 208)],
            ("arctic", 1): [(38, 36, 38), (58, 54, 54), (80, 74, 72), (102, 95, 91), (128, 121, 115), (182, 178, 172), (218, 216, 210)],
            ("arctic", 0): [(66, 60, 56), (88, 81, 76), (110, 102, 96), (130, 122, 115), (152, 144, 137), (190, 184, 177), (214, 209, 203)]}
    # crest, eye
    HEADC = {("forest", 1): ((196, 142, 74), (226, 164, 60)), ("forest", 0): ((150, 122, 88), (176, 132, 70)), ("desert", 1): ((190, 128, 92), (222, 168, 72)), ("desert", 0): ((176, 148, 116), (176, 134, 78)),
             ("arctic", 1): ((132, 150, 164), (222, 176, 84)), ("arctic", 0): ((140, 134, 128), (166, 140, 98))}
    # rim of the crest, its foot
    X_ = {("forest", 1): ((58, 34, 28), (118, 66, 42)), ("forest", 0): ((96, 76, 58), (120, 94, 70)), ("desert", 1): ((48, 40, 38), (150, 122, 100)), ("desert", 0): ((126, 104, 84), (166, 144, 118)),
          ("arctic", 1): ((226, 228, 226), (92, 90, 92)), ("arctic", 0): ((178, 172, 164), (116, 108, 102))}
    HORN = (72, 62, 54)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        k = .85 if self.male else .4
        if self.v == "forest":                                                                       # white chevron before the eye and a spot on the cheek
            if part == "head" and abs(z - 10.6 - (y - 4) * .35) < .8 and .30 < v < .78: return mix(col, (236, 222, 196), k)
            return mix(col, (236, 222, 196), k * .8) if (y + 2.6) ** 2 + (z - 4.4) ** 2 < 2.2 else col
        if self.v == "desert":                                                                       # black mask through the eye down to the bill, white face
            if abs(y - 5.4 + abs(z - 6) * .34) < 1.5 and z > -3 and part == "head": return mix(col, (40, 34, 34), k)
            return mix(col, self.ramp[6], .6 * k) if z > 9 or v < .35 else col
        return mix(col, self.ramp[5], .55 * k) if z < 2.5 + 2 * vnoise(x, y, z, 4, 2) and v < .75 else col       # pale throat and nape

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 6, 1); k = 1 if m else .5
        if self.v == "forest":
            if s is None and z < 27 and .27 < v < .86:                                                 # thin broken stripes that lean with the ribs
                q = (z + 2.2 * (n - .5) - (v - .5) * 5 + 200) % 6.4
                if q < 1.05 and vnoise(x, y, z, 3, 8) > .26: return mix(col, (238, 226, 200), .82 * k)
            return mix(col, self.ramp[0], .5 * k) if v > .90 else col
        if self.v == "desert":
            if s is None:
                if v < .20 + .03 * (n - .5): return mix(col, self.ramp[6], .8 * k)                   # white belly under a dark band
                if v < .33 + .05 * (n - .5): return mix(col, (44, 38, 38), .86 * k)
            elif v < .24 and s > 5: return mix(col, (44, 38, 38), .75 * k)                             # dark stripe down the throat
            return mix(col, (44, 38, 38), .6 * k) if v > .93 else col
        e = 21 + 5 * (n - .5) + (v - .5) * 8                                                          # pale neck that ends in a ragged mantle
        if s is not None or z > e: return mix(col, mul((214, 208, 198), .80 + .30 * sum(col) / 420), (.82 if v > .28 else .9) * (1 if m else .45))
        return mix(col, self.ramp[5], .5 * k) if s is None and z < -4 and v < .30 else col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "crest", "l_lid", "r_lid"): return LH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "frill": return mul(mix(self.ramp[1], self.X[0], .4 if m else .15), .78 if math.floor(z) % 3 == 0 else 1)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            return self.overlay(T(interp(self.TONE, v - self.LOW[self.v])), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (18 if bone[0] == "b" else 15); v = max(.38, min(.85, y / 44))
            if not out: return T(4.0, .3)
            col = T(round(interp(self.TONE, v)) if hi else 2.4 + .8 * y / 18, .35)
            if self.v == "desert" and not hi: return mix(col, self.ramp[6], .55 if m else .3) if y < 13 else mix(col, (44, 38, 38), .8 if m else .35) if y < 16 else col      # white stockings under a black garter
            return self.overlay(col, None, z if bone[0] == "b" else 40, max(v, .42), x, y, c, face, i, j) if hi else col
        if r == "foot": return T(1.6 if self.v != "desert" else 4.6, .3)
        if r == "hoof": return mul((92, 82, 70), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
