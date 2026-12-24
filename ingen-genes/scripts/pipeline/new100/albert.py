"""InGen Genes, new dinosaur no. 38 - Albertosaurus sarcophagus. Few sharp blocks. Head after the skull (albert_head.py).
No measured skeletal of the animal itself was at hand: outline taken from the skeletal of its closest kin of the same build, a nearly grown Gorgosaurus (S. Hartman, skeletaldrawing.com), enlarged
to a grown animal of 8.6 m and only to take measurements; thigh 1.0 m, skull 1.05 m. 1 model pixel = 5 cm.
Identity: a light tyrannosaur: long shins, slim level body, long low head with a short pointed crest in front of each eye, tiny arms with two fingers.
Against the Tyrannosaurus: a third shorter, a quarter of the weight, narrow skull with eyes at the side, crests; against the Yutyrannus: two fingers, scales, no crest on the nose.
Fact: 8 to 9 m, 1.7 to 3 t; Horseshoe Canyon Formation, Alberta, 71 to 68 million years ago; in the bonebed of Dry Island lie 12 to 26 animals of 2 to 28 years; small scales on the belly;
the half-grown had longer shins for their size than the old ones (Currie 1998, 2003; Erickson et al. 2006, 2010).
Hypothesis (Currie): that they hunted in packs, the quick young driving prey to the heavy old. Others think a flood or a drought gathered them. Guess: that they took turns, and the colours (dhole,
striped hyena, wolf: three hunters that take turns today)."""
from kit67 import *
from skin import *
import trex as T67
import albert_head as CH
SP, HIP, SCALE = "albertosaurus", 46.5, .8
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 12
SHOW = ("walk", "run", "attack", "pant", "call", "display"); LABEL = dict(attack="mordida", pant="toma fôlego e passa a vez", call="chama o bando", display="mostra as cristas")
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:bone", 3, 6), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=5, jaw=5, tooth=8, claw=4, spine=5, ribcage=4, pelvis=4, tail=4, hindlimb=5, forelimb=1, egg=1),
    java=["size(8.6, 2.6, 1.7, 0.95, 0.65)", "body(2000, 9.2, 17)", "egg(EggSize.LARGE, 12000, 0x7A3B22, 0xE4D0A8)",
          "life(Diet.CARNIVORE, Social.PACK, Hunt.PURSUIT, Activity.DIURNAL, 45, 35, Defense.FIGHT)", "strike(6, 18)", "famousFor(SourceType.TOOTH)", "relays()"],
    pt=("Albertossauro", "Cretáceo Sup. · Carnívoro", "Leve e rápido. O bando se reveza na corrida: um cansa, outro assume, até a presa não aguentar.\n\nDNA: Badlands. O dente fóssil é 3x mais provável de ser dele."),
    en=("Albertosaurus", "Late Cretaceous · Carnivore", "Light and fast. The pack takes turns in the chase: one tires, the next takes over, till prey gives in.\n\nDNA: Badlands. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(1.30, .82, .66, .15, .04, .024, 0, 4, 32), run=(.64, 1.06, .40, .27, .08, .036, 5, 2.5, 44), stalk=(1.8, .80, .73, .14, .14, .006, 4, 2, 24),
             t=1.3, tail=(1, .85, .75, .75), wave=5, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-98, 42.2, .7, .7, .7), t5=(-84, 43.8, 1.1, 1.2, 1.1), t4=(-66, 44.6, 1.6, 1.9, 1.7), t3=(-46, 45.0, 2.6, 3.2, 2.7), t2=(-27, 45.6, 4.2, 5.4, 4.2), t1=(-11, 46.0, 7.0, 10.4, 6.0),
          h1=(4, 46.0, 9.6, 15.4, 7.0), b1=(16, 46.2, 10.1, 16.2, 8.0), b2=(26, 46.6, 9.2, 13.4, 7.4), b3=(34, 48.2, 7.0, 10.2, 5.4))
NK = dict(n0=(30, 49.4, 5.0, 10.4, 6.2), n1=(41, 54.4, 5.6, 9.0, 5.1), n2=(51, 58.6, 5.0, 7.0, 4.6))
PIV = dict(body=(0, 46.5), tail_1=(-10, 46), tail_2=(-27, 45.6), tail_3=(-46, 45.0), tail_4=(-66, 44.6), neck_1=(33, 50.8), neck_2=(41.5, 55.2), head=(51.6, 60.4))


def build(hip=HIP):
    m = D.Model(SP, 3.4, shadow=1.5); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 11, 6), (6.6, -1.6, 28), (-34, 6, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=4)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2))])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """tiny: no longer than the thigh is wide; two fingers, the second longer"""
    m.add(f"{s}_arm", "body", (k * 5.4, -6.6, 33.0), (30, 0, k * 5), [box(f"{s}_upper", (3, 6, 4), (k * .4, -2.0, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .5, -4.8, 0), (-62, 0, 0), [box(f"{s}_lower", (2, 4, 3), (0, -1.5, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -3.2, 0), (22, 0, 0), [box(f"{s}_palm", (2, 2, 2), (0, -.7, 0), (0, 0, 0), "arm", -.08),
        *[c for i, (z, a, n) in enumerate(((.8, -12, 1), (-.5, 6, 2))) for c in (box(f"{s}_f{i}", (1, n, 1), (0, -1.6 - n / 2, z), (a, 0, 0), "arm", .12 + .03 * i), box(f"{s}_c{i}", (1, 2, 1), (0, -2.4 - n, z - .1), (a + 16, 0, 0), "claw", -.02 * i))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 5.6, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-1, 6), (0, -6), (6.4, 8.4, 3.7), (8.2, 8.8, 4.3), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.0, k * .5), **q),
        *loft(f"{s}_th2", (0, -6), (0, -19.5), (8.2, 8.4, 4.1), (3.9, 4.1, 2.9), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .5, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -19.5, 0), (65, 0, 0), [box(f"{s}_calf", (5, 14, 9), (k * .3, -4.2, -1.2), (4, 0, 0), "shin"), box(f"{s}_shank", (4, 15, 5), (k * .3, -14.2, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -20.6, 0), (-48, 0, 0), [box(f"{s}_meta", (4, 14, 4), (k * .2, -6.0, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 3, 6), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 10), ("2", -k * 2.2, 18, 7), ("4", k * 2.2, -20, 8)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3 if n == "3" else 2, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 4), o + d * (L + 1.2) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.5, 1.4, -2.4), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -12.6, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light on its feet; a deep bite that shakes; after its turn in front it stands with its mouth open and pants"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Albert(A.Maker):
        def attack(self):                                                               # reaches out low, shuts on tick 6, tears to both sides
            s, arms, tail = self.stand, self.arms, self.tail; T = .9; h = .3 / T
            k = [(0, s(0)), (.17, add(s(-.03, (-.06, .05)), neck(-20, 0), body(-7), jaw(44), arms(12, 14, 6), tail(5))), (h, add(s(-.10, (.25, -.15)), neck(24, -6), body(12), jaw(3), arms(-6, 20), tail(-4))),
                 (.46, add(s(-.09, (.20, -.12)), neck(17, 8, 13, 15, 14), body(7, 4), jaw(4), arms(6, 10, 4), tail(0, -9))), (.60, add(s(-.08, (.16, -.10)), neck(13, 8, -13, -15, -14), body(4, -4), jaw(4), arms(6, 10, 4), tail(1, 9))),
                 (.74, add(s(-.05, (.08, -.05)), neck(4, 2, 3, 3), body(0), jaw(12), tail(2))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 28, False); self.hit = h * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: smells the air, turns the head from side to side, looks back for the others, one long yawn
            look = keyed([(0, neck()), (.05, neck()), (.12, neck(-10, -8, 6, 8)), (.24, neck(-10, -8, -8, -10)), (.31, neck(2, 4, -4, -4)), (.40, neck(0, 0, -24, -28, -5)), (.50, neck(0, 0, -24, -28, -5)), (.58, neck(0, 0, 16, 20, 4)),
                          (.65, neck(0, 0, 16, 20, 4)), (.72, neck()), (.78, neck(-8, -16)), (.86, neck(-10, -20, 0, 0, 8)), (.93, neck()), (1, neck())])
            sniff = lambda t: 2.0 * max(0, S(26 * t)) if .10 < t < .26 else 0
            self.put("idle", 12.0, lambda t: add(s(-.03 + .012 * S(2 * t)), body(0, 0, 1.6 * S(t)), breathe(4 * t), look(t), neck(0, -sniff(t)), jaw(1.2 * sniff(t) + 34 * wave(t, .77, .91)), tail(0, w * 1.5, t),
                                                 arms(2 * S(2 * t) + 10 * wave(t, .77, .91), 6 * S(3 * t), 3)), 120)
            # shows the crests: head low and level, swings it from side to side in front of the other one
            self.put("display", 3.0, lambda t: add(s(-.02 + .012 * S(2 * t), (.08, -.06)), body(5 + 2 * S(2 * t), 9 * S(t), 5 * S(t)), jaw(10 + 9 * max(0, S(4 * t))), neck(14, 6 + 4 * S(2 * t), 13 * S(t), 17 * S(t + .04), 13 * S(t + .1)), arms(14 + 5 * S(2 * t), 16, 5), tail(5, 15, t + .4)), 48)
            k = keyed([(0, s(0)), (.14, add(s(-.05), neck(16, 6), body(8))), (.30, add(s(.01, (.08, -.06)), neck(-16, -16), body(-13), jaw(40), arms(18, 16, 6), tail(7))),
                       (.74, add(s(.01, (.08, -.06)), neck(-18, -17), body(-13), jaw(36), arms(18, 16, 6), tail(7))), (.87, add(s(-.02), neck(2, 0), body(-2), jaw(8))), (1, s(0))])
            self.put("call", 2.4, lambda t: add(k(t), jaw(3 * S(12 * t) * wave(t, .26, .78)), neck(1.0 * S(12 * t) * wave(t, .26, .78), 0, 9 * S(t) * wave(t, .28, .76), 9 * S(t) * wave(t, .28, .76)), tail(0, 4, t)), 48, False)
            # "pant": the turn is over: legs apart, body low, mouth open, flanks go in and out fast, looks up after the others once
            up = lambda t: wave(t, .42, .80) ** .6
            self.put("pant", 3.0, lambda t: add(s(-.10 + .02 * S(6 * t), (.09, -.08)), body(9 - 4 * up(t) + 2.6 * S(6 * t), 0, 2 * S(t)), neck(16 - 22 * up(t) - 2.4 * S(6 * t), 8 - 6 * up(t) - 2 * S(6 * t + .1), 5 * S(t), 6 * S(t)), jaw(21 + 5 * S(6 * t + .12)),
                                                arms(6 + 4 * S(6 * t), 8, 4 + 3 * S(6 * t)), tail(-7 + 1.5 * S(6 * t), 5, t)), 96)
    return Albert(sp)


class Coat(T67.Coat):
    """forest: a dhole (rust red, cream below and inside, black tail); desert: a striped hyena (sand, thin black bars on flank and legs, black mane line, dark throat);
    tundra: a wolf (black tipped saddle over grey, pale cheeks and legs)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(34, 25, 24), (104, 46, 26), (142, 64, 32), (172, 84, 42), (196, 112, 64), (230, 200, 160), (242, 224, 194)],
            ("forest", 0): [(58, 46, 40), (110, 72, 50), (134, 90, 63), (154, 108, 78), (172, 130, 98), (208, 186, 154), (222, 206, 178)],
            ("desert", 1): [(38, 32, 30), (134, 114, 84), (166, 144, 108), (190, 168, 130), (206, 187, 152), (222, 208, 178), (234, 223, 198)],
            ("desert", 0): [(84, 74, 64), (138, 122, 100), (160, 143, 117), (178, 161, 134), (192, 177, 151), (208, 195, 172), (220, 210, 190)],
            ("arctic", 1): [(36, 37, 42), (74, 75, 80), (112, 112, 114), (146, 144, 141), (180, 175, 167), (214, 209, 199), (234, 231, 223)],
            ("arctic", 0): [(76, 75, 76), (104, 101, 98), (130, 126, 120), (152, 147, 140), (176, 170, 161), (202, 197, 187), (220, 216, 208)]}
    # horn of the crests, eye
    HEADC = {("forest", 1): ((54, 116, 128), (226, 176, 70)), ("forest", 0): ((112, 104, 92), (186, 146, 78)), ("desert", 1): ((190, 96, 48), (206, 178, 92)), ("desert", 0): ((150, 118, 92), (176, 150, 92)),
             ("arctic", 1): ((176, 146, 72), (232, 196, 96)), ("arctic", 0): ((134, 124, 108), (186, 160, 96))}

    def marks(self, s, v, x, y, z): return 0
    TONE_C = dict(forest=[(0, 6), (.20, 5.8), (.34, 5.0), (.42, 3.9), (.60, 3.2), (.80, 2.6), (1, 1.8)], desert=[(0, 5.8), (.25, 5.2), (.5, 4.0), (.75, 3.3), (1, 2.6)], arctic=[(0, 6), (.25, 5.6), (.42, 4.7), (.60, 3.8), (1, 3.0)])

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .55; dark = self.ramp[0]
        if self.v == "forest":
            if part == "tail" and s < -50 + 8 * n: return mix(col, dark, .86 * k)                                        # black end of the tail
            return mix(col, dark, .42 * k) if v > .90 + .10 * n and rnd(math.floor(s), math.floor(x), 3) < .7 else col        # dark hairs of the saddle: a broken line of scales
        if self.v == "desert":
            if v > .95 and abs(x) < 2.6: return mix(col, dark, .80 * k)                                                  # mane line
            if part == "neck" and v < .30 + .1 * n: return mix(col, dark, .48 * k)                                        # dark throat
            q = 7.2 if part == "torso" else 6.0; w = (s + 2.6 * n + (v - .5) * 5) % q; lim = interp([(.18, 0), (.34, 1.5), (.62, 2.2), (.94, 1.1)], v)
            return mix(col, dark, .80 * k) if w < lim and vnoise(x, y, z, 3.6, 7) > .24 else col
        lim = interp([(-98, .30), (-50, .55), (-11, .66), (16, .56), (34, .60), (55, .74)], s) + .30 * n                       # saddle, deepest over the shoulders
        if v > lim: return mix(col, dark if vnoise(x, y * .6, z, 2.2, 4) > .46 else self.ramp[1], .72 * k)
        return mix(col, self.ramp[1], .4 * k) if v > lim - .07 else col

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 13.6, tip at 44"""
        m = self.male; k = 1 if m else .55
        if self.v == "forest": return mix(col, self.ramp[5], .85 * (1 if m else .7)) if part == "jaw" or v < .52 - .004 * z else mix(col, self.ramp[0], .3 * k) if v > .9 and z > 22 else col
        if self.v == "desert":
            if part == "head" and z > 27 + (v - .5) * 6 and v > .5: return mix(col, self.ramp[0], .62 * k)                          # dark muzzle
            return mix(col, self.ramp[0], .72 * k) if part == "head" and x > 3 and z < 11 and v > .4 and (z + (v - .5) * 5) % 4.5 < 1.5 else col   # bars on the cheek
        if v < .56 and z < 30 or part == "jaw": return mix(col, self.ramp[6], .8)
        return mix(col, self.ramp[0], .55 * k) if v > .80 and vnoise(x, y, z, 2.4, 3) > .42 else col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            t = interp(self.TONE_C[self.v], v) - (.5 if v < .16 and part != "tail" and math.floor(s) % 4 == 0 else 0)
            col = self.overlay(T(t), s, v, x, y, z, part)
            return mul(col, .76) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .55; n = vnoise(x, y, z, 5, 2) - .5
        if self.v == "forest":
            if c.role in ("foot", "toe"): return T(1.0 if self.male else 1.4, .4) if c.role == "toe" else T(3.0 + (1.6 if inner else 0), .5)
            return T(5.0 if inner or c.role == "thigh" and y > 60 and False else interp([(14, 3.6), (30, 3.2), (54, 2.6)], y) + n)
        if self.v == "desert":
            col = T((4.2 if inner else 3.4) + n * .8)
            if c.role in ("thigh", "shin") and not inner: return mix(col, self.ramp[0], .78 * k) if (y + 2.5 * n + (z * .35 if c.role == "thigh" else 0)) % (6.5 if c.role == "thigh" else 5) < 1.7 and vnoise(x, y, z, 3.6, 7) > .22 else col
            return T(1.3 if self.male else 2.0, .4) if c.role in ("foot", "toe") else col
        if c.role == "thigh" and not inner and y > 45 + 10 * n: return T(2.4, 1.2)
        return T((5.2 if inner else 4.4 if c.role != "toe" else 3.0) + n, .6)
