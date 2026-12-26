"""InGen Genes, new dinosaur no. 62 - Saltasaurus. Few sharp blocks; head sculpted on its own in saltas_head.py.
Identity: the small armoured sauropod. Broad low barrel on short legs set wide apart, short neck carried level, rows of oval bone plates with a keel over back and flanks, tiny head.
Small details: beads of bone in the skin between the plates (some 7 mm in life); hands are bare columns without fingers or claw; three claws on the hind foot, the ones that dig the nest.
Against the Camarasaurus: small slender head, plates, no thumb claw; against the Argentinosaurus: an eighth of its weight, level neck, keeled plates in rows and not flat knobs.
Measured on the skeletal of its closest relative Neuquensaurus (Otero 2010, Acta Palaeontologica Polonica 55, fig. 1; only used to take measurements), 9.86 px of it = 1 model px; bones of the legs from the table of Saltasaurus in the same paper.
Fact: Lecho Formation, Salta, north-west Argentina, some 70 million years. 8.5 m and 2.5 t (Paul). First sauropod found with armour (Bonaparte & Powell 1980): oval plates up to 12 cm, often keeled or pointed, and thousands of small bones between them.
Very broad hips, tail whose joints let it bend far. Relatives nested by the hundred: at Auca Mahuevo they dug the holes with the hind feet, up to some 25 eggs of 11 to 12 cm; at Sanagasta (La Rioja) they came back again and again to ground warmed by hot springs (Grellet-Tinner & Fiorelli 2010).
Disputed: weight (up to 6.9 t in Henderson's model), how often sauropods rose on their hind legs; broad hips and a strong tail speak for it here (Powell; Wilson & Carrano 1999).
Guess: longer points on the plates of the male, that it warms its eggs at campfires, the colours."""
from kit67 import *
from skin import *
import camara as C42
import saltas_head as HD
SP, HIP, SCALE, QUAD, LIKE = "saltasaurus", 33.5, .75, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 24; PITCH = 24
FY = [28.6]; ROOM = 30; LENS = 37; LIFT = 1.42
SHOW = ("crunch", "nest", "attack"); LABEL = dict(attack="ergue-se e pisa", crunch="de pé, apoiado na cauda", crop="come planta baixa", nest="cava o ninho com as patas de trás", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 6), ("minecraft:leather", 2, 5)], guide="desert",
    parts=dict(skull=3, jaw=3, tooth=6, spine=7, ribcage=5, pelvis=6, tail=6, forelimb=5, hindlimb=6, egg=7),
    java=["size(8.5, 2.4, 1.9, 0.90, 1.0)", "body(2500, 5.0, 21)", "egg(EggSize.SMALL, 15000, 0xD8CDB6, 0x9A8468)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 40, 30, Defense.STAND)", "strike(9, 30)", "famousFor(SourceType.EGG)", "nests()", "bakes()", "prunes(3.04, 4.76, 4.39, 1.1)", "rears()", "noses(9.2)"],
    pt=("Saltassauro", "Cretáceo Sup. · Herbívoro", "Ergue-se apoiado na cauda e tem placas de osso na pele. Faz ninhos em chão quente, até junto da fogueira.\n\nDNA: Badlands. O ovo fóssil é 3x mais provável de ser dele."),
    en=("Saltasaurus", "Late Cretaceous · Herbivore", "Rears up, propped on its tail. Bone plates in its skin. Nests in warm ground, even by a campfire.\n\nDNA: Badlands. Fossil eggs are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.55, .66, .70, .13, .009, .7, 2.0, 12, WALK), run=(.78, .88, .54, .19, .016, 1.1, 1.6, 18, WALK), t=1.6, w=7, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-82, 25.4, .6, .6, .6), t6=(-70, 28.4, 1.0, 1.0, 1.0), t5=(-56, 29.5, 2.0, 2.0, 1.8), t4=(-42, 29.6, 3.0, 3.0, 2.5), t3=(-29, 30.7, 4.2, 4.3, 3.8), t2=(-17, 32.4, 5.8, 6.2, 5.6), t1=(-6, 33.2, 8.6, 9.6, 9.0),
          h1=(5, 32.8, 12.0, 13.4, 12.0), b1=(17, 32.2, 13.8, 15.0, 13.6), b2=(29, 33.2, 13.2, 15.0, 12.8), b3=(39, 35.4, 11.1, 12.6, 9.8))
NK = dict(n0=(42, 36.6, 9.9, 10.6, 8.2), n1=(51.5, 39.7, 6.7, 6.9, 5.8), n2=(60.2, 42.3, 4.9, 5.0, 4.4), n3=(68.6, 46.0, 4.7, 4.6, 3.6), n4=(76.6, 51.0, 4.2, 4.2, 3.0), n5=(85, 55.4, 3.1, 3.4, 2.4))
PIV = dict(body=(0, 33.5), tail_1=(-6, 33.4), tail_2=(-17, 32.4), tail_3=(-29, 30.7), tail_4=(-42, 29.6), tail_5=(-56, 29.5), tail_6=(-70, 28.4),
           neck_1=(42, 36.6), neck_2=(51.5, 39.7), neck_3=(60.2, 42.3), neck_4=(68.6, 46.0), neck_5=(76.6, 51.0), head=(85.4, 55.4))
WT = .62
Q = sorted([*ST.values(), *list(NK.values())[1:]]); G = lambda i, v: interp([(s[0], s[i]) for s in Q], v)                    # noqa: E731


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    c, u, d, w = (G(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(G(1, z + 3) + G(2, z + 3) - G(1, z - 3) - G(2, z - 3), 6)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    if f >= 1: return w, c + sh - (f - 1) * 2 * w, -90, 0
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(sh - u, w * (1 - WT))), sl


def owner(z): return "neck_2" if z > 51.5 else "neck_1" if z > 42 else "body" if z > -6 else "tail_1" if z > -17 else "tail_2" if z > -29 else "tail_3"


# rows of plates: share of the half width, then (z, width, length)
ROWS = [(.34, [(48.6, 2, 3), (42.8, 2, 3), (36.4, 3, 4), (29.6, 3, 5), (22.6, 4, 5), (15.6, 4, 5), (8.6, 4, 5), (1.8, 3, 5), (-4.8, 3, 4), (-11.4, 3, 4), (-17.8, 2, 4), (-24.2, 2, 3), (-30.6, 2, 3), (-36.8, 1, 3)]),
        (.80, [(39.4, 2, 3), (33.0, 3, 4), (26.0, 3, 4), (19.0, 4, 5), (12.0, 3, 5), (5.0, 3, 4), (-1.8, 3, 4), (-8.2, 2, 3)]),
        (1.10, [(29.4, 2, 3), (22.4, 3, 4), (15.4, 3, 4), (8.4, 2, 3)])]


def armour(bone):
    """oval plates with a keel, a few of them pointed; the grown male carries longer points"""
    out = []; pz, py = PIV[bone]
    for r, (f, row) in enumerate(ROWS):
        for n, (z, w, l) in enumerate(row):
            if owner(z) != bone: continue
            x, y, t, sl = at(z, f); nx, ny = -math.sin(math.radians(t)), math.cos(math.radians(t)); P = lambda h, dz=0: (x + nx * h, y - py + ny * h, z - pz + dz); e = (sl if r < 2 else 0, 0, t)      # noqa: B023, E731
            out += pair(f"os{r}{n}", (w, 1, l), P(.18), e, "osteo")
            if w > 1: out += pair(f"ok{r}{n}", (max(1, w - 2), 1, l - 1), P(1.0, -.3), e, "keel", -.06)
            if w > 2 and n % 2 == r % 2: out += pair(f"pm_{r}{n}", (1, 2, 2), P(1.9, -.9), ((sl if r < 2 else 0) - 28, 0, t), "point", -.1)
    return out


def build(hip=HIP):
    m = D.Model(SP, 6.4, shadow=1.7); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8, tuck=True), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), box("body_keel", (13, 13, 8), (0, -5.6, 39.6), (33, 0, 0), "torso"), *armour("body")])
    for i in range(5): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 3, o=(5 if not i else 1.4, 1), ob=8 if not i else 2, ot=4 if not i else 2.4, diag=1 if i < 2 else 0), *armour(f"neck_{i + 1}")])
    a, b = PIV["neck_5"], PIV["head"]; HD.add(m, "neck_5", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0), *(armour(f"tail_{i}") if i < 4 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    """short stout arm; the hand a bare column of five bones, no finger and no claw"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 9.6, FY[0], 37.4), (14, 0, 0), [box(f"{p}_sh", (6, 14, 10), (k * .2, -3.0, -1.2), (0, 0, k * -3), "leg"), box(f"{p}_arm", (6, 6, 7), (0, -10.0, -.4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.5, 0), (-24, 0, 0), [box(f"{p}_elbow", (6, 4, 7), (0, -.2, -.4), (0, 0, 0), "leg", .06), box(f"{p}_fore", (5, 8, 6), (0, -4.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -8.2, 0), (10, 0, 0), [box(f"{p}_hand", (6, 6, 6), (0, -2.6, .2), (0, 0, 0), "foot"), box(f"{p}_pad", (7, 2, 7), (0, -5.0, .3), (0, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 9.4, hip - 1, -1), (-12, 0, 0), [box(f"{p}_th", (7, 18, 14), (k * .8, -3.8, .2), (0, 0, k * -3), "leg"), box(f"{p}_th2", (7, 8, 10), (k * .1, -13.0, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -17.5, 0), (20, 0, 0), [box(f"{p}_knee", (7, 5, 8), (0, -.4, .3), (0, 0, 0), "leg", .06), box(f"{p}_shank", (6, 10, 7), (0, -5.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.7, 0), (-8, 0, 0), [box(f"{p}_sole", (7, 5, 9), (0, -2.4, .3), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 2, L), (x * k, -3.9, 5.2), (10, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-2.4, 8, 4), (.1, -6, 4), (2.5, -18, 3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


RISE = 38                                                           # degrees it rises, propped on the tail


def maker(sp):
    """neck held low when it walks; rises on its hind legs with the tail on the ground as the third leg"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    from gait57 import smooth
    PART = dict(neck_1=.34, neck_2=.24, neck_3=.16, neck_4=.12, neck_5=.14)
    ramp = lambda t, *k: interp([(a, b) for a, b in k], t)                                                               # noqa: E731
    up = lambda x: max(0.0, x)                                                                                           # noqa: E731

    class Saltas(H.Maker):
        held = 8; prop = None

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            a += self.held; h -= self.held
            return {**{n: [a * f, y * f, 0] for n, f in PART.items()}, "head": [h, hy, roll]}

        def gait(self, name):
            self.held = 18; out = super().gait(name); self.held = 8; return out

        def rear(self, e, deg=RISE, paw=0.0):
            """e = 0 on four feet, 1 risen; the fore feet hang from the shoulders, the tail bends flat on the ground"""
            a = deg * e; lift = 37.4 * math.sin(math.radians(a)) / self.H; k = min(1, e * 2.5)
            p = self.stand(-.01 * e, -a, fl=((-.10 + .05 * paw) * k, lift * 1.10 + .04 * paw * k, 34 * k), fr=((-.03 - .05 * paw) * k, lift * 1.16 - .04 * paw * k, 40 * k))
            if a < 1: return p
            if self.prop is None or self.prop[0] != deg:
                full = p if e == 1 else None
                if full is None: self.rear(1, deg); return self.rear(e, deg, paw)
                out = {}
                for n in self.tails[1:]:
                    out[n] = min(range(*dict(tail_2=(2, 12), tail_3=(9, 22)).get(n, (-12, 34))), key=lambda d: (lambda y: abs(y - .5) + 9 * up(.2 - y))(self.low(add(full, {**{b: [v, 0, 0] for b, v in out.items()}, n: [d, 0, 0]}), (n,))))
                self.prop = (deg, out); print("prop", deg, out, "tail touches at", [round(float(self.low(add(full, {b: [v, 0, 0] for b, v in out.items()}), (n,))), 1) for n in self.tails])
            return add(p, {n: [v * e * e, 0, 0] for n, v in self.prop[1].items()})

        def attack(self):
            """rises and lets the fore feet fall"""
            f, n, tl = self.stand, self.neck, self.tail; hit = .75; T = 1.6

            def pose(t):
                s = t * T; e = smooth(ramp(s, (.10, 0), (.44, 1))) if s < .54 else 1 - ramp(s, (.54, 0), (hit, 1)) ** 2; lo = ramp(s, (hit - .08, 0), (hit, 1), (hit + .25, .8), (1.45, 0))
                return add(self.rear(e, 27), n(-8 * e + 9 * lo, 22 * e + 2 * lo), jaw(14 * e), body(2.5 * lo), tl(4 * ramp(s, (0, 0), (.1, 1), (.2, 0)) - 4 * lo))
            self.put("attack", T, pose, 32, False); self.hit = hit

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; t0 = self.c["t"]
            foot = lambda t: up(S(2 * t)) if t < .5 else 0
            self.put("display", 2.2 * t0, lambda t: add(f(-.01, -3, fr=(.05 * foot(t), .13 * foot(t), 10 * foot(t))), n(-20 + 3 * S(2 * t), 20, 14 * S(t), 9 * S(t)), jaw(10 * up(S(3 * t))), tl(8, w * 6, t)), 40)

            def bites(t, wide=24):
                """jaws and twist of the head on the branch; t in ticks: closes at 42, presses 46, 52, 60, breaks at 72"""
                j = ramp(t, (30, 0), (36, wide), (42, 9), (46, 10), (49, 6), (52, 9), (55, 5), (60, 7), (66, 5), (72, 3), (80, 2))
                y = ramp(t, (42, 0), (52, 2), (60, -3), (66, 6), (72, -9), (80, -3), (90, 0)); r = ramp(t, (42, 0), (46, 3), (52, -5), (60, 7), (67, 13), (72, -15), (80, -5), (90, 0)); d = ramp(t, (36, 0), (42, 3), (60, 2), (67, 1), (72, -8), (82, -5), (100, 0))
                return j, y, r, d
            chew = lambda t, a, b: up(S((t - a) / 9)) if a < t < b else 0                                                # noqa: E731

            def crunch(q):
                t = q * 140; e = smooth(ramp(t, (3, 0), (28, 1))) if t < 90 else 1 - smooth(ramp(t, (104, 0), (128, 1))); j, y, r, d = bites(t); k = ramp(t, (18, 0), (34, 1), (100, 1), (116, 0))
                return add(self.rear(e, paw=S(t / 36) * e), n(-10 * k + d, 24 * e - 6 * k - d * .4, y, y * 1.2, r), jaw(j + 9 * chew(t, 80, 132)), body(0, 0, 1.2 * S(t / 70) * e))
            self.put("crunch", 7.0, crunch, 140, False)

            def crop(q):
                t = q * 140; k = smooth(ramp(t, (4, 0), (30, 1), (78, 1), (98, 0))); j, y, r, d = bites(t)
                return add(f(-.02 * k, 2.5 * k, fl=(.06 * k, 0, 0), fr=(-.05 * k, 0, 0)), n(CROP[0] * k + d, CROP[1] * k - d * .4, y, y * 1.2, r), jaw(j + 9 * chew(t, 80, 132)), tl(1, w * .8, 2 * q))
            self.put("crop", 7.0, crop, 140, False)
            for name, p in (("crunch", crunch(46 / 140)), ("crop", crop(46 / 140))):
                rot = {b: v for b, v in p.items() if "@" not in b}; pos = {b[:-4]: v for b, v in p.items() if b.endswith("@pos")}
                m_ = sum(BA.corners(self.m, "head", next(c for c in self.m.parts["head"].cubes if c.key == "peg"), rot, pos).values()) / 8; g = SCALE / 16
                print(name, "mouth", round(-m_[2] * g, 2), "ahead", round(-m_[1] * g, 2), "up")

            def nest(t):
                """back to the hollow: one hind foot after the other reaches forward, claws the soil and throws it out behind; the head looks round at the work"""
                e = smooth(min(1, t / .10, (1 - t) / .12)); u = (t - .10) / .78 * 4; F = {}
                if 0 < u < 4:
                    i, v = int(u), u % 1; dz = ramp(v, (0, 0), (.28, .16), (.40, .14), (.66, -.34), (.80, -.30), (1, 0)); y = ramp(v, (0, 0), (.16, .13), (.34, .0), (.58, .015), (.70, .15), (.86, .10), (1, 0)); F = {("bl", "br")[i % 2]: (dz, up(y), ramp(v, (0, 0), (.3, -10), (.45, 8), (.68, 46), (1, 0)))}
                lean = 2.6 * S(u / 2) if 0 < u < 4 else 0
                return add(f(-.035 * e, -2.5 * e, **F), body(0, lean * .8, -lean), n(3 * e, 4 * e, 34 * e * S(.5 * t + .05), 22 * e), tl(9 * e, 26 * e, t))
            self.put("nest", 3.0, nest, 60, False)
    return Saltas(sp)


CROP = (36, -18)                                                    # neck and head for a low bush


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(C42.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (92, 82, 70)
    RAMP = {("forest", 1): [(46, 38, 34), (74, 61, 52), (106, 89, 74), (140, 120, 98), (170, 149, 122), (205, 189, 160), (226, 214, 190)],
            ("forest", 0): [(68, 60, 54), (92, 82, 72), (120, 107, 93), (146, 131, 114), (172, 156, 136), (200, 186, 164), (218, 207, 188)],
            ("desert", 1): [(62, 38, 26), (104, 62, 36), (150, 92, 50), (184, 120, 68), (208, 152, 98), (236, 212, 176), (247, 233, 208)],
            ("desert", 0): [(92, 70, 54), (126, 96, 70), (158, 122, 88), (180, 145, 108), (200, 170, 134), (226, 206, 176), (238, 224, 200)],
            ("arctic", 1): [(20, 21, 25), (32, 34, 40), (47, 50, 58), (66, 70, 79), (100, 104, 112), (182, 186, 190), (226, 228, 228)],
            ("arctic", 0): [(50, 50, 52), (68, 68, 71), (86, 87, 90), (106, 107, 110), (134, 135, 137), (178, 180, 180), (206, 208, 206)]}
    # bone of the plates, eye
    HEADC = {("forest", 1): ((196, 180, 146), (206, 168, 78)), ("forest", 0): ((176, 162, 136), (172, 142, 84)), ("desert", 1): ((226, 204, 164), (70, 42, 26)), ("desert", 0): ((200, 182, 150), (84, 58, 40)),
             ("arctic", 1): ((150, 150, 150), (150, 62, 48)), ("arctic", 0): ((144, 143, 140), (132, 86, 70))}
    THROAT = {k: v[2] for k, v in RAMP.items()}; RUST = {1: (150, 78, 42), 0: (146, 104, 76)}

    def marks(self, s, v, x, y, z):
        """Three animals of the dry Andes and their foot, where its bones lie. forest: the pampas cat (grey-buff, rust-brown slanting bands down the flank, dark rings on the legs);
        desert: the vicuna (cinnamon back with a sharp edge against cream belly and the long pale bib of the chest); tundra: the Andean condor (slate black, white collar at the foot of the neck, white panel on the flank)"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 3, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        if self.v == "forest":
            f = 1.0 if m else .6; w = (z + 11 * v + 3.2 * (n - .5)) % 10.5
            if v < .24: return to(5.2, f)
            return to(1.5, f) if w < 3.6 and v < .95 else to(3.7 + .5 * (b - .5), f)
        if self.v == "desert":
            f = 1.0 if m else .85; e = interp([(-40, .22), (-6, .30), (12, .36), (30, .44), (40, .56), (50, .48), (64, .40), (88, .36)], z) + .05 * (n - .5)
            return to(5.7, f) if v < e else to(3.9, f) if v < e + .05 else to(2.9 + .5 * (n - .5) - (.9 if v > .88 else 0), f)
        f = 1.0 if m else .85; e = z - 2.2 * (n - .5) - 5 * (.5 - v)
        if 44 < e < 50.5: return to(5.9 if 45 < e < 49.6 else 4.8, f)                               # collar
        if .34 < v < .58 + .06 * (n - .5) and 2 < z + 14 * (v - .4) < 25: return to(5.3 - (1.4 if b > .66 else 0), f)      # panel of the wing
        return to(1.5 + .5 * b if v > .3 else 2.1, f)

    def face(self, c, x, y, z, v):
        r = self.ramp; m = self.male
        if self.v == "forest": return mix(c, r[5], .6 if m else .4) if 1 < z < 9 and v < .45 or z > 15 else mix(c, r[1], .45 if m else .25) if v > .72 else c
        if self.v == "desert": return mix(c, r[5], .75 if m else .5) if v < .36 or z > 16 else c
        return mix(c, (150, 74, 62), .55 if m else .3) if v > .42 and z > 4 else mix(c, r[1], .6)           # bare reddish face

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and bone in ("head", "jaw", "l_lid", "r_lid") and r != "hoof" or r == "tongue": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; m = self.male; B = self.HEADC[(self.v, int(m))][0]
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r in ("osteo", "keel", "point"):
            s, v = self.spine(bone, y, z); skin = T(max(.4, min(5.6, 2.6 - .5 * self.marks(s, max(.5, min(1, v)), x, y, z))), .2)
            if r == "osteo":
                rim = face == "top" and rw > 1 and i in (0, rw - 1) and j in (0, rh - 1); return skin if rim else mul(mix(skin, B, .62 if face == "top" else .35), .92 if (i + j) % 3 == 2 else 1)
            return mul(mix(skin, B, .92), 1.08 if face == "top" else .86) if r == "keel" else mul(mix(B, self.HORN, .25), 1.1 if face in ("top", "front", "north") else .85)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if v < .42 and nr[1] > .6: v = .42
            t = max(.3, min(6, interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(s, v, x, y, z)))
            if face in ("front", "back", "north", "south") and v < .5 and key != "body_keel": t = max(t, 2.0) - 1.2      # rims of the segments stay in the shade
            if v > .40 and -46 < z < 56:                                                             # beads of bone between the plates
                p = rnd(math.floor(x * 1.01), math.floor(z), 7 + math.floor(y))
                if p > .70: return mix(T(t, .3), B, .16 + .16 * p)
                if p < .16: t -= .4
            return T(t, .45)
        if r in ("leg", "foot"):
            v = max(.44, min(.8, y / 46)); fold = .4 if y % 5 < 1.1 and 7 < y < 15 and vnoise(x, y, z, 4, 3) > .42 else 0; inn = .5 if nr[0] * side < -.5 else 0; low = max(0, min(1, (20 - y + 5 * (vnoise(x, y, z, 6, 2) - .5)) / 7))
            up = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(z, v, x, y, z) if self.v == "forest" else 2.9 if self.v == "desert" else 1.7
            dn = {"forest": (1.4 if y % 6 < 2.2 and y > 5 else 3.7) if m else (2.4 if y % 6 < 2.2 and y > 5 else 3.6), "desert": 3.4 if y > 4 else 2.4, "arctic": 1.8}[self.v]
            return T(max(.3, min(6, up * (1 - low) + dn * low + inn - fold)), .45)
        return super().texel(bone, c, face, i, j, rw, rh)
