"""InGen Genes, new dinosaur no. 85 - Dicraeosaurus. Few sharp blocks; head sculpted on its own in dicraeo_head.py.
Identity: a giant cut short. Neck of only 2.4 m, carried low; back as high as a door over the hips, with a thin sail of tall spines; from the shoulders to the head the spines fork, so the sail splits into two ridges with a groove between them.
Small details: scalloped edge of the ridges, short fore legs, a small pale window on the crown (third eye), square muzzle, one thumb claw, deep tail root and a tail that ends blunt, without a whip.
Against the Amargasaurus: half as long again, no long free points on the neck, ridges low and blunt, the sail highest over the hips. Against the Diplodocus: neck a third as long, no whip.
Fact (Janensch 1914, 1929, 1935, 1961; mounted skeleton in Berlin): Tendaguru, Tanzania, about 155 to 150 million years; thigh bone 1.22 m, upper arm 62 to 74 cm, 12 short neck vertebrae, vertebrae of the hips 86 cm tall, skull 60 cm; it lived beside the Giraffatitan
and the Kentrosaurus and fed low (Schwarz-Wings & Böhm 2014); fully grown at 11 to 22 years. The hole in its skull roof is the largest of all sauropods; Janensch read it as the seat of an organ that feels light.
Body outline after the skeletal of its relative Amargasaurus by Scott Hartman (skeletaldrawing.com, only used to take measurements), neck, limbs and spines after the tables of Janensch.
Disputed: weight, 5 to 6 t here (one old volume estimate says 12.8). Guess: colours, how far skin reached up the spines, that it feels the dark and plants torches there."""
from kit67 import *
from skin import *
import diplo as K67
import europa as E70
import dicraeo_head as HD
SP, HIP, SCALE, QUAD, LIKE = "dicraeosaurus", 36.0, 1.1, True, "diplodocus"
SHUT = (0, 0, 0); SHUTX = .72; DEADNECK = 10; PITCH = 30
FY = [23.0]; LENS = 44
SHOW = ("walk", "sense", "plant"); LABEL = dict(sense="sente onde está escuro", plant="planta a tocha", attack="pisada", display="mostra a vela")
INFO = dict(clade="SAUROPOD", regions=["forest"], drops=[("minecraft:bone", 4, 8), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=3, jaw=3, tooth=4, spine=10, ribcage=5, pelvis=4, tail=6, forelimb=4, hindlimb=5, egg=1),
    java=["size(14.0, 3.0, 2.2, 0.85, 0.75)", "body(5500, 5.0, 16)", "egg(EggSize.LARGE, 15000, 0x4A4C50, 0xB06A3C)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 35, 25, Defense.STAND)", "strike(10, 30)", "famousFor(SourceType.BONE)", "warns()", "lights(4.45, 5.4, 2.6)"],
    pt=("Dicreossauro", "Jurássico Sup. · Herbívoro", "Sente a luz no alto da cabeça. Dê tochas a ele: ele planta cada uma num canto escuro, onde nasceriam monstros.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Dicraeosaurus", "Late Jurassic · Herbivore", "Feels light with the crown of its head. Give it torches: it plants each in a dark spot where monsters would spawn.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
WALK = (0, .25, .5, .75)
CYCLE = dict(walk=(1.45, .60, .71, .13, .009, .8, 2.0, 12, WALK), run=(.82, .74, .58, .17, .016, 1.1, 1.5, 17, WALK), t=1.7, w=9, fight="stamp")
# z, y, up, down, half width (without the sail)
ST = dict(t7=(-112, 19.4, 1.0, 1.0, 1.0), t6=(-92, 20.6, 1.4, 1.4, 1.4), t5=(-72, 20.6, 1.9, 2.0, 2.0), t4=(-54, 21.0, 2.7, 2.8, 2.8), t3=(-39, 23.0, 3.8, 4.2, 4.0), t2=(-24, 27.0, 5.4, 6.2, 5.8), t1=(-9, 31.0, 7.2, 9.6, 8.6),
          h1=(3, 31.0, 9.0, 13.0, 10.0), b1=(16, 28.4, 11.2, 13.9, 11.2), b2=(28, 27.6, 10.6, 12.4, 10.0), b3=(38, 28.8, 8.2, 9.4, 7.2))
NK = dict(n0=(38.5, 30.6, 7.6, 8.8, 6.4), n1=(50, 36.0, 5.2, 5.6, 4.5), n2=(61, 39.8, 3.6, 4.0, 3.2), n3=(72, 41.8, 2.6, 3.0, 2.3))
PIV = dict(body=(0, 36), tail_1=(-9, 31.6), tail_2=(-24, 27.2), tail_3=(-39, 23.0), tail_4=(-54, 21.0), tail_5=(-72, 20.6), tail_6=(-92, 20.6), neck_1=(39.5, 31.4), neck_2=(50, 36.0), neck_3=(61, 39.8), head=(73.6, 43.0))
SAIL = [(-42, 0), (-36, 1.4), (-24, 3.6), (-12, 6.2), (0, 7.4), (12, 7.0), (24, 6.4), (34, 5.8), (42, 5.2), (50, 4.6), (60, 3.8), (70, 2.6)]        # how far the spines stand above the muscles
SPINES = dict(tail_2=(-37, -31.5, -26.5), tail_1=(-21, -15.5, -11), body=(-6, 0, 6, 12, 18, 24, 29.5, 35), neck_1=(41, 46), neck_2=(51.5, 57), neck_3=(62.5, 68))
FORK = 27                                                           # in front of this the row is double


def build(hip=HIP):
    m = D.Model(SP, 5.4, shadow=2.0); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=.56 if side else .8, wb=.68 if side else .8, tuck=True), **k})

    def sail(bone):
        """one box per vertebra: root wrapped in skin, thin blade above it, tops of different height; double in front of the shoulders"""
        pz, py = PIV[bone]; Q = sorted((*list(ST.values())[:-1], *NK.values())); out = []; Z = SPINES[bone]
        g = lambda z: interp([(k[0], k[1] + k[2]) for k in Q], z)                                                              # noqa: E731
        for i, z in enumerate(Z):
            h = interp(SAIL, z); L = 7; y = g(z); a = -math.degrees(math.atan2(g(z + 3) - g(z - 3), 6)); n = sum(len(v) for k, v in SPINES.items() if k < bone) + i; e = .03 * (n % 3); h += (.3 if n % 2 else -.2)
            at = lambda r, back=0: (y - py + r * math.cos(math.radians(a)), z - pz + r * math.sin(math.radians(a)) - back)       # noqa: E731
            if z < FORK:
                q = at(h / 2 - 1); r = at(.3); out += [box(f"{bone}_blade{i}", (2, h + 2, L), (0, *q), (a, 0, 0), "sail", e - .04), box(f"{bone}_root{i}", (4, 3, L), (0, *r), (a, 0, 0), "ridge", e)]
                if h > 4: q = at(h - .1, .6); out.append(box(f"pm_{bone}_tip{i}", (1, 2, 4), (0, *q), (a + 8, 0, 0), "sail", .05))
            else:
                x = min(2.3, 1.2 + (z - FORK) * .1) if z < 50 else 2.3 - (z - 50) * .035; q = at(h / 2 - 1); out += pair(f"{bone}_blade{i}", (2 if z < 55 else 1, h + 2, L), (x, *q), (a, 0, -7), "sail", e - .04)
                q = at(h - .2, .6); out += pair(f"pm_{bone}_tip{i}", (1, 2, 3), (x + .12 * h, *q), (a + 14, 0, -7), "sail", .05)
        return out

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=3), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1), *sail("body")])
    for i in range(3): bone(f"neck_{i + 1}", f"neck_{i}" if i else "body", [*seg(f"neck_{i + 1}", f"neck{i + 1}", f"n{i}", f"n{i + 1}", "neck", i < 2, o=(5 if not i else 1.4, 1), ob=7 if not i else 2, ot=3 if not i else 2.4, diag=1 if not i else 0), *sail(f"neck_{i + 1}")])
    a, b = PIV["neck_3"], PIV["head"]; HD.add(m, "neck_3", (0, b[1] - a[1], b[0] - a[0]), PITCH)
    for i, (a, b) in enumerate((("t2", "t1"), ("t3", "t2"), ("t4", "t3"), ("t5", "t4"), ("t6", "t5"), ("t7", "t6")), 1):
        bone(f"tail_{i}", f"tail_{i - 1}" if i > 1 else "body", [*seg(f"tail_{i}", f"tail{i}", a, b, "tail", i < 4, o=(0, 3 if i < 4 else 2), diag=1 if i < 3 else 0), *(sail(f"tail_{i}") if i < 3 else [])])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    """short: the upper arm is little more than half as long as the thigh"""
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.4, FY[0], 32), (10, 0, 0), [box(f"{p}_sh", (7, 15, 11), (k * .2, -2.8, -.4), (0, 0, k * -3), "leg"), box(f"{p}_el", (6, 5, 7), (0, -9.4, -.2), (0, 0, 0), "leg", .04)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.4, 0), (-15, 0, 0), [box(f"{p}_fore", (6, 9, 6), (0, -4.2, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.8, 0), (5, 0, 0), [box(f"{p}_hand", (7, 5, 7), (0, -2.2, .2), (0, 0, 0), "foot"), box(f"{p}_thumb", (2, 2, 4), (-k * 3.4, -3.4, 3.2), (12, k * 18, 0), "hoof"),
        *[box(f"{p}_nail{i}", (2, 2, 2), (x, -3.8, 3.3), (0, 0, 0), "hoof") for i, x in enumerate((-1.9, 1.9))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 8.2, hip - 3, -1), (-9, 0, 0), [box(f"{p}_th", (9, 19, 15), (k * .5, -3.4, 0), (0, 0, k * -3), "leg"), box(f"{p}_th2", (8, 9, 10), (k * .1, -13.8, .4), (0, 0, 0), "leg")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -17.4, 0), (15, 0, 0), [box(f"{p}_shank", (7, 12, 8), (0, -4.9, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.8, 0), (-6, 0, 0), [box(f"{p}_sole", (8, 5, 9), (0, -2.6, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_claw{i}", (2, 2, L), (x * k, -4.2, 5.2), (8, k * yaw, 0), "hoof") for i, (x, yaw, L) in enumerate(((-2.7, 6, 5), (.1, -4, 4), (2.8, -14, 3)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Dicraeo(H.Maker):
        def calm(self):
            super().calm(); f, n, tl, w, t0 = self.stand, self.neck, self.tail, self.c["w"], self.c["t"]; up = lambda x: max(0.0, x)                                # noqa: E731
            # threat: stands across, neck arched down and round so that the double ridge and the sail are seen at full height
            self.put("display", 2.2 * t0, lambda t: add(f(-.02 - .008 * S(2 * t), -2, fl=(.05, 0, 0), fr=(-.03, 0, 0)), H.spin(28), n(18 + 5 * S(2 * t), -6, -44 + 8 * S(t), -14), jaw(9 * up(S(3 * t))), tl(10, w * 3, 2 * t)), 48)
            # sense: the head sinks, then the crown is turned up to the sky and tilted slowly from side to side; the light falls through the window in the skull (56 ticks)
            hold = add(f(-.02, 1, fl=(.04, 0, 0), fr=(-.03, 0, 0)), tl(6)); lift = lambda y, r: add(hold, n(-26, 46, y, y * .5, r), jaw(3))                                                                       # noqa: E731
            self.put("sense", 2.8, keyed([(0, add(f(-.012), n(0, 0), tl(4))), (.14, add(hold, n(16, 10), tl(-2))), (.32, lift(-26, -16)), (.44, lift(-30, -20)), (.62, lift(26, 16)), (.74, lift(30, 20)), (.86, lift(4, 2)), (1, add(f(-.012), n(0, 0), tl(4)))]), 40)
            # plant: down with the torch between the front teeth, pressed upright into the ground at tick 24 of 44, a look at it, up again
            stance = f(-.035, 4, fl=(.10, 0, 0), fr=(-.04, 0, 0)); low = self.reach(stance, 62, 2.2); low = {b: v for b, v in low.items()}; q = lambda a, h=0, r=0: {**{b: [v[0] + (a if b != "head" else h), v[1], v[2] + (r if b == "head" else 0)] for b, v in low.items()}}      # noqa: E731
            self.put("plant", 2.2, keyed([(0, add(f(-.012), n(0, 0), jaw(6))), (.34, add(stance, q(-3), jaw(6), tl(6))), (.46, add(stance, q(0, 0, 10), jaw(6), tl(6))), (.545, add(stance, q(0), jaw(6), tl(3))), (.62, add(stance, q(-3), jaw(24), tl(6))),
                (.74, add(stance, q(-10, 4), jaw(4), tl(6))), (.84, add(stance, q(-10, 4, -8), jaw(2), tl(6))), (1, add(f(-.012), n(0, 0), jaw()))]), 44)
            g = SCALE / 16
            for nm, pose in (("plant", add(stance, low, jaw(6))), ("walk", self.neck())):
                rot = {b: v for b, v in pose.items() if "@" not in b}; pos = {b[:-4]: v for b, v in pose.items() if b.endswith("@pos")}; c = next(c for c in self.m.parts["head"].cubes if c.key == "peg"); P = sum(BA.corners(self.m, "head", c, rot, pos).values()) / 8
                print("lights", nm, "mouth", round(-P[2] * g, 2), "ahead", round(-P[1] * g, 2), "up")
    return Dicraeo(sp)


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(E70.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HORN = (88, 78, 66)
    RAMP = {("forest", 1): [(26, 25, 27), (42, 41, 43), (74, 72, 72), (108, 105, 102), (144, 140, 134), (190, 186, 176), (220, 216, 206)],
            ("forest", 0): [(48, 45, 44), (68, 64, 61), (94, 89, 84), (120, 114, 107), (148, 141, 132), (184, 177, 166), (208, 202, 190)],
            ("desert", 1): [(66, 38, 24), (98, 58, 36), (152, 96, 56), (184, 128, 80), (208, 160, 112), (236, 224, 204), (247, 240, 226)],
            ("desert", 0): [(92, 68, 50), (122, 92, 68), (152, 120, 90), (176, 146, 114), (196, 170, 140), (222, 210, 190), (235, 226, 210)],
            ("arctic", 1): [(58, 30, 22), (92, 48, 32), (130, 74, 46), (158, 108, 76), (184, 162, 142), (214, 212, 206), (236, 236, 232)],
            ("arctic", 0): [(76, 60, 48), (102, 82, 65), (130, 107, 86), (154, 132, 110), (180, 166, 150), (206, 202, 194), (225, 223, 217)]}
    # blade of the sail, eye
    HEADC = {("forest", 1): ((158, 82, 46), (168, 116, 62)), ("forest", 0): ((124, 96, 76), (146, 112, 72)), ("desert", 1): ((240, 230, 212), (122, 80, 46)), ("desert", 0): ((216, 200, 176), (118, 86, 58)),
             ("arctic", 1): ((148, 62, 48), (120, 74, 44)), ("arctic", 0): ((146, 104, 88), (116, 84, 58))}
    THROAT = {k: v[2] for k, v in RAMP.items()}

    def marks(self, s, v, x, y, z):
        """Three animals. forest: Jentink's duiker (grizzled grey body, black head and neck, a white collar over the shoulders between them); desert: a springbok (cinnamon back, a broad dark band along the flank, white belly, white fan of hair on the back);
        tundra: a willow ptarmigan in spring (white body, rust-red neck and head, a scatter of rust feathers on the back, red comb)"""
        n = vnoise(x, y, z, 7, 1); b = vnoise(x, y, z, 2.2, 5); m = self.male; t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))); to = lambda q, f=1.0: (t - q) * f      # noqa: E731
        if self.v == "forest":
            e = 41 - 12 * (v - .5) + 3 * (n - .5)                                                   # the edge leans back over the shoulder
            if z > e + 5: return to(.6 + .8 * b * (v > .4), 1.0 if m else .8)
            if z > e: return to(5.9, .95 if m else .6)
            base = interp([(0, 4.9), (.25, 4.4), (.45, 3.5), (.7, 2.9), (1, 2.3)], v) + .5 * (n - .5)
            return to(base + (.9 if b > .68 else -.7 if b < .3 else 0), .95 if m else .8)
        if self.v == "desert":
            lo = .30 + .04 * (n - .5) + (.10 if z > 44 else 0); w = interp([(-60, 0), (-30, .08), (0, .17), (30, .15), (44, .05), (60, 0)], z)
            if v < lo: return to(6.0 - .4 * (b < .3), .95 if m else .8)
            if v < lo + w: return to(.9 + .5 * b, .95 if m else .75)
            return to(3.0 - .9 * max(0, v - .6) / .4 + .5 * (n - .5), .9)
        e = 40 - 10 * (v - .5) + 9 * (n - .5) + 4 * (b - .5)
        if z > e: return to(1.0 + 1.4 * b + (.9 if v < .25 else 0), 1.0 if m else .8)
        return to(2.0 + b if v > .52 and vnoise(x, y, z, 3.2, 8) > .80 - .16 * (v > .75) else 5.8 - .5 * (b < .3) - .5 * (v < .2), .95)

    def face(self, c, x, y, z, v):
        r = self.ramp; m = self.male
        if self.v == "forest": return mix(c, r[5], .4) if z > 20 and v < .55 else mix(c, r[0 if m else 1], .62)                    # pale lips on a black head
        if self.v == "desert":                                                                                                # white face, a brown line from the eye to the corner of the mouth
            if abs(y - (3.0 - .52 * (z - 5))) < 1.0 and 6 < z < 19: return mix(c, r[1], .8 if m else .55)
            return mix(c, r[5], .75) if v < .80 and z > -1 else mix(c, r[2], .4)
        return mix(c, r[1 if m else 2], .55) if v > .28 else mix(c, r[3], .5)

    def texel(self, bone, c, face, i, j, rw, rh):
        r, key = c.role, c.key
        if r[0] == "h" and r != "hoof" or r == "tongue": return HD.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; m = self.male; B = self.HEADC[(self.v, int(m))][0]; sf = face in ("east", "west")
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                      # noqa: E731
        if r in ("sail", "ridge"):
            s, v = self.spine(bone, y, z); t = max(.4, min(6, interp(self.TONE, .97 - self.LOW[self.v]) - self.marks(z, .97, x, y, z))); skin = T(t, .35)
            if r == "ridge": return mul(skin, 1.04 if face == "top" else .97)
            f = ny; tip = "_tip" in key
            if tip: f = 1
            if self.v == "forest" and z > 36 and not tip and f < .7: return mul(skin, .95)
            col = mix(skin, B, interp([(0, 0), (.3, .12), (.6, .55 if m else .3), (1, .92 if m else .6)], f))                      # skin at the root, the colour gathers towards the edge
            if face == "top" or sf and j == 0: return mul(col, 1.08 if not tip else .96)
            return mul(col, .84 if i == rw // 2 and sf else .95 if (i // 2 + j // 2) % 2 else 1.02)                                 # the bone shows as a darker ray
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if v < .30 and nr[1] > .6: v = .30
            t = T(max(.3, min(6, interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(s, v, x, y, z))), .45)
            return mul(t, .82 + .18 * max(0, min(1, v / .4)))
        if r in ("leg", "foot"):
            v = max(.44, min(.8, y / 36)); fold = .5 if y % 4 < 1.1 and 4 < y < 14 and vnoise(x, y, z, 4, 3) > .42 else 0; inn = .5 if nr[0] * side < -.5 else 0; low = max(0, min(1, (17 - y + 4 * (vnoise(x, y, z, 6, 2) - .5)) / 5))
            hi = interp(self.TONE, max(0, min(1, v - self.LOW[self.v]))) - self.marks(min(z, 34), v, x, y, min(z, 34)); lo = dict(forest=5.0, desert=3.4, arctic=5.2)[self.v]
            if self.v == "forest": lo = 4.6
            return T(max(.3, hi * (1 - low) + lo * low - fold + inn), .4)
        return super().texel(bone, c, face, i, j, rw, rh)
