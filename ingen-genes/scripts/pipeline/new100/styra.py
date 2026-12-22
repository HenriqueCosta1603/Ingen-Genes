"""InGen Genes, new dinosaur no. 3 - Styracosaurus albertensis. Few sharp blocks.
Identity: a crown of long spikes on a short round frill and ONE tall straight horn on the nose; no horns over the eyes, only low bumps.
Small details: the frill is a thick bony frame with skin over two big windows, cheek spikes, a deep narrow parrot beak, huge nostrils, short tail, rhino shoulders.
Against the Triceratops: 5.3 m instead of 9, higher shoulders, short tail, open frill with spikes instead of a solid shield with small triangles.
Fact: 5 to 5.5 m, 1.8 to 2.7 t, four long spikes of 50 to 55 cm, a third long pair on some skulls and short on others, brow horns replaced by pits in adults, a bonebed.
Guess: colours, bristle-free skin, which sex had the long third pair (here the male), living in herds, the charge of a rhino."""
from kit67 import *
from skin import *
import trike as K67
SP, HIP, SCALE, QUAD, LIKE = "styracosaurus", 33.0, .8, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95
FY = [26.0]; DEADNECK = -20
SHOW = ("walk", "stalk", "eat", "display", "attack", "idle"); LABEL = dict(stalk="investe", display="raspa o chão e ameaça", attack="chifrada")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=8, jaw=4, tooth=5, spine=4, ribcage=3, pelvis=2, tail=2, forelimb=3, hindlimb=3, egg=1),
    java=["size(5.3, 1.9, 1.7, 0.70, 0.5)", "body(2400, 7.6, 13)", "armor(4)", "egg(EggSize.MEDIUM, 10000, 0x7A4A2A, 0x2E8FA6)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 40, Defense.STAND)", "strike(6, 20)", "famousFor(SourceType.BONE)", "warns()", "charges()"],
    pt=("Estiracossauro", "Cretáceo Sup. · Herbívoro", "Uma coroa de espinhos de meio metro e um chifre só, no nariz. Raspa o chão antes de investir: saia da frente.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Styracosaurus", "Late Cretaceous · Herbivore", "A crown of spikes half a metre long and a single horn, on the nose. It paws the ground before it charges: step aside.\n\nDNA: Badlands. Fossil bones are 3x more likely to be his."))
WALK, TROT, GALLOP = (0, .25, .5, .75), (0, .5, .5, 0), (0, .46, .14, .60)
CYCLE = dict(walk=(1.10, .60, .67, .17, .013, 1.2, 2.5, 20, WALK), run=(.42, .78, .42, .24, .035, 2.0, 1.5, 28, TROT), charge=(.36, .78, .40, .24, .05, 2.0, .8, 30, GALLOP), t=1.15, w=6, fight="horns")
# z, y, up, down, half width
ST = dict(t5=(-44, 20.0, 1.1, 1.3, 1.1), t4=(-37, 22.4, 2.2, 2.6, 2.1), t3=(-30, 25.2, 3.6, 4.4, 3.4), t2=(-22, 28.2, 5.6, 7.0, 5.4), t1=(-13, 31.0, 7.8, 10.4, 8.2),
          h1=(-2, 33, 9.2, 14.2, 10.6), b1=(11, 34, 10.2, 16.6, 12.4), b2=(23, 33.6, 10.4, 15.6, 11.4), b3=(32, 32, 7.8, 12, 8.8))
NK = dict(n0=(29.5, 32, 8.0, 12, 8.6), n1=(40, 31.5, 6.8, 9, 6.6))
PIV = dict(body=(0, 33), tail_1=(-13, 31.4), tail_2=(-22, 28.4), tail_3=(-30, 25.4), tail_4=(-37, 22.6), neck_1=(30, 32), head=(38.5, 32.5))


def build(hip=HIP):
    m = D.Model(SP, 2.6, shadow=1.1); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.8 if side else 1.0, wb=.72 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1)), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0))])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 0)))
    head(m, bone)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n == 1, o=(0, 2 if n < 3 else 1)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def spike(key, x, y, z, a, back, L, w):
    """bone spike in its horn sheath: three blocks, each thinner, bending a little outwards; a = degrees from the midline, back = lean"""
    out, p = [], np.array([x, y, z], float)
    for i, (l, t) in enumerate(zip(L, w)):
        an, b = math.radians(a + 5 * i), math.radians(back + 5 * i); d = np.array([math.sin(an) * math.cos(b), math.cos(an) * math.cos(b), -math.sin(b)])
        X = np.cross(d, (0, 0, 1)); X /= np.linalg.norm(X); R = np.column_stack([X, d, np.cross(X, d)])
        out += pair(f"{key}{i}", (t, l + 1, max(1, t - (1 if t > 2 else 0))), p + d * (l / 2 - .5), euler(R), "spike" if i < len(L) - 1 else "spiketip", .02 * (len(L) - i), at=i / len(L)); p = p + d * l
    return out


def head(m, bone):
    bone("head", "neck_1", [
        box("skull", (11, 12, 11), (0, .8, 4.6), (0, 0, 0), "skull"), *pair("brow", (2, 2, 6), (5.0, 5.2, 5.0), (-6, 0, 0), "brow"),
        box("snout", (8, 12, 8), (0, -.4, 12.6), (6, 0, 0), "snout"), box("nose", (6, 11, 6), (0, -1.6, 17.8), (10, 0, 0), "snout"),
        box("beak", (4, 8, 4), (0, -3.6, 21.4), (12, 0, 0), "beak"), box("beaktip", (2, 6, 3), (0, -6.0, 23.2), (16, 0, 0), "beak"),
        box("cheek", (9, 5, 8), (0, -6.4, 2.8), (0, 0, 0), "cheek"),
        *pair("jugal", (2, 6, 5), (5.6, -4.4, 3.2), (0, 0, 14), "jugal"), *pair("epijugal", (2, 4, 3), (7.2, -8.2, 3.0), (0, 0, 26), "epi"),
        # the one horn, straight up from the nose, wide and flat from the side
        box("nhorn0", (4, 4, 7), (0, 5.4, 14.8), (6, 0, 0), "nhorn", .05), box("nhorn1", (3, 6, 5), (0, 9.4, 14.7), (3, 0, 0), "nhorn", .03), box("nhorn2", (2, 5, 4), (0, 14.2, 14.6), (0, 0, 0), "nhorn"), box("nhorn3", (1, 5, 2), (0, 18.4, 14.4), (-4, 0, 0), "nhorn")], (20, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (4.65 * k, 2.8, 4.6), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -4.6, 1.6), (0, 0, 0), [box("jaw", (6, 4, 14), (0, -2.2, 8), (-2, 0, 0), "jaw"), box("jawbeak", (3, 4, 6), (0, -1.8, 17.0), (-12, 0, 0), "beak"), box("tongue", (3, 1, 12), (0, .2, 9), (-2, 0, 0), "tongue")])
    F_ = [box("bar", (3, 14, 3), (0, 7, .2), (0, 0, 0), "frame"), box("root", (11, 6, 4), (0, 1.4, .6), (0, 0, 0), "frame"),
          *pair("window", (7, 11, 1), (4.8, 7.8, -.2), (0, 8, 0), "window"),
          *pair("rim", (3, 13, 3), (9.8, 8.0, -.8), (0, 12, 6), "frame", .03), *pair("arch", (9, 3, 3), (5.4, 14.2, -.4), (0, 8, 13), "frame", .06), *pair("squamosal", (7, 7, 2), (8.4, 2.6, -.4), (0, 14, 0), "frame")]
    F_ += spike("pike3_", 3.4, 14.6, -.6, 11, 4, (6, 6, 6), (4, 3, 2)) + spike("pike4_", 8.6, 13.2, -1.0, 34, 6, (6, 6, 5), (4, 3, 2))
    F_ += [c for c in spike("pm_pike5_", 10.6, 9.4, -1.6, 60, 8, (5, 5, 4), (3, 2, 1))] + spike("pf_pike5_", 10.6, 9.4, -1.6, 60, 8, (3, 2), (3, 2))
    F_ += [*pair("epi6", (4, 3, 2), (11.6, 5.6, -1.6), (0, 14, 10), "epi"), *pair("epi7", (3, 3, 2), (12.0, 2.0, -1.6), (0, 14, 0), "epi"), *pair("hook", (2, 3, 3), (1.6, 15.6, .8), (24, 0, 20), "epi")]
    m.add("frill", "head", (0, 4.4, -.4), (-60, 0, 0), F_)


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.6, FY[0], 25), (24, 0, 0), [box(f"{p}_sh", (7, 16, 12), (0, 1.8, 0), (0, 0, 0), "leg"), box(f"{p}_up", (6, 9, 8), (k * .2, -8, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.4, 0), (-36, 0, 0), [box(f"{p}_elbow", (6, 7, 7), (k * .1, -1.6, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_fore", (5, 8, 5), (0, -7, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10, .4), (12, 0, 0), [box(f"{p}_palm", (7, 5, 7), (0, -2.5, .6), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 3, 2), (k * x, -3.5, z), (0, k * y, 0), "hoof", .06) for i, (x, z, y) in enumerate(((-2.3, 4.1, 0), (.1, 4.4, 0), (2.5, 3.9, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.8, hip, -3), (-20, 0, 0), [box(f"{p}_th", (8, 18, 15), (k * .4, -3.4, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (7, 9, 10), (k * .3, -13, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -15.6, 0), (34, 0, 0), [box(f"{p}_calf", (6, 9, 8), (k * .1, -2.4, -.4), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (5, 8, 6), (0, -8.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.8, 0), (-14, 0, 0), [box(f"{p}_sole", (8, 5, 9), (0, -2.5, .6), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 3, 2), (k * x, -3.5, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-3.0, 4.8), (-1.0, 5.2), (1.0, 5.2), (3.0, 4.8)))]])


def post(mk):
    L = mk.A["leap"]["bones"]; [L.pop(b) for b in list(L) if b not in ("neck_1", "head", "jaw")]


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """what this animal does with its horn: digs the ground, runs with the head down, throws the horn up"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Styra(H.Maker):
        def attack(self):
            f, n, tl = self.stand, self.neck, self.tail
            k = [(0, f()), (.18, add(f(-.05, 4, fl=(-.05, 0, 0), fr=(.05, 0, 0)), n(20, 20), tl(-5))), (.335, add(f(-.03, -1, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-2, -4), tl(5))),
                 (.46, add(f(.0, -7, fl=(.12, 0, 0), fr=(-.04, 0, 0)), n(-20, -15, 0, 6, 14), jaw(10), tl(9))), (.66, add(f(-.02, -1), n(-6, 0, 0, -8, -10), tl(2))), (1, f())]
            self.put("attack", .9, keyed(k), 28, False); self.hit = .335 * .9
            self.gait("charge")                                            # gallop with the horn forward; goes into the slot of the creeping step, which a plant eater does not need
            for t, v in self.A["charge"]["bones"]["neck_1"]["rotation"].items(): v[0] = round(v[0] + 17, 2)
            for t, v in self.A["charge"]["bones"]["head"]["rotation"].items(): v[0] = round(v[0] + 17, 2)
            for t, v in self.A["charge"]["bones"]["tail_1"]["rotation"].items(): v[0] = round(v[0] + 9, 2)
            # the hit at the end of the run: only trunk, neck and head move, the legs keep on galloping
            k = keyed([(0, n(17, 17)), (.18, n(24, 22)), (.42, add(n(-18, -18, 0, 5, 14), jaw(14))), (.66, add(n(-14, -14, 0, -4, -8), jaw(6))), (1, n())])
            self.put("leap", .6, k, 14, False)

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; self.A["stalk"] = self.A.pop("charge"); self.speed["stalk"] = self.speed.pop("charge"); up = lambda x: max(0.0, x)
            # threat: horn low, crown upright and swinging, one forefoot rakes the soil three times, then the other
            def rake(t):
                q = (t * 6) % 1; r = (.12 - .30 * min(1, q / .55) if q < .55 else -.18 + .30 * (q - .55) / .45, 0 if q < .55 else .10 * math.sin(math.pi * (q - .55) / .45), 14 if q < .55 else 26)
                e = min(1, 12 * min(t % .5, .5 - t % .5)); r = tuple(v * e for v in r); return dict(fr=r) if t < .5 else dict(fl=r)
            self.put("display", 3.0, lambda t: add(f(-.05, 5, **rake(t)), n(16, 15 + 2 * S(6 * t), 0, 9 * S(2 * t), 9 * S(2 * t + .1)), jaw(6 * up(S(6 * t))), tl(12, 12, 2 * t)), 60)
            # resting pose with a slow swing of the crown, a snort and a shake
            g = keyed([(0, n()), (.08, n(4, 2, 16, 14)), (.24, n(4, 2, 18, 16)), (.34, n(-4, -4, -14, -12)), (.48, n(-4, -4, -16, -14)), (.56, n(6, 8)), (.60, n(6, 8, 0, 0, 14)), (.63, n(6, 8, 0, 0, -14)), (.66, n(6, 8, 0, 0, 12)), (.69, n(6, 8, 0, 0, -10)), (.73, n(2, 2)), (1, n())])
            self.put("idle", 8.0, lambda t: add(f(-.012 - .006 * S(2 * t)), {"body": [.4 * S(3 * t), 0, .5 * S(t)]}, g(t), jaw(5 * up(S(22 * t)) if t < .5 else 8 if .57 < t < .7 else 0), tl(0, w * 1.4, 3 * t)), 100)
    return Styra(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(K67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(46, 28, 22), (78, 45, 30), (112, 65, 39), (142, 86, 50), (170, 112, 68), (210, 166, 120), (234, 204, 164)],
            ("forest", 0): [(60, 48, 38), (80, 64, 50), (99, 80, 62), (118, 97, 76), (140, 117, 93), (170, 147, 121), (194, 173, 147)],
            ("desert", 1): [(66, 46, 38), (116, 84, 62), (164, 128, 92), (194, 160, 118), (214, 184, 142), (234, 214, 180), (246, 234, 210)],
            ("desert", 0): [(112, 92, 72), (138, 115, 90), (160, 136, 107), (178, 154, 124), (195, 172, 142), (215, 195, 167), (230, 214, 189)],
            ("arctic", 1): [(28, 28, 34), (44, 44, 52), (62, 62, 71), (82, 82, 91), (108, 108, 116), (168, 168, 172), (206, 206, 208)],
            ("arctic", 0): [(78, 74, 72), (98, 93, 90), (117, 111, 107), (135, 129, 124), (155, 149, 144), (184, 179, 174), (206, 202, 198)]}
    # face and frame, eye
    HEADC = {("forest", 1): ((66, 38, 28), (240, 178, 52)), ("forest", 0): ((104, 82, 62), (176, 128, 64)), ("desert", 1): ((74, 48, 38), (244, 196, 72)), ("desert", 0): ((150, 124, 96), (184, 136, 72)),
             ("arctic", 1): ((48, 48, 58), (238, 186, 74)), ("arctic", 0): ((122, 116, 112), (168, 142, 98))}
    # skin of the windows, its ring, pattern on the body
    W = {("forest", 1): ((34, 142, 164), (238, 202, 92), (222, 176, 120)), ("forest", 0): ((104, 128, 126), (168, 146, 106), (158, 134, 106)), ("desert", 1): ((204, 58, 40), (250, 226, 170), (62, 42, 36)), ("desert", 0): ((186, 122, 92), (218, 194, 158), (132, 106, 82)),
         ("arctic", 1): ((244, 168, 40), (250, 236, 190), (206, 206, 210)), ("arctic", 0): ((178, 154, 112), (200, 194, 184), (182, 178, 174))}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.__class__.W[(self.v, int(self.male))]; self.RIM = mix(self.ridge, self.ramp[2], .15 if self.male else .5)

    def marks(self, s, v, x, y, z):
        """big scales in staggered rows, slightly raised (light above, dark below)"""
        row = math.floor(v * 5); cs = s + (row % 2) * 4.5; ci = math.floor(cs / 9); a, b = cs % 9 - 3 - 2 * rnd(ci, row, 3), (v * 5 - row) * 6 - 3
        return (.9 if b < -.4 else -.9) if .34 < v < .95 and rnd(ci, row, 8) > .35 and abs(a) < 1.6 and abs(b) < 1.6 else 0

    def coat(self, s, v, x, y, z):
        """1 = the second colour: thin broken stripes (forest), a dark band along the flank (desert), a pale saddle (tundra)"""
        n = vnoise(x, y, z, 7, 1)
        if self.v == "forest": return .32 < v < .97 and (s + 3 * (n - .5) + (1 - v) * 3) % 8 < 1.5 and vnoise(x, y, z, 5, 4) > .36
        if self.v == "desert": return .30 + .05 * (n - .5) < v < .42 + .08 * (n - .5) and s > -16
        return v > .66 + .2 * (n - .5) + .0007 * (s - 6) ** 2 and s > -16

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); skin, ring, pat = self.X; m = self.male
        if r in ("torso", "neck", "tail", "leg"):
            base = super().texel(bone, c, face, i, j, rw, rh)
            if r == "leg":
                if y < 20 or nr[0] * side < -.5: return mix(base, self.ramp[0 if self.v == "desert" else 1], .6) if y < 15 and (self.v == "desert" or m) else mix(base, pat, .7 if m else .4) if self.v == "forest" and nr[0] * side >= -.5 and (y - 15) % 4 < 1.3 and y > 15 else base            # dark stockings, okapi rings
                s, v = z, max(.36, min(1, (y - 4) / 40))
            else: s, v = self.spine(bone, y, z); s = z
            return mix(base, pat, .82 if m else .66) if self.coat(s, v, x, y, z) else base
        if r in ("spike", "spiketip", "nhorn"):                                                 # dark root, ivory, dark point
            f = (c.at if r != "nhorn" else int(key[-1]) / 4) + (1 - ny) / (3 if r != "nhorn" else 4)
            col = interp([(0, 0.), (.16, .25), (.4, .9), (.72, .8), (1, .25)], f); col = mix((78, 58, 46), (232, 218, 186) if m else (206, 192, 164), col)
            return mul(col, (.9 if (j + (i // 2)) % 3 == 0 else 1.03) * (.84 if face == "back" else 1))
        if r == "epi": return mul((206, 190, 158) if m else (184, 170, 142), 1.08 if face == "top" else .82 if j == rh - 1 else 1)
        if r == "window":
            if face not in ("front", "back"): return self.RIM
            u, w = abs(q[0]) - 4.8, -q[1] - 7.8; d = math.hypot(u / 3.5, (w - .6) / 5.0)
            if face == "back": return mul(mix(skin, self.ramp[2], .6), .95)
            fan = math.floor(math.degrees(math.atan2(abs(q[0]), -q[1] + 3)) / 7) % 2                      # folds fan out from the skull
            if d > 1.08: return self.RIM
            col = ring if d > .84 else mix(skin, ring, .5) if w > 1.6 and fan else mul(skin, .72) if fan or w < -4 else skin
            return mul(col, 1.04 if (math.floor(u) + math.floor(w / 2)) % 2 else .94)
        if r == "frame":
            if face == "back": return mul(self.ramp[2], .92)
            return mul(self.RIM, (1.22 if j == 0 or face == "top" else .84 if j == rh - 1 else 1) * (.92 if rnd(i // 2, j // 2, len(key)) < .3 else 1.03))
        if r == "jugal": return mul(mix(self.RIM, self.ramp[3], .5), .88 if i % 3 == 2 else 1.05)
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((92, 78, 62) if self.v != "arctic" else (70, 68, 72), (1.14 if face == "top" else .84 if j == rh - 1 else .95 if j % 3 == 2 else 1.03) * (.82 if key == "beaktip" else 1))
        if r == "snout":
            if face == "bottom": return MOUTH
            if key == "nose" and sf and 3 <= j <= 6 and 1 <= a <= 3 and (j, a) not in ((3, 3), (6, 1)): return mul(self.ramp[0], .55)            # huge nostril
            if j == rh - 1 and sf: return mul(self.ramp[0], .7)
            if self.v == "desert" and sf and m: return T(5.4 if j >= 6 else 1.2, .4)                       # mask: dark above, white below
            return T(1.4 if face == "top" else 1.8 if j < 3 else 3.0, .5)
        if r == "skull" and sf:
            E = {(4, 2): (16, 11, 10), (5, 2): self.eye, (6, 2): self.eye, (4, 3): (16, 11, 10), (5, 3): mul(self.eye, .8), (6, 3): mul(self.eye, .7)}
            if (a, j) in E: return E[(a, j)]
            if 3 <= a <= 7 and 1 <= j <= 4: return mul(self.ramp[0], .9)
            if self.v == "desert" and m: return T(5.4 if j >= 8 else 1.2 if a < 8 else 2.4, .4)
            return T(1.6 if j < 2 else 2.6 if j < 7 else 4.0, .5)
        return super().texel(bone, c, face, i, j, rw, rh)
