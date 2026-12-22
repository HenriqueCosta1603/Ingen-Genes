"""InGen Genes 2.0.67 - crocodile (living animal). Few sharp blocks. Two real species: desert = Nile crocodile (big, olive bronze), forest = West African crocodile (smaller, brown).
Identity: a long low armoured body with rows of raised square plates, and a tail that starts with two rows of crests that join into one tall blade.
Small details: eyes and nostrils raised on top of the flat head, notch behind the nose where the fourth lower tooth shows, neck shield apart from the back plates, webbed hind feet.
Against the Komodo dragon: plates and tail blade, long flat toothed snout, no tongue out, no loose neck skin.
Sexes have the same colours (fact): the male is bigger (in the code) and has heavier jowls (pm_)."""
from kit67 import *
from skin import *
SP, HIP, SCALE, SHADOW = "crocodile", 10.0, .5123, .8
SHUT = (0, 0, 0); SHUTX = .4
LABEL = {"desert": "do Nilo", "forest": "da África Ocidental"}
ST = dict(q0=(-11, .0, 3.8, 4.4, 5.6), q1=(-2, .1, 4.4, 5.0, 7.4), q2=(12, .2, 4.6, 5.2, 8.2), q3=(22, .1, 3.8, 4.4, 6.0))          # body: (z, y, up, down, half width) from the body pivot
TAILS = ["tail_1", "tail_2", "tail_3", "tail_4"]
TR = [(-12.5, -8), (-11.8, -5), (-11.8, 4), (0, 6)]                                                                                    # length, rest pitch
TS = [(3.8, 4.2, 5.2), (3.5, 3.7, 3.7), (3.1, 3.3, 2.3), (2.4, 2.7, 1.4), (.9, 1.2, .6)]


def build(hip=HIP):
    y = hip; m = D.Model(SP, .5, shadow=SHADOW)
    sg = lambda key, a, b, **k: loft(key, ST[a][:2], ST[b][:2], ST[a][2:], ST[b][2:], "skin", side=False, **{**dict(wt=.76, wb=.8), **k})
    m.add("body", None, (0, y + .5, 0), (0, 0, 0), [*sg("pelvis", "q0", "q1", o=(1, 1)), *sg("belly", "q1", "q2", o=(1, 1)), *sg("shoulder", "q2", "q3", o=(1, 1)), *pair("flank", (3, 6, 25), (6.6, -.4, 5.6), (0, 0, 0), "skin"), *pair("flank2", (2, 4, 13), (7.6, -.8, 7), (0, 0, 0), "skin")])
    top = lambda z: interp([(s[0], s[1] + s[2]) for s in ST.values()], z)
    sc = []
    for i, z in enumerate(range(-9, 22, 4)):
        sc += pair(f"scute{i}", (2, 1, 3), (1.5, top(z) - 3 + .25, z), (9, 0, 0), "scute", .05)
        if 0 < i < 7: sc += pair(f"scuteb{i}", (2, 1, 3), (4.5, top(z) - 3 + .1, z), (9, 0, -5), "scute")
    m.add("osteoderms", "body", (0, 3, 0), (0, 0, 0), sc)
    m.add("neck_1", "body", (0, 0, 22), (0, 0, 0), [*loft("neck", (-2, 0), (6, 0), (3.7, 4.4, 5.8), (3.0, 3.8, 5.0), "skin", side=False, wt=.8, wb=.9),
        *pair("nuchal", (2, 1, 3), (1.3, 3.5, 2.6), (8, 0, 0), "scute", .1), *pair("nuchal2", (2, 1, 2), (3.4, 3.2, 2.0), (8, 0, -8), "scute", .1), *pair("nuchal3", (2, 1, 2), (1.2, 3.6, -.6), (8, 0, 0), "scute", .1)])
    tooth = lambda key, h, x, yy, z, r=0: pair(key, (1, h, 1), (x, yy, z), (r, 0, 0), "tooth", -.18)
    m.add("head", "neck_1", (0, 0, 5), (0, 0, 0), [
        box("skull", (9, 6, 8), (0, -1, 3), (0, 0, 0), "head"), box("table", (6, 1, 7), (0, 2.4, 2.4), (0, 0, 0), "head"), *pair("pm_jowl", (2, 4, 6), (4.9, -2.0, 1.6), (0, 0, 0), "head"), *pair("eye", (2, 2, 3), (2.9, 2.7, 4.6), (0, 0, 0), "eye"),
        box("snout_a", (8, 4, 5), (0, -.35, 9), (5, 0, 0), "snout"), box("snout_b", (6, 3, 8), (0, -.75, 14.4), (3, 0, 0), "snout"), box("snout_tip", (6, 3, 4), (0, -.75, 19.6), (0, 0, 0), "snout", .15), box("ridge", (3, 1, 8), (0, 1.2, 11), (6, 0, 0), "snout"), box("nose", (3, 1, 2), (0, 1.1, 20), (0, 0, 0), "nose"),
        *tooth("up1", 2, 2.75, -2.4, 20.4), *tooth("up2", 1, 2.85, -2.3, 16.2), *tooth("up3", 2, 3.0, -2.4, 13.4), *tooth("up4", 1, 3.9, -2.5, 10.6), *tooth("up5", 1, 3.9, -2.5, 8.4), *[box(f"upf{i}", (1, 1, 1), (x, -2.4, 21.4), (0, 0, 0), "tooth", -.12) for i, x in enumerate((-1.2, 1.2))]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.3 * k, 2.6, 4.6), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.05)])
    m.add("jaw", "head", (0, -1.5, 6.5), (0, 0, 0), [box("jaw_a", (7, 2, 6), (0, -1.5, 2.6), (0, 0, 0), "jaw"), box("jaw_b", (5, 2, 9), (0, -1.45, 9.8), (0, 0, 0), "jaw"), box("jaw_tip", (4, 2, 3), (0, -1.35, 13.8), (-4, 0, 0), "jaw", .1), box("tongue", (3, 1, 9), (0, -.5, 6), (0, 0, 0), "tongue"),
        *tooth("low4", 3, 2.85, .35, 11.1), *tooth("low3", 1, 2.5, .0, 8.2), *tooth("low2", 1, 2.9, -.1, 5.0), *tooth("low1", 1, 1.6, .0, 14.6)])
    par, org = "body", (0, -.5, -10)
    for i, n in enumerate(TAILS):
        L = 16 if i == 3 else -TR[i][0]; a, b = TS[i + 1], TS[i]; m.add(n, par, org, (TR[i][1], 0, 0), loft(f"tl{i}", (-L, 0), (0, 0), a, b, "skin", side=False, o=(0, 1.5), wt=.7, wb=.86) + ([] if i == 0 else crest(i)))
        par, org = n, (0, 0, TR[i][0])
    m.add("tailcrest", "tail_1", (0, 3, 0), (0, 0, 0), crest(0))
    for s, k in (("l", 1), ("r", -1)): leg(m, s, k, y)
    return m


def crest(i):
    """two rows that lean outwards, then a single blade that gets taller before it ends"""
    o = []; L = 16 if i == 3 else -TR[i][0]; a, b = TS[i + 1], TS[i]; n = (4, 4, 4, 5)[i]
    for j in range(n):
        z = -L * (j + .5) / n; t = -z / L; up = b[0] + (a[0] - b[0]) * t - (3 if i == 0 else 0); h = (2, 3, 4, 3)[i]
        if i < 2: o += pair(f"cr{i}{j}", (1, h, 3), ((3.1, 1.7)[i] * (1 - .18 * t), up + h / 2 - .9, z), (14, 0, -(14, 8)[i]), "crest", -.02 * j)
        else: o.append(box(f"cr{i}{j}", (1, h, 3), (0, up + h / 2 - 1.1, z), (16, 0, 0), "crest", .02 * j))
    return o


def leg(m, s, k, y):
    m.add(f"f{s}_upper", None, (k * 4.8, y, 18), (0, 0, -k * 44), [box(f"f{s}_up", (4, 8, 5), (0, -2.8, 0), (0, 0, 0), "limb")])
    m.add(f"f{s}_lower", f"f{s}_upper", (0, -6, 0), (0, 0, k * 44), [box(f"f{s}_lo", (3, 6, 4), (0, -1.6, 0), (0, 0, 0), "limb")])
    m.add(f"f{s}_foot", f"f{s}_lower", (0, -5, 0), (0, k * 14, 0), [box(f"f{s}_pad", (4, 2, 4), (0, .1, .4), (0, 0, 0), "foot", .05)] + toes(f"f{s}", k, 3.0, 3))
    m.add(f"b{s}_upper", None, (k * 4.6, y, -5), (0, 0, -k * 44), [box(f"b{s}_up", (5, 9, 7), (0, -2.6, 0), (0, 0, 0), "limb")])
    m.add(f"b{s}_lower", f"b{s}_upper", (0, -6, 0), (0, 0, k * 44), [box(f"b{s}_lo", (4, 6, 5), (0, -1.6, 0), (0, 0, 0), "limb")])
    m.add(f"b{s}_foot", f"b{s}_lower", (0, -5, 0), (0, k * 18, 0), [box(f"b{s}_pad", (4, 2, 6), (0, .1, 1), (0, 0, 0), "foot", .05), box(f"b{s}_web", (5, 1, 3), (0, -.62, 4.2), (0, 0, 0), "web", -.12)] + toes(f"b{s}", k, 4.6, 4))


def toes(key, k, z, L):
    return [box(f"{key}_t{i}", (1, 1, L), (k * x + math.sin(math.radians(a * k)) * -L / 2 * -1 * -1, -.45, z + L / 2 - .4), (0, -a * k, 0), "toe", .02 + .04 * i) for i, (x, a) in enumerate(((-1.9, -14), (-.6, -4), (.7, 6), (2.0, 18)))]


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = min(p[1] for b in ("fl_foot", "bl_foot") for c in m.parts[b].cubes for p in m.cube_corners(b, c).values() for p in [(p[0], -p[1], p[2])])
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    HIP = HIP; LOW = {"forest": 0, "desert": 0}
    TRUNK = [(-62, 4.5, .9, 1.2), (-46, 5.6, 2.4, 2.7), (-34, 6.8, 3.1, 3.3), (-22, 8.6, 3.5, 3.7), (-10, 10.2, 3.8, 4.3), (-2, 10.6, 4.4, 5), (12, 10.7, 4.6, 5.2), (22, 10.6, 3.8, 4.4), (30, 10.5, 3, 4)]
    RAMP = {("desert", 1): [(42, 43, 32), (62, 62, 43), (86, 83, 55), (108, 103, 68), (140, 131, 90), (188, 177, 130), (220, 210, 166)], ("forest", 1): [(34, 26, 21), (54, 41, 31), (78, 59, 42), (101, 78, 55), (132, 106, 76), (178, 152, 112), (208, 186, 146)]}
    RAMP = {**RAMP, **{(v, 0): r for (v, _), r in RAMP.items()}}
    HEADC = {("desert", 1): ((108, 103, 68), (206, 192, 86)), ("forest", 1): ((101, 78, 55), (196, 160, 74))}; HEADC = {**HEADC, **{(v, 0): r for (v, _), r in HEADC.items()}}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 5, 3)
        if v < .38: return 0
        if z < -9: return 1.7 if (z + 1.5 * n) % 9 < 3.6 else 0                                                      # rings on the tail
        if self.v == "desert": return 1.3 if (z + abs(x) * .5 + 4 * n) % 10 < 3 and n > .3 else 0                   # slanting bars on the flanks
        return 1.6 if vnoise(x, y, z, 4.2, 8) > .62 else 0                                                         # black blotches

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; r, key = c.role, c.key; R = self.ramp
        T = lambda t, k=.35: self.tone(t, c, face, i, j, x, y, z, k)
        if r == "tooth": return (236, 228, 200) if ny < .5 else (206, 190, 150)
        if r == "tongue": return (196, 142, 110)
        if r == "eye":
            if sf and nr[0] * side < 0: return R[2]                                                              # inner side of the bump is skin
            if sf: return (14, 12, 8) if a == 1 else self.eye if a in (0, 2) and j == 0 else mul(self.eye, .75)
            return R[1] if face == "top" else mul(R[2], .95)
        if r == "lid": return R[2]
        if r == "nose": return (22, 19, 14) if face == "top" and i != 1 and j == 0 else R[1]
        if r in ("snout", "jaw", "head"):
            if face == ("top" if r == "jaw" else "bottom") and r != "head": return (206, 150, 118) if nz < .95 else MOUTH                                                  # pale yellow-pink mouth
            sp = 1.3 if vnoise(x, y, z, 3, 5) > (.72 if self.v == "desert" else .64) else 0
            if r == "jaw": return T(4.7 if ny > .5 else 5.4)
            if r == "head":
                if key == "table": return T(1.7 if face == "top" else 1.2)
                v = (y - 5.6 - self.dy) / 7 if False else ny
                return T(2.2 - sp * .5, .1) if face == "top" else T(5.6, .1) if face == "bottom" else T((2.6 - sp) if v > .45 else 3.7 if v > .3 else 5.2, .1)
            if key == "ridge": return T(1.8)
            if sf and j == rh - 1 or face == "front" and j == rh - 1: return mul(R[1], .85)                             # lip line
            return T((2.4 if face == "top" else 3.0) - sp)
        if r == "scute": return mul(R[1], 1.12 if face == "top" and i in (0, c.w - 1) and False else 1.1 if face == "top" else .85) if not (face == "top" and j == rh - 1) else R[0]
        if r == "crest": return R[0] if ny > .7 else R[1] if ny > .35 else R[2]
        if r in ("limb", "foot", "toe", "web"):
            if r == "toe" and nz > 1 - 1.05 / c.d: return (58, 50, 40)                                                  # claw
            if r == "web": return mul(R[2], .82)
            inner = nr[0] * side < -.6; t = 4.8 if inner else 2.7 if nr[1] > .3 else 3.2
            return T(t - (1.2 if not inner and rnd(math.floor(q[1] / 2), math.floor(z / 2), 7) > .72 else 0) + (.5 if j == rh - 1 else 0))
        s, v = self.spine(bone, y, z); t = interp([(0, 6), (.2, 5.6), (.34, 4.8), (.46, 3.4), (.7, 2.7), (.9, 2.2), (1, 2.0)], v) - self.marks(s, v, x, y, z)
        if nr[1] < -.7: t = 5.8 - (.8 if math.floor(z) % 3 == 0 else 0)
        elif nr[1] > .7: t += -.7 if math.floor(z) % 4 == 0 or math.floor(abs(x)) % 3 == 0 else .35                       # square plates on the back
        elif v > .3 and (math.floor(z) % 3 == 0 and math.floor(y) % 2 == 0): t += .7                                    # pale scales in rows on the flanks
        return T(t, .15)


# clip: length, speed m/s, part of the step on the ground, foot lift, bounce, body yaw, tail wave
GAIT = {"walk": (.76, .54, .64, 2.0, .25, 4, 7), "run": (.40, 1.6, .42, 2.4, .7, 6, 11)}
TIP = {"f": 5.6, "b": 8.2}; DROP = {"walk": .9, "run": 1.0}


def poses(B):
    sn, keys = B.sn, B.keys

    def idle(t):                                                                                                    # basks, opens the mouth to cool down, tail sways
        g, = keys([(0, 0), (.45, 0), (.56, 1), (.80, 1), (.86, 0), (1, 0)], t); yaw, = keys([(0, 0), (.10, 12), (.24, 12), (.34, -8), (.44, 0), (1, 0)], t); br = sn(2 * t, .5)
        rot = {"body": [0, 0, 0], "neck_1": [-7 * g + br, yaw * .5, 0], "head": [-9 * g, yaw * .6, 0], "jaw": [27 * g, 0, 0]}; pos = {"root": [0, -.4 + .35 * br, 0]}
        for i, b in enumerate(TAILS): rot[b] = [0, sn(t, (3, 5, 7, 9)[i], -.1 * i), 0]
        return B.solve(rot, pos)

    def attack(t):                                                                                                  # lunge, snap, shake
        o, f, sh = keys([(0, 0, 0, 0), (.30, 1, -1, 0), (.46, .15, 5, 0), (.52, 0, 5, 1), (.80, 0, 2, 1), (1, 0, 0, 0)], t); w = math.sin(t * 40) * sh * 14
        rot = {"body": [-5 * o, 0, 0], "neck_1": [-10 * o, w * .5, 0], "head": [-14 * o, w, w * .7], "jaw": [40 * o, 0, 0]}; pos = {"root": [0, -.6, -f]}
        for i, b in enumerate(TAILS): rot[b] = [5 * o if i == 0 else 0, -w * .5 * (i + 1) / 3, 0]
        return B.solve(rot, pos)

    def sleep(t):                                                                                                   # flat on the belly, legs folded out, tail curved
        br = sn(t, .15); rot = {"body": [0, 0, 0], "neck_1": [0, 5, 0], "head": [0, 6, 0]}; pos = {"root": [0, -4.6 + br + .15, 0]}
        for i, b in enumerate(TAILS): rot[b] = [0, (6, 13, 18, 22)[i], 0]
        B.laytail(rot, pos, [TS[i + 1][1] + (.45, .45, .5, .9)[i] for i in range(4)], 15.5); B.lay(rot, pos, "neck_1", ["neck_1", "head", "jaw"])
        return B.solve(rot, pos, {q + s: (3.4, .1, -2.5 if q == "b" else 1.0, 0, 26) for q in "fb" for s in "lr"})
    return {"idle": B.bake(8.0, idle, 48), "attack": B.bake(.7, attack, 21, False), "sleep": B.bake(4.0, sleep, 8)}
