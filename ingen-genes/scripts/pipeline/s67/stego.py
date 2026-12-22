"""InGen Genes 2.0.67 - Stegosaurus. Few sharp blocks.
Identity: arched back highest at the hips with two ALTERNATING rows of kite-shaped plates.
Small details: tiny low narrow head with a beak, throat armoured with little bones, four tail spikes out and back, fore legs half as long as hind legs, three hind toes.
Male plates wide and oval, female plates narrow, tall and pointed (Saitta 2015, disputed). pm_ / pf_ cubes belong to one sex."""
from kit67 import *
from skin import *
SP, HIP, SCALE, QUAD = "stegosaurus", 32.5, 1.0, True
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -34
FY = [17.4]
ST = dict(t4=(-70, 37.5, 1.4, 1.6, 1.3), t3=(-48, 36.8, 3.2, 3.8, 3.0), t2=(-29, 35.6, 5.8, 7.6, 5.0), t1=(-12, 33.8, 9.6, 12.6, 8.0),
          h1=(0, 32.5, 12.4, 15.6, 9.6), b1=(14, 29.6, 12.2, 17, 10.4), b2=(27, 25.6, 10.4, 13.6, 8.8), b3=(36, 23.4, 7.8, 10.4, 6.6))
NK = dict(n0=(33, 23.6, 7, 9.4, 6.2), n1=(44, 22.2, 5.2, 6.6, 4.8), n2=(54, 22.6, 4.2, 4.8, 3.8))
PIV = dict(body=(0, 32.5), tail_1=(-11, 33.8), tail_2=(-29, 35.6), tail_3=(-48, 36.8), neck_1=(34, 23.5), neck_2=(44, 22.4), head=(52, 22.8))
# plates: bone, z, height, width (world); sides alternate
PL = [("neck_2", 48, 5, 5), ("neck_1", 41.5, 7, 6), ("neck_1", 35.5, 9, 7), ("body", 29, 12, 9), ("body", 22, 15, 11), ("body", 14.5, 18, 12), ("body", 6.5, 20.5, 13), ("body", -1.5, 21, 13), ("body", -9.5, 19, 12),
      ("tail_1", -17, 16, 11), ("tail_1", -24, 13, 9), ("tail_2", -31, 10.5, 8), ("tail_2", -37.5, 8.5, 7), ("tail_2", -43.5, 6.5, 6), ("tail_3", -49.5, 5, 5)]


def ridge(z):
    """top line of the back: height and slope (degrees, front down = +)"""
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"]]); f = lambda v: interp([(s[0], s[1] + s[2]) for s in q], v)
    return f(z), -math.degrees(math.atan2(f(z + 5) - f(z - 5), 10))


def plates(bone):
    out = []; pz, py = PIV[bone]
    for n, (b, z, h, w) in enumerate(PL):
        if b != bone: continue
        k = 1 if n % 2 else -1; y, a = ridge(z); a *= .8; r = math.radians(a); le = math.radians(9)
        def at(t): return (k * (2.2 + t * math.sin(le)), y - py + t * math.cos(r) - .4, z - pz + t * math.sin(r))
        tag = dict(pl=(z - pz, y - py - .4, r, h, w, n)); rot = (a, 0, k * 9); W = lambda f: max(2, round(w * f)); H = lambda f: max(2, round(h * f)); s = max(2, round(w * .5))
        out.append(box(f"pc_core{n}", (2, H(.74), W(.6)), at(.33 * h), rot, "plate", .06, **tag))
        big = h > 6; out.append(box(f"{'pm' if big else 'pc'}_tip{n}", (2, s, s), at(.70 * h), (a + 45, 0, k * 9), "plate", .16, **tag) if h > 5 else box(f"pc_tip{n}", (2, 2, 2), at(.8 * h), rot, "plate", .11, **tag))
        if h > 6: out.append(box(f"pm_wide{n}", (2, H(.46), W(1.0)), at(.46 * h), rot, "plate", 0, **tag))
        if h > 6: tw = W(.4); out += [box(f"pf_tall{n}", (2, H(.42), tw), at(.80 * h), rot, "plate", .02, **tag), box(f"pf_tip{n}", (2, max(1, round(tw * .71)), max(1, round(tw * .71))), at(1.01 * h), (a + 45, 0, k * 9), "plate", .16, **tag)]
    return out


def build(hip=HIP):
    m = D.Model(SP, 4.3, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.72 if side else .96, wb=.72 if side else .82), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1)), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0)), *plates("body")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + plates("neck_1"))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 0)) + plates("neck_2"))
    bone("head", "neck_2", [
        box("skull", (8, 9, 9), (0, -.4, 3), (0, 0, 0), "skull"), *pair("brow", (1, 1, 5), (3.9, 3.0, 3.4), (0, 0, 0), "brow"), box("crown", (5, 1, 7), (0, 4.2, 2.6), (3, 0, 0), "skull"),
        box("snout", (6, 6, 8), (0, .6, 10.6), (6, 0, 0), "snout"), box("beak", (5, 5, 4), (0, -.3, 15.6), (10, 0, 0), "beak"), box("beaktip", (3, 3, 1), (0, -1.6, 17.8), (10, 0, 0), "beak")], (8, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.15 * k, 1.1, 4.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -2.2, 5), (0, 0, 0), [box("jaw", (5, 3, 9), (0, -1.6, 4.8), (-3, 0, 0), "jaw"), box("jawbeak", (4, 2, 4), (0, -1.0, 10.6), (-6, 0, 0), "beak"), box("tongue", (3, 1, 7), (0, .1, 5), (-3, 0, 0), "tongue")])
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n == 1, o=(0, 3 if n < 3 else 1)) + plates(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)):
        for n, (z, y, L) in enumerate(((-11, .9, 1), (-18.5, .6, 0))):
            m.add(f"spike{n}_{s}", "tail_3", (k * 1.2, y, z), (-14, k * (122 + 14 * n), 0), [
                box(f"sp{n}a_{s}", (3, 3, 6), (0, 0, 3), (0, 0, 0), "spike"), box(f"sp{n}b_{s}", (2, 2, 6), (0, 0, 8.6), (-4, 0, 0), "spike"), box(f"sp{n}c_{s}", (1, 1, 4), (0, .4, 13), (-8, 0, 0), "spike")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 7.6, FY[0], 28), (20, 0, 0), [box(f"{p}_sh", (6, 12, 10), (0, 1.6, 0), (0, 0, 0), "leg"), box(f"{p}_up", (5, 7, 7), (k * .3, -5, .2), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -7.4, 0), (-32, 0, 0), [box(f"{p}_fore", (5, 9, 6), (0, -3.2, .2), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -6.6, .2), (12, 0, 0), [box(f"{p}_palm", (7, 4, 7), (0, -2, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-2.3, 3.7), (.4, 3.8)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.6, hip - 3.2, -2), (-12, 0, 0), [box(f"{p}_th", (8, 18, 15), (k * .2, -3.2, -.2), (4, 0, 0), "leg"), box(f"{p}_kn", (7, 9, 10), (k * .2, -12, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -14.8, 0), (20, 0, 0), [box(f"{p}_calf", (6, 7, 8), (k * .1, -1.8, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (5, 8, 6), (0, -7.4, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-8, 0, 0), [box(f"{p}_sole", (7, 4, 9), (0, -2, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-2.4, 4.7), (0, 5.1), (2.4, 4.7)))]])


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
    RAMP = {("forest", 1): [(50, 50, 34), (70, 70, 44), (91, 91, 56), (112, 110, 68), (138, 134, 88), (178, 168, 120), (204, 194, 148)],
            ("forest", 0): [(62, 62, 46), (80, 80, 58), (98, 98, 72), (114, 113, 84), (134, 132, 102), (166, 160, 128), (188, 182, 150)],
            ("desert", 1): [(110, 72, 36), (146, 100, 50), (178, 128, 66), (204, 154, 84), (220, 178, 112), (236, 208, 156), (244, 224, 184)],
            ("desert", 0): [(122, 100, 74), (144, 121, 90), (164, 140, 106), (181, 157, 122), (198, 176, 142), (218, 200, 168), (230, 215, 188)],
            ("arctic", 1): [(44, 54, 58), (64, 78, 84), (90, 106, 112), (118, 134, 140), (150, 164, 168), (198, 208, 210), (224, 231, 232)],
            ("arctic", 0): [(84, 86, 86), (104, 106, 106), (124, 126, 125), (142, 144, 142), (162, 164, 161), (192, 194, 190), (212, 213, 210)]}
    HEADC = {("forest", 1): ((198, 88, 40), (236, 170, 54)), ("forest", 0): ((116, 108, 76), (164, 124, 62)), ("desert", 1): ((168, 44, 40), (246, 196, 72)), ("desert", 0): ((172, 136, 98), (176, 132, 70)),
             ("arctic", 1): ((40, 142, 146), (240, 190, 80)), ("arctic", 0): ((128, 138, 140), (164, 142, 98))}
    PC = {("forest", 1): ((240, 182, 88), (92, 46, 30)), ("forest", 0): ((150, 142, 104), (84, 80, 56)), ("desert", 1): ((248, 206, 128), (92, 30, 34)), ("desert", 0): ((206, 174, 132), (136, 104, 74)),
          ("arctic", 1): ((232, 242, 240), (30, 66, 78)), ("arctic", 0): ((178, 184, 182), (96, 104, 108))}      # plates: edge, dark

    def marks(self, s, v, x, y, z):
        """pattern of the race (positive = darker)"""
        n = vnoise(x, y, z, 7, 1); m = self.male
        if self.v == "desert":                                                       # narrow bars that run down from between the plates
            return (1.7 if v > .42 and (s + 5 * (n - .5)) % 8 < 3 else 0) if m else (1 if v > .55 and (s + 5 * n) % 8 < 2 else 0)
        if self.v == "arctic":                                                       # dark saddle with pale flecks
            p = 1.8 if v > .64 + .22 * (n - .5) else 0; f = rnd(math.floor(s / 3), math.floor(v * 12), 4) > .86 and v > .5
            return (p if not f else -1) if m else (.9 if v > .7 else 0) - (1 if f else 0)
        w = abs((s + 60) % 15 - 7.5); c = v - .42 - w * .055                         # wedges under the plates
        return (1.7 if c > 0 and c < .34 else 0) if m else (1 if v > .5 and n > .58 else 0)

    def plate(self, c, q, face):
        z0, y0, r, h, w, n = c.pl; dz, dy = -q[2] - z0, -q[1] - y0; k = (self.v, int(self.male)); C1, (edge, dark) = self.ridge, self.PC[k]
        u, t = dz * math.cos(r) - dy * math.sin(r), dz * math.sin(r) + dy * math.cos(r); t /= h; a = abs(u) / (w / 2)
        f = .88 if (math.floor(u + 40) + (math.floor(t * h) // 3)) % 3 == 0 else 1.02           # blood vessel grooves
        lim = 1.0 if self.male else .62 if t < .7 else .44
        if face not in ("east", "west"): return mul(edge if t > .3 else mix(C1, dark, .5), .95)
        rim = t > (.88 if self.male else 1.02) or (a > lim - .24 and t > .28)
        if t < .2: return mul(self.ramp[1], f)
        if self.v == "desert": col = dark if .42 < t < .54 or .7 < t < .8 else C1; col = edge if rim else col                  # two dark bars
        elif self.v == "arctic": col = edge if rim or t > .74 else mix(dark, C1, min(1, t * 1.7))                      # pale tip
        else: col = edge if rim else dark if a < .3 and .34 < t < .7 else C1                                          # dark heart
        return mul(col, f)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if r == "plate": return self.plate(c, q, face)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); s = s if r == "neck" else z
            if r == "neck" and v < .4 and (math.floor(s) // 2 + math.floor((v * 12) if sf else x + 40) // 2) % 2 == 0: return mul(self.ramp[6], 1.0)      # little throat bones
            return T(interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z))
        if r == "leg":
            out = nr[0] * side; v = max(.36, min(1, (y - 4) / 40)); hi = y > 19; return T((interp(self.TONE, v) if hi else 3.0) - (self.marks(z, v, x, y, z) if hi and out > -.5 else 0) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 and face not in ("top", "bottom") else 0), .6 if hi else .3)
        if r == "foot": return T(3.2 if j else 2.2, .5)
        if r == "hoof": return mul((126, 110, 88), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "spike": t = {"a": 0, "b": .4, "c": .8}[key[3]] + .35 * nz; return mul(mix((120, 102, 78), (232, 220, 190), min(1, t)), .88 if math.floor(nz * c.d) % 3 == 2 else 1.03)
        if r == "tongue": return TONGUE
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((78, 68, 56), (1.14 if face == "top" else .8 if j == rh - 1 else 1) * (.9 if key == "beaktip" else 1))
        if r == "jaw": return MOUTH if face == "top" else T(4.8, .3)
        if r == "lid": return mul(self.ramp[1], .95)
        if r == "brow": return mul(self.ridge if self.male else self.ramp[1], 1)
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j == 1 and a == 1: return mul(self.ramp[0], .4)
            if sf and j == rh - 1: return mul(self.ramp[0], .7)
            return T(1.8 if face == "top" else 2.8, .4)
        if key == "skull" and sf:
            E = {(3, 2): (16, 11, 10), (4, 2): self.eye, (3, 3): (16, 11, 10), (4, 3): mul(self.eye, .78)}
            if (a, j) in E: return E[(a, j)]
            if 2 <= a <= 5 and 2 <= j <= 4: return mul(self.ramp[0], .95)
            return T(2 if j < 2 else 3 if j < 5 else 4.6, .4)
        return T(1.6 if face in ("top", "front") else 5 if face == "bottom" else 2.4, .4)
