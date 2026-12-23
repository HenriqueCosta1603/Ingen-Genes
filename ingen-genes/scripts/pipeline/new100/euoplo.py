"""InGen Genes, new dinosaur no. 12 - Euoplocephalus tutus. Few sharp blocks; outline measured on the silhouette by A. A. Farke
(phylopic.org 5b062105), skull and armour after Arbour and Currie (2013, PLoS ONE 8(5) e62421).
Identity: low arched back in cross bands of keeled bones, tall cones on the shoulders, two bone collars on a short neck, the front half
of the tail bends and the back half is a stiff handle with a small round club.
Small details: head wider than long and tiled, pyramid horns at its back corners, tongue-shaped horns below the cheeks, eyelids of bone,
limbs without armour, three hoofed toes on the hind foot, nostrils at the front.
Against the Ankylosaurus: three quarters as long and half as heavy, arched instead of flat, nostrils in front instead of at the sides, small club.
Fact: 5.3 to 5.5 m, about 2 t, skull 41 cm long and 48 cm wide (AMNH 5403), bony eyelid (palpebral), handle held level above the ground.
Large clubs could break bone, small ones could not (Arbour 2009): in game only a grown one breaks a leg.
Guess: colours, larger club and shoulder cones of the male, living alone."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD, LIKE = "euoplocephalus", 23.0, .76, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20
FY = [15.0]
SHOW = ("walk", "run", "eat", "display", "attack", "idle"); LABEL = dict(display="agacha e vira a clava", attack="golpe baixo, na canela", eat="come do chão")
LIDS = dict(attack=((.12, 0), (.20, 1), (.52, 1), (.62, 0)))
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=4, jaw=3, tooth=4, spine=4, ribcage=3, pelvis=3, tail=6, forelimb=3, hindlimb=3, egg=1),
    java=["size(5.4, 1.65, 1.6, 0.50, 0.45)", "body(2000, 5.5, 13)", "armor(15)", "egg(EggSize.MEDIUM, 10000, 0x55604A, 0xE0D2A8)",
          "life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 25, 15, Defense.STAND)", "strike(8, 26)", "famousFor(SourceType.BONE)", "warns()", "clubs()"],
    pt=("Euoplocéfalo", "Cretáceo Sup. · Herbívoro", "Blindado até nas pálpebras. Abaixa o corpo e bate a clava na canela: o adulto quebra a perna de quem ataca.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Euoplocephalus", "Late Cretaceous · Herbivore", "Armoured down to its eyelids. It crouches and swings its club at the shins: an adult breaks the attacker's leg.\n\nDNA: Badlands. Fossil bones are 3x more likely to be his."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.10, .56, .70, .13, .012, .8, 3.0, 14, WALK), run=(.50, .68, .50, .19, .020, 1.4, 2.6, 20, TROT), t=1.3, w=8, fight="club")
# z, y, up, down, half width; 13.5 px of the silhouette = 1 px; 113 px = nose to club
ST = dict(t5=(-47, 17.9, 1.3, 1.3, 1.3), t4=(-36, 17.9, 1.5, 1.6, 1.6), t3=(-27, 18.4, 2.3, 2.4, 3.2), t2=(-18, 19.8, 3.6, 3.7, 5.8), t1=(-9, 23, 5.9, 6.2, 9.2),
          h1=(3, 24, 9.2, 9.4, 12.2), b1=(15, 24, 9.9, 10.0, 13.2), b2=(26, 23, 9.0, 9.8, 11.2), b3=(35, 21.2, 6.6, 8.0, 7.6))
NK = dict(n0=(33, 21.4, 6.2, 7.8, 7.2), n1=(46, 19.2, 3.3, 3.5, 4.3))
PIV = dict(body=(0, 23), tail_1=(-9, 23), tail_2=(-18, 19.8), tail_3=(-27, 18.4), tail_4=(-36, 17.9), club=(-46, 17.9), neck_1=(34, 24.2), head=(45.4, 19.4))
WT = .56
# the bands across the back: z, then per keeled bone (share of the half width, size); the tallest stand on the shoulders
BAND = [(28.5, ((.24, 4), (.70, 4))), (21.5, ((.22, 4), (.66, 4))), (14.5, ((.22, 3), (.62, 4))), (7.5, ((.22, 3), (.62, 4))), (.8, ((.22, 3), (.64, 3))), (-5.4, ((.24, 3), (.66, 3))),
        (-12.4, ((.30, 3),)), (-17.0, ((.32, 3),)), (-22.6, ((.34, 2),)), (-29.4, ((.36, 2),))]
SIDE = [(28, 5), (21, 5), (14, 5), (7, 5), (0, 4), (-6.6, 4), (-13, 4), (-20.4, 3), (-25.4, 3), (-31, 2)]


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    q = sorted(list(ST.values()) + [NK["n1"]]); g = lambda i, v: interp([(s[0], s[i]) for s in q], v)
    c, u, d, w = (g(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(g(1, z + 4) + g(2, z + 4) - g(1, z - 4) - g(2, z - 4), 8)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def owner(z): return "body" if z > -9 else "tail_1" if z > -18 else "tail_2" if z > -27 else "tail_3"


def blade(key, p, lean, splay, h):
    """tall keeled bone of the shoulders and collars: a slab with a pointed top leaning back, one step taller in the male"""
    a, k = math.radians(lean), math.radians(-splay); up = np.array([math.sin(k), math.cos(k) * math.cos(a), -math.cos(k) * math.sin(a)]); f = np.array([0, math.sin(a), math.cos(a)]); X = np.cross(up, f); p = np.array(p, float)
    u, v = (up + f) / math.sqrt(2), (f - up) / math.sqrt(2); R, RD = euler(np.column_stack([X, up, f])), euler(np.column_stack([X, u, v]))
    return pair(key, (2, h, 4), p + up * (h / 2 - 1.2), R, "cone", .02) + pair("pf_" + key, (2, 3, 3), p + up * (h - 1.2), RD, "conetip", -.03) + pair("pm_a" + key, (2, 2, 4), p + up * (h - 1.0), R, "cone", -.02) + pair("pm_b" + key, (2, 3, 3), p + up * h, RD, "conetip", -.03)


def bands(bone):
    out = []; pz, py = PIV[bone]
    for n, (z, row) in enumerate(BAND):
        if owner(z) != bone: continue
        for i, (f, s) in enumerate(row):                                                         # keel: a square bar on its edge, more than half sunk into the skin
            x, y, t, sl = at(z, f); L = 5 if z > -9 else 4
            if n < 2 and i == 0: out += blade(f"cone{n}", (x, y - py, z - pz), 10, -10, 3); continue
            out += pair(f"kb{n}_{i}", (s, s, L), (x, y - py - (.30 if s > 3 else .22) * s, z - pz), (sl, 0, 45 + t), "osteo")
    for n, (z, s) in enumerate(SIDE):
        if owner(z) != bone: continue
        x, _, _, _ = at(z, 1); c = interp([(q[0], q[1]) for q in sorted(ST.values())], z); out += pair(f"side{n}", (s, 2, s), (x - .5, c - py + .5, z - pz), (0, 45, -6), "side")
    return out


def collar(key, z, y0, w, h, tall):
    """half ring of bone, open below: a top plate and two side plates, each with a keeled bone on it"""
    return [box(key, (w, 2, 4), (0, y0, z), (14, 0, 0), "ring"), *pair(key + "s", (2, h, 4), (w / 2 + 1.0, y0 - h / 2 + .1, z), (0, 0, 26), "ring"),
            *blade(key + "k", (w * .30, y0 + 1.2, z - .3), 6, -12, tall), *pair(key + "q", (3, 3, 4), (w / 2 + 2.0, y0 - h * .45, z - .2), (0, 0, 70), "osteo")]


def build(hip=HIP):
    m = D.Model(SP, 1.8, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .94, wb=.66 if side else .80), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *bands("body"), *collar("ring2", 34.6, 5.6, 9, 7, 3)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + collar("ring1", 7.2, 0.1, 7, 5, 2))
    bone("head", "neck_1", [
        box("skull", (10, 7, 6), (0, 0, 2.4), (0, 0, 0), "skull"), box("snout", (8, 6, 5), (0, -.2, 7.2), (14, 0, 0), "snout"), box("beak", (7, 4, 2), (0, -1.6, 10.2), (20, 0, 0), "beak"),
        box("crown", (7, 1, 6), (0, 3.6, 2.4), (3, 0, 0), "tile"), box("snouttop", (6, 1, 4), (0, 2.7, 7.6), (18, 0, 0), "tile"), *pair("brow", (2, 2, 3), (4.4, 3.0, 3.6), (0, 0, 45), "tile"), *pair("cheek", (1, 2, 2), (4.9, -1.6, 4.2), (0, 0, 0), "tile"),
        *pair("sq", (4, 3, 4), (4.6, 2.7, -.4), (-10, 34, 0), "horn"), *pair("sqt", (2, 2, 3), (6.2, 3.5, -2.7), (-14, 34, 0), "horntip"),
        *pair("qj", (2, 4, 4), (5.2, -3.2, .6), (0, 12, 22), "horn"), *pair("qjt", (1, 3, 2), (6.2, -5.6, .4), (0, 12, 30), "horntip")], (12, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (4.15 * k, .5, 3.4), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", .02)])
    m.add("jaw", "head", (0, -2.2, 2.6), (0, 0, 0), [box("jaw", (7, 2, 6), (0, -1.3, 2.8), (2, 0, 0), "jaw"), box("jawbeak", (5, 2, 2), (0, -1.5, 6.6), (6, 0, 0), "beak"), box("tongue", (4, 1, 5), (0, -.2, 3.2), (2, 0, 0), "tongue")])
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail" if n < 4 else "handle", n < 3, o=(0, 2 if n < 3 else 1), **(dict(diag=1) if n == 1 else {})) + bands(f"tail_{n}"))
    bone("club", "tail_4", [box("ccore", (4, 4, 10), (0, 0, -5), (0, 0, 0), "club"), *pair("clobe", (4, 5, 7), (2.6, -.1, -5.2), (0, -12, 0), "club"), box("cend", (4, 3, 4), (0, -.1, -9.8), (0, 45, 0), "club"),
        *pair("pm_clobe", (3, 4, 5), (4.4, -.1, -5.6), (0, -14, 0), "club"), box("pm_ctop", (5, 6, 5), (0, -.1, -5.4), (0, 45, 0), "club")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.6, FY[0], 28), (26, 0, 0), [box(f"{p}_sh", (5, 11, 8), (0, .6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (5, 6, 7), (0, -4.8, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -6.6, 0), (-42, 0, 0), [box(f"{p}_fore", (5, 10, 6), (0, -1.8, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -6.2, .2), (16, 0, 0), [box(f"{p}_palm", (6, 3, 6), (0, -1.5, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-2.3, 3.0), (-.8, 3.3), (.8, 3.3), (2.3, 3.0)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.6, hip - 4.6, -.5), (-20, 0, 0), [box(f"{p}_th", (6, 13, 10), (k * .3, -1.6, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 5, 7), (k * .2, -8.0, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.4, 0), (34, 0, 0), [box(f"{p}_calf", (5, 5, 6), (k * .1, -1.0, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (5, 6, 5), (0, -4.8, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, 0), (-14, 0, 0), [box(f"{p}_sole", (6, 3, 7), (0, -1.5, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-2.1, 3.6), (0, 4.0), (2.1, 3.6)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """the tail bends in its front half only; the club comes in low, at the height of a hunter's shins"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Euoplo(H.Maker):
        def tail(self, x=0, y=0, t=None, lag=.08):
            w = (.30, .38, .32, 0); return {n: [x * k, (y if t is None else y * 2 * S(t - lag * i)) * k, 0] for i, (n, k) in enumerate(zip(self.tails, w))}

        def attack(self):
            f, n, tl = self.stand, self.neck, self.tail; T = 1.15; low = lambda c=-.16: f(c, -3, fl=(.08, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.06, 0, 0)); back = n(6, 4, 40, 20)
            k = [(0, f()), (.14, add(low(-.12), body(0, 5), n(4, 2, 30, 14), tl(-2, -58))), (.23, add(low(), body(0, 9), back, tl(-6, -92))),                  # winds up, belly close to the ground
                 (.345, add(low(-.17), body(0, -2), back, tl(-16, 10))), (.43, add(low(), body(0, -10), back, tl(-12, 96))),                                    # tick 8: straight behind it, lowest and fastest here
                 (.56, add(low(-.12), body(0, -7), n(4, 2, 30, 14), tl(-6, 70))), (.80, add(f(-.03, 1), n(0, 0, 8, 4), tl(0, -10))), (1, f())]
            self.put("attack", T, keyed(k), 46, False); self.hit = .345 * T

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail
            # threat: rump to the enemy, crouched so that nobody gets under it, the club sweeps just above the ground
            self.put("display", 2.4, lambda t: add(f(-.17 + .008 * S(2 * t), -3, fl=(.08, 0, 0), fr=(.03, 0, 0)), body(0, -4 * S(t)), n(8, 2, 42 + 5 * S(t + .2), 20), jaw(7 * max(0.0, S(3 * t))), tl(-11, 56, t)), 48)
    return Euoplo(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: a snapping turtle (olive grey, cream keels); desert: a pink armadillo (rosy bands, sand flanks); tundra: a honey badger (pale mantle over dark flanks)
    RAMP = {("forest", 1): [(30, 34, 30), (46, 53, 44), (64, 74, 58), (84, 95, 72), (108, 118, 88), (152, 152, 112), (188, 180, 136)],
            ("forest", 0): [(52, 48, 38), (70, 65, 51), (89, 83, 65), (107, 100, 79), (127, 119, 95), (160, 150, 122), (184, 173, 144)],
            ("desert", 1): [(92, 54, 48), (128, 78, 66), (160, 102, 84), (186, 128, 102), (206, 156, 124), (226, 192, 156), (238, 214, 182)],
            ("desert", 0): [(112, 92, 76), (136, 113, 94), (157, 133, 111), (176, 152, 128), (194, 171, 146), (214, 195, 170), (228, 212, 190)],
            ("arctic", 1): [(26, 27, 32), (40, 42, 49), (56, 59, 67), (74, 78, 86), (98, 102, 110), (134, 138, 144), (164, 168, 172)],
            ("arctic", 0): [(62, 58, 56), (80, 75, 72), (99, 93, 89), (116, 110, 105), (136, 129, 123), (162, 155, 148), (182, 176, 169)]}
    HEADC = {("forest", 1): ((196, 112, 48), (222, 170, 66)), ("forest", 0): ((124, 106, 78), (176, 138, 72)), ("desert", 1): ((168, 66, 52), (232, 184, 78)), ("desert", 0): ((160, 128, 104), (180, 138, 82)),
             ("arctic", 1): ((196, 188, 172), (222, 158, 70)), ("arctic", 0): ((158, 148, 138), (170, 132, 88))}
    # keel, foot of the keel, band across the back, groove between the bands
    X_ = {("forest", 1): ((226, 210, 160), (164, 104, 58), (98, 104, 74), (34, 38, 32)), ("forest", 0): ((186, 174, 142), (132, 121, 96), (116, 107, 84), (64, 59, 47)),
          ("desert", 1): ((246, 226, 190), (190, 116, 92), (204, 138, 114), (112, 62, 54)), ("desert", 0): ((222, 206, 180), (170, 144, 120), (184, 158, 134), (126, 104, 86)),
          ("arctic", 1): ((240, 236, 224), (150, 150, 148), (204, 204, 198), (112, 114, 118)), ("arctic", 0): ((206, 200, 190), (142, 136, 129), (158, 151, 143), (100, 94, 90))}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.Z = [b[0] for b in BAND]

    def back(self, z, v, x, y):
        """bands of small bones across the back, grooves of bare skin between them; None = plain skin"""
        edge = .60 + .05 * (vnoise(x, y, z, 5, 3) - .5)
        if v < edge or not -33 < z < 33: return None
        i = min(range(len(self.Z)), key=lambda q: abs(self.Z[q] - z)); lo = (self.Z[i] + self.Z[i + 1]) / 2 if i + 1 < len(self.Z) else -33
        if z - lo < 1.0: return self.X[3]
        peb = (math.floor(z) + math.floor(x if v > .84 else y)) % 2 == 0 and rnd(math.floor(z), math.floor(x), math.floor(y), 5) > .35
        return mul(self.X[2], 1.10 if peb else .95)

    def bony(self, t, j, face):
        """t 0 = foot of the keel, 1 = pale keratin"""
        return mul(mix(self.X[1], self.X[0], max(0, min(1, t))), (1.05 if face == "top" else .97) * (.93 if j % 3 == 2 else 1))

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; m = self.male
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail", "handle"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if r == "handle": return mix(T(3.0, .4), self.X[1], .42) if v > .3 and (i if face in ("top", "bottom") else j) % 2 == 0 else T(3.0, .4)           # bone tendons along the handle
            b = self.back(z, v, x, y) if r != "neck" else None
            if b: return b
            if r == "tail" and z < -32 and v > .3: return T(3.0, .4)
            t = max(2.0, interp(self.TONE, v - self.LOW[self.v])) + (.5 if r == "neck" and math.floor(s) % 3 == 0 else 0)
            if self.v == "arctic": t = 5.0 if v > .74 and r == "neck" else 1.6 + 1.0 * vnoise(x, y, z, 6, 2) + (1.2 if v < .2 else 0)
            elif v > .28 and vnoise(x, y, z, 5, 1) > .62: t -= 1.0 if m else .6
            return T(t)
        if r == "osteo":
            u = nx if face in ("top", "bottom") else ny; ridge = nr[1] > 0 and min(u, 1 - u) < .30; return mul(self.X[0] if ridge else mix(self.X[1], self.X[0], .35), .93 if (i + j) % 3 == 2 else 1)
        if r == "cone": return self.bony(ny * 1.1, i, face)
        if r == "conetip": return self.bony(1, j, face)
        if r == "side": return self.bony(.25 + .55 * (1 - abs(nz - .5)) if face in ("top", "bottom") else .9, i, face)
        if r == "ring": return self.bony(.55 if (i // 3 + j // 2) % 2 else .3, 0, face) if face != "bottom" else self.ramp[1]
        if r == "horn": return self.bony(.15, j, face)
        if r == "horntip": return self.bony(.95, j, face)
        if r == "lid": return self.bony(.55, j, face)
        if r == "tile": g = i % 3 == 2 or (j + (i // 3) % 2) % 3 == 2; return mul(mix(self.ramp[3], self.X[0], .42 if m else .26), .70 if g and face == "top" else 1.0)
        if r == "club": f = .86 if rnd(i // 2, j // 2, len(key), 7) > .68 else 1.0; return mul(mix(self.ramp[2], self.X[0], .55 if m else .40), f * (1.08 if face == "top" else .86 if face == "bottom" else .97))
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > 9; v = max(.38, min(.92, y / 30)); t = interp(self.TONE, v) if hi else 2.6
            if self.v == "arctic": t = 1.4 if hi else .9
            if out and hi and (math.floor(y) + math.floor(z / 2)) % 4 == 0: t += 1.0                                                                    # wrinkled scales, no armour
            return T(t if out else t + 1, .5)
        if r == "foot": return T((2.6 if self.v != "arctic" else .8) - (.6 if j == 0 else 0), .4)
        if r == "hoof": return mul((132, 118, 96) if self.v != "arctic" else (104, 100, 96), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "tongue": return TONGUE
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            if face == "front" and bone == "head" and j == 0 and i in (1, rw - 2): return mul(self.ramp[0], .4)                                       # nostrils at the very front
            return mul((92, 80, 64) if self.v != "arctic" else (62, 58, 58), 1.14 if face == "top" else .8 if j == rh - 1 else 1)
        if r == "jaw": return MOUTH if face == "top" else T(4.6 if self.v != "arctic" else 2.2, .3)
        hs = 0 if self.v != "arctic" else -1.2
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j == rh - 1: return T(1.2, .3)
            g = sf and (i % 3 == 2 or j % 3 == 2); return T((2.2 if j < 2 else 3.0) + hs - (.9 if g else 0), .3)
        if key == "skull" and sf:
            E = {(1, 2): (16, 11, 10), (2, 2): self.eye, (1, 3): (16, 11, 10), (2, 3): mul(self.eye, .78)}
            if (a, j) in E: return E[(a, j)]
            if a <= 3 and 1 <= j <= 4: return mul(self.ramp[1], 1)
            return T((2.4 if j < 2 else 3.2 if j < 5 else 4.4) + hs, .4)
        return T((1.8 if face == "top" else 5 if face == "bottom" else 2.8) + hs, .4)
