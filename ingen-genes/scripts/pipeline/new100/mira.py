"""InGen Genes, new dinosaur no. 39 - Miragaia longicollum. Few sharp blocks; outline measured on the skeletal reconstruction of the holotype ML 433 in Mateus, Maidment & Christiansen 2009
(Proc. R. Soc. B 276, fig. 1a; only to take measurements), fore legs after its bones (humerus 71.5 cm, ulna 57 cm), the neck raised by 14 degrees against the drawing.
Identity: the longest neck of all plated dinosaurs, 17 vertebrae, more than most long-necked giants have.
Small details: plates in pairs, small and three-cornered on the neck with a notch and a hook at the rear of the point, tall and narrow on the back; two pairs of very long, thin, straight tail spikes
(about 0.9 of the thigh bone); long low skull with a beak that turns down and is narrower behind its tip; long columnar fore legs.
Against the Stegosaurus: paired narrow plates, neck twice as long. Against the Kentrosaurus and the Gigantspinosaurus: no spine on the shoulder, no spikes on the back.
Fact: about 6 to 6.5 m and 2 t, Lourinha (Portugal), Late Jurassic; the front half and (second animal, Costa & Mateus 2019) much of the rear are known. Some think it is a Dacentrurus.
Guess: skull roof, height of the plates of the back, colours, company of the giants that lived in the same place."""
from kit67 import *
from skin import *
import stego as K67
import mira_head as GH
SP, HIP, SCALE, QUAD, LIKE = "miragaia", 32.0, .80, True, "stegosaurus"
SHUT = (0, 0, 0); SHUTX = .92; DEADNECK = -18; PITCH = 4
FY = [27.0]
SHOW = ("walk", "run", "reach", "display", "attack", "eat"); LABEL = dict(reach="apanha as folhas que caem", display="guarda: costas para o caçador", attack="varre com os espinhos da cauda", eat="come plantas baixas")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 3, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=2, jaw=3, tooth=4, spine=7, ribcage=3, pelvis=3, tail=3, forelimb=4, hindlimb=3, egg=1),
    java=["size(6.5, 2.4, 1.7, 0.50, 0.45)", "body(2000, 5.6, 14)", "armor(4)", "egg(EggSize.LARGE, 10000, 0x4E6A34, 0xD8D49A)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 24, Defense.STAND)", "strike(7, 24)", "famousFor(SourceType.BONE)", "sweeps()", "escorts()"],
    pt=("Miragaia", "Jurássico Sup. · Herbívoro", "Pescoço de 17 ossos. Anda com os gigantes, come as folhas que eles derrubam e guarda os filhotes.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Miragaia", "Late Jurassic · Herbivore", "A neck of 17 bones. Walks with giants, eats the leaves they drop and guards their young.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.25, .58, .70, .13, .010, .9, 2.6, 15, WALK), run=(.58, .70, .51, .17, .018, 1.5, 2.2, 20, TROT), t=1.35, w=9, fight="spikes")
# z, y, up, down, half width; 15.5 px of the printed page (at 330 dpi) = 1
ST = dict(t5=(-62, 28.2, .8, .8, .7), t4=(-51, 29.4, 1.7, 1.5, 1.4), t3=(-36, 31.4, 3.0, 3.0, 2.7), t2=(-21, 33.0, 4.6, 5.2, 4.6), t1=(-10.5, 34.0, 5.4, 7.6, 7.0),
          h1=(0, 33.0, 8.4, 13.6, 8.8), b1=(10.5, 32.0, 9.8, 15.2, 9.2), b2=(20, 31.6, 9.4, 12.6, 7.8), b3=(28, 31.4, 6.9, 8.8, 5.2))
NK = dict(n0=(26, 31.6, 7.2, 7.6, 5.0), n1=(35.6, 33.9, 3.9, 4.0, 3.1), n2=(44.4, 35.5, 2.9, 2.9, 2.4), n3=(52.4, 37.2, 2.4, 2.3, 2.0), n4=(59.6, 39.4, 2.0, 2.0, 1.8))
PIV = dict(body=(0, 32), tail_1=(-10.5, 34), tail_2=(-21, 33.0), tail_3=(-36, 31.4), tail_4=(-51, 29.4), neck_1=(27, 32.0), neck_2=(35.6, 33.9), neck_3=(44.4, 35.5), neck_4=(52.4, 37.2), head=(59.4, 39.6))
WT = .62
# one row = one pair of plates: bone, z, height, width, lean backwards, splay outwards (degrees); last two rows are the spikes of the tail
ROW = [("neck_4", 57.4, 2, 2, -4, 12), ("neck_4", 54.2, 3, 2, -4, 13), ("neck_3", 50.2, 3, 3, -6, 13), ("neck_3", 46.2, 3, 3, -6, 14), ("neck_2", 41.8, 4, 3, -8, 14), ("neck_2", 37.6, 4, 3, -8, 14), ("neck_1", 33.0, 5, 4, -10, 15), ("neck_1", 28.2, 6, 4, -8, 15),
       ("body", 22.8, 7, 4, 0, 15), ("body", 16.8, 8, 5, 4, 15), ("body", 10.4, 9, 5, 8, 15), ("body", 4.0, 9, 5, 12, 15), ("body", -2.4, 8, 5, 16, 15), ("body", -8.0, 7, 4, 20, 15), ("tail_1", -14.0, 7, 4, 24, 15), ("tail_1", -19.4, 6, 3, 26, 16),
       ("tail_2", -25.0, 6, 3, 28, 16), ("tail_2", -30.4, 6, 2, 30, 16), ("tail_3", -36.6, 5, 2, 32, 17), ("tail_3", -42.0, 4, 2, 34, 17), ("tail_3", -48.4, 18, 2, 66, 30), ("tail_4", -56.0, 18, 2, 80, 34)]
SPK = 20


def ridge(z):
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"], NK["n3"], NK["n4"]]); return interp([(s[0], s[1] + s[2]) for s in q], z)


def turned(lean, splay):
    """axes of a plate: across, along, forwards"""
    s, b = math.radians(splay), math.radians(lean); d = np.array([math.sin(s), math.cos(s) * math.cos(b), -math.cos(s) * math.sin(b)]); f = np.array([0, math.sin(b), math.cos(b)])
    return np.cross(d, f), d, f


def turned_(lean, splay): return euler(np.column_stack(turned(lean, splay)))


def armour(bone):
    out = []; pz, py = PIV[bone]
    for n, (b, z, h, w, lean, splay) in enumerate(ROW):
        if b != bone: continue
        hw = interp([(s[0], s[4]) for s in sorted([*ST.values(), NK["n1"], NK["n2"], NK["n3"], NK["n4"]])], z)
        p = np.array([max(.9, min(3.0, hw * .32)), ridge(z) - py - (.6 if n < SPK else 1.2), z - pz]); X, d, f = turned(lean, splay); R = euler(np.column_stack([X, d, f])); tag = dict(row=n)
        if n < SPK:                                                                              # plate: two slabs that meet in a point, one along the straight rear edge, one along the sloping front edge
            b = max(1, w - 2); t = math.atan2(w - b * .5 - .6, h); a = max(1, round(w * .5)); u, v = d * math.cos(t) - f * math.sin(t), f * math.cos(t) + d * math.sin(t); top = p + d * h - f * (w / 2 - .5)
            out += pair(f"plate{n}", (1, h + 1, a), top - d * (h + 1) / 2 + f * (a / 2 - .5), R, "plate", .06, **tag) + pair(f"pfro{n}", (1, h + 1, b + 1), top - u * (h + 1.6) / 2 + v * (b / 2 - .3), euler(np.column_stack([X, u, v])), "plate", .0, **tag)
            out += pair(f"pend{n}", (1, 2, 1), top + d * .1 + f * .1, turned_(lean + 8, splay), "plate", .02, **tag)
            continue
        L = [6, 6, h - 12]; q = p.copy(); T = [(2, 2), (1, 2), (1, 1)]
        for i, (l, (tx, tz)) in enumerate(zip(L, T)):
            out += pair(f"spike{n}_{i}", (tx, l + 1, tz), q + d * (l / 2 - .3), R, "spike", .03 * (2 - i), at=sum(L[:i]) / h, ln=(l + 1) / h, **tag); q = q + d * l
    return out


def build(hip=HIP):
    m = D.Model(SP, 2.4, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .92, wb=.70 if side else .82), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    tk = dict(diag=1, tuck=True)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), **tk), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), **tk), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), **tk), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), **tk),
        *armour("body")])
    for a, b, n, q in (("n0", "n1", 1, (1, 1)), ("n1", "n2", 2, (1.2, .6)), ("n2", "n3", 3, (1.2, .6)), ("n3", "n4", 4, (1.2, 0))):
        bone(f"neck_{n}", "body" if n == 1 else f"neck_{n - 1}", seg(f"neck_{n}", f"neck{n}", a, b, "neck", o=q, tuck=True) + armour(f"neck_{n}"))
    A, B = PIV["neck_4"], PIV["head"]; GH.add(m, "neck_4", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(tk if n == 1 else {})) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.0, FY[0], 24.4), (20, 0, 0), [box(f"{p}_sh", (5, 14, 9), (0, -1.4, 0), (0, 0, 0), "leg"), box(f"{p}_el", (5, 7, 7), (0, -9.4, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.4, 0), (-32, 0, 0), [box(f"{p}_fore", (5, 8, 6), (0, -2.4, .1), (0, 0, 0), "leg", -.1), box(f"{p}_wri", (4, 7, 5), (0, -7.8, .1), (0, 0, 0), "leg", -.02)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.0, .2), (12, 0, 0), [box(f"{p}_palm", (5, 4, 6), (0, -1.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.8, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.0), (0, 3.3), (1.7, 3.0)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.8, hip - 1.4, -.3), (-13, 0, 0), [box(f"{p}_th", (6, 17, 12), (k * .4, -3.8, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 9, 9), (k * .3, -12.6, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -16.6, 0), (22, 0, 0), [box(f"{p}_calf", (5, 6, 7), (k * .1, -1.6, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (4, 8, 6), (0, -7.2, -.3), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-9, 0, 0), [box(f"{p}_sole", (5, 4, 7), (0, -2, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.6), (0, 4.0), (1.7, 3.6)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


def maker(sp):
    """long neck: picks up what falls from the trees over it; on guard it looks back past its flank while the tail points at the hunter"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    up = lambda x: max(0.0, x)

    class Miragaia(H.Maker):
        def back(self, k, y=1.0):
            """the neck in a curve to its left, head past the flank: sees what is behind it"""
            return add(self.neck(-6 * k, 4 * k, 128 * y, 24 * y))

        def attack(self):
            """the tail both ways, for whoever stands behind it; the head stays turned to the enemy"""
            f, tl = self.stand, self.tail; T = 1.0; brace = lambda c=-.04: f(c, 3, fl=(.07, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); b = self.back
            k = [(0, f()), (.14, add(brace(), body(0, 5), b(1, .75), tl(4, -52))), (.23, add(brace(-.06), body(0, 8), b(1), tl(5, -88))), (.35, add(brace(-.05), body(0, -3), b(1), tl(7, 12))), (.44, add(brace(-.04), body(0, -8), b(1, .95), tl(7, 88))),
                 (.58, add(brace(-.03), body(0, -5), b(1, .7), tl(6, 64))), (.80, add(f(-.02, 1), b(.4, .2), tl(3, -12))), (1, f())]
            self.put("attack", T, keyed(k), 40, False); self.hit = .35 * T

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail
            # on guard: rump to the hunter, looks back at it, the spikes swing slowly
            self.put("display", 2.6, lambda t: add(f(-.03 + .008 * S(2 * t), 2, fl=(.05, 0, 0), fr=(-.02, 0, 0), bl=(-.04, 0, 0), br=(.04, 0, 0)), body(0, 3 * S(t)), self.back(1, .92 + .05 * S(2 * t + .2)), jaw(6 * up(S(3 * t))), tl(7, 40, t)), 52)
            # under a feeding giant: head up, snaps at a falling twig, chews, looks up again
            hi, dn = n(-52, 6), n(-22, -2)
            k = keyed([(0, hi), (.10, add(n(-56, -4), jaw(16))), (.15, add(n(-58, -8, 6, 6), jaw(20))), (.19, add(n(-54, 0, 6, 6), jaw(2))), (.32, dn), (.62, add(dn, n(0, 0, -10, -6))), (.74, add(n(-50, 4, -8, -4))), (.80, add(n(-57, -8, -8, -8), jaw(20))), (.84, add(n(-53, 0, -8, -6), jaw(2))), (1, hi)])
            self.put("reach", 4.6, lambda t: add(f(-.012 - .004 * S(2 * t), -2.5), k(t), jaw(5 * up(S(12 * t))) if .30 < t < .64 or t > .88 else jaw(), tl(2, 9, 2 * t)), 60)
    return Miragaia(sp)


class Coat(Skin):
    """Three animals of the Iberian peninsula. forest: the Iberian emerald lizard (green with black specks, the male with a blue head and throat);
    desert: the Iberian ibex (sandy brown, black line along the flank, black fronts of the legs, pale belly); tundra: the azure-winged magpie (pale grey, black cap, white throat, blue wings and tail)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # dark to light: 0 darkest ... 6 lightest
    RAMP = {("forest", 1): [(34, 46, 24), (50, 72, 32), (68, 98, 42), (88, 122, 54), (114, 146, 72), (166, 178, 104), (208, 208, 144)],
            ("forest", 0): [(52, 48, 32), (72, 68, 44), (92, 90, 58), (112, 110, 72), (134, 130, 90), (172, 164, 122), (200, 192, 154)],
            ("desert", 1): [(82, 54, 36), (116, 80, 52), (148, 108, 72), (172, 130, 90), (194, 154, 112), (222, 194, 156), (240, 224, 196)],
            ("desert", 0): [(104, 84, 64), (130, 108, 84), (154, 132, 106), (172, 150, 124), (190, 170, 144), (212, 196, 172), (228, 216, 196)],
            ("arctic", 1): [(112, 106, 106), (142, 136, 135), (170, 164, 162), (190, 184, 181), (206, 201, 197), (226, 222, 217), (240, 238, 233)],
            ("arctic", 0): [(104, 102, 102), (130, 128, 127), (154, 152, 150), (172, 170, 167), (188, 186, 182), (206, 204, 199), (220, 218, 212)]}
    HEADC = {("forest", 1): ((0, 0, 0), (196, 140, 56)), ("forest", 0): ((0, 0, 0), (170, 126, 66)), ("desert", 1): ((0, 0, 0), (206, 160, 70)), ("desert", 0): ((0, 0, 0), (178, 138, 78)),
             ("arctic", 1): ((0, 0, 0), (150, 104, 60)), ("arctic", 0): ((0, 0, 0), (142, 106, 70))}
    # dark pattern, colour of head or tail, foot of the plate, edge of the plate, root of the spike, its point, line round the eye
    X_ = {("forest", 1): ((22, 28, 18), (52, 112, 150), (44, 62, 30), (196, 200, 96), (54, 50, 34), (222, 214, 178), (38, 70, 84)), ("forest", 0): ((54, 46, 32), (118, 114, 80), (76, 70, 46), (164, 156, 108), (74, 64, 48), (204, 194, 162), (72, 66, 46)),
          ("desert", 1): ((48, 34, 28), (60, 42, 32), (72, 48, 34), (206, 170, 116), (66, 50, 38), (226, 210, 174), (96, 66, 44)), ("desert", 0): ((116, 94, 72), (124, 100, 78), (110, 88, 68), (190, 168, 134), (92, 76, 60), (210, 196, 166), (118, 96, 74)),
          ("arctic", 1): ((30, 31, 38), (74, 126, 172), (52, 92, 136), (150, 192, 218), (44, 46, 56), (226, 226, 222), (44, 44, 50)), ("arctic", 0): ((88, 86, 90), (120, 144, 164), (106, 124, 142), (174, 186, 194), (80, 80, 86), (206, 204, 198), (86, 84, 88))}
    HORN = (66, 60, 50)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.ring = self.X[6]

    def face(self, x, y, z, v, T):
        """the head: x, y, z in half pixels"""
        D_, L = self.X[0], self.X[1]; st = 1 if self.male else .55; n = rnd(int(x), int(y + 40), int(z + 40))
        if self.v == "forest":                                                                    # blue head, darker above, black specks; the throat brighter
            c = mix(T(3.0), mul(L, interp([(0, 1.22), (.45, 1.08), (.8, .86), (1, .74)], v)), .88 * st)
            return mix(c, D_, .55 * st) if n > .90 and v > .3 else c
        if self.v == "desert":                                                                    # dark blaze down the muzzle, pale jaw
            if v > .70 and z > 7: return mix(T(2.2), D_, .72 * st)
            return T(interp([(0, 5.6), (.3, 4.8), (.5, 3.4), (1, 2.6)], v))
        if v > .46 - .03 * min(z, 8): return mul(mix(T(3), D_, .94 * st), 1.02 + .1 * (n > .8))     # black cap down to the lower edge of the eye
        return T(5.6, .2)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return GH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp); D_, L, foot, edge, root, point, _ = self.X; st = .92 if m else .60
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); n = vnoise(x, y, z, 5, 1) - .5; w = rnd(int(x + 60), int(y + 20), int(z + 90))
            if self.v == "forest":
                t = interp([(0, 5.8), (.16, 5.4), (.30, 4.4), (.5, 3.4), (.8, 2.6), (1, 2.0)], v); base = T(t)
                if r == "neck":                                                                  # the blue of the head runs out over the front half of the neck
                    b = max(0, min(1, (z - 40 + 6 * n) / 9)) * (1 if v < .55 else .7) * st
                    if b: base = mix(base, mul(L, interp([(0, 1.2), (.5, 1.0), (1, .78)], v)), b)
                dot = rnd(int((x + 90) / 1.3), int((y + 20) / 1.3), int((z + 90) / 1.3), 7)
                return mix(base, D_, .78 * st) if v > .34 and dot > .88 - .14 * (v > .62) else base
            if self.v == "desert":
                t = interp([(0, 6.0), (.22, 5.6), (.30, 4.2), (.5, 3.4), (.8, 2.8), (1, 2.2)], v); base = T(t)
                if r == "torso" and .27 + .06 * n < v < .37 + .06 * n: return mix(base, D_, .85 * st)      # line along the flank
                if v > .93 or r == "tail" and z < -46: return mix(base, D_, .7 * st)
                if r == "neck" and v < .26: return mix(base, D_, .55 * st) if m else base                  # dark throat of the ram
                return base
            t = interp([(0, 5.8), (.25, 5.2), (.5, 4.0), (.8, 3.2), (1, 2.8)], v); base = T(t, .35)
            if r == "neck" and v > .52 and z > 46 + 5 * n: return mix(base, D_, .92 * st)                   # the cap ends in the neck
            if r == "tail" and v > .20: return mix(base, mul(L, .92 + .2 * w), max(0, min(1, (-z - 13 + 5 * n) / 7)) * .9 * (1 if m else .75))
            return base
        if r == "leg":
            out = nr[0] * side > -.5; n = vnoise(x, y, z, 4, 5) - .5; v = max(.42, min(.9, y / 40)); base = T(interp(self.TONE, v) if self.v != "arctic" else 4.0, .4)
            if self.v == "forest": return mix(base, D_, .75 * st) if rnd(int((x + 90) / 1.3), int((y + 20) / 1.3), int((z + 90) / 1.3), 7) > .84 and out else base
            if self.v == "desert": return mix(base, D_, .85 * st) if (face == "south" or face == "north") and nr[2] < -.5 and y < 25 or y < 6 else T(4.8) if not out else base
            return mix(base, D_, (.85 if y < 12 + 4 * n else 0) * st)
        if r == "foot": return mul(mix(T(2.4), D_, st * .85), 1.12 if j == 0 else .98)
        if r == "hoof": return mul((150, 138, 112) if self.v != "arctic" else (112, 110, 108), 1.1 if face == "top" else .85 if j == rh - 1 else 1)
        if r == "plate":
            f = .92 if (i + j // 2) % 3 == 0 else 1.03; h = 1.3 if key.startswith("pend") else ny; col = mix(foot, edge, max(0, min(1 if m else .75, (h - .34) / .60)))
            return mul(col, f if sf else .90)
        if r == "spike":
            f = c.at + ny * c.ln; col = mix(root, point, max(0, min(1, (f - .15) / .55)))
            return mul(col, (1.08 if nr[1] > .5 else .84 if nr[1] < -.5 else .98) * (.95 if j % 3 == 1 else 1))
        return T(2.4)
