"""InGen Genes, new dinosaur no. 17 - Pachyrhinosaurus. Few sharp blocks; outline measured on a published silhouette by Scott Hartman (phylopic.org, CC BY-NC-SA 3.0),
used only to take measurements.
Identity: NO horn on the nose but a thick flat cushion of rough horn from the nostrils to the brow; frill with two banana-shaped horns that curve outwards.
Small details: groove between the big boss of the nose and the small ones over the eyes, ragged comb at its front end (P. lakustai and P. perotorum),
small horn standing on the midline of the frill just behind the eyes (adults of P. lakustai; here the male), two little hooks at the top of the frill, wavy edge.
Against the Styracosaurus: boss instead of horn, long low body, head carried low; against the Triceratops: no horn on the face at all.
Fact: 6 to 8 m and 3 to 4 t (P. canadensis), bonebeds with four age groups, one species lived in the arctic of Alaska with dark winters.
Guess: colours (after musk ox, bison and saiga), pushing contests with the boss, the ring around the young, which is what musk oxen do."""
from kit67 import *
from skin import *
import styra as SY, trike as K67
SP, HIP, SCALE, QUAD, LIKE = "pachyrhinosaurus", 30.5, .95, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95
FY = [25.0]; DEADNECK = -20
SHOW = ("walk", "run", "eat", "display", "attack", "idle"); LABEL = dict(display="encara, na roda", attack="empurra com o calombo")
INFO = dict(clade="ORNITHISCHIAN", regions=["tundra"], drops=[("minecraft:bone", 3, 6), ("minecraft:leather", 2, 5)], guide="arctic",
    parts=dict(skull=8, jaw=4, tooth=5, spine=4, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(7.0, 2.5, 2.1, 0.68, 0.45)", "body(3500, 6.8, 14)", "armor(5)", "egg(EggSize.MEDIUM, 12000, 0x3A2C26, 0xD8C8A0)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 35, Defense.STAND)", "strike(7, 22)", "famousFor(SourceType.BONE)", "rings()"],
    pt=("Paquirrinossauro", "Cretáceo Sup. · Herbívoro", "Tem um calombo duro no lugar do chifre. Com perigo, a manada fecha uma roda e os filhotes ficam no meio.\n\nDNA: Tundra. O osso fóssil é 3x mais provável de ser dele."),
    en=("Pachyrhinosaurus", "Late Cretaceous · Herbivore", "A hard boss instead of a horn. When danger comes the herd closes a ring, with the young ones in the middle.\n\nDNA: Tundra. Fossil bones are 3x more likely to be his."))
WALK, TROT, GALLOP = (0, .25, .5, .75), (0, .5, .5, 0), (0, .46, .14, .60)
CYCLE = dict(walk=(1.35, .62, .67, .15, .012, 1.2, 2.2, 18, WALK), run=(.52, .80, .42, .21, .03, 2.0, 1.4, 26, TROT), charge=(.44, .80, .40, .21, .045, 2.0, .8, 28, GALLOP), t=1.35, w=6, fight="horns")
# z, y, up, down, half width; 8.53 px of the silhouette = 1 px
ST = dict(t5=(-45, 14.6, .6, .6, .6), t4=(-36, 15.6, 1.4, 1.2, 1.2), t3=(-27, 17.8, 2.6, 2.4, 2.2), t2=(-18.5, 21.8, 4.3, 3.8, 3.8), t1=(-10.5, 26.4, 7.2, 5.8, 6.2),
          h1=(-1, 30.2, 9.4, 11.6, 9.0), b1=(10, 32.4, 12.0, 16.4, 11.2), b2=(21, 32.8, 13.4, 16.8, 11.6), b3=(31, 32.6, 12.2, 14, 9.4))
NK = dict(n0=(28, 32.6, 12.6, 14, 9.0), n1=(39, 31.8, 8.8, 9.0, 7.0), n2=(50, 32.4, 6.6, 6.8, 6.0))
PIV = dict(body=(0, 30.5), tail_1=(-10.5, 27), tail_2=(-18.5, 22), tail_3=(-27, 18), tail_4=(-36, 15.7), neck_1=(31, 32), head=(50, 32.8))
PITCH = 30


def spike(key, p, a, back, L, w, da, db, role="spike"):
    """horn of a few blocks, each thinner and turned a little further: a = degrees from the midline, back = lean"""
    out, p = [], np.array(p, float)
    for i, (l, t) in enumerate(zip(L, w)):
        an, b = math.radians(a + da * i), math.radians(back + db * i); d = np.array([math.sin(an) * math.cos(b), math.cos(an) * math.cos(b), -math.sin(b)])
        X = np.cross(d, (0, 0, 1)); X /= np.linalg.norm(X); R = np.column_stack([X, d, np.cross(X, d)])
        out += pair(f"{key}{i}", (t, l + 1, t), p + d * (l / 2 - .5), euler(R), role if i < len(L) - 1 else "spiketip", .02 * (len(L) - i), at=i / len(L)); p = p + d * l
    return out


def build(hip=HIP):
    m = D.Model(SP, 2.5, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.76 if side else 1.0, wb=.70 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1)), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 1))])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 3)), *seg("neck_1", "neck2", "n1", "n2", "neck", o=(3, 0))])
    head(m, bone)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n == 1, o=(0, 2 if n < 3 else 1)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def head(m, bone):
    """origin = joint with the neck; the skull lies level here and hangs PITCH degrees down; mouth line y -2.6"""
    bone("head", "neck_1", [
        box("skull", (11, 11, 10), (0, 2.6, 4.4), (0, 0, 0), "skull"), box("occiput", (9, 9, 5), (0, 2.4, -2.0), (0, 0, 0), "skull"), box("snout", (8, 11, 7), (0, 2.4, 12.2), (3, 0, 0), "snout"), box("nose", (6, 10, 4), (0, 2.0, 17.2), (4, 0, 0), "snout"),
        box("beak", (4, 7, 4), (0, -.4, 19.4), (10, 0, 0), "beak"), box("beaktip", (2, 6, 3), (0, -2.6, 20.6), (12, 0, 0), "beak"),
        box("cheek", (9, 5, 8), (0, -3.6, 4.0), (0, 0, 0), "cheek"), *pair("jugal", (2, 6, 5), (5.6, -2.4, 3.4), (0, 0, 14), "jugal"), *pair("epijugal", (2, 3, 2), (6.5, -4.8, 3.2), (0, 0, 24), "epi"),
        # the cushion: broad, flat, a little wider than the snout and overhanging it; comb at the front; groove; small bosses over the eyes
        box("boss", (9, 5, 9), (0, 8.4, 13.0), (4, 0, 0), "boss", .04), box("bossfront", (7, 6, 4), (0, 6.6, 18.0), (12, 0, 0), "boss", .02), box("pm_bosstop", (7, 2, 6), (0, 10.8, 12.6), (4, 0, 0), "boss"),
        *[box(f"comb{i}", (1, h, 2), (x, y, 20.4), (14, 0, 0), "comb") for i, (x, y, h) in enumerate(((-2.1, 5.4, 3), (0, 5.0, 5), (2.1, 5.4, 3)))],
        *pair("browboss", (4, 3, 5), (4.0, 8.4, 5.2), (0, 0, -12), "boss", .03)], (PITCH, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (4.65 * k, 4.6, 5.2), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.6, 1.6), (0, 0, 0), [box("jaw", (6, 4, 13), (0, -1.9, 7.4), (2, 0, 0), "jaw"), box("jawbeak", (3, 4, 6), (0, -2.0, 15.6), (-10, 0, 0), "beak"), box("tongue", (3, 1, 11), (0, .2, 8), (0, 0, 0), "tongue")])
    F_ = [box("root", (11, 6, 4), (0, 1.4, .4), (0, 0, 0), "frame"), box("bar", (3, 14, 3), (0, 7.4, .2), (0, 0, 0), "frame"), *pair("window", (7, 11, 1), (4.8, 7.8, -.2), (0, 8, 0), "window"),
          *pair("rim", (3, 13, 3), (9.6, 7.8, -.8), (0, 12, 5), "frame", .03), *pair("arch", (9, 3, 3), (5.2, 14.0, -.4), (0, 8, 12), "frame", .06), *pair("squamosal", (7, 7, 2), (8.4, 2.4, -.4), (0, 14, 0), "frame"),
          *pair("epi4", (3, 3, 2), (10.8, 12.4, -1.2), (0, 14, 40), "epi"), *pair("epi5", (2, 3, 2), (11.4, 8.8, -1.4), (0, 14, 10), "epi", .02), *pair("epi6", (2, 3, 2), (11.6, 5.2, -1.6), (0, 14, 6), "epi", .04), *pair("epi7", (3, 3, 2), (11.8, 1.6, -1.6), (0, 14, 0), "epi"),
          *pair("hook", (2, 4, 2), (1.7, 16.0, .4), (14, 0, 16), "epi")]
    F_ += spike("pm_banana", (6.2, 14.0, -.8), 30, 22, (4, 5, 4, 3), (3, 3, 2, 1), 20, 14) + spike("pf_banana", (6.2, 14.0, -.8), 30, 22, (4, 4, 3), (3, 2, 1), 18, 12)
    F_ += [box("pm_uni0", (3, 3, 3), (0, 7.0, 2.2), (44, 0, 0), "uni"), box("pm_uni1", (2, 4, 2), (0, 9.2, 4.6), (38, 0, 0), "uni"), box("pm_uni2", (1, 3, 1), (0, 11.4, 6.2), (30, 0, 0), "uni"), box("pf_uni0", (2, 3, 2), (0, 6.8, 1.8), (44, 0, 0), "uni")]
    m.add("frill", "head", (0, 7.8, 1.6), (-62, 0, 0), F_)


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.0, FY[0], 24), (24, 0, 0), [box(f"{p}_sh", (7, 15, 12), (0, 1.6, 0), (0, 0, 0), "leg"), box(f"{p}_up", (6, 9, 8), (k * .2, -7.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.8, 0), (-36, 0, 0), [box(f"{p}_elbow", (6, 7, 7), (k * .1, -1.6, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_fore", (5, 8, 5), (0, -7.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.4, .4), (12, 0, 0), [box(f"{p}_palm", (6, 4, 6), (0, -2.0, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3.0, z), (0, k * y, 0), "hoof", .06) for i, (x, z, y) in enumerate(((-2.1, 3.4, 0), (.1, 3.7, 0), (2.3, 3.2, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.0, hip, -2), (-20, 0, 0), [box(f"{p}_th", (7, 16, 13), (k * .4, -3.2, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (6, 9, 9), (k * .3, -11.8, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -14.2, 0), (36, 0, 0), [box(f"{p}_calf", (6, 9, 7), (k * .1, -2.4, -.4), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (5, 8, 5), (0, -8.3, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.6, 0), (-16, 0, 0), [box(f"{p}_sole", (6, 4, 7), (0, -2.0, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3.0, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-2.1, 3.7), (0, 4.1), (2.1, 3.7)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """fights with the flat of the nose: lowers the head, leans in, shoves with the hind legs and throws the head up at the end"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    jaw = lambda a=0: {"jaw": [a, 0, 0]}

    class Pachy(H.Maker):
        def attack(self):
            f, n, tl = self.stand, self.neck, self.tail; push = dict(fl=(-.10, 0, 0), fr=(-.02, 0, 0), bl=(-.06, 0, 0), br=(-.12, 0, 0))
            k = [(0, f()), (.16, add(f(-.05, 3, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(14, 12), tl(-5))), (.32, add(f(-.05, 3, **push), n(6, -2), tl(4))),
                 (.44, add(f(-.05, 2, **push), n(8, 0, 0, 5, 5), tl(6))), (.56, add(f(-.05, 2, **push), n(4, -6, 0, -5, -5), tl(4))), (.68, add(f(.0, -4), n(-14, -16), jaw(8), tl(3))), (1, f())]
            self.put("attack", 1.1, keyed(k), 30, False); self.hit = .32 * 1.1

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; up = lambda x: max(0.0, x)
            # in the ring: head low, boss first, stamps with a forefoot, snorts and tosses the frill
            def stamp(t, a): q = (t - a) / .10; return (0, .10 * math.sin(math.pi * q), 20 * math.sin(math.pi * q)) if 0 < q < 1 else (0, 0, 0)
            self.put("display", 3.2, lambda t: add(f(-.045, 3, fr=stamp(t, .12), fl=stamp(t, .62)), n(10 + 2 * S(2 * t), 8 + 3 * S(2 * t + .1), 0, 6 * S(t), 5 * S(2 * t)), n(0, -12 * up(S(2 * t + .75)) ** 6), jaw(7 * up(S(4 * t))), tl(8, 9, 2 * t)), 60)
    return Pachy(sp)


class Coat(SY.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # tundra: musk ox; forest: bison; desert: saiga and steppe
    RAMP = {("arctic", 1): [(30, 23, 21), (46, 35, 31), (64, 49, 42), (84, 66, 56), (108, 87, 74), (150, 128, 110), (190, 170, 150)],
            ("arctic", 0): [(62, 53, 48), (82, 71, 64), (101, 88, 79), (119, 105, 95), (139, 124, 113), (168, 153, 141), (194, 181, 169)],
            ("forest", 1): [(50, 32, 22), (82, 53, 34), (116, 77, 48), (146, 100, 63), (174, 127, 84), (208, 170, 126), (230, 202, 164)],
            ("forest", 0): [(66, 52, 40), (88, 70, 53), (108, 87, 66), (127, 104, 80), (148, 124, 98), (178, 154, 126), (200, 179, 152)],
            ("desert", 1): [(112, 82, 54), (152, 116, 76), (184, 146, 100), (204, 169, 122), (220, 190, 146), (238, 220, 188), (246, 236, 216)],
            ("desert", 0): [(124, 104, 82), (148, 126, 100), (167, 145, 117), (183, 162, 133), (198, 179, 151), (216, 201, 177), (230, 218, 198)]}
    HEADC = {("arctic", 1): ((52, 40, 36), (150, 104, 58)), ("arctic", 0): ((98, 85, 77), (136, 104, 70)), ("forest", 1): ((58, 38, 28), (156, 108, 58)), ("forest", 0): ((98, 78, 60), (140, 106, 68)),
             ("desert", 1): ((150, 108, 70), (146, 102, 58)), ("desert", 0): ((160, 136, 108), (140, 106, 70))}
    # skin of the windows, its ring, second colour of the coat
    W = {("arctic", 1): ((126, 44, 40), (222, 200, 160), (222, 206, 176)), ("arctic", 0): ((146, 118, 104), (184, 168, 150), (164, 148, 132)), ("forest", 1): ((150, 80, 44), (208, 178, 130), (54, 36, 27)), ("forest", 0): ((156, 126, 88), (184, 160, 126), (86, 69, 54)),
         ("desert", 1): ((44, 92, 104), (240, 226, 194), (244, 234, 212)), ("desert", 0): ((136, 140, 128), (208, 192, 164), (222, 208, 184))}
    BOSS = {("arctic", 1): (150, 130, 104), ("arctic", 0): (126, 112, 96), ("forest", 1): (112, 96, 82), ("forest", 0): (110, 98, 86), ("desert", 1): (132, 112, 90), ("desert", 0): (136, 122, 104)}

    def coat(self, s, v, x, y, z):
        """1 = second colour: pale saddle (tundra), dark front half like the cape of a bison (forest), pale flank and rump (desert)"""
        n = vnoise(x, y, z, 6, 1) - .5
        if self.v == "arctic": return v > .72 + .16 * n + .0011 * (s - 8) ** 2
        if self.v == "forest": return s > 19 + 7 * n + (1 - v) * 8 and v > .2
        return v < .40 + .10 * n and s > -30 or (s + 8) ** 2 / 60 + (v - .55) ** 2 * 16 < .7 + n

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; m = self.male; K_ = (self.v, int(m))
        if r in ("boss", "comb"):
            B = self.BOSS[K_]
            if r == "comb": return mul(B, .72 if j < 1 else .9 if j < 3 else 1.15)
            pit = vnoise(x * 1.3, y, z, 2.2, 7); crack = rnd(math.floor(q[0] * .9), key == "boss", 5) > .62 and sf is False
            if sf or face in ("front", "back"): f = (.70 if j == rh - 1 else .82 if (i * 7 + j) % 5 == 0 else 1.0) * (1.08 if j == 0 else 1)                         # upright grooves in the edge
            else: f = 1.16 if pit > .58 else .80 if pit < .36 else 1.0                                                                                                  # pits and lumps on top
            return mul(B, f)
        if r == "uni": return mul(mix((104, 84, 66), (222, 206, 174), min(1, (1 - ny) * .5 + (.3 if key[-1] == "1" else .5 if key[-1] == "2" else 0))), .95 if j % 2 else 1.03)
        if r == "leg" and self.v != "forest":
            base = K67.Coat.texel(self, bone, c, face, i, j, rw, rh)
            if y < 16 or nr[0] * side < -.5: return mix(base, self.X[2], (.8 if m else .5) if y < 13 + 2 * vnoise(x, y, z, 3, 2) else .15)                              # pale stockings of a musk ox
            return base
        if r == "leg":
            base = K67.Coat.texel(self, bone, c, face, i, j, rw, rh); return mix(base, self.X[2], .8 if m else .6) if bone[0] == "f" else mix(base, self.ramp[1], .5) if y < 14 else base
        if r == "snout" and sf and key == "nose" and not (3 <= j <= 6 and 1 <= a <= 3): return self.tone(4.6 if j > 6 else 2.4, c, face, i, j, x, y, z, .4)
        if key == "occiput" and sf: return self.tone(2.4 if j < 6 else 4, c, face, i, j, x, y, z, .5)
        if r == "skull" and sf:
            E = {(2, 2): (16, 11, 10), (3, 2): self.eye, (4, 2): mul(self.eye, .85), (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .8), (4, 3): mul(self.eye, .65)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 5 and 1 <= j <= 4: return mul(self.ramp[1], .9)
            return self.tone(1.8 if j < 2 else 2.8 if j < 7 else 4.2, c, face, i, j, x, y, z, .5)
        return super().texel(bone, c, face, i, j, rw, rh)
