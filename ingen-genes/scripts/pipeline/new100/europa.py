"""InGen Genes, new dinosaur no. 70 - Europasaurus. Few sharp blocks; head sculpted on its own in europa_head.py.
Identity: the dwarf of the islands. A complete sauropod no taller at the back than a person: high round shoulders, back that falls to the hips, slim neck in a soft S, head large for the body with big eyes and a high arch over the nose.
Small details: thumb claw, three claws on the hind foot, folds of skin where the neck meets the shoulder; the male carries a low crest of soft scales on the neck.
Against the Camarasaurus: 6 m and not 14, slim neck, wedge-shaped head; against the Brachiosaurus and the Giraffatitan: neck half as long, short arms; against the Saltasaurus: no armour, sloping back, neck held up.
Measured on the skeletal of the largest animal by Mateus et al. in Sander et al. (2006, Nature 441, fig. 1; only used to take measurements), 14.3 px of it = 1 model px.
Fact: Langenberg quarry, Lower Saxony, Germany, some 154 million years, then islands in a shallow sea. Full grown at 5.7 to 6.2 m and 750 kg to 2.1 t while its relatives passed 20 m: the bone shows that it stopped growing early (Sander et al. 2006). At least 21 animals of all ages in one layer.
Two sizes in one herd, the large 30 to 55 % bigger bone by bone (Marpmann et al. 2015). The inner ear of hatchlings was already that of a grown animal: up and about at once, good ears, life in a group (Schmitt et al. 2022).
Hypothesis: that a herd drowned crossing a tidal flat (Carballido et al. 2020); that the two sizes are the sexes.
Guess: that it swam from island to island in a line with the young in the middle, that it lets people ride along, the crest, the colours."""
from kit67 import *
from skin import *
import diplo as K67
import argent as A19
import camara as C42
import europa_head as HD
SP, HIP, SCALE, QUAD, LIKE = "europasaurus", 24.0, .7, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 34; PITCH = 20
FY = [23.0]; ROOM = 30; LENS = 44
SHOW = ("walk", "swim", "run"); LABEL = dict(attack="pisada", swim="nada de uma ilha para a outra", run="corre", shake="sacode a água", display="ameaça")
INFO = dict(clade="SAUROPOD", regions=["forest"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=5, jaw=5, tooth=7, spine=7, ribcage=4, pelvis=4, tail=5, forelimb=5, hindlimb=5, egg=2),
    java=["size(6.2, 1.75, 1.2, 0.82, 1.0)", "body(1500, 6.5, 24)", "egg(EggSize.SMALL, 13000, 0xC9BE9C, 0x5E6B45)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 24, Defense.STAND)", "strike(7, 30)", "famousFor(SourceType.TOOTH)", "noses(7.3)", "crosses()"],
    pt=("Europassauro", "Jurássico Sup. · Herbívoro", "Saurópode anão de ilha. O bando nada em fila até a outra margem, e pode levar você nas costas.\n\nDNA: Floresta. O dente fóssil é 3x mais provável de ser dele."),
    en=("Europasaurus", "Late Jurassic · Herbivore", "An island dwarf among sauropods. The herd swims in line to the far shore and may carry you.\n\nDNA: Forest. Fossil teeth are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.35, .64, .70, .13, .010, .7, 1.8, 11, WALK), run=(.70, .90, .52, .20, .018, 1.2, 1.6, 17, WALK), t=1.5, w=7, fight="stamp")
# z, y, up, down, half width
ST = dict(t7=(-52, 13.2, .5, .5, .5), t6=(-45.5, 15.6, .7, .7, .7), t5=(-38.5, 17.6, 1.2, 1.2, 1.1), t4=(-30.5, 18.7, 1.6, 1.6, 1.4), t3=(-21, 19.5, 2.2, 2.2, 1.9), t2=(-12.6, 20.9, 3.4, 3.4, 2.9), t1=(-5.4, 22.6, 5.0, 5.4, 4.9),
          h1=(1.8, 24.2, 6.6, 7.4, 6.7), b1=(10.5, 25.4, 9.4, 10.2, 8.2), b2=(19.6, 25.9, 10.6, 11.4, 8.3), b3=(28.0, 27.2, 8.4, 8.4, 6.7))
NK = dict(n0=(31.6, 30.4, 6.3, 6.0, 5.0), n1=(38.2, 33.8, 3.7, 3.8, 3.3), n2=(45.5, 36.6, 3.0, 3.1, 2.6), n3=(52.4, 40.3, 2.6, 2.7, 2.2), n4=(58.7, 45.0, 2.3, 2.4, 1.95), n5=(64.3, 48.9, 2.1, 2.2, 1.7), n6=(70.4, 50.6, 1.9, 2.1, 1.5))
PIV = dict(body=(0, 24), tail_1=(-5.4, 22.8), tail_2=(-12.6, 21), tail_3=(-21, 19.5), tail_4=(-30.5, 18.7), tail_5=(-38.5, 17.6), tail_6=(-45.5, 15.6),
           neck_1=(31.6, 30.0), neck_2=(38.2, 33.8), neck_3=(45.5, 36.6), neck_4=(52.4, 40.3), neck_5=(58.7, 45.0), neck_6=(64.3, 48.9), head=(70.6, 51.0))


def build(hip=HIP):
    m = D.Model(SP, 6.4, shadow=2.4); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.62 if side else .9, wb=.68 if side else .8, tuck=True), **k})

    def crest(bone, zs):
        """the grown male: one row of low soft scales along the neck"""
        Q = sorted(NK.values()); g = lambda n, z: interp([(k[0], k[n]) for k in Q], z); pz, py = PIV[bone]; out = []          # noqa: E731
        for i, (z, h, L) in enumerate(zs):
            a = math.atan2(g(1, z + 2) - g(1, z - 2), 4); up = g(2, z) + h / 2 - .5
            out.append(box(f"pm_{bone}_{i}", (1, h, L), (0, g(1, z) + math.cos(a) * up - py, z - math.sin(a) * up - pz), (-math.degrees(a) - 8, 0, 0), "comb"))
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=2), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), ob=2, diag=2), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        box("body_keel", (9, 11, 7), (0, -1.9, 29.6), (24, 0, 0), "torso")])
    for i in range(6): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 2, o=(5 if not i else 1.2, 1), ob=6 if not i else 1.4, ot=3.4 if not i else 1.8, diag=1 if i < 1 else 0), *crest(f"neck_{i + 1}", CREST.get(i, ()))])
    a, b = PIV["neck_6"], PIV["head"]; HD.add(m, "neck_6", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 3, o=(0, 2 if i < 4 else 1.4), diag=1 if i < 2 else 0)])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


CREST = {1: ((41.0, 2, 3), (44.6, 2, 3)), 2: ((48.2, 2, 3), (51.6, 2, 3)), 3: ((55.4, 2, 3),), 4: ((61.4, 2, 3),)}


def fore(m, s, k):
    """slim arm, hardly shorter than the leg; the hand a tube of bones with the claw of the thumb turned aside"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.6, FY[0], 28.6), (14, 0, 0), [box(f"{p}_sh", (5, 11, 7), (k * .1, -2.4, -.4), (0, 0, k * -3), "leg"), box(f"{p}_arm", (4, 5, 5), (0, -8.6, -.2), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.9, 0), (-22, 0, 0), [box(f"{p}_elbow", (4, 3, 5), (0, -.2, -.2), (0, 0, 0), "leg", .06), box(f"{p}_fore", (3, 7, 4), (0, -4.0, 0), (0, 0, 0), "leg", .2)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.2, 0), (8, 0, 0), [box(f"{p}_hand", (4, 5, 4), (0, -2.0, .1), (0, 0, 0), "foot"), box(f"{p}_pad", (5, 1, 5), (0, -4.2, .2), (0, 0, 0), "foot"),
        box(f"{p}_thumb", (1, 1, 3), (-k * 2.3, -3.4, 1.8), (22, k * 28, 0), "hoof")])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.2, hip - 1.5, -.4), (-10, 0, 0), [box(f"{p}_th", (5, 13, 10), (k * .7, -2.4, .2), (0, 0, k * -3), "leg"), box(f"{p}_th2", (5, 6, 7), (k * .1, -9.0, .3), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -12.2, 0), (17, 0, 0), [box(f"{p}_knee", (5, 3, 6), (0, -.3, .2), (0, 0, 0), "leg", .06), box(f"{p}_shank", (4, 7, 5), (0, -4.2, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, 0), (-7, 0, 0), [box(f"{p}_sole", (5, 4, 6), (0, -1.7, .3), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (1, 1, L), (x * k, -3.0, 3.6), (10, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-1.7, 8, 3), (.1, -6, 3), (1.8, -18, 2)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """the neck bends mostly at its base and behind the head; swimming the trunk lies deep, the neck stands out of the water and the legs pull in turn"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    PART = dict(neck_1=.34, neck_2=.22, neck_3=.13, neck_4=.10, neck_5=.10, neck_6=.11)
    up = lambda x: max(0.0, x)                                                                                           # noqa: E731

    class Europa(H.Maker):
        held = 6

        def neck(self, a=0, h=0, y=0, hy=0, roll=0):
            a += self.held; h -= self.held
            return {**{n: [a * f, y * f, 0] for n, f in PART.items()}, "head": [h, hy, roll]}

        def gait(self, name):
            self.held = 14; out = super().gait(name); self.held = 6; return out

        def attack(self):
            """rises on its hind legs and lets the fore feet fall"""
            f, n, tl = self.stand, self.neck, self.tail
            rise = add(f(-.03, -13, fl=(.02, .24, 16), fr=(.08, .36, 24)), n(-14, 14), jaw(14), tl(12)); down = add(f(-.06, 4, fl=(.06, 0, 0), fr=(.12, 0, 0)), n(12, 2), jaw(6), tl(-5))
            self.put("attack", 1.5, keyed([(0, f()), (.12, add(f(-.05, 2), n(6, 2), tl(-3))), (.34, rise), (.40, rise), (.70 / 1.5, down), (.62, add(f(-.05, 2, fl=(.06, 0, 0), fr=(.12, 0, 0)), n(6, 2))), (.80, add(f(-.02, 0, fr=(.06, .05, 8)), n(0, 0))), (1, f())]), 32, False)
            self.hit = .70

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; t0 = self.c["t"]
            foot = lambda t: up(S(2 * t)) if t < .5 else 0                                                               # noqa: E731
            self.put("display", 2.2 * t0, lambda t: add(f(-.01, -3, fr=(.05 * foot(t), .13 * foot(t), 10 * foot(t))), n(-20 + 3 * S(2 * t), 20, 14 * S(t), 9 * S(t)), jaw(10 * up(S(3 * t))), tl(8, w * 6, t)), 40)

            def stroke(p, t, hind):
                """pulls back stretched, comes forward folded; angles of the three joints"""
                q = t % 1; back = q < .5; e = -C(2 * q) if back else C(2 * (q - .5)); s = up(S(q - .5))
                a, b, c = (22 if hind else 30), (-1 if hind else 1), (18 if hind else 26)
                return {f"{p}_upper": [4 + a * e, 0, 0], f"{p}_lower": [(46 if hind else -52) * s * 1.0, 0, 0], f"{p}_foot": [c * (up(S(q)) * .9) + 24 * s, 0, 0]}
            C = lambda x: S(x + .25)                                                                                     # noqa: E731

            def swim(t):
                P = {"body": [-5 + 1.2 * S(2 * t), 1.4 * S(t), 2.4 * S(t)], "body@pos": [0, .35 * S(2 * t + .1), 0]}
                for p, o in (("fl", 0), ("fr", .5), ("bl", .55), ("br", .05)): P.update(stroke(p, t + o, p[0] == "b"))
                return add(P, n(-4 + 2 * S(2 * t + .2), 8 - 1.5 * S(2 * t + .2), 3 * S(t + .3), -2 * S(t + .3)), tl(-4, w * 3.2, t), jaw(1.5 + 1.5 * S(t)))
            self.put("swim", 2.2, swim, 44)

            def shake(t):
                """out of the water: spreads its feet and shakes from the head to the tail"""
                e = up(min(1, t / .12, (1 - t) / .16)); r = lambda d: S(9 * (t - d)) * up(min(1, (t - d) / .1, (.86 + d * .5 - t) / .16))       # noqa: E731
                return add(f(-.03 * e, 1 * e, fl=(.03 * e, 0, 0), fr=(.03 * e, 0, 0)), {"body": [0, 0, 4.0 * r(.14)]}, n(8 * e, 4 * e, 9 * r(.05), 0, 15 * r(0)), {b: [0, 0, 5 * r(.02 + .02 * i)] for i, b in enumerate(PART)}, tl(6 * e, w * 3 * up(r(.25)) + 1, 5 * t))
            self.put("shake", 2.0, shake, 40, False)
    return Europa(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(C42.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (92, 84, 72)
    RAMP = {("forest", 1): [(26, 34, 18), (46, 60, 28), (72, 92, 40), (104, 126, 54), (142, 158, 72), (186, 190, 104), (212, 212, 142)],
            ("forest", 0): [(48, 48, 30), (68, 70, 42), (92, 94, 56), (118, 118, 74), (144, 142, 94), (178, 174, 126), (202, 198, 156)],
            ("desert", 1): [(32, 27, 24), (56, 44, 34), (88, 66, 46), (124, 94, 62), (160, 128, 86), (206, 180, 128), (228, 208, 164)],
            ("desert", 0): [(66, 54, 44), (90, 74, 58), (116, 96, 76), (144, 122, 96), (168, 146, 118), (198, 180, 150), (216, 202, 176)],
            ("arctic", 1): [(22, 23, 28), (33, 35, 41), (48, 50, 58), (72, 75, 83), (138, 142, 146), (208, 210, 208), (238, 239, 236)],
            ("arctic", 0): [(52, 52, 56), (68, 69, 73), (86, 87, 92), (108, 109, 113), (150, 151, 153), (194, 195, 194), (216, 217, 214)]}
    # beak, feet or patches; eye
    HEADC = {("forest", 1): ((196, 186, 84), (190, 150, 60)), ("forest", 0): ((170, 162, 104), (160, 130, 66)), ("desert", 1): ((58, 120, 186), (204, 140, 62)), ("desert", 0): ((124, 138, 150), (176, 130, 76)),
             ("arctic", 1): ((222, 112, 44), (176, 74, 44)), ("arctic", 0): ((186, 128, 90), (150, 92, 66))}
    THROAT = {k: v[2] for k, v in RAMP.items()}

    def marks(self, s, v, x, y, z):
        """Three animals of islands. forest: the kakapo of New Zealand (moss green, barred and flecked with dark brown and yellow, pale yellow-green below); desert: the lizard of Tenerife (dark fore part with blue spots along the flank,
        light bars over the back); tundra: the Atlantic puffin (black back and collar, white below, pale grey face, orange feet)"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 2.4, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        if self.v == "forest":
            f = 1.0 if m else .7; base = interp([(0, 5.4), (.22, 5.0), (.40, 3.9), (.62, 3.1), (1, 2.5)], v) + .5 * (n - .5)
            w = (z + 5 * abs(v - .5) + 4 * (n - .5)) % 5.2                                              # broken bars like those of its feathers
            if w < 1.5 and b > .34 and v > .22: base -= 1.9 if v > .5 else 1.3
            elif w > 3.4 and b > .62 and v > .3: base += 1.3
            return to(max(.3, base), f)
        if self.v == "desert":
            f = 1.0 if m else .75; fore = max(0, min(1, (z - 20 + 6 * (n - .5)) / 14)); w = (z + 3 * (n - .5)) % 7.6
            base = interp([(0, 4.7), (.22, 4.2), (.42, 2.9), (.7, 2.3), (1, 2.0)], v)
            if w < 2.0 and v > .52 and z < 34: base = 4.6 - (.8 if b > .6 else 0)
            return to(base * (1 - fore) + (1.0 + .5 * b) * fore, f)
        f = 1.0 if m else .9; mid = interp([(-46, .30), (-14, .44), (6, .50), (22, .52), (30, .44), (35, .10), (39, -.1), (90, -.1)], z) + .05 * (n - .5)
        return to(5.7, f) if v < mid else to(1.0 + .5 * b, f)

    def face(self, c, x, y, z, v):
        r = self.ramp; m = self.male; B = self.HEADC[(self.v, int(m))][0]
        if self.v == "forest": return mix(c, B, .5 if m else .3) if v < .42 or z > 15 else mix(c, r[1], .35)
        if self.v == "desert": return mix(c, B, .62 if m else .3) if v < .40 and z < 13 and vnoise(x, y, z, 2.6, 4) > .40 else mix(c, r[1], .5 if m else .25)
        return mix(c, B, .8 if m else .5) if z > 18.5 and v < .7 else mix(c, r[5], .82 if m else .6) if v < .74 and z > 0 else mix(c, r[0], .7)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and bone in ("head", "jaw", "l_lid", "r_lid") and r != "hoof" or r == "tongue": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; m = self.male; B = self.HEADC[(self.v, int(m))][0]
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if v < .42 and nr[1] > .6: v = .42
            t = max(.3, min(6, interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(s, v, x, y, z)))
            if self.v == "desert" and .30 < v < .56 and 0 < z < 34 and face in ("east", "west"):                              # blue spots along the flank
                a = (z + 1.4) % 5.6 - 2.0; d = a * a + ((v - .43 - .03 * S_(math.floor((z + 1.4) / 5.6))) * 22) ** 2
                if d < 2.6: return mix(T(3, .2), B, .85 if m else .5)
            return T(t, .45)
        if r == "comb": return mix(T(2.6, .3), B, .35 if self.v == "forest" else .5) if j < 1 or face == "top" else T(1.6, .3)
        if r in ("leg", "foot"):
            v = max(.44, min(.8, y / 34)); fold = .4 if y % 4 < 1.1 and 5 < y < 12 and vnoise(x, y, z, 4, 3) > .42 else 0; inn = .5 if nr[0] * side < -.5 else 0; low = max(0, min(1, (15 - y + 4 * (vnoise(x, y, z, 6, 2) - .5)) / 5))
            hi = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(z, v, x, y, z) if self.v != "arctic" else 5.0 if y < 22 else 1.4 + .3 * vnoise(x, y, z, 3, 5)
            if self.v == "arctic" and y < 9: return mix(T(3.4 - fold), B, .78 if m else .45)
            dn = {"forest": 3.6, "desert": 1.5 if m else 2.0, "arctic": 5.0}[self.v]
            return T(max(.3, min(6, hi * (1 - low) + dn * low + inn - fold)), .45)
        return super().texel(bone, c, face, i, j, rw, rh)


def S_(z): return math.sin(z * 1.7)
