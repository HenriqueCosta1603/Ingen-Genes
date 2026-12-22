"""InGen Genes 2.0.67 - Triceratops horridus. Few sharp blocks.
Identity: three horns and a SOLID frill edged with bone triangles (epoccipitals).
Small details: cheek spikes (jugals), hooked parrot beak, three hoofed fingers turned out in front and four toes behind, large rosette scales between the small ones.
Against the other four-legged ones: heaviest head of all, highest point over the hips, short thick tail."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD = "triceratops", 33.0, 1.0, True
SHUT = (0, 0, 0); SHUTX = .95
FY = [26.0]; DEADNECK = -22
ST = dict(t5=(-69, 21, 1.2, 1.4, 1.2), t4=(-57, 23.4, 2.4, 2.8, 2.2), t3=(-45, 26.4, 4.0, 4.8, 3.7), t2=(-32, 29.4, 6.2, 7.6, 5.8), t1=(-19, 32.2, 8.4, 11, 8.6),
          h1=(-5, 34, 10, 14.4, 11.2), b1=(12, 34.4, 10, 17.2, 13), b2=(27, 33.2, 9.2, 15.8, 11.6), b3=(38, 32, 7.4, 12, 8.8))
NK = dict(n0=(35, 32, 7.8, 12, 8.6), n1=(48, 31.5, 6.6, 9, 6.6))
PIV = dict(body=(0, 33), tail_1=(-19, 32.6), tail_2=(-32, 29.6), tail_3=(-45, 26.6), tail_4=(-57, 23.6), neck_1=(36, 32), head=(46, 32.5))


def build(hip=HIP):
    m = D.Model(SP, 3.5, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.8 if side else 1.0, wb=.72 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1)), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0))])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 0)))
    bone("head", "neck_1", [
        box("skull", (13, 13, 14), (0, 1, 6), (0, 0, 0), "skull"), *pair("brow", (2, 2, 7), (6.1, 5.6, 6.2), (0, 0, 0), "brow"),
        box("snout", (10, 11, 10), (0, .2, 16), (9, 0, 0), "snout"), box("nose", (7, 10, 7), (0, -1.6, 22.4), (12, 0, 0), "snout"),
        box("beak", (5, 8, 5), (0, -3.6, 26.8), (12, 0, 0), "beak"), box("beaktip", (3, 6, 3), (0, -6.6, 29.0), (16, 0, 0), "beak"),
        box("nhorn", (4, 4, 5), (0, 5.4, 20.4), (-14, 0, 0), "horn"), box("nhorntip", (2, 5, 3), (0, 8.8, 21.4), (14, 0, 0), "horntip"),
        box("cheek", (11, 6, 9), (0, -7.6, 3.2), (0, 0, 0), "cheek"),
        *pair("jugal", (2, 8, 7), (6.8, -4.8, 4.4), (0, 0, 14), "jugal"), *pair("epijugal", (2, 4, 4), (8.4, -9.0, 4.0), (0, 0, 24), "epi")], (20, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (5.65 * k, 3.5, 5.5), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -5.4, 2), (0, 0, 0), [box("jaw", (8, 5, 17), (0, -2.4, 10), (-2, 0, 0), "jaw"), box("jawbeak", (5, 4, 7), (0, -1.9, 21.4), (-12, 0, 0), "beak"), box("tongue", (4, 1, 15), (0, .3, 11), (-2, 0, 0), "tongue")])
    F_ = [box("frillmid", (12, 22, 2), (0, 11, 0), (0, 0, 0), "frill"), box("frillroot", (12, 9, 4), (0, 3, .6), (0, 0, 0), "frill"),
          *pair("frillin", (8, 20, 2), (8.2, 10.4, -.5), (0, 10, 9), "frill"), *pair("frillout", (6, 14, 2), (13.4, 9.6, -1.7), (0, 16, 17), "frill")]
    for i, (x, y, z) in enumerate(((3.4, 22.2, 0), (9.0, 20.6, -.7), (14.4, 17.0, -1.8), (17.2, 11.6, -2.6), (15.8, 5.6, -2.2))): F_ += pair(f"epi{i}", (3, 3, 2), (x, y, z), (0, 0, 45), "epi")
    m.add("frill", "head", (0, 4.4, .4), (-52, 0, 0), F_)
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_brow", "head", (k * 4.4, 6.4, 8.6), (-62, k * 10, 0), [box(f"{s}_h1", (5, 5, 6), (0, 0, 1.6), (0, 0, 0), "horn"), box(f"{s}_h2", (4, 4, 6), (0, .2, 6.6), (6, 0, 0), "horn")])
        m.add(f"{s}_brow_tip", f"{s}_brow", (0, .1, 9), (20, 0, 0), [box(f"{s}_h3", (3, 3, 6), (0, 0, 2.4), (0, 0, 0), "horn"), box(f"{s}_h4", (2, 2, 5), (0, 0, 7), (8, 0, 0), "horntip"), box(f"{s}_h5", (1, 1, 3), (0, -.5, 10.4), (12, 0, 0), "horntip")])
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n == 1, o=(0, 2 if n < 3 else 1)))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 9.4, FY[0], 31), (24, 0, 0), [box(f"{p}_sh", (8, 16, 13), (0, 1.4, 0), (0, 0, 0), "leg"), box(f"{p}_up", (7, 9, 9), (k * .2, -8, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -11.4, 0), (-36, 0, 0), [box(f"{p}_elbow", (7, 7, 8), (k * .1, -1.6, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_fore", (6, 8, 6), (0, -7, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10, .4), (12, 0, 0), [box(f"{p}_palm", (8, 5, 8), (0, -2.5, .6), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 3, 2), (k * x, -3.5, z), (0, k * y, 0), "hoof", .06) for i, (x, z, y) in enumerate(((-2.7, 4.6, 0), (.1, 4.9, 0), (2.9, 4.4, -24)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 8.6, hip, -6), (-20, 0, 0), [box(f"{p}_th", (9, 19, 17), (k * .4, -3.4, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (8, 9, 11), (k * .3, -13, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -15.6, 0), (34, 0, 0), [box(f"{p}_calf", (7, 9, 9), (k * .1, -2.4, -.4), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (6, 8, 7), (0, -8.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.8, 0), (-14, 0, 0), [box(f"{p}_sole", (9, 5, 10), (0, -2.5, .6), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 3, 2), (k * x, -3.5, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-3.3, 5.3), (-1.1, 5.7), (1.1, 5.7), (3.3, 5.3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(60, 53, 38), (84, 74, 51), (106, 94, 65), (128, 114, 79), (152, 137, 97), (184, 168, 126), (208, 193, 152)],
            ("forest", 0): [(66, 58, 47), (86, 76, 61), (104, 93, 74), (122, 109, 87), (142, 128, 104), (170, 155, 128), (192, 178, 150)],
            ("desert", 1): [(94, 54, 38), (128, 78, 53), (158, 102, 69), (182, 126, 86), (202, 152, 109), (224, 188, 144), (236, 208, 168)],
            ("desert", 0): [(118, 92, 70), (140, 112, 86), (160, 131, 102), (176, 147, 116), (192, 165, 133), (212, 189, 157), (226, 206, 176)],
            ("arctic", 1): [(48, 54, 66), (72, 80, 94), (98, 107, 121), (124, 133, 146), (152, 160, 170), (196, 202, 208), (222, 226, 230)],
            ("arctic", 0): [(86, 88, 92), (106, 108, 112), (125, 127, 130), (143, 145, 147), (163, 164, 166), (192, 193, 194), (212, 213, 213)]}
    HEADC = {("forest", 1): ((206, 92, 44), (240, 176, 52)), ("forest", 0): ((134, 112, 82), (176, 128, 64)), ("desert", 1): ((46, 122, 134), (246, 200, 70)), ("desert", 0): ((180, 146, 110), (184, 136, 72)),
             ("arctic", 1): ((58, 104, 178), (238, 186, 74)), ("arctic", 0): ((146, 150, 158), (168, 142, 98))}
    # frill: second colour (spots, bars, border), rim
    FR = {("forest", 1): ((244, 206, 122), (58, 42, 34)), ("forest", 0): ((164, 144, 108), (88, 76, 58)), ("desert", 1): ((240, 214, 164), (92, 46, 34)), ("desert", 0): ((208, 180, 142), (136, 106, 80)),
          ("arctic", 1): ((236, 240, 246), (36, 44, 62)), ("arctic", 0): ((186, 189, 194), (100, 104, 112))}

    def marks(self, s, v, x, y, z):
        """large rosette scales in staggered rows + the pattern of the race (positive = darker)"""
        n = vnoise(x, y, z, 8, 1); m = self.male; r = 0
        row = math.floor(v * 4.6); cs = s + (row % 2) * 5; ci = math.floor(cs / 10); a, b = cs % 10 - 3 - 3 * rnd(ci, row, 3), (v * 4.6 - row) * 7 - 3
        if .3 < v < .95 and rnd(ci, row, 8) > .25 and abs(a) < 2 and abs(b) < 2: r = 1 if abs(a) < 1 and abs(b) < 1 else -1
        if self.v == "desert": p = (1.6 if v > .42 and (s + 4 * (n - .5) + (1 - v) * 5) % 13 < 4.5 else 0) if m else (1 if v > .5 and (s + 4 * n) % 9 < 2.5 else 0)
        elif self.v == "arctic": p = (1.9 if v > .66 + .2 * (n - .5) else 0) if m else (1 if v > .6 and n > .5 else 0)
        else: p = (1.4 if v > .4 and vnoise(x, y, z, 8, 5) > .56 else 0) if m else (1 if v > .4 and vnoise(x, y, z, 6, 5) > .62 else 0)
        return p + r

    def horn(self, t, k): return mul(mix((186, 170, 138), (84, 70, 58), min(1, max(0, t))), .88 if k % 3 == 2 else 1.03)

    def frill(self, x, y, face):
        """front of the shield as one picture over all plates; x sideways, y up from its root"""
        C1, (C2, rim), m = self.ridge, self.FR[(self.v, int(self.male))], self.male; ax = abs(x)
        r = math.hypot(ax / 17.2, (y - 9) / 13.6)
        if r > .9: return rim
        if y < 3: return self.ramp[2]
        base = mix(C1, self.ramp[2], .15 if m else .5)
        if self.v == "forest":                                                       # two big eye spots
            d = math.hypot(ax - 8, y - 12)
            c = rim if d < 1.6 else C2 if d < 3.6 else rim if d < 4.6 and m else base
        elif self.v == "desert":                                                     # bars that fan out from the skull
            a = math.degrees(math.atan2(ax, y + 4)); c = C2 if (a + 5) % 20 < 7 and y > 5 else base
        else: c = C2 if .62 < r < .78 else base if r >= .78 or ax > 3 else mix(base, C2, .5)      # pale inner border
        return mul(c, .93 if (math.floor(x) // 2 + math.floor(y) // 2) % 2 else 1.03)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); k_ = (self.v, int(self.male))
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = z
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z))
        if r == "leg":
            out = nr[0] * side; v = max(.36, min(1, (y - 4) / 38)); return T((interp(self.TONE, v) if y > 20 else 3.0) - (self.marks(z, v, x, y, z) if y > 21 and out > -.5 else 0) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 and face not in ("top", "bottom") else 0), .6 if y > 20 else .3)
        if r == "foot": return T(3.2 if j else 2.2, .5)
        if r in ("hoof", "epi"): b = self.horn(.15 if r == "epi" else .45, 0); return mul(b, 1.08 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "horn": return self.horn((.0 if key[-1] in "1n" else .15 if key[-1] == "2" else .3) + .1 * nz, math.floor(nz * c.d) if bone != "head" else j)
        if r == "horntip": return self.horn(.55 + .4 * (nz if bone != "head" else 1 - ny), math.floor(nz * c.d))
        if r == "frill":
            if face == "front": return self.frill(q[0], -q[1], face)
            return mul(self.ramp[2], .95) if face == "back" else self.FR[k_][1] if abs(q[0]) > 14 or -q[1] > 18 or -q[1] < 2 else self.frill(q[0], -q[1], face)
        if r == "tongue": return TONGUE
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((94, 82, 68), (1.12 if face == "top" else .84 if j == rh - 1 else .96 if j % 3 == 2 else 1.03) * (.85 if key == "beaktip" else 1))
        if r == "jaw": return MOUTH if face == "top" else T(4.6 if j < rh - 1 else 5.2, .4)
        if r == "cheek": return MOUTH if face == "front" and 1 < i < rw - 2 and j < 3 else T(4.6, .4)
        if r == "jugal": return mul(mix(self.ridge, self.ramp[2], .15 if self.male else .5), .9 if i % 3 == 2 else 1.03)
        if r in ("lid", "brow"): return mul(self.ramp[1], .95)
        if r == "snout":
            if face == "bottom": return MOUTH
            if key == "nose" and sf and j in (4, 5) and 1 <= a <= 3 and not (j == 5 and a == 3): return mul(self.ramp[0], .5)              # huge nostril
            if j == rh - 1 and sf: return mul(self.ramp[0], .7)                                   # mouth line, ends before the cheek
            return T(1.8 if face == "top" else 2 if j < 2 else 3.2, .5)
        if r == "skull" and sf:
            E = {(6, 3): (16, 11, 10), (7, 3): self.eye, (8, 3): self.eye, (6, 4): (16, 11, 10), (7, 4): mul(self.eye, .8), (8, 4): mul(self.eye, .7)}
            if (a, j) in E: return E[(a, j)]
            if 5 <= a <= 9 and 2 <= j <= 5: return mul(self.ramp[0], .9)
            return T(1.6 if j < 2 else 2.8 if j < 8 else 4.2, .5)
        return T(1.6 if face in ("top", "front") else 2.6, .5)
