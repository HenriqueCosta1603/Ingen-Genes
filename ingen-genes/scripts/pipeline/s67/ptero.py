"""InGen Genes 2.0.67 - Pteranodon longiceps. Few sharp blocks.
Identity: a tiny furry body carried by a huge head: toothless beak in front, long blade crest behind, wings folded up like two poles.
Small details: ridge along the beak, three small claws on the wing hand, hind feet flat on the ground, wing skin with fibres and a skin
fold in front of the arm. Against the Dimorphodon: no teeth, crest, stub tail, very long wings.
Male: long crest; female: small round crest (Bennett 1992). pm_/pf_ cubes belong to one sex."""
from kit67 import *
from skin import *
SP, HIP, SCALE, FLYER = "pteranodon", 22.3, .5557, True
SHUT = (0, 0, 0); SHUTX = .95
FOLD = {"mem_1": .12, "mem_2": .24, "mem_3": .14, "mem_4": .26, "mem_5": .40}
BODY, W1, W2, W3, W4 = -24, 69, -70, 20, 143                                 # same joints as before: every wing joint folds in the plane of the wing
ST = dict(p0=(-5, .2, 2.0, 2.0, 1.8), p1=(3, 0, 3.4, 3.8, 3.2), p2=(12, .2, 4.6, 6.4, 4.8), p3=(19.5, 1.2, 3.8, 4.4, 3.4))       # body: (z, y, up, down, half width) in the bone
NK = dict(n0=(-2.5, -.2, 3.5, 3.9, 3.1), n1=(8, 0, 2.6, 2.9, 2.4)); N2 = dict(n0=(-1, 0, 2.6, 2.8, 2.3), n1=(8.6, 0, 2.3, 2.5, 2.0))
CR = dict(c0=(3.4, .2, 1.6, 2.8, 1.5), c1=(-8, 1.6, 2.6, 2.6, 1.0), c2=(-18, 3.4, 2.0, 1.7, .9), c3=(-29, 5.4, .6, .6, .5))
CH = {"m1": (24, 21), "m2": (21, 18), "m3": (18, 15), "m4": (15, 9), "m5": (9, 1)}                          # chord of the wing skin at both ends of each piece


def build(hip=HIP):
    m = D.Model(SP, 1.95, shadow=.9); m.bone_scale = {f"{k}_{s}": (1, 1, v) for k, v in FOLD.items() for s in "lr"}
    sg = lambda key, a, b, role, S, **k: loft(key, S[a][:2], S[b][:2], S[a][2:], S[b][2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})
    m.add("body", None, (0, hip, 0), (BODY, 0, 0), [*sg("hip", "p0", "p1", "torso", ST, o=(0, 1)), *sg("chest", "p1", "p2", "torso", ST, o=(1, 1)), *sg("breast", "p2", "p3", "torso", ST, o=(1, 0)),
        box("mantle", (6, 2, 9), (0, 4.0, 10.5), (-4, 0, 0), "torso"), box("keel", (3, 3, 9), (0, -4.9, 10.5), (12, 0, 0), "torso")])
    m.add("tail", "body", (0, 0, -3), (10, 0, 0), [box("tail_a", (3, 3, 4), (0, .2, -2.2), (0, 0, 0), "tail"), box("tail_b", (1, 1, 4), (0, .3, -5.4), (0, 0, 0), "tail")])
    m.add("neck", "body", (0, 1, 18), (-34, 0, 0), [*sg("neck1", "n0", "n1", "neck", NK, o=(1, 1)), box("ruff", (6, 6, 4), (0, -.2, -.6), (10, 0, 0), "neck")])
    m.add("neck_2", "neck", (0, 0, 7.4), (24, 0, 0), sg("neck2", "n0", "n1", "neck", N2, o=(1, 0)))
    m.add("head", "neck_2", (0, 0, 8.2), (48, 0, 0), [
        box("skull", (5, 7, 7), (0, 0, 1), (0, 0, 0), "skull"), box("occiput", (4, 5, 4), (0, -.3, -3), (-14, 0, 0), "skull"), box("cheek", (4, 2, 6), (0, -3.6, 2.2), (0, 0, 0), "cheek"),
        *pair("brow", (1, 1, 5), (2.3, 3.0, 2.0), (6, 0, 0), "brow"),
        box("snout", (4, 3, 10), (0, -1.6, 9), (0, 0, 0), "beak"), box("ridge1", (3, 4, 11), (0, .4, 8.6), (12, 0, 0), "ridge"),
        box("beak_mid", (3, 2, 10), (0, -2.1, 18.4), (0, 0, 0), "beak"), box("ridge2", (2, 2, 11), (0, -.75, 18), (6, 0, 0), "ridge"),
        box("beak_tip", (2, 2, 9), (0, -2.1, 27.4), (-2, 0, 0), "beak"), box("beak_end", (1, 1, 5), (0, -1.9, 33.2), (-5, 0, 0), "beak")])
    m.add("jaw", "head", (0, -3, 5), (0, 0, 0), [box("jaw_main", (3, 2, 11), (0, -.95, 4.2), (-2, 0, 0), "jawbeak"), box("jaw_mid", (2, 2, 9), (0, -.75, 13), (-4, 0, 0), "jawbeak"), box("jaw_tip", (1, 1, 8), (0, -.45, 20.6), (-1, 0, 0), "jawbeak")])
    m.add("crest", "head", (0, 1.5, 0), (15, 0, 0), [*[c for i in range(2) for c in loft(f"pm_c{i + 1}", CR[f"c{i + 1}"][:2], CR[f"c{i}"][:2], CR[f"c{i + 1}"][2:], CR[f"c{i}"][2:], "crest", side=False, wt=1.0, wb=1.0, o=(.5, 1))], box("pm_c3", (1, 3, 8), (0, 4.2, -21.2), (11, 0, 0), "crest"), box("pm_c4", (1, 2, 6), (0, 5.5, -26.8), (12, 0, 0), "crest"),
        box("pf_c1", (2, 4, 6), (0, .4, -3), (-8, 0, 0), "crest"), box("pf_c2", (1, 3, 4), (0, 1.0, -6.6), (-14, 0, 0), "crest")])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.65 * k, .5, 2.0), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k)
    return m


def skin(s, n, L, k):
    """one piece of wing skin: a flat plate whose trailing edge is cut in the texture; neighbours lie a hair apart so that they never flicker"""
    c = int(math.ceil(max(CH[n]))); x = (int(n[1]) % 2 - .5) * .24
    ov = {"m2": 5}.get(n, 1); return box(f"{s}_{n}", (1, L + 1 + ov, c), (x, (ov - 1 - L) / 2, -c / 2), (0, 0, 0), "membrane", -.36 + .03 * int(n[1]), ch=CH[n], ov=ov)


def fold_skin(s, n, L, c, up):
    return box(f"{s}_{n}", (1, L, c), (0, -L / 2, c / 2 + .8), (0, 0, 0), "pro", -.3, up=up)


def wing(m, s, k):
    m.add(f"wing_{s}_1", "body", (k * 5.2, 1, 13), (W1, 0, 0), [box(f"{s}_hum", (4, 9, 5), (k * -.2, -2.8, -.2), (0, 0, 0), "arm"), box(f"{s}_delt", (3, 5, 6), (k * .3, -.6, .4), (12, 0, 0), "arm")])
    m.add(f"mem_1_{s}", f"wing_{s}_1", (0, 0, -1), (0, 0, 0), [skin(s, "m1", 8, k), fold_skin(s, "f1", 8, 5, 1)])
    m.add(f"wing_{s}_2", f"wing_{s}_1", (0, -8, 0), (W2, 0, 0), [box(f"{s}_fore", (3, 8, 4), (0, -2.8, 0), (0, 0, 0), "arm"), box(f"{s}_fore2", (2, 6, 3), (0, -8.6, 0), (0, 0, 0), "arm", .1)])
    m.add(f"mem_2_{s}", f"wing_{s}_2", (0, 0, -1), (0, 0, 0), [skin(s, "m2", 11, k), fold_skin(s, "f2", 10, 5, 0)])
    m.add(f"wing_{s}_3", f"wing_{s}_2", (0, -11, 0), (W3, 0, 0), [box(f"{s}_meta", (2, 12, 2), (0, -5.6, 0), (0, 0, 0), "arm"), box(f"{s}_knuckle", (3, 2, 3), (0, -11.2, 0), (0, 0, 0), "arm"),
        *[box(f"{s}_fing{i}", (1, 1, 3), (x, -11.8, 2.2), (26, y * k, 0), "claw") for i, (x, y) in enumerate(((-1.3 * k, 16), (0, 0), (1.3 * k, -16)))]])
    m.add(f"mem_3_{s}", f"wing_{s}_3", (0, 0, -.5), (0, 0, 0), [skin(s, "m3", 12, k)])
    m.add(f"wing_{s}_4", f"wing_{s}_3", (0, -11.5, 0), (W4, 0, 0), [box(f"{s}_ph1", (2, 23, 2), (0, -10.4, 0), (0, 0, 0), "finger", .05)])
    m.add(f"mem_4_{s}", f"wing_{s}_4", (0, 0, -.5), (0, 0, 0), [skin(s, "m4", 21, k)])
    m.add(f"wing_{s}_5", f"wing_{s}_4", (0, -21.5, 0), (-6, 0, 0), [box(f"{s}_ph2", (1, 23, 1), (0, -11.2, 0), (0, 0, 0), "finger", .1)])
    m.add(f"mem_5_{s}", f"wing_{s}_5", (0, 0, 0), (0, 0, 0), [skin(s, "m5", 21, k)])


def leg(m, s, k):
    m.add(f"{s}_leg", "body", (k * 3.0, -2, 0), (-2, 0, 0), [box(f"{s}_thigh", (3, 7, 5), (0, -2.4, 0), (0, 0, 0), "thigh"), box(f"{s}_thigh2", (3, 4, 3), (0, -7.2, 0), (0, 0, 0), "thigh", -.05)])
    m.add(f"{s}_leg_shin", f"{s}_leg", (0, -8.5, 0), (46, 0, 0), [box(f"{s}_calf", (2, 7, 3), (0, -2.8, -.3), (2, 0, 0), "shin", .05), box(f"{s}_shank", (2, 8, 2), (0, -9, 0), (0, 0, 0), "shin", -.1)])
    m.add(f"{s}_leg_foot", f"{s}_leg_shin", (0, -12.6, 0), (-20, 0, 0), [box(f"{s}_heel", (3, 1, 5), (0, -.55, .8), (0, 0, 0), "foot", .05),
        *[c for i, (x, y) in enumerate(((-1.1, 14), (0, 0), (1.1, -14))) for c in (box(f"{s}_toe{i}", (1, 1, 3), (x * k * 1.15, -.55, 4.4), (0, y * -k, 0), "foot"), box(f"{s}_nail{i}", (1, 1, 1), (x * k * 1.55, -.6, 6.2), (0, y * -k, 0), "claw", -.1))]])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = min(-p[1] for s in "lr" for c in m.parts[f"{s}_leg_foot"].cubes for p in m.cube_corners(f"{s}_leg_foot", c).values())
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    HIP = HIP
    # 0 darkest .. 6 pale belly
    RAMP = {("forest", 1): [(38, 32, 32), (54, 44, 40), (74, 58, 48), (100, 78, 60), (142, 116, 88), (200, 180, 146), (226, 212, 184)],
            ("forest", 0): [(66, 59, 53), (84, 76, 67), (102, 92, 81), (120, 109, 96), (144, 132, 116), (178, 166, 146), (198, 187, 168)],
            ("desert", 1): [(92, 56, 38), (128, 80, 50), (164, 110, 66), (194, 142, 88), (214, 172, 118), (238, 214, 172), (246, 230, 198)],
            ("desert", 0): [(126, 104, 78), (146, 122, 93), (164, 140, 109), (180, 157, 125), (196, 175, 144), (218, 201, 173), (230, 216, 192)],
            ("arctic", 1): [(62, 72, 88), (96, 108, 124), (150, 160, 172), (202, 209, 215), (226, 231, 234), (240, 243, 244), (248, 250, 250)],
            ("arctic", 0): [(104, 108, 112), (126, 130, 134), (150, 154, 157), (176, 179, 181), (198, 200, 201), (216, 218, 218), (228, 229, 229)]}
    # crest, eye; crest tip, crest band, beak, beak tip, wing skin, wing edge
    X = {("forest", 1): ((196, 54, 38), (244, 184, 56), (246, 186, 72), (96, 30, 32), (206, 168, 104), (74, 52, 42), (134, 80, 58), (62, 42, 38)),
         ("forest", 0): ((134, 114, 90), (164, 120, 62), (158, 138, 110), (104, 88, 72), (156, 138, 108), (92, 78, 66), (118, 96, 80), (76, 64, 56)),
         ("desert", 1): ((36, 140, 150), (250, 200, 70), (244, 218, 150), (22, 74, 88), (232, 180, 84), (96, 52, 36), (190, 118, 72), (112, 62, 42)),
         ("desert", 0): ((178, 146, 104), (176, 130, 70), (204, 176, 136), (144, 114, 80), (196, 166, 120), (130, 100, 72), (174, 140, 106), (132, 104, 78)),
         ("arctic", 1): ((44, 104, 196), (246, 196, 82), (238, 244, 248), (24, 52, 118), (238, 196, 92), (60, 66, 82), (168, 180, 194), (56, 64, 80)),
         ("arctic", 0): ((146, 154, 164), (164, 142, 96), (184, 190, 196), (118, 126, 136), (178, 172, 154), (112, 112, 112), (158, 164, 170), (108, 114, 122))}
    HEADC = {k: v[:2] for k, v in X.items()}

    def __init__(self, *a):
        super().__init__(*a); self.tip, self.band, self.beak, self.btip, self.mem, self.edge = self.X[(self.v, int(self.male))][2:]

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 5, 1); m = self.male
        if self.v == "desert": return (1.6 if v > .42 and (math.floor(s) + 4 * (n - .5)) % 6 < 2.4 else 0) if m else (.9 if v > .55 and vnoise(x, y, z, 4, 5) > .58 else 0)
        if self.v == "arctic": return (1.9 if v > .80 + .14 * (n - .5) else 0) if m else (1 if v > .5 and vnoise(x, y, z, 4, 5) > .6 else 0)
        return (1.5 if v > .66 + .24 * (n - .5) else 0) if m else (.9 if v > .45 and vnoise(x, y, z, 4, 5) > .6 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key; (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = face in ("east", "west"); up, fw = -q[1], -q[2]
        T = lambda t, a=.5: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "membrane":
            L = c.h - 1 - c.ov; t = ((1 - ny) * c.h - c.ov) / L; ch = c.ch[0] + (c.ch[1] - c.ch[0]) * t; back = (1 - nz) * c.d; far = ({"m1": 0, "m2": 8, "m3": 19, "m4": 31, "m5": 52}[key[2:]] + t * L) / 73
            if back > ch: return None
            col = mix(self.mem, self.ramp[4], .16 * (1 - far)); row = math.floor((1 - ny) * c.h)
            if self.v == "arctic": col = mix(self.mem, self.edge, 1 if far > .74 else .0)                                  # black wing tips, like a gull
            elif self.v == "desert" and self.male and math.floor(far * 73) % 16 < 4: col = mix(self.mem, self.edge, .45)
            elif self.v == "forest" and self.male: col = mix(col, self.edge, .55 if back > ch * .62 + 2 * (vnoise(x, y, z, 4, 3) - .5) else 0)
            if ch - back < 1.6: col = mix(self.edge, (20, 16, 16), .15)
            elif row % 4 == 0 and back > 2: col = mul(col, .87)                                                           # fibres that stiffen the skin
            return col
        if r == "pro":
            t = 1 - ny if c.up else ny; w = 1 + (c.d - 1) * t
            return None if nz * c.d > w else mul(self.mem, .9 if nz * c.d > w - 1.2 else 1.02)
        if r == "claw": return mul(self.claw(c, face, ny, nz), .62)
        if r == "finger": return mul(mix(self.edge, self.ramp[2], .35), 1.1 if (j // 2) % 5 else .9)
        if r in ("shin", "foot"): return mul(mix(self.edge, self.beak, .28), 1.08 if face in ("top", "front") else .96)
        if r == "arm": return mix(T(1.8 if "hum" in key or "delt" in key else 2.2, .5), self.mem, 0 if "hum" in key or "delt" in key else .35)
        if r == "crest":
            b = -fw + 3; L = 32 if self.male else 11; t = b / L
            if not self.male: return mul(mix(self.ridge, self.tip, .8 if t > .6 else 0), .92 if j % 3 == 2 else 1)
            base = mix(self.ridge, self.tip, 1 if t > .80 else .55 if t > .70 else 0)
            if t < .12: base = mix(self.ramp[1], self.ridge, .5)
            if self.v == "desert" and .12 < t < .8 and math.floor(b + up * .6) % 6 < 2: base = self.band
            elif self.v == "forest" and up < 1.6 + 5.4 * t - 1.2 and t < .7: base = mix(self.ridge, self.band, .7)      # dark lower half
            elif self.v == "arctic" and .3 < t < .42: base = self.tip
            return mul(base, .93 if face != "top" and math.floor(b) % 4 == 0 else 1.0)
        if r in ("beak", "ridge", "jawbeak"):
            if r == "beak" and face == "bottom" or r == "jawbeak" and face == "top": return mul(MOUTH, 1.1)
            f = (fw + (5 if r == "jawbeak" else 0) - 4) / 31; col = mix(self.beak, self.btip, 1 if f > .74 else .5 if f > .64 else 0)
            if r == "ridge": return mul(mix(col, self.ridge, (.75 if self.male else .3) if key == "ridge1" and f < .3 else 0), 1.08 if face == "top" else 1)
            if key == "snout" and side and j == 0 and 4 <= (i if side and nr[0] > 0 else rw - 1 - i) <= 6: return mul(self.ramp[0], .5)      # nostril opening
            if side and r == "beak" and j == rh - 1: return mul(mix(col, self.btip, .55), .9)                               # lip line
            return mul(col, .9 if r == "jawbeak" else 1)
        if r in ("lid", "brow"): return mul(self.ramp[1], .95)
        if r == "cheek": return MOUTH if face == "front" else T(5, .3)
        if r == "skull":
            a = i if nr[0] > 0 else rw - 1 - i
            if key == "skull" and side:
                E = {(1, 2): (16, 11, 10), (2, 2): self.eye, (3, 2): mul(self.eye, 1.05), (1, 3): (16, 11, 10), (2, 3): mul(self.eye, .82), (3, 3): mul(self.eye, .78)}
                if (a, j) in E: return E[(a, j)]
                if 0 <= a <= 4 and 1 <= j <= 4: return mix(self.ramp[1], self.ridge, .8) if self.male else mul(self.ramp[0], .9)
            return T(5 if up < -2 else 3.2 if up < 1 and key == "occiput" else 1.4 if up > 1 else 2.4, .3)
        S, zz, yy = (ST, fw, up) if bone in ("body", "tail", "l_leg", "r_leg") else (NK if bone == "neck" else N2, fw, up)
        if bone == "tail": zz -= 3
        if r == "thigh": return T(2 + (ny < .3), .3)
        N = sorted(S.values()); g = lambda e: interp([(p[0], p[e]) for p in N], zz); v = max(0, min(1, (yy - g(1) + g(3)) / (g(2) + g(3))))
        s = zz + (0 if S is ST else 20 if S is NK else 28); t = interp(self.TONE, v) - self.marks(s, v, x, y, z)
        fur = .45 if side and (j + int(3 * rnd(i // 2, 5, ord(key[0])))) % 4 == 0 else 0                                    # short fuzz in tufts, two pixels wide
        return T(max(0, round(t * 2) / 2 - fur - .01), .3)
