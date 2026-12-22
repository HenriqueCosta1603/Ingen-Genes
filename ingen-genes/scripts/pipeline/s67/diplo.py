"""InGen Genes 2.0.67 - Diplodocus. Few sharp blocks.
Identity: the long low suspension bridge: hips higher than the shoulders, neck held forward, half the animal is tail ending in a thin whip.
Small details: one row of narrow horn spines along the back line, small horse-like head with a square muzzle and peg teeth only in front, one thumb claw.
Against the Brachiosaurus: legs longer than arms, no nose arch, slim body, low neck, whip.
Male: taller coloured spines and a banded whip (hypothesis). pm_/pf_ cubes belong to one sex."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD = "diplodocus", 40.4, 1.2, True
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20
FY = [31.0]
ST = dict(t7=(-150, 45, .5, .5, .5), t6=(-121, 42, 1.0, 1.0, 1.0), t5=(-97, 40.4, 1.9, 2.1, 1.7), t4=(-75, 39.6, 3.4, 3.8, 3.0), t3=(-53, 39.4, 5.4, 6.2, 4.8), t2=(-32, 39.8, 8, 9.6, 7.4), t1=(-11, 40.6, 10.8, 13, 10.4),
          h1=(7, 40.4, 11.6, 15.4, 12.4), b1=(25, 38.6, 11, 16.6, 12.8), b2=(39, 37, 9.4, 14.4, 10.6), b3=(46, 37, 7.8, 10.6, 8))
NK = dict(n0=(41, 37.4, 8.4, 11.4, 7.8), n1=(56, 44.6, 6, 7.6, 5.8), n2=(71, 50.6, 5, 6, 4.8), n3=(87, 56.6, 4.2, 5, 4.0), n4=(102, 62, 3.5, 4, 3.4), n5=(115, 66.4, 3.0, 3.4, 3.0))
PIV = dict(body=(0, 40.4), tail_1=(-11, 41.2), tail_2=(-32, 40.2), tail_3=(-53, 39.6), tail_4=(-75, 39.6), tail_5=(-97, 40.4), tail_6=(-121, 42), neck_1=(43, 39), neck_2=(56, 44.8), neck_3=(71, 50.6), neck_4=(87, 56.6), neck_5=(102, 62), head=(114.4, 66.2))


def build(hip=HIP):
    m = D.Model(SP, 5.6, shadow=2.4); S = {**ST, **NK}

    def spines(bone, a, b, ts, h=2, top=3):
        """narrow horn spines standing on the back line, leaning backwards; the male wears a longer tip"""
        pz, py = PIV[bone]; A, B = np.array(S[a]), np.array(S[b]); d = (B - A)[:2] / np.linalg.norm((B - A)[:2]); U = np.array([-d[1], d[0]]); an = -math.degrees(math.atan2(d[1], d[0])); out = []
        for i, t in enumerate(ts):
            p = A + (B - A) * t; q = p[:2] + U * (p[2] + h / 2 - .7) - (pz, py); g = q + U * (h / 2 + top / 2 - .4) - d * (.6 + top * .22)
            out.append(box(f"{bone}{a}_sp{i}", (1, h, 3), (0, q[1], q[0]), (an - 14, 0, 0), "spine"))
            if top: out.append(box(f"pm_{bone}{a}_sp{i}", (1, top, 2), (0, g[1], g[0]), (an - 24, 0, 0), "spine"))
        return out

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0)), *spines("body", "t1", "h1", (.2, .8), 2, 4), *spines("body", "h1", "b1", (.5,), 2, 4), *spines("body", "b1", "b2", (.1, .8), 2, 3)])
    for i in range(5): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 1, o=(0 if not i else 1.4, 1), ob=9 if not i else 2, ot=0 if not i else 2.4), *spines(f"neck_{i + 1}", f"n{i}", f"n{i + 1}", (.35, .85) if i else (.75,), 2, 3 if i < 3 else 2)])
    bone("head", "neck_5", [
        box("skull", (8, 8, 8), (0, .6, 2.4), (0, 0, 0), "skull"), box("occiput", (6, 6, 3), (0, 0, -2.2), (-18, 0, 0), "skull"), box("cheek", (7, 3, 7), (0, -4.2, 1.7), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 4), (3.9, 3.6, 3.2), (4, 0, 0), "brow"),
        box("forehead", (5, 4, 9), (0, 1.4, 8.2), (24, 0, 0), "nose"), box("snout", (6, 6, 6), (0, -1.0, 8.6), (6, 0, 0), "snout"), box("muzzle", (7, 5, 5), (0, -2.0, 13.4), (6, 0, 0), "muzzle"),
        box("pegs", (6, 1, 1), (0, -4.8, 15.5), (6, 0, 0), "peg", -.05)], (22, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.15 * k, 1.6, 2.9), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -3.4, 4.4), (0, 0, 0), [box("jaw", (6, 3, 7), (0, -1.3, 3.4), (6, 0, 0), "jaw"), box("jawfront", (6, 2, 5), (0, -1.7, 8.6), (4, 0, 0), "jaw"), box("tongue", (3, 1, 7), (0, -.4, 5), (6, 0, 0), "tongue")])
    for i in range(1, 6): bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", f"t{i + 1}", f"t{i}", "tail", i < 3, o=(0, 3 if i < 4 else 2)), *spines(f"tail_{i}", f"t{i + 1}", f"t{i}", (.9, .55, .2) if i < 5 else (.7,), 2, (4, 3, 2, 2, 0)[i - 1])])
    bone("tail_6", "tail_5", [box("whip1", (2, 2, 14), (0, .7, -6), (5.9, 0, 0), "whip", -.1), box("whip2", (1, 1, 18), (0, 2.2, -21.4), (5.9, 0, 0), "whip")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 10.2, FY[0], 34), (6, 0, 0), [box(f"{p}_sh", (9, 20, 13), (k * .2, -4.6, 0), (0, 0, k * -3), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -13.6, 0), (-10, 0, 0), [box(f"{p}_fore", (8, 15, 9), (0, -6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12.4, 0), (4, 0, 0), [box(f"{p}_hand", (9, 6, 9), (0, -2.6, .2), (0, 0, 0), "foot"), box(f"{p}_thumb", (2, 2, 5), (-k * 4.4, -4.2, 4), (12, k * 18, 0), "hoof"),
        *[box(f"{p}_nail{i}", (3, 2, 2), (x, -4.7, 4.2), (0, 0, 0), "hoof") for i, x in enumerate((-2.4, 2.4))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 9.8, hip - 3, -2), (-8, 0, 0), [box(f"{p}_th", (11, 21, 18), (k * .5, -3.4, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (10, 9, 13), (k * .1, -14.4, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -18, 0), (13, 0, 0), [box(f"{p}_shank", (9, 16, 11), (0, -6.8, 0), (0, 0, 0), "leg")])
    c = [box(f"{p}_sole", (11, 6, 12), (0, -3, .4), (0, 0, 0), "foot")]
    for i, (x, yaw, L) in enumerate(((-3.8, 6, 4), (0, -4, 4), (3.8, -14, 3))):
        c.append(box(f"{p}_claw{i}", (3, 2, L), (x * k, -4.9, 6.8), (8, k * yaw, 0), "hoof"))
    m.add(f"{p}_foot", f"{p}_lower", (0, -14.4, 0), (-5, 0, 0), c)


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
    RAMP = {("forest", 1): [(46, 33, 34), (70, 50, 46), (100, 73, 60), (128, 96, 76), (156, 122, 96), (204, 180, 146), (226, 208, 178)],
            ("forest", 0): [(70, 61, 55), (90, 79, 70), (110, 98, 87), (127, 114, 101), (146, 133, 118), (180, 166, 146), (202, 189, 168)],
            ("desert", 1): [(98, 74, 40), (138, 106, 54), (180, 144, 76), (206, 170, 98), (222, 190, 124), (240, 220, 172), (247, 233, 198)],
            ("desert", 0): [(128, 112, 84), (148, 131, 100), (168, 150, 118), (184, 166, 134), (200, 183, 152), (221, 207, 180), (232, 221, 199)],
            ("arctic", 1): [(58, 74, 86), (84, 104, 118), (116, 138, 151), (145, 166, 177), (174, 192, 200), (214, 224, 227), (234, 240, 241)],
            ("arctic", 0): [(96, 100, 102), (117, 121, 123), (138, 142, 143), (156, 159, 160), (175, 178, 178), (203, 205, 204), (221, 223, 221)]}
    HEADC = {("forest", 1): ((46, 158, 132), (238, 180, 60)), ("forest", 0): ((104, 92, 80), (160, 120, 66)), ("desert", 1): ((196, 62, 44), (248, 200, 76)), ("desert", 0): ((150, 132, 102), (172, 130, 72)),
             ("arctic", 1): ((112, 82, 178), (240, 192, 88)), ("arctic", 0): ((122, 126, 130), (160, 140, 100))}
    TONE = [(0, 6), (.14, 5.6), (.22, 4.6), (.30, 3.6), (.42, 3.0), (.70, 2.7), (.82, 2.0), (.93, 1.4), (1, 1.2)]

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 7, 1); m = self.male; b = vnoise(x, y, z, 6, 5)                 # mottled skin, never plain
        if self.v == "desert": return (1.7 if v > .40 and (math.floor(s) + 6 * (n - .5) + (1 - v) * 5) % 13 < (5 if v > .62 else 2.6) else 0) if m else (1 if v > .5 and b > .6 else 0)
        if self.v == "arctic": return (1.7 if v > .80 + .2 * (n - .5) or v > .36 and b > .66 else 0) if m else (1 if v > .78 + .2 * (n - .5) else 0)
        return (1.7 if v > .34 and b > .57 else 0) if m else (1 if v > .42 and b > .62 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "spine": return mul(self.ridge, (1.2 if key.startswith("pm_") and j == 0 or face == "top" else 1) * (.84 if j == rh - 1 else 1))
        if r == "whip": return mul(self.ridge, .95) if self.male and math.floor(-z) % 8 < 4 else T(2, .2)
        if r == "peg": return (226, 216, 190) if i % 2 == 0 else (120, 96, 80)
        if r == "nose": return T(2 if face == "top" else 2.6, .3)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s if r == "neck" else z
            if r == "torso" and z > 35 and abs(x) > 5 and v < .5: return T(3, .3)                    # hollow between arm and neck: skin colour, not belly
            if v < .5 and (face == "top" or bone in ("neck_1", "body") and face in ("front", "back", "north", "south") and z > 35): v = .42      # plate rims: no white lines
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z))
        if r == "leg":
            out = nr[0] * side; hi = y > 24; v = max(.38, min(.8, y / 50))
            return T(round(interp(self.TONE, v) - (self.marks(z, v + .1, x, y, z) if out > -.5 and bone[0] == "b" and y > 26 else 0) if hi else 3) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 and face not in ("top", "bottom") else 0), .2 if hi else .15)
        if r == "foot": return T(3, .2)
        if r == "hoof": return mul((104, 92, 78), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "tongue": return TONGUE
        if r == "jaw": return MOUTH if face == "top" else T(5, .1)
        if r == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 else T(5, .1)
        if r in ("lid", "brow"): return mul(self.ramp[1], .95)
        if r in ("snout", "muzzle"):
            if face == "bottom": return MOUTH
            if r == "muzzle" and sf and j in (0, 1) and a in (2, 3): return mul(self.ramp[0], .55)      # nostril near the front
            if j == rh - 1 and face != "top": return mul(self.ramp[0], .7)
            return T(2.4 if face == "top" or j < 2 else 3, .3)
        if key == "skull" and sf:
            E = {(2, 2): (16, 11, 10), (3, 2): self.eye, (4, 2): mul(self.eye, 1.05), (2, 3): (16, 11, 10), (3, 3): mul(self.eye, .8), (4, 3): mul(self.eye, .76)}
            if (a, j) in E: return E[(a, j)]
            if 1 <= a <= 5 and 1 <= j <= 3 or 2 <= a <= 4 and j == 4: return mul(self.ramp[0], .95)
            if a > 5 and 2 <= j <= 2: return mix(self.ridge, self.ramp[3], .2 if self.male else .7)                  # stripe behind the eye in the crest colour
            return T(2 if j < 2 else 3 if j < 6 else 5, .15)
        return T(2 if face == "top" else 5 if face == "bottom" else 2.6, .4)
