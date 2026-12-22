"""InGen Genes 2.0.67 - Spinosaurus aegyptiacus. Few sharp blocks.
Identity: a tall arched sail over the back and a deep paddle fin on the tail.
Small details: long low crocodile snout, narrow in the middle and wide at the tip, nostrils far back, small crest before the eyes, cone teeth;
short legs with four long flat toes, strong arms with a huge thumb claw.
Against the Baryonyx: sail, paddle tail, short legs, twice the bulk."""
from kit67 import *
from skin import *
import allo as AL
SP, HIP, SCALE, SHADOW = "spinosaurus", 33.0, 1.1, 1.8
SHUT = (0, -2.1, 0)
# (z, y, up, down, half width)
ST = dict(t6=(-112, 34.4, 1.6, 1.6, 1.2), t5=(-97, 34.4, 2.6, 2.8, 1.9), t4=(-77, 34.4, 3.8, 4.4, 2.8), t3=(-53, 34.2, 5.6, 6.8, 4.4), t2=(-30, 34, 7.6, 9.0, 6.6), t1=(-10, 33.6, 9.4, 10.6, 8.4),
          h1=(8, 33, 10, 11.4, 8.8), b1=(24, 33, 10.4, 13.6, 9.8), b2=(39, 34, 10, 13, 9.4), b3=(51, 35.6, 8.2, 9.0, 7.2))
NK = dict(n0=(44, 35.5, 9, 11.5, 7.8), n1=(54.5, 43, 6.8, 7.8, 5.6), n2=(64, 49.6, 5.4, 6.2, 4.4))
PIV = dict(body=(0, 33), tail_1=(-9, 34), tail_2=(-30, 34.4), tail_3=(-53, 34.4), tail_4=(-77, 34.4), neck_1=(46, 38), neck_2=(54, 43.6), head=(63, 49.2))
SAIL = (5, 9, 14, 18, 21, 23, 24, 23, 21, 17, 12, 6)                       # one panel per 5 px, from the hip to the shoulder


def build(hip=HIP):
    m = D.Model(SP, 4.2, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.98, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    def fin(key, panels, low=False):                                                   # (z, depth, start, height)
        return [box(f"{key}{i}", (2, h, d), (0, y - h / 2 if low else y + h / 2, z), (0, 0, 0), "keel" if low else "fin") for i, (z, d, y, h) in enumerate(panels)]
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("spine", (6, 3, 54), (0, 9.7, 18), (0, 0, 0), "torso"), *pair("shoulder", (3, 10, 9), (8.6, -4.6, 41), (-18, 6, 0), "torso"),
        *[box(f"sail{i}", (2, h + 2, 5), (0, 8.5 + (h + 2) / 2, -10.5 + 5 * i), (0, 0, 0), "sail") for i, h in enumerate(SAIL)],
        *[box(f"pm_sail{i}", (2, 3, 5), (0, 8.5 + SAIL[i] + 3.5, -10.5 + 5 * i), (0, 0, 0), "sail") for i in range(3, 9)]])      # taller in the male
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.5, 0), ob=4))
    head(m)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)), *fin("fin1", [(-4.5, 9, 7, 5), (-15, 12, 6, 6)])])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)), *fin("fin2", [(-3.5, 13, 5, 9), (-16.5, 13, 4, 12)]), *fin("keel2", [(-16.5, 13, -6, 4)], True)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *fin("fin3", [(-4, 16, 3, 14), (-18, 12, 3, 13)]), *fin("keel3", [(-4, 16, -4, 7), (-18, 12, -3, 7)], True)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("tail5", (2, 3, 16), (0, .1, -27.5), (0, 0, 0), "tail", -.05),
                              *fin("fin4", [(-3, 14, 2, 12), (-15, 10, 1, 10), (-24, 8, 1, 7)]), *fin("keel4", [(-3, 14, -2, 6), (-15, 10, -1, 5)], True)])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 8.8, -6, 42), (24, 0, k * 6), [box(f"{s}_upper", (5, 12, 6), (k * .4, -4, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (k * .6, -9, 0), (-78, 0, 0), [box(f"{s}_lower", (4, 10, 5), (0, -4, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -8.4, 0), (26, 0, 0), [
            box(f"{s}_palm", (5, 3, 4), (0, -1, 0), (0, 0, 0), "arm"),
            box(f"{s}_f1", (2, 3, 2), (-k * 2.2, -2.8, 1.0), (-18, 0, -k * 10), "arm"), box(f"{s}_f2", (1, 3, 2), (k * .3, -3.6, .4), (-6, 0, 0), "arm"), box(f"{s}_f3", (1, 3, 1), (k * 2, -3.4, -.4), (4, 0, k * 6), "arm"),
            box(f"{s}_c1", (1, 6, 2), (-k * 2.6, -6.2, 1.6), (22, 0, 0), "claw"), box(f"{s}_c2", (1, 4, 1), (k * .3, -6.4, .2), (22, 0, 0), "claw"), box(f"{s}_c3", (1, 3, 1), (k * 2.3, -5.8, -.6), (24, 0, 0), "claw")])
        leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -3.6"""
    m.add("head", "neck_2", (0, 4.6, 6.5), (0, 0, 0), [
        box("skull", (9, 9, 9), (0, .6, 4.0), (0, 0, 0), "skull"),
        box("occiput", (7, 8, 5), (0, .9, -1.2), (-24, 0, 0), "skull"),
        *pair("brow", (2, 2, 6), (4.0, 4.3, 5.7), (3, 0, 0), "brow"),
        box("snout", (7, 7, 8), (0, -.1, 11.6), (6, 0, 0), "snout"),
        box("snoutmid", (5, 5, 10), (0, -1.2, 19.4), (3, 0, 0), "snout"),                    # pinched in the middle
        box("rosette", (6, 5, 6), (0, -1.9, 26.2), (4, 0, 0), "snout"),                       # wide tip that hooks down
        box("crest", (2, 3, 7), (0, 4.4, 10.0), (6, 0, 0), "nasal"), box("pm_crest", (2, 2, 4), (0, 6.6, 9.2), (6, 0, 0), "nasal"),
        box("masseter", (8, 4, 8), (0, -5.0, 3.0), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(((9.6, 1, 2.9), (11.8, 2, 2.9), (14.2, 2, 2.9), (16.8, 2, 1.9), (19.2, 1, 1.9), (24.2, 3, 2.4), (26.2, 3, 2.4), (28.2, 2, 2.4))) for c in pair(f"tooth{i}", (1, n, 1), (x, -3.1 - n / 2 - (z > 22) * .8, z), (0, 0, 0), "tooth", -.08)]])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_lid", "head", (4.2 * k, 4.3, 6.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -3.4, 1.2), (0, 0, 0), [
        box("jaw", (6, 3, 9), (0, -1.8, 8.6), (-1, 0, 0), "jaw"), box("jawfront", (4, 3, 9), (0, -1.6, 17.2), (0, 0, 0), "jaw"), box("chin", (5, 2, 6), (0, -2.0, 24.4), (0, 0, 0), "jaw"),
        box("tongue", (3, 1, 11), (0, .1, 12), (0, 0, 0), "tongue"),
        *pair("ltooth1", (1, 2, 1), (1.9, .2, 12), (0, 0, 0), "tooth"), *pair("ltooth2", (1, 2, 1), (1.6, .2, 19.6), (0, 0, 0), "tooth"), *pair("ltooth3", (1, 3, 1), (1.9, -.3, 21.6), (0, 0, 0), "tooth")])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 8, hip, 0), (-38, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -5), (6.4, 7.4, 3.6), (7.8, 8.0, 4.4), "thigh", o=(0, 1), wt=.94, wb=.84, xc=(-k * .8, k * .5), **q),
        *loft(f"{s}_th2", (0, -5), (0, -14), (7.8, 7.8, 4.2), (4.4, 4.4, 3.4), "thigh", o=(1, 1), wt=.96, wb=.84, xc=(k * .5, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -14, 0), (68, 0, 0), [
        box(f"{s}_calf", (6, 9, 8), (k * .2, -2.4, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (5, 9, 5), (k * .2, -8.4, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -12, 0), (-50, 0, 0), [box(f"{s}_meta", (5, 8, 5), (k * .1, -3.4, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (8, 2, 5), (0, -1.0, .4), (0, 0, 0), "foot"), box(f"{s}_web", (9, 1, 5), (0, -1.4, 4.6), (0, 0, 0), "web")]
    for n, x, yaw, L in (("3", k * .6, 0, 11), ("2", -k * 2.2, 18, 9), ("4", k * 3.0, -18, 10), ("1", -k * 3.6, 46, 6)):      # four toes on the ground
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 1, 4), o + d * (L + 1.4) + (0, -1.4, 0), (0, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.2, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(AL.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(20, 34, 38), (32, 54, 58), (46, 76, 78), (64, 98, 96), (96, 126, 114), (158, 164, 136), (204, 198, 166)],
            ("forest", 0): [(44, 52, 48), (60, 70, 63), (77, 88, 78), (95, 106, 93), (120, 128, 112), (156, 157, 136), (188, 184, 160)],
            ("desert", 1): [(92, 58, 34), (134, 90, 50), (170, 120, 70), (198, 150, 92), (218, 180, 124), (234, 210, 164), (246, 232, 198)],
            ("desert", 0): [(116, 92, 66), (142, 116, 84), (162, 135, 101), (179, 153, 118), (196, 173, 139), (213, 195, 164), (227, 214, 189)],
            ("arctic", 1): [(38, 46, 62), (62, 74, 94), (90, 106, 126), (120, 138, 156), (156, 172, 184), (204, 212, 216), (234, 238, 238)],
            ("arctic", 0): [(82, 88, 96), (103, 110, 118), (123, 130, 137), (143, 149, 154), (168, 172, 175), (197, 199, 199), (219, 220, 218)]}
    HEADC = {("forest", 1): ((200, 58, 32), (246, 194, 50)), ("forest", 0): ((112, 104, 78), (184, 148, 68)), ("desert", 1): ((30, 132, 138), (250, 206, 60)),
             ("desert", 0): ((154, 118, 84), (196, 152, 74)), ("arctic", 1): ((226, 150, 44), (244, 170, 60)), ("arctic", 0): ((126, 132, 142), (172, 154, 104))}
    EDGE = {("forest", 1): (240, 156, 56), ("desert", 1): (236, 206, 130), ("arctic", 1): (250, 214, 120)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 7, 1); m = self.male
        if self.v == "forest":                                                       # male: crocodile saddles; female: dull blotches
            if m: return 1.8 if v > .4 and (q + 6 * (n - .5)) % 16 < 7 * min(1, max(0, (v - .36) / .3)) else 0
            return 1.2 if v > .34 and vnoise(x, y, z, 6, 5) > .6 else 0
        if self.v == "desert":                                                       # male: two stripes along the flank, broken; female: spots in the same place
            if m: return 2.0 if v > .88 or (.60 < v + .08 * (n - .5) < .72 and q % 14 < 11) else 0
            return 1.4 if .4 < v < .8 and vnoise(x, y, z, 4, 5) > .64 else 0
        if m: return (1.8 if v + .2 * (n - .5) > .72 else 0) or (-1.0 if .42 < v < .7 and vnoise(x, y, z, 4, 5) > .66 else 0)      # dark back, pale flecks under it like light through water
        return 1.2 if v > .62 and (q + 6 * n) % 12 < 5 else 0

    def fan(self, f, line, z, y):
        """sail and fin: body colour at the root, display colour above it, pale rim; the spines show as darker lines"""
        r = self.ramp
        if self.male:
            bar = (math.floor(z + y * .35) // 3) % 5 == 0
            col = r[2] if f < .14 else mix(r[2], self.ridge, .5) if f < .28 else self.ridge if f < .86 else self.EDGE[(self.v, 1)]
            if .28 <= f < .86 and bar: col = mix(col, r[0], .45)
        else:
            col = r[2] if f < .3 else mix(r[2], self.ridge, .6) if f < .88 else r[4]
            if f > .3 and (math.floor(z) // 4) % 3 == 0: col = mix(col, r[1], .5)
        return mul(col, .80 if line else 1.0)

    def texel(self, bone, c, face, i, j, rw, rh):
        role = c.role
        if role in ("sail", "fin", "keel"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); a = i if x > 0 else rw - 1 - i
            if role == "sail":
                k = min(11, max(0, int((z + 13) // 5))); top = 43 + SAIL[k] + (3 if self.male and 3 <= k < 9 else 0); f = 1 - (top - y) / 24 if top - y < 4 else min(.85, (y - 43) / 22)
                return self.fan(max(0, f), a == 2 or face in ("north", "south"), z, y)
            f = (ny if role == "keel" else 1 - ny); f = .9 if (j < 2 if role == "fin" else j >= rh - 2) else min(.85, .1 + f)
            return self.fan(f, i % 5 == 2, z, y)
        if role == "web": return mul(mix(self.ramp[2], self.ridge, .25 if self.male else 0), .9)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        if key == "snout" and sf and a == 3 and j == 2: return mul(self.ramp[0], .45)                       # nostril far back
        if key == "skull" and sf and j >= 5 and not (a <= 4 and j <= 4): return T(3.0 if j < 7 else 4.4, .4) if not (self.male and j in (5, 6) and a <= 6) else mul(mix(self.ramp[3], self.ridge, .6), 1.0)
        if key in ("snoutmid", "rosette") and sf and j < rh - 1: return T(2.0 if j == 0 else 3.0 if j < 3 else 4.0, .5)
        return super().head(c, face, i, j, rw, rh, q, nr, x, y, z, side, T)
