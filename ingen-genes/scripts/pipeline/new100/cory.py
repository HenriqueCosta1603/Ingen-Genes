"""InGen Genes, new dinosaur no. 7 - Corythosaurus casuarius. Few sharp blocks; outline measured on the skeletal of AMNH 5240 by S. Hartman
(skeletaldrawing.com), used only to take measurements.
Identity: tall, thin, round helmet of bone straight above the eyes, over a short face with a small bill.
Small details: highest point of the back over the shoulders (tall spines), deep narrow trunk, tail deep and stiff, straight, slim fore legs on
a mitten of three fingers with one hoof and one free little finger, three hoofed toes, rows of larger shield scales low on the flank, thin frill of skin.
Against the Parasaurolophus: round helmet instead of a tube, shorter face, hump over the shoulders, longer legs, slimmer.
Fact: 7.9 m (type), about 3 t, skull 71 cm high with the crest, scaly skin with rows of shield scales (Brown 1916), crest grows late, hollow with the air
passage running through it, ear tuned to low notes (Evans et al. 2009, best near 270 Hz in a subadult), eyes of an animal awake by day and by night, ate conifer needles, twigs, fruit.
Disputed: whether small crests are females or young ones (Dodson 1975 against later work).
Guess: colours, the frill (known in related duck-bills), the alarm call answered by the herd."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD, LIKE = "corythosaurus", 39.0, .80, True, "parasaurolophus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24; GAIT = {"run": {1: .74, 2: .28, 3: .16}}
FY = [25.0]
SHOW = ("walk", "run", "call", "display", "attack", "eat"); LABEL = dict(call="toca o alarme pela crista", display="mostra a crista", attack="pisa com as mãos", eat="come no chão")
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=6, jaw=4, tooth=6, spine=4, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=1),
    java=["size(7.9, 3.0, 1.6, 0.85, 0.7)", "body(3000, 9.5, 7)", "egg(EggSize.LARGE, 11500, 0x3C485A, 0xD2622E)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 45, 40, Defense.FLEE)", "strike(7, 26)", "famousFor(SourceType.BONE)", "booms()"],
    pt=("Coritossauro", "Cretáceo Sup. · Herbívoro", "Crista oca em forma de capacete. Ao ver um caçador, toca o alarme: o grave avisa os herbívoros em volta.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Corythosaurus", "Late Cretaceous · Herbivore", "A hollow crest like a helmet. When it sees a hunter it sounds the alarm: the low note warns all plant eaters around.\n\nDNA: Badlands. Fossil bones are 3x more likely to be his."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.20, .62, .66, .16, .013, 1.2, 2.5, 30, WALK), run=(.52, .98, .36, .30, .045, 2.0, 2.0, 46, None), t=1.2, w=5, fight="hooves")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-86, 33.2, .8, .8, .7), t4=(-64, 36.3, 2.4, 2.6, 1.7), t3=(-44, 38.2, 4.8, 5.1, 2.9), t2=(-26, 39.2, 7.1, 9.6, 4.6), t1=(-9, 39.4, 8.1, 16.2, 7.0),
          h1=(4, 39, 9.8, 19.4, 8.0), b1=(17, 38, 11.9, 19.4, 8.4), b2=(28, 35.6, 12.0, 15.2, 7.0))
NK = dict(n0=(25, 35.8, 12.6, 13.4, 5.6), n1=(39, 31.2, 7.6, 7.8, 3.8), n2=(48, 33.2, 5.9, 6.8, 3.2), n3=(56.5, 38.6, 3.4, 4.6, 2.5))
PIV = dict(body=(0, 39), tail_1=(-9, 39.4), tail_2=(-26, 39.2), tail_3=(-44, 38.2), tail_4=(-64, 36.3), neck_1=(29, 34.6), neck_2=(39, 31.4), head=(54.6, 37.6))


def build(hip=HIP):
    m = D.Model(SP, 3.4, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.5 if side else .8, wb=.66 if side else .8), **k})

    def frill(bone, key, a, b, h, up=0):
        """thin fold of skin along the spine"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; za, ya, zb, yb = A[0], A[1] + A[2], B[0], B[1] + B[2]; an = -math.degrees(math.atan2(yb - ya, zb - za))
        return [box(key, (1, h + 3, math.hypot(zb - za, yb - ya) + 1), (0, (ya + yb) / 2 - py + h / 2 - 1.5 + up, (za + zb) / 2 - pz), (an, 0, 0), "frill")]

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 0), diag=1),
        *frill("body", "frill1", "t1", "h1", 1), *frill("body", "frill2", "h1", "b1", 1), *frill("body", "frill3", "b1", "b2", 1)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)) + frill("neck_1", "frill4", "n0", "n1", 1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 1), ob=2.2) + seg("neck_2", "neck3", "n2", "n3", "neck", o=(1, 0), wt=.84) + frill("neck_2", "frill5", "n1", "n2", 1))
    bone("head", "neck_2", [
        box("skull", (6, 9, 9), (0, .7, 5.0), (0, 0, 0), "skull"), box("occiput", (4, 7, 3), (0, .6, .4), (-14, 0, 0), "skull"),
        *pair("brow", (1, 1, 4), (2.9, 4.6, 6.0), (6, 0, 0), "brow"),
        box("bridge", (3, 5, 5), (0, 1.9, 8.8), (48, 0, 0), "bridge"), box("snout", (4, 4, 7), (0, -.4, 11.2), (30, 0, 0), "snout"),
        box("beak", (5, 3, 3), (0, -2.0, 14.0), (28, 0, 0), "beak"), box("beaktip", (6, 2, 2), (0, -3.1, 14.7), (20, 0, 0), "beak")])
    # helmet: thin round plate over the eyes; the male has a second, larger ring
    c = [box("crest_base", (4, 4, 8), (0, 0, -.2), (0, 0, 0), "crest")]
    for i, a in enumerate((0, 45, 90, 135)):
        c.append(box(f"pm_dome{i}", (3, 9, 4), (0, 2.7, .1), (a, 0, 0), "crest", .06 * i))
        c.append(box(f"pf_dome{i}", (2, 7, 3), (0, 1.5, .3), (a, 0, 0), "crest", .06 * i))
    m.add("crest", "head", (0, 5.0, 5.2), (0, 0, 0), c)
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.15 * k, 2.7, 6.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.4, 3.0), (0, 0, 0), [box("jaw", (4, 3, 8), (0, -1.0, 3.6), (4, 0, 0), "jaw"), box("jawbeak", (5, 2, 4), (0, -1.7, 9.2), (10, 0, 0), "beak"), box("tongue", (2, 1, 6), (0, .5, 5), (6, 0, 0), "tongue")])
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3)), *frill("tail_1", "frill6", "t2", "t1", 1)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 3)), *frill("tail_2", "frill7", "t3", "t2", 1)])
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.0, FY[0], 31.0), (22, 0, 0), [box(f"{p}_sh", (4, 13, 7), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 5, 5), (0, -8, -.4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.8, 0), (-34, 0, 0), [box(f"{p}_fore", (3, 12, 4), (0, -5.0, .1), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.8, .1), (12, 0, 0), [box(f"{p}_mitt", (3, 6, 4), (0, -2.6, .1), (0, 0, 0), "foot", .08), box(f"{p}_hoof", (3, 2, 2), (0, -4.6, 1.8), (0, 0, 0), "hoof", .04), box(f"{p}_pinky", (1, 3, 1), (k * 1.8, -1.8, -1.2), (10, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.0, hip - 1, -1), (-24, 0, 0), [box(f"{p}_th", (7, 19, 14), (k * .4, -4.4, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (6, 8, 9), (k * .2, -14, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -17.0, 0), (50, 0, 0), [box(f"{p}_calf", (5, 9, 7), (k * .1, -3.2, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 9, 5), (0, -9.4, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (5, 9, 5), (0, -3.6, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (6, 3, 6), (0, -8.2, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.1, -16, 4), (-2.1, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -8.4, 2.4])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (2, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.8, 0), (-26, 0, 0), c)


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

    class Cory(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # alarm: draws breath with the head low, then one long note through the crest, head high; head and crest tremble with the sound
            k = keyed([(0, f()), (.16, add(f(-.04, 3), n(20, 6), tl(-4))), (.27, add(f(-.03, -3), n(-22, -2), jaw(16), tl(6))), (.80, add(f(-.01, -5), n(-28, -6), jaw(20), tl(8))), (1, f())])
            self.put("call", 2.8, lambda t: add(k(t), n(0, 1.4 * S(16 * t), 0, 0, 0) if .28 < t < .80 else n(), jaw(3 * S(8 * t) if .28 < t < .80 else 0), tl(0, w, t)), 46, False)
            # shows the helmet from the side: head tucked in and turned, slow nods
            self.put("display", 3.0, lambda t: add(f(-.02, -4), n(-20 + 6 * S(2 * t), 26 + 8 * S(2 * t), 20 * S(t), 26 * S(t), 6 * S(t)), jaw(5 + 5 * S(2 * t)), tl(8, 18, t)), 36)
    return Cory(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: a cassowary (slate, blue neck, red throat, horn-coloured helmet); desert: a hoopoe (pink buff, black and white bars); tundra: a king eider (black, cream breast, pale blue head)
    RAMP = {("forest", 1): [(30, 34, 42), (44, 52, 64), (62, 74, 88), (82, 96, 110), (110, 122, 132), (160, 164, 160), (202, 200, 186)],
            ("forest", 0): [(54, 51, 45), (74, 70, 61), (94, 89, 77), (112, 107, 93), (132, 126, 111), (166, 159, 141), (192, 185, 167)],
            ("desert", 1): [(112, 66, 48), (152, 94, 66), (188, 124, 86), (210, 150, 108), (224, 174, 134), (240, 208, 176), (248, 228, 204)],
            ("desert", 0): [(118, 92, 74), (142, 113, 92), (164, 134, 110), (182, 152, 127), (198, 170, 146), (218, 196, 174), (232, 214, 196)],
            ("arctic", 1): [(24, 25, 29), (36, 38, 43), (52, 55, 61), (72, 75, 82), (102, 105, 112), (172, 172, 172), (216, 216, 212)],
            ("arctic", 0): [(62, 46, 38), (86, 64, 51), (108, 82, 65), (128, 100, 80), (148, 120, 99), (178, 154, 133), (202, 182, 162)]}
    HEADC = {("forest", 1): ((204, 84, 40), (240, 160, 48)), ("forest", 0): ((146, 124, 94), (176, 130, 66)), ("desert", 1): ((226, 122, 52), (92, 44, 26)), ("desert", 0): ((186, 140, 104), (120, 74, 46)),
             ("arctic", 1): ((240, 146, 40), (244, 206, 92)), ("arctic", 0): ((158, 122, 88), (170, 128, 74))}
    # rim of the crest, base of the crest, throat
    X_ = {("forest", 1): ((244, 200, 116), (92, 60, 52), (190, 48, 44)), ("forest", 0): ((176, 156, 124), (100, 88, 72), (166, 159, 141)), ("desert", 1): ((40, 30, 30), (250, 236, 214), (240, 208, 176)), ("desert", 0): ((112, 84, 70), (214, 188, 162), (218, 196, 174)),
          ("arctic", 1): ((30, 28, 32), (250, 214, 120), (240, 232, 214)), ("arctic", 0): ((98, 72, 56), (180, 150, 116), (178, 154, 133))}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def overlay(self, col, s, z, v, x, y, c, face, i, j):
        """pattern of the coat over the shaded ground colour; s = distance along the neck or None"""
        m = self.male; n = vnoise(x, y, z, 6, 1)
        if self.v == "forest":
            if s is not None and s > 3:                                                               # neck turns blue towards the head, bare red throat
                t = min(1, max(0, (s - 7 + 7 * (n - .5)) / 17)) * (.85 if m else .12); g = sum(col) / 3; col = mix(col, mul((40, 108, 176), .45 + g / 150), t)
                if v < .15 + .05 * (n - .5) + .004 * s and s > 12: col = mix(col, self.X[2], .85 if m else .3)
                return col
            return mix(col, self.ramp[0], .55 if m else .4) if v > .52 and (z + 5 * (n - .5) + (1 - v) * 6) % 13 < 2.4 else col                            # thin dark bands down from the spine
        if self.v == "desert":
            if s is None and z < 21 and v > .30:                                                      # black and white bars on the back half
                q = (z + 2.5 * (n - .5) - (1 - v) * 5) % 9
                if q < 3: return mix(col, (38, 30, 32), .88 if m else .42)
                if q < 4.6: return mix(col, (248, 238, 222), .85 if m else .45)
            return col
        if m:                                                                                          # eider: cream breast and neck with a clean edge, white patch on the thigh
            e = 23 + 3 * (n - .5) + (v - .5) * 5; g = sum(self.tone(3.5, c, face, i, j, x, y, z)) / 330; col = mix(col, mul((242, 230, 206) if v > .3 else (250, 246, 236), .82 + .18 * g), .92) if s is not None or z > e else col
            if s is not None and s > 13 + 5 * (n - .5): col = mix(col, (148, 180, 208), .8)
            return mix(col, (240, 236, 224), .85) if s is None and -15 < z < -10 and .30 < v < .62 + .2 * (n - .5) else col
        return mix(col, self.ramp[0], .5) if (s if s is not None else z + (1 - v) * 4) % 5 < 1.6 and rnd(math.floor(z / 2), math.floor(v * 9), 3) > .3 else col   # rusty hen with dark crescents

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; m = self.male
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); rim, base, throat = self.X
        if r == "frill":
            col = mix(self.ramp[1], self.ridge, .5 if m else .2); w = z if bone[0] != "n" else z
            return mul(col, .72 if math.floor(w) % 3 == 0 else 1)
        if r == "crest":                                                                               # rings around the middle of the helmet
            R = 5.0 if m else 3.4; yy, zz = -q[1] - (2.7 if m else 1.5), -q[2] - .1; d = math.hypot(yy, zz) / R; f = .80 if (face in ("bottom",)) else 1.06 if nr[1] > .5 else 1
            if key == "crest_base": return mul(mix(base, self.ridge, .35 * ny), f)
            if self.v == "forest": col = rim if d > .86 else self.ridge if d > .48 else mix(self.ridge, base, .6)
            elif self.v == "desert": col = rim if d > .86 and yy > -1 else base if d > .70 and yy > 0 else self.ridge
            else: col = rim if d > .84 else self.ridge if d > .34 else base
            if abs(zz + .8 - yy * .35) < .5 and yy > -2: col = mul(col, .8)                               # seam between the two bones of the crest
            return mul(col, f * (.93 if rnd(i // 2, j // 2, ord(key[-1])) > .8 else 1))
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s - NK["n0"][0] if r == "neck" else None; col = T(interp(self.TONE, v - self.LOW[self.v]))
            if r == "torso" and .14 < v < .42 and math.floor(z) % 4 == 0 and math.floor(v * 30) % 3 == 0: col = mix(col, self.ramp[6], .5)              # rows of shield scales
            return self.overlay(col, s, z, v, x, y, c, face, i, j)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (18 if bone[0] == "b" else 15); v = max(.38, min(.85, y / 46)); col = T(interp(self.TONE, v) if hi else 2.6 if self.v != "desert" else 3.2, .4)
            if not out: return T(4.2, .3)
            return self.overlay(col, None, z if bone[0] == "b" else 30, v, x, y, c, face, i, j) if hi else (mix(col, (38, 30, 32), .7 if m else .3) if self.v == "desert" and math.floor(y) % 6 < 2 else col)
        if r == "foot": return T(1.4, .3)
        if r == "hoof": return mul((112, 100, 84), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "tongue": return TONGUE
        hc = {"forest": mix(self.ramp[3], (44, 108, 172), .8 if m else .1), "desert": self.ramp[3], "arctic": mix(self.ramp[3], (156, 186, 210), .9 if m else 0)}[self.v]      # colour of the head
        H = lambda k: mul(hc, k * (1 + .06 * (BAY[j % 4][i % 4] / 16 - .5) + .08 * (rnd(i // 2, j // 2, sum(map(ord, key))) - .5)))
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((96, 82, 66) if self.v != "arctic" else (206, 96, 52) if m else (104, 88, 74), 1.14 if face == "top" else .7 if bone == "head" and j == rh - 1 else 1)
        if r == "jaw": return MOUTH if face == "top" else mix(throat, H(1), .25) if self.v != "desert" else T(5.2, .2)
        if r == "lid": return H(.7)
        if r == "brow": return mul(mix(base, self.ridge, .3), .9)
        if r == "bridge": return mix(H(.9), self.ridge, .8 if face in ("top", "front") else .35) if m else H(.92)
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j == 1 and a in (0, 1): return mul(self.ramp[0], .6)                              # nostril
            return H(.84 if face == "top" else 1.0 if j < rh - 1 else 1.12)
        if key == "skull" and sf:
            E = {(2, 2): (16, 11, 10), (3, 2): self.eye, (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .8)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 4 and 1 <= j <= 4: return mul(H(.62), 1)
            if a > 4 and 2 <= j <= 3: return mix(self.ramp[0], hc, .25 if m else .6)                     # dark stripe behind the eye
            if j >= 7 and self.v != "desert": return mix(throat, hc, .3)
            return H(1.0 if j < 6 else 1.1)
        return H(.86 if face == "top" else 1.12 if face == "bottom" else .96)
