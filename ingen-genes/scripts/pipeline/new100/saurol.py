"""InGen Genes, new dinosaur no. 67 - Saurolophus (S. osborni and S. angustirostris). Few sharp blocks. Head after the skull drawn by Bell 2011 (saurol_head.py).
Measured on the skeleton AMNH 5220 and the table of bone lengths of Brown (1913, The skeleton of Saurolophus, Bulletin AMNH 32: 387-393, pl. 63), used only to take measurements: 32 ft = 9.75 m along the spine, skull 1.10 m,
thigh 1.17, shin 1.00, middle foot bone 0.37, shoulder blade 0.97, forearm 0.60 m. 20 px = 1 m.
Identity: a solid spike of bone that carries on the straight line of the snout and points back and up past the head. Small details: upright bands on the tail and a row of flat ridged scales on top of it, both known from its fossil skin (Bell 2012).
Against the Parasaurolophus: short straight spike, not a long bent tube. Against the Edmontosaurus: spike instead of a soft comb, narrow bill. Against the Tsintaosaurus: the spike points back, not up.
Fact: 9.8 m; about 3 t for S. osborni (S. angustirostris grew larger); 70 to 66 million years ago, Alberta and Mongolia, the only duckbill known from both; herds (bonebed of the Dragon's Tomb); skin with bands on the tail.
Guess: a sac of skin over the nose that it could blow up (Hopson 1975), the contest with it, colours."""
from kit67 import *
from skin import *
from giga import cell
import saurol_head as TH
SP, HIP, SCALE, QUAD, LIKE = "saurolophus", 51.0, .80, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .85; DEADNECK = -20; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [35.0]; LENS, LIFT = 42, 1.10
SHOW = ("walk", "balloon", "attack"); LABEL = dict(walk="anda", balloon="enche o balão do nariz", attack="pisa com as mãos", display="mostra a crista", eat="come no chão", call="chama")
INFO = dict(clade="ORNITHISCHIAN", regions=["desert"], drops=[("minecraft:bone", 2, 7), ("minecraft:leather", 3, 7)], guide="desert",
    parts=dict(skull=5, jaw=4, tooth=6, spine=5, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=2),
    java=["size(9.8, 3.4, 1.9, 0.88, 0.6)", "body(3000, 9.2, 8)", "egg(EggSize.LARGE, 11500, 0xB9A98A, 0x5C4A36)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 58, 50, Defense.FLEE)", "strike(7, 28)", "famousFor(SourceType.BONE)", "balloons(9.8)", "noses(9.6)"],
    pt=("Saurolofo", "Cretáceo Sup. · Herbívoro", "Machos disputam enchendo o balão do nariz. Vença um com o chifre de cabra e a manada segue você.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Saurolophus", "Late Cretaceous · Herbivore", "Males compete by blowing up the nose. Outblow one with a goat horn and the herd follows you.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.26, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.56, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.25, w=5, fight="hooves")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-92, 41.6, 1.3, 1.3, .9), t4=(-70, 47.4, 3.2, 3.9, 1.8), t3=(-46, 52.6, 6.3, 7.3, 3.3), t2=(-25, 53.4, 9.6, 13.8, 5.2), t1=(-9, 52.0, 12.2, 18.8, 7.2),
          h1=(7, 49.4, 14.2, 19.4, 8.6), b1=(23, 47.0, 14.8, 20.0, 8.9), b2=(34.5, 45.2, 13.0, 16.4, 7.5))
NK = dict(n0=(32.5, 44.6, 13.4, 15.2, 7.1), n1=(44.5, 41.8, 10.8, 10.2, 5.4), n2=(53, 41.6, 8.0, 7.8, 4.3), n3=(60, 47.0, 6.0, 5.8, 3.6), n4=(64.6, 53.4, 4.6, 4.8, 3.1))
PIV = dict(body=(0, 51.0), tail_1=(-9, 53.4), tail_2=(-25, 54.2), tail_3=(-46, 53.0), tail_4=(-70, 47.4), neck_1=(38.5, 45.6), neck_2=(51.8, 41.2), head=(64.8, 55.0))
PITCH = 8


def build(hip=HIP):
    m = D.Model(SP, 3.3, shadow=1.5); m.bone_scale = {"sac": TH.SACREST}; S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, tuck=True, **{**dict(wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def frill(bone, key, a, b, h, up=0):
        """thin fold of skin along the spine"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; za, ya, zb, yb = A[0], A[1] + A[2], B[0], B[1] + B[2]; an = -math.degrees(math.atan2(yb - ya, zb - za))
        return [box(key, (1, h + 3, math.hypot(zb - za, yb - ya) + 1), (0, (ya + yb) / 2 - py + h / 2 - 1.5 + up, (za + zb) / 2 - pz), (an, 0, 0), "frill")]

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0), diag=3),
        *frill("body", "frill1", "t1", "h1", 1), *frill("body", "frill2", "h1", "b1", 1), *frill("body", "frill3", "b1", "b2", 1)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(0, 1), diag=1) + seg("neck_1", "neck1b", "n1", "n2", "neck", o=(.6, 1), diag=1) + frill("neck_1", "frill4", "n0", "n1", 1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n2", "n3", "neck", o=(1.6, 1), ob=1.5, diag=1) + seg("neck_2", "neck3", "n3", "n4", "neck", o=(1, .4), wt=.84, diag=1))
    A, B = PIV["neck_2"], PIV["head"]; TH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), diag=3), *frill("tail_1", "frill6", "t2", "t1", 1)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", True, o=(0, 3)), *frill("tail_2", "frill7", "t3", "t2", 1)])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), box("tailtip", (1, 2, 8), (0, 40.6 - 47.4, -95.4 + 70), (-14, 0, 0), "tail")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.6, FY[0], 40.5), (22, 0, 0), [box(f"{p}_sh", (4, 17, 9), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 6), (0, -10.8, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.4, 0), (-34, 0, 0), [box(f"{p}_fore", (3, 15, 5), (0, -6.2, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -13.2, .1), (12, 0, 0), [box(f"{p}_mitt", (3, 7, 4), (0, -3.0, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (3, 2, 2), (0, -5.5, 1.8), (0, 0, 0), "hoof", .04), box(f"{p}_pinky", (1, 4, 1), (k * 1.8, -2.0, -1.2), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.6, hip - 1, -1), (-24, 0, 0), [box(f"{p}_th", (6, 24, 16), (k * .6, -5.2, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (6, 11, 11), (k * .1, -17.4, .4), (0, 0, 0), "leg", -.05)])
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
    from gen_theropods61 import S, add, body, keyed

    class Saurol(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; R = TH.SACREST
            sac = lambda k: {"sac@scl": [r + (1 - r) * k for r in R]}                                                                      # noqa: E731
            ramp = lambda t, a, b: 0 if t <= a else 1 if t >= b else ((t - a) / (b - a)) ** 2 * (3 - 2 * (t - a) / (b - a))                # noqa: E731
            # one turn of the contest (DinoBalloonGoal): deep breath with the neck back, the sac fills in three puffs, the nose turned to the rival and swung from side to side, then the air goes out at once
            k = keyed([(0, add(f(-.01, 0), n(-3, 2))), (.13, add(f(-.05, 5), n(18, 8), tl(-6))), (.24, add(f(-.01, -5), n(-28, 4), jaw(10), tl(8))), (.42, add(f(-.01, -5), n(-22, 26), tl(9))),
                       (.76, add(f(-.01, -5), n(-22, 26), tl(9))), (.83, add(f(-.04, 3), n(10, 0), jaw(18), tl(-4))), (.90, add(f(-.02, 0), n(-6, 2), jaw(6))), (1, add(f(-.01, 0), n(-3, 2)))])
            puff = lambda t: (.52 * ramp(t, .22, .29) + .44 * ramp(t, .31, .37) + .40 * ramp(t, .39, .44)) * (1 - ramp(t, .77, .84)) + (.05 * S(8 * t) if .44 < t < .77 else 0)        # noqa: E731
            show = lambda t: ramp(t, .42, .47) * (1 - ramp(t, .70, .77))                                                                   # noqa: E731
            q = lambda t: S((t - .42) / .175)                                                                                              # noqa: E731
            self.put("balloon", 2.8, lambda t: add(k(t), n(0, 0, 14 * q(t) * show(t), 20 * q(t) * show(t), 12 * q(t) * show(t)), sac(puff(t))), 56)
            # half full while it shows the spike or calls
            for name, g in (("display", lambda t: .62 + .16 * S(2 * t)), ("call", lambda t: .66 * ramp(t, .16, .40) * (1 - ramp(t, .76, .94)))):
                T = self.A[name]["animation_length"]; self.A[name]["bones"]["sac"] = {"scale": {f"{T * i / 24:.3f}": [round(v, 3) for v in sac(g(i / 24))["sac@scl"]] for i in range(25)}}
    return Saurol(sp)


def post(mk):
    for n, a in mk.A.items():                                                       # the sac hangs empty in every other clip
        T = f"{a['animation_length']:g}"; a["bones"].setdefault("sac", {"scale": {"0": list(TH.SACREST), T: list(TH.SACREST)}})


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """three animals that blow themselves up to impress. forest: a frigatebird (black with a green and purple gloss, scarlet balloon); desert: a sage grouse (mottled grey brown, white ruff on the breast, black belly, olive yellow
    sacs); tundra: a hooded seal (silver with black blotches, black face, red balloon out of the nose). The females are the plain ones of each kind. All of them wear the upright bands of the fossil skin on the tail."""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(20, 22, 26), (32, 36, 40), (44, 50, 54), (56, 63, 66), (70, 77, 78), (92, 96, 94), (116, 116, 110)],
            ("forest", 0): [(44, 38, 35), (62, 54, 49), (80, 71, 64), (97, 87, 78), (116, 106, 95), (186, 178, 164), (224, 218, 206)],
            ("desert", 1): [(54, 45, 38), (82, 70, 58), (110, 95, 78), (134, 117, 97), (156, 139, 117), (184, 168, 146), (208, 195, 174)],
            ("desert", 0): [(72, 61, 50), (100, 86, 70), (126, 110, 90), (147, 131, 108), (166, 150, 127), (190, 176, 153), (210, 198, 178)],
            ("arctic", 1): [(74, 77, 82), (108, 113, 119), (138, 144, 150), (160, 166, 172), (178, 184, 189), (200, 205, 208), (220, 223, 225)],
            ("arctic", 0): [(92, 92, 92), (124, 124, 123), (151, 151, 149), (170, 170, 167), (186, 186, 182), (207, 206, 202), (224, 223, 219)]}
    # crest, eye
    HEADC = {("forest", 1): ((150, 50, 42), (150, 60, 40)), ("forest", 0): ((132, 92, 80), (110, 78, 58)), ("desert", 1): ((206, 164, 58), (170, 116, 50)), ("desert", 0): ((160, 134, 84), (142, 104, 62)),
             ("arctic", 1): ((58, 58, 64), (120, 66, 48)), ("arctic", 0): ((108, 106, 106), (104, 76, 60))}
    # tip and rings of the crest, its foot
    X_ = {("forest", 1): ((34, 34, 38), (62, 68, 68)), ("forest", 0): ((60, 52, 48), (96, 86, 78)), ("desert", 1): ((58, 46, 38), (128, 108, 84)), ("desert", 0): ((98, 82, 66), (146, 128, 104)),
          ("arctic", 1): ((168, 52, 46), (92, 94, 100)), ("arctic", 0): ((134, 96, 90), (138, 138, 137))}
    # foot, dome and veins of the sac
    SAC = {("forest", 1): ((124, 24, 26), (184, 40, 36), (112, 18, 24)), ("forest", 0): ((128, 84, 76), (164, 104, 92), (112, 66, 62)), ("desert", 1): ((132, 108, 46), (184, 156, 68), (122, 92, 38)),
           ("desert", 0): ((150, 126, 84), (182, 158, 104), (134, 106, 66)), ("arctic", 1): ((118, 34, 34), (178, 58, 52), (98, 24, 28)), ("arctic", 0): ((122, 92, 90), (158, 114, 110), (104, 72, 72))}
    HORN = (66, 60, 54)

    def __init__(self, *a):
        super().__init__(*a); k = (self.v, int(self.male)); self.X, self.sac = self.X_[k], self.SAC[k]

    def face(self, col, part, x, y, z, v):
        """the pattern of the coat on the head"""
        m = self.male; n = vnoise(x, y, z, 3, 2) - .5; ring = (y - 4.6) ** 2 + (z - 9.4) ** 2
        if self.v == "forest":
            if m: return mix(col, (150, 62, 50), .55) if 8 < ring < 17 and x > 4 else mix(col, (46, 74, 66), .40) if v > .70 + .05 * n else col          # bare red ring of the eye, green gloss
            return mix(col, (178, 150, 142), .55) if 8 < ring < 16 and x > 4 else mix(col, self.ramp[1], .45) if v > .5 + .06 * n else col
        if self.v == "desert":
            if m and 8 < ring < 18 and x > 4 and y > 5: return mix(col, (214, 172, 58), .85)                         # yellow comb over the eye
            if v < .36 + .05 * n and z < 24: return mix(col, (56, 46, 40) if m else self.ramp[5], .8)                # black throat
            if .36 < v < .46 + .04 * n and z < 24: return mix(col, (232, 224, 208), .85 if m else .4)                 # with a white edge
            return mix(col, self.ramp[1], .45) if v > .6 and vnoise(x, y, z, 1.8, 4) > .60 else col
        dark = (40, 41, 46) if m else (112, 111, 112)
        return mix(col, dark, .92) if z > 1.5 + 3 * n else col                                                    # black face up to behind the eye

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; r = self.ramp; lum = .72 + .5 * sum(col) / (3 * 150)
        P = lambda c_, k: mix(col, mul(c_, max(.8, min(1.12, lum))), k)                                           # noqa: E731
        if s is None and z < -12:                                                                                 # the bands of the fossil: broad ones of large scales, narrow ones of small scales between them
            t = (-12 - z + 1.4 * n) % 8.4
            if t < 2.9 and v > .10: col = mix(col, {"forest": (24, 26, 30) if m else r[0], "desert": r[0], "arctic": (58, 60, 66) if m else r[0]}[self.v], .72 if m else .5); return col
            if (t - 5.6) ** 2 / 1.6 + ((v * 9) % 3 - 1.5) ** 2 < .8: col = mix(col, r[5], .45)                      # round shield scales in a grid
        if self.v == "forest":
            if not m: return mix(col, r[6], .8) if v < .36 + .08 * n and (s is not None or z > 12) else col           # white breast of the female
            if v > .74 + .07 * n: return P((42, 88, 72), .62)                                                      # green gloss of the back
            if .56 + .06 * n < v: return P((84, 54, 92), .50)                                                      # purple below it
            if s is None and .4 < v < .56 and (z * .9 + v * 11) % 3.4 < .8: return mix(col, (124, 96, 70), .35)      # bronze edges
            return col
        if self.v == "desert":
            k = 1 if m else .55
            if s is not None or z > 27 + 7 * (v - .4) + 8 * n + 2 * ((v * 14) % 1):
                if v < .62 + .06 * n and (s is None or s < 17): return mix(P((236, 230, 216), .90 * k), r[4], .35 if (y + z * .4) % 2.8 < .8 else 0)          # white ruff, feather behind feather
                if s is not None and v < .5: return P((58, 48, 42), .8 * k)
            elif v < .24 + .05 * n: return P((52, 44, 40), .85 * k)                                                # black belly
            q = vnoise(x, y, z, 2.4, 6)
            if v > .30 and q > .62: return mix(col, r[0], .55)
            if v > .30 and q < .33: return mix(col, r[6], .50)
            return mix(col, r[6], .30) if (z + 5 * v) % 5.6 < .9 and v > .3 else col
        dark = (46, 47, 52) if m else (120, 119, 119)
        if s is not None and s > 25 + 5 * n: return mix(col, dark, .9)
        q = vnoise(x, y, z, 5.2, 3); q2 = vnoise(x, y, z, 2.6, 8)
        return mix(col, dark, .85) if v > .22 and (q > .62 or q2 > .74 and q > .44) else col                       # black blotches, large and small

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "crest", "sac", "l_lid", "r_lid"): return TH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; m = self.male
        T = lambda t, amp=.45: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r == "frill": return self.overlay(mul(self.ramp[1], .74 if math.floor(z) % 4 == 0 else 1.05), None if bone[:4] != "neck" else 9, z, .99, x, y, c, face, i, j)      # flat ridged scales in a row
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None
            return self.overlay(T(interp(self.TONE, v - self.LOW[self.v])), s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (25 if bone[0] == "b" else 22); v = max(.40, min(.85, y / 62))
            if not out: return T(4.2, .3)
            col = T(interp(self.TONE, v) if hi else 2.4 + .7 * y / 18, .35)
            return self.overlay(col, None, max(-11, z) if bone[0] == "b" else 14, max(.42, min(v, .74)), x, y, c, face, i, j) if hi else mix(col, self.ramp[0], .25)
        if r == "foot": return mix(T(2.2, .3), self.ramp[0], .3)
        if r == "hoof": return mul((84, 75, 65), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
