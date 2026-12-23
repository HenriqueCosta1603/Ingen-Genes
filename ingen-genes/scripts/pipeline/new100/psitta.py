"""InGen Genes, new dinosaur no. 21 - Psittacosaurus. Few sharp blocks; outline measured on the silhouette by S. McDavid (PhyloPic 1d146d81, CC BY 3.0),
used only to take measurements; colours and pattern after Vinther et al. 2016 (specimen SMF R 4970).
Identity: a small two-legged plant eater with a round, high parrot head and a brush of stiff bristles on the tail.
Small details: a bony horn that points sideways from each cheek (longer in the male), four-fingered hands that do not reach the ground, four toes, black mask,
bars on the inside of the legs, dark patch under the root of the tail.
Against the Protoceratops: two legs, no frill, no hook on the nose, bristles; against the Pachycephalosaurus: half the size, no dome, beak, cheek horns.
Fact: about 2 m and 20 kg; the best known colours of any dinosaur of this kind: dark back, pale belly, a pattern that hides the animal in the soft light
under trees; bristles about 16 cm long; stomach stones; one was found in the stomach of a mammal, Repenomamus.
Guess: longer cheek horns in the male, colours of the desert and tundra animals, that it freezes in cover when a hunter comes."""
from kit67 import *
from skin import *
import giga as G2
SP, HIP, SCALE, LIGHT = "psittacosaurus", 20.4, .40, True
SHUT = (0, -2.0, 0)
SHOW = ("walk", "run", "hide", "eat", "attack", "display"); LABEL = dict(hide="se esconde parado", eat="come do chão", attack="bicada", display="arrepia a cauda")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 1, 2), ("minecraft:leather", 0, 1)], guide="forest",
    parts=dict(skull=7, jaw=5, tooth=5, spine=5, ribcage=4, pelvis=4, tail=5, hindlimb=5, forelimb=4, egg=2),                  # hundreds of skeletons are known
    java=["size(2.0, 0.75, 0.55, 0.80, 0.25)", "body(20, 9.0, 3)", "egg(EggSize.SMALL, 6000, 0x6A4630, 0xE4CFA4)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 60, Defense.FLEE)", "strike(4, 14)", "famousFor(SourceType.BONE)", "hides()"],
    pt=("Psitacossauro", "Cretáceo Inf. · Herbívoro", "Bico de papagaio e cerdas na cauda. Na sombra das árvores ou no mato alto fica parado e o caçador perde ele de vista.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Psittacosaurus", "Early Cretaceous · Herbivore", "Parrot beak, bristles on the tail. Under trees or in tall grass it keeps still and hunters lose sight of it.\n\nDNA: Forest. Fossil bones are 3x more likely to be his."))
CYCLE = dict(walk=(.52, .82, .63, .18, .04, .026, 0, 3, 32), run=(.27, 1.08, .30, .34, .10, .048, 5, 2, 46), stalk=(.9, .75, .72, .18, .22, .006, 4, 2, 22),
             t=.8, tail=(1, .9, .8, .8), wave=6, strike="snap")
# z, y, up, down, half width; 38 px of the drawing = 1 px
ST = dict(t6=(-42.2, 21.0, .4, .5, .5), t5=(-35, 21.8, 1.0, 1.1, .8), t4=(-26.8, 21.0, 1.7, 1.7, 1.3), t3=(-18.9, 20.2, 2.5, 2.6, 1.9), t2=(-12.6, 20.2, 3.4, 3.4, 2.6), t1=(-6, 20.2, 4.7, 4.8, 3.6),
          h1=(0, 20.4, 5.9, 5.9, 4.4), b1=(6.5, 20.7, 6.3, 6.3, 4.9), b2=(12, 20.8, 5.6, 5.8, 4.4), b3=(16.4, 20.6, 4.2, 4.6, 3.2))
NK = dict(n0=(14.5, 20.6, 4.6, 5.0, 3.4), n1=(21.5, 20.5, 2.9, 3.0, 2.4), n2=(27, 21.8, 2.6, 2.6, 2.1))
PIV = dict(body=(0, 20.4), tail_1=(-6, 20.4), tail_2=(-12.6, 20.4), tail_3=(-18.9, 20.4), tail_4=(-26.8, 21.0), neck_1=(16, 20.8), neck_2=(21.5, 20.7), head=(26.6, 22.2))


def build(hip=HIP):
    m = D.Model(SP, .75, shadow=.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.84), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (1, 6, 4), (3.9, -.8, 12.6), (-24, 8, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(2, 1)))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)))
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *brush(2, -14.5, -18.9)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *brush(3, -18.9, -26.8)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wt=.96, wb=.96), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wt=.98, wb=.98), *brush(4, -26.8, -34)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def brush(n, z0, z1):
    """bristles: single thin quills in three rows along the top of the tail, leaning back; longest in the middle"""
    pz, py = PIV[f"tail_{n}"]; out = []
    for i in range(18):
        z = -14.5 - i * 1.12
        if not z1 < z <= z0: continue
        x = (0, .8, -.8)[i % 3]; top = float(np.interp(z, [-35, -26.8, -18.9, -12.6], [22.6, 22.6, 22.7, 23.5])); f = (i - 8.5) / 9
        L = round(7.4 - 2.6 * f * f + (.6, -.7, .2, -.3)[i % 4]); a = math.radians(56 - 16 * (i / 17) + (6, -5, 0)[i % 3]); roll = math.radians(-14 * x / .8)
        d = np.array([-math.sin(roll) * math.sin(a), math.cos(roll) * math.sin(a), -math.cos(a)])
        out.append(box(f"quill{i}", (1, 1, L), np.array([x, top - py - .5, z - pz]) + d * L / 2, (math.degrees(a), 0, math.degrees(roll)), "quill", -.27))
    return out


def head(m):
    """origin = joint with the neck; mouth line y -2.2; 12 px long, higher than wide"""
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (6, 0, 0), [
        box("skull", (5, 6, 6), (0, .7, 2.6), (0, 0, 0), "skull"), box("occiput", (4, 5, 3), (0, .6, -.6), (-14, 0, 0), "skull"),
        box("snout", (4, 6, 4), (0, .55, 6.4), (10, 0, 0), "snout"), box("beak", (3, 5, 2), (0, .1, 8.9), (12, 0, 0), "beak"), box("beakridge", (2, 3, 1), (0, .3, 10.1), (22, 0, 0), "beak"), box("beaktip", (2, 2, 1), (0, -2.0, 9.7), (-4, 0, 0), "beak", .04),
        *pair("brow", (1, 1, 3), (2.3, 3.3, 3.8), (4, 0, 0), "brow"),
        *pair("cheekbone", (1, 2, 4), (2.7, -1.0, 3.0), (0, 0, 0), "cheek"),
        *pair("pm_horn", (2, 2, 2), (3.8, -1.1, 2.6), (0, 14, -12), "horn", -.05), *pair("pm_horntip", (2, 1, 1), (5.4, -1.5, 2.2), (0, 18, -18), "horn", .02),
        *pair("pf_horn", (1, 2, 2), (3.4, -1.1, 2.6), (0, 10, -12), "horn", -.08),
        *[c for i, z in enumerate((5.4,)) for c in pair(f"tooth{i}", (1, 1, 1), (1.5, -2.35, z), (0, 0, 0), "tooth", -.2)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (2.2 * k, 3.0, 3.6), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.08)])
    m.add("jaw", "head", (0, -2.2, .6), (0, 0, 0), [box("jaw", (4, 2, 6), (0, -.8, 3.0), (2, 0, 0), "jaw"), box("jawbeak", (3, 2, 3), (0, -.7, 7.0), (-8, 0, 0), "beak"), box("tongue", (2, 1, 5), (0, .1, 4.2), (0, 0, 0), "tongue")])


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 3.8, -3.0, 13.4), (22, 0, k * 6), [box(f"{s}_upper", (2, 7, 3), (k * .3, -2.4, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .3, -5.4, 0), (-70, 0, 0), [box(f"{s}_lower", (2, 5, 2), (0, -2.0, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.2, 0), (30, 0, 0), [box(f"{s}_palm", (1, 2, 3), (0, -.5, 0), (0, 0, 0), "arm", .1), box(f"{s}_stub", (1, 1, 1), (0, -1.0, -1.5), (0, 0, 0), "arm", -.1),
        *[c for i, (z, a, n) in enumerate(((1.1, -18, 1), (.1, -3, 2), (-.8, 10, 1))) for c in (
            box(f"{s}_f{i}", (1, n, 1), (0, -1.3 - n / 2 * math.cos(math.radians(a)), z - n / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", -.08 - .01 * i),
            box(f"{s}_c{i}", (1, 1, 1), (0, -1.6 - n * math.cos(math.radians(a)), z + .1 - (n + .4) * math.sin(math.radians(a))), (a + 10, 0, 0), "claw", -.18))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 3.2, hip, 0), (-34, 0, 0), [
        *loft(f"{s}_th1", (-.4, 2.6), (0, -3.4), (3.4, 3.8, 2.0), (3.8, 3.8, 2.3), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * .4, k * .3), **q),
        *loft(f"{s}_th2", (0, -3.4), (0, -9.4), (3.6, 3.6, 2.1), (1.9, 2.1, 1.4), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .3, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -9.0, 0), (62, 0, 0), [box(f"{s}_calf", (3, 6, 4), (k * .2, -1.7, -.4), (4, 0, 0), "shin"), box(f"{s}_shank", (2, 7, 3), (k * .2, -5.7, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -8.6, 0), (-46, 0, 0), [box(f"{s}_meta", (2, 5, 3), (k * .1, -1.8, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (3, 2, 3), (0, -.9, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, -3, 4), ("2", -k * 1.1, 18, 3), ("4", k * 1.2, -24, 3)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .6])
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -1.35, 0), (0, ya, 0), "toe", {"3": .08, "2": .05, "4": .03}[n]), box(f"{s}_claw{n}", (1, 1, 2), o + d * (L + .6) + (0, -1.4, 0), (0, ya, 0), "claw", -.08)]
    t += [box(f"{s}_toe1", (1, 1, 2), (-k * 1.7, -1.1, .9), (0, 34 * k, 0), "toe", -.04), box(f"{s}_claw1", (1, 1, 1), (-k * 2.4, -1.25, 2.0), (0, 34 * k, 0), "claw", -.12)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -3.8, 0), (18, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """quick and nervous: stops, listens, freezes"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Psitta(GL.Light):
        def attack(self):
            """a hop forward and one hard snip with the beak on tick 4, then it springs back"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail; T = .7
            f = keyed([(0, s(0)), (.14, add(s(-.08, (-.05, .05)), body(-6), n(-18, 6), jaw(26), arms(12, 10, 10), tail(8))), (.29, add(s(-.08, (.20, -.14)), body(10), n(20, 2), jaw(24), arms(22, 6, 20), tail(-4))),
                       (.38, add(s(-.08, (.20, -.14)), body(11), n(22, 2, 0, 0, 14), jaw(0), arms(22, 6, 20), tail(-4))), (.60, add(s(-.10, (-.06, .02)), body(-4), n(-8, 4, 0, 0, -6), jaw(0), tail(6))), (1, s(0))])
            self.put("attack", T, lambda t: add(f(t), tail(0, 5, t)), 28, False); self.hit = .29 * T

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]; up = lambda x: max(0.0, x)
            # frozen: belly close to the ground, neck in, tail along the ground, arms folded; only the flanks move, and now and then the eyes blink with the head a hair to the side
            low = add(s(-.52, (.10, -.08)), body(3), n(16, -14), arms(20, 4, -34, 10), tail(-5))
            look = keyed([(0, n()), (.40, n()), (.46, n(0, 0, 0, 7)), (.70, n(0, 0, 0, 7)), (.76, n()), (1, n())])
            self.put("hide", 4.0, lambda t: add(low, look(t), body(.7 * S(3 * t)), n(-.7 * S(3 * t))), 64)
            # threat: turns the brush up and shivers it, cheeks to the front, beak open
            self.put("display", 2.0, lambda t: add(s(-.08 + .01 * S(2 * t), (.05, -.05)), body(10), n(-6, 10, 4 * S(t), 12 * S(t), 10 * S(t)), jaw(14 + 6 * S(4 * t)), arms(10, 22, 6), tail(13, 4, t), tail(0, 3, 9 * t)), 80)
            # idle: upright and alert in short jerks, scratches its belly with one hand, nibbles
            look = keyed([(0, n()), (.10, n()), (.12, n(-10, 2, 18, 26)), (.24, n(-10, 2, 18, 26)), (.26, n(-12, 2, -14, -28, 8)), (.40, n(-12, 2, -14, -28, 8)), (.43, n()), (.60, n()), (.63, n(12, 10, 10, 14)), (.80, n(12, 10, 10, 14)), (.84, n()), (1, n())])
            self.put("idle", 7.0, lambda t: add(s(-.03 + .012 * S(3 * t)), body(1.0 * S(5 * t), 0, 1.2 * S(t)), look(t), {"l_arm": [0, 0, 0]}, arms(3 * S(2 * t), 0, 4 * S(2 * t)),
                                                 {"l_forearm": [-24 * wave(t, .62, .81) + 9 * wave(t, .62, .81) * S(40 * t), 0, 0]}, jaw(5 * up(S(30 * t)) * wave(t, .86, .98)), tail(0, w, 2 * t)), 130)
    return Psitta(sp)


class Coat(G2.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: the animal of Vinther et al. 2016 (brown with a black mask); desert: horned lizard; tundra: ptarmigan in spring
    RAMP = {("forest", 1): [(44, 30, 24), (74, 48, 34), (104, 68, 44), (134, 90, 56), (164, 118, 78), (214, 180, 132), (234, 210, 168)],
            ("forest", 0): [(64, 54, 44), (86, 73, 58), (107, 91, 71), (126, 108, 85), (148, 129, 104), (186, 168, 140), (208, 193, 167)],
            ("desert", 1): [(98, 56, 38), (140, 86, 54), (182, 120, 76), (202, 146, 98), (218, 172, 126), (240, 214, 176), (249, 231, 202)],
            ("desert", 0): [(120, 98, 78), (145, 121, 97), (168, 144, 117), (185, 162, 134), (201, 180, 153), (221, 204, 180), (234, 221, 201)],
            ("arctic", 1): [(48, 46, 50), (76, 72, 74), (110, 104, 102), (140, 133, 128), (172, 165, 158), (216, 212, 204), (238, 236, 230)],
            ("arctic", 0): [(84, 79, 76), (106, 100, 95), (127, 121, 114), (146, 140, 132), (167, 161, 152), (200, 195, 186), (219, 215, 207)]}
    # mask, bristles (root, tip), eye, horn
    X = {("forest", 1): ((36, 28, 28), (66, 40, 30), (232, 168, 78), (196, 132, 62), (150, 128, 98)), ("forest", 0): ((66, 56, 48), (84, 68, 54), (180, 156, 120), (164, 128, 80), (138, 122, 98)),
         ("desert", 1): ((96, 48, 38), (112, 60, 42), (246, 226, 180), (150, 96, 54), (206, 178, 138)), ("desert", 0): ((134, 106, 84), (134, 108, 84), (216, 198, 168), (146, 112, 78), (176, 156, 128)),
         ("arctic", 1): ((40, 40, 48), (52, 52, 60), (226, 232, 236), (190, 146, 84), (142, 138, 134)), ("arctic", 0): ((92, 87, 84), (100, 95, 91), (196, 192, 186), (156, 132, 96), (138, 132, 126))}
    HEADC = {k: (v[0], v[3]) for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        k = 1.0 if self.male else .55; n = vnoise(x, y, z, 5, 1)
        if self.v == "forest":                                                        # dark back broken by pale branching patches, small dots down the flank
            if v > .56: return (-1.5 if vnoise(x * 1.0, y, z, 4, 5) > .60 else .5) * k
            return 1.3 * k if .30 < v and rnd(math.floor(s / 2), math.floor(v * 12), 3) > .72 else 0
        if self.v == "desert":                                                        # paired dark patches along the back, each with a pale rear edge
            q = (s + 2 * (n - .5)) % 7; return 0 if v < .58 else 2.0 * k if q < 2.8 else -1.1 * k if q < 3.8 else 0
        q = math.floor(s * .9 + 2.5 * math.sin(y * .8 + s * .3) + 2 * n); return 0 if v < .34 else (1.2 if q % 3 == 0 else -.6) * k       # fine wavy bars

    def texel(self, bone, c, face, i, j, rw, rh):
        X = self.X[(self.v, int(self.male))]; r = c.role; (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "quill": return mul(mix(X[1], X[2], min(1, max(0, (y - 23) / 4.6))), .92 if len(c.key) % 2 else 1.06)
        if r == "arm": return T((1.6 if y > 13.4 else 2.6) + (1.2 if nr[0] * (1 if x > 0 else -1) < -.5 else 0) - (.8 if self.male and rnd(math.floor(y), math.floor(z / 2), 2) > .7 else 0), .5)
        if r in ("thigh", "shin", "foot", "toe"):
            inner = nr[0] * (1 if x > 0 else -1) < -.5
            if r == "foot" and not inner: return T(1.0, .4)                             # dark ankles
            if r == "toe": return T(1.4 if (i + j) % 2 else 2.0, .3)
            if inner: return T(5.0 - (2.6 if self.male or self.v == "forest" else 1.4) * (math.floor(y) % 3 == 0), .3)       # bars on the inner side
            v = max(.44, min(.74, .30 + (y - 8) / 28)); return T(interp(self.TONE, v) - self.marks(z, max(.45, v), x, y, z) * (.7 if self.v != "desert" else .3), .6)
        if r in ("torso", "tail") and face == "bottom" and -10 < z < -5: return mul(self.ramp[1], .9)                                  # dark patch behind the legs
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy = -q[1]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; mask, _r, _t, eye, horn = self.X[(self.v, int(self.male))]; dark = mul(self.ramp[0], .55)
        if role == "jaw":
            if face == "top": return mul(MOUTH, .8 + .2 * ((i + j) % 2))
            return T(5.2 if face == "bottom" or j else 4.2, .4)
        if role == "lid": return mul(self.ramp[1], 1.05)
        if role == "brow": return mul(mask, 1.15)
        if role == "horn": return mul(mix(horn, self.ramp[2], 0 if "tip" in key else .3), 1.1 if face == "top" else .86 if j == rh - 1 else 1)
        if role == "cheek": return mul(mask, 1.12 if face == "top" else .95 + .1 * (i % 2))
        if role == "beak":
            if (face == "bottom" and bone_is_upper(key)) or (face == "top" and key == "jawbeak"): return mul(MOUTH, .9)
            if key == "beak" and sf and a == 1 and j == 0: return mul(mask, .5)                                                    # nostril high up
            return mul(mix(horn, mask, .16), (1.15 if face == "top" else .84 if j == rh - 1 else 1) * (.95 if (i + j) % 3 == 0 else 1.03))
        if key == "skull" and sf:
            E = {(1, 1): eye, (2, 1): dark, (2, 2): dark, (1, 2): mul(eye, .72), (3, 1): mul(eye, .94)}
            if (a, j) in E: return E[(a, j)]
            if a <= 3 and j <= 2 or a == 0: return mul(mask, 1.25)
            return T(2.0 if j < 2 else 3.0 if j < 4 else 4.2, .6)
        if role == "snout":
            if face == "bottom": return mul(MOUTH, .85)
            if j == rh - 1 and sf: return mul(mask, .8)
            return mul(mask, (1.2 if face == "top" else 1.0) * (1.08 if (i // 2 + j) % 2 else .95))
        t = interp([(-3, 4.6), (0, 3), (2.0, 2.0), (3.6, 1.2)], hy); return T(t, .7)


def bone_is_upper(key): return key != "jawbeak"
