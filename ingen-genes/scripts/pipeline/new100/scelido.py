"""InGen Genes, new dinosaur no. 99 - Scelidosaurus harrisonii, the first dinosaur known from a nearly whole skeleton (1861). Few sharp blocks; outline measured on the silhouette by S. Hartman (phylopic.org),
skull and armour after Norman (2020, Zool. J. Linn. Soc. 188-189).
Identity: a slim trunk on fairly long legs, higher at the hips, long tapering tail without any weapon; rows of keeled ovals from the neck to the tip of the tail, a pair of three-pointed bones on the nape,
two short horns swept back from the rear of a small low head with a tiny beak.
Against the Minmi and the ankylosaurs: narrow, long legs, tail without club or handle. Against the stegosaurs: no plates.
Fact: about 3.8 to 4 m and 270 kg, Charmouth (Dorset), Early Jurassic; three rows of large bones on each side of the trunk, four rows round the tail, small ones on the limbs; round scales between them that do not
overlap; a layer of horny skin preserved over the bones. The skeletons lay on the sea floor: animals of the coast that were washed out. Inferred: that the horn grew in layers and wore off, as in turtles and crocodiles.
Guess: colours, and that flakes of it would mend anybody's armour."""
from kit67 import *
from skin import *
import scelido_head as ZH
SP, HIP, SCALE, QUAD, LIKE = "scelidosaurus", 18.0, .62, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20
FY = [13.0]
SHOW = ("walk", "scuff", "molt"); LABEL = dict(scuff="esfrega a couraça no tronco", molt="sacode as lascas", attack="rabada", headbutt="empurra-empurra", display="mostra a couraça")
LIDS = dict(attack=((.12, 0), (.20, 1), (.52, 1), (.62, 0)), scuff=((.10, 0), (.24, .8), (.40, .8), (.50, 0), (.60, 0), (.74, .8), (.90, .8), (1, 0)))
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 1, 3), ("minecraft:leather", 1, 3)], guide="forest",
    parts=dict(skull=4, jaw=4, tooth=4, spine=4, ribcage=4, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=1),
    java=["size(4.0, 0.8, 0.95, 0.50, 0.45)", "body(270, 6.0, 15)", "armor(10)", "egg(EggSize.MEDIUM, 8000, 0x3E6A3A, 0xD87A3A)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 28, 20, Defense.STAND)", "strike(4, 20)", "famousFor(SourceType.SKIN_FEATHER)", "clubs()", "sheds()"],
    pt=("Escelidossauro", "Jurássico Inf. · Herbívoro", "Esfrega a couraça nas árvores. Mostre uma armadura gasta: as lascas que caem consertam ela.\n\nDNA: Floresta. A pele fóssil é 3x mais provável de ser dele."),
    en=("Scelidosaurus", "Early Jurassic · Herbivore", "Rubs its armor on trees. Show it a worn piece of armor: the flakes that fall mend it.\n\nDNA: Forest. Fossil skin is 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.00, .60, .64, .15, .012, .9, 2.8, 15, WALK), run=(.46, .72, .46, .21, .022, 1.6, 2.4, 20, TROT), t=1.3, w=8, fight="club")
# z, y, up, down, half width; 25.8 px = 1 m, 103 px = beak to tip of the tail
ST = dict(t5=(-51.4, 11.0, .7, .7, .7), t4=(-41, 15.2, 1.1, 1.2, 1.1), t3=(-30, 17.8, 1.5, 1.7, 1.7), t2=(-19, 19.0, 2.1, 2.6, 2.6), t1=(-9, 19.4, 3.4, 4.2, 4.3),
          h1=(1, 17.8, 6.3, 7.6, 6.2), b1=(12, 17.4, 7.4, 8.1, 7.2), b2=(21, 17.0, 7.0, 7.3, 6.4), b3=(29, 16.8, 5.4, 5.4, 4.6))
NK = dict(n0=(27.4, 17.0, 5.2, 5.4, 4.2), n1=(35.4, 17.6, 2.9, 3.6, 2.8), n2=(41.6, 18.8, 2.2, 2.7, 2.3))
PIV = dict(body=(0, 18), tail_1=(-9, 19.4), tail_2=(-19, 19.0), tail_3=(-30, 17.8), tail_4=(-41, 15.2), neck_1=(28.6, 17.6), neck_2=(35.6, 17.9), head=(41.8, 19.4))
WT = .56
# rows of the trunk and the upper side of the tail: z, then share of the half width and size of each bone
BAND = [(27.0, ((.30, 3), (.90, 2))), (21.8, ((.26, 3), (.62, 2), (.97, 3))), (16.6, ((.24, 3), (.60, 2), (.98, 3))), (11.4, ((.24, 3), (.60, 2), (.98, 3))), (6.2, ((.24, 3), (.60, 2), (.98, 3))), (1.0, ((.24, 3), (.62, 2), (.96, 2))), (-4.2, ((.26, 2), (.70, 2))),
        (-11.4, ((.0, 3), (.95, 2))), (-15.6, ((.0, 3), (.95, 2))), (-21.4, ((.0, 2), (.95, 2))), (-26.0, ((.0, 2), (.95, 2))), (-32.4, ((.0, 2), (.95, 2))), (-36.8, ((.0, 2), (.95, 2))), (-43.0, ((.0, 2),)), (-47.0, ((.0, 2),))]


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"]]); g = lambda i, v: interp([(s[0], s[i]) for s in q], v)
    c, u, d, w = (g(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(g(1, z + 4) + g(2, z + 4) - g(1, z - 4) - g(2, z - 4), 8)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def owner(z): return "body" if z > -9 else "tail_1" if z > -19 else "tail_2" if z > -30 else "tail_3" if z > -41 else "tail_4"


def bands(bone):
    out = []; pz, py = PIV[bone]; q = sorted(ST.values())
    for n, (z, row) in enumerate(BAND):
        if owner(z) != bone: continue
        for i, (f, s) in enumerate(row):                                                         # a keeled oval: a square bar on its edge, half sunk into the skin; the top row stands up as a low cone
            x, y, t, sl = at(z, f)
            if f == 0: out += [box(f"kc{n}", (1 if s < 3 else 2, 2, s), (0, y - py + .5, z - pz), (sl + 45 if s > 2 else sl + 38, 0, 0), "keel", .02)]; continue
            if i == 0:
                out += pair(f"kt{n}", (2, s, s), (x, y - py + .1 * s, z - pz), (sl + 40, 0, -10), "keel"); continue
            out += pair(f"kb{n}_{i}", (s, s, 3 if s < 3 else 4), (x - .16 * s, y - py - .20 * s, z - pz), (sl, 0, 45 + t), "osteo")
        if z < -9:                                                                               # fourth row: keels under the tail
            c, d = (interp([(k[0], k[a]) for k in q], z) for a in (1, 3)); out.append(box(f"ku{n}", (1, 2, 2), (0, c - d - py - .1, z - pz), (45, 0, 0), "keel", .02))
    return out


def collar(key, z, y0, w, h, tall):
    """half ring of bone, open below: a top plate and two side plates, each with a keeled bone on it"""
    return [box(key, (w, 1, 3), (0, y0, z), (6, 0, 0), "ring"), *pair(key + "s", (1, h, 3), (w / 2 + .3, y0 - h / 2 - .1, z), (0, 0, 14), "ring"),
            *pair(key + "k", (2, tall, tall), (w * .30, y0 + .7, z - .3), (42, 0, -12), "keel"), *pair(key + "q", (2, 2, 3), (w / 2 + .8, y0 - h * .55, z), (0, 0, 60), "osteo")]


def build(hip=HIP):
    m = D.Model(SP, 1.8, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .94, wb=.66 if side else .80), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *bands("body")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + collar("ring2", 2.4, 3.9, 6, 4, 3))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)) + collar("ring1", .6, 2.6, 5, 3, 2)
         # the three-pointed bones of the nape
         + pair("tri", (2, 1, 3), (1.4, 2.6, 4.0), (8, 0, -12), "ring") + pair("trim", (1, 2, 2), (1.5, 3.4, 3.6), (40, 0, -12), "keel") + pair("tris", (1, 1, 2), (2.7, 2.7, 3.7), (30, 0, -40), "keel"))
    A, B = PIV["neck_2"], PIV["head"]; ZH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), 22)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 1), **(dict(diag=1) if n == 1 else {})) + bands(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.0, FY[0], 22.6), (30, 0, 0), [box(f"{p}_sh", (4, 9, 7), (k * .1, .4, 0), (0, 0, 0), "leg"), box(f"{p}_el", (3, 5, 5), (0, -4.6, .2), (0, 0, 0), "leg", -.06),
        *[box(f"{p}_n{i}", (1, 2, 2), (k * 2.2, 2.0 - 2.6 * i, .2), (45, 0, 0), "osteo") for i in range(3)]])
    m.add(f"{p}_lower", f"{p}_upper", (0, -6.2, 0), (-46, 0, 0), [box(f"{p}_fore", (3, 7, 4), (0, -2.0, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.4, .2), (16, 0, 0), [box(f"{p}_palm", (4, 2, 4), (0, -.9, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 1, 2), (k * x, -1.4, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.6, 2.4), (-.5, 2.9), (.6, 2.8), (1.6, 2.2)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 4.6, hip - 1.6, -.5), (-24, 0, 0), [box(f"{p}_th", (5, 11, 9), (k * .3, -1.8, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (4, 4, 6), (k * .2, -7.4, .6), (0, 0, 0), "leg", -.06),
        *[box(f"{p}_n{i}", (1, 2, 2), (k * 2.9, .4 - 3.2 * i, -.6), (45, 0, 0), "osteo") for i in range(2)]])
    m.add(f"{p}_lower", f"{p}_upper", (0, -8.4, .4), (56, 0, 0), [box(f"{p}_calf", (4, 6, 5), (k * .1, -1.2, -.4), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (3, 5, 3), (0, -5.2, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, 0), (-32, 0, 0), [box(f"{p}_ank", (3, 3, 3), (0, -.6, .2), (24, 0, 0), "leg", -.04), box(f"{p}_sole", (4, 2, 5), (0, -1.8, 1.2), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 1, 2), (k * x, -2.3, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-1.6, 3.8), (-.5, 4.6), (.6, 4.6), (1.6, 3.6)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light on its feet for an armoured one; the tail is only a tail"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Scelido(H.Maker):
        def attack(self):
            f, n, tl = self.stand, self.neck, self.tail; T = .95; low = lambda c=-.06: f(c, 2, fl=(.08, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); back = n(-4, 0, 50, 22)
            k = [(0, f()), (.14, add(low(), body(0, 6), n(-4, 0, 36, 14), tl(2, -50))), (.23, add(low(-.08), body(0, 10), back, tl(4, -84))), (.35, add(low(-.07), body(0, -3), back, tl(3, 12))), (.44, add(low(), body(0, -10), back, tl(3, 86))),
                 (.58, add(low(-.04), body(0, -6), n(-4, 0, 36, 12), tl(4, 60))), (.80, add(f(-.02, 1), n(0, 0, 8, 4), tl(2, -10))), (1, f())]
            self.put("attack", T, keyed(k), 40, False); self.hit = .35 * T

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail; up = lambda x: max(0.0, x)                                                     # noqa: E731
            # threat: broadside, head low behind the shoulder, back arched
            self.put("display", 2.4, lambda t: add(f(-.03 + .012 * S(2 * t), -2, fl=(.05, 0, 0), br=(-.04, 0, 0)), body(0, 0, 5 * S(t)), n(8, 6, 30 + 4 * S(t), 12), jaw(8 * up(S(3 * t))), tl(4, 26, t)), 48)
            # "scuff": the trunk of a tree stands at its left flank. It leans on it and saws forth and back along it: two strokes of 20 ticks, the hardest pull at ticks 10 and 30. Loop, 40 ticks; DinoShedGoal
            def scuff(t):
                s = S(2 * t); c = S(2 * t + .25); q = {"body": [0, 3 * c, -11 - 3 * up(-s)]}
                return add(f(-.03 + .012 * c, 0, fl=(.05, 0, 0), fr=(-.04, 0, 0), bl=(-.06, 0, 0), br=(.05, 0, 0)), q, n(-6 + 4 * c, -6, 10 + 6 * s, 6 + 6 * s, 10), jaw(5 * up(c)), tl(3, 10, 2 * t))
            self.put("scuff", 2.0, scuff, 40)
            # "molt": shakes itself from head to tail like a wet dog, the flakes fly (ticks 8 to 26 of 34)
            def molt(t):
                e = math.sin(math.pi * min(1, max(0, (t - .10) / .78))) if .10 < t < .88 else 0; w = 7 * t
                return add(f(-.04 * e, 0, fl=(.05 * e, 0, 0), fr=(-.03 * e, 0, 0)), body(0, 4 * e * S(w), 9 * e * S(w)), {"neck_1": [4 * e, 12 * e * S(w + .15), 6 * e * S(w + .15)], "head": [6 * e, 18 * e * S(w + .3), 16 * e * S(w + .3)]},
                           {b: [0, 14 * e * S(w - .16 * i), 0] for i, b in enumerate(self.tails)})
            self.put("molt", 1.7, molt, 68, False)
    return Scelido(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: caiman lizard (leaf green with darker cross bands, orange-red head); desert: sungazer, the giant girdled lizard of South Africa (straw and brown, sun yellow below and on the flanks);
    tundra: emperor goose of the Bering Sea (blue-grey, every scale edged with black and then white; the male with white nape and black throat)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(18, 34, 24), (28, 54, 36), (40, 76, 48), (56, 98, 60), (82, 126, 78), (134, 168, 112), (184, 204, 152)],
            ("forest", 0): [(38, 42, 28), (54, 60, 40), (72, 80, 53), (92, 101, 68), (118, 126, 89), (154, 160, 121), (188, 191, 152)],
            ("desert", 1): [(56, 38, 24), (84, 58, 36), (114, 82, 50), (146, 108, 66), (178, 138, 84), (214, 170, 82), (232, 198, 112)],
            ("desert", 0): [(64, 50, 38), (88, 70, 53), (114, 92, 70), (138, 114, 88), (162, 138, 108), (190, 168, 132), (210, 192, 158)],
            ("arctic", 1): [(24, 26, 32), (42, 47, 56), (64, 71, 82), (88, 97, 109), (114, 124, 136), (156, 165, 174), (204, 209, 212)],
            ("arctic", 0): [(40, 36, 34), (56, 50, 47), (74, 66, 61), (93, 84, 77), (116, 106, 98), (152, 142, 132), (182, 173, 163)]}
    HEADC = {("forest", 1): ((204, 84, 40), (200, 138, 66)), ("forest", 0): ((158, 104, 62), (168, 130, 72)), ("desert", 1): ((178, 138, 84), (172, 110, 56)), ("desert", 0): ((162, 138, 108), (158, 112, 66)),
             ("arctic", 1): ((226, 226, 220), (150, 92, 58)), ("arctic", 0): ((93, 84, 77), (140, 100, 66))}
    # keel, foot of the keel, bars of the pattern
    X_ = {("forest", 1): ((196, 186, 122), (78, 104, 62), (20, 40, 28)), ("forest", 0): ((172, 168, 124), (92, 94, 64), (46, 52, 35)),
          ("desert", 1): ((236, 206, 138), (124, 90, 54), (62, 42, 26)), ("desert", 0): ((206, 188, 154), (118, 96, 74), (74, 58, 44)),
          ("arctic", 1): ((206, 212, 216), (70, 82, 102), (234, 236, 234)), ("arctic", 0): ((178, 170, 160), (92, 84, 77), (206, 198, 188))}
    HORN = (74, 66, 54)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.head_ = self.HEADC[(self.v, int(self.male))][0]

    def coat(self, col, x, y, z, v):
        m = self.male; n = vnoise(x, y, z, 5, 7); X = self.X
        if self.v == "forest":                                                                       # wavy cross bands, broken on the flank; the orange of the head runs out on the neck
            w = (z + 3.0 * (n - .5) + 60) % 7.2
            if w < 2.4 and v > .36 + .2 * n: col = mix(col, X[2], .72 if m else .5)
            elif w > 6.2 and v > .5: col = mix(col, self.ramp[5], .30)
            return mix(col, self.head_, max(0, min(.8, (z - 31 + 6 * (n - .5)) / 9))) if m or z > 36 else col
        if self.v == "desert":                                                                       # sun yellow from below, a dark crescent between the rows
            if v < .42 + .10 * (n - .5): return mix(col, self.ramp[5], .62 if m else .25)
            return mix(col, X[2], .55 if m else .4) if (math.floor(z) % 5 == 0 and n > .36) or n > .78 else col
        if m and z > 32 and v > .42: return mix((228, 226, 218), (196, 160, 112), .5 * n)             # white nape, a little stained
        if m and z > 30 and v < .36: return self.ramp[0]
        r = math.floor(z / 4); a = (math.floor(z) % 4, (math.floor(y if v < .82 else x) + 2 * (r % 2)) % 4)      # scales: rounded edge towards the tail, black, then white
        if v < .2: return col
        edge = a[0] == 0 and a[1] in (1, 2) or a[0] == 1 and a[1] in (0, 3); dark = a[0] == 1 and a[1] in (1, 2)
        return mix(col, X[2], .75 if m else .38) if edge else mix(col, self.ramp[0], .75 if m else .5) if dark else col

    def face(self, col, x, y, z, v, jaw):
        """x, y, z in half pixels of the head"""
        m = self.male; n = vnoise(x * .5, y * .5, z * .5, 2.4, 6); X = self.X
        if self.v == "forest": return mix(mix(col, self.head_, .82 if m else .5), self.ramp[1], .5 if n > .74 and not jaw else 0)
        if self.v == "desert": return mix(col, self.ramp[1], .5) if n > .68 and not jaw else mix(col, self.ramp[5], .5 if m else .2) if v < .3 else col
        if m: return self.ramp[0] if jaw and v < .30 else mix((228, 226, 218), (190, 150, 100), .35 * n) if v > .30 else mix(col, self.ramp[1], .6)
        return mix(col, X[2], .35) if v > .4 and n > .5 else col

    def bony(self, t, j, face):
        """t 0 = foot of the keel, 1 = pale keratin"""
        return mul(mix(self.X[1], self.X[0], max(0, min(1, t))), (1.05 if face == "top" else .97) * (.93 if j % 3 == 2 else 1))

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; m = self.male
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if bone in ("head", "jaw", "l_lid", "r_lid"): return ZH.texel(self, bone, c, face, i, j, rw, rh)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            t = max(1.6, interp(self.TONE, v - self.LOW[self.v])) + (.5 if r == "neck" and math.floor(s) % 3 == 0 else 0)
            if v > .4 and (math.floor(z) + 2 * math.floor(y if v < .8 else x)) % 5 == 0: t += .7                                                        # little round bones in the skin
            return self.coat(T(t), x, y, z, v)
        if r == "osteo":
            u = nx if face in ("top", "bottom") else ny; ridge = nr[1] > 0 and min(u, 1 - u) < .30; return mul(self.X[0] if ridge else mix(self.X[1], self.X[0], .35), .93 if (i + j) % 3 == 2 else 1)
        if r == "keel": return mul(mix(self.X[1], self.X[0], .9 if ny > .55 or nr[1] > .3 else .5), .95 if (i + j) % 2 else 1.03)
        if r == "ring": return self.bony(.55 if (i // 3 + j // 2) % 2 else .3, 0, face) if face != "bottom" else self.ramp[1]
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > 6; v = max(.38, min(.92, y / 24)); t = interp(self.TONE, v) if hi else 2.4
            if out and hi and (math.floor(y) + math.floor(z / 2)) % 4 == 0: t += 1.0                                                                    # wrinkled scales, no armour
            col = T(t if out else t + 1, .5); return col
        if r == "foot": return T(2.2 - (.6 if j == 0 else 0), .4)
        if r == "hoof": return mul((132, 118, 96) if self.v != "arctic" else (104, 100, 96), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.8, .4)
