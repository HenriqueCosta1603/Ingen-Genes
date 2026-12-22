"""InGen Genes 2.0.67 - giant tortoise (living animal). Few sharp blocks. Two real kinds: forest = Aldabra (dark grey dome), desert = Galapagos saddleback (brown, front of the shell raised like a saddle).
Identity: a shell built of separate horny plates (5 on the back, 4 on each side, a ring of small ones round the edge) with the dark seam showing between them.
Small details: Aldabra has the small plate above the neck and Galapagos has not (fact), 5 nails in front and 4 behind, big raised scales on the forelegs, hooked beak, wrinkled neck.
vd_ cubes = dome only, vs_ = saddle only; pm_ long tail of the male, pf_ short tail of the female."""
from kit67 import *
from skin import *
SP, HIP, SCALE, SHADOW = "giant_tortoise", 9.0, .5692, .6
SHUT = (0, 0, 0); SHUTX = .45
LABEL = {"forest": "de Aldabra", "desert": "de Galápagos"}
TAILS = ["tail_1"]
sp = lambda v, p: math.copysign(abs(v) ** p, v)
Y0 = -2.0


def half(kind, z):
    """half width and height of the shell at z"""
    if kind == "vd": f = max(0, 1 - abs(z / 13.2) ** 2.7) ** (1 / 2.7); return 10.8 * f, 11.4 * f
    f = max(0, 1 - max(0, -z / 13) ** 2.6) ** (1 / 2.6); return (9.8 - max(0, z) * .16) * f, (8.6 + .28 * z) * f


def surf(kind, z, b):
    w, h = half(kind, z); return np.array([w * sp(math.sin(b), .8), Y0 + h * sp(math.cos(b), .8), z])


def plate(key, kind, z, b, size, lift=0., role="scute"):
    e = .02; b = math.radians(b); p = surf(kind, z, b); dz = surf(kind, z + e, b) - surf(kind, z - e, b); db = surf(kind, z, b + e) - surf(kind, z, b - e)
    Z = dz / np.linalg.norm(dz); N = np.cross(db, dz) ; N /= np.linalg.norm(N); N = N if N @ (p - np.array([0, Y0, 0])) > 0 else -N; X = np.cross(N, Z)
    return box(key, size, p + N * (lift - size[1] / 2), euler(np.column_stack([X, N, Z])), role)


def rim(key, phi, L, W, y, size, tilt=22, role="rim"):
    a = math.radians(phi); q = lambda a: np.array([W * sp(math.sin(a), .72), y, L * sp(math.cos(a), .72)]); p = q(a); t = q(a + .02) - q(a - .02); t /= np.linalg.norm(t)
    n = np.cross(t, [0, 1, 0]); n = n if n @ (p - [0, y, 0]) > 0 else -n; c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); N = c * n + s * np.array([0, 1, 0]); Y = np.cross(N, np.cross([0, 1, 0], N)); Y /= np.linalg.norm(Y)
    return box(key, size, p - N * size[2] / 2, euler(np.column_stack([np.cross(Y, N), Y, N])), role)


def core(kind, zs):
    """dark filling under the plates: boxes that fit inside the shell"""
    o = []
    for i, (z0, z1, k) in enumerate(zs):
        w = min(half(kind, z)[0] for z in (z0, z1)) - 1.3; h = min(half(kind, z)[1] for z in (z0, z1)) - 1.4; W = max(2, int(2 * w * k)); H = int(h * (1 - (W / 2 / w) ** 2.5) ** .4 + .5)
        o.append(box(f"{kind}_core{i}", (W, H, round(z1 - z0)), (0, Y0 + H / 2 + .1 * i, (z0 + z1) / 2), (0, 0, 0), "seam"))
    return o


def dome():
    o = [box("vd_belt", (18, 4, 14), (0, -.9, 0), (0, 0, 0), "seam"), box("vd_belt2", (12, 4, 21), (0, -.8, 0), (0, 0, 0), "seam")] + core("vd", [(-10, 10, .9), (-8, 8, .72), (-10, 10, .55), (-7, 7, .5)])
    for i, (z, d) in enumerate(((-10.7, 5), (-6.1, 6), (0, 6), (6.1, 6), (10.7, 5))): o.append(plate(f"vd_v{i}", "vd", z, 0, (7 if 0 < i < 4 else 6, 2, d), .1))
    for i, (z, d) in enumerate(((-9.6, 6), (-3.5, 7), (3.5, 7), (9.6, 6))):
        for s, k in (("l", 1), ("r", -1)): o.append(plate(f"vd_c{i}{s}", "vd", z, 49 * k, (9, 2, d), .15))
    for i, ph in enumerate((17, 40, 64, 85, 97, 122, 150)):
        for s, k in (("l", 1), ("r", -1)): o.append(rim(f"vd_m{i}{s}", ph * k, 13.6, 11.4, -.9 + (.4 if i == 0 else 0), (6 if 1 < i < 6 else 5, 5, 2)))
    return o + [box("vd_nuchal", (3, 1, 3), (0, 1.0, 12.8), (14, 0, 0), "rim"), rim("vd_supra", 180, 13.6, 11.4, -1.8, (6, 4, 2), 30)]


def saddle_back():
    o = [box("vs_belt", (16, 4, 11), (0, -.9, -1), (0, 0, 0), "seam"), box("vs_belt2", (11, 4, 17), (0, -.8, -1), (0, 0, 0), "seam")] + core("vs", [(-9, 5, .88), (-9, 5, .6)])
    for i, (z, d) in enumerate(((-10.6, 5), (-6.2, 6), (-.4, 6))): o.append(plate(f"vs_v{i}", "vs", z, 0, (7 if i else 6, 2, d), .1))
    for i, (z, d) in enumerate(((-8.8, 6), (-3.0, 6))):
        for s, k in (("l", 1), ("r", -1)): o.append(plate(f"vs_c{i}{s}", "vs", z, 51 * k, (9 if i else 8, 2, d), .1 if i else .8))
    for i, ph in enumerate((76, 91, 107, 128, 152)):
        for s, k in (("l", 1), ("r", -1)): o.append(rim(f"vs_m{i}{s}", ph * k, 13, 10.4, (-.3, -.9, -1.3, -1.7, -1.8)[i], (6 if i < 2 else 5, 5 if i < 2 else 4, 2), 16))
    return o + [rim("vs_supra", 180, 13, 10.4, -1.7, (6, 4, 2), 30)]


def saddle_front():
    """the raised front: plates only, so one looks under the arch at the neck"""
    o = [plate("vs_v3", "vs", 5.4, 0, (7, 2, 6), .1), plate("vs_v4", "vs", 10.8, 0, (6, 2, 5), .1)]
    for i, (z, b, w, d) in enumerate(((3.0, 50, 9, 6), (8.7, 48, 9, 6))):
        for s, k in (("l", 1), ("r", -1)): o.append(plate(f"vs_f{i}{s}", "vs", z, b * k, (w, 2, d), .05 * i))
    for i, (z, b, w) in enumerate(((13.1, 20, 5), (12.6, 56, 5), (9.6, 82, 4))):
        for s, k in (("l", 1), ("r", -1)): o.append(plate(f"vs_l{i}{s}", "vs", z, b * k, (w, 2, 3), .5 + .05 * i, "rim"))
    return o


def build(hip=HIP):
    y = hip; m = D.Model(SP, .68, shadow=SHADOW)
    m.add("body", None, (0, y, 0), (0, 0, 0), [box("trunk", (14, 5, 19), (0, -1.3, 0), (0, 0, 0), "skin"), box("plastron", (15, 2, 19), (0, -3.7, -.4), (0, 0, 0), "plastron"), box("gular", (8, 2, 3), (0, -3.4, 9.8), (-12, 0, 0), "plastron"), *pair("bridge", (2, 3, 9), (7.7, -2.7, -.2), (0, 0, 20), "plastron")])
    m.add("shell", "body", (0, 0, 0), (0, 0, 0), dome() + saddle_back())
    m.add("saddle", "shell", (0, 0, 0), (0, 0, 0), saddle_front())
    m.add("neck_1", "body", (0, -.4, 8), (-24, 0, 0), [*loft("n1", (-2, 0), (8, 0), (2.8, 2.9, 3.0), (2.4, 2.4, 2.5), "neck", side=False, wt=.8, wb=.8), box("ruff", (7, 6, 2), (0, -.2, 1.6), (8, 0, 0), "neck")])
    m.add("neck_2", "neck_1", (0, 0, 7), (-34, 0, 0), loft("n2", (-1.5, 0), (8, 0), (2.4, 2.4, 2.4), (2.0, 2.0, 2.1), "neck", side=False, wt=.8, wb=.8))
    m.add("head", "neck_2", (0, 0, 7), (56, 0, 0), [
        box("skull", (5, 5, 6), (0, .2, 1), (0, 0, 0), "head"), box("crown", (4, 1, 5), (0, 2.9, .9), (6, 0, 0), "head"), *pair("temple", (1, 3, 4), (2.7, -.3, -.2), (0, 0, 0), "head"),
        box("snout", (4, 4, 3), (0, .3, 4.5), (5, 0, 0), "head"), box("beak", (3, 1, 1), (0, -1.1, 5.75), (0, 0, 0), "beak", .12), *pair("eye", (1, 2, 2), (2.4, 1.0, 2.9), (0, 0, 0), "eye"), *pair("browb", (1, 1, 3), (2.55, 2.45, 2.8), (6, 0, 0), "head")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.15 * k, 1.0, 2.75), (0, 0, 0), [box(f"{s}_lid", (1, 2, 2), (0, 0, 0), (0, 0, 0), "lid", .07)])
    m.add("jaw", "head", (0, -1.4, 2.2), (0, 0, 0), [box("jaw_a", (4, 1, 4), (0, -.84, 1.8), (0, 0, 0), "jaw", -.07), box("chin", (3, 1, 3), (0, -1.3, .6), (0, 0, 0), "jaw", .1), box("tongue", (2, 1, 3), (0, -.2, 1.6), (0, 0, 0), "tongue", -.1)])
    m.add("tail_1", "body", (0, -1.4, -9.5), (-40, 0, 0), [box("pf_tail", (2, 2, 4), (0, 0, -1.8), (0, 0, 0), "limb"), box("pm_tail", (3, 3, 5), (0, 0, -2), (0, 0, 0), "limb"), box("pm_tail2", (2, 2, 4), (0, .2, -5.6), (-14, 0, 0), "limb"), box("pm_nail", (1, 1, 2), (0, .5, -7.9), (-20, 0, 0), "nail")])
    for s, k in (("l", 1), ("r", -1)): leg(m, s, k, y)
    return m


def leg(m, s, k, y):
    a = 26; fx = 7.4; bx = 6.4
    m.add(f"f{s}_upper", None, (k * (fx - 1.4), y - 1.2, 8), (0, 0, -k * a), [box(f"f{s}_up", (4, 5, 5), (0, -2.0, 0), (0, 0, 0), "limb")])
    sc = [box(f"f{s}_s{i}", (2, 2, 1), (k * x, yy, 2.4), (-10, 0, 0), "scale", .02 * i) for i, (x, yy) in enumerate(((-1.1, .1), (1.3, -.4), (.1, -2.0)))]
    m.add(f"f{s}_lower", f"f{s}_upper", (0, -4, 0), (0, 0, k * a), [box(f"f{s}_lo", (5, 4, 5), (0, -1.0, 0), (0, 0, 0), "limb")] + sc + [box(f"f{s}_s3", (1, 2, 2), (k * 2.6, -.8, .4), (0, 0, k * 10), "scale")])
    m.add(f"f{s}_foot", f"f{s}_lower", (0, -3, 0), (0, -k * 6, 0), [box(f"f{s}_pad", (6, 2, 6), (0, .1, .1), (0, 0, 0), "limb", .05)] + nails(f"f{s}", 5, 3.4))
    m.add(f"b{s}_upper", None, (k * (bx - 1.4), y - 1.2, -7), (0, 0, -k * a), [box(f"b{s}_up", (4, 5, 6), (0, -2.0, 0), (0, 0, 0), "limb")])
    m.add(f"b{s}_lower", f"b{s}_upper", (0, -4, 0), (0, 0, k * a), [box(f"b{s}_lo", (5, 4, 5), (0, -1.0, -.2), (0, 0, 0), "limb"), box(f"b{s}_heel", (4, 2, 1), (0, -1.6, -2.7), (8, 0, 0), "scale")])
    m.add(f"b{s}_foot", f"b{s}_lower", (0, -3, 0), (0, k * 8, 0), [box(f"b{s}_pad", (6, 2, 6), (0, .1, 0), (0, 0, 0), "limb", .05)] + nails(f"b{s}", 4, 3.3))


def nails(key, n, z): return [box(f"{key}_n{i}", (1, 1, 2), ((i - (n - 1) / 2) * 1.25, -.45, z - .22 * abs(i - (n - 1) / 2) ** 1.5), (0, (i - (n - 1) / 2) * 9, 0), "nail", -.04 * (i % 2)) for i in range(n)]


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = min(-p[1] for b in ("fl_foot", "bl_foot") for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    LOOK = {"forest": dict(shell=[(28, 28, 29), (44, 44, 44), (60, 59, 57), (76, 74, 70), (92, 89, 83), (110, 106, 97), (128, 122, 110)], skin=[(40, 38, 37), (56, 54, 52), (74, 71, 67), (92, 88, 82), (110, 105, 97), (130, 124, 113), (150, 143, 129)], plast=(118, 108, 86)),
            "desert": dict(shell=[(38, 28, 20), (60, 44, 29), (84, 62, 39), (108, 82, 51), (134, 104, 66), (162, 130, 84), (188, 156, 106)], skin=[(48, 43, 35), (68, 61, 49), (90, 81, 64), (112, 101, 79), (134, 121, 94), (158, 144, 110), (184, 168, 124)], plast=(160, 136, 90))}
    RAMP = {("forest", 1): LOOK["forest"]["skin"], ("desert", 1): LOOK["desert"]["skin"], ("forest", 0): LOOK["forest"]["skin"], ("desert", 0): LOOK["desert"]["skin"]}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (0, 0, 0)))

    def __init__(self, m, hip, v, male): self.HIP = hip; super().__init__(m, hip, v, male); self.sh = self.LOOK[v]["shell"]

    def sexed(self, c): return super().sexed(c) or c.key.startswith("vs_" if self.v == "forest" else "vd_")

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west"); r, key = c.role, c.key; R = self.ramp; S = self.sh
        pz = int(nz * c.d); py = min(c.h - 1, int(ny * c.h)); w = rnd(i, j, sum(map(ord, key)), ord(face[0]))

        def T(t, k=.35, ramp=None):
            keep = self.ramp; self.ramp = ramp or keep
            try: return self.tone(t, c, face, i, j, x, y, z, k)
            finally: self.ramp = keep
        if r == "seam": return S[0]
        if r == "scute":
            if face == "bottom": return S[0]
            if face != "top": return T(1.6 if j == 0 else .8, .2, S)
            d = min(i, rw - 1 - i, j, rh - 1 - j); mid = min(abs(i - (rw - 1) / 2) / rw, .5) + min(abs(j - (rh - 1) / 2) / rh, .5)
            if self.v == "forest": t = (4.6, 2.6, 3.7, 2.0)[min(d, 3)]
            else: t = (5.2, 2.9, 4.6, 2.2)[min(d, 3)]                                                      # strong growth rings
            return T(t - (1.0 if w > .9 else 0), .5, S)
        if r == "rim":
            if face == "bottom": return S[1]
            ax = i if face in ("front", "back", "top") else i; edge = ax in (0, rw - 1) and rw > 3
            return T((1.4 if edge else 3.4 if j == 0 and face == "front" else 2.6) + (.7 if self.v == "desert" else 0), .4, S)
        if r == "plastron": return mul(self.LOOK[self.v]["plast"], (.72 if (i + 2 * j) % 7 == 0 or j == rh - 1 else .92) * (.9 + .16 * w))
        if r == "nail": return (92, 84, 70) if pz else (60, 54, 47)
        if r == "tongue": return (190, 116, 110)
        if r == "eye": return ((12, 10, 9) if (pz, py) != (1, 1) else (92, 70, 48)) if sf and nr[0] * side > 0 else R[1]
        if r == "lid": return R[2]
        if r == "beak": return mul((58, 50, 42) if self.v == "forest" else (92, 74, 48), 1 + .2 * (w - .5))
        if r in ("head", "jaw"):
            if r == "jaw" and face == "top": return (150, 78, 72)
            if key == "snout" and face == "bottom": return (150, 78, 72)
            if key == "snout" and (face == "front" and j == 0 and i in (0, 3)): return R[0]                        # nostrils
            pale = 1.6 if self.v == "desert" and (r == "jaw" or y < 14 and ny < .45) else 0                         # yellowish chin and throat of the saddleback
            if key == "snout" and (sf or face == "front") and j == rh - 1: return mul(R[1], .8)
            if key.startswith("temple") and sf and (pz, py) == (1, 1): return R[1]                                   # ear drum
            u = (i // 2 + j // 2) % 2 if face == "top" else 0
            return T((3.9 if face == "top" else 3.5) + pale - .7 * u, .5)
        if r == "neck":
            ring = (pz if sf or face in ("top", "bottom") else 0) % 3 == 0; return T((2.4 if ring else 3.7) + (.9 if self.v == "desert" and nr[1] < -.3 else 0), .3)
        if r == "scale": return T(5.0 if j == 0 or face == "top" else 4.0, .3)
        if r == "limb":                                                                                            # overlapping scales: a dark edge under each
            row = j // 2; e = (i + row) % 3 == 0 and j % 2 or j % 4 == 3 and w > .6; return T((1.9 if e else 3.3) - (.8 if nr[0] * side < -.6 else 0), .4)
        return T(2.4, .4)


GAIT = {"walk": (.74, .27, .70, .8, .15, 2.0, 5), "run": (.36, .75, .56, 1.0, .35, 3.0, 8)}
TIP = {"f": 3.4, "b": 3.4}; DROP = {"walk": .3, "run": .5}


def poses(B):
    sn, keys = B.sn, B.keys

    def idle(t):                                                                                                    # looks round, stretches the neck up, then grazes
        yaw, up, gr = keys([(0, 0, 0, 0), (.08, 14, 0, 0), (.18, 14, 0, 0), (.28, -14, 1, 0), (.40, -10, 1, 0), (.52, 0, 0, 1), (.84, 0, 0, 1), (.94, 0, 0, 0), (1, 0, 0, 0)], t); br = sn(2 * t, .6)
        bite = max(0, math.sin(2 * math.pi * 14 * t)) * gr
        rot = {"body": [0, 0, 0], "neck_1": [-14 * up + 34 * gr + br, yaw * .5, 0], "neck_2": [-12 * up + 34 * gr, yaw * .5, 0], "head": [20 * up - 38 * gr + 5 * bite, yaw * .5, 0], "jaw": [14 * bite, 0, 0], "tail_1": [0, sn(2 * t, 6), 0]}
        return B.solve(rot, {"root": [0, -.15 + .15 * br, 0]})

    def attack(t):                                                                                                  # pulls the head in, then snaps
        pull, out, j = keys([(0, 0, 0, 0), (.30, 1, 0, 0), (.44, 0, .7, 1), (.54, 0, 1, 0), (.74, 0, .4, 0), (1, 0, 0, 0)], t)
        rot = {"body": [2 * out, 0, 0], "neck_1": [14 * pull + 14 * out, 0, 0], "neck_2": [22 * pull + 22 * out, 0, 0], "head": [-32 * pull - 34 * out - 8 * j, 0, 0], "jaw": [30 * j, 0, 0], "tail_1": [0, 0, 0]}
        return B.solve(rot, {"root": [0, -.35 * max(pull, out), .8 * pull - 1.2 * out], "neck_1": [0, 0, 4.5 * pull]})

    def sleep(t):                                                                                                   # plastron on the ground, neck stretched, chin down, legs out
        br = sn(t, .1); rot = {"body": [0, 0, 0], "neck_1": [26, 4, 0], "neck_2": [32, 5, 0], "head": [-50, 6, 0], "jaw": [0, 0, 0], "tail_1": [26, 8, 0]}; pos = {"root": [0, SINK + br, 0]}
        B.lay(rot, pos, "neck_1", ["head", "jaw", "neck_2"], .25); rot["head"][0] = 2 - (rot["neck_1"][0] - 24) - (rot["neck_2"][0] - 34) - 56
        B.lay(rot, pos, "neck_1", ["head", "jaw", "neck_2"], .25)
        return B.solve(rot, pos, {q + s: (2.6, .1, -1.6 if q == "b" else 1.6, 0, 20) for q in "fb" for s in "lr"})
    SINK = -(B.low({}, {}, ["body"]) - .25)
    return {"idle": B.bake(10.0, idle, 160), "attack": B.bake(.7, attack, 21, False), "sleep": B.bake(4.0, sleep, 8)}
