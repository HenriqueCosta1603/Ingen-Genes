"""InGen Genes 2.0.67 - Tyrannosaurus rex, Minecraft first: few big sharp blocks, turned only for posture. 16 px = 1 block = 1 m."""
import sys
from kit67 import *
SP, HIP = "tyrannosaurus", 46.0
# spine: z, y, up, down, half width (hip joint = z 0)
ST = dict(t6=(-112, 51, 1.3, 1.3, 1.2), t5=(-97, 50.6, 2.4, 2.5, 2.1), t4=(-82, 50, 3.4, 3.8, 3.0), t3=(-56, 49, 5.2, 6.4, 4.6), t2=(-32, 48, 7.6, 9.0, 6.0), t1=(-12, 47, 9.6, 11, 7.4),
          h1=(7, 46, 11.0, 12, 8.4), b1=(21, 46, 11.2, 16.2, 10.6), b2=(35, 46, 10.8, 15.6, 10.4), b3=(46, 46, 8.6, 9.0, 7.4))
NK = dict(n0=(38, 46, 10.4, 13.2, 9.2), n1=(48.5, 53, 8.8, 9.6, 7.4), n2=(59, 60.5, 7.4, 7.8, 6.6))
PIV = dict(body=(0, 46), tail_1=(-10, 47), tail_2=(-32, 48), tail_3=(-56, 49), tail_4=(-82, 49.8), neck_1=(41, 51), neck_2=(50, 55.5), head=(58, 59.5))


def build(hip=HIP):
    m = D.Model(SP, 4.4, shadow=1.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.98, wb=.8), **k})
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)),
        *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)),
        *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)),
        *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        box("spine", (8, 2, 40), (0, 10.7, 15), (0, 0, 0), "torso"),
        *pair("shoulder", (3, 10, 9), (9.4, -6.5, 38), (-16, 8, 0), "torso")])
    m.add("neck_1", "body", (0, 5, 41), (0, 0, 0), seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3))
    m.add("neck_2", "neck_1", (0, 4.5, 9), (0, 0, 0), seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=6))
    head(m)
    m.add("tail_1", "body", (0, 1, -10), (0, 0, 0), seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3)))
    m.add("tail_2", "tail_1", (0, 1, -22), (0, 0, 0), seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)))
    m.add("tail_3", "tail_2", (0, 1, -24), (0, 0, 0), seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)))
    m.add("tail_4", "tail_3", (0, .8, -26), (0, 0, 0), [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k)
    for s, k in (("l", 1), ("r", -1)): leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -4.5"""
    m.add("head", "neck_2", (0, 4, 8), (0, 0, 0), [
        box("skull", (15, 13, 11), (0, 2.0, 5.0), (0, 0, 0), "skull"),                    # wide behind: its front face looks ahead, the eyes sit on that corner
        box("occiput", (11, 10, 6), (0, 2.6, -1.6), (-24, 0, 0), "skull"),
        box("skulltop", (11, 2, 12), (0, 9.0, 5.0), (0, 0, 0), "skull"),
        box("lacrimal", (12, 11, 5), (0, 1.4, 12.5), (0, 0, 0), "snout"),
        box("snout", (10, 11, 11), (0, 0.6, 19.5), (5, 0, 0), "snout"),
        box("premax", (8, 9, 4), (0, -.2, 26), (8, 0, 0), "snout"),
        box("jugal", (16, 4, 8), (0, -2.6, 7.0), (0, 0, 0), "jugal"),
        box("masseter", (13, 8, 9), (0, -7.0, 3.2), (0, 0, 0), "cheek"),
        *pair("brow", (4, 3, 8), (6.2, 8.4, 8.4), (4, 0, 0), "brow"),                       # low rough ridge over the eye
        box("nasal", (6, 2, 13), (0, 6.6, 17.6), (7, 0, 0), "nasal"),
        box("pm_nasal", (4, 1, 5), (0, 8.2, 15.0), (7, 0, 0), "nasal"),                     # male only
        *pair("pm_boss", (2, 2, 3), (6.4, 9.7, 9.0), (4, 0, 0), "brow"),
        *teeth()])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_lid", "head", (7.3 * k, 8.4, 8.7), (0, 0, 0), [box(f"{s}_lid", (1, 3, 4), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -4.5, 2), (0, 0, 0), [
        box("jaw", (12, 6, 10), (0, -2.7, 7.5), (-2, 0, 0), "jaw"),
        box("jawfront", (9, 5, 11), (0, -2.5, 17), (0, 0, 0), "jaw"),
        box("chin", (7, 5, 4), (0, -2.5, 23.6), (6, 0, 0), "jaw"),
        box("tongue", (4, 1, 13), (0, .2, 14), (0, 0, 0), "tongue"),
        *pair("ltooth1", (1, 2, 1), (3.6, .4, 13.6), (8, 0, 0), "tooth"), *pair("ltooth2", (1, 3, 1), (3.6, .6, 17.6), (8, 0, 0), "tooth"), *pair("ltooth3", (1, 2, 1), (3.0, .3, 21.6), (8, 0, 0), "tooth")])


def teeth():
    out = []
    for i, (z, n, d, x) in enumerate(((11.6, 2, 1, 5.4), (14.8, 3, 1, 4.6), (16.8, 4, 2, 4.6), (19.8, 3, 2, 4.6), (22.8, 2, 1, 4.7), (25.0, 3, 1, 3.6))):
        out += pair(f"tooth{i}", (1, n, d), (x, -3.9 - n / 2, z), (12, 0, 0), "tooth")
    return out + pair("incisor", (1, 2, 1), (1.6, -5.2, 27.0), (8, 0, 0), "tooth")


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 9.6, -9.5, 41), (12, 0, 0), [box(f"{s}_upper", (4, 8, 5), (k * .6, -2.6, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .8, -5.5, 0), (-70, 0, 0), [box(f"{s}_lower", (3, 6, 3), (0, -2.4, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.4, 0), (28, 0, 0), [
        box(f"{s}_f1", (2, 3, 1), (0, -1.6, 1.0), (-8, 0, 0), "arm"), box(f"{s}_f2", (2, 3, 1), (0, -1.6, -1.0), (8, 0, 0), "arm"),
        box(f"{s}_c1", (1, 2, 1), (0, -3.6, 1.2), (6, 0, 0), "claw"), box(f"{s}_c2", (1, 2, 1), (0, -3.6, -1.2), (20, 0, 0), "claw")])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 7.6, hip, 0), (-40, 0, 0), [
        *loft(f"{s}_th1", (-1, 6), (0, -7), (7.0, 8.4, 4.4), (9.4, 9.6, 5.4), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.5, k * .5), **q),
        *loft(f"{s}_th2", (0, -7), (0, -21), (9.4, 9.4, 5.0), (4.8, 4.8, 3.8), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .6, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -21, 0), (70, 0, 0), [
        box(f"{s}_calf", (7, 13, 10), (k * .3, -3.5, -.8), (4, 0, 0), "shin"),
        box(f"{s}_shank", (5, 13, 6), (k * .3, -13.0, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -18, 0), (-50, 0, 0), [box(f"{s}_meta", (6, 13, 6), (k * .2, -5.4, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (8, 3, 6), (0, -1.5, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 11), ("2", -k * 2.8, 20, 8), ("4", k * 2.8, -20, 9)):              # toe III longest
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"),
              box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 3), o + d * (L + 1) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (2, 2, 3), (-k * 3.4, -1.0, -3.2), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -11, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = 1.0
    return m, h


# ------------------------------------------------------------------ skin
from skin import *                                                                         # noqa: E402


class Coat(Skin):
    TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # 0 pattern, 1 back, 3 flank, 6 belly
    RAMP = {("forest", 1): [(44, 24, 20), (70, 37, 28), (96, 50, 35), (122, 65, 43), (148, 90, 60), (184, 136, 94), (208, 170, 126)],
            ("forest", 0): [(52, 42, 34), (72, 58, 45), (90, 73, 56), (108, 89, 68), (130, 109, 84), (160, 137, 108), (184, 162, 132)],
            ("desert", 1): [(104, 52, 30), (150, 92, 50), (176, 114, 63), (198, 140, 82), (214, 166, 108), (230, 197, 148), (242, 221, 180)],
            ("desert", 0): [(128, 98, 70), (154, 122, 88), (172, 140, 102), (188, 157, 118), (202, 175, 138), (218, 197, 163), (232, 216, 187)],
            ("arctic", 1): [(42, 43, 50), (64, 65, 71), (92, 91, 93), (122, 119, 116), (156, 151, 144), (198, 194, 186), (228, 226, 219)],
            ("arctic", 0): [(84, 82, 82), (104, 101, 98), (122, 118, 113), (142, 138, 131), (166, 161, 153), (194, 190, 182), (216, 213, 206)]}
    HEADC = {("forest", 1): ((168, 62, 36), (250, 172, 36)), ("forest", 0): ((118, 92, 68), (206, 152, 60)), ("desert", 1): ((206, 84, 40), (250, 206, 60)),
             ("desert", 0): ((172, 132, 92), (214, 168, 74)), ("arctic", 1): ((150, 62, 56), (150, 210, 234)), ("arctic", 0): ((136, 126, 118), (138, 174, 188))}

    def marks(self, s, v, x, y, z):
        """how many ramp steps darker. Males carry bands, females blotches: the two do not share a drawing"""
        q = math.floor(s / 2) * 2; n = vnoise(x, y, z, 7, 1); top = min(1, max(0, (v - .36) / .4))
        if self.v == "forest":
            if self.male: return 1.7 if (q + 7 * (n - .5) + (1 - v) * 5) % 15 < 6.5 * top else 0
            return (1.6 if (n2 := vnoise(x, y, z, 5, 5)) > .62 else -.8 if n2 < .27 else 0) if v > .32 else 0
        if self.v == "desert":
            if self.male:
                w = (q + 3 * (n - .5) + (1 - v) * 4) % 14; return 2.0 if w < 3.2 * top or 5.5 < w < 5.5 + 2 * top else 0
            return 1.7 if v > .4 and vnoise(x, y, z, 3.4, 5) > .64 else 0
        if self.male: return 1.3 if v + .3 * (n - .5) > .70 else (.9 if v > .42 and (q + 5 * n) % 17 < 4 else 0)     # dark saddle, short bars under it
        return 1.5 if v + .5 * (n - .5) > .74 else (1.4 if v > .3 and vnoise(x, y, z, 6, 5) > .64 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        role, side = c.role, 1 if x > 0 else -1; T = lambda t, a=1.0: self.tone(t, c, face, i, j, x, y, z, a)
        if role == "claw": return self.claw(c, face, ny, nz)
        if role == "tooth": return ((250, 246, 232), (236, 228, 204), (208, 192, 154))[min(2, int((ny if not c.key.startswith("lt") else 1 - ny) * 3))]
        if role == "tongue": return mul(TONGUE, .85 if i == rw // 2 else 1)
        if bone in ("head", "jaw") or "lid" in bone: return self.head(c, face, i, j, rw, rh, q if bone != "jaw" else q + np.array([0, 4.5, -2]), nr, x, y, z, side, T)
        if role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, v - self.LOW[self.v]) - self.marks(s, v, x, y, z)
            if v < .16 and role != "tail" and math.floor(s) % 4 == 0: t -= .9                   # broad belly scales
            if face == "front": t -= 1                                                          # the end of a block, not a stripe
            return T(t)
        out = nr[0] * side
        if role == "thigh":
            v = max(.40, min(1, (y - 26) / 30)); t = interp(self.TONE, v) - (self.marks(z, v, x, y, z) if y > 33 and out > -.5 else 0)
            return T(t + (1.0 if out < -.5 else 0) + (.7 if j == 0 and abs(out) > .5 else 0))
        if role == "shin":
            t = 2.75 + (1.0 if out < -.5 else 0) - (1.1 if self.male and self.v != "arctic" and math.floor((y + z * .4) / 2) % 4 == 0 and out > -.5 else 0)
            return T(t - (24 - y) * .03)
        if role in ("foot", "toe"):
            t = 1.9 + (.8 if (face == "top" or nr[2] > .4) and j % 3 else -.2)                   # broad scutes in front
            return T(1 if face == "bottom" else t, .5)
        return T(2.9 + (1.2 if out < -.4 else 0) + (.6 if j == 0 else 0), .7)                    # arm

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hx, hy, hz = abs(q[0]), -q[1], -q[2]; key, role = c.key, c.role
        sideface = face in ("east", "west"); a = i if side > 0 else rw - 1 - i                     # a = 0 at the front edge of a side face
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i // 2 + j // 2) % 2))
            if j == 0 and face != "bottom" and hz > 7: return mul(self.ramp[1], .85)
            return T(6 if face == "bottom" else interp([(-10, 6), (-8.6, 5), (-7.6, 4), (-5, 3.2)], hy), .7)
        if role == "cheek" and face == "front" and 0 < i < rw - 1 and j < rh - 2: return mul(MOUTH, .62 + .12 * (j % 2))
        if role == "cheek": return T(6 if face == "bottom" else interp([(-11, 5.8), (-9, 4.8), (-7, 3.6), (-4, 3)], hy), .7)
        if role == "lid": return mul(self.ramp[1], .9 if j == rh - 1 else 1.05)
        if role in ("brow", "nasal"):
            f = (.68 if role == "brow" else .45) if self.male else .45
            return mul(mix(self.ramp[2], self.ridge, f), (1.14, .98, .80)[int(rnd(i // 2, j // 2, sum(map(ord, key))) * 3)] * (.86 if j == rh - 1 and sideface else 1))
        if key == "skull" and sideface:                                                          # eye on the front corner; y = 8.5 - j
            E = {(1, 3): mul(self.eye, 1.08), (2, 3): (18, 12, 10), (3, 3): self.eye, (1, 4): mul(self.eye, .82), (2, 4): (18, 12, 10), (3, 4): mul(self.eye, .74), (0, 3): self.eye, (0, 4): mul(self.eye, .78)}
            if (a, j) in E: return E[(a, j)]
            if a <= 4 and 2 <= j <= 5 and (a, j) != (4, 5): return mul(self.ramp[0], .8)
        if key == "skull" and face == "front" and i in (0, rw - 1) and 2 <= j <= 5: return self.eye if j == 3 else mul(self.eye, .75) if j == 4 else mul(self.ramp[0], .8)
        if role == "snout" and face == "bottom": return mul(MOUTH, .85)
        t = interp([(-4.6, 3.8), (-2.5, 3.2), (2, 2.8), (5, 2.0), (7, 1.4)], hy)
        if role == "jugal":
            t = 3.95 - (j == rh - 1) * .9
            return mul(mix(self.ramp[3], self.ridge, .75), .9 if (i // 2 + j // 2) % 3 == 0 or j == rh - 1 else 1.05) if self.male and sideface and a < 6 else T(t, .6)
        if role == "snout" and (sideface or face == "front"):
            if j == rh - 1: return mul(self.ramp[1], .82)                                        # lip
            if j == rh - 2 and i % 3: t += 1                                                     # row of lip scales
            if key == "premax" and sideface and a in (1, 2) and j == 2: return mul(self.ramp[0], .45)     # nostril
            if key == "lacrimal" and sideface and 2 <= j <= 5 and a <= 3 or key == "snout" and sideface and a >= rw - 3 and 3 <= j <= 6: t = 1.0 if (j > 2) else 1.8       # hollow in front of the eye
            elif self.male and j <= 1 and key != "premax": return mix(T(t, .5), self.ridge, .5)
        if role == "skull": t -= self.marks(hz * 1.0 + 40, .75, x, y, z) * .6 if hy > 5 or face == "back" else 0
        if key == "skull" and sideface and 3.0 > hy > -1 and 5 < a < 9: t += .8                    # jaw muscle behind the eye
        return T(t, .8)


def post(mk):
    """only what this model needs: eyelids (they wait inside the brow and slide down), nothing below the ground"""
    shut = [0, -3.4, 0]
    for n, a in mk.A.items():
        T = a["animation_length"]
        if n == "sleep": k = {"0": shut, f"{T:g}": shut}
        elif n in ("idle", "rest", "alert"):
            k = {"0": [0, 0, 0]}
            for t in (.11, .37, .40, .71, .93): k.update({f"{T * t - .12:.3f}": [0, 0, 0], f"{T * t:.3f}": shut, f"{T * t + .14:.3f}": [0, 0, 0]})
        else: k = {"0": [0, 0, 0]}
        for s in "lr": a["bones"][s + "_lid"] = {"position": k}
        if n in ("rest", "sleep"): continue
        for t, v in a["bones"]["root"]["position"].items():
            rot, pos = BA.pose_from_anim(a, float(t))
            lo = min((-p[1], b) for b in mk.m.order for c in mk.m.parts[b].cubes for p in BA.corners(mk.m, b, c, rot, pos).values())
            if lo[0] < -.05: v[1] = round(v[1] - float(lo[0]), 2); print("  lifted", n, t, lo[1], round(float(lo[0]), 2))
