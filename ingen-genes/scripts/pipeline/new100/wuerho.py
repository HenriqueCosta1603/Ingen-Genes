"""InGen Genes, new dinosaur no. 92 - Wuerhosaurus homheni. Few sharp blocks. 1 model pixel = 5 cm.
Measurements: Dong 1973 and 1990 (pelvis, sacrum, two back vertebrae, shoulder, humerus, two plates, tail vertebrae; no skull, no hind leg), the vertebrae as figured by Li and others 2024; what is missing after the most complete
Stegosaurus (NHMUK PV R36730, every bone measured in Maidment, Brassey & Barrett 2015, enlarged by 1.25: thigh 1.07 m, shin 62 cm, upper arm 56 cm).
Identity: the low, long plates in two alternating rows, more like shingles than leaves, over very broad hips.
Small details: front ends of the hip bones flare far outwards, so the belly is broader than in any other of its family; tall spines over the root of the tail keep the line of the back high there; short upright fore legs; two pairs of tail spikes;
long narrow head, throat with little bones.
Against the Stegosaurus: plates longer than high, body broader and lower; Tuojiangosaurus: no pairs of spear heads; Kentrosaurus: spikes only at the end of the tail.
Fact: about 7 m and 4 t, Early Cretaceous of the Dzungarian Basin in Xinjiang, one of the last of its family. The plates look long and low, but Maidment and others (2008) hold that they are broken; the low shape is the older reading and is kept here.
Guess: colours, tail spikes (known from its relatives), that dew ran together on the plates and that it shook the water off."""
from kit67 import *
from skin import *
import stego as K67
import wuerho_head as GH
from huayang import turned
from tuo import body, jaw, ease
SP, HIP, SCALE, QUAD, LIKE = "wuerhosaurus", 34.0, .8, True, "stegosaurus"
SHUT = (0, 0, 0); SHUTX = .84; DEADNECK = -20; PITCH = 22
FY = [21.6]
SHOW = ("walk", "gather", "drench"); LABEL = dict(gather="junta o orvalho nas placas", drench="sacode a água", attack="cauda em quem vem por trás", run="corre")
INFO = dict(clade="ORNITHISCHIAN", regions=["desert"], drops=[("minecraft:bone", 3, 6), ("minecraft:leather", 2, 4)], guide="desert",
    parts=dict(skull=3, jaw=4, tooth=4, spine=5, ribcage=3, pelvis=5, tail=4, forelimb=4, hindlimb=3, egg=1),
    java=["size(7.0, 2.6, 2.2, 0.62, 0.5)", "body(4000, 5.0, 13)", "armor(5)", "egg(EggSize.LARGE, 13000, 0xC8A878, 0xA8482C)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 34, 26, Defense.STAND)", "strike(10, 26)", "famousFor(SourceType.BONE)", "sweeps()", "dews()"],
    pt=("Wuerhossauro", "Cretáceo Inf. · Herbívoro", "Junta orvalho nas placas. Enche garrafas, rega a horta e apaga o fogo com uma sacudida.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Wuerhosaurus", "Early Cretaceous · Herbivore", "Gathers dew on its plates. Fills bottles, waters fields and puts out fires with a shake.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.35, .56, .69, .14, .010, .8, 3.0, 15, WALK), run=(.66, .70, .48, .18, .018, 1.4, 2.6, 20, TROT), t=1.4, w=8, fight="spikes")
# z, y, up, down, half width
ST = dict(t5=(-73, 28.6, .9, .9, .8), t4=(-58, 28.8, 1.9, 2.0, 1.7), t3=(-42, 30.2, 3.6, 3.8, 3.0), t2=(-27, 31.8, 6.8, 6.0, 4.9), t1=(-11.5, 32.8, 9.8, 9.2, 8.6),
          h1=(-.5, 31.8, 10.4, 12.4, 12.2), b1=(10, 29.8, 11.0, 14.6, 13.2), b2=(21, 27.4, 10.6, 13.8, 11.6), b3=(30, 25.4, 8.8, 10.8, 8.8), b4=(35.5, 24.2, 7.0, 7.8, 6.3))
NK = dict(n0=(33.5, 24.4, 7.2, 8.2, 6.4), n1=(42, 23.4, 3.7, 4.0, 3.8), n2=(49, 23.8, 2.7, 3.0, 2.8), n3=(56, 25.4, 2.2, 2.7, 2.3))
PIV = dict(body=(0, 34.0), tail_1=(-11.5, 33.4), tail_2=(-27, 32.0), tail_3=(-42, 30.4), tail_4=(-58, 28.8), neck_1=(34.5, 24.6), neck_2=(42.2, 23.5), neck_3=(49, 23.9), head=(55.6, 25.8))
WT = .60
# one row = one plate, left and right in turn: bone, z, height, length along the back; the last two rows are the pairs of spikes: bone, z, length, thickness, lean backwards, splay
ROW = [("neck_3", 53.0, 2.2, 3), ("neck_3", 50.0, 2.6, 4), ("neck_2", 46.4, 3.2, 5), ("neck_2", 42.6, 3.8, 6), ("neck_1", 38.0, 4.1, 8), ("body", 32.2, 5.0, 9), ("body", 25.8, 5.9, 11), ("body", 18.6, 6.5, 13), ("body", 10.8, 6.8, 14),
       ("body", 2.6, 6.8, 14), ("body", -5.4, 6.5, 13), ("tail_1", -13.4, 5.8, 12), ("tail_1", -20.8, 5.0, 11), ("tail_2", -28.4, 4.3, 10), ("tail_2", -35.4, 3.6, 9), ("tail_3", -43.0, 3.2, 7), ("tail_3", -50.4, 2.4, 5), ("tail_4", -61.0, 14, 2, 50, 58), ("tail_4", -66.0, 13, 2, 64, 62)]
SPK = 17


def ridge(z):
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"], NK["n3"]]); return interp([(s[0], s[1] + s[2]) for s in q], z)


def armour(bone):
    """plate: a long low slab with a stepped top, both upper corners cut by a slanting block; spike: three blocks that taper"""
    out = []; pz, py = PIV[bone]
    for n, (b, z, h, w, *sp) in enumerate(ROW):
        if b != bone: continue
        hw = interp([(s[0], s[4]) for s in sorted([*ST.values(), NK["n1"], NK["n2"], NK["n3"]])], z); tag = dict(row=n)
        if n < SPK:
            k = 1 if n % 2 else -1; slope = math.degrees(math.atan2(ridge(z + 3) - ridge(z - 3), 6)); X, d, f = turned(-slope * .9, 0); s = math.radians(8 * k); X, d = X * math.cos(s) - d * math.sin(s), d * math.cos(s) + X * math.sin(s)
            p = np.array([k * max(.9, min(2.6, hw * .24)), ridge(z) - py - .9, z - pz]); R = lambda a=0: euler(np.column_stack([X, d * math.cos(a) + f * math.sin(a), f * math.cos(a) - d * math.sin(a)])); T = 2 if w > 8 else 1; H = h + .9
            out.append(box(f"plate{n}", (T, round(H * .78), w), p + d * H * .39, R(), "plate", 0, **tag))
            out.append(box(f"ptop{n}", (T, max(2, round(H * .5)), max(1, round(w * .56))), p + d * (H - max(2, round(H * .5)) / 2) - f * w * .04, R(), "plate", .05, **tag))
            if w > 6:
                q = max(2, round(w * .26))
                for m_, sg in (("pcf", 1), ("pcb", -1)): out.append(box(f"{m_}{n}", (T, max(2, round(H * .42)), q + 1), p + d * H * .70 + f * sg * w * .335, R(-sg * math.radians(27)), "plate", -.05, **tag))
            if h > 5: out.append(box(f"pm_rim{n}", (T, 1, max(2, round(w * .34))), p + d * (H + .25) - f * w * .06, R(), "plate", .02, **tag))
            continue
        lean, splay = sp; X, d, f = turned(lean, splay); R = euler(np.column_stack([X, d, f])); q = np.array([max(.9, min(3.4, hw * .32)), ridge(z) - py - 1.0, z - pz]); L = [4, 5, h - 9]
        for i, (l, (tx, tz)) in enumerate(zip(L, [(2, 3), (2, 2), (1, 1)])):
            out += pair(f"spike{n}_{i}", (tx, round(l) + 1, tz), q + d * (l / 2 - .3), R, "spike", .03 * (2 - i), at=sum(L[:i]) / h, ln=(l + 1) / h, **tag); q = q + d * l
    return out


def build(hip=HIP):
    m = D.Model(SP, 2.2, shadow=1.1); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .92, wb=.70 if side else .82), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    tk = dict(diag=1, tuck=True)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), **tk), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), **tk), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), **tk), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), **tk),
        *seg("body", "fore", "b3", "b4", "torso", True, o=(1, 0), **tk), *armour("body")])
    for a, b, n, q in (("n0", "n1", 1, (1, 1)), ("n1", "n2", 2, (1.2, .6)), ("n2", "n3", 3, (1.2, 0))):
        bone(f"neck_{n}", "body" if n == 1 else f"neck_{n - 1}", seg(f"neck_{n}", f"neck{n}", a, b, "neck", o=q, tuck=True) + armour(f"neck_{n}"))
    A, B = PIV["neck_3"], PIV["head"]; GH.add(m, "neck_3", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(tk if n == 1 else {})) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.9, FY[0], 31.5), (22, 0, 0), [box(f"{p}_sh", (5, 13, 9), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (5, 6, 7), (0, -8.6, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.6, 0), (-38, 0, 0), [box(f"{p}_fore", (5, 7, 6), (0, -2.2, .1), (0, 0, 0), "leg", -.02), box(f"{p}_wri", (4, 6, 5), (0, -7.0, .1), (0, 0, 0), "leg", .06)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.6, .2), (16, 0, 0), [box(f"{p}_palm", (5, 4, 6), (0, -1.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.8, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.1), (0, 3.4), (1.7, 3.1)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 8.9, hip - 1.8, -.3), (-12, 0, 0), [box(f"{p}_th", (7, 18, 13), (k * .5, -4.0, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (6, 9, 8), (k * .2, -13.6, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -18.6, 0), (26, 0, 0), [box(f"{p}_calf", (5, 7, 7), (k * .1, -1.8, -.4), (0, 0, 0), "leg", .04), box(f"{p}_shank", (5, 7, 5), (0, -7.8, -.4), (0, 0, 0), "leg", .12)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.2, 0), (-14, 0, 0), [box(f"{p}_sole", (5, 4, 7), (0, -2, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.9), (0, 4.3), (1.7, 3.9)))]])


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
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    up = lambda x: max(0.0, x)

    class Wuerho(H.Maker):
        def stand(self, y=0.0, pitch=0.0, **feet):
            """short neck: to feed and drink it has to sink on its fore legs"""
            if (y, pitch) == (-.05, 2): y, pitch, feet = -.08, 10, dict(fl=(.12, 0, 0), fr=(-.05, 0, 0))
            return super().stand(y, pitch, **feet)

        def attack(self):
            """the tail, both ways: for whoever stands behind it"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.0; brace = lambda c=-.05: f(c, 3, fl=(.08, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); back = n(-6, 0, 54, 22)
            k = [(0, f()), (.14, add(brace(), body(0, 6), n(-4, 0, 38, 14), tl(3, -56))), (.23, add(brace(-.07), body(0, 9), back, tl(4, -92))), (.35, add(brace(-.06), body(0, -3), back, tl(6, 12))), (.44, add(brace(-.05), body(0, -9), back, tl(6, 92))),
                 (.58, add(brace(-.04), body(0, -6), n(-4, 0, 38, 12), tl(5, 68))), (.80, add(f(-.02, 1), n(0, 0, 8, 4), tl(3, -12))), (1, f())]
            self.put("attack", T, keyed(k), 40, False); self.hit = .35 * T

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail
            self.put("display", 2.4, lambda t: add(f(-.04 + .008 * S(2 * t), 2, fl=(.06, 0, 0), fr=(-.02, 0, 0), bl=(-.05, 0, 0), br=(.04, 0, 0)), body(0, 4 * S(t)), n(-8, 2, 60 + 5 * S(t + .2), 24), jaw(8 * up(S(3 * t))), tl(6, 50, t)), 48)
            # gather: stands into the wind on its fore knees' height, rump up, neck low, breathes slowly; now and then it licks a drop from its beak (loop)
            wide = lambda t: f(-.055 + .006 * S(2 * t), 9, fl=(.10, 0, 0), fr=(-.02, 0, 0), bl=(-.05, 0, 0), br=(.03, 0, 0))
            self.put("gather", 4.0, lambda t: add(wide(t), body(0, 0, 1.4 * S(t)), n(14 + 3 * S(2 * t), -8 + 3 * S(2 * t + .1), 10 * S(t), 5 * S(t)), jaw(9 * up(S(4 * t)) * (1 if t > .5 else 0)), tl(-6 + 2 * S(2 * t), 8, t)), 60)
            # drench: gathers itself, then shakes like a wet dog: the wave starts at the head and runs to the tail; the water flies from tick 14 to 34 of 48
            def shake(t):
                T = 2.4 * t; w = ease(T / .4) * (1 - ease((T - 1.8) / .5)); e = lambda lag: ease((T - .45 - lag) / .2) * (1 - ease((T - 1.55 - lag) / .35)); q = lambda lag: math.sin(2 * math.pi * 4.2 * (T - lag)) * e(lag)
                p = add(f(-.05 * w, 2 * w, fl=(.06 * w, 0, 0), fr=(.03 * w, 0, 0), bl=(-.05 * w, 0, 0), br=(.02 * w, 0, 0)), body(0, 2 * q(.08), 10 * q(.10)), jaw(7 * e(0)))
                neck = {b: [-3 * w, 5 * q(.04 - .02 * i), 6 * q(.06 - .02 * i)] for i, b in enumerate(self.necks)}
                return add(p, neck, {"head": [4 * w, 8 * q(-.02), 20 * q(-.02)]}, {b: [2.2 * w, 13 * q(.16 + .05 * i), 5 * q(.14 + .05 * i)] for i, b in enumerate(self.tails)})
            self.put("drench", 2.4, shake, 96, False)
    return Wuerho(sp)


class Coat(Skin):
    """forest: a green tree python (leaf green, broken white and blue line along the back, yellow below; the female still half in the yellow of the young); desert: a toad-headed agama of the same basin (sand, fine dark net, paired brown bars,
    pink and blue spot behind the arm, black end of the tail); tundra: the long-tailed duck in winter (white, chocolate breast, cheek and saddle, black tail)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # dark to light: 0 darkest ... 6 lightest
    RAMP = {("forest", 1): [(26, 58, 32), (36, 80, 40), (48, 102, 48), (66, 124, 56), (92, 144, 66), (150, 172, 82), (206, 200, 112)],
            ("forest", 0): [(72, 78, 34), (96, 102, 42), (120, 124, 50), (144, 144, 60), (168, 162, 74), (194, 184, 100), (216, 206, 136)],
            ("desert", 1): [(120, 86, 56), (148, 110, 74), (174, 134, 94), (194, 156, 114), (210, 176, 134), (226, 200, 162), (240, 224, 196)],
            ("desert", 0): [(118, 98, 76), (142, 120, 96), (162, 140, 114), (180, 158, 132), (196, 176, 150), (212, 196, 172), (228, 216, 196)],
            ("arctic", 1): [(142, 146, 152), (170, 174, 180), (194, 198, 203), (212, 215, 219), (226, 228, 231), (238, 239, 241), (248, 248, 249)],
            ("arctic", 0): [(116, 112, 108), (142, 138, 133), (164, 160, 155), (183, 180, 175), (200, 197, 192), (216, 214, 210), (230, 228, 225)]}
    HEADC = {("forest", 1): ((0, 0, 0), (222, 206, 108)), ("forest", 0): ((0, 0, 0), (206, 186, 104)), ("desert", 1): ((0, 0, 0), (206, 142, 66)), ("desert", 0): ((0, 0, 0), (184, 138, 78)),
             ("arctic", 1): ((0, 0, 0), (214, 128, 58)), ("arctic", 0): ((0, 0, 0), (178, 128, 76))}
    # dark marks, second colour, plate foot, plate edge, spike root, spike point, line round the eye
    X_ = {("forest", 1): ((24, 46, 34), (232, 236, 214), (30, 74, 62), (112, 196, 188), (44, 52, 40), (222, 212, 170), (40, 74, 42)), ("forest", 0): ((84, 78, 38), (232, 228, 196), (92, 98, 52), (178, 184, 120), (74, 68, 46), (214, 202, 162), (100, 98, 48)),
          ("desert", 1): ((86, 54, 38), (246, 232, 208), (124, 50, 34), (226, 142, 88), (70, 50, 38), (232, 214, 180), (128, 90, 60)), ("desert", 0): ((104, 82, 64), (234, 224, 206), (134, 90, 66), (206, 164, 126), (88, 70, 56), (216, 200, 172), (128, 104, 80)),
          ("arctic", 1): ((52, 36, 32), (250, 250, 250), (46, 36, 38), (222, 128, 138), (46, 40, 40), (226, 220, 212), (120, 112, 112)), ("arctic", 0): ((96, 78, 68), (238, 236, 232), (96, 82, 78), (190, 158, 152), (82, 74, 70), (212, 204, 194), (128, 118, 112))}
    HORN = (72, 62, 52)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.ring = mix(self.X[6], self.ramp[2], .55)

    def face(self, x, y, z, v, T):
        """the head: x, y, z in half pixels"""
        D_, L = self.X[0], self.X[1]; st = .9 if self.male else .6
        if self.v == "forest":
            if v > .5 and rnd(int(z) // 2, int(y + 40) // 2, 5) > .86: return mix(T(3), L, .8 * st)        # white flecks
            return T(interp([(0, 6), (.28, 5.2), (.5, 3.4), (1, 2.4)], v))
        if self.v == "desert":
            if .3 < v < .8 and z < 12 and abs(z - 3 - 5 * v) < .9: return mix(T(3), D_, .75 * st)          # bar through the eye
            if v > .72 and int(z + 40) % 5 < 2: return mix(T(3), D_, .55 * st)
            return T(interp([(0, 6), (.3, 5), (.6, 3.8), (1, 3)], v))
        if .02 < v < .62 and -3 < z < 4.5: return mix(T(3), D_, .85 * st)                                  # the dark cheek
        if z > 15.5: return mix(D_, (226, 128, 138), .55 if self.male else .2)                              # pink band behind the beak
        return T(interp([(0, 5), (1, 5.6)], v))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return GH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; sf = face in ("east", "west"); m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp); D_, L, foot, edge, root, point, _ = self.X; st = .92 if m else .62
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); n = vnoise(x, y, z, 5, 1) - .5
            if self.v == "forest":
                base = T(interp([(0, 6), (.14, 5.8), (.28, 4.4), (.5, 3.2), (.8, 2.4), (1, 1.6)], v))
                k = math.floor((z + 100) / 6); u = (z + 100) % 6
                if .74 < v < .95 and u < 3.2 + 2 * n and rnd(k, side, 2) > .22: return mix(base, L if u > 1 else edge, .85 * st)      # broken white line, blue at its end
                if .34 < v < .72 and rnd(int((z + 90) / 2), int(y / 2), 7) > .93: return mix(base, L, .65 * st)
                return mix(base, D_, .4) if v > .96 else base
            if self.v == "desert":
                base = T(interp([(0, 6), (.2, 5.8), (.34, 4.6), (.6, 3.8), (1, 3.0)], v), .7)
                if r == "tail" and z < -62: return mix(base, D_, .95 * st)
                e = math.hypot(z - 25, (y - 24) * 1.2)                                                       # blue spot with a pink rim behind the arm
                if r == "torso" and e < 3.4: return mix(base, (92, 142, 176) if e < 1.7 else (206, 116, 118), .75 * st)
                if v > .52 - .05 * n and (z + 100 + 3 * n) % 11 < 3.2 and abs((v - .74)) < .19: return mix(base, D_, .62 * st)    # paired bars
                if v > .3 and rnd(int((z + 90) // 2 + int(y) // 2), int(y - z + 200) // 3, 4) > .80: return mix(base, D_, .26 * st)
                if v > .4 and rnd(int((z + 90) / 1.5), int(y / 1.5), 8) > .92: return mix(base, L, .6)
                return base
            base = T(interp([(0, 4.4), (.2, 5.2), (.6, 5.4), (1, 4.6)], v), .5)
            if z > 21 + 5 * n and (r != "neck" or s < NK["n1"][0] - 2): return mix(base, D_, .88 * st)                                    # chocolate breast
            if v > .74 + .10 * n - .10 * max(0, 1 - abs(z + 2) / 16) and z > -26: return mix(base, D_, .84 * st)           # saddle
            if r == "tail" and z < -34 - 8 * n: return mix(base, D_, .9 * st)
            return base
        if r == "leg":
            v = max(.36, min(.9, y / 38)); n = vnoise(x, y, z, 4, 5) - .5; out = nr[0] * side > -.5
            if self.v == "forest": return mix(T(3.0 if out else 4.6), L, .6 * st) if out and rnd(int(y / 2), int(z / 2), 9) > .92 else T(interp([(.36, 2.6), (.6, 3.0), (.9, 2.6)], v) if out else 4.6, .5)
            if self.v == "desert": return mix(T(4), D_, .5 * st) if out and (y + 2 * n) % 7 < 1.8 and y > 6 else T(4.2 if out else 5.2)
            return mix(T(4.6), D_, .5 * st * max(0, min(1, (14 + 5 * n - y) / 6)))
        if r == "foot": return {"forest": T(2.2), "desert": T(3.4), "arctic": mix(D_, T(2), .35)}[self.v]
        if r == "hoof": return mul((92, 80, 66), 1.1 if face == "top" else .85 if j == rh - 1 else 1)
        if r == "plate":
            h = self.high(c, q); col = mix(foot, edge, max(0, min(1, (h - .30) / .55)) * (1 if m else .85)); g = (i + j // 3) % 3 == 0
            if h > .86: col = mix(col, L, .45)                                                              # pale wet rim
            if self.v == "desert" and .42 < h < .58: col = mix(col, D_, .4 * st)
            if self.v == "forest" and sf and .3 < h < .8 and rnd(i // 2, j // 2, c.row) > .82: col = mix(col, L, .5 * st)
            return mul(col, .90 if g else 1.03) if sf else mul(col, .94)
        if r == "spike":
            f = c.at + ny * c.ln; col = mix(root, point, max(0, min(1, (f - .25) / .55))); return mul(col, (1.08 if nr[1] > .5 else .84 if nr[1] < -.5 else .98) * (.95 if j % 3 == 1 else 1))
        return T(2.4)

    def high(self, c, q):
        """how far up its plate this spot lies, 0 at the foot, about 1 at the top"""
        b, z, h, w = ROW[c.row][:4]; pz, py = PIV[b]; zz = -q[2] + pz; return (-q[1] + py - ridge(zz)) / h
