"""InGen Genes, new dinosaur no. 14 - Suchomimus tenerensis. Few sharp blocks; outline measured on the silhouette by S. Hartman
(phylopic.org 909b5f69), used only to take measurements; bones after Sereno et al. (1998, Science 282) and Fabbri et al. (2022).
Identity: a very long, low and narrow crocodile snout with a wider tip, over a long body with a low sail that is highest above the hips and runs on along the tail.
Small details: notch behind the tip where the longest teeth stand, nostrils far back, one low knob before the eyes, about 120 small teeth,
heavy fore arms with a big elbow, hooked thumb claw of 19 cm, straight strong legs.
Against the Baryonyx: longer and heavier, the sail, longer snout, no crest; against the Spinosaurus: sail a third as high and over the hips, long legs, no paddle tail.
Fact: 9.5 to 11 m, 2.5 to 3.8 t; Niger, 112 million years ago, beside the Ouranosaurus; hollow bones, so it waded and did not dive.
Guess: colours, standing still with the snout in the water like a heron."""
from kit67 import *
from skin import *
import giga as G2
SP, HIP, SCALE = "suchomimus", 32.4, 1.1
SHUT = (0, -2.0, 0); DIPS = ("angle", "catch")
SHOW = ("walk", "run", "angle", "catch", "attack", "display"); LABEL = dict(angle="pesca parado", catch="pega o peixe", attack="morde e engancha", display="mostra a vela")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:bone", 2, 5), ("minecraft:cod", 1, 3)], guide="forest",
    parts=dict(skull=5, jaw=4, tooth=8, claw=6, spine=7, ribcage=3, pelvis=3, tail=5, hindlimb=4, forelimb=4, egg=1),
    java=["size(10.3, 3.1, 1.7, 0.86, 0.6)", "body(3000, 7.5, 16)", "egg(EggSize.LARGE, 12500, 0x4A4C3A, 0xD0A440)",
          "life(Diet.PISCIVORE, Social.SOLITARY, Hunt.FISHER, Activity.DIURNAL, 40, 20, Defense.FIGHT)", "strike(6, 24)", "famousFor(SourceType.TOOTH)", "angles()"],
    pt=("Suchomimus", "Cretáceo Inf. · Piscívoro", "Pesca parado, com o focinho dentro da água, e fisga o peixe num bote. Correr por perto espanta a pesca.\n\nDNA: Pântano. O dente fóssil é 3x mais provável de ser dele."),
    en=("Suchomimus", "Early Cretaceous · Piscivore", "It fishes standing still, snout in the water, and snaps up the fish. Running close by scares them away.\n\nDNA: Swamp. Fossil teeth are 3x more likely to be his."))
CYCLE = dict(walk=(1.4, .80, .67, .15, .04, .020, 0, 3.5, 30), run=(.64, 1.0, .43, .26, .08, .034, 5, 2.5, 40), stalk=(1.9, .78, .74, .16, .12, .005, 4, 2, 22),
             t=1.3, tail=(1, 1, 1.1, 1.1), wave=5, strike="hook")
# z, y, up, down, half width; 6.8 px of the silhouette = 1 px; the sail stands on top of it
ST = dict(t6=(-81, 25.0, .6, .6, .6), t5=(-67, 30.2, 1.0, 1.1, 1.0), t4=(-52, 33.4, 1.8, 1.8, 1.5), t3=(-40, 33.2, 2.6, 3.0, 2.2), t2=(-25, 33, 3.7, 5.1, 3.2), t1=(-10, 33, 5.4, 7.2, 4.6),
          h1=(4, 32.4, 6.6, 9.8, 5.4), b1=(14, 32.4, 6.8, 10.2, 6.0), b2=(24, 32.4, 6.6, 9.0, 5.6), b3=(31, 33, 5.6, 6.6, 4.2))
NK = dict(n0=(28, 32.6, 6.8, 7.8, 4.7), n1=(38, 36.6, 4.6, 4.8, 3.3), n2=(48, 41.0, 3.9, 4.6, 2.8))
PIV = dict(body=(0, 32.4), tail_1=(-10, 33), tail_2=(-25, 33), tail_3=(-40, 33.2), tail_4=(-52, 33.4), neck_1=(30, 33.6), neck_2=(38.5, 37.0), head=(47.4, 41.2))
TOP = [(-53, 35.4), (-40, 37.0), (-25, 39.2), (-12, 42.6), (-3, 44.6), (6, 45.0), (15, 43.8), (23, 41.8), (31, 39.0)]


def spine_y(z): return interp([(s[0], s[1] + s[2]) for s in sorted(ST.values())], z)


def sail(bone, i, w=2):
    pz, py = PIV[bone]; (za, ya), (zb, yb) = TOP[i], TOP[i + 1]; L = math.hypot(zb - za, yb - ya); a = math.atan2(yb - ya, zb - za); f = np.array([0, math.sin(a), math.cos(a)]); up = np.array([0, math.cos(a), -math.sin(a)])
    zm = (za + zb) / 2; top = np.array([0, (ya + yb) / 2, zm]); H = max(3, round(top[1] - spine_y(zm) + 2)); rot = (-math.degrees(a), 0, 0); o = np.array([0, py, pz])
    c = [box(f"sail{i}", (w, H, L + 1.4), top - up * (H / 2) - o, rot, "sail", .02 * (i % 3))]
    if w == 2: r = max(2, round(H * .5)); c.append(box(f"root{i}", (4, r, L + 1.4), top - up * (H - r / 2) - o, rot, "root", .02 * (i % 3)))
    return c


def build(hip=HIP):
    m = D.Model(SP, 3.1, shadow=1.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.9, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *[c for i in range(3, 8) for c in sail("body", i)], *pair("shoulder", (2, 8, 6), (5.0, -3.6, 25.4), (-20, 8, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 0), ob=2))
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)) + sail("tail_1", 2))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)) + sail("tail_2", 1))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)) + sail("tail_3", 0, 1))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -2.4; 23 px long, slopes down"""
    up = [(6.4, 1, 1.9), (8.0, 1, 1.85), (9.6, 1, 1.8), (11.2, 1, 1.4), (12.8, 2, 1.35), (14.4, 2, 1.35), (18.9, 2, 1.6), (20.4, 2, 1.6)]
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (17, 0, 0), [
        box("skull", (5, 6, 6), (0, .5, 2.4), (0, 0, 0), "skull"), box("occiput", (4, 5, 4), (0, .2, -1.2), (-20, 0, 0), "skull"),
        *pair("brow", (1, 2, 5), (2.4, 3.0, 3.6), (6, 0, -8), "brow"), box("nasal", (1, 2, 5), (0, 2.9, 7.2), (14, 0, 0), "nasal"),
        box("lacrimal", (4, 5, 6), (0, -.1, 8.0), (9, 0, 0), "snout"), box("snout", (3, 4, 6), (0, -1.0, 13.4), (5, 0, 0), "snout"),
        box("neckline", (2, 2, 3), (0, -1.1, 16.9), (2, 0, 0), "snout"), box("rosette", (4, 3, 4), (0, -1.6, 19.8), (8, 0, 0), "snout"),
        box("masseter", (4, 4, 6), (0, -3.0, 1.6), (0, 0, 0), "cheek"),
        *[c for i, (z, n, x) in enumerate(up) for c in pair(f"tooth{i}", (1, n, 1), (x, -2.3 - n / 2 - (z > 18) * .5, z), (6, 0, 0), "tooth", -.16)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.2 * k, 3.4, 3.4), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.08)])
    m.add("jaw", "head", (0, -2.6, 1.0), (0, 0, 0), [
        box("jaw", (4, 2, 8), (0, -1.2, 6.0), (-3, 0, 0), "jaw"), box("jawfront", (2, 2, 7), (0, -.9, 13.0), (1, 0, 0), "jaw"), box("chin", (3, 2, 5), (0, -1.5, 17.8), (0, 0, 0), "jaw"),
        box("tongue", (2, 1, 8), (0, .1, 8.4), (0, 0, 0), "tongue"),
        *[c for i, (z, x) in enumerate(((7.2, 1.4), (8.8, 1.4), (11.6, .9), (13.4, .9), (17.0, 1.1), (18.6, 1.1))) for c in pair(f"ltooth{i}", (1, 1, 1), (x, .1, z), (0, 0, 0), "tooth", -.2)]])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 5.2, -5.0, 25.6), (24, 0, k * 5), [box(f"{s}_upper", (3, 9, 5), (k * .4, -3.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -7.0, 0), (-72, 0, 0), [box(f"{s}_lower", (3, 7, 4), (0, -2.8, 0), (0, 0, 0), "arm"), box(f"{s}_elbow", (2, 3, 3), (0, .8, -1.4), (20, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.0, 0), (28, 0, 0), [
        box(f"{s}_palm", (3, 3, 4), (0, -1, 0), (0, 0, 0), "arm"), box(f"{s}_f1", (2, 3, 2), (-k * 1.5, -2.2, 1.5), (-24, 0, -k * 12), "arm"), box(f"{s}_f2", (1, 3, 1), (k * .3, -3.2, .1), (-6, 0, 0), "arm"), box(f"{s}_f3", (1, 2, 1), (k * 1.3, -2.8, -.8), (4, 0, k * 6), "arm"),
        box(f"{s}_c1", (1, 3, 2), (-k * 2.0, -4.3, 2.3), (-16, 0, 0), "claw"), box(f"{s}_c1b", (1, 3, 1), (-k * 2.0, -6.3, 2.2), (22, 0, 0), "claw", -.06),
        box(f"{s}_c2", (1, 2, 1), (k * .3, -5.2, -.1), (22, 0, 0), "claw", -.05), box(f"{s}_c3", (1, 2, 1), (k * 1.5, -4.4, -1.0), (24, 0, 0), "claw", -.05)])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.4, hip, 0), (-34, 0, 0), [
        *loft(f"{s}_th1", (-.6, 4.4), (0, -4.8), (4.8, 5.4, 2.7), (5.8, 5.8, 3.1), "thigh", o=(0, 1), wt=.94, wb=.82, xc=(-k * .6, k * .4), **q),
        *loft(f"{s}_th2", (0, -4.8), (0, -14.4), (5.8, 5.8, 2.9), (3.0, 3.2, 2.1), "thigh", o=(1, 1), wt=.96, wb=.82, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -14.2, 0), (62, 0, 0), [box(f"{s}_calf", (4, 9, 6), (k * .2, -2.4, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 10, 4), (k * .2, -8.8, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -13.0, 0), (-48, 0, 0), [box(f"{s}_meta", (3, 9, 4), (k * .1, -3.7, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (5, 2, 4), (0, -1.0, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 7), ("2", -k * 1.9, 20, 5), ("4", k * 1.9, -20, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + .9) + (0, -1.4, 0), (0, ya, 0), "claw", -.05)]
    t += [box(f"{s}_hallux", (1, 2, 2), (-k * 2.3, -.9, -2.0), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a patient fisher: long still poses, then one quick strike"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Sucho(A.Maker):
        def attack(self):
            super().attack(); self.angle()

        def angle(self):
            """angle: legs apart, only the snout goes into the water, up to the nostrils; it feels for fish with slow sweeps.  catch: strikes sideways, jerks up, tosses the fish back"""
            s, arms, tail = self.stand, self.arms, self.tail; base = s(-.10, (.16, -.12)); low = self.reach(base, 38, gap=-5, jaws=8); lean = low["body"][0]
            still = lambda t: add(base, low, neck(0, 0, 5 * S(t), 5 * S(t)), jaw(1.5 * S(2 * t)), arms(10 + 1.5 * S(2 * t), 6, 10), tail(-.35 * lean, 2.5, t))
            self.put("angle", 7.0, still, 56)
            up = add(s(-.04, (.12, -.09)), body(-6), arms(20, 14, 6))
            k = keyed([(0, still(0)), (.10, add(still(0), neck(-7, 3), jaw(20))), (.18, add(base, body(lean + 4), neck(low["neck_1"][0] / .6 + 3, low["head"][0] - 7, 14, 16, -16), jaw(26), arms(34, 10, 20))),
                       (.235, add(base, body(lean + 4), neck(low["neck_1"][0] / .6 + 3, low["head"][0] - 7, 18, 20, -20), jaw(4), arms(48, 0, 30, 20))),
                       (.40, add(up, neck(-26, -6, 6, 8), jaw(6))), (.50, add(up, neck(-30, -26), jaw(30))), (.57, add(up, neck(-26, -34), jaw(5))), (.68, add(up, neck(-28, -30), jaw(9))), (.76, add(up, neck(-24, -22), jaw(3))), (1, still(0))])
            self.put("catch", 2.0, lambda t: add(k(t), tail(-.35 * k(t)["body"][0], 4, t)), 48, False)
            print("angle: snout ahead of the hips", round(self.ahead(still(0)), 2), "blocks; catch closes on tick", round(.235 * 2 * 20, 1))

        def clear(self, a):
            """fishing takes place at the edge of the water: there the snout may go DIP pixels below the floor"""
            if a not in (self.A["angle"], self.A["catch"]): return super().clear(a)
            keys = a["bones"]["root"]["position"]
            for k in keys: keys[k][1] += self.DIP
            super().clear(a)
            for k in keys: keys[k][1] = round(keys[k][1] - self.DIP, 3)
        DIP = 7

        def ahead(self, pose):
            rot = {b: v for b, v in pose.items() if b != "root"}
            return max(-p[2] for c in self.m.parts["head"].cubes for p in self.m.cube_corners("head", c, rot).values()) * self.px

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            # threat: broadside, sail tilted at the rival, jaws open, thumb claws spread
            self.put("display", 2.8, lambda t: add(s(-.04 + .012 * S(2 * t)), body(-7, 8 * S(t), 5 * S(t)), jaw(26 + 5 * S(3 * t)), neck(-14, 10, -12, -16 + 8 * S(t)), arms(34 + 4 * S(2 * t), 34, -8, -10), tail(5, 11, t)), 48)
    return Sucho(sp)


class Coat(G2.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: Nile monitor (black olive, bands of yellow rings); desert: osprey (brown above, white below, dark stripe through the eye); tundra: grey heron
    RAMP = {("forest", 1): [(24, 26, 23), (42, 45, 37), (62, 65, 50), (84, 85, 62), (114, 108, 74), (190, 170, 108), (220, 204, 150)],
            ("forest", 0): [(52, 51, 42), (70, 68, 55), (88, 85, 68), (106, 102, 82), (128, 122, 99), (164, 154, 124), (189, 180, 150)],
            ("desert", 1): [(48, 33, 26), (80, 56, 41), (110, 80, 58), (138, 106, 78), (178, 148, 116), (234, 222, 200), (247, 241, 227)],
            ("desert", 0): [(92, 74, 60), (118, 97, 79), (141, 119, 98), (161, 139, 117), (184, 164, 141), (214, 200, 180), (228, 217, 200)],
            ("arctic", 1): [(34, 40, 50), (68, 78, 92), (100, 112, 126), (132, 144, 156), (168, 178, 186), (224, 228, 228), (242, 244, 242)],
            ("arctic", 0): [(74, 78, 83), (95, 100, 105), (115, 120, 125), (136, 141, 145), (162, 166, 168), (200, 202, 200), (218, 219, 216)]}
    # sail: foot, middle, edge, bars; eye
    X = {("forest", 1): ((92, 80, 44), (204, 156, 58), (34, 34, 28), (52, 48, 34), (226, 176, 66)), ("forest", 0): ((92, 88, 68), (140, 126, 86), (92, 86, 66), (102, 96, 74), (190, 150, 80)),
         ("desert", 1): ((120, 66, 42), (182, 88, 46), (240, 224, 192), (96, 50, 34), (234, 186, 72)), ("desert", 0): ((146, 118, 96), (172, 130, 100), (208, 190, 166), (138, 110, 88), (198, 158, 88)),
         ("arctic", 1): ((62, 72, 88), (38, 46, 62), (226, 230, 230), (150, 164, 178), (222, 178, 80)), ("arctic", 0): ((104, 110, 116), (92, 98, 106), (178, 182, 184), (130, 136, 142), (182, 156, 100))}
    HEADC = {k: (v[1], v[4]) for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 6, 1); m = self.male; q = math.floor(s)
        if self.v == "forest":                                                       # yellow rings in slanting bands
            w = (s + 5 * v) % 11; b = math.floor(v * 7) % 2
            return (-(2.6 if m else 1.1) if w < 3 and b and .28 < v < .92 else 1.0 if v > .3 and 3 <= w < 4.4 else 0)
        if self.v == "desert":                                                       # hard edge between brown back and white belly, a few pale feather-like flecks
            e = .46 + .10 * (n - .5); return (-(2.4 if m else 1.2) if v < e else (.9 if m else .4) if v < e + .1 else -1.0 if m and rnd(q // 3, math.floor(y) // 2, 7) > .86 else 0)
        neck = s > 30                                                                # white neck with black dashes in front
        if neck: return (3.6 if m else 1.6) if .16 < v < .42 and q % 5 < 3 else -(2.0 if m else .9) if v < .72 else 0
        return -(1.6 if m else .7) if v < .36 else (1.2 if m else .5) if v > .62 and (q + 4 * n) % 9 < 1.6 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        X = self.X[(self.v, int(self.male))]; r = c.role; (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r in ("sail", "root"):
            t0, b = interp(TOP, z), spine_y(z) - .4; h = max(0, min(1, (y - b) / max(2, t0 - b))); f = .94 if rnd(i // 2, j // 2, len(c.key), 4) > .8 else 1.03; bar = math.floor(z + (1 - h) * 3) % 7
            if r == "root": return mul(mix(T(1.3), X[0], .35 if face != "top" else .5), f)
            col = mix(X[0], X[1], min(1, h * 1.9)) if y < t0 - 1.5 and face != "top" else X[2]
            if y < t0 - 1.5 and face != "top":
                if self.v == "arctic" and self.male and bar in (1, 2) and .45 < h < .85: col = X[2]                     # white dashes on dark
                elif self.v != "arctic" and bar < (3 if self.v == "forest" else 2) and h > .15: col = mix(col, X[3], .85 if self.male else .5)
                elif math.floor(z) % 4 == 0: col = mix(col, X[3], .3)
            if h < .16: col = mix(T(1.4), col, .25)
            return mul(col, f * (.88 if face in ("front", "back") else 1))
        if r in ("foot", "toe") or c.key.endswith("shank"): return mul(T(2.2 if self.v != "desert" else 4.4, .3), .84 if (j if face not in ("top", "bottom") else i + j) % 2 else 1.05)
        if r == "arm": return T(2.4 if y > 20 else 1.9, .6)
        if r == "thigh":
            v = max(.48, min(.78, .32 + (y - 14) / 40)); out = nr[0] * (1 if x > 0 else -1); return T(interp(self.TONE, v) - (self.marks(z, v, x, y, z) if out > -.5 else -1), .7)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy = -q[1]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; dark = mul(self.ramp[0], .7); X = self.X[(self.v, int(self.male))]; osp, her = self.v == "desert", self.v == "arctic"; pale = 5.4 if osp or her else 3.6
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i + j // 2) % 2))
            return T(5.6 if face == "bottom" or j == rh - 1 else 4.6 if j else pale if osp or her else 3.4, .5)
        if role == "cheek":
            if face == "front" and 0 < i < rw - 1 and j < rh - 2: return mul(MOUTH, .7)
            return T(5.4 if face == "bottom" or j > 1 else pale, .5)
        if role == "lid": return mul(self.ramp[1], 1.1)
        if role == "brow": return mul(self.ramp[1], 1.0 if (i // 2 + j) % 2 else 1.15)
        if role == "nasal": return mul(mix(self.ramp[2], X[1], .35 if self.male and not her else .12), 1.08 if face == "top" else .94)
        if key == "skull" and sf:                                                     # rows y 3.5 - j; small eye under the brow, dark stripe behind and before it
            E = {(2, 1): dark, (2, 2): dark, (1, 1): X[4], (3, 1): mul(X[4], .9), (1, 2): mul(X[4], .6)}
            if (a, j) in E: return E[(a, j)]
            if j <= 2 or osp and j == 3: return mul(self.ramp[1 if not osp else 0], 1.05 if j else .96)
            return T(pale if j < 5 else 5.2, .5)
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if key == "lacrimal" and sf and a == 1 and j == 1: return mul(self.ramp[0], .4)      # nostril, far back
            if j == rh - 1 and sf: return T(4.6 if not (osp or her) else 5.2, .3) if (a // 2) % 2 else mul(self.ramp[2], .95)      # barred lips
            if osp and sf and key == "lacrimal" and j <= 2: return mul(self.ramp[0], 1.1)
            if face == "top" or j == 0: return T(1.5 if not her else 1.8, .5)
            return T(2.6 if j == 1 else pale - .4, .5)
        if osp and sf: return mul(self.ramp[0], 1.1) if 0 < j < 3 else T(4.8, .5)
        return T(interp([(-3, 4.6), (0, 3), (2.0, 2.0), (3.5, 1.4)], hy), .7)
