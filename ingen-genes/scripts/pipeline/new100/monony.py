"""InGen Genes, new dinosaur no. 57 - Mononykus olecranus. Few sharp blocks; proportions compared with the silhouettes of its near relatives Shuvuuia (FunkMonk, CC0) and
Manipulonyx (C. Marchant, CC BY 4.0) on phylopic.org, used only to take measurements. 1 model pixel = 0.75 cm.
Identity: a long-legged runner the size of a turkey with a slim, almost toothless snout, large eyes, and arms no longer than its snout that end in one thick claw.
Against the Sinosauropteryx: no rings, legs half as long again, one claw instead of three fingers; against the Caudipteryx: long tail, no wings, no fan; against the ostrich mimics: a quarter of the length.
Fact: 1 to 1.2 m, about 3.5 kg; Nemegt Formation, Mongolia, 70 million years ago; upper arm and forearm short and very strong, wrist bones fused, breast bone with a keel (Perle et al. 1993);
the arm swings back and down like that of anteaters and pangolins, which open wood and nests (Senter 2005; Leedham et al. 2026), and fossil wood with termite borings is known from its rocks; the near relative Shuvuuia had hollow
filaments, large eyes made for the dark and, as some read its ear, the hearing of a barn owl (Choiniere et al. 2021; questioned in 2025).
Guess: the long tongue, the ring of short feathers round the face, and all colours: after three mammals that live on ants and termites, the numbat, the aardwolf and the tamandua."""
from kit67 import *
from skin import *
import raptor as R67, monony_head as MH
from fold import fold
SP, HIP, SCALE = "mononykus", 50.0, .12
SHUT = (0, 0, 0); SHUTX = .40; PITCH = 14
SHOW = ("walk", "termites", "run"); LABEL = dict(run="corre", termites="abre o tronco e lambe os cupins", attack="bica", idle="vigia e escuta", call="chama")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:feather", 0, 2), ("minecraft:chicken", 0, 1), ("minecraft:bone", 0, 1)],
    parts=dict(skull=2, jaw=2, claw=8, spine=3, ribcage=4, pelvis=3, hindlimb=6, forelimb=7, tail=2, skin_feather=2, egg=1),
    java=["size(1.1, 0.58, 0.36, 0.90, 0.2)", "body(3.5, 11.0, 1)", "egg(EggSize.SMALL, 6000, 0xD8C6A2, 0x8A5A36)",
          "life(Diet.OMNIVORE, Social.PAIR, Hunt.NONE, Activity.NOCTURNAL, 65, 45, Defense.FLEE)", "strike(4, 12)", "famousFor(SourceType.BONE)", "termites(0.78)"],
    pt=("Mononykus", "Cretáceo Sup. · Insetívoro", "Um só dedo em cada mão: a garra abre troncos e a língua comprida lambe os cupins.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Mononykus", "Late Cretaceous · Insectivore", "One finger on each hand: the claw opens logs and the long tongue laps up termites.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(.50, .84, .62, .20, .03, .022, 2, 2.5, 34), run=(.25, 1.20, .27, .36, .10, .045, 9, 1.5, 50), stalk=(.80, .78, .70, .20, .12, .006, 5, 1.5, 24),
             t=.75, tail=(1, .8, .7, .6), wave=5, strike="kick")
# z, y, up, down, half width
ST = dict(t7=(-86, 41.0, .4, .4, .4), t6=(-75, 44.0, .6, .6, .6), t5=(-63, 46.2, .9, .9, .8), t4=(-50, 47.8, 1.3, 1.3, 1.1), t3=(-36, 49.0, 2.05, 2.0, 1.5), t2=(-22, 50.0, 2.8, 3.0, 2.0), t15=(-12, 50.6, 3.7, 4.2, 2.6), t1=(-4, 50.4, 5.2, 6.4, 3.3),
          h1=(3.5, 49.6, 6.9, 8.4, 3.8), b1=(11.5, 49.8, 7.3, 8.0, 4.1), b2=(18.5, 50.8, 6.3, 7.2, 3.8), b3=(24.5, 52.2, 4.4, 5.2, 2.8))
NK = dict(n0=(23.6, 53.2, 3.4, 4.0, 2.5), n1=(30.0, 57.4, 2.5, 2.6, 2.0), n2=(33.4, 63.4, 2.2, 2.2, 1.8), n3=(35.6, 69.0, 2.4, 2.4, 1.8))
PIV = dict(body=(0, 50), tail_1=(-4, 50.4), tail_2=(-12, 50.6), tail_3=(-22, 50.0), tail_4=(-50, 47.8), neck_1=(24.4, 53.6), neck_2=(30.0, 57.2), neck_3=(33.3, 63.2), head=(35.9, 69.4))
SHAG = dict(  # bone: rows of overlapping locks: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 21.0, -3.0, 6, 5, 2, 7, 11, 1), ("chest", 19.0, 5.0, 4, 3, 2, 6, 13, -1)],
    tail_1=[("tback", -5.5, -10.0, 2, 4, 2, 6, 11, 1), ("tlow", -6.0, -10.0, 2, 4, 2, 6, 12, -1)],
    tail_2=[("tbacl", -13.0, -20.0, 3, 3, 2, 6, 10, 1), ("tlox", -13.5, -20.0, 3, 3, 2, 6, 11, -1)],
    tail_3=[("tbacm", -23.5, -47.0, 6, 2, 2, 6, 9, 1), ("tloy", -23.5, -47.0, 6, 2, 2, 6, 9, -1)],
    tail_4=[("tbacn", -52.0, -80.5, 7, 1, 2, 6, 8, 1), ("tloz", -52.5, -79.0, 7, 1, 2, 6, 10, -1)])
MANE = dict(  # the same along the neck: name, from, to, places along the way, width, length, lift, sign
    neck_1=[("mane", "n0", "n1", (.35, .85), 3, 5, 16, 1), ("beard", "n0", "n1", (.55, .95), 3, 5, 17, -1)],
    neck_2=[("manf", "n1", "n2", (.35, .85), 3, 4, 17, 1), ("bearf", "n1", "n2", (.4, .9), 2, 4, 17, -1)],
    neck_3=[("mang", "n2", "n3", (.35, .85), 3, 4, 18, 1), ("bearg", "n2", "n3", (.5,), 2, 4, 16, -1)])


def hb(key, size, c, rot=(0, 0, 0), role="skin", inflate=0.0, **tag):
    """a box in model pixels, painted with 2 x 2 texels per pixel (half pixels allowed)"""
    return fine([box(key, tuple(2 * v for v in size), tuple(2 * v for v in c), rot, role, inflate * 2, **tag)], 2)[0]


def build(hip=HIP):
    m = D.Model(SP, .60, shadow=.22); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 7, 5), (3.3, -1.2, 19.4), (-24, 8, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1, ob=3), *mane("neck_1")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)), *mane("neck_2")])
    bone("neck_3", "neck_2", [*seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .8)), *mane("neck_3")])
    MH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1.5)), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t2", "t15", "tail", o=(0, 1)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t3", "t2", "tail", o=(0, 1), wb=.92), *seg("tail_3", "tail4", "t4", "t3", "tail", o=(0, 1), wb=.94), *shag("tail_3")])
    bone("tail_4", "tail_3", [*[c for n, a, b in (("tail5", "t5", "t4"), ("tail6", "t6", "t5"), ("tail7", "t7", "t6")) for c in rod(n, a, b)], *shag("tail_4")])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail: one box per stretch"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


SEED = 11


def shag(bone):
    """down in soft locks that lie on each other like tiles and point backwards"""
    pz, py = PIV[bone]; out = []; X = sorted(ST.values())
    for n, z0, z1, N, w, h, L, lift, up in SHAG[bone]:
        f = lambda q: interp([(s[0], s[1] + (s[2] if up > 0 else -s[3])) for s in X], q)                                                      # noqa: B023,E731
        for i in range(N):
            z = z0 + (z1 - z0) * i / (N - 1); sl = math.degrees(math.atan2(f(z + 2) - f(z - 2), 4))
            g = lambda q: rnd(i * 7 + SEED, q, sum(map(ord, n)))                                      # small differences, so that no two faces lie in one plane    # noqa: B023,E731
            out.append(box(f"{n}{i}", (w, h, L), (0, f(z) - py - up * (.3 + .2 * g(2)), z - pz), (-sl + up * (lift + 3 * g(3)), 0, 0), "lock" if up > 0 else "lockdown", -.01 - .17 * g(1)))
    return out


def mane(bone):
    """locks along the raised neck, tips towards the body"""
    pz, py = PIV[bone]; out = []
    for n, a, b, at, w, L, lift, up in MANE[bone]:
        A, B = NK[a], NK[b]; u = math.atan2(B[1] - A[1], B[0] - A[0]); r = 2 if up > 0 else 3
        for i, q in enumerate(at):
            g = lambda k: rnd(i * 7 + SEED, k, sum(map(ord, n))); z, y, h = (A[j] + (B[j] - A[j]) * q for j in (0, 1, r)); h -= .35 + .2 * g(2)               # noqa: B023,E731
            out.append(box(f"{n}{i}", (w, 2, L), (0, y + up * h * math.cos(u) - py, z - up * h * math.sin(u) - pz), (-math.degrees(u) + up * (lift + 3 * g(3)), 0, 0), "lock" if up > 0 else "lockdown", -.01 - .17 * g(1)))
    return out


def arm(m, s, k):
    """short as the snout and very strong: thick upper arm in down, a long elbow, one finger with one great claw"""
    m.add(f"{s}_arm", "body", (k * 3.0, -4.6, 21.2), (52, 0, k * 5), [box(f"{s}_upper", (2, 6, 4), (k * .2, -1.9, 0), (0, 0, 0), "arm", -.05), box(f"{s}_tuft", (1, 5, 3), (k * .9, -2.6, -1.2), (12, 0, 0), "armdown", -.06)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -4.8, 0), (-92, 0, 0), [hb(f"{s}_lower", (2, 4, 2.5), (0, -1.8, 0), (0, 0, 0), "hand", -.05), hb(f"{s}_elbow", (1.5, 2.5, 1.5), (0, .3, -1.2), (24, 0, 0), "hand", -.03)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -3.7, 0), (-6, 0, 0), [hb(f"{s}_palm", (2, 2.5, 2), (0, -.7, 0), (0, 0, 0), "hand", .06),
        hb(f"{s}_c0", (1.5, 3, 2), (0, -2.9, .1), (8, 0, 0), "claw", .02), hb(f"{s}_c1", (1, 3, 1.5), (0, -5.1, -.3), (22, 0, 0), "claw", .05), hb(f"{s}_c2", (.5, 2.5, 1), (0, -7.0, -1.35), (40, 0, 0), "claw", .08)])


def leg(m, s, k, hip):
    """thigh 17 pixels, shin 24, middle foot 17, three short toes: the leg of a sprinter"""
    m.add(f"{s}_thigh", None, (k * 2.8, hip, 0), (-46, 0, 0), [
        box(f"{s}_th1", (4, 11, 8), (k * .5, -4.0, -1.0), (4, 0, 0), "thigh", .1), box(f"{s}_th2", (3, 9, 7), (k * .4, -11.0, .1), (-3, 0, 0), "thigh", .1), box(f"{s}_th3", (2, 7, 4), (k * .4, -11.0, -3.6), (16, 0, 0), "thigh", -.08)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -17.0, 0), (76, 0, 0), [box(f"{s}_calf", (3, 9, 5), (k * .1, -3.6, -.8), (4, 0, 0), "thigh", .05), box(f"{s}_calf2", (3, 6, 4), (k * .1, -9.6, -.5), (5, 0, 0), "thigh", -.12),
        box(f"{s}_cuff", (2, 3, 3), (k * .05, -13.0, -.4), (6, 0, 0), "thigh", .05), box(f"{s}_shank", (2, 12, 2), (0, -18.4, -.1), (0, 0, 0), "shin", -.12)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -24.0, 0), (-42, 0, 0), [hb(f"{s}_hock", (2, 2, 2.5), (0, .1, -.15), (0, 0, 0), "foot"), hb(f"{s}_meta", (1.5, 17, 2), (0, -8.4, 0), (0, 0, 0), "foot"), box(f"{s}_hallux", (1, 1, 2), (-k * .8, -14.8, -1.2), (-18, 0, 0), "claw", -.16)])
    t = [box(f"{s}_pad", (2, 1, 2), (0, -.5, .1), (0, 0, 0), "foot", .1)]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * .8, 20, 4), ("4", k * .8, -20, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5, 0), (0, ya, 0), "foot", {"3": .0, "2": -.02, "4": -.04}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .6) + (0, -.6, 0), (6, ya, 0), "claw", -.16)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -17.0, 0), (12, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(R67.Coat):
    HIPV = .82; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": .06, "desert": .06, "arctic": .04}; HORN = (74, 62, 54)
    # forest: numbat, rust with white bars over a dark rump; desert: aardwolf, sand with black stripes; tundra: tamandua, cream with a black waistcoat
    RAMP = {("forest", 1): [(66, 40, 30), (104, 60, 38), (142, 82, 48), (168, 104, 62), (190, 134, 92), (222, 198, 166), (238, 224, 200)],
            ("forest", 0): [(74, 56, 46), (104, 80, 62), (132, 104, 80), (154, 126, 98), (176, 150, 122), (212, 196, 172), (230, 218, 198)],
            ("desert", 1): [(136, 104, 62), (172, 136, 86), (198, 162, 108), (214, 182, 130), (226, 200, 154), (240, 226, 196), (247, 238, 218)],
            ("desert", 0): [(128, 110, 84), (156, 137, 107), (178, 158, 127), (194, 176, 146), (209, 193, 166), (229, 219, 199), (239, 231, 216)],
            ("arctic", 1): [(168, 136, 88), (202, 170, 118), (222, 194, 146), (233, 210, 168), (240, 222, 188), (247, 236, 212), (251, 245, 230)],
            ("arctic", 0): [(158, 142, 118), (188, 172, 146), (206, 191, 166), (218, 205, 183), (227, 217, 199), (238, 231, 218), (244, 239, 230)]}
    # ridge, eye; leg
    X = {("forest", 1): ((44, 30, 26), (190, 122, 46), (112, 86, 70)), ("forest", 0): ((58, 46, 40), (168, 116, 62), (112, 94, 80)),
         ("desert", 1): ((40, 32, 30), (214, 152, 58), (58, 48, 44)), ("desert", 0): ((84, 70, 60), (184, 138, 74), (92, 78, 68)),
         ("arctic", 1): ((34, 30, 32), (184, 120, 60), (150, 118, 96)), ("arctic", 0): ((78, 70, 68), (160, 116, 72), (136, 116, 100))}
    HEADC = {k: v[:2] for k, v in X.items()}; LEG = {k: v[2] for k, v in X.items()}; EXTRA = X
    # stripe through the eye, face, snout, rim of the face
    FACE = {("forest", 1): ((46, 32, 28), (238, 226, 204), (120, 72, 46), (92, 54, 36)), ("forest", 0): ((66, 52, 46), (222, 208, 186), (118, 92, 72), (96, 74, 58)),
            ("desert", 1): ((72, 56, 44), (232, 210, 168), (52, 42, 40), (150, 116, 72)), ("desert", 0): ((110, 92, 74), (222, 206, 178), (92, 78, 70), (142, 122, 96)),
            ("arctic", 1): ((96, 72, 54), (249, 240, 220), (206, 172, 130), (214, 180, 128)), ("arctic", 0): ((126, 108, 92), (240, 233, 220), (190, 168, 142), (192, 174, 148))}

    def marks(self, s, v, x, y, z): return 0

    def over(self, bone, s, v, x, y, z):
        """what is painted over the ramp; None = nothing"""
        m = int(self.male); f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 4, 1) - .5; R, r = self.ramp, self.ridge
        if self.v == "forest":
            if s < -14: return mul(R[6] if rnd(math.floor(x + 9), math.floor(y / 2), math.floor(z)) > .74 else mix(R[1], R[4], .5 + n), f) if m else mul(mix(R[1], R[3], .5 + n), f)      # grizzled brush
            d = max(0, min(1, (17 - s) / 14)) * max(0, min(1, (v - .22) * 3))                                       # darker towards the rump
            if s < 17 and v > .30 + .1 * n and (s + .8 * n + 1.6 * (1 - v)) % 4.4 < (1.35 if m else 1.0): return mul(R[6 if m else 5], f)
            return mul(mix(R[2 if v > .5 else 3], r, .85 * d), f) if v > .28 and d > .02 else None
        if self.v == "desert":
            if s < -58: return mul(mix(R[2], r, min(1, (-s - 58) / 5)), f)
            if v > .90 and s > -30: return mul(mix(R[0], r, .75 if m else .35), f)                                  # crest along the back
            if v > .16 and -46 < s < 25 and (s + 1.4 * n + 2.4 * (1 - v)) % 6.4 < (1.5 if m else 1.0): return mul(mix(R[1], r, .92 if m else .55), f)
            return None
        k = min(19 - s + 2.2 * n - 3 * abs(v - .45), s + 11 + 2 * n)                                                 # the waistcoat ends in a wavy edge
        if k > 0: return mul(mix(r, R[0], .10 if m else .40), f * (1.1 if v > .85 else 1))
        return None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "tongue", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); K_ = (self.v, m)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r in ("lock", "lockdown"):                                                            # strands: every other line a shade darker, pale loose tips
            s, v = self.spine(bone, y, z); v = .93 if r == "lock" else .06; p = self.over(bone, s, v, x, y, z)
            t = p if p is not None else mul(self.ramp[1 if r == "lock" else 5], 1); g = .9 if (i if face in ("top", "bottom") else j) % 2 else 1.04
            return mul(mix(t, self.ramp[3 if r == "lock" else 6], .30) if nz < .2 and p is None else t, g)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); p = self.over(bone, s, max(0, min(1, v)), x, y, z)
            if p is not None: return p
        out = nr[0] * (1 if x > 0 else -1)
        if r in ("arm", "armdown"):
            return mul(mix(self.ridge, self.ramp[0], .15) if self.v == "arctic" and m else self.ramp[2 if r == "arm" else 1], f * (1 if out > -.4 else .9) * (.88 if r == "armdown" and j % 2 else 1))
        if r in ("shin", "foot", "hand"): return mul(self.LEG[K_], (1.14 if j % 2 else .93) * (.85 if face == "bottom" else 1))
        if r == "thigh":
            low = max(0, min(1, (30 - y) / 6)); f *= .88 if (math.floor(y) + (math.floor(z) // 2)) % 3 == 0 else 1.03           # strands of down
            if self.v == "arctic" and y + .5 * vnoise(x, y, z, 3, 2) > 44: return mul(mix(self.ridge, self.ramp[0], .10 if m else .40), f)
            if self.v == "forest" and out > -.5 and y > 40 and (z + .5 * (y - 40)) % 4.4 < (1.2 if m else .8): return mul(self.ramp[6 if m else 5], f)
            if self.v == "desert" and out > -.5 and (y + .4 * z) % 6 < (1.4 if m else .9): return mul(mix(self.ramp[1], self.ridge, .85 if m else .5), f)
            if out > -.5: return mul(mix(mix(self.ramp[3], self.ramp[2], .4 if nz > .5 else 0), self.LEG[K_], .7 * low if self.v != "arctic" else 0), f)
        return super().texel(bone, c, face, i, j, rw, rh)


def maker(sp):
    """light and springy; stands still for long, turns the head like an owl to listen, then moves all at once"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731
    lap = lambda x: {"tongue": [0, 0, -9.0 * x]}                                                                                     # noqa: E731

    class Monony(GL.Light):
        deep = False

        def put(self, name, length, pose, n=16, loop=True):
            super().put(name, length, pose, n, loop); B = self.A[name]["bones"]
            if "tongue" in B: B["tongue"] = {"position": B["tongue"]["rotation"]}                                                 # the tongue slides, it does not turn

        def attack(self):
            super().attack(); self.termites()

        def termites(self):
            """leans on the trunk with the head turned aside, hooks six times left and right (hits at tick 14, 22, 30, 38, 46, 54 of 120), jumps back a step (62), tilts the head and laps with the tongue (74 to 110)"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; T = 6.0; at = lambda k: k / 120                       # noqa: E731
            hit, pull, cock = (112, 2, 52, 4), (34, 6, -14, 26), (84, 14, -20, -24); back = lambda z, y=0: {"root": [0, y, z]}         # noqa: E731
            low = add(s(-.10, (.16, -.20)), body(2), n(-26, 4)); keys = [(0, s(0)), (at(6), add(low, n(0, 0, 14, 62, 6), arms(*cock)))]; arm = [(0, arms()), (at(8), arms(*cock))]
            for i in range(6):
                h = 14 + 8 * i; l = i % 2 == 0; side = 1 if i < 3 else -1; one = lambda p, q: add(arms(*p, l=1, r=0), arms(*q, l=0, r=1)) if l else add(arms(*q, l=1, r=0), arms(*p, l=0, r=1))      # noqa: B023,E731
                keys += [(at(h - 1.5), add(low, body(-3, (5 if l else -5)), n(3, 0, 14 * side, 60 * side, 6 * side))), (at(h + 3), add(low, body(3, (-6 if l else 6), (3 if l else -3)), n(-2, 4, 14 * side, 64 * side, 9 * side)))]
                arm += [(at(h - 3), one(cock, pull)), (at(h), one(hit, cock)), (at(h + 4), one(pull, cock))]
            see = add(s(-.10, (.12, -.12)), back(13)); lick = add(s(-.26, (.12, -.12)), back(13), body(6), n(12, 10))
            keys += [(at(58), add(low, n(0, 0, -8, -30))), (at(61), add(s(.02, (.02, -.05)), back(7, 1.5), n(-8, 0))), (at(64), add(see, n(-6, 8, 6, 8, 34))), (at(70), add(see, n(-6, 8, -4, -6, -30))), (at(75), lick), (at(110), lick), (1, s(0))]
            arm += [(at(62), arms(20, 10, 10)), (1, arms())]; f, a = keyed(keys), keyed(arm)

            def pose(t):
                k = t * 120; q = max(0.0, S((k - 76) / 4)) if 76 < k < 110 else 0; w = 1 if 76 < k < 110 else 0
                return add(f(t), a(t), jaw(5 * w + 3 * q), lap(q), n(2.5 * w * S((k - 76) / 17), 5 * w * S((k - 76) / 23), 4 * w * S((k - 76) / 34), 4 * w * S((k - 76) / 34)), tail(-.4 * f(t)["body"][0], 5, 3 * t))
            self.put("termites", T, pose, 120, False)

        def stand(self, y=0.0, dz=(0, 0), meta=-10):
            return super().stand(-.24, (.02, -.14), meta) if y == -.16 and self.deep else super().stand(y, dz, meta)                                                      # long legs: it squats to reach the ground

        def calm(self):
            self.deep = True; super().calm(); self.deep = False; s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(2 * t)), {"neck_1": [-.8 * S(2 * t), 0, 0]})                                          # noqa: E731
            # idle: listens with the head tilted to one side and the other, laps its snout, preens, shakes the coat
            look = keyed([(0, n()), (.03, n(-8, 8, 10, 30, 0)), (.10, n(-8, 8, 10, 30, 0)), (.12, n(-6, 10, 14, 34, 32)), (.21, n(-6, 10, 14, 34, 32)), (.235, n(-6, 10, -14, -40, -28)), (.33, n(-6, 10, -14, -40, -28)), (.36, n()), (.45, n(-2, 4)),
                          (.51, n(8, 34, 74, 66, 10)), (.66, n(10, 38, 74, 66, 10)), (.71, n()), (.87, n(4, 4)), (.90, n(-8, 6, 0, 0, 22)), (.97, n(-8, 6, 0, 0, 22)), (1, n())])

            def idle(t):
                p = 1 if .52 < t < .65 else 0; q = wave(t, .75, .86); b = S(44 * t); lk = max(0, S(26 * t)) if .37 < t < .45 else 0
                return add(s(-.02 + .010 * S(3 * t) - .03 * q), breathe(4 * t), look(t), n(5 * p * S(30 * t), 6 * p * S(30 * t)), jaw(5 * p * max(0, S(30 * t)) + 5 * lk), lap(.55 * lk), body(0, 0, 10 * q * b), n(0, 0, 0, 0, -15 * q * b),
                           tail(4 * q, w + 12 * q * S(20 * t), 3 * t), arms(4 * S(2 * t) + 8 * q * b, 10 * q, 5 * S(2 * t)))
            self.put("idle", 9.0, idle, 220)
            # call: three soft hoots, the neck swells upward
            f = keyed([(0, s(0)), (.12, add(s(-.05), n(12, -6), body(4))), (.24, add(s(.0), n(-14, 14), body(-6), tail(9))), (.84, add(s(.0), n(-14, 14), body(-6), tail(9))), (1, s(0))])
            self.put("call", 1.8, lambda t: add(f(t), jaw(9 * max(0, S(3 * (t - .22) / .62)) if .22 < t < .84 else 0), n(7 * abs(S(1.5 * (t - .22) / .62)) if .22 < t < .84 else 0), tail(0, 4, 2 * t)), 54, False)
            # threat: rears up, both claws spread and hooking the air, tail up
            self.put("display", 1.5, lambda t: add(s(-.05 + .02 * S(2 * t), (.10, -.10)), body(-20, 5 * S(t)), n(-2 + 4 * S(2 * t), 24, 5 * S(t), 9 * S(t)), jaw(16 + 5 * S(3 * t)), tail(16, 14, t),
                                                  arms(66 + 24 * S(2 * t), 40, 30, 10, l=1, r=0), arms(66 - 24 * S(2 * t), 40, 30, 10, l=0, r=1)), 48)
    return Monony(sp)


def post(mk): fold(mk)
