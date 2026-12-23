"""InGen Genes, new dinosaur no. 13 - Ouranosaurus nigeriensis. Few sharp blocks; outline measured on the silhouette by S. Hartman
(phylopic.org 137a42ae), used only to take measurements; bones after Bertozzo et al. (2017, PeerJ 5:e3403).
Identity: a tall sail that rises straight up behind the neck, highest over the shoulders and chest, a dip over the hips and a second low rise on the tail.
Small details: longest and lowest skull of its kind with two rounded bumps before the eyes, wide flat bill, neck carried low, fore legs little more than
half as long as the hind legs, small thumb spike, broad hands with hoofs, three-toed feet, short tail.
Against the Iguanodon: sail, bill instead of a narrow beak, long flat head, small spike, slimmer legs. Against the Spinosaurus: plant eater, on four legs, low head.
Fact: 7 to 8.3 m, about 2.2 t, longest spines 63 cm over the 10th to 12th back bone, no good runner, river plains of Niger beside Suchomimus and Eocarcharia.
Disputed: thin sail or a hump of fat as in a bison; for show or for heat. Here a sail with a thicker root.
Guess: colours, that it turns its side to a hunter to look bigger, living in herds."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD, LIKE = "ouranosaurus", 38.0, .80, True, "iguanodon"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -24
FY = [26.0]
SHOW = ("walk", "run", "display", "attack", "eat", "call"); LABEL = dict(display="mostra a vela de lado", attack="espeta com o polegar", eat="come do chão", call="chama a manada")
INFO = dict(clade="ORNITHISCHIAN", regions=["swamp"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=5, jaw=4, tooth=5, claw=2, spine=8, ribcage=3, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=1),
    java=["size(7.5, 2.9, 1.5, 0.57, 0.6)", "body(2200, 7.0, 9)", "egg(EggSize.LARGE, 11000, 0x7A5A3C, 0x3C8C8C)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 40, 35, Defense.FLEE)", "strike(7, 24)", "famousFor(SourceType.BONE)", "looms()"],
    pt=("Ouranossauro", "Cretáceo Inf. · Herbívoro", "Vira de lado e ergue a vela para parecer enorme. O caçador hesita e pode desistir, mas os gigantes não caem nessa.\n\nDNA: Pântano. O osso fóssil é 3x mais provável de ser dele."),
    en=("Ouranosaurus", "Early Cretaceous · Herbivore", "It turns its side and raises its sail to look huge. A hunter hesitates and may give up, but giants are not fooled.\n\nDNA: Swamp. Fossil bones are 3x more likely to be his."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.30, .60, .67, .15, .013, 1.2, 2.5, 28, WALK), run=(.60, .74, .46, .20, .028, 1.8, 2.0, 36, TROT), t=1.3, w=5, fight="thumbs")
# z, y, up, down, half width; 6.83 px of the silhouette = 1 px; 150 px = nose to tail tip
ST = dict(t5=(-68, 27.2, .8, .8, .7), t4=(-53, 30.0, 2.0, 2.2, 1.5), t3=(-39, 34.8, 3.4, 3.7, 2.6), t2=(-25, 37.6, 4.8, 5.0, 4.0), t1=(-10, 37.8, 6.6, 8.6, 6.0),
          h1=(3, 36.6, 8.4, 15.4, 7.6), b1=(17, 35.2, 9.8, 14.8, 8.4), b2=(31, 34, 10.0, 13.6, 7.8), b3=(42, 32.6, 8.4, 9.4, 5.4))
NK = dict(n0=(40, 32.2, 7.4, 8.6, 5.0), n1=(51, 31.0, 4.0, 4.5, 3.2), n2=(60, 32.2, 3.2, 3.6, 2.6), n3=(67, 34.8, 2.8, 3.1, 2.2))
PIV = dict(body=(0, 38), tail_1=(-10, 37.8), tail_2=(-25, 37.6), tail_3=(-39, 34.8), tail_4=(-53, 30.0), neck_1=(41, 32.4), neck_2=(51, 31.4), head=(65.6, 34.6))
# upper edge of the sail: z, y
TOP = [(-40, 39.8), (-25, 46.4), (-10, 53.6), (3, 56.0), (17, 58.8), (31, 60.6), (41, 58.4), (48.6, 52.0)]


def spine_y(z): return interp([(s[0], s[1] + s[2]) for s in sorted(ST.values())], z)


def sail(bone, i):
    """one panel between two points of the edge: thin blade, and a thicker root of muscle below it"""
    pz, py = PIV[bone]; (za, ya), (zb, yb) = TOP[i], TOP[i + 1]; L = math.hypot(zb - za, yb - ya); a = math.atan2(yb - ya, zb - za); f = np.array([0, math.sin(a), math.cos(a)]); up = np.array([0, math.cos(a), -math.sin(a)])
    zm = (za + zb) / 2; top = np.array([0, (ya + yb) / 2, zm]); H = max(4, top[1] - spine_y(zm) + 3); rot = (-math.degrees(a), 0, 0); o = np.array([0, py, pz]); at = lambda d, h: top - up * (d + h / 2) - o
    r = max(3, round(H * .55)); return [box(f"sail{i}", (2, H, L + 1.6), at(0, round(H)), rot, "sail", .02 * (i % 3)), box(f"root{i}", (4, r, L + 1.6), at(H - r, r), rot, "root", .02 * (i % 3))]


def build(hip=HIP):
    m = D.Model(SP, 2.9, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.54 if side else .84, wb=.66 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *[c for i in range(2, 7) for c in sail("body", i)], box("sailfront", (2, 15, 8), (0, 6.0, 47.0), (-5, 0, 0), "sail", -.03), box("rootfront", (4, 10, 9), (0, 1.6, 43.6), (-5, 0, 0), "root", -.05)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 1)) + seg("neck_2", "neck3", "n2", "n3", "neck", o=(1, 0)))
    bone("head", "neck_2", [
        box("skull", (5, 6, 7), (0, .2, 2.4), (0, 0, 0), "skull"), box("occiput", (4, 5, 2), (0, .1, -1.6), (-12, 0, 0), "skull"), *pair("brow", (1, 1, 3), (2.4, 2.8, 2.6), (4, 0, 0), "brow"),
        box("snout", (4, 4, 6), (0, -.1, 8.0), (7, 0, 0), "snout"), *pair("bump", (2, 2, 3), (1.2, 2.2, 6.6), (45, 0, 0), "bump"), *pair("pm_bump", (2, 2, 2), (1.2, 2.9, 6.6), (20, 0, 0), "bump"),
        box("bill", (5, 3, 3), (0, -.9, 11.8), (12, 0, 0), "beak"), box("billtip", (6, 2, 3), (0, -1.8, 13.4), (10, 0, 0), "beak")], (26, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.65 * k, 1.2, 2.9), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.0, 2.0), (0, 0, 0), [box("jaw", (4, 2, 8), (0, -1.0, 3.8), (2, 0, 0), "jaw"), box("jawbill", (5, 1, 4), (0, -1.5, 9.4), (4, 0, 0), "beak"), box("tongue", (2, 1, 6), (0, .1, 5), (2, 0, 0), "tongue")])
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3)) + sail("tail_1", 1))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 3)) + sail("tail_2", 0))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    bone("tail_4", "tail_3", seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.6, FY[0], 36), (24, 0, 0), [box(f"{p}_sh", (4, 13, 8), (0, -1.4, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 5, 6), (0, -8, -.2), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.2, 0), (-37, 0, 0), [box(f"{p}_fore", (4, 12, 5), (0, -4.6, .1), (0, 0, 0), "leg", -.03)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, .1), (13, 0, 0), [box(f"{p}_hand", (4, 6, 4), (0, -2.6, .1), (0, 0, 0), "foot", .08), *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -4.6, 1.9), (0, 0, 0), "hoof", .04) for i, x in enumerate((-1.1, 1.1))],
        box(f"{p}_spike", (1, 3, 1), (-k * 2.2, -1.0, 1.2), (40, 0, k * -14), "spike"), box(f"{p}_pinky", (1, 3, 1), (k * 2.3, -2.4, -.8), (8, 0, 0), "foot")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.8, hip - 1.4, -1), (-22, 0, 0), [box(f"{p}_th", (7, 18, 14), (k * .4, -4.0, .2), (4, 0, 0), "leg"), box(f"{p}_th2", (6, 8, 9), (k * .2, -13.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -16.4, 0), (46, 0, 0), [box(f"{p}_calf", (5, 9, 7), (k * .1, -3.0, -.8), (4, 0, 0), "leg", -.05), box(f"{p}_shank", (4, 8, 5), (0, -9.0, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_meta", (5, 9, 5), (0, -3.4, 0), (0, 0, 0), "foot"), box(f"{p}_sole", (6, 3, 6), (0, -7.8, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((0, 0, 5), (2.1, -16, 4), (-2.1, 16, 4))):
        d = np.array([-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]); o = np.array([x, -8.0, 2.4])
        c += [box(f"{p}_toe{i}", (2, 3, L), o + d * L / 2, (0, yaw, 0), "foot", .03 * (i == 0)), box(f"{p}_hoof{i}", (2, 2, 2), o + d * (L + .6) + (0, -.5, 0), (0, yaw, 0), "hoof", .05)]
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.2, 0), (-24, 0, 0), c)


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

    class Ourano(H.Maker):
        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail
            # bluff: stands stiff-legged with its left side to the hunter, rolls the sail slowly from side to side, head low and turned to it
            self.put("display", 2.8, lambda t: add(f(-.004, -1.5), {"body": [0, 3 * S(t), 5.5 * S(t + .25)]}, n(8 + 3 * S(2 * t), 4, -46 + 4 * S(t), -20), jaw(8 * max(0.0, S(2 * t))), tl(10, 16, t)), 48)
    return Ourano(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: a bushbuck with the sail of a sunbird (chestnut brown, pale bars, teal rays); desert: an oryx (cream, black marks, ochre sail); tundra: a musk ox (dark brown, pale saddle, rust sail)
    RAMP = {("forest", 1): [(48, 32, 26), (74, 48, 36), (102, 66, 47), (128, 85, 60), (152, 106, 76), (188, 152, 114), (214, 188, 150)],
            ("forest", 0): [(64, 54, 44), (86, 73, 59), (107, 92, 75), (126, 110, 91), (146, 130, 109), (176, 161, 138), (200, 187, 164)],
            ("desert", 1): [(128, 98, 74), (162, 130, 100), (190, 160, 126), (208, 180, 146), (222, 198, 166), (238, 222, 198), (247, 236, 218)],
            ("desert", 0): [(118, 96, 76), (144, 120, 97), (167, 143, 118), (184, 161, 136), (200, 179, 155), (219, 203, 181), (232, 219, 200)],
            ("arctic", 1): [(34, 26, 24), (52, 40, 35), (72, 56, 48), (92, 73, 63), (114, 93, 80), (152, 134, 118), (184, 170, 154)],
            ("arctic", 0): [(64, 57, 53), (84, 75, 70), (104, 94, 87), (122, 111, 103), (142, 131, 122), (170, 160, 150), (192, 184, 174)]}
    HEADC = {("forest", 1): ((44, 138, 140), (214, 160, 72)), ("forest", 0): ((116, 112, 92), (178, 136, 72)), ("desert", 1): ((200, 126, 52), (140, 82, 42)), ("desert", 0): ((178, 148, 112), (134, 88, 52)),
             ("arctic", 1): ((178, 82, 48), (216, 158, 80)), ("arctic", 0): ((138, 116, 102), (174, 134, 86))}
    # sail: foot, middle, edge, rays; pattern of the body
    X_ = {("forest", 1): ((104, 70, 50), (44, 138, 140), (236, 188, 84), (30, 62, 70), (222, 200, 164)), ("forest", 0): ((110, 95, 76), (124, 122, 100), (166, 154, 126), (76, 68, 56), (178, 164, 140)),
          ("desert", 1): ((214, 186, 152), (206, 132, 58), (52, 38, 34), (150, 84, 42), (56, 42, 38)), ("desert", 0): ((186, 162, 136), (188, 156, 118), (128, 98, 76), (150, 122, 96), (134, 108, 86)),
          ("arctic", 1): ((78, 60, 50), (178, 82, 48), (232, 208, 172), (88, 42, 32), (196, 180, 156)), ("arctic", 0): ((108, 97, 90), (140, 118, 104), (178, 164, 150), (84, 74, 68), (166, 154, 142))}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def coat(self, col, s, z, v, x, y):
        m = self.male; n = vnoise(x, y, z, 6, 1); pat = self.X[4]
        if self.v == "forest":                                                                    # thin pale bars, broken towards the belly, and a row of spots on the haunch
            if s is None and .34 < v < .90 and (z + 2.5 * (n - .5)) % 7 < 1.1 and rnd(math.floor(z / 7), math.floor(v * 8), 2) > .25: return mix(col, pat, .8 if m else .5)
            return col
        if self.v == "desert":                                                                    # black band between flank and belly
            return mix(col, pat, .85 if m else .5) if s is None and .30 + .05 * (n - .5) < v < .40 + .05 * (n - .5) and -8 < z < 38 else col
        return mix(col, pat, (.75 if m else .5) * min(1, (v - .62) * 6)) if s is None and v > .62 + .14 * (n - .5) and 2 < z < 34 else col                     # pale saddle below the sail

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; m = self.male
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); foot, mid, edge, ray, pat = self.X
        if r in ("sail", "root"):
            e = interp(TOP, z); b = spine_y(z); h = max(0, min(1, (y - b) / max(3, e - b))); f = .95 if rnd(i // 2, j // 2, len(key), 4) > .8 else 1.03
            if key == "sailfront": h = min(h, .78 if face != "front" else .9)
            line = math.floor(z + (1 - h) * 2) % 4 == 0                                            # the bony spines show through the skin
            if self.v == "forest": col = mix(foot, mid, min(1, h * 2.4)) if h < .80 else edge
            elif self.v == "desert": col = mix(foot, mid, min(1, h * 1.7)) if h < .86 else edge
            else: col = mix(foot, mid, max(0, min(1, (h - .15) * 2.2))) if h < .82 else edge
            if m and .42 < h < .70 and (z - 3) % 12 < 4 and z > -12: col = mix(col, edge, .75)      # row of eye-catching patches
            elif line and h < .93: col = mix(col, ray, .62 if m else .42)
            if r == "root" and h < .2: col = mix(T(1.6), col, .3)
            return mul(col, f * (.9 if face in ("front", "back") else 1))
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s if r == "neck" else None; col = T(interp(self.TONE, v - self.LOW[self.v]))
            if s is not None and self.v == "desert" and .72 < v < .84: return mix(col, pat, .6 if m else .3)
            return self.coat(col, s, z, v, x, y)
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > (18 if bone[0] == "b" else 15); v = max(.42, min(.85, y / 46)); col = T(interp(self.TONE, v) if hi else 2.4 if self.v != "desert" else 4.6, .4)
            if not out: return T(4.2, .3)
            if hi: return self.coat(col, None, z if bone[0] == "b" else 40, v, x, y) if self.v == "forest" else col
            return mix(col, pat, .85 if m else .5) if self.v == "desert" and 8 < y < 13 else col                                                                # dark garter of an oryx
        if r == "foot": return T(1.2 if self.v != "desert" else 5.0, .3)
        if r == "hoof": return mul((108, 96, 80), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "spike": return mul(mix((112, 98, 80), (226, 214, 188), ny), .96 if i % 2 else 1.03)
        if r == "tongue": return TONGUE
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((104, 90, 72) if self.v != "desert" else (72, 60, 52), 1.14 if face == "top" else .72 if bone == "head" and j == rh - 1 else 1)
        if r == "jaw": return MOUTH if face == "top" else T(5.2, .3)
        if r == "lid": return mul(self.ramp[2], .9)
        if r == "brow": return mul(self.ramp[1], 1)
        if r == "bump": return mul(mix(self.ramp[2], self.ridge, .75 if m else .3), 1.1 if face == "top" else .94)
        mask = self.v == "desert" and (.8 if m else .4)                                           # face stripes of an oryx
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j == 1 and a in (0, 1): return mul(self.ramp[0], .6)                       # nostril
            col = T(2.0 if face == "top" else 3.0 if j < rh - 1 else 4.4, .4); return mix(col, pat, mask) if mask and (face == "top" or sf and a > 3) else col
        if key == "skull" and sf:
            E = {(2, 1): (16, 11, 10), (3, 1): self.eye, (2, 2): (16, 11, 10), (3, 2): mul(self.eye, .8)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 4 and j <= 3: return mix(T(1.4, .2), pat, mask * .8) if mask else mul(self.ramp[1], 1)
            return T(2.4 if j < 2 else 3.4 if j < 5 else 5, .4)
        return T(1.6 if face == "top" else 5 if face == "bottom" else 2.6, .4)
