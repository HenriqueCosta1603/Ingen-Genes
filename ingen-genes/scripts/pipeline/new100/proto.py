"""InGen Genes, new dinosaur no. 10 - Protoceratops andrewsi. Few sharp blocks; outline measured on the silhouette by Matt Dempsey
(phylopic.org 14da9eea, CC BY 4.0), 20 px = 1 unit.
Identity: a sheep-sized animal with a head as long as a quarter of its body, a wide fan-shaped frill and NO horns, only a bump on the nose.
Small details: the frill is thin skin over two windows, cheek bones that stick out sideways, deep hooked parrot beak, a short tail that is
HIGHER than thick (tall spines on the first 14 vertebrae), slender legs with shovel-shaped claws, hips no higher than the shoulders.
Against the Triceratops and the Styracosaurus: 2.2 m, thin legs, no horn and no spikes, tail like a paddle.
Fact: 2 to 2.5 m, 62 to 104 kg, skull of 50 cm, frill that grows faster than the body, 15 young in one nest, soft eggs; the "fighting
dinosaurs" (Mongolia, 1971): a Velociraptor on its side with its arm in the closed beak of a Protoceratops.
Disputed: higher nose bump and wider frill in the male (Brown and Schlaikjer 1940; Knapp et al. 2020 found no such split).
Guess: colours, that it let nobody go once it had bitten, digging for roots with the fore feet."""
from kit67 import *
from skin import *
import trike as K67
SP, HIP, SCALE, QUAD, LIKE = "protoceratops", 20.5, .46, True, "triceratops"
SHUT = (0, 0, 0); SHUTX = .95
FY = [15.5]; DEADNECK = -18
SHOW = ("walk", "run", "eat", "display", "pin", "idle"); LABEL = dict(eat="cava raízes e come", display="ergue a gola e ameaça", pin="prende com o bico")
INFO = dict(clade="ORNITHISCHIAN", regions=["desert"], drops=[("minecraft:bone", 1, 2), ("minecraft:leather", 0, 2)], guide="forest",
    parts=dict(skull=8, jaw=5, tooth=4, spine=4, ribcage=3, pelvis=2, tail=3, forelimb=3, hindlimb=3, egg=3),
    java=["size(2.2, 0.9, 0.8, 0.70, 0.35)", "body(83, 5.0, 5)", "armor(2)", "egg(EggSize.SMALL, 7000, 0xC8A070, 0x8A4428)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.CATHEMERAL, 45, 45, Defense.STAND)", "strike(4, 20)", "famousFor(SourceType.BONE)", "warns()", "clamps()"],
    pt=("Protoceratops", "Cretáceo Sup. · Herbívoro", "Do tamanho de uma ovelha, sem chifres. Quem ataca pode ficar preso no bico: bata nele até ele soltar.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Protoceratops", "Late Cretaceous · Herbivore", "The size of a sheep, without horns. An attacker may end up locked in its beak: hit it until it lets go.\n\nDNA: Desert. Fossil bones are 3x more likely to be his."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(.80, .62, .66, .17, .014, 1.4, 3.0, 26, WALK), run=(.36, .92, .42, .24, .035, 2.4, 2.0, 34, TROT), t=.85, w=8, fight="horns")
# z, y, up, down, half width
ST = dict(t5=(-32.4, 17.4, .6, .7, .6), t4=(-25, 21.0, 1.1, 1.0, 1.0), t3=(-18, 22.6, 2.5, 1.8, 1.6), t2=(-12, 23.4, 3.6, 2.5, 2.4), t1=(-5, 23.4, 3.7, 3.4, 4.0),
          h1=(2, 22.4, 4.4, 5.4, 5.0), b1=(12, 21, 5.5, 8.2, 6.0), b2=(20, 20, 6.3, 8.4, 5.4), b3=(26, 19.6, 4.9, 6.4, 4.2))
NK = dict(n0=(24, 19.6, 5.4, 6.4, 4.2), n1=(32, 19.8, 4.4, 5.0, 3.6))
PIV = dict(body=(0, 20.5), tail_1=(-5, 23.4), tail_2=(-12, 23.4), tail_3=(-18, 22.6), tail_4=(-25, 21), neck_1=(25, 19.8), head=(31.5, 21))


def build(hip=HIP):
    m = D.Model(SP, 1.5, shadow=.6); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.72 if side else .9, wb=.72 if side else .8), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1)), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0))])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)))
    head(m, bone)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):      # narrow on top: the row of tall spines
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 1), **(dict(wt=.42, hs=.5, up=-.8) if n < 3 else dict(wt=.7))))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def head(m, bone):
    bone("head", "neck_1", [
        box("skull", (8, 9, 8), (0, .2, 3.2), (12, 0, 0), "skull"), *pair("brow", (2, 1, 4), (3.6, 4.2, 4.0), (16, 0, 0), "brow"),
        box("snout", (6, 8, 5), (0, -1.2, 7.8), (22, 0, 0), "snout"), box("pm_bump", (2, 2, 4), (0, 2.4, 8.4), (26, 0, 0), "bump"), box("pf_bump", (2, 1, 3), (0, 2.5, 8.2), (26, 0, 0), "bump"),
        box("beak", (4, 6, 3), (0, -3.4, 10.4), (24, 0, 0), "beak"), box("beaktip", (2, 4, 2), (0, -5.0, 11.7), (8, 0, 0), "beak"),
        *pair("jugal", (3, 5, 4), (4.0, -2.4, 2.6), (0, 0, 30), "jugal"), *pair("epijugal", (2, 2, 3), (5.9, -4.4, 2.4), (0, 0, 42), "epi", .05)])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.15 * k, 1.0, 4.9), (12, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -3.6, 1.0), (0, 0, 0), [box("jaw", (6, 3, 8), (0, -1.4, 3.8), (4, 0, 0), "jaw"), box("chin", (4, 3, 5), (0, -3.4, 4.6), (-6, 0, 0), "jaw"), box("jawbeak", (3, 3, 4), (0, -2.0, 8.6), (-22, 0, 0), "beak"), box("tongue", (3, 1, 6), (0, .1, 4.8), (4, 0, 0), "tongue")])
    F_ = [box("root", (5, 4, 3), (0, 1.2, -.8), (0, 0, 0), "frame"), box("bar", (2, 10, 2), (0, 5.4, 0), (0, 0, 0), "frame", .04)]
    for sex, wide in (("pm_", 1.0), ("pf_", .8)):                                                 # wide fan; a narrower one in the female
        w = lambda v: v * wide; q = round(7 * wide)
        F_ += [*pair(f"{sex}window", (q, 8, 1), (w(3.7), 5.6, -.3), (0, 14, 0), "window", wide=wide), *pair(f"{sex}arch", (q + 1, 2, 2), (w(3.8), 9.8, -.5), (0, 14, -6), "frame", .05),
               *pair(f"{sex}rim", (2, 9, 2), (w(6.9), 6.0, -1.3), (0, 14, -9), "frame", .02), *pair(f"{sex}squam", (3, 4, 2), (w(5.6), 2.6, -2.0), (0, 18, 24), "frame")]
    m.add("frill", "head", (0, 3.8, 5.6), (-47, 0, 0), F_)


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 4.2, FY[0], 21), (22, 0, 0), [box(f"{p}_sh", (3, 9, 7), (0, .6, .2), (0, 0, 0), "leg"), box(f"{p}_up", (3, 5, 4), (k * .1, -5.4, .2), (0, 0, 0), "leg", .04)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -7.4, 0), (-38, 0, 0), [box(f"{p}_fore", (3, 7, 3), (0, -2.6, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.8, .1), (16, 0, 0), [box(f"{p}_palm", (3, 2, 4), (0, -1.0, .6), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 1, 2), (k * x, -1.5, 2.9), (0, k * y, 0), "hoof", .06) for i, (x, y) in enumerate(((-1.2, -8), (.1, 0), (1.4, 14)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 3.7, hip, 3), (-26, 0, 0), [box(f"{p}_th", (4, 11, 7), (k * .3, -2.4, .4), (6, 0, 0), "leg"), box(f"{p}_kn", (3, 5, 5), (k * .3, -8.0, .3), (0, 0, 0), "leg", .06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.6, 0), (50, 0, 0), [box(f"{p}_calf", (3, 6, 4), (k * .1, -1.6, -.4), (0, 0, 0), "leg", -.06), box(f"{p}_shank", (2, 6, 3), (k * .1, -6.4, 0), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.0, 0), (-24, 0, 0), [box(f"{p}_meta", (3, 4, 3), (0, -1.4, .3), (-24, 0, 0), "foot"), box(f"{p}_sole", (4, 2, 4), (0, -3.1, 1.6), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 1, 2), (k * x, -3.6, z), (0, 0, 0), "hoof", .04) for i, (x, z) in enumerate(((-1.6, 4.0), (-.5, 4.5), (.6, 4.5), (1.7, 4.0)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """what this animal does with its beak: snaps, locks on and tugs; rakes the sand with its fore feet for roots"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Proto(H.Maker):
        def attack(self):
            f, n, tl = self.stand, self.neck, self.tail; T = .7
            k = [(0, f()), (.14, add(f(-.03, 3), n(-12, -4), jaw(18), tl(-6))), (.29, add(f(-.03, 4, fl=(.10, 0, 0), fr=(.10, 0, 0)), n(22, -12), jaw(26), tl(8))),            # tick 4: the beak closes
                 (.38, add(f(-.04, 5, fl=(.10, 0, 0), fr=(.10, 0, 0)), n(24, -8, 0, 0, 10), jaw(0), tl(10))), (.60, add(f(-.03, 2), n(8, -4, 0, 0, -8), jaw(0), tl(2))), (1, f())]
            self.put("attack", T, keyed(k), 28, False); self.hit = .29 * T

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]; up = lambda x: max(0.0, x)

            def rake(t, k):
                """one fore foot pulls the sand back k times, then the other one"""
                q = (t * 2 * k) % 1; e = min(1, 10 * min(t % .5, .5 - t % .5)); r = (.14 - .34 * min(1, q / .55) if q < .55 else -.20 + .34 * (q - .55) / .45, 0 if q < .55 else .12 * math.sin(math.pi * (q - .55) / .45), 16 if q < .55 else 30)
                return {("fr" if t < .5 else "fl"): tuple(v * e for v in r)}
            # threat: head low so that the frill stands upright like a shield, turned slowly from side to side, short snaps of the beak
            self.put("display", 2.4, lambda t: add(f(-.05 + .01 * S(2 * t), 5), n(8, 26 + 2 * S(2 * t), 9 * S(t), 9 * S(t + .1), 8 * S(t + .2)), jaw(14 * up(S(4 * t))), tl(14, 16, t)), 48)
            # locked on: legs braced, the head tugs back, shakes, tugs again; the beak stays shut
            tug = keyed([(0, n(26, -10)), (.14, n(14, -14)), (.26, n(26, -8)), (.36, n(24, -8, 10, 8, 14)), (.44, n(24, -8, -10, -8, -14)), (.52, n(24, -8, 10, 8, 12)), (.60, n(24, -8, -8, -6, -10)), (.72, n(26, -10)), (.86, n(16, -14)), (1, n(26, -10))])
            self.put("pin", 1.6, lambda t: add(f(-.07 + .012 * S(2 * t), 5, fl=(.13, 0, 0), fr=(.07, 0, 0), bl=(-.05, 0, 0), br=(-.10, 0, 0)), tug(t), jaw(3), tl(16, 14, 2 * t)), 48)
            # food: digs, then bites into the hole
            low = lambda st, gap: self.reach(st, 44, gap, 8)
            st0 = f(-.05, 5); dn, hi = low(st0, .5), low(st0, 3.0)
            chew = keyed([(0, hi), (.44, hi), (.52, dn), (.58, dn), (.64, hi), (.72, dn), (.78, dn), (.84, hi), (1, hi)])
            self.put("eat", 4.0, lambda t: add(f(-.05, 5, **(rake(t / .44, 3) if t < .44 else {})), chew(t), jaw(0 if t < .46 else 7 * up(S(12 * t))), tl(4, w, t)), 72)
    return Proto(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(K67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # forest: a chital (red-brown, rows of cream spots); desert: a sand agama (pale gold, dark saddles); tundra: a snow leopard (pale grey, dark rosettes)
    RAMP = {("forest", 1): [(50, 32, 24), (86, 52, 34), (122, 76, 46), (150, 98, 60), (174, 124, 82), (212, 180, 138), (236, 216, 182)],
            ("forest", 0): [(62, 50, 40), (84, 68, 53), (106, 87, 67), (125, 104, 81), (146, 125, 100), (176, 156, 130), (200, 183, 158)],
            ("desert", 1): [(92, 62, 40), (140, 102, 64), (188, 146, 94), (212, 174, 118), (226, 194, 144), (242, 222, 184), (250, 238, 212)],
            ("desert", 0): [(116, 96, 74), (142, 120, 93), (166, 143, 112), (184, 161, 129), (200, 179, 148), (220, 203, 176), (234, 221, 198)],
            ("arctic", 1): [(58, 60, 68), (110, 113, 121), (156, 159, 165), (186, 188, 192), (206, 208, 211), (226, 228, 229), (236, 237, 238)],
            ("arctic", 0): [(88, 84, 80), (112, 108, 103), (134, 130, 124), (152, 148, 142), (170, 166, 160), (196, 193, 188), (216, 213, 209)]}
    # face and frame, eye
    HEADC = {("forest", 1): ((74, 62, 96), (224, 158, 52)), ("forest", 0): ((116, 98, 82), (172, 124, 62)), ("desert", 1): ((206, 96, 48), (120, 72, 36)), ("desert", 0): ((178, 146, 112), (150, 104, 60)),
             ("arctic", 1): ((58, 62, 78), (206, 168, 84)), ("arctic", 0): ((132, 126, 120), (164, 138, 94))}
    # windows of the frill: skin, spot, pattern on the body
    X_ = {("forest", 1): ((72, 70, 142), (240, 206, 120), (238, 220, 184)), ("forest", 0): ((128, 116, 126), (180, 160, 126), (186, 166, 138)), ("desert", 1): ((214, 104, 50), (62, 112, 142), (120, 80, 50)), ("desert", 0): ((190, 150, 114), (150, 130, 116), (146, 120, 92)),
         ("arctic", 1): ((42, 50, 70), (150, 206, 214), (70, 72, 82)), ("arctic", 0): ((142, 136, 134), (184, 184, 180), (112, 107, 102))}

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.RIM = mix(self.ridge, self.ramp[2], .35 if self.male else .5)

    def marks(self, s, v, x, y, z): return 0

    def coat(self, s, v, x, y, z):
        """1 = the second colour, -1 = its faint centre"""
        n = vnoise(x, y, z, 5, 1)
        if self.v == "forest":                                                                  # rows of spots along the flank
            row = math.floor(v * 7); c = (s + (row % 2) * 2.5) % 5; return .38 < v < .97 and c < 1.1 and (v * 7 - row) < .62 and rnd(math.floor((s + (row % 2) * 2.5) / 5), row, 5) > .12
        if self.v == "desert": return v > .60 + .10 * abs(((s + 2 * n) % 8) / 4 - 1) + (.0 if (s + 2 * n) % 8 < 4.4 else 9)                 # saddles that narrow down the flank
        row = math.floor(v * 4.2); c = s + (row % 2) * 3.5; ci = math.floor(c / 7)                                                     # scattered broad spots
        return .40 < v < .97 and c % 7 < 2.4 + 1.2 * rnd(ci, row, 2) and (v * 4.2 - row) * 4 < 2.2 and rnd(ci, row, 6) > .2

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp); skin, spot, pat = self.X; m = self.male
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); base = T(interp(self.TONE, v - self.LOW[self.v])); k = self.coat(z, v, x, y, z)
            if self.v == "desert" and r == "tail" and z < -16: k = math.floor(z / 2.4) % 2 == 0                                # rings to the tip
            return mix(base, pat, (.84 if m else .6) if k == 1 or k is True else .22) if k else base
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > 12; v = max(.38, min(.95, y / 25)); base = T(interp(self.TONE, v) if hi else 3.2, .5 if hi else .3)
            if not out: return T(4.2, .4)
            k = hi and self.coat(z, v, x, y, z)
            return mix(base, pat, (.84 if m else .6) if k == 1 or k is True else .22) if k else base
        if r == "foot": return T(2.0 if face == "top" else 2.6, .4)
        if r == "hoof": return mul((96, 82, 66) if self.v != "arctic" else (70, 68, 72), 1.15 if face == "top" else .85)
        if r == "epi": return mul((150, 130, 98) if m else (132, 116, 92), 1.08 if face == "top" else .84 if j == rh - 1 else 1)
        if r == "bump": return mul(self.RIM, 1.18 if face == "top" else .92)
        if r == "window":
            if face not in ("front", "back"): return self.RIM
            u, w = (abs(q[0]) / c.wide), -q[1]                                                  # out from the middle, up from the root
            if face == "back": return mul(mix(skin, self.ramp[2], .6), .95)
            fold = math.floor(math.degrees(math.atan2(u, w + 2)) / 9) % 2; edge = math.hypot(u / 7.2, w / 10.2)      # folds fan out from the skull
            if self.v == "forest": col = spot if u > 6 or w > 8.4 else skin
            elif self.v == "desert": col = spot if edge < .52 else mix(spot, skin, .5) if edge < .62 and fold else skin
            else: col = spot if math.hypot((u - 3.6) / 2.2, (w - 5.8) / 2.4) < 1 else skin
            return mul(col, .88 if fold else 1.05)
        if r == "frame":
            if face == "back": return mul(self.ramp[2], .92)
            return mul(self.RIM, (1.2 if j == 0 or face == "top" else .84 if j == rh - 1 else 1) * (.93 if (i + j) % 3 == 0 else 1.03))
        if r == "jugal": return T(1.8 if face == "top" else 2.8 if j < 3 else 3.6, .4)
        if r == "beak":
            if (face == "bottom" and bone == "head") or (face == "top" and bone == "jaw"): return MOUTH
            return mul((138, 116, 86) if self.v != "arctic" else (96, 94, 98), (1.14 if face == "top" else .84 if j == rh - 1 else .95 if j % 3 == 2 else 1.03) * (.82 if key == "beaktip" else 1))
        if r == "jaw": return MOUTH if face == "top" and key == "jaw" else T(4.4 if key == "jaw" and j == 0 else 5.0, .4)
        if r == "lid": return mul(self.ramp[1], 1)
        if r == "brow": return mul(self.ramp[1], 1)
        if r == "snout":
            if face == "bottom": return MOUTH
            if sf and j == 2 and a in (0, 1): return mul(self.ramp[0], .55)
            if sf and j == rh - 1: return mul(self.ramp[0], .75)
            return T(1.8 if face == "top" else 2.4 if j < 4 else 3.6, .4)
        if r == "skull" and sf:
            E = {(1, 3): (16, 11, 10), (2, 3): self.eye, (1, 4): (16, 11, 10), (2, 4): mul(self.eye, .78)}
            if (a, j) in E: return E[(a, j)]
            if a <= 3 and 2 <= j <= 5: return T(1.6, .2)                                     # quiet dark skin round the eye
            return T(1.8 if j < 2 else 2.8 if j < 6 else 4.4, .4)
        return T(1.8 if face in ("top", "front") else 5 if face == "bottom" else 2.6, .4)
