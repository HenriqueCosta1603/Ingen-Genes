"""InGen Genes 2.0.67 - geckos (living animals). Few sharp blocks. Two real species in one model: forest = tokay gecko (blue-grey, orange spots),
desert = common leopard gecko (yellow, black spots; smaller in the code). Cubes vt_ (tokay) and vl_ (leopard) are transparent on the other one.
Identity: low flat body on four legs held out sideways, big wide head with bulging eyes on the corners and a slit pupil.
Tokay: heavy jowls, five wide toe pads that stick to anything, ringed slim tail, no eyelids (it licks its eyes clean).
Leopard: movable eyelids, thin toes, a fat tail pinched at the root and wrinkled in rings.
Male: thicker tail root (pm_) and stronger colours; larger in the code."""
from kit67 import *
from skin import *
SP, HIP, SCALE, SHADOW = "gecko", 5.4, .163, .15
SHUT = (0, 0, 0); SHUTX = .75
LABEL = {"forest": "tokay (floresta)", "desert": "leopardo (deserto)"}
ST = dict(q0=(-9.5, .0, 2.0, 2.0, 2.9), q1=(-4, .1, 2.4, 2.6, 3.7), q2=(4, .2, 2.7, 2.9, 4.6), q3=(10, .5, 2.2, 2.2, 3.4))
TAILS = ["tail_1", "tail_2", "tail_3"]; TR = [(-8, -7), (-8, 1), (9, 5)]
TT = [(1.9, 2.0, 2.2), (1.6, 1.8, 1.8), (1.2, 1.3, 1.2), (.5, .6, .5)]; TL = [(1.6, 1.6, 1.5), (2.7, 2.4, 3.3), (2.2, 2.0, 2.5), (.5, .6, .5)]


def build(hip=HIP):
    y = hip; m = D.Model(SP, .1, shadow=SHADOW)
    sg = lambda key, a, b, **k: loft(key, ST[a][:2], ST[b][:2], ST[a][2:], ST[b][2:], "skin", side=False, **{**dict(wt=.74, wb=.8), **k})
    m.add("body", None, (0, y, 0), (0, 0, 0), [*sg("pelvis", "q0", "q1", o=(1, 1)), *sg("belly", "q1", "q2", o=(1, 1)), *sg("chest", "q2", "q3", o=(1, 1)),
        *pair("flank", (2, 3, 11), (3.9, .1, .6), (0, -4, 0), "skin"), *pair("blade", (3, 3, 4), (2.9, .4, 7.4), (0, 14, 0), "skin"),
        *[q for i, (x, h, z) in enumerate([(1.4, 2.5, -6), (2.0, 2.7, -2.5), (1.2, 2.95, 1), (2.3, 2.95, 4), (1.3, 2.8, 7)]) for q in pair(f"wart{i}", (1, 1, 1), (x, h, z), (0, 0, 0), "wart", -.22)]])
    m.add("neck_1", "body", (0, .5, 9.4), (-10, 0, 0), loft("neck", (-1.5, 0), (5, 0), (2.1, 2.1, 3.1), (2.2, 2.0, 3.3), "skin", side=False, wt=.8, wb=.9))
    m.add("head", "neck_1", (0, .2, 4.0), (8, 0, 0), [
        box("skull", (8, 4, 6), (0, .2, 2.2), (0, 0, 0), "head"), *pair("vt_jowl", (3, 4, 5), (3.9, -.3, .9), (0, 12, 0), "head"), *pair("vl_jowl", (2, 3, 4), (3.6, -.2, 1.2), (0, 8, 0), "head"),
        *pair("socket", (3, 3, 4), (3.0, 1.15, 4.3), (0, 0, 0), "socket"), *pair("eye", (1, 3, 3), (4.25, 1.2, 4.4), (0, 0, 0), "eye"), *pair("vt_brow", (2, 1, 4), (3.5, 2.75, 4.4), (6, 0, 0), "socket", .05),
        box("snout_a", (6, 3, 5), (0, .05, 6.4), (6, 0, 0), "snout"), *pair("cheek", (2, 2, 7), (3.2, -.45, 6.2), (0, -14, 0), "snout"), box("snout_b", (5, 2, 3), (0, -.3, 9.4), (4, 0, 0), "snout", .1), box("nose", (4, 2, 1), (0, -.35, 11.1), (0, 0, 0), "snout")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"lid_{s}", "head", (3.65 * k, 1.2, 4.4), (0, 0, 0), [box(f"vl_lid_{s}", (1, 3, 3), (0, 0, 0), (0, 0, 0), "lid", .05)])
    m.add("jaw", "head", (0, -1.3, 3.2), (0, 0, 0), [box("jaw_a", (8, 1, 4), (0, -.75, 1.4), (0, 0, 0), "jaw", .05), box("jaw_b", (7, 1, 3), (0, -.7, 4.6), (0, 0, 0), "jaw"), box("jaw_c", (5, 1, 2), (0, -.62, 6.9), (0, 0, 0), "jaw", .05), box("gular", (5, 1, 5), (0, -1.3, -.2), (-8, 0, 0), "jaw")])
    m.add("tongue", "jaw", (0, .15, 2.4), (0, 0, 0), [box("tongue", (2, 1, 5), (0, 0, 2.4), (0, 0, 0), "tongue", -.15)])
    par, org = "body", (0, .1, -8.6)
    for i, n in enumerate(TAILS):
        L = 9 if i == 2 else -TR[i][0]; cubes = []
        for v, T in (("vt_", TT), ("vl_", TL)):
            a, b = T[i + 1], T[i]; cubes += loft(f"{v}t{i}", (-L, 0), (0, 0), a, b, "tail", side=False, o=(0, 1.2), wt=.78, wb=.84)
            for r in ((.3, .75) if i < 2 else (.25,)) if v == "vl_" else ((.5,) if i < 2 else ()):                        # folds round the fat tail, scale rings on the slim one
                u, d, w = (b[q] + (a[q] - b[q]) * r for q in range(3)); cubes.append(box(f"{v}ring{i}{int(r * 100)}", (round(2 * w) + 1, max(2, round(u + d)), 2), (0, (u - d) / 2, -L * r), (0, 0, 0), "tail", .12))
        if i == 0: cubes += pair("pm_base", (2, 2, 4), (1.1, -1.5, -2.0), (0, 0, 0), "skin")
        if i == 2: cubes.append(box("vt_whip", (1, 1, 5), (0, -.05, -11), (3, 0, 0), "tail"))
        m.add(n, par, org, (TR[i][1], 0, 0), cubes); par, org = n, (0, 0, TR[i][0])
    for s, k in (("l", 1), ("r", -1)):
        for f, x, z, w, yw in (("f", 3.0, 8.0, 3, 14), ("b", 2.6, -6.4, 4, 32)):
            p = f + s; a = ANG
            m.add(f"{p}_upper", None, (k * x, y - .2, z), (0, 0, k * a), [box(f"{p}_up", (2 if f == "f" else 3, 6, w), (0, -2.4, 0), (0, 0, 0), "limb"), box(f"{p}_el", (2, 2, 3), (0, -5.0, 0), (0, 0, 0), "limb", .2)])
            m.add(f"{p}_lower", f"{p}_upper", (0, -5.0, 0), (0, 0, -k * a), [box(f"{p}_lo", (2, 4, 2 if f == "f" else 3), (0, -1.3, 0), (0, 0, 0), "limb", .1)])
            m.add(f"{p}_foot", f"{p}_lower", (0, -2.9, 0), (0, k * yw * SY, 0), [box(f"{p}_palm", (3, 1, 3), (0, -.1, .1), (0, 0, 0), "limb", .1), *toes(p, k)])
    return m


ANG, SY = -68, 1


def toes(p, k):
    o = []
    for i, a in enumerate((-70, -34, 0, 34, 72)):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); at = lambda d: (k * s * d, -.12, c * d)
        o.append(box(f"vt_{p}{i}", (1, 1, 3), at(1.9), (0, a * k, 0), "toe", .02 * i - .1)); o.append(box(f"vt_{p}p{i}", (2, 1, 2), at(3.6), (0, a * k, 0), "pad", .02 * i - .06))
        o.append(box(f"vl_{p}{i}", (1, 1, 3), at(2.1), (0, a * k, 0), "toe", .02 * i - .14))
    return o


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = min(-p[1] for b in ("fl_foot", "bl_foot") for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    LOW = {"forest": 0, "desert": 0}
    RAMP = {("forest", 1): [(38, 50, 66), (56, 74, 94), (78, 99, 122), (102, 126, 150), (130, 153, 174), (164, 183, 197), (200, 211, 214)], ("forest", 0): [(46, 52, 60), (66, 75, 85), (90, 101, 112), (115, 127, 138), (142, 153, 162), (173, 181, 186), (204, 208, 208)],
            ("desert", 1): [(112, 74, 34), (156, 108, 44), (196, 144, 54), (226, 176, 70), (240, 200, 104), (246, 220, 152), (248, 236, 204)], ("desert", 0): [(110, 82, 48), (150, 116, 66), (186, 148, 84), (212, 176, 104), (228, 198, 134), (238, 218, 172), (244, 234, 210)]}
    HEADC = {("forest", 1): ((0, 0, 0), (222, 172, 58)), ("forest", 0): ((0, 0, 0), (206, 166, 76)), ("desert", 1): ((0, 0, 0), (196, 184, 150)), ("desert", 0): ((0, 0, 0), (196, 184, 150))}

    def __init__(self, m, hip, v, male):
        self.HIP = hip; self.TRUNK = [(s[0], hip + s[1], s[2], s[3]) for s in ST.values()]; super().__init__(m, hip, v, male)
        self.sp = {"forest": (226, 104, 48) if male else (206, 118, 74), "desert": (52, 38, 34)}[v]

    def spot(self, x, y, z, nr, dens=1.0):
        """2x2 pixel spots in staggered rows: orange with a few pale ones (tokay), irregular black (leopard)"""
        u = x if abs(nr[1]) > .6 else y + 20 if abs(nr[0]) > .6 else x + y; row = math.floor(z / 2); col = math.floor((u + (row % 4)) / 2); r = rnd(row, col, 5 + (abs(nr[1]) > .6)) * (1 if abs(nr[1]) > .6 else .8)
        if self.v == "forest":
            if row % 2 == 0 and col % 2 == 0 and r < .8 * dens: return self.sp if r < .62 * dens else mix(self.ramp[6], (255, 255, 255), .2)
        elif (row + col) % 2 == 0 and r < .72 * dens: return self.sp if rnd(math.floor(z), math.floor(u), 3) > .16 else None
        return None

    def texel(self, bone, c, face, i, j, rw, rh):
        tokay = self.v == "forest"; key, r = c.key, c.role
        if key.startswith("vl_" if tokay else "vt_"): return None
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west"); R = self.ramp; pz, py = int(nz * c.d), min(c.h - 1, int(ny * c.h))
        T = lambda t, k=.3: self.tone(t, c, face, i, j, x, y, z, k)
        if r == "tongue": return (226, 128, 132) if (pz + i) % 3 else (208, 108, 116)
        if r == "eye":
            if not (sf and nr[0] * side > 0): return R[2]
            if pz == 1: return (14, 11, 12)                                                                       # slit pupil
            return mul(self.eye, 1.14 if py == 2 else .8 if py == 0 else 1)
        if r == "lid": return mul(mix(R[5], (255, 250, 236), .4), .72 if py == 0 else 1)
        if r == "socket":
            if face == "top" and self.spot(x, y, z, nr, .8): return self.sp
            return T(3.6 if key.startswith("vt_brow") else 3.0, .1) if tokay else T(4.8, .1)
        if r in ("snout", "jaw", "head"):
            if r == "jaw" and face == "top" and key != "gular" or r == "snout" and face == "bottom": return mul(GUM, 1.1) if min(nx, 1 - nx) * c.w < 1 else ((58, 30, 40) if tokay else MOUTH)
            if r == "jaw": return T(5.6 if face == "bottom" else 5.0, .1)
            if key == "nose" and face == "front" and i in (0, 3) and py == 1: return mul(R[0], .7)             # nostrils
            if key.startswith("skull") and sf and (pz, py) == (0, 1): return mul(R[0], .6)
            if "jowl" in key and sf and nr[0] * side > 0 and (pz, py) == (0, c.h - 2): return mul(R[0], .6)              # ear hole
            if r == "snout" and j == rh - 1 and face != "top": return T(1.4 if tokay else 5.6, 0)                         # lips
            s = None if key == "nose" or key == "snout_b" and face != "top" else self.spot(x, y, z, nr, .9 if face == "top" else .7)
            return s if s else T(5.0 if face == "bottom" else 2.7 if nr[1] > .5 else 3.2)
        if r == "wart":
            if tokay: return self.sp if ord(key[4]) % 2 else mix(R[6], (255, 255, 255), .2)
            return R[5]
        if r == "tail":
            low = nr[1] < -.6
            if tokay: b = math.floor((-z - 9) / 3) % 2; return T((1.5 if b else 5.2) + (.6 if low else 0), .2) if not (b and self.spot(x, y, z, nr, .7)) else self.sp
            W = mix(R[6], (250, 246, 236), .6); b = math.floor((-z - 11) / 4) % 2
            if "ring" in key and face not in ("front", "back"): W = mul(W, .94)
            if low: return mul(W, .96)
            return mix(self.sp, R[1], .15) if b and vnoise(x, y, z, 2.2, 8) > .33 else mul(W, 1 if (i // 2 + j // 2) % 2 else .95)
        if r in ("pad", "toe"):
            if face == "bottom": return mul(R[6], .96 if j % 2 else .84)                                                 # sticky ridges under the toes
            if tokay: return T(5.2 if r == "pad" else 4.0, .1)
            return mul(R[5], .7) if nz > .7 else R[5]
        if r == "limb":
            if nr[1] < -.6 or nr[0] * side < -.7: return T(4.8)
            s = self.spot(x, y, z, nr, .75); return s if s else T(3.2)
        s, v = self.spine(bone, y, z) if not bone.startswith("neck") else (z, .8 if nr[1] > .5 else .15 if nr[1] < -.6 else .5)
        if nr[1] < -.7 or v < .2: return T(5.7, .2)
        s = self.spot(x, y, z, nr)
        if s: return s
        if not tokay and nr[1] > .5 and math.floor((z + 9) / 6) % 2 == 0 and self.male is False: return T(3.8)            # traces of the bands of the young
        return T(interp([(0, 5.4), (.3, 4.4), (.5, 3.4), (1, 2.6)], v))


# clip: length, speed m/s, part of the step on the ground, foot lift, body bounce, bend of the body, tail wave
GAIT = {"walk": (.36, .22, .6, 1.3, .15, 9, 10), "run": (.2, .72, .42, 1.6, .4, 13, 16)}
TIP = {"f": 3.8, "b": 3.8}; DROP = {"walk": .5, "run": .9}; PHASE = {"fl": 0, "br": .02, "fr": .5, "bl": .52}


LX = -5.1


def poses(B):
    sn, keys = B.sn, B.keys

    def idle(t):                                                      # still, then two quick looks; licks its eye; throat beats all the time; tail tip curls
        yaw, up = keys([(0, 0, 0), (.10, 0, 0), (.13, 26, -6), (.28, 26, -6), (.31, -22, 0), (.50, -22, 0), (.54, 0, -4), (.90, 0, -4), (1, 0, 0)], t); br = sn(4 * t, .4)
        g, wet, lick = keys([(0, 0, 0, 0), (.57, 0, 0, 0), (.60, 1, 0, 0), (.63, 1, 1, -1), (.66, 1, 1, 1), (.69, 1, 1, -1), (.72, 1, 1, 1), (.75, 1, 0, 0), (.78, 0, 0, 0), (1, 0, 0, 0)], t)
        rot = {"body": [up * .3, 0, 0], "neck_1": [up * .6, yaw * .5, 0], "head": [-up * .3, yaw * .6, -8 * wet], "jaw": [14 * g + max(0, sn(16 * t, .8)), 0, 0], "tongue": [-88 * wet, 0, 0]}; pos = {"root": [0, -.15 + .15 * br, 0], "tongue": [LX * wet, .3 * wet, -3.2 * g * (1 - wet) + (1.6 + 1.3 * lick) * wet]}
        for i, b in enumerate(TAILS): rot[b] = [0, sn(t, (4, 9, 16)[i], -.12 * i), 0]
        return B.solve(rot, pos)

    def attack(t):                                                    # flattens, then snaps forward with the mouth wide open
        o, f = keys([(0, 0, 0), (.30, .5, -1.8), (.44, 1, 3.0), (.52, 0, 3.0), (.66, .1, 1.2), (1, 0, 0)], t); w = math.sin(t * 40) * 10 * max(0, min(1, (t - .52) * 8)) * max(0, min(1, (.9 - t) * 6))
        rot = {"body": [-3 * o, 0, 0], "neck_1": [-8 * o, w * .6, 0], "head": [-16 * o, w, 0], "jaw": [38 * o, 0, 0], "tongue": [0, 0, 0]}; pos = {"root": [0, -.3 * o, -f], "tongue": [0, 0, 0]}
        for i, b in enumerate(TAILS): rot[b] = [0, math.sin(t * 2 * math.pi) * (8, 14, 20)[i], 0]
        return B.solve(rot, pos)

    def sleep(t):                                                     # belly and chin on the ground, tail curled round
        br = sn(t, .12); rot = {"body": [0, 0, 0], "neck_1": [0, 8, 0], "head": [0, 10, 0], "jaw": [0, 0, 0], "tongue": [0, 0, 0]}; pos = {"root": [0, SINK + br, 0], "tongue": [0, 0, 0]}
        for i, b in enumerate(TAILS): rot[b] = [0, (20, 38, 46)[i], 0]
        B.laytail(rot, pos, [2.5, 2.3, 1.9], 13); rot["neck_1"][0] = 12; B.lay(rot, pos, "head", ["head", "jaw"], .15)
        return B.solve(rot, pos, {q + s: (1.0, .1, -1.0 if q == "b" else .8, 0, 16) for q in "fb" for s in "lr"})
    SINK = -(B.low({}, {}, ["body"]) - .2)
    return {"idle": B.bake(8.0, idle, 96), "attack": B.bake(.7, attack, 21, False), "sleep": B.bake(4.0, sleep, 8)}
