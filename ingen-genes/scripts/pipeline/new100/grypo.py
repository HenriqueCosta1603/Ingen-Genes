"""InGen Genes, new dinosaur no. 84 - Gryposaurus (G. notabilis and G. monumentensis). Few sharp blocks. Outline measured on the skeletal of G. monumentensis by S. Hartman (skeletaldrawing.com, 8.5 m), used only to
take measurements. 20 px = 1 m. Head on its own in grypo_head.py.
Identity: "hooked-nosed lizard": a narrow deep head with a Roman nose, a hump of bone on the snout before the eyes, as high as the back of the skull.
Small details: a single row of separate pointed ridged scales along the back, longer than high (known from its skin), small round shield scales on flank and tail, strong deep lower jaw, head held low before high shoulders.
Against the Edmontosaurus: hump on a short deep snout, not a long flat bill. Against the Maiasaura: the hump runs along the snout, no wall across it. Against the Saurolophus: nothing stands out behind the head.
Fact: 8 to 8.5 m, about 3 t; 80 to 75 million years ago; Alberta, Montana and Utah; fed up to 4 m above the ground, on tough plants too; the top of the nose is rough in some, so it bore thick skin or horn.
Idea of others: the nose served to push rivals. Guess: that it pushed its young up with it, colours, higher hump of the male."""
from kit67 import *
from skin import *
import grypo_head as TH
SP, HIP, SCALE, QUAD, LIKE = "gryposaurus", 49.0, .80, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .85; DEADNECK = -20; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [32.0]; LENS, LIFT = 40, 1.5
SHOW = ("walk", "boost", "attack"); LABEL = dict(walk="anda", boost="levanta alguém com o nariz", stoop="abaixa o nariz", attack="pisa com as mãos", eat="come no chão")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 6), ("minecraft:leather", 3, 7)], guide="forest",
    parts=dict(skull=8, jaw=6, tooth=7, spine=4, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=2),
    java=["size(8.4, 3.0, 1.75, 0.85, 0.6)", "body(3000, 9.0, 8)", "egg(EggSize.LARGE, 11500, 0xA8957A, 0x4E5A48)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 55, 48, Defense.FLEE)", "strike(7, 26)", "famousFor(SourceType.BONE)", "boosts()"],
    pt=("Griposaurus", "Cretáceo Sup. · Herbívoro", "Clique nele de mão vazia: ele abaixa o nariz, você sobe e ele põe você em cima de um muro de até 4 blocos.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Gryposaurus", "Late Cretaceous · Herbivore", "Click it with an empty hand: it lowers its nose, you step on and it lifts you onto a wall up to 4 blocks high.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.22, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.54, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.2, w=5, fight="hooves")
# z, top, bottom, half width as measured; the spine lies at two thirds of the height
_M = dict(t5=(-90, 39.3, 37.3, .9), t4=(-68, 45.8, 41.0, 1.7), t3=(-45, 51.2, 41.4, 3.1), t2=(-24, 55.6, 36.4, 4.9), t1=(-8, 57.3, 28.8, 6.9),
          h1=(7, 57.1, 24.4, 8.2), b1=(21, 55.8, 23.6, 8.5), b2=(32, 51.0, 25.6, 7.1), n0=(30, 51.6, 25.8, 6.6), n1=(40, 45.3, 28.8, 4.9), n2=(47.5, 43.8, 31.2, 3.9), n3=(54.5, 45.4, 34.0, 3.2))
_S = {k: (z, b + (t - b) * .66, (t - b) * .34, (t - b) * .66, w) for k, (z, t, b, w) in _M.items()}
ST = {k: v for k, v in _S.items() if k[0] != "n"}; NK = {k: v for k, v in _S.items() if k[0] == "n"}
PIV = dict(body=(0, 49.0), tail_1=(-8, 49.6), tail_2=(-24, 49.6), tail_3=(-45, 48.2), tail_4=(-68, 44.2), neck_1=(36, 42.0), neck_2=(46, 39.4), head=(54.5, 41.5))
PITCH = 20


def build(hip=HIP):
    m = D.Model(SP, 3.1, shadow=1.35); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, tuck=True, **{**dict(wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def points(bone, key, a, b, n, L=4, h=3):
        """single row of ridged scales, longer than high, all apart from each other"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; an = -math.degrees(math.atan2(B[1] + B[2] - A[1] - A[2], B[0] - A[0])); out = []
        for i in range(n):
            t = (i + .5) / n; z, y = A[0] + (B[0] - A[0]) * t, A[1] + A[2] + (B[1] + B[2] - A[1] - A[2]) * t
            out.append(box(f"{key}{i}", (1, h, L), (0, y - py + .1, z - pz), (an + 9, 0, 0), "point"))
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0), diag=3),
        *points("body", "p1", "t1", "h1", 3), *points("body", "p2", "h1", "b1", 3), *points("body", "p3", "b1", "b2", 2)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(0, 1), diag=1) + seg("neck_1", "neck1b", "n1", "n2", "neck", o=(.6, 1), diag=1) + points("neck_1", "p4", "n0", "n1", 2) + points("neck_1", "p5", "n1", "n2", 2, 3, 2))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n2", "n3", "neck", o=(1.2, 1.6), ob=1.5, diag=1) + points("neck_2", "p6", "n2", "n3", 2, 2, 2))
    A, B = PIV["neck_2"], PIV["head"]; TH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), diag=3), *points("tail_1", "p7", "t2", "t1", 3)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", True, o=(0, 3)), *points("tail_2", "p8", "t3", "t2", 4)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)), *points("tail_3", "p9", "t4", "t3", 5, 3, 2)])
    bone("tail_4", "tail_3", seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.3, FY[0], 33.5), (24, 0, 0), [box(f"{p}_sh", (4, 16, 8), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 5), (0, -10.0, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.6, 0), (-38, 0, 0), [box(f"{p}_fore", (3, 14, 4), (0, -5.8, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.4, .1), (14, 0, 0), [box(f"{p}_mitt", (3, 7, 4), (0, -3.0, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (3, 2, 2), (0, -5.5, 1.8), (0, 0, 0), "hoof", .04), box(f"{p}_pinky", (1, 4, 1), (k * 1.8, -2.0, -1.2), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.2, hip - 1, -1), (-24, 0, 0), [box(f"{p}_th", (6, 24, 16), (k * .6, -5.2, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (6, 11, 11), (k * .1, -17.4, .4), (0, 0, 0), "leg", -.05)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -22.4, 0), (50, 0, 0), [box(f"{p}_calf", (5, 13, 9), (k * .1, -4.6, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 12, 6), (0, -14.0, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (5, 9, 6), (0, -3.6, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (7, 3, 7), (0, -8.4, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.5, -16, 4), (-2.5, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -8.6, 3.0])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (2, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -19.4, 0), (-26, 0, 0), c)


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

    class Grypo(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # the nose as a step (DinoBoostGoal). stoop: chest and head down, the hump level; it waits like that
            base = f(-.10, 9, fl=(.10, 0, 0), fr=(-.04, 0, 0)); dn = self.reach(base, 34, gap=.6); low = add(base, dn, tl(-6))
            self.put("stoop", 2.4, lambda t: add(low, n(.4 * S(t), 0, 1.5 * S(t), 2 * S(t)), tl(0, w, t)), 24)
            # boost: braces itself, then rears up on the hind legs with whoever stands on the nose, holds still at the top, and comes down again
            half = add(f(-.05, -14, fl=(.04, .12, 20), fr=(.0, .08, 20)), n(-6, 20), tl(10))
            up = add(f(-.05, -40, fl=(.02, .56, 40), fr=(-.03, .50, 44)), n(-14, 36), tl(34)); hold = lambda y: add(up, n(0, 0, y, 0), tl(0, y * 2))                          # noqa: E731
            k = keyed([(0, low), (.08, add(low, f(-.02, 1), n(1))), (.20, half), (.34, up), (.40, add(up, n(1.5))), (.50, hold(1.5)), (.62, hold(-1.5)), (.68, up), (.80, half), (.92, low), (1, low)])
            self.put("boost", 6.0, k, 60, False)
    return Grypo(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: a moose (almost black with a grizzled hump, pale grey legs, red brown cow); desert: a saiga (sandy, cream belly and cheeks, dark bridge of the nose); badlands snow: a musk ox (dark brown, straw coloured saddle and
    feet, pale brow). The hump of the nose bears thick ridged horn in a discreet warm colour, stronger in the male."""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(26, 22, 20), (40, 34, 30), (54, 46, 40), (68, 58, 50), (84, 73, 63), (112, 101, 90), (140, 130, 118)],
            ("forest", 0): [(48, 34, 26), (70, 50, 38), (92, 67, 51), (112, 84, 64), (131, 101, 79), (160, 132, 108), (186, 162, 138)],
            ("desert", 1): [(92, 66, 42), (124, 92, 60), (152, 116, 78), (174, 137, 95), (193, 158, 115), (218, 194, 156), (234, 218, 188)],
            ("desert", 0): [(104, 82, 58), (136, 110, 80), (164, 137, 102), (184, 158, 122), (201, 178, 143), (221, 204, 173), (235, 223, 198)],
            ("arctic", 1): [(34, 27, 22), (52, 41, 33), (70, 56, 45), (88, 72, 58), (107, 89, 72), (138, 120, 100), (166, 150, 128)],
            ("arctic", 0): [(54, 45, 38), (76, 64, 54), (97, 83, 70), (116, 101, 86), (134, 119, 102), (160, 146, 128), (184, 172, 154)]}
    # horn of the hump, eye
    HEADC = {("forest", 1): ((124, 78, 50), (150, 92, 44)), ("forest", 0): ((128, 92, 66), (122, 82, 48)), ("desert", 1): ((74, 54, 42), (156, 104, 44)), ("desert", 0): ((126, 98, 70), (136, 98, 54)),
             ("arctic", 1): ((204, 184, 146), (140, 92, 50)), ("arctic", 0): ((164, 148, 122), (118, 84, 54))}
    HORN = (66, 58, 50)

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        m = self.male; n = vnoise(x, y, z, 3, 2) - .5; ring = (y - 6.6) ** 2 + (z - 10.6) ** 2; r = self.ramp
        if self.v == "forest":
            if 9 < ring < 17 and x > 4: return mix(col, (138, 92, 62), .40)                                       # discreet ring
            return mix(col, r[6], .55 if m else .4) if z > 24 + 3 * n and v < .55 else col                         # grey muzzle
        if self.v == "desert":
            if 9 < ring < 17 and x > 4: return mix(col, r[6], .45)
            if v < .40 + .06 * n: return mix(col, r[6], .55)                                                       # cream cheeks and throat
            return mix(col, (84, 60, 44), .60 if m else .25) if v > .62 + .06 * n and z > 14 else col              # dark bridge
        if 9 < ring < 17 and x > 4: return mix(col, r[6], .35)
        return mix(col, (196, 180, 150), .60 if m else .3) if v > .80 + .05 * n and z < 15 else mix(col, r[6], .35) if z > 27 + 3 * n else col          # pale brow, pale muzzle

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; r = self.ramp; lum = .72 + .5 * sum(col) / (3 * 150)
        P = lambda c_, k: mix(col, mul(c_, max(.8, min(1.12, lum))), k)                                           # noqa: E731
        if s is None and .16 < v < .74:                                                                            # small round shield scales in rows (known from its skin)
            a, b = (z + 200 + 2.7 * (int(v * 9) % 2)) % 5.4 - 2.7, (v * 9) % 1 - .5
            if a * a + b * b * 9 < .8: col = mix(col, r[min(6, 5 if v > .4 else 4)], .30)
        if self.v == "forest":
            top = z > 8 or s is not None
            if top and v > .70 + .07 * n: return P((132, 118, 102) if m else (150, 122, 96), .55)                  # grizzled hump
            if v < .20 + .05 * n: return mix(col, r[6], .35)
            return mix(col, r[0], .35) if (z * .7 + v * 9) % 7 < 1.2 and v > .3 else col
        if self.v == "desert":
            if v < .30 + .06 * n: return P((238, 226, 200), .70)
            if v < .38 + .06 * n: return mix(col, r[0], .30 if m else .15)                                         # darker edge above the belly
            if s is None and v > .82 + .05 * n: return mix(col, r[1], .45)
            return mix(col, r[5], .30) if vnoise(x, y, z, 3.2, 6) > .66 else col
        d = abs(z - 4) + 26 * (1 - v) + 8 * n
        if s is None and d < 15: return P((190, 170, 132) if m else (180, 164, 134), .72 if m else .5)             # the saddle
        return mix(col, r[0], .45) if (y * .25 + z + 3 * n) % 4.8 < 1.1 and v < .62 else col                        # long dark strands

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "crest", "l_lid", "r_lid"): return TH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r == "point": return mul(mix(self.ramp[1], self.ridge, .35 if m else .2), (1.12 if j == 0 else .92) * (.82 if face in ("east", "west") and i % 2 else 1))      # fluted sides
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            return self.overlay(T(interp(self.TONE, v - self.LOW[self.v])), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (25 if bone[0] == "b" else 21); v = max(.40, min(.85, y / 58))
            if not out: return T(4.2, .3)
            if not hi and self.v != "desert": return T(5.0 - .5 * y / 21, .4)                                      # pale lower legs
            col = T(interp(self.TONE, v) if hi else 3.6 + .5 * y / 18, .35)
            return self.overlay(col, None, max(-11, z) if bone[0] == "b" else 14, max(.42, min(v, .68)), x, y, c, face, i, j) if hi else col
        if r == "foot": return T(4.8 if self.v != "desert" else 3.4, .35)
        if r == "hoof": return mul((78, 69, 60), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
