"""InGen Genes 2.0.67 - Pachycephalosaurus wyomingensis. Few sharp blocks.
Identity: the bone dome, round and tall, on a short head with a narrow beak, over a wide-hipped body on two legs.
Small details: ring of knobs behind the dome, small blunt spikes on the snout, scuffed top of the dome, tiny arms, net of bone tendons in the stiff tail.
Male: taller dome, longer rear knobs, colour (hypothesis). pm_ cubes belong to him only."""
from kit67 import *
from skin import *
import raptor as R67
from fold import fold
SP, HIP, SCALE, LIGHT = "pachycephalosaurus", 29.6, .7265, True
SHUT = (0, 0, 0); SHUTX = .95
ST = dict(t5=(-58, 31.6, 1.3, 1.5, 1.3), t4=(-46, 31.2, 2.2, 2.7, 2.1), t3=(-33, 30.8, 3.3, 4.1, 3.3), t2=(-20, 30.3, 4.8, 6.1, 5.0), t1=(-7, 29.8, 6.2, 8.2, 6.0),
          h1=(4, 29.6, 6.8, 9.6, 7.2), b1=(14, 30.4, 6.4, 9.6, 6.9), b2=(22, 32.2, 5.2, 7.0, 5.3))
NK = dict(n0=(18.6, 32.4, 5.2, 8.0, 5.0), n1=(25.6, 37.2, 4.0, 4.8, 4.1), n2=(28.6, 41.6, 3.7, 3.8, 3.7))
PIV = dict(body=(0, 29.6), tail_1=(-7, 30), tail_2=(-20, 30.6), tail_3=(-33, 31), tail_4=(-46, 31.4), neck_1=(20, 33.4), neck_2=(25.6, 37.2), head=(28.4, 41))


def build(hip=HIP):
    m = D.Model(SP, 2.3, shadow=.8); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .96, wb=.66 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(1, 1)), *seg("body", "belly", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0))])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, 1), ob=3))
    bone("head", "neck_2", [
        box("skull", (9, 8, 8), (0, 1.4, 1.6), (0, 0, 0), "skull"), box("occiput", (7, 7, 3), (0, 1.0, -3.0), (-14, 0, 0), "skull"), box("cheek", (7, 3, 5), (0, -3.6, .8), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 6), (4.6, 3.7, 2.2), (6, 0, 0), "brow"),
        box("snout", (6, 5, 6), (0, .7, 7.4), (8, 0, 0), "snout"), box("beak", (4, 4, 4), (0, .2, 11.4), (14, 0, 0), "beak"),
        box("shelf", (9, 2, 4), (0, 4.0, -3.4), (-8, 0, 0), "shelf"),
        box("dome", (9, 4, 9), (0, 5.0, .4), (0, 0, 0), "dome"), box("domefront", (7, 2, 3), (0, 7.62, 3.23), (54.7, 0, 0), "dome"), box("domeback", (7, 2, 3), (0, 7.62, -2.43), (-54.7, 0, 0), "dome"),
        *pair("domeside", (3, 2, 7), (2.83, 7.62, .4), (0, 0, 54.7), "dome"), box("domecap", (6, 3, 6), (0, 8.1, .4), (0, 0, 0), "dome"), box("pm_domecap", (5, 2, 5), (0, 9.6, .4), (0, 0, 0), "dome"),
        *[box(f"kr{i}", (2, 2, 3), (x, 4.0, -5.8 + abs(x) * .25), (-14, -x * 9, 45), "node") for i, x in enumerate((-3.2, 0, 3.2))],
        *[box(f"pm_kr{i}", (1, 1, 3), (x * 1.1, 4.7, -7.8 + abs(x) * .25), (-18, -x * 9, 45), "nodetip") for i, x in enumerate((-3.2, 0, 3.2))],
        *pair("ks", (2, 2, 2), (4.9, 3.9, -2.4), (0, 45, 0), "node"), *pair("kq", (2, 2, 2), (4.5, -.6, -1.6), (0, 0, 45), "node"), *pair("kj", (1, 2, 2), (4.4, -2.6, .2), (45, 0, 0), "node"),
        *pair("sp1", (1, 2, 1), (1.7, 3.7, 7.8), (-14, 0, 10), "node"), *pair("sp2", (1, 2, 1), (1.3, 2.9, 10.0), (-8, 0, 10), "node")], (8, 0, 0))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.65 * k, 1.4, 3.1), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -1.8, 3), (0, 0, 0), [box("jaw", (5, 3, 7), (0, -1.5, 2.9), (-3, 0, 0), "jaw"), box("jawbeak", (3, 2, 3), (0, -1.0, 7.4), (-4, 0, 0), "beak"), box("tongue", (3, 1, 5), (0, .1, 4), (-3, 0, 0), "tongue")])
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)))
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 6.0, -.8, 18.4), (28, 0, 0), [box(f"{s}_upper", (3, 8, 4), (0, -2.8, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_forearm", f"{s}_arm", (0, -6.0, 0), (-70, 0, 0), [box(f"{s}_lower", (2, 7, 3), (0, -2.8, 0), (0, 0, 0), "arm")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -5.8, 0), (26, 0, 0), [box(f"{s}_palm", (2, 2, 4), (0, -.9, 0), (0, 0, 0), "arm", .08),
            *[box(f"{s}_c{i}", (1, 2, 1), (0, -2.5, z), (-z * 7, 0, 0), "claw", -.05) for i, z in enumerate((-1.5, 0, 1.5))]])
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 5.0, hip, 0), (-28, 0, 0), [
        box(f"{s}_th1", (7, 12, 11), (k * .5, -1.6, .2), (4, 0, 0), "thigh"), box(f"{s}_th2", (6, 8, 9), (k * .3, -8.2, .2), (0, 0, 0), "thigh")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -11.2, 0), (56, 0, 0), [
        box(f"{s}_calf", (5, 8, 7), (k * .2, -2.8, -.6), (4, 0, 0), "thigh"), box(f"{s}_shank", (4, 7, 4), (0, -9.2, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -12, 0), (-36, 0, 0), [box(f"{s}_meta", (4, 9, 3), (0, -3.6, 0), (0, 0, 0), "foot", .05)])
    t = [box(f"{s}_pad", (5, 2, 4), (0, -.4, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 5), ("4", k * 1.7, -20, 4), ("2", -k * 1.7, 20, 4)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.4])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -.6, 0), (0, ya, 0), "foot", 0 if n == "3" else .04), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .7) + (0, -1.0, 0), (0, ya, 0), "claw", .1)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -8, 0), (8, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def post(mk):
    m = mk.m
    for nm in ("rest", "sleep"):                                                    # belly on the ground, small arms tucked under the chest
        a = mk.A[nm]; B = a["bones"]
        for s in "lr":
            for b, r in (("arm", 10), ("forearm", -20), ("hand", 0)):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [r, 0, 0]
            B[s + "_arm"]["position"] = {"0": [0, 2, 0]}
        rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["body"].cubes for p in BA.corners(m, "body", c, rot, pos).values())
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .05, 2)
        for _ in range(16):
            rot, pos = BA.pose_from_anim(a, 0.0); low = {b: min(float(-p[1]) for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values()) for b in ("l_arm", "l_forearm", "l_hand")}
            if min(low.values()) > .1: break
            for s in "lr": B[s + "_arm"]["position"]["0"][1] = round(B[s + "_arm"]["position"]["0"][1] + .25, 2)
        print(nm, low, B["l_arm"]["position"]["0"])
    fold(mk)


class Coat(R67.Coat):
    JAWY = 1.8
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(52, 48, 32), (74, 67, 43), (98, 88, 55), (122, 108, 68), (148, 131, 86), (182, 166, 118), (208, 194, 150)],
            ("forest", 0): [(64, 54, 40), (84, 71, 53), (103, 87, 65), (121, 103, 78), (142, 123, 96), (174, 155, 124), (196, 179, 149)],
            ("desert", 1): [(104, 66, 38), (146, 100, 58), (178, 132, 78), (202, 158, 98), (218, 180, 126), (236, 212, 168), (245, 228, 194)],
            ("desert", 0): [(126, 104, 78), (148, 124, 94), (166, 141, 109), (182, 157, 124), (198, 174, 141), (218, 198, 167), (231, 215, 189)],
            ("arctic", 1): [(52, 56, 66), (76, 81, 92), (104, 109, 118), (132, 136, 143), (164, 167, 172), (206, 208, 211), (230, 231, 233)],
            ("arctic", 0): [(92, 91, 92), (113, 112, 112), (133, 131, 130), (151, 149, 147), (171, 169, 166), (197, 195, 192), (216, 214, 211)]}
    HEADC = {("forest", 1): ((44, 164, 148), (240, 176, 48)), ("forest", 0): ((134, 112, 82), (166, 122, 60)), ("desert", 1): ((206, 70, 42), (246, 196, 64)), ("desert", 0): ((180, 146, 106), (178, 134, 70)),
             ("arctic", 1): ((112, 88, 176), (238, 192, 84)), ("arctic", 0): ((144, 140, 146), (166, 144, 98))}
    BONE = {"forest": (216, 192, 138), "desert": (242, 220, 170), "arctic": (226, 226, 224)}

    def marks(self, s, v, x, y, z):
        q = math.floor(s); n = vnoise(x, y, z, 6, 1); m = self.male
        if self.v == "desert": return (1.7 if v > .36 and (q + 3 * (n - .5)) % 9 < 3.2 else 0) if m else (1 if v > .46 and (q + 3 * (n - .5)) % 9 < 2.2 else 0)
        if self.v == "arctic": return (1.8 if v > .6 + .2 * (n - .5) else 0) if m else (1 if v > .46 and vnoise(x, y, z, 5, 5) > .6 else 0)
        return (1.3 if v > .36 and vnoise(x, y, z, 5.5, 5) > .56 else 0) if m else (1 if v > .42 and vnoise(x, y, z, 4.6, 5) > .6 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role
        if r not in ("arm", "thigh", "shin", "foot", "tail", "dome", "node", "nodetip", "shelf", "beak"): return super().texel(bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a); out = nr[0] * side; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        if r == "arm": return T(3.6 if out < -.4 else 2.6, .3)
        if r in ("shin", "foot"): return T((2 if bone.endswith("toe") else 2.6) + (1 if out < -.5 else 0), .3)
        if r == "thigh":
            v = max(.38, min(.8, (y - 8) / 27)); return T(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if y > 20 and out > -.5 else 0) + (1 if out < -.5 else 0) + (.8 if j == rh - 1 else 0), .5)
        if r == "tail":                                                                # net of bone tendons showing along the rear half
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, v - self.LOW[self.v]) - self.marks(z, v, x, y, z)
            if z < -24 and .4 < v < .86 and sf and (math.floor(z) + math.floor(y)) % 4 == 0: t -= 1
            return T(t, .6)
        if r == "dome":
            h = q[1]; col = mix(mix(self.ramp[1], self.ridge, .45), self.ridge, max(0, min(1, (h - 4.5) / 3)))
            g = rnd(math.floor(q[0] / 2) + 9, math.floor(q[2] / 2) + 9, math.floor(h / 2), 3)
            if h > 8.6 and self.male and g > .8: return mul(mix(col, self.BONE[self.v], .45), 1.0)                       # scuffs on the contact area
            return mul(col, (1.05 if face == "top" else 1.0 if h > 7 else .92) * (.92 if g < .25 else 1))
        if r in ("node", "nodetip"): return mul(mix(self.ramp[3], self.BONE[self.v], (.8 if r == "node" else 1) if self.male else .5), 1.05 if face == "top" else .84 if face == "bottom" else .95)
        if r == "shelf": return T(1.4, .3)
        if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
        b = (92, 80, 62)
        if c.key == "beak" and sf and j == 1 and a == rw - 1: return mul(b, .35)          # nostril
        return mul(b, 1.16 if face == "top" else .62 if bone == "head" and j == rh - 1 else .96)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        if role == "jaw": return MOUTH if face == "top" else T(4.6, .3)
        if role == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 else T(4.8, .3)
        if role in ("lid", "brow"): return mul(self.ramp[1], .95)
        if role == "snout":
            if face == "bottom": return MOUTH
            if j == rh - 1 and face != "top": return mul(self.ramp[0], .7)                # mouth line
            return T(2 if face == "top" or j == 0 else 3, .3)
        if key == "skull" and sf:
            E = {(1, 3): (16, 11, 10), (2, 3): self.eye, (3, 3): mul(self.eye, 1.05), (1, 4): (16, 11, 10), (2, 4): mul(self.eye, .8), (3, 4): mul(self.eye, .76)}
            if (a, j) in E: return E[(a, j)]
            if (a <= 4 and 2 <= j <= 4) or (1 <= a <= 3 and j == 5): return mul(self.ramp[0], .9)
            if j == 6 and a <= 6: return mix(self.ridge, self.ramp[3], .25 if self.male else .6)          # cheek stripe in the dome colour
            return T(4.4 if j > 6 else 2.6, .3)
        return T(2 if q[1] > -4 else 1.4, .4)
