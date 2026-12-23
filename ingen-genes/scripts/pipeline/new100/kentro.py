"""InGen Genes, new dinosaur no. 6 - Kentrosaurus aethiopicus. Few sharp blocks; outline measured on the silhouette by S. Hartman
(phylopic.org 61a7fd03) and on the Berlin skeleton as photographed and scanned by H. Mallison (2010, Swiss J. Geosci. 103).
Identity: small low plates on neck and shoulders that turn into long spikes from the middle of the back to the tip of the tail, all in PAIRS.
Small details: spikes lean further back and outwards towards the tail, the last pair is the longest, one long spine on each shoulder, tiny
narrow head on a low neck, fore legs little more than half as long as the hind legs, highest point in front of the hips.
Against the Stegosaurus: half as long, plates in pairs and small instead of large and alternating, spikes on half of the back.
Fact: 4 to 4.5 m, 0.7 to 1.6 t, tail reaches 180 degrees round and about 50 km/h at the tip, centre of mass close to the hips (turns fast), could
rear up on hind legs and tail and browse at 3.3 m, two forms of thigh bone (sexes).
Disputed: the long spine sat on the shoulder (as in Gigantspinosaurus and most recent mounts) or on the hip.
Guess: colours, wider plates and longer shoulder spine of the male, living in small herds."""
from kit67 import *
from skin import *
import stego as K67
SP, HIP, SCALE, QUAD, LIKE = "kentrosaurus", 29.0, .62, True, "stegosaurus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20
FY = [17.0]
SHOW = ("walk", "run", "eat", "display", "attack", "idle"); LABEL = dict(display="vira os espinhos para o inimigo", attack="varre com a cauda", eat="fica em pé, apoiado na cauda")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 2, 4), ("minecraft:leather", 1, 3)], guide="forest",
    parts=dict(skull=2, jaw=2, tooth=4, spine=5, ribcage=3, pelvis=3, tail=6, forelimb=3, hindlimb=4, egg=1),
    java=["size(4.5, 1.9, 1.4, 0.55, 0.45)", "body(1100, 5.5, 14)", "armor(4)", "egg(EggSize.MEDIUM, 9500, 0x8A4A26, 0xE8DCC0)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 25, Defense.STAND)", "strike(7, 22)", "famousFor(SourceType.BONE)", "browses()", "warns()", "sweeps()"],
    pt=("Kentrossauro", "Jurássico Sup. · Herbívoro", "Placas na frente, espinhos longos atrás. Dá as costas ao inimigo e varre tudo com a cauda: ataque pela cabeça.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Kentrosaurus", "Late Jurassic · Herbivore", "Plates in front, long spikes behind. It turns its back on the enemy and sweeps its tail: attack from the head.\n\nDNA: Forest. Fossil bones are 3x more likely to be his."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.15, .50, .69, .14, .012, 1.0, 3.0, 16, WALK), run=(.52, .66, .50, .19, .022, 1.6, 2.4, 22, TROT), t=1.2, w=9, fight="spikes")
# z, y, up, down, half width; 116 px = nose to tail tip
ST = dict(t5=(-57, 14.4, .9, .9, .8), t4=(-45, 16.6, 1.9, 2.3, 1.7), t3=(-31, 22.0, 3.5, 3.7, 2.8), t2=(-19, 26.4, 4.2, 5.3, 4.2), t1=(-8, 29, 4.4, 7.8, 6.4),
          h1=(2, 29, 5.3, 11.4, 7.8), b1=(13, 28, 7.8, 14.6, 8.2), b2=(23, 25, 8.4, 11.6, 7.0), b3=(31, 21.6, 6.6, 7.4, 4.8))
NK = dict(n0=(29, 21.8, 6.8, 7.2, 4.6), n1=(39, 20.8, 3.1, 3.4, 2.5), n2=(48.5, 23.6, 2.0, 2.3, 2.0))
PIV = dict(body=(0, 29), tail_1=(-8, 29), tail_2=(-19, 26.5), tail_3=(-31, 22.1), tail_4=(-45, 16.7), neck_1=(30, 21.7), neck_2=(39, 20.8), head=(47.5, 23.7))
# plates and spikes, one row = one pair: bone, z, height, width, lean backwards, splay outwards (degrees)
ROW = [("neck_2", 47.6, 3, 2, 4, 14), ("neck_2", 44.0, 3, 2, 12, 16), ("neck_1", 40.2, 4, 3, 12, 17), ("neck_1", 35.8, 5, 3, 2, 18), ("body", 31.0, 6, 4, -5, 18), ("body", 25.8, 7, 4, 0, 18), ("body", 20.2, 8, 4, 12, 18),
       ("body", 13.4, 10, 3, 22, 20), ("body", 5.4, 11, 3, 31, 22), ("body", -5.2, 11, 3, 34, 24), ("tail_2", -20.3, 12, 2, 42, 26), ("tail_3", -32.5, 12, 2, 58, 28), ("tail_3", -42.6, 12, 2, 65, 30), ("tail_4", -53.0, 17, 2, 74, 24)]


def ridge(z):
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"]]); return interp([(s[0], s[1] + s[2]) for s in q], z)


def turned(lean, splay):
    """axes of a plate: across, along, forwards"""
    s, b = math.radians(splay), math.radians(lean); d = np.array([math.sin(s), math.cos(s) * math.cos(b), -math.cos(s) * math.sin(b)]); f = np.array([0, math.sin(b), math.cos(b)])
    return np.cross(d, f), d, f


def armour(bone):
    out = []; pz, py = PIV[bone]
    for n, (b, z, h, w, lean, splay) in enumerate(ROW):
        if b != bone: continue
        hw = interp([(s[0], s[4]) for s in sorted([*ST.values(), NK["n1"], NK["n2"]])], z)
        p = np.array([max(1.0, min(2.6, hw * .36)), ridge(z) - py - (.6 if n < 13 else 1.4), z - pz]); X, d, f = turned(lean, splay); R = euler(np.column_stack([X, d, f])); tag = dict(n=n, h=h)
        if n < 7:                                                                               # plate: a slab with a pointed top, wider in the male
            r = max(1, int(w * .71)); a = math.radians(45); u, v = d * math.cos(a) + f * math.sin(a), f * math.cos(a) - d * math.sin(a); RD = euler(np.column_stack([X, u, v])); lo, hi = round(h * .5), max(2, round(h * .5))
            out += pair(f"plate{n}", (1, lo + 1, max(1, w - 1)), p + d * lo / 2, R, "plate", .05, **tag) + pair(f"pmid{n}", (1, hi, max(1, w - 1)), p + d * h * .55, R, "plate", .02, **tag) + pair(f"ptip{n}", (1, r, r), p + d * h * .82, RD, "plate", .14, **tag)
            if w > 2: out += pair(f"pm_wide{n}", (1, hi, w), p + d * h * .50, R, "plate", -.03 if n % 2 else .08, **tag)
            continue
        L = [round(h * .36), round(h * .36), h - 2 * round(h * .36)]; q = p.copy(); T = [(2, w), (2, 2), (1, 1)]
        for i, (l, (tx, tz)) in enumerate(zip(L, T)):
            out += pair(f"spike{n}_{i}", (tx, l + 1, tz), q + d * (l / 2 - .3), R, "spike", .03 * (2 - i), at=sum(L[:i]) / h, ln=(l + 1) / h, **tag); q = q + d * l
    return out


def shoulder():
    """the long spine: a round bony base flat on the shoulder, the spike points back and outwards"""
    out = []; d = np.array([.56, .34, -.76]); d /= np.linalg.norm(d); X = np.cross(d, (0, 1, 0)); X /= np.linalg.norm(X); R = euler(np.column_stack([X, d, np.cross(X, d)])); p = np.array([5.4, -6.6, 27.5])
    out += pair("spinebase", (2, 5, 5), p + (.2, 0, 0), (0, 24, 0), "boss")
    for sex, L in (("pm", (4, 6, 7)), ("pf", (4, 4, 3))):
        q = p + d * .5
        for i, l in enumerate(L): out += pair(f"{sex}_para{i}", ((3, 2, 1)[i], l + 1, (3, 2, 1)[i]), q + d * l / 2, R, "spike", .03 * (2 - i), at=sum(L[:i]) / sum(L), ln=l / sum(L), n=20, h=sum(L)); q = q + d * l
    return out


def build(hip=HIP):
    m = D.Model(SP, 2.4, shadow=1.0); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.72 if side else .94, wb=.74 if side else .82), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1)), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)), *armour("body"), *shoulder()])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + armour("neck_1"))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, 0)) + armour("neck_2"))
    bone("head", "neck_2", [
        box("skull", (5, 5, 5), (0, .2, 1.8), (0, 0, 0), "skull"), box("snout", (4, 4, 4), (0, -.1, 5.8), (6, 0, 0), "snout"), box("beak", (3, 3, 3), (0, -.7, 8.8), (12, 0, 0), "beak"), *pair("brow", (1, 1, 3), (2.4, 2.3, 2.2), (4, 0, 0), "brow")], (12, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.65 * k, 1.2, 2.3), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.0, 1.4), (0, 0, 0), [box("jaw", (4, 2, 6), (0, -.6, 3.0), (-2, 0, 0), "jaw"), box("jawbeak", (2, 2, 3), (0, -.7, 6.7), (-8, 0, 0), "beak"), box("tongue", (2, 1, 5), (0, .2, 3.6), (-2, 0, 0), "tongue")])
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n == 1, o=(0, 2 if n < 3 else 1)) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 4.9, FY[0], 28), (24, 0, 0), [box(f"{p}_sh", (4, 10, 8), (k * .1, .2, 0), (0, 0, 0), "leg"), box(f"{p}_up", (4, 6, 6), (k * .1, -5.6, .2), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -7.6, 0), (-40, 0, 0), [box(f"{p}_fore", (4, 9, 4), (0, -3.6, .2), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, .2), (16, 0, 0), [box(f"{p}_palm", (4, 3, 5), (0, -1.4, .3), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 1), (k * x, -1.9, 2.9), (0, 0, 0), "hoof", .08) for i, x in enumerate((-1.3, .1, 1.4))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.4, hip - 1.4, -.5), (-16, 0, 0), [box(f"{p}_th", (5, 14, 11), (k * .4, -2.8, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 7, 7), (k * .2, -11, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -13.8, 0), (26, 0, 0), [box(f"{p}_calf", (4, 6, 6), (k * .1, -1.6, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (4, 8, 4), (0, -7.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-10, 0, 0), [box(f"{p}_sole", (5, 4, 6), (0, -2, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 1), (k * x, -3, 3.5), (0, 0, 0), "hoof", .08) for i, x in enumerate((-1.7, 0, 1.7))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """what this animal does with its tail: turns its rump on the enemy, sweeps from side to side; stands up on hind legs and tail to browse"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Kentro(H.Maker):
        def attack(self):
            f, n, tl = self.stand, self.neck, self.tail; T = 1.1; brace = lambda c=-.05: f(c, 5, fl=(.10, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); back = n(-6, 0, 58, 26)
            k = [(0, f()), (.12, add(brace(), body(0, 6), n(-4, 0, 40, 18), tl(4, -60))), (.21, add(brace(-.07), body(0, 11), back, tl(6, -104))),                 # winds up to one side, watches over its shoulder
                 (.32, add(brace(-.06), body(0, -2), back, tl(10, 8))), (.40, add(brace(-.05), body(0, -11), back, tl(10, 104))),                         # tick 7: right behind it, fastest here
                 (.54, add(brace(-.04), body(0, -8), n(-4, 0, 44, 20), tl(8, 84))), (.78, add(f(-.02, 1), n(0, 0, 10, 4), tl(4, -14))), (1, f())]
            self.put("attack", T, keyed(k), 44, False); self.hit = .32 * T

        def rear(self, pitch, y=0.0):
            """on hind legs and tail, fore legs folded before the breast"""
            p = self.stand(y, pitch, fl=(0, 1, 0), fr=(0, 1, 0))
            for q, s in (("fl", 6), ("fr", -5)):
                l = self.legs[q]; sh = self.shoulder(pitch, l); p.update({l.names[0]: [22 + s, 0, 0], l.names[1]: [-34 + s, 0, 0], l.names[2]: [34, 0, 0], l.names[0] + "@pos": [0, sh[1], -sh[0]]})
            return p

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; up = lambda x: max(0.0, x)
            # threat: rump to the enemy, fore legs braced and low, the raised tail swings slowly, the head looks back past the shoulder
            self.put("display", 2.6, lambda t: add(f(-.05 + .008 * S(2 * t), 6, fl=(.10, 0, 0), fr=(.03, 0, 0)), body(0, -5 * S(t)), n(-8, 0, 62 + 5 * S(t + .2), 28), jaw(8 * up(S(3 * t))), tl(16, 62, t)), 52)
            self.A["sniff"] = self.A["eat"]                                     # what it does on the ground: crops ferns; "eat" is the high branch
            chew = keyed([(0, n(-16, 30)), (.10, n(-20, 26)), (.16, n(-10, 38, 4, 6)), (.24, n(-14, 34, 6, 8)), (.50, n(-12, 34, 4, 4)), (.60, n(-20, 24, -6, -8)), (.66, n(-9, 38, -6, -8)), (.74, n(-14, 34, -4, -6)), (1, n(-16, 30))])
            self.put("eat", 4.4, lambda t: add(self.rear(-44 + 1.2 * S(2 * t), -.02), body(0, 0, 1.5 * S(t)), chew(t), jaw(9 * up(S(14 * t))), tl(26, w, t)), 60)
    return Kentro(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(K67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: a bongo (chestnut, thin white bars); desert: a thorny devil (ochre and rust blotches, cream seams); tundra: a crested porcupine (black-brown, quills in bands)
    RAMP = {("forest", 1): [(52, 26, 20), (92, 42, 26), (132, 60, 32), (160, 78, 40), (182, 104, 58), (206, 158, 112), (232, 204, 166)],
            ("forest", 0): [(66, 46, 34), (90, 65, 47), (114, 84, 60), (134, 102, 74), (154, 122, 92), (182, 154, 124), (206, 184, 156)],
            ("desert", 1): [(98, 44, 28), (146, 72, 38), (190, 112, 54), (212, 146, 78), (226, 176, 112), (240, 212, 162), (248, 232, 200)],
            ("desert", 0): [(116, 88, 64), (142, 110, 80), (166, 134, 98), (184, 154, 116), (200, 174, 138), (218, 198, 166), (232, 218, 192)],
            ("arctic", 1): [(24, 20, 20), (40, 33, 31), (58, 48, 44), (78, 66, 60), (104, 90, 82), (156, 142, 130), (200, 190, 178)],
            ("arctic", 0): [(66, 60, 56), (86, 78, 73), (106, 97, 90), (124, 115, 107), (146, 136, 128), (176, 167, 158), (200, 193, 184)]}
    HEADC = {("forest", 1): ((226, 120, 44), (242, 184, 60)), ("forest", 0): ((130, 98, 72), (178, 132, 70)), ("desert", 1): ((168, 48, 32), (248, 206, 84)), ("desert", 0): ((168, 132, 98), (184, 140, 76)),
             ("arctic", 1): ((196, 62, 48), (236, 176, 70)), ("arctic", 0): ((120, 106, 98), (168, 138, 94))}
    # plates: middle, edge; spikes: root, shaft, point; pattern of the body
    X_ = {("forest", 1): ((230, 122, 40), (250, 214, 128), (74, 40, 28), (236, 222, 190), (48, 32, 28), (244, 232, 206)), ("forest", 0): ((144, 110, 78), (178, 146, 110), (86, 62, 46), (204, 188, 160), (88, 68, 54), (196, 172, 142)),
          ("desert", 1): ((172, 46, 30), (250, 226, 172), (120, 50, 30), (244, 220, 172), (150, 60, 34), (146, 50, 32)), ("desert", 0): ((172, 130, 94), (214, 188, 152), (128, 96, 70), (216, 198, 168), (142, 108, 80), (144, 108, 80)),
          ("arctic", 1): ((40, 32, 32), (214, 66, 48), (34, 28, 28), (240, 232, 214), (36, 28, 28), (222, 212, 194)), ("arctic", 0): ((106, 94, 88), (152, 138, 128), (74, 66, 62), (206, 198, 186), (88, 78, 72), (172, 162, 152))}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def marks(self, s, v, x, y, z): return 0

    def coat(self, s, v, x, y, z):
        """1 = the second colour"""
        n = vnoise(x, y, z, 6, 1)
        if self.v == "forest": return .30 + .1 * n < v < .93 and (s + 1.5 * (n - .5)) % 7 < 1.15                                             # thin bars down the flank
        if self.v == "desert": return v > .36 and vnoise(x, y, z, 5.5, 3) + .10 * math.sin(s / 2.6) > .56                                     # blotches
        return .36 < v < .50 + .08 * (n - .5) and -14 < s < 34 or v > .5 and rnd(math.floor(s / 2), math.floor(v * 14), 4) > .90                 # pale line along the flank, flecks

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; m = self.male
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); mid, edge, root, shaft, point, pat = self.X
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s if r == "neck" else z; base = T(interp(self.TONE, v - self.LOW[self.v]))
            if r == "neck" and v < .36 and (math.floor(s) + math.floor(v * 12 if sf else x + 40)) % 2 == 0: return mul(self.ramp[6], .98)           # small throat bones
            return mix(base, pat, .84 if m else .6) if self.coat(s, v, x, y, z) else base
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (15 if bone[0] == "b" else 11); v = max(.38, min(.95, y / 34)); base = T(interp(self.TONE, v) if hi else 3.4 if self.v != "forest" else 1.2, .5 if hi else .3)
            if not out: return T(4.4, .4)
            if hi and self.coat(z, v, x, y, z): return mix(base, pat, .84 if m else .6)
            return mix(base, pat, .8 if m else .5) if self.v == "forest" and not hi and 5 < y < 7.2 else base                                     # white garter over a dark foot
        if r == "foot": return T((1.0 if self.v != "desert" else 3.0) if j else 1.8, .4)
        if r == "hoof": return mul((150, 134, 108) if self.v != "arctic" else (112, 104, 98), 1.1 if face == "top" else .85 if j == rh - 1 else 1)
        if r == "plate":
            f = .9 if (i + j // 2) % 3 == 0 else 1.03
            if not sf: return mul(edge if not key.startswith("plate") else mix(self.ramp[1], edge, ny), .95)
            if key.startswith("plate"): return mul(mix(self.ramp[1], mid, min(1, ny * 1.8)), f)
            if key.startswith("ptip"): return mul(edge if min(i, j) == 0 else mix(mid, edge, .5), f)
            return mul(edge if i in (0, rw - 1) and rw > 2 else mid, f)
        if r == "boss": return mul(mix(root, shaft, .35), 1.1 if face == "top" else .85 if (i + j) % 3 == 0 else 1)
        if r == "spike":
            f = c.at + ny * c.ln
            if self.v == "arctic": col = root if f < .16 else shaft if math.floor(f * 5.2) % 2 else point                                          # quill of a porcupine
            else: col = mix(root, shaft, min(1, max(0, (f - .06) / .26))) if f < .72 else mix(shaft, point, min(1, (f - .72) / .14))
            return mul(col, (.9 if (j + i) % 4 == 0 else 1.03) * (.84 if face in ("bottom", "back") else 1))
        if r == "tongue": return TONGUE
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((92, 78, 62) if self.v != "arctic" else (58, 52, 50), 1.16 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "jaw": return MOUTH if face == "top" else T(5.0, .3)
        if r == "lid": return mul(self.ramp[1], 1)
        if r == "brow": return mul(self.ridge if m else self.ramp[1], 1)
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j == 1 and a == 0: return mul(self.ramp[0], .5)
            if sf and j == rh - 1: return T(5.2, .3)
            return T(1.6 if face == "top" else 2.6, .4)
        if sf:
            E = {(1, 1): (16, 11, 10), (2, 1): self.eye, (1, 2): (16, 11, 10), (2, 2): mul(self.eye, .78)}
            if (a, j) in E: return E[(a, j)]
            if a <= 3 and 1 <= j <= 2: return mul(self.ramp[0], 1)
            if self.v == "forest" and a == 3 and j == 3: return mix(T(3), pat, .8 if m else .4)                                                    # white cheek spot of a bongo
            return T(1.8 if j == 0 else 2.8 if j < 4 else 4.8, .4)
        return T(1.6 if face in ("top", "front") else 5 if face == "bottom" else 2.4, .4)
