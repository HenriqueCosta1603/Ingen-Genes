"""InGen Genes, new dinosaur no. 25 - Borealopelta markmitchelli. Few sharp blocks. Head after the skull of the holotype; hips, tail and hind legs of the only fossil
are missing, so the outline of the trunk is measured on the relative Edmontonia by S. Hartman (phylopic.org af64af4c, only to take measurements), lowered to 5.5 m; armour after Brown (2017, PeerJ 5 e4066).
Identity: one long pair of spines that leaves the shoulders sideways and sweeps back like the horns of a bull, three collars of keeled bone on the neck, close cross rows of small plates over a broad low back, long tail without a club.
Small details: narrow head with fused plates and a hooked beak, rusty red back over a pale belly, spines paler than the rest of the armour, short column legs, hoofed toes.
Against the Euoplocephalus and the Ankylosaurus: no club, narrow head, no horns on the skull, many small rows instead of tall cones, two shoulder spines.
Fact: 5.5 m, about 1.3 t, reddish brown back and pale belly (countershading, Brown et al. 2017), 3 collars and 12 rows over the ribs, horn adds a quarter to the length of the spines, last meal almost only ferns, with charcoal from burnt ground (Brown et al. 2020).
The long spine may have had a colour of its own (Brown 2017); that it was pale is a guess. Guess: tundra and desert colours, longer spines of the male, pressing itself to the ground, sowing ferns."""
from kit67 import *
from skin import *
import borea_head as BH
SP, HIP, SCALE, QUAD, LIKE = "borealopelta", 18.0, .80, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -16; PITCH = 24
FY = [13.4]
SHOW = ("walk", "run", "display", "attack", "eat", "call"); LABEL = dict(display="se agacha e vira fortaleza", attack="espeta com o ombro", eat="come samambaia")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=4, jaw=3, tooth=4, spine=4, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=3, egg=1),
    java=["size(5.5, 1.45, 1.4, 0.50, 0.45)", "body(1300, 5.6, 8)", "armor(14)", "egg(EggSize.MEDIUM, 10500, 0x8C4A30, 0xE6D2B4)",
          "life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 25, 15, Defense.STAND)", "strike(8, 26)", "famousFor(SourceType.BONE)", "hunkers()", "ferns()"],
    pt=("Borealopelta", "Cretáceo Inf. · Herbívoro", "Achado com a pele. Come só samambaia e semeia outras. Atacado, cola no chão e quem morde se espeta.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Borealopelta", "Early Cretaceous · Herbivore", "Found with its skin. Eats only ferns and sows more. Attacked, it hugs the ground and biters get spiked.\n\nDNA: Forest. Fossil bones are 3x more likely to be his."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.05, .60, .70, .14, .012, .8, 3.0, 14, WALK), run=(.46, .74, .50, .20, .022, 1.4, 2.6, 20, TROT), t=1.25, w=8, fight="club")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-59, 13.2, .7, .7, .8), t4=(-44, 13.8, 1.3, 1.3, 1.6), t3=(-30, 15.0, 2.3, 2.3, 3.0), t2=(-18, 17.2, 4.1, 3.7, 5.4), t1=(-8, 19.4, 5.6, 6.6, 8.6),
          h1=(3, 19.6, 7.2, 9.6, 11.0), b1=(14, 19.4, 7.6, 9.9, 11.6), b2=(24, 18.6, 6.8, 8.6, 9.8), b3=(31, 17.8, 5.0, 6.0, 6.8))
NK = dict(n0=(29, 17.8, 5.0, 6.0, 6.2), n1=(36, 17.4, 4.0, 4.6, 4.6), n2=(42.5, 17.8, 3.0, 2.7, 3.2))
PIV = dict(body=(0, 18), tail_1=(-8, 20), tail_2=(-18, 17.6), tail_3=(-30, 15.2), tail_4=(-44, 13.9), neck_1=(30, 18.6), neck_2=(36, 17.8), head=(42, 18.2))
WT = .58
# cross rows of plates: z, then per plate (share of the half width, size)
ROW = [(20.6, ((.22, 3), (.62, 3))), (17.0, ((.22, 3), (.62, 3))), (13.4, ((.22, 2), (.62, 3))), (9.8, ((.22, 2), (.62, 3))), (6.2, ((.22, 2), (.62, 2))), (2.6, ((.22, 2), (.62, 2))),
       (-1.0, ((.24, 2), (.64, 2))), (-4.6, ((.24, 2), (.64, 2))), (-11.0, ((.30, 2),)), (-15.0, ((.32, 2),)), (-20.4, ((.34, 2),)), (-25.0, ((.36, 1),))]
SIDE = [(17.6, 5), (12.4, 5), (7.2, 4), (2.0, 4), (-3.2, 4), (-10.4, 4), (-14.6, 3), (-20.4, 3), (-25, 3), (-33, 2), (-38, 2)]


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    q = sorted(ST.values()); g = lambda i, v: interp([(s[0], s[i]) for s in q], v)
    c, u, d, w = (g(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(g(1, z + 3) + g(2, z + 3) - g(1, z - 3) - g(2, z - 3), 6)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def owner(z): return "body" if z > -8 else "tail_1" if z > -18 else "tail_2" if z > -30 else "tail_3"


def rows(bone):
    out = []; pz, py = PIV[bone]
    for n, (z, row) in enumerate(ROW):
        if owner(z) != bone: continue
        for i, (f, s) in enumerate(row):
            x, y, t, sl = at(z, f); out += pair(f"kb{n}_{i}", (s, s, 3), (x, y - py - (.26 if s > 2 else .18) * s, z - pz), (sl, 0, 45 + t), "osteo")
    for n, (z, s) in enumerate(SIDE):                                                            # triangular plates that stand out along the flank
        if owner(z) != bone: continue
        x, _, _, _ = at(z, 1); c = interp([(q[0], q[1]) for q in sorted(ST.values())], z); out += pair(f"side{n}", (s, 2 if s > 3 else 1, s), (x - .4, c - py + .4, z - pz), (0, 45, -8), "side")
    return out


def rod(key, a, b, w, h, role, inf=0.0):
    """tapering spines are chains of these: a bar from a to b (x, y, z) on both sides"""
    a, b = np.array(a, float), np.array(b, float); f = (b - a) / np.linalg.norm(b - a); X = np.cross([0, 1, 0], f); X /= np.linalg.norm(X); Y = np.cross(f, X)
    return pair(key, (w, h, np.linalg.norm(b - a) + .8), (a + b) / 2, euler(np.column_stack([X, Y, f])), role, inf)


def spine(z, y):
    """the parascapular spine: out of the shoulder sideways, then back and a little up, like the horn of a bull; bone below, only horn at the end"""
    P = [(7.6, y, z), (12.0, y + .3, z + .4), (15.0, y + 1.2, z - 2.6), (16.4, y + 2.4, z - 6.6)]
    return [*rod("sp0", P[0], P[1], 5, 4, "spine0"), *rod("sp1", P[1], P[2], 4, 3, "spine1"), *rod("sp2", P[2], P[3], 3, 2, "spine2"), *rod("pf_sp3", P[3], (16.6, y + 3.0, z - 8.6), 1, 1, "spine3"),
            *rod("pm_sp3", P[3], (16.6, y + 3.6, z - 10.2), 2, 2, "spine3"), *rod("pm_sp4", (16.6, y + 3.6, z - 10.2), (16.2, y + 4.6, z - 13.0), 1, 1, "spine3")]


def collar(key, z, y0, w, h, s):
    """half ring of bone, open below: a top plate and two side plates, a keel on each, growing towards the side"""
    e = w / 2 + 1.0
    return [box(key, (w, 2, 4), (0, y0, z), (8, 0, 0), "ring"), *pair(key + "s", (2, h, 4), (e, y0 - h / 2 + .1, z), (0, 0, 24), "ring"),
            *pair(key + "k", (2, 2, 4), (w * .28, y0 + .9, z), (4, 0, 45), "osteo"), *pair(key + "q", (3, 3, 4), (e + .2, y0 - .5, z), (0, -8, 66), "osteo"),
            *rod(key + "t", (e + 1.0, y0 - h * .62, z + .4), (e + 1.0 + s, y0 - h * .62 + .5, z - s * .5), 3, 2, "side"), *rod(key + "u", (e + 1.0 + s, y0 - h * .62 + .5, z - s * .5), (e + 1.6 + s * 1.3, y0 - h * .62 + 1.0, z - s * 1.2), 2, 1, "spine3")]


def build(hip=HIP):
    m = D.Model(SP, 1.7, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .94, wb=.66 if side else .80), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *rows("body"), *spine(24.6, 1.6), *collar("ring3", 28.4, 5.0, 8, 6, 3)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + collar("ring2", 3.2, 3.4, 6, 5, 2))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 0)) + collar("ring1", 2.4, 2.9, 5, 4, 1.4))
    A, B = PIV["neck_2"], PIV["head"]; BH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(dict(diag=1) if n == 1 else {})) + rows(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.9, FY[0], 24.4), (28, 0, 0), [box(f"{p}_sh", (5, 9, 7), (0, .6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 5, 5), (0, -4.2, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -5.6, 0), (-44, 0, 0), [box(f"{p}_fore", (4, 7, 5), (0, -1.9, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.2, .2), (16, 0, 0), [box(f"{p}_palm", (5, 3, 5), (0, -1.5, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.8, 2.6), (-.6, 2.9), (.6, 2.9), (1.8, 2.6)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.8, hip - 2.6, -.5), (-22, 0, 0), [box(f"{p}_th", (5, 11, 9), (k * .3, -1.8, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (4, 5, 6), (k * .2, -7.0, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -8.2, 0), (38, 0, 0), [box(f"{p}_calf", (4, 5, 5), (k * .1, -1.2, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (4, 5, 4), (0, -4.2, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -6.4, 0), (-16, 0, 0), [box(f"{p}_sole", (5, 3, 6), (0, -1.5, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-1.7, 3.1), (0, 3.6), (1.7, 3.1)))]])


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

    class Borea(H.Maker):
        def attack(self):
            """a shove with one shoulder: turns the side towards the enemy and drives the long spine into it"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.1; low = lambda c, z=0: f(c, 0, fl=(z, 0, 0), fr=(-z, 0, 0))
            k = [(0, f()), (.18, add(low(-.12, -.06), H.spin(-16), body(0, -8, -5), n(8, 4, -20, -10), tl(2, 24))), (.27, add(low(-.14, -.06), H.spin(-20), body(0, -10, -6), n(8, 4, -24, -12), tl(2, 30))),
                 (.365, add(low(-.05, .10), H.spin(38), body(0, 8, 7), n(4, 6, 26, 12), tl(-4, -34))), (.50, add(low(-.05, .10), H.spin(44), body(0, 8, 6), n(4, 6, 24, 10), tl(-2, -26))), (.76, add(low(-.02), H.spin(14), n(0, 0, 6, 4), tl(0, 10))), (1, f())]
            self.put("attack", T, keyed(k), 44, False); self.hit = .365 * T

        def calm(self):
            super().calm(); n, tl = self.neck, self.tail; rot, pos = H.BA.pose_from_anim(self.A["rest"], 0)
            # fortress: belly flat on the ground, legs tucked away, chin down between the shoulders, only plates and spines to bite on
            legs = {b: v for b, v in rot.items() if b.split("_")[0] in ("bl", "br", "fl", "fr") or b.startswith("tail")}; legs.update({b + "@pos": v for b, v in pos.items()})
            chin = self.reach(add(legs, body()), 4, gap=.5)
            self.put("display", 2.0, lambda t: add(legs, chin, n(0, 0, 0, 5 * S(t)), body(0, 2.2 * S(t), 1.2 * S(2 * t)), tl(0, 46, t)), 40)
    return Borea(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


class Coat(Skin):
    """forest: the colours read from the fossil, rust over cream; desert: a thorny devil, ochre with brown saddles; tundra: a pangolin in frost, slate with pale plates"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(52, 27, 22), (80, 40, 30), (110, 56, 40), (138, 74, 50), (166, 102, 70), (206, 164, 122), (226, 196, 156)],
            ("forest", 0): [(62, 42, 33), (88, 61, 47), (112, 80, 61), (134, 98, 75), (156, 121, 95), (194, 164, 132), (214, 190, 160)],
            ("desert", 1): [(82, 52, 32), (122, 80, 46), (158, 108, 60), (186, 134, 76), (206, 158, 100), (228, 194, 144), (240, 216, 176)],
            ("desert", 0): [(98, 78, 58), (128, 104, 78), (154, 128, 98), (174, 148, 116), (192, 168, 136), (214, 194, 164), (228, 212, 186)],
            ("arctic", 1): [(34, 38, 44), (50, 56, 64), (70, 77, 86), (92, 99, 108), (118, 125, 132), (168, 173, 176), (202, 206, 206)],
            ("arctic", 0): [(60, 60, 60), (80, 80, 80), (100, 100, 99), (120, 119, 117), (142, 140, 137), (178, 176, 171), (202, 199, 194)]}
    HEADC = {("forest", 1): ((0, 0, 0), (206, 160, 74)), ("forest", 0): ((0, 0, 0), (172, 134, 78)), ("desert", 1): ((0, 0, 0), (214, 186, 98)), ("desert", 0): ((0, 0, 0), (178, 146, 90)),
             ("arctic", 1): ((0, 0, 0), (206, 168, 92)), ("arctic", 0): ((0, 0, 0), (166, 138, 96))}
    # ridge of a plate, its foot, horn of the long spines, bare skin between the rows
    X_ = {("forest", 1): ((196, 142, 96), (92, 48, 36), (232, 208, 164), (62, 34, 28)), ("forest", 0): ((176, 142, 110), (96, 68, 54), (206, 186, 152), (76, 54, 43)),
          ("desert", 1): ((236, 204, 146), (134, 86, 50), (246, 226, 184), (102, 66, 40)), ("desert", 0): ((206, 184, 148), (134, 108, 82), (222, 206, 176), (112, 90, 68)),
          ("arctic", 1): ((214, 218, 218), (84, 92, 100), (238, 238, 230), (44, 50, 57)), ("arctic", 0): ((186, 184, 178), (98, 98, 96), (212, 208, 200), (72, 72, 71))}
    HORN = (66, 56, 48)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def back(self, z, v, x, y):
        """close rows of small plates across the back with bare skin between them; None = plain skin"""
        if v < .56 + .05 * (vnoise(x, y, z, 5, 3) - .5) or not -40 < z < 23: return None
        k = (z + 80) % 3.6 if z > -8 else (z + 80) % 4.2
        if k < .95: return self.X[3]
        s = math.floor(x if v > .84 else y * 1.2); peb = (s + math.floor(z / 3.6)) % 3 == 0
        if self.v == "desert" and vnoise(x, y, z, 9, 4) > .60: return mul(self.ramp[1], 1.08 if peb else .96)                    # brown saddles
        return mul(mix(self.ramp[2], self.X[0], .10 if peb else 0), 1.08 if peb else .95)

    def bony(self, t, j, face): return mul(mix(self.X[1], self.X[0], max(0, min(1, t))), (1.05 if face == "top" else .97) * (.94 if j % 3 == 2 else 1))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return BH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); b = self.back(z, v, x, y) if r != "neck" else None
            if b: return b
            t = interp(self.TONE, v - self.LOW[self.v]) + (.5 if r == "neck" and math.floor(s) % 3 == 0 else 0)
            if .24 < v < .6 and rnd(math.floor(x + y), math.floor(z), 3) > .86: t += 1                                            # small round scales on the flank
            return T(t)
        if r == "osteo":
            u = nx if face in ("top", "bottom") else ny; ridge = nr[1] > 0 and min(u, 1 - u) < .30; return mul(self.X[0] if ridge else mix(self.X[1], self.X[0], .32), .94 if (i + j) % 3 == 2 else 1)
        if r == "side": return self.bony(.30 + .55 * (1 - abs(nz - .5)) if face in ("top", "bottom") else .9, i, face)
        if r.startswith("spine"):                                                                                                # dark foot, pale horn towards the tip
            t = dict(spine0=.05, spine1=.55, spine2=.9, spine3=1.0)[r]; k = nz if face not in ("front", "back") else .5
            return mul(mix(self.X[1], self.X[2], min(1, t + (.35 * k if r != "spine3" else 0))), (1.06 if nr[1] > .5 else .9 if nr[1] < -.5 else 1) * (.95 if (i + j) % 4 == 0 else 1))
        if r == "ring": return self.bony(.42 if (i // 2 + j // 2) % 2 else .24, 0, face) if face != "bottom" else self.ramp[1]
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > 8; v = max(.36, min(.80, y / 26)); t = interp(self.TONE, v) if hi else 3.4
            if out and (math.floor(y) + math.floor(z / 2)) % 4 == 0: t -= .8
            return T(t if out else t + 1, .4)
        if r == "foot": return T(3.2 - (.6 if j == 0 else 0), .4)
        if r == "hoof": return mul((104, 92, 78) if self.v != "arctic" else (84, 82, 80), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
