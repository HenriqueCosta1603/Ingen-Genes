"""InGen Genes, new dinosaur no. 15 - Plateosaurus trossingensis. Few sharp blocks; outline measured on the silhouette by S. Hartman
(phylopic.org 27634607), used only to take measurements; posture and hands after Mallison (2010) and Bonnan & Senter (2007).
Identity: a small narrow head on a long neck, a deep level trunk and a long heavy tail, all of it balanced on two legs.
Small details: palms turned to each other (it could not put them on the ground), big hooked thumb claw, two smaller claws, two stubs without any,
leaf teeth, large nostril, soft cheeks, four toes, strong shins.
Against the sauropods (Mamenchisaurus, Diplodocus): two legs, hands, head low; against the Therizinosaurus: no feathers, no belly, short claws, long tail.
Fact: grown ones measure from 4.8 to 10 m, each grew as well as it had eaten; 600 to 4000 kg; Germany, Switzerland, France and Greenland, 210 million years ago.
Guess: colours, pulling branches down for its young."""
from kit67 import *
from skin import *
import giga as G2
SP, HIP, SCALE, LIGHT = "plateosaurus", 28.3, .88, True
SHUT = (0, -2.0, 0)
SHOW = ("walk", "run", "pull", "eat", "attack", "display"); LABEL = dict(pull="puxa o galho", eat="come do chão", attack="unhada de polegar", display="ergue o corpo")
INFO = dict(clade="SAUROPOD", regions=["forest"], drops=[("minecraft:bone", 2, 5), ("minecraft:beef", 3, 6)], guide="forest",
    parts=dict(skull=5, jaw=4, tooth=4, claw=4, spine=7, ribcage=5, pelvis=5, tail=6, hindlimb=6, forelimb=5, egg=1),          # more than a hundred skeletons are known
    java=["size(8.0, 2.4, 1.4, 0.80, 0.5)", "body(1800, 6.0, 12)", "egg(EggSize.MEDIUM, 11000, 0x7A3E22, 0xE8D6A8)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 40, 25, Defense.STAND)", "strike(7, 24)", "famousFor(SourceType.BONE)", "pulls()", "varies(0.70, 1.20)"],
    pt=("Plateossauro", "Triássico · Herbívoro", "Puxa galhos com as mãos e derruba folhas para os filhotes. Cada um cresce até um tamanho: de 5 a 10 m.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Plateosaurus", "Triassic · Herbivore", "Pulls branches with its hands and drops leaves for its young. Each grows to its own size: 5 to 10 m.\n\nDNA: Forest. Fossil bones are 3x more likely to be his."))
CYCLE = dict(walk=(1.3, .74, .68, .14, .04, .020, 0, 3.5, 28), run=(.66, .95, .46, .24, .07, .032, 4, 2.5, 36), stalk=(1.8, .70, .75, .13, .08, .005, 3, 2, 20),
             t=1.3, tail=(1, 1, 1.1, 1.2), wave=5, strike="clamp")
# z, y, up, down, half width; 7 px of the silhouette = 1 px
ST = dict(t6=(-83, 17.9, .5, .5, .5), t5=(-70, 20.6, 1.0, 1.0, 1.0), t4=(-56, 24.8, 1.7, 1.7, 1.5), t3=(-42, 28.0, 2.4, 3.2, 2.2), t2=(-26, 29.4, 4.0, 6.2, 3.4), t1=(-10, 28.6, 6.2, 8.8, 4.8),
          h1=(2, 28.0, 7.0, 11.8, 6.0), b1=(12, 27.6, 7.6, 11.4, 6.8), b2=(21, 27.6, 6.8, 9.6, 6.0), b3=(28, 28.2, 4.4, 6.0, 4.2))
NK = dict(n0=(26, 28.0, 5.0, 6.4, 4.4), n1=(35, 28.2, 2.8, 3.0, 2.6), n2=(42, 29.1, 2.0, 2.3, 2.1), n3=(47.6, 31.2, 1.9, 2.1, 1.9), n4=(52.4, 33.5, 1.7, 1.9, 1.7))
PIV = dict(body=(0, 28.3), tail_1=(-10, 28.8), tail_2=(-26, 29.2), tail_3=(-42, 27.8), tail_4=(-56, 24.8), neck_1=(27.5, 28.4), neck_2=(35, 28.4), neck_3=(42, 29.2), neck_4=(47.6, 31.2), head=(52.0, 33.7))


def build(hip=HIP):
    m = D.Model(SP, 2.4, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.84), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 9, 6), (5.0, -3.4, 23.6), (-24, 6, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.2, .8)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.2, .8)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1.2, 0), ob=1))
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; 12 px long, three times as long as high"""
    m.add("head", "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), (17, 0, 0), [
        box("skull", (4, 5, 5), (0, .2, 2.0), (0, 0, 0), "skull"), box("occiput", (3, 4, 3), (0, 0, -.8), (-22, 0, 0), "skull"),
        *pair("brow", (1, 1, 3), (1.7, 2.5, 2.8), (6, 0, -6), "brow"),
        box("snout", (3, 4, 5), (0, -.1, 6.4), (6, 0, 0), "snout"), box("premax", (3, 3, 3), (0, -.9, 9.4), (12, 0, 0), "snout"), box("nasal", (2, 1, 5), (0, 2.0, 6.6), (12, 0, 0), "nasal"),
        box("cheek", (4, 2, 4), (0, -2.4, 2.0), (0, 0, 0), "cheek"),
        *[c for i, (z, x) in enumerate(((6.0, 1.1), (7.8, 1.1), (9.8, 1.0))) for c in pair(f"tooth{i}", (1, 1, 1), (x, -2.4, z), (6, 0, 0), "tooth", -.22)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.7 * k, 1.3, 2.6), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.08)])
    m.add("jaw", "head", (0, -2.1, 1.2), (0, 0, 0), [box("jaw", (3, 2, 6), (0, -.8, 3.6), (0, 0, 0), "jaw"), box("jawfront", (2, 1, 4), (0, -.6, 7.6), (-6, 0, 0), "jaw"), box("tongue", (1, 1, 6), (0, .1, 4.8), (0, 0, 0), "tongue")])


def arm(m, s, k):
    """palms face each other: the thumb is in front, its claw points forward and inward"""
    m.add(f"{s}_arm", "body", (k * 5.6, -5.6, 25.0), (32, 0, k * 4), [box(f"{s}_upper", (3, 9, 5), (k * .4, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -6.8, 0), (-60, 0, 0), [box(f"{s}_lower", (3, 7, 3), (0, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.0, 0), (14, 0, 0), [
        box(f"{s}_palm", (2, 3, 4), (0, -1, 0), (0, 0, 0), "arm"), box(f"{s}_f1", (2, 2, 2), (-k * .4, -1.4, 2.3), (-40, 0, 0), "arm", .03),
        box(f"{s}_c1", (1, 3, 2), (-k * .4, -2.9, 3.8), (-34, 0, 0), "claw"), box(f"{s}_c1b", (1, 2, 1), (-k * .4, -4.5, 4.3), (8, 0, 0), "claw", -.05),
        box(f"{s}_f2", (1, 3, 1), (0, -3.4, 1.0), (-6, 0, 0), "arm"), box(f"{s}_f3", (1, 3, 1), (0, -3.3, -.3), (2, 0, 0), "arm"), box(f"{s}_f4", (1, 2, 1), (0, -2.6, -1.6), (14, 0, 0), "arm"),
        box(f"{s}_c2", (1, 2, 1), (0, -5.4, 1.0), (10, 0, 0), "claw", -.05), box(f"{s}_c3", (1, 2, 1), (0, -5.2, -.3), (14, 0, 0), "claw", -.05)])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.8, hip, 0), (-32, 0, 0), [
        *loft(f"{s}_th1", (-.4, 3.6), (0, -4.6), (4.6, 5.2, 2.8), (5.2, 5.4, 3.2), "thigh", o=(0, 1), wt=.94, wb=.82, xc=(-k * .6, k * .4), **q),
        *loft(f"{s}_th2", (0, -4.6), (0, -13.0), (5.2, 5.4, 3.0), (2.8, 3.0, 2.1), "thigh", o=(1, 1), wt=.96, wb=.82, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -12.8, 0), (56, 0, 0), [box(f"{s}_calf", (4, 8, 5), (k * .2, -2.2, -.5), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 8, 4), (k * .2, -7.6, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -11.0, 0), (-44, 0, 0), [box(f"{s}_meta", (4, 7, 4), (k * .1, -2.7, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (5, 2, 4), (0, -1.0, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", .4 * k, 0, 6), ("2", -k * 1.2, 14, 5), ("4", k * 2.0, -18, 5), ("1", -k * 2.6, 34, 3)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8]); e = {"3": 0, "2": -.04, "4": -.03, "1": -.07}[n]
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe", e), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + .9) + (0, -1.4, 0), (0, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -5.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """own moves: it uses its hands"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Plateo(GL.Light):
        def attack(self):
            """rises, strikes down with both thumb claws; they land on tick 7"""
            s, n, arms = self.stand, self.neck, self.arms
            f = keyed([(0, s(0)), (.20, add(s(-.02, (-.06, .06)), body(-20), n(-14, 14), jaw(16), arms(88, 18, 24, -30), self.tail(7))), (.33, add(s(-.08, (.12, -.10)), body(3), n(-16, 12), jaw(22), arms(52, -10, 30, 30), self.tail(-2))),
                       (.45, add(s(-.09, (.12, -.10)), body(9), n(-14, 6), jaw(10), arms(10, -6, 26, 34), self.tail(-3))), (.62, add(s(-.05, (.06, -.05)), body(-3), n(-6, 4), arms(16, 4, 6), self.tail(2))), (1, s(0))])
            self.put("attack", 1.05, lambda t: add(f(t), self.tail(0, 6, t)), 30, False); self.hit = .33 * 1.05; self.pull()

        def pull(self):
            """rears up against a tree, reaches out, hooks the branch, three tugs down, then strips and chews what it holds"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            up = lambda b, a, h: add(s(.0, (.10, -.10)), body(b), n(a, h), tail(-.42 * b))
            K_ = [(0, add(up(-34, -20, 30), arms(20, 4, 10, -6)))]
            K_ += [(.10, add(up(-40, -26, 26), arms(128, 10, 34, -34), jaw(10))), (.17, add(up(-41, -27, 30), arms(138, 2, 26, 24), jaw(4)))]
            for a in (.24, .36, .48): K_ += [(a, add(up(-30, -30, 40), arms(80, 0, -10, 40), jaw(2))), (a + .06, add(up(-38, -28, 32), arms(122, 2, 18, 28)))]
            K_ += [(.62, add(up(-32, -18, 40), arms(70, -2, -14, 36), jaw(16))), (.68, add(up(-33, -20, 34), arms(66, 0, -14, 34), jaw(2))), (.90, add(up(-34, -20, 32), arms(40, 2, 0, 14)))]
            k = keyed(K_ + [(1, K_[0][1])])
            self.put("pull", 5.0, lambda t: add(k(t), jaw(9 * max(0, S(16 * t)) * wave(t, .66, .98)), n(0, 0, 3 * S(6 * t) * wave(t, .62, .98)), tail(0, 2.5, t)), 80)
            p = k(.17); rot = {b: v for b, v in p.items() if b != "root"}; c = [q for x in self.m.parts["head"].cubes for q in self.m.cube_corners("head", x, rot).values()]
            print("pull: snout", round(max(-q[2] for q in c) * self.px, 2), "ahead of the hips,", round(max(-q[1] for q in c) * self.px, 2), "above the ground")

        def calm(self):
            super().calm(); s, n, arms, w = self.stand, self.neck, self.arms, self.c["wave"]
            up = lambda t: add(body(-26 + 1.5 * S(2 * t), 5 * S(t)), n(-16, 26, 8 * S(t), 6 * S(t)), jaw(16 + 5 * S(3 * t)), arms(66 + 6 * S(2 * t), 26, 20, -26 + 14 * S(4 * t)), self.tail(9, 9, t))
            self.put("display", 2.8, lambda t: add(s(.01 * S(2 * t), (.07, -.07)), up(t)), 40)                       # rises and shows the thumb claws
    return Plateo(sp)


class Coat(G2.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: bongo (chestnut, thin white bars); desert: land iguana (ochre, rust back); tundra: musk ox (dark, pale saddle)
    RAMP = {("forest", 1): [(52, 28, 22), (88, 44, 28), (124, 62, 34), (150, 82, 44), (174, 110, 66), (216, 180, 132), (236, 214, 176)],
            ("forest", 0): [(70, 54, 42), (94, 72, 54), (116, 90, 67), (135, 108, 82), (155, 130, 102), (188, 168, 138), (207, 191, 164)],
            ("desert", 1): [(98, 48, 28), (142, 76, 38), (184, 120, 52), (206, 152, 74), (220, 176, 106), (236, 208, 154), (246, 228, 188)],
            ("desert", 0): [(110, 86, 58), (136, 109, 74), (158, 131, 92), (176, 151, 111), (194, 171, 134), (215, 197, 165), (229, 215, 189)],
            ("arctic", 1): [(32, 28, 30), (54, 46, 46), (78, 66, 62), (102, 88, 81), (132, 118, 108), (190, 180, 168), (228, 222, 212)],
            ("arctic", 0): [(74, 68, 66), (96, 89, 85), (117, 109, 104), (137, 129, 123), (160, 152, 145), (192, 186, 178), (212, 207, 200)]}
    # bars or saddle; face; eye
    X = {("forest", 1): ((236, 222, 196), (62, 34, 28), (222, 168, 72)), ("forest", 0): ((186, 168, 140), (84, 66, 52), (184, 146, 82)),
         ("desert", 1): ((116, 52, 34), (150, 84, 50), (208, 96, 48)), ("desert", 0): ((132, 98, 68), (140, 112, 80), (178, 118, 74)),
         ("arctic", 1): ((216, 208, 194), (232, 226, 216), (206, 160, 88)), ("arctic", 0): ((164, 156, 148), (184, 177, 169), (170, 142, 98))}
    HEADC = {k: (v[0], v[2]) for k, v in X.items()}

    def pattern(self, s, v, x, y, z, limb=False):
        """share of the pattern colour here"""
        n = vnoise(x, y, z, 6, 1); m = self.male; q = math.floor(s + 1.5 * (n - .5))
        if self.v == "forest": return (.85 if m else .45) if not limb and -34 < s < 26 and q % 6 == 0 and .30 < v < .93 and rnd(q // 6, math.floor(v * 7), 5) > .10 else 0
        if self.v == "desert":
            edge = .74 + .10 * math.sin(s * .55) + .06 * (n - .5); return (.75 if m else .4) if not limb and v > edge else 0
        return (.85 if m else .45) if not limb and v > .60 + .10 * (n - .5) + abs(s - 8) * .018 else 0

    def texel(self, bone, c, face, i, j, rw, rh):
        X = self.X[(self.v, int(self.male))]; r = c.role; (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r in ("foot", "toe") or c.key.endswith("shank"): return mul(T(1.2 if self.v != "desert" else 2.4, .3), .86 if (j if face not in ("top", "bottom") else i + j) % 2 else 1.05)
        if r == "arm": return T(2.4 if y > 14 else 1.3 if self.v != "desert" else 2.2, .5)
        if r == "thigh":
            v = max(.46, min(.8, .30 + (y - 10) / 36)); return T(interp(self.TONE, v) + (0 if nr[0] * (1 if x > 0 else -1) > -.5 else 1), .7)
        if r in ("torso", "tail", "neck"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, v - self.LOW[self.v]); p = self.pattern(s, v, x, y, z)
            if r == "tail" and z < -44 and self.v != "arctic" and math.floor(z / 4) % 2: t -= 1.0 if self.male else .5                       # ringed tip
            if r == "neck" and self.v == "forest" and v < .34 and self.male and 34 < s < 38: return T(6)                                      # crescent on the throat
            if r == "neck" and self.v == "desert" and v < .3 and self.male: t = 3.4
            col = T(t, .8); return mix(col, X[0], p) if p else col
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy = -q[1]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; X = self.X[(self.v, int(self.male))]; dark = mul(self.ramp[0], .7); F = lambda f: mix(T(2.4, .4), X[1], (.75 if self.male else .5) * f)
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i + j // 2) % 2))
            return T(5.6 if face == "bottom" or j == rh - 1 else 4.8, .4)
        if role == "cheek": return T(5.2 if face == "bottom" or j else 4.4, .4)
        if role == "lid": return mul(self.ramp[1], 1.1)
        if role == "brow": return mul(self.ramp[1], 1.0)
        if role == "nasal": return mul(F(1), 1.06 if face == "top" else .95)
        if key == "skull" and sf:
            E = {(2, 1): dark, (2, 2): dark, (1, 1): X[2], (3, 1): mul(X[2], .92), (1, 2): mul(X[2], .65)}
            if (a, j) in E: return E[(a, j)]
            return mul(self.ramp[1], 1.1) if j <= 2 else T(4.0, .4)
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if key == "premax" and sf and a == (1) and j == 0: return mul(self.ramp[0], .45)       # large nostril
            if j == rh - 1 and sf: return T(4.8, .3)
            return F(1)
        return T(interp([(-3, 4.6), (0, 3), (2.0, 2.0), (3.5, 1.4)], hy), .6)
