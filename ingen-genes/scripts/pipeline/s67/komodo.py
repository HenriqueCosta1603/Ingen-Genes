"""InGen Genes 2.0.67 - Komodo dragon (living animal). Few sharp blocks. No subspecies: desert = brown dragon of Komodo and Rinca, forest = yellowish dragon of Flores with pale speckled legs.
Identity: heavy barrel body carried off the ground on thick bowed legs, long neck with loose hanging skin, long flat-topped head with a blunt round snout, whip of a tail as long as the rest.
Small details: yellow forked tongue that flicks out through the closed lips, bony brow, ear hole, five toes with long hooked claws on each foot, low double keel on the tail.
Against the crocodile: no plates, no blade on the tail, no teeth outside, taller legs, smooth beaded skin.
Sexes look almost the same (fact): the male is bigger (in the code) with heavier jowls (pm_); the female is greener with yellow dots on the neck."""
from kit67 import *
from skin import *
SP, HIP, SCALE, SHADOW = "komodo_dragon", 12.0, .3325, .6
SHUT = (0, 0, 0); SHUTX = .45
LABEL = {"desert": "de Komodo e Rinca", "forest": "de Flores"}
ST = dict(q0=(-10, .2, 3.8, 4.0, 4.0), q1=(-2, .3, 4.4, 5.2, 5.6), q2=(11, .0, 4.8, 6.0, 6.6), q3=(20, .6, 4.4, 4.8, 5.0))            # body: (z, y, up, down, half width)
TAILS = ["tail_1", "tail_2", "tail_3", "tail_4"]
TR = [(-14, -11), (-13, -5), (-13, 5), (15, 9)]                                                                                        # length, rest pitch
TS = [(3.7, 3.8, 3.8), (3.2, 3.5, 2.9), (2.6, 2.9, 2.1), (1.9, 2.1, 1.3), (.6, .8, .5)]
NK = [(4.2, 4.8, 4.5), (3.1, 3.5, 3.6)]; NPITCH = -20


def build(hip=HIP):
    y = hip; m = D.Model(SP, .39, shadow=SHADOW)
    sg = lambda key, a, b, **k: loft(key, ST[a][:2], ST[b][:2], ST[a][2:], ST[b][2:], "skin", side=False, **{**dict(wt=.72, wb=.76), **k})
    m.add("body", None, (0, y + .5, 0), (0, 0, 0), [*sg("pelvis", "q0", "q1", o=(1, 1)), *sg("belly", "q1", "q2", o=(1, 1)), *sg("shoulder", "q2", "q3", o=(1, 1)),
        *pair("flank", (3, 6, 15), (5.4, -.6, 6), (0, -3, 0), "skin"), *pair("ribs", (2, 3, 11), (6.2, -2.4, 7), (0, 0, 0), "skin"), *pair("blade", (3, 6, 6), (4.5, .6, 17.4), (0, 8, 0), "skin"), box("spine", (2, 1, 22), (0, 4.9, 5), (0, 0, 0), "keel")])
    m.add("neck_1", "body", (0, .8, 19.5), (NPITCH, 0, 0), [*loft("neck", (-2, 0), (13, 0), *NK, "skin", side=False, wt=.8, wb=.84), *pair("collar", (2, 7, 3), (3.9, -1.0, 2.2), (14, 0, 0), "fold"),
        box("fold1", (7, 3, 3), (0, -4.6, 2.6), (24, 0, 0), "fold"), box("fold2", (6, 3, 3), (0, -4.2, 6.2), (20, 0, 0), "fold"), box("fold3", (5, 2, 3), (0, -3.6, 9.6), (16, 0, 0), "fold")])
    tooth = lambda key, x, z: pair(key, (1, 1, 1), (x, -2.3, z), (0, 0, 0), "tooth", -.12)
    m.add("head", "neck_1", (0, .3, 12.5), (-NPITCH + 2, 0, 0), [
        box("skull", (8, 6, 8), (0, -.4, 2.2), (0, 0, 0), "head"), *pair("pm_jowl", (2, 4, 5), (4.1, -1.7, .8), (0, 0, 0), "head"), *pair("cheek", (1, 3, 5), (4.0, -.9, 2.6), (0, 0, 0), "head"),
        *pair("brow", (2, 1, 5), (3.1, 2.6, 4.6), (7, 5, 0), "brow"), *pair("eye", (1, 2, 2), (3.8, 1.2, 5.0), (0, 0, 0), "eye"),
        box("snout_a", (6, 4, 6), (0, .1, 8.4), (5, 0, 0), "snout"), box("snout_b", (5, 4, 5), (0, -.25, 12.6), (3, 0, 0), "snout"), box("snout_tip", (4, 3, 2), (0, -.6, 15.4), (0, 0, 0), "snout", .1), box("ridge", (3, 1, 7), (0, 2.1, 9), (8, 0, 0), "snout"),
        *tooth("up1", 1.7, 13.9), *tooth("up2", 1.9, 11.8), *tooth("up3", 1.9, 9.7), *tooth("up4", 2.0, 7.8)])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.6 * k, 1.2, 5.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", .06)])
    m.add("jaw", "head", (0, -1.7, 4.6), (0, 0, 0), [box("jaw_a", (6, 2, 6), (0, -1.05, 1.8), (0, 0, 0), "jaw"), box("jaw_b", (5, 2, 7), (0, -1.0, 7.2), (0, 0, 0), "jaw"), box("jaw_tip", (3, 2, 2), (0, -.95, 10.7), (-6, 0, 0), "jaw", .1), box("gular", (4, 2, 6), (0, -1.7, .8), (-10, 0, 0), "jaw")])
    m.add("tongue", "jaw", (0, .1, 2), (0, 0, 0), [box("tongue", (3, 1, 8), (0, .05, 4), (0, 0, 0), "tongue", -.2)])
    par, org = "body", (0, .1, -9)
    for i, n in enumerate(TAILS):
        L = 15 if i == 3 else -TR[i][0]; a, b = TS[i + 1], TS[i]; kl = pair(f"keel{i}", (1, 1, L - 1), ((1.3, .9, .5)[i], (a[0] + b[0]) / 2 - .1, -L / 2), (-math.degrees(math.atan((b[0] - a[0]) / L)), 0, 0), "keel") if i < 3 else []
        m.add(n, par, org, (TR[i][1], 0, 0), loft(f"tl{i}", (-L, 0), (0, 0), a, b, "skin", side=False, o=(0, 1.5), wt=.7, wb=.84) + kl + ([box("whip", (1, 1, 7), (0, .1, -17.6), (-5, 0, 0), "skin")] if i == 3 else []))
        par, org = n, (0, 0, TR[i][0])
    for s, k in (("l", 1), ("r", -1)): leg(m, s, k, y)
    return m


def leg(m, s, k, y):
    a = 40
    m.add(f"f{s}_upper", None, (k * 4.6, y - .4, 16.5), (0, 0, -k * a), [box(f"f{s}_up", (4, 9, 5), (0, -2.8, 0), (0, 0, 0), "limb"), box(f"f{s}_el", (4, 3, 4), (0, -6.4, -.6), (0, 0, 0), "limb", .1)])
    m.add(f"f{s}_lower", f"f{s}_upper", (0, -6.8, 0), (0, 0, k * a), [box(f"f{s}_lo", (4, 6, 4), (0, -2.0, 0), (0, 0, 0), "shin")])
    m.add(f"f{s}_foot", f"f{s}_lower", (0, -5.2, 0), (0, k * 12, 0), [box(f"f{s}_pad", (5, 2, 4), (0, .1, .4), (0, 0, 0), "foot", .05)] + toes(f"f{s}", k, 2.0, (2, 3, 3, 3, 2)))
    m.add(f"b{s}_upper", None, (k * 4.0, y, -4.5), (0, 0, -k * a), [box(f"b{s}_up", (5, 10, 7), (0, -2.8, 0), (0, 0, 0), "limb"), box(f"b{s}_kn", (4, 4, 5), (0, -6.4, .9), (0, 0, 0), "limb", .1)])
    m.add(f"b{s}_lower", f"b{s}_upper", (0, -6.8, 0), (0, 0, k * a), [box(f"b{s}_lo", (4, 7, 5), (0, -2.0, 0), (0, 0, 0), "shin")])
    m.add(f"b{s}_foot", f"b{s}_lower", (0, -5.6, 0), (0, k * 16, 0), [box(f"b{s}_pad", (5, 2, 6), (0, .1, .6), (0, 0, 0), "foot", .05)] + toes(f"b{s}", k, 3.2, (2, 3, 4, 4, 3)))


def toes(key, k, z, Ls):
    """five fingers, each with a hooked claw that touches the ground with its point"""
    o = []
    for i, (x, a, L) in enumerate(zip((-2.3, -1.15, 0, 1.15, 2.3), (-20, -9, 0, 10, 24), Ls)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); p = lambda d: (k * (x + s * d), z + c * d)
        q = p(L / 2 - .4); o.append(box(f"{key}_t{i}", (1, 1, L), (q[0], -.4, q[1]), (0, a * k, 0), "toe", .02 + .03 * i))
        q = p(L + .3); o.append(box(f"{key}_c{i}", (1, 1, 2), (q[0], -.3, q[1]), (18, a * k, 0), "claw", -.16))
    return o


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = min(-p[1] for b in ("fl_foot", "bl_foot") for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def axis(m, body, st, tails, ts, last):
    """(z, y, up, down) along trunk and tail, read from the model itself"""
    R, t = m.world(body); y0 = -t[1]; o = [(s[0], y0 + s[1], s[2], s[3]) for s in st.values()]
    for i, n in enumerate(tails):
        R, t = m.world(n); o.append((-t[2], -t[1], ts[i][0], ts[i][1]))
    e = t + R @ np.array([0, 0, last]); o.append((-e[2], -e[1], *ts[-1][:2])); o.sort(); return o


class Coat(Skin):
    LOW = {"forest": 0, "desert": 0}
    RAMP = {("desert", 1): [(44, 32, 27), (66, 49, 40), (92, 69, 54), (117, 90, 69), (143, 114, 88), (172, 145, 113), (194, 170, 137)], ("desert", 0): [(36, 37, 30), (55, 56, 44), (78, 78, 60), (101, 100, 76), (127, 124, 94), (158, 152, 116), (183, 176, 138)],
            ("forest", 1): [(56, 52, 38), (84, 78, 54), (116, 107, 70), (146, 134, 84), (174, 159, 100), (200, 185, 126), (218, 206, 154)], ("forest", 0): [(50, 52, 40), (75, 77, 56), (103, 104, 72), (130, 129, 87), (157, 153, 104), (188, 181, 130), (210, 203, 156)]}
    HEADC = {("desert", 1): ((117, 90, 69), (176, 116, 48)), ("desert", 0): ((101, 100, 76), (176, 116, 48)), ("forest", 1): ((190, 164, 84), (176, 116, 48)), ("forest", 0): ((172, 156, 88), (176, 116, 48))}

    def __init__(self, m, hip, v, male):
        self.HIP = hip; self.TRUNK = axis(m, "body", ST, TAILS, TS, 20); R, t = m.world("neck_1"); e = t + R @ np.array([0, 0, -13.]); self.NECK = [(-t[2], -t[1], *NK[0][:2]), (-e[2], -e[1], *NK[1][:2])]
        super().__init__(m, hip, v, male)
        if v == "forest": self.hr = [mix(a, mul(b, 1), .55) for a, b in zip(self.ramp, [(80, 66, 34), (112, 93, 46), (148, 124, 60), (182, 156, 78), (206, 182, 100), (222, 202, 130), (232, 216, 158)])]
        else: self.hr = [mix(a, (128, 118, 106), .22) for a in self.ramp]

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 5, 3)
        if v < .3: return 0
        if self.v == "desert": return 1.1 if n > .66 else -.9 if n < .3 else 0                                       # rusty and dark clouds, no clear pattern
        if z < -9: return 1.7 if (z + 2 * n) % 11 < 4 else 0                                                        # broad dark rings on the tail
        return 1.5 if (z + 3 * n) % 8 < 2.6 and n > .42 else -.5 if n < .3 else 0                                    # broken crossbands on the back

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west"); r, key = c.role, c.key; R = self.ramp
        pz = int(nz * c.d); py = min(c.h - 1, int(ny * c.h)); bead = (math.floor(z) + math.floor(y)) % 2

        def T(t, k=.35, ramp=None):
            keep = self.ramp
            if ramp: self.ramp = ramp
            try: return self.tone(t, c, face, i, j, x, y, z, k)
            finally: self.ramp = keep
        if r == "tooth": return (232, 222, 196)
        if r == "claw": return (34, 29, 26) if pz else (58, 50, 43)
        if r == "tongue":
            if face in ("front", "back"): return None
            if sf: return None
            return None if (i != 1 if pz < 5 else i == 1) else (232, 200, 98) if pz < 7 else (214, 172, 78)
        if r == "eye": return ((14, 11, 9) if (pz, py) in ((1, 1), (1, 0)) else self.eye if py else mul(self.eye, .7)) if sf and nr[0] * side > 0 else R[1]
        if r == "lid": return self.hr[2]
        if r == "brow": return T(1.6 if face == "top" else 1.0, .1, self.hr)
        if r in ("snout", "jaw", "head"):
            if r == "jaw" and face == "top" and key != "gular" or r == "snout" and face == "bottom": return (186, 108, 98) if min(nx, 1 - nx) * c.w < 1 else MOUTH
            if r == "jaw": return T(4.8 if ny < .5 or face == "bottom" else 3.9, .2, self.hr)
            if r == "snout":
                if key == "snout_tip" and (sf and (pz, py) == (1, 1) or face == "front" and py == 1 and i in (0, 3)): return mul(R[0], .6)          # nostril
                if sf and j == rh - 1 or face == "front" and j == rh - 1: return mul(self.hr[1], .95)                   # lip line
                return T((2.4 if face == "top" else 3.0) - (.9 if vnoise(x, y, z, 2.6, 5) > .68 else 0), .3, self.hr)
            if key == "skull" and sf and (pz, py) in ((1, 2), (1, 3)): return mul(R[0], .55)                               # ear hole
            return T(2.4, .3, self.hr) if face == "top" else T(5.2, .2, self.hr) if face == "bottom" else T(3.0 if ny > .4 else 4.2, .3, self.hr)
        if r == "keel": return T(1.5 if pz % 2 else 2.4, .1)
        if r == "fold":
            t = 3.4 if face != "bottom" else 4.4
            return T(t - (1.6 if (pz if sf or face == "bottom" else j) % 3 == 0 else 0), .2) if self.male or rnd(i // 1, j, 41 + ord(key[-1])) < .86 else (214, 190, 98)
        if r in ("limb", "shin", "foot", "toe"):
            inner = nr[0] * side < -.6; t = 4.4 if inner else 2.6 if nr[1] > .3 else 3.1
            if r in ("shin", "foot", "toe"):
                t -= .5
                if self.v == "forest" and rnd(math.floor(q[0]), math.floor(q[1]), math.floor(q[2]), 7) > .66: return mix(R[5], (222, 218, 198), .55)          # pale speckles (Riung)
            return T(t + (.5 if bead and vnoise(x, y, z, 3.4, 12) > .5 else 0) - (.8 if rnd(math.floor(q[1] / 2), math.floor(z / 2), 7) > .74 else 0), .3)
        s, v = self.spine(bone, y, z); t = interp([(0, 5.4), (.16, 5.0), (.3, 4.1), (.46, 3.3), (.7, 2.8), (.9, 2.4), (1, 2.2)], v) - self.marks(s, v, x, y, z)
        if nr[1] < -.7: t = 5.2 - (.7 if math.floor(z) % 3 == 0 else 0)
        elif sf or nr[1] > .5: t += (.45 if bead else -.2) if vnoise(x, y, z, 3.4, 12) > .5 else 0                                                                 # beaded skin
        if bone == "neck_1":
            if sf and (math.floor(s) + math.floor((1 - v) * 3)) % 4 == 0: t -= 1.2                                        # wrinkles on the neck
            if not self.male and rnd(math.floor(s), math.floor(y), side, 5) > .88: return (206, 182, 92)
        return T(t, .3)


Coat.RAMP = dict(Coat.RAMP)
GAIT = {"walk": (.50, .61, .62, 2.4, .3, 6, 8), "run": (.30, 1.8, .40, 2.8, .9, 8, 12)}
TIP = {"f": 5.0, "b": 7.2}; DROP = {"walk": 1.0, "run": 1.4}


def poses(B):
    sn, keys = B.sn, B.keys; OUT = 6.2

    def idle(t):                                                                                                    # smells the air: tongue out while the head sweeps
        yaw, up = keys([(0, 0, 0), (.08, 16, -4), (.30, 16, -4), (.42, -16, 2), (.64, -16, 2), (.74, 0, -6), (.88, 0, -6), (1, 0, 0)], t); br = sn(2 * t, .5)
        g, = keys([(0, 0), (.12, 0), (.14, 1), (.165, .35), (.19, 1), (.22, 0), (.47, 0), (.49, 1), (.515, .35), (.54, 1), (.57, 0), (.78, 0), (.80, 1), (.83, 0), (1, 0)], t)
        rot = {"body": [0, 0, 0], "neck_1": [up + br, yaw * .7, 0], "head": [-up * .5 + sn(8 * t, 2 * g), yaw * .6, 0], "jaw": [3 * g, 0, 0], "tongue": [sn(24 * t, 7 * g), 0, 0]}; pos = {"root": [0, -.3 + .3 * br, 0], "tongue": [0, 0, -OUT * g]}
        for i, b in enumerate(TAILS): rot[b] = [0, sn(t, (3, 5, 8, 11)[i], -.1 * i), 0]
        return B.solve(rot, pos)

    def attack(t):                                                                                                  # crouch, lunge, bite, then pull back and tear
        o, f, tear = keys([(0, 0, 0, 0), (.28, .9, -1.6, 0), (.44, .3, 3.6, 0), (.52, 0, 3.6, .3), (.72, 0, 1.5, 1), (.86, 0, .4, .6), (1, 0, 0, 0)], t); w = math.sin(t * 34) * tear * 13
        rot = {"body": [-4 * o + 3 * tear, 0, 0], "neck_1": [-12 * o + 12 * tear, w * .7, 0], "head": [-16 * o + 2 * tear, w, w], "jaw": [38 * o, 0, 0], "tongue": [0, 0, 0]}; pos = {"root": [0, -1.0 * max(o, tear), -f], "tongue": [0, 0, 0]}
        for i, b in enumerate(TAILS): rot[b] = [4 * o if i == 0 else 0, -w * .5 * (i + 1) / 3, 0]
        return B.solve(rot, pos)

    def sleep(t):                                                                                                   # belly and chin on the ground, tail around
        br = sn(t, .15); rot = {"body": [0, 0, 0], "neck_1": [0, -9, 0], "head": [0, -12, 0], "jaw": [0, 0, 0], "tongue": [0, 0, 0]}; pos = {"root": [0, SINK + br, 0], "tongue": [0, 0, 0]}
        for i, b in enumerate(TAILS): rot[b] = [0, (-8, -16, -22, -26)[i], 0]
        B.laytail(rot, pos, [TS[i + 1][1] + (.45, .5, .8, .9)[i] for i in range(4)], 20.5); rot["neck_1"][0] = 27; B.lay(rot, pos, "head", ["head", "jaw"], .3)
        return B.solve(rot, pos, {q + s: (3.6, .1, -2.5 if q == "b" else 1.5, 0, 24) for q in "fb" for s in "lr"})
    SINK = -(B.low({}, {}, ["body"]) - .3)
    return {"idle": B.bake(8.0, idle, 96), "attack": B.bake(.7, attack, 21, False), "sleep": B.bake(4.0, sleep, 8)}
