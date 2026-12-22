"""InGen Genes 2.0.67 - Ankylosaurus magniventris. Few sharp blocks.
Identity: low and wider than tall, armour of keeled bones in separate rows, stiff tail handle with a club.
Small details: two bone collars on the neck, four pyramid horns at the back corners of a wide head, nostrils on the sides, tiled head, bone tendons along the handle.
Male: bigger club, longer flank spikes, colour (hypothesis). pm_ cubes belong to him only."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD = "ankylosaurus", 20.0, 1.0, True
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20
FY = [14.4]
ST = dict(t5=(-60, 20.8, 2.2, 2.4, 2.2), t4=(-46, 20.6, 2.7, 3.1, 2.8), t3=(-34, 20.3, 3.7, 4.5, 4.8), t2=(-23, 20, 5.1, 6.2, 7.8), t1=(-12, 19.8, 6.9, 8.6, 11),
          h1=(0, 19.8, 8.4, 10.8, 13.8), b1=(14, 19.8, 8.8, 12, 15.6), b2=(27, 19.3, 7.8, 11, 13.2), b3=(37, 18.8, 6, 8.6, 9.4))
NK = dict(n0=(34, 18.8, 6.4, 8.8, 9), n1=(46, 18.8, 5, 7, 7))
PIV = dict(body=(0, 20), tail_1=(-12, 19.8), tail_2=(-23, 20), tail_3=(-34, 20.3), tail_4=(-46, 20.6), club=(-58.5, 20.8), neck_1=(37, 18.8), head=(45, 19))
WT = .62


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    q = sorted(list(ST.values()) + [NK["n1"]]); g = lambda i, v: interp([(s[0], s[i]) for s in q], v)
    c, u, d, w = (g(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(g(1, z + 4) + g(2, z + 4) - g(1, z - 4) - g(2, z - 4), 8)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def keel(bone, key, z, f, s, L):
    """one keeled bone: a square bar turned on its edge, half sunk into the skin"""
    x, y, t, sl = at(z, f); pz, py = PIV[bone]; return pair(key, (s, s, L), (x, y - py + .1 * s, z - pz), (sl, 0, 45 + t), "osteo")


def spike(bone, key, z, s, y=.4, male=True):
    """flat triangle pointing sideways; the male has a longer point"""
    x, _, _, _ = at(z, 1); pz, py = PIV[bone]; c = interp([(q[0], q[1]) for q in sorted(ST.values())], z); yy = c - py + y
    return pair(key, (s, 3, s), (x - .4, yy, z - pz), (0, 45, 0), "spike") + (pair("pm_" + key, (max(2, s - 2), 2, max(2, s - 2)), (x + s * .5 + .6, yy + .1, z - pz - .6), (0, 45, 0), "spiketip") if male else [])


def build(hip=HIP):
    m = D.Model(SP, 2.0, shadow=1.7); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .96, wb=.72 if side else .82), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    B = [*seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0))]
    for i, z in enumerate((25.5, 15.5, 5.5, -4.5)): B += keel("body", f"ka{i}", z, .34, 4, 5)
    for i, z in enumerate((20.5, 10.5, .5, -8.5)): B += keel("body", f"kb{i}", z, .76, 4, 4)
    for i, (z, s) in enumerate(((25, 7), (16, 7), (7, 6), (-2, 6), (-10, 5))): B += spike("body", f"s{i}", z, s)
    B += [box("ring2", (15, 2, 4), (0, 6.2, 33.5), (12, 0, 0), "ring"), *pair("ring2s", (2, 7, 4), (8.6, 3.4, 33.5), (0, 0, 28), "ring"), *pair("ring2k", (4, 4, 4), (4.6, 7.2, 33.4), (12, 0, 45), "osteo")]
    m.add("body", None, (0, hip, 0), (0, 0, 0), B)
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + [box("ring1", (13, 2, 4), (0, 5.8, 4), (6, 0, 0), "ring"), *pair("ring1s", (2, 7, 4), (7.7, 2.6, 4), (0, 0, 24), "ring"), *pair("ring1k", (4, 4, 4), (4, 6.7, 4), (6, 0, 45), "osteo"), *pair("ns", (4, 3, 4), (8.6, -.6, 4), (0, 45, 0), "spike")])
    bone("head", "neck_1", [
        box("skull", (15, 10, 10), (0, -.4, 3.8), (0, 0, 0), "skull"), box("crown", (11, 1, 9), (0, 4.8, 3.8), (3, 0, 0), "tile"), *pair("brow", (2, 2, 4), (7.0, 3.4, 5.6), (0, 0, 0), "tile"),
        box("snout", (12, 7, 7), (0, .8, 11.2), (9, 0, 0), "snout"), box("snouttop", (9, 1, 6), (0, 4.4, 11.0), (12, 0, 0), "tile"), box("beak", (9, 5, 4), (0, -.4, 15.8), (14, 0, 0), "beak"),
        *pair("sq", (5, 4, 5), (6.8, 3.0, -.8), (-12, 32, 0), "horn"), *pair("sqt", (3, 3, 4), (9.0, 4.0, -4.0), (-14, 32, 0), "horntip"),
        *pair("qj", (4, 5, 4), (7.4, -4.2, 1.0), (0, 20, 24), "horn"), *pair("qjt", (2, 3, 3), (9.2, -6.9, .8), (0, 20, 34), "horntip")], (12, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (6.65 * k, 1.6, 5.8), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.4, 7), (0, 0, 0), [box("jaw", (10, 3, 7), (0, -1.6, 3.4), (-2, 0, 0), "jaw"), box("jawbeak", (7, 3, 4), (0, -1.0, 8.4), (-4, 0, 0), "beak"), box("tongue", (6, 1, 6), (0, .1, 4), (-2, 0, 0), "tongue")])
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        c = seg(f"tail_{n}", f"tail{n}", a, b, "tail" if n < 3 else "handle", n == 1, o=(0, 3 if n < 3 else 2), **(dict(diag=0) if n == 1 else {}))
        if n == 1: c += keel("tail_1", "kt0", -14.5, .36, 4, 5) + spike("tail_1", "s5", -17.5, 5)
        if n == 2: c += keel("tail_2", "kt1", -26, .4, 3, 5) + spike("tail_2", "s6", -26, 4) + spike("tail_2", "s7", -32, 4, male=False)
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", c)
    bone("club", "tail_4", [box("ccore", (7, 6, 12), (0, 0, -5), (0, 0, 0), "club"), *pair("clobe", (6, 6, 8), (4.6, -.1, -5.2), (0, -14, 0), "club"), box("cend", (7, 5, 4), (0, -.1, -11), (0, 45, 0), "club"),
        *pair("pm_clobe", (5, 5, 6), (7.8, -.1, -5.0), (0, 40, 0), "club"), box("pm_ctop", (7, 2, 7), (0, 3.4, -5.2), (0, 45, 0), "club"), *pair("pm_cend", (5, 5, 5), (4.0, -.1, -10.4), (0, 30, 0), "club")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 10.6, FY[0], 28), (20, 0, 0), [box(f"{p}_sh", (8, 11, 10), (0, .2, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -6, 0), (-32, 0, 0), [box(f"{p}_fore", (7, 8, 7), (0, -2.2, .2), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.2, .2), (12, 0, 0), [box(f"{p}_palm", (9, 4, 8), (0, -2, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-3.4, 4.1), (-1.15, 4.5), (1.15, 4.5), (3.4, 4.1)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 10, hip - 4.4, -3), (-18, 0, 0), [box(f"{p}_th", (9, 13, 14), (k * .2, -1, 0), (4, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -7.2, 0), (30, 0, 0), [box(f"{p}_shank", (7, 8, 8), (0, -2.2, -.2), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.4, 0), (-12, 0, 0), [box(f"{p}_sole", (9, 4, 9), (0, -2, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-3, 4.6), (0, 5.0), (3, 4.6)))]])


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
    RAMP = {("forest", 1): [(44, 32, 26), (64, 46, 35), (86, 63, 46), (108, 81, 58), (134, 104, 76), (176, 150, 112), (202, 180, 142)],
            ("forest", 0): [(64, 54, 44), (82, 70, 57), (100, 86, 70), (117, 102, 84), (137, 121, 101), (168, 152, 128), (190, 175, 150)],
            ("desert", 1): [(102, 66, 46), (138, 96, 64), (172, 128, 86), (198, 156, 108), (216, 180, 134), (234, 212, 172), (243, 227, 194)],
            ("desert", 0): [(122, 104, 84), (144, 124, 101), (164, 143, 118), (181, 160, 134), (198, 178, 152), (218, 202, 178), (230, 217, 196)],
            ("arctic", 1): [(42, 46, 60), (62, 68, 84), (86, 94, 110), (112, 120, 136), (144, 151, 164), (194, 200, 208), (222, 226, 232)],
            ("arctic", 0): [(84, 86, 92), (104, 106, 112), (123, 125, 130), (141, 143, 147), (161, 163, 166), (190, 192, 194), (211, 212, 213)]}
    HEADC = {("forest", 1): ((214, 158, 52), (240, 172, 50)), ("forest", 0): ((132, 112, 82), (166, 122, 62)), ("desert", 1): ((190, 74, 38), (246, 194, 70)), ("desert", 0): ((176, 146, 112), (178, 134, 72)),
             ("arctic", 1): ((104, 108, 188), (240, 188, 78)), ("arctic", 0): ((140, 144, 156), (166, 142, 98))}
    BONE = {"forest": (206, 184, 140), "desert": (232, 210, 166), "arctic": (220, 224, 226)}

    def marks(self, s, v, x, y, z):
        """little round bones between the big ones + the pattern of the race (positive = darker)"""
        n = vnoise(x, y, z, 7, 1); m = self.male; r = 0
        if v > .45 and rnd(math.floor(s / 4), math.floor(x / 4), math.floor(y / 5), 6) > .62 and math.floor(s) % 4 < 2 and math.floor(x if v > .85 else y) % 4 < 2: r = -1.6
        if self.v == "desert": p = (1.7 if v > .4 and (s + 3 * (n - .5)) % 12 < 4 else 0) if m else (1 if v > .5 and (s + 3 * n) % 12 < 2.5 else 0)
        elif self.v == "arctic": p = (1.7 if v > .6 + .2 * (n - .5) else 0) if m else (1 if v > .7 else 0)
        else: p = (1.3 if v > .4 and n > .55 else 0) if m else (.9 if v > .5 and n > .62 else 0)
        return p + r

    def bone(self, t, j, face):
        """t 0 = base in the colour of the sex, 1 = pale keratin"""
        b = self.BONE[self.v] if self.male else mix(self.BONE[self.v], self.ramp[4], .45); return mul(mix(self.ridge, b, max(0, min(1, t))), (1.06 if face == "top" else .97) * (.93 if j % 3 == 2 else 1))

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "osteo":                                                             # keel: pale along the edge, dark where it leaves the skin
            up = interp([(p[0], p[1] + p[2]) for p in self.TRUNK], z) if bone != "neck_1" else 24.4
            e = (i if face in ("top", "bottom") else j); b = mix(self.ramp[4], self.BONE[self.v], .55 if self.male else .3); return mul(b, (1.12 if nr[1] > 0 and min(nx if face in ("top", "bottom") else ny, 1 - (nx if face in ("top", "bottom") else ny)) < .28 else .8) * (.93 if (i + j) % 3 == 2 else 1))
        if r == "ring": return self.bone(.7 if (i // 3 + j // 2) % 2 else .5, 0, face) if face != "bottom" else self.ramp[2]
        if r == "spike": return self.bone(.1 if self.male else .5, i, face)
        if r == "spiketip": return self.bone(.92, i, face)
        if r == "horn": return self.bone(.35, j, face)
        if r == "horntip": return self.bone(1, j, face)
        if r == "tile": return mul(mix(self.ramp[3], self.BONE[self.v], .45 if self.male else .25), .74 if (i % 4 == 3 or (j + (i // 4) % 2 * 2) % 4 == 3) else 1)
        if r == "club": f = .86 if rnd(i // 2, j // 2, len(key), 7) > .68 else 1.0; return mul(mix(self.ramp[2], self.BONE[self.v], .62 if self.male else .42), f * (1.08 if face == "top" else .86 if face == "bottom" else .97))
        if r in ("torso", "neck", "tail", "handle"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s if r == "neck" else z; t = interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z) * (r != "handle")
            if r == "handle" and v > .3 and (i if face in ("top", "bottom") else j) % 2 == 0: return mul(mix(self.ramp[2], self.BONE[self.v], .32), 1)       # bone tendons
            return T(t)
        if r == "leg":
            out = nr[0] * side; hi = y > 11; v = max(.4, min(1, y / 27)); return T((interp(self.TONE, v) if hi else 3.0) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 and face not in ("top", "bottom") else 0) - (1.3 if hi and out > -.5 and rnd(math.floor(z / 4), math.floor(y / 4), 6) > .6 and z % 4 < 2 and y % 4 < 2 else 0) * -1, .5 if hi else .3)
        if r == "foot": return T(3.2 if j else 2.2, .5)
        if r == "hoof": return mul((126, 112, 92), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "tongue": return TONGUE
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((82, 70, 58), 1.14 if face == "top" else .8 if j == rh - 1 else 1)
        if r == "jaw": return MOUTH if face == "top" else T(4.8, .3)
        if r == "lid": return mul(self.ramp[1], .95)
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j in (2, 3) and a in (1, 2): return mul(self.ramp[0], .4)                 # nostril on the side
            if sf and j == rh - 1: return mul(self.ramp[0], .7)
            return T(2.8 if j > 1 else 2, .4)
        if key == "skull" and sf:
            E = {(2, 2): (16, 11, 10), (3, 2): self.eye, (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .78)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 4 and 2 <= j <= 4: return mul(self.ramp[0], .95)
            return T(2 if j < 2 else 3 if j < 6 else 4.6, .4)
        return T(1.6 if face == "top" else 5 if face == "bottom" else 2.6, .4)
