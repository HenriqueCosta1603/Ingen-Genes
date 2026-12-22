"""InGen Genes 2.0.67 - Dimorphodon macronyx. Few sharp blocks, crow sized body.
Identity: a head that looks too big for the animal: deep, short, puffin-like skull; long stiff tail held straight behind.
Small details: two kinds of teeth (long fangs in front, tiny ones behind), sunken skull windows, big hand claws, small leaf at the tail tip.
Against the Pteranodon: teeth, deep short snout, no crest, long tail, short palm and shorter broader wings.
Male: striped bill and larger tail leaf (hypothesis). pm_/pf_ cubes belong to one sex."""
from kit67 import *
from skin import *
SP, HIP, SCALE, FLYER = "dimorphodon", 19.6, .332, True
SHUT = (0, 0, 0); SHUTX = .95
FOLD = {"mem_1": .12, "mem_2": .24, "mem_3": .14, "mem_4": .26, "mem_5": .40}
BODY, W1, W2, W3, W4, W5, L1, L2, L3 = -10, 24, -24, 10, 128, -6, -8, 46, -28
FLY, SLEEP, REST, DRINK, SPEED, LIETAIL = (28, -7, -35), (40, -12, -4), (0, 0, -12), (21, -46), (.46, 1.25, .22), -3
#                                # same joints as before: every wing joint folds in the plane of the wing
ST = dict(p0=(-5, 0, 2.2, 2.4, 2.0), p1=(2, 0, 3.0, 3.8, 3.1), p2=(8.5, .1, 3.9, 5.2, 4.2), p3=(13, .7, 3.1, 3.8, 3.1))       # body: (z, y, up, down, half width) in the bone
NK = dict(n0=(-2.5, -.1, 3.2, 3.5, 2.8), n1=(5.6, 0, 2.6, 2.9, 2.3)); N2 = dict(n0=(-1, 0, 2.6, 2.9, 2.0), n1=(5.2, 0, 2.4, 2.7, 1.9))
CH = {"m1": (17, 15.4), "m2": (15.4, 13.6), "m3": (13.6, 13.4), "m4": (13.4, 8), "m5": (8, 1)}


def build(hip=HIP):
    m = D.Model(SP, .65, shadow=.35); m.bone_scale = {f"{k}_{s}": (1, 1, v) for k, v in FOLD.items() for s in "lr"}
    sg = lambda key, a, b, role, S, **k: loft(key, S[a][:2], S[b][:2], S[a][2:], S[b][2:], role, side=False, **{**dict(wt=1.0, wb=.8), **k})
    m.add("body", None, (0, hip, 0), (BODY, 0, 0), [*sg("hip", "p0", "p1", "torso", ST, o=(0, 1)), *sg("chest", "p1", "p2", "torso", ST, o=(1, 1)), *sg("breast", "p2", "p3", "torso", ST, o=(1, 0)),
        box("mantle", (6, 2, 7), (0, 3.2, 7.4), (-5, 0, 0), "torso"), box("keel", (3, 2, 6), (0, -4.7, 7.6), (10, 0, 0), "torso")])
    m.add("tail", "body", (0, 0, -3.5), (8, 0, 0), [box("tail_a", (3, 3, 9), (0, -.1, -4), (-2, 0, 0), "tail")])
    m.add("tail_2", "tail", (0, -.2, -7.5), (2, 0, 0), [box("tail_b", (2, 2, 14), (0, 0, -6.4), (0, 0, 0), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -12.5), (2, 0, 0), [box("tail_c", (1, 1, 15), (0, 0, -7), (0, 0, 0), "tail", .1), box("pm_vane", (1, 7, 11), (0, 0, -14), (0, 0, 0), "vane", -.25), box("pf_vane", (1, 5, 8), (0, 0, -13.5), (0, 0, 0), "vane", -.25)])
    m.add("neck", "body", (0, .5, 10), (-40, 0, 0), [*sg("neck1", "n0", "n1", "neck", NK, o=(1, 1)), box("ruff", (6, 6, 4), (0, -.3, .2), (14, 0, 0), "neck")])
    m.add("neck_2", "neck", (0, 0, 5), (15, 0, 0), sg("neck2", "n0", "n1", "neck", N2, o=(1, 0)))
    m.add("head", "neck_2", (0, 0, 4.4), (45, 0, 0), [
        box("skull", (5, 8, 6), (0, -.5, 1), (0, 0, 0), "skull", .07), box("occiput", (4, 6, 4), (0, -.4, -2.6), (-16, 0, 0), "skull", .14), *pair("brow", (1, 1, 5), (2.3, 3.0, 1.6), (6, 0, 0), "brow"),
        box("snout", (4, 3, 9), (0, -1.0, 8), (0, 0, 0), "bill"), box("ridge", (3, 6, 9), (0, .75, 7.2), (9, 0, 0), "bill"), box("bill_tip", (3, 5, 4), (0, -.7, 12.2), (20, 0, 0), "bill"), box("bill_end", (2, 3, 2), (0, -1.5, 14.2), (26, 0, 0), "bill"),
        *[c for i, (z, x, h) in enumerate(((13.9, .9, 2), (12.3, 1.35, 3), (10.6, 1.6, 2))) for c in pair(f"fang{i}", (1, h, 1), (x, -2.2 - h / 2, z), (-8, 0, 0), "tooth", -.14)], *[c for i in range(3) for c in pair(f"small{i}", (1, 1, 1), (1.7, -2.7, 8.9 - 1.7 * i), (0, 0, 0), "tooth", -.2)]])
    m.add("jaw", "head", (0, -2.5, 4), (0, 0, 0), [box("jaw_main", (3, 2, 9), (0, -.93, 3.8), (0, 0, 0), "jawbill"), box("jaw_tip", (2, 2, 4), (0, -1.0, 8.6), (-4, 0, 0), "jawbill"), box("tongue", (1, 1, 8), (0, .0, 4.6), (0, 0, 0), "tongue", -.1)])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.65 * k, .5, 1.5), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k)
    return m


def skin(s, n, L, k):
    """one piece of wing skin: a flat plate whose trailing edge is cut in the texture; neighbours lie a hair apart so that they never flicker"""
    c = int(math.ceil(max(CH[n]))); x = (int(n[1]) % 2 - .5) * .24
    ov = {"m2": 4, "m3": 3, "m4": 2}.get(n, 1); H = round(L + 1 + ov); return box(f"{s}_{n}", (1, H, c), (x, ov - H / 2, -c / 2), (0, 0, 0), "membrane", -.36 + .03 * int(n[1]), ch=CH[n], ov=ov)


def fold_skin(s, n, L, c, up):
    return box(f"{s}_{n}", (1, L, c), (0, -L / 2, c / 2 + .8), (0, 0, 0), "pro", -.3, up=up)


def wing(m, s, k):
    m.add(f"wing_{s}_1", "body", (k * 4.3, .5, 9), (W1, 0, 0), [box(f"{s}_hum", (3, 9, 4), (0, -2.8, 0), (0, 0, 0), "arm"), box(f"{s}_delt", (3, 5, 5), (k * .2, -.6, .2), (8, 0, 0), "arm")])
    m.add(f"mem_1_{s}", f"wing_{s}_1", (0, 0, -1), (0, 0, 0), [skin(s, "m1", 7.5, k), fold_skin(s, "f1", 7, 4, 1)])
    m.add(f"wing_{s}_2", f"wing_{s}_1", (0, -7.5, 0), (W2, 0, 0), [box(f"{s}_fore", (3, 6, 4), (0, -2.0, 0), (0, 0, 0), "arm", -.1), box(f"{s}_fore2", (2, 7, 3), (0, -7.6, 0), (0, 0, 0), "arm", .1)])
    m.add(f"mem_2_{s}", f"wing_{s}_2", (0, 0, -1), (0, 0, 0), [skin(s, "m2", 11, k), fold_skin(s, "f2", 10, 4, 0)])
    m.add(f"wing_{s}_3", f"wing_{s}_2", (0, -11, 0), (W3, 0, 0), [box(f"{s}_palm", (3, 4, 3), (0, -1.6, 0), (0, 0, 0), "arm"),
        *[c for i, (x, y) in enumerate(((-1.2 * k, 14), (0, 0), (1.2 * k, -14))) for c in (box(f"{s}_fing{i}", (1, 1, 3), (x, -3.0, 2.2), (6, y * k, 0), "foot"), box(f"{s}_claw{i}", (1, 2, 1), (x * 1.35, -3.0, 4.2), (30, y * k, 0), "claw", -.08))]])
    m.add(f"mem_3_{s}", f"wing_{s}_3", (0, 0, -.5), (0, 0, 0), [skin(s, "m3", 2, k)])
    m.add(f"wing_{s}_4", f"wing_{s}_3", (k * .6, -2, -.5), (W4, 0, 0), [box(f"{s}_ph1", (2, 18, 2), (0, -8, 0), (0, 0, 0), "finger", .05)])
    m.add(f"mem_4_{s}", f"wing_{s}_4", (0, 0, -.5), (0, 0, 0), [skin(s, "m4", 16.5, k)])
    m.add(f"wing_{s}_5", f"wing_{s}_4", (0, -16.5, 0), (W5, 0, 0), [box(f"{s}_ph2", (1, 18, 1), (0, -8.6, 0), (0, 0, 0), "finger", .1)])
    m.add(f"mem_5_{s}", f"wing_{s}_5", (0, 0, 0), (0, 0, 0), [skin(s, "m5", 16.5, k)])


def leg(m, s, k):
    m.add(f"{s}_leg", "body", (k * 3.0, -2.1, 0), (L1, 0, 0), [box(f"{s}_thigh", (3, 7, 5), (0, -2.0, 0), (0, 0, 0), "thigh"), box(f"{s}_thigh2", (3, 4, 3), (0, -6.4, 0), (0, 0, 0), "thigh", -.05)])
    m.add(f"{s}_leg_shin", f"{s}_leg", (0, -7.5, 0), (L2, 0, 0), [box(f"{s}_calf", (2, 6, 3), (0, -2.4, -.3), (2, 0, 0), "shin", .05), box(f"{s}_shank", (2, 7, 2), (0, -7.6, 0), (0, 0, 0), "shin", -.1)])
    m.add(f"{s}_leg_foot", f"{s}_leg_shin", (0, -10.6, 0), (L3, 0, 0), [box(f"{s}_heel", (3, 1, 5), (0, -.55, .8), (0, 0, 0), "foot", .05),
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
    RAMP = {("forest", 1): [(24, 24, 28), (36, 35, 39), (52, 49, 52), (74, 69, 68), (124, 114, 104), (196, 184, 160), (226, 216, 194)],
            ("forest", 0): [(58, 50, 45), (76, 66, 58), (95, 83, 73), (114, 100, 88), (138, 123, 108), (174, 160, 141), (196, 183, 164)],
            ("desert", 1): [(98, 62, 40), (132, 84, 52), (166, 112, 68), (194, 142, 90), (216, 174, 120), (240, 218, 174), (247, 233, 202)],
            ("desert", 0): [(122, 98, 74), (142, 116, 88), (160, 134, 104), (176, 151, 120), (194, 170, 139), (217, 198, 169), (230, 215, 190)],
            ("arctic", 1): [(56, 66, 80), (84, 96, 112), (118, 131, 146), (152, 163, 175), (190, 198, 205), (226, 231, 234), (242, 245, 246)],
            ("arctic", 0): [(96, 100, 104), (118, 122, 126), (140, 144, 147), (162, 165, 167), (186, 188, 189), (208, 210, 210), (222, 224, 223)]}
    # bill main colour, eye; bill second colour, bill base, tail leaf, bill tip, wing skin, wing edge
    X = {("forest", 1): ((226, 108, 32), (246, 196, 60), (246, 200, 84), (52, 46, 50), (226, 108, 32), (232, 172, 60), (122, 72, 50), (44, 34, 34)),
         ("forest", 0): ((132, 112, 88), (158, 116, 60), (146, 126, 100), (104, 88, 72), (118, 98, 78), (98, 82, 68), (110, 90, 76), (70, 58, 52)),
         ("desert", 1): ((38, 138, 146), (248, 202, 74), (236, 196, 118), (176, 112, 60), (38, 138, 146), (74, 48, 38), (188, 114, 70), (106, 60, 42)),
         ("desert", 0): ((178, 144, 102), (164, 122, 66), (192, 160, 118), (150, 118, 84), (156, 124, 90), (128, 98, 70), (170, 136, 102), (126, 98, 74)),
         ("arctic", 1): ((190, 48, 68), (242, 194, 86), (240, 236, 230), (62, 72, 88), (190, 48, 68), (232, 206, 150), (128, 140, 158), (54, 62, 78)),
         ("arctic", 0): ((156, 152, 146), (156, 136, 92), (170, 168, 162), (120, 124, 128), (132, 138, 144), (108, 110, 114), (146, 152, 158), (98, 104, 112))}
    HEADC = {k: v[:2] for k, v in X.items()}

    def __init__(self, *a):
        super().__init__(*a); self.tip, self.band, self.leaf, self.btip, self.mem, self.edge = self.X[(self.v, int(self.male))][2:]

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 5, 1); m = self.male
        if self.v == "desert": return (1.6 if v > .42 and (math.floor(z) + 4 * (n - .5)) % 7 < 2.6 else 0) if m else (.9 if v > .55 and vnoise(x, y, z, 4, 5) > .58 else 0)
        if self.v == "arctic": return (1.9 if v > .80 + .14 * (n - .5) else 0) if m else (1 if v > .5 and vnoise(x, y, z, 4, 5) > .6 else 0)
        return (1.2 if v > .40 + .24 * (n - .5) else 0) if m else (.9 if v > .45 and vnoise(x, y, z, 4, 5) > .6 else 0)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key; (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = face in ("east", "west"); up, fw = -q[1], -q[2]
        T = lambda t, a=.5: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "membrane":
            L = c.h - 1 - c.ov; t = ((1 - ny) * c.h - c.ov) / L; ch = c.ch[0] + (c.ch[1] - c.ch[0]) * t; back = (1 - nz) * c.d; far = ({"m1": 0, "m2": 7.5, "m3": 18.5, "m4": 20.5, "m5": 37}[key[2:]] + t * L) / 54
            if back > ch: return None
            col = mix(self.mem, self.ramp[4], .16 * (1 - far)); row = math.floor((1 - ny) * c.h)
            if self.v == "arctic": col = mix(self.mem, self.edge, 1 if far > .70 else .0)                                  # black wing tips, like a gull
            elif self.v == "desert" and self.male and math.floor(far * 54) % 16 < 4: col = mix(self.mem, self.edge, .45)
            elif self.v == "forest" and self.male: col = mix(col, self.edge, .55 if back > ch * .62 + 2 * (vnoise(x, y, z, 4, 3) - .5) else 0)
            if ch - back < 1.6: col = mix(self.edge, (20, 16, 16), .15)
            elif row % 4 == 0 and back > 2: col = mul(col, .87)                                                           # fibres that stiffen the skin
            return col
        if r == "pro":
            t = 1 - ny if c.up else ny; w = 1 + (c.d - 1) * t
            return None if nz * c.d > w else mul(self.mem, .9 if nz * c.d > w - 1.2 else 1.02)
        if r == "claw": return mul(self.claw(c, face, ny, nz), .62)
        if r == "finger": return mul(mix(self.edge, self.ramp[2], .35), 1.1 if (j // 2) % 5 else .9)
        if r in ("shin", "foot"): return mul(mix(self.edge, self.mem, .4), 1.08 if face in ("top", "front") else .96)
        if r == "arm": return mix(T(1.8 if "hum" in key or "delt" in key else 2.2, .5), self.mem, 0 if "hum" in key or "delt" in key else .35)
        if r == "vane":
            a, b = abs((1 - nz) * c.d - c.d * .5 + .01) / (c.d * .5), abs(up) / (c.h * .5)                                      # a leaf standing on the tail tip
            return None if a + b > 1.12 or not side else mul(self.leaf if not self.male or math.floor(nz * c.d) % 4 < 3 else self.band, .85 if a + b > .85 else 1)
        if r == "tooth": return (236, 228, 204) if ny > .35 else (206, 190, 158)
        if r == "tongue": return TONGUE
        if r in ("bill", "jawbill"):
            if r == "bill" and face == "bottom" or r == "jawbill" and face == "top": return mul(MOUTH, 1.05)
            f = fw + (4 if r == "jawbill" else 0); h = up - (2.5 if r == "jawbill" else 0); B = self.ridge
            if self.male:
                if self.v == "forest": col = self.band if f < 5.4 else B if f < 7.6 else self.tip if f < 9 else B if f < 12 else self.btip          # upright stripes
                elif self.v == "desert": col = self.btip if f > 14 else B if h > .5 - .12 * (f - 4) else self.tip                             # two tones lengthwise
                else: col = self.band if f < 5.4 else self.tip if 9 <= f < 10.6 else B if f < 13.4 else self.btip                              # one white ring
            else: col = self.btip if f > 13 else self.tip if h > .4 else B
            if r == "bill" and side and 5.4 < f < 9 and -.6 < h < 2.4 - .5 * (f - 5.4): return mix(mul(col, .62), self.ramp[1], .25)            # skin sunk into the skull window
            if r == "bill" and key == "ridge" and 9.4 < f < 11.2 and .4 < h < 1.6: return mul(self.ramp[0], .5)                                          # nostril
            if side and key in ("snout", "bill_tip") and j == rh - 1: return mul(mix(col, self.ramp[0], .6), .9)                                 # lip line
            return mul(col, .88 if r == "jawbill" else 1.05 if face == "top" else 1)
        if r in ("lid", "brow"): return mul(self.ramp[1], .95)
        if r == "cheek": return MOUTH if face == "front" else T(5, .3)
        if r == "skull":
            a = i if nr[0] > 0 else rw - 1 - i
            if key == "skull" and side:
                E = {(1, 2): (16, 11, 10), (2, 2): self.eye, (3, 2): mul(self.eye, 1.05), (1, 3): (16, 11, 10), (2, 3): mul(self.eye, .82), (3, 3): mul(self.eye, .78)}
                if (a, j) in E: return E[(a, j)]
                if 0 <= a <= 4 and 1 <= j <= 4: return mix(self.ramp[1], self.ridge, .8) if self.male else mul(self.ramp[0], .9)
            return T(5 if up < -1.5 or self.male and self.v == "forest" and key == "occiput" and up < .5 else 1.4 if up > 1 else 2.2, .3)
        S, zz, yy = (ST, fw, up) if bone in ("body", "tail", "tail_2", "tail_3", "l_leg", "r_leg") else (NK if bone == "neck" else N2, fw, up)
        if r == "tail": zz = -4 - z % 1; yy = up * 2.2 / c.h * 2
        if r == "thigh": return T(2 + (ny < .3), .3)
        N = sorted(S.values()); g = lambda e: interp([(p[0], p[e]) for p in N], zz); v = max(0, min(1, (yy - g(1) + g(3)) / (g(2) + g(3))))
        s = zz + (0 if S is ST else 20 if S is NK else 28); t = interp(self.TONE, v) - self.marks(s, v, x, y, z)
        fur = .45 if side and (j + int(3 * rnd(i // 2, 5, ord(key[0])))) % 4 == 0 else 0                                    # short fuzz in tufts, two pixels wide
        return T(max(0, round(t * 2) / 2 - fur - .01), .3)
