"""InGen Genes, new dinosaur no. 56 - Sauropelta edwardsorum. Few sharp blocks. Outline measured on the silhouette by E. Willoughby (phylopic.org, only to take measurements) at 5.5 m; limbs compared with the
skeletals of its relatives Europelta and Edmontonia by S. Hartman. Armour after Carpenter (1984) as summed up in later papers: two rows of domed scutes on the neck, tall spines along its sides.
Identity: two rows of spines on each side of the neck, joined in pairs at the foot, that grow towards the shoulders; the last pair stands taller than the back; the lower row goes on along the flank and shrinks to the hips.
Very long tail (half of the animal) edged with small flat triangles, without a club.
Small details: thick flat triangular head without horns, one scute behind the eye and one on the cheek, cones in cross rows on the back, a lid of grown-together plates over the hips, arched back, hoofed toes.
Against the Borealopelta (one bull-horn spine sideways), the Gastonia (fan of blades, scissors) and the Euoplocephalus (club): the crown of spines is on the neck and points up.
Fact: 5.2 to 6 m, about 1.5 to 2 t; Cloverly Formation, Montana and Wyoming, about 108 million years, wide flood plains; more than 40, perhaps 50 bones in the tail; its last bones stiff.
Guess: colours (after three animals of North America: painted turtle, regal horned lizard, porcupine), longer spines of the male, and the dust bath (elephants, bison and many birds bathe in dust; no trace of it is known for this animal)."""
from kit67 import *
from skin import *
import saurop_head as SH
SP, HIP, SCALE, QUAD, LIKE = "sauropelta", 17.0, .80, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = 1.3; DEADNECK = -8; PITCH = 12
FY = [12.4]
SHOW = ("walk", "dustbath", "attack"); LABEL = dict(dustbath="toma banho de poeira", attack="espeta com os espinhos do ombro")
INFO = dict(clade="ORNITHISCHIAN", regions=["desert"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="desert",
    parts=dict(skull=4, jaw=3, tooth=4, spine=6, ribcage=3, pelvis=3, tail=5, forelimb=3, hindlimb=3, egg=1),
    java=["size(5.5, 1.35, 1.45, 0.50, 0.42)", "body(1700, 5.4, 9)", "armor(14)", "egg(EggSize.MEDIUM, 10800, 0x8E5B3C, 0xE8D6AE)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 25, 18, Defense.STAND)", "strike(9, 30)", "famousFor(SourceType.BONE)", "dusts()", "noses(4.9)"],
    pt=("Sauropelta", "Cretáceo Inf. · Herbívoro", "Toma banho de poeira e some na paisagem. Se é mordido, a poeira cega o caçador.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Sauropelta", "Early Cretaceous · Herbivore", "Bathes in dust and blends into the land. Bite it and the dust blinds you.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.10, .60, .70, .14, .012, .8, 3.0, 12, WALK), run=(.48, .72, .50, .19, .020, 1.4, 2.6, 16, TROT), t=1.3, w=9, fight="club")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-60, 9.4, .6, .6, .8), t4=(-45, 11.6, 1.4, 1.4, 1.9), t3=(-30, 12.4, 1.8, 1.8, 2.8), t2=(-17, 14.4, 2.9, 3.0, 4.6), t1=(-7, 17.2, 4.4, 4.9, 7.9),
          h1=(1, 17.2, 6.9, 7.6, 9.8), b1=(11, 16.6, 8.4, 8.6, 10.4), b2=(20, 16.2, 7.8, 7.6, 8.8), b3=(26.6, 16.4, 5.8, 6.2, 6.8))
NK = dict(n0=(25, 16.8, 5.8, 6.2, 6.4), n1=(32.6, 18.4, 3.7, 4.2, 4.6), n2=(39.4, 20.0, 2.7, 2.7, 3.5))
PIV = dict(body=(0, 17), tail_1=(-7, 17.4), tail_2=(-17, 14.6), tail_3=(-30, 12.5), tail_4=(-45, 11.6), neck_1=(26.4, 16.8), neck_2=(32.8, 18.6), head=(39.4, 20.4))
WT = .58
Q = sorted([*ST.values(), *list(NK.values())[1:]]); G = lambda i, v: interp([(s[0], s[i]) for s in Q], v)                    # noqa: E731


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    c, u, d, w = (G(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(G(1, z + 3) + G(2, z + 3) - G(1, z - 3) - G(2, z - 3), 6)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def owner(z): return "neck_2" if z > 33 else "neck_1" if z > 27.6 else "body" if z > -7 else "tail_1" if z > -17 else "tail_2" if z > -30 else "tail_3" if z > -45 else "tail_4"


def thorn(key, a, d, L, W, T, bend=(0, 0, 0), sex=True):
    """a flat tapering spine: foot a, direction d, length L, W long at the foot, T thick; steps get narrower, the tip leans towards bend. The male's is longer"""
    a, d, b = (np.array(v, float) for v in (a, d, bend)); d /= np.linalg.norm(d); out = []; n = 2 if L < 4 else 3 if L < 7.5 else 4 if L < 11 else 5; p = a - d * .8
    share = {2: (.62, .38), 3: (.42, .33, .25), 4: (.30, .28, .24, .18), 5: (.24, .22, .20, .18, .16)}[n]; wide = {2: (1, .5), 3: (1, .66, .34), 4: (1, .74, .50, .26), 5: (1, .80, .60, .40, .2)}[n]
    for i, (s, w) in enumerate(zip(share, wide)):
        f = d + b * (i / n); f /= np.linalg.norm(f); l = s * L + (.8 if i == 0 else 0); q = p + f * l
        B = np.array([0, 0, 1.]) - f * f[2]; B /= np.linalg.norm(B); X = np.cross(B, f); R = np.column_stack([X, B, f])
        w_ = max(1, round(W * w)); t = max(1, T - (i > 0) - (i > 1)); r = f"spine{min(2, i + (n == 2) + (n == 3 and i > 0))}" if i else "spine0"
        out += pair(f"{key}{i}", (t, w_, l + .5), (p + q) / 2 - B * (W - w_) * .30, euler(R), r, -.03 * i); p = q
    if sex:
        l = L * .16 + .4; q = p + f * l; out += pair(f"pm_{key}t", (1, 1, l + .6), (p + q) / 2 - B * (W - 1) * .30, euler(R), "spine2", -.14)
    return out


#        z, foot (share of the half width, below the shoulder line), length, foot long: upper row up and back, lower row out and back, both on one base
UPPER = [(36.8, 3.8, 3), (33.2, 5.0, 4), (29.4, 6.6, 5), (23.6, 12.4, 8)]
LOWER = [(36.2, 2.8, 2.6), (32.4, 3.8, 3), (28.4, 5.4, 4), (22.0, 9.0, 5), (16.4, 6.0, 4), (11.6, 4.4, 4), (7.2, 3.2, 3), (3.0, 2.4, 3)]
EDGE = [(-9.6, 3.6, 4), (-14.0, 3.2, 4), (-19.4, 2.8, 4), (-23.6, 2.6, 3), (-27.6, 2.3, 3), (-32.2, 2.1, 3), (-36.2, 1.9, 3), (-40.2, 1.7, 3), (-43.8, 1.5, 2), (-47.4, 1.4, 2), (-50.8, 1.2, 2), (-54.0, 1.0, 2)]
CONE = [(18.6, ((.20, 3), (.55, 3))), (14.2, ((.20, 3), (.56, 3))), (9.8, ((.20, 3), (.56, 3))), (-11.0, ((.28, 3),)), (-15.0, ((.28, 2),)), (-19.4, ((.30, 2),)), (-24.4, ((.30, 2),)), (-32.6, ((.3, 1),)), (-37.4, ((.3, 1),))]


def armour(bone):
    out = []; pz, py = PIV[bone]
    for n, (z, L, W) in enumerate(UPPER):
        if owner(z) != bone: continue
        x, y, t, _ = at(z, .74); out += thorn(f"up{n}", (x, y - py - .2, z - pz), (.40, .90, -.16) if n == 3 else (.52, .80, -.30), L, W, 3 if n == 3 else 2, (.0, .1, -.30))
    for n, (z, L, W) in enumerate(LOWER):
        if owner(z) != bone: continue
        x, y, _, _ = at(z, 1.0); y -= py + .5; d = (.88, .16, -.44) if n < 4 else (.86, .04, -.52); out += thorn(f"lo{n}", (x - .3, y, z - pz), d, L, W, 2, (0, .15, -.35))
        if n < 4:                                                                                    # the plate that joins the two feet
            u, v = at(UPPER[n][0], .74)[:2]; a = np.array([u, v - py, 0]); b = np.array([x, y, 0]); s = np.linalg.norm(a - b); c = (a + b) / 2
            out += pair(f"ba{n}", (s + 1.6, 1 if n < 3 else 2, W + 1), (c[0] + .1, c[1] + .1, (z + UPPER[n][0]) / 2 - pz), (0, 0, -math.degrees(math.atan2(a[1] - b[1], a[0] - b[0])) + 180), "osteo")
    for n, (z, L, W) in enumerate(EDGE):
        if owner(z) != bone: continue
        x, c = G(4, z), G(1, z); out += pair(f"ed{n}", (L * .6 + 1, 1, W), (x + L * .3 - .7, c - py + .2, z - pz), (0, 14, -3), "blade0")
        out += pair(f"et{n}", (L * .4 + .5, 1, max(1, W - 2)), (x + L * .8 - .4, c - py + .2, z - pz - .5), (0, 24, -3), "blade1", -.12)
    for n, (z, row) in enumerate(CONE):
        if owner(z) != bone: continue
        for i, (f, s) in enumerate(row):
            x, y, t, sl = at(z, f); c, sn = math.cos(math.radians(t)), math.sin(math.radians(t)); out += pair(f"co{n}{i}", (s, 1, s), (x, y - py + .15, z - pz), (sl, 0, t), "osteo")
            if s > 1: out += pair(f"ct{n}{i}", (s - 1, 1, s - 1), (x + sn * .8, y - py + .15 + c * .8, z - pz - .3), (sl, 0, t), "cone")
    return out


def shield():
    """the plates over the hips are grown together into one lid that follows the arch"""
    out = []
    for n, (z, l) in enumerate(((4.0, 7), (-2.4, 7))):
        _, y, _, sl = at(z, .3); out.append(box(f"shield{n}", (11 - n * 2, 1, l), (0, y - 17 + .10, z), (sl, 0, 0), "shield")); x, y, t, _ = at(z, .80); out += pair(f"shields{n}", (5, 1, l), (x - .1, y - 17 + .08, z), (sl, 0, t), "shield")
    return out


def scutes(bone):
    """two rows of domed scutes along the top of the neck"""
    out = []; pz, py = PIV[bone]
    for n, z in enumerate((36.0, 32.0, 29.0) if bone != "body" else (25.6, 22.4)):
        z = z if bone == "body" or owner(z) == bone else None
        if z is None: continue
        x, y, t, sl = at(z, .28); s = 2 if bone != "body" else 3; out += pair(f"dm{bone[-1]}{n}", (s, 1, 3), (x, y - py + .2, z - pz), (sl, 0, 6), "osteo")
    return out


def build(hip=HIP):
    m = D.Model(SP, 1.7, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .94, wb=.66 if side else .80), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *armour("body"), *scutes("body"), *shield()])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(1, 1), diag=1) + scutes("neck_1") + armour("neck_1"))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 0)) + scutes("neck_2") + armour("neck_2"))
    A, B = PIV["neck_2"], PIV["head"]; SH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(dict(diag=1) if n == 1 else {})) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.0, FY[0], 21.6), (28, 0, 0), [box(f"{p}_sh", (5, 9, 7), (0, .6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 5, 5), (0, -4.2, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -5.6, 0), (-44, 0, 0), [box(f"{p}_fore", (4, 7, 4), (0, -1.9, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.2, .2), (16, 0, 0), [box(f"{p}_palm", (5, 3, 5), (0, -1.5, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.8, 2.6), (-.6, 2.9), (.6, 2.9), (1.8, 2.6)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.2, hip - 2.2, -.5), (-22, 0, 0), [box(f"{p}_th", (5, 11, 9), (k * .3, -1.8, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (4, 5, 6), (k * .2, -7.0, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -7.3, 0), (38, 0, 0), [box(f"{p}_calf", (4, 5, 5), (k * .1, -1.2, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (4, 5, 4), (0, -3.6, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.4, 0), (-16, 0, 0), [box(f"{p}_sole", (5, 3, 6), (0, -1.5, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-1.7, 3.1), (0, 3.6), (1.7, 3.1)))]])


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

    class Sauro(H.Maker):
        def attack(self):
            """ducks under the chest of the enemy and heaves the tall spines of the shoulder up into it"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.35; h = .42 / T
            k = [(0, f()), (h * .55, add(f(-.13, 9, fl=(-.03, 0, 0), fr=(-.03, 0, 0)), H.spin(-9), n(20, 2, -14, -8), tl(-3, 24))), (h * .72, add(f(-.14, 9, fl=(.10, .07, 14), fr=(-.03, 0, 0)), H.spin(-9), n(22, 2, -14, -8), tl(-3, 28))),
                 (h, add(f(-.01, -7, fl=(.16, 0, 0), fr=(.02, 0, 0)), H.spin(12), body(0, 5, -9), n(16, 8, 10, 6), tl(4, -26))), (h + .10, add(f(0, -8, fl=(.16, 0, 0), fr=(.02, 0, 0)), H.spin(15), body(0, 6, -11), n(15, 8, 12, 8), tl(5, -32))),
                 (h + .28, add(f(-.03, -2, fl=(.12, 0, 0), fr=(.02, 0, 0)), H.spin(8), body(0, 2, 3), n(6, 4, 4, 2), tl(2, 12))), (1, f())]
            self.put("attack", T, keyed(k), 54, False); self.hit = .42

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail; rot, pos = H.BA.pose_from_anim(self.A["rest"], 0); up = lambda x: max(0.0, x)            # noqa: E731
            lying = {b: v for b, v in rot.items() if b.split("_")[0] in ("bl", "br", "fl", "fr") or b.startswith("tail")}; lying.update({b + "@pos": v for b, v in pos.items()})
            chin = self.reach(add(lying, body()), 6, gap=.6)
            # dust bath: goes down on its elbows, then on its belly, scrapes with the fore feet, rolls its flanks into the dust, the tail throws it over the back; stands up and shakes (beats fixed in DinoDustGoal)
            down = keyed([(0, f()), (.07, add(f(-.16, 13, fl=(.05, 0, 0), fr=(.12, 0, 0)), n(8, 0))), (.14, add(lying, chin)), (.76, add(lying, chin)), (.82, add(f(-.14, -9, fl=(.08, 0, 0), fr=(.03, 0, 0)), n(-4, 0))), (.87, f(-.02)), (1, f())])
            on = lambda t, a, b, r=.03: up(min(1, (t - a) / r, (b - t) / r)) if a < t < b else 0.0                                                                         # noqa: E731

            def bath(t):
                k, s = on(t, .15, .75), on(t, .86, .99, .02); w = 5 * (t - .15) / .6; q = 5 * (t - .86) / .13
                dig = {"fl_upper": [26 * k * S(2 * w), 0, 14 * k], "fr_upper": [-26 * k * S(2 * w), 0, -14 * k], "fl_lower": [-10 * k * S(2 * w + .2), 0, 0], "fr_lower": [10 * k * S(2 * w + .2), 0, 0]}
                roll = add(body(0, 7 * k * S(w), 8 * k * S(w + .2)), H.root(1.0 * k * abs(S(w + .2))), n(3 * k * S(2 * w), 0, -12 * k * S(w), -8 * k * S(w), 9 * k * S(w + .3)), tl(5 * k * up(S(2 * w)), 74 * k * S(w + .1)))
                shake = add(body(0, 2.5 * s * S(q + .2), 8 * s * S(q)), n(0, 0, 9 * s * S(q + .3), 7 * s * S(q + .4), 12 * s * S(q + .45)), tl(6 * s, 30 * s * S(q + .5)))
                return add(down(t), dig, roll, shake)
            self.put("dustbath", 8.0, bath, 160, False)
            # threat: head tucked under the crown of spines, it sways and swings them from side to side
            self.put("display", 2.6, lambda t: add(f(-.09, 6, fl=(.05, 0, 0), fr=(.05, 0, 0)), body(0, 7 * S(t), 6 * S(t + .12)), n(16, 6, -8 * S(t), -6 * S(t)), jaw(7 * up(S(2 * t))), tl(4, 36, t)), 40)
    return Sauro(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: the painted turtle, olive black with yellow lines on head and neck and red edges; desert: the regal horned lizard, pale sand with a dark band along the flank and rusty thorns; tundra: the porcupine, dark brown with cream quills, black at the tip"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); dust = False
    RAMP = {("forest", 1): [(30, 34, 28), (44, 50, 39), (60, 67, 50), (78, 85, 62), (102, 107, 78), (158, 150, 100), (188, 176, 122)],
            ("forest", 0): [(48, 50, 42), (66, 68, 57), (84, 86, 71), (104, 104, 86), (126, 124, 103), (162, 154, 126), (186, 176, 148)],
            ("desert", 1): [(104, 76, 58), (142, 108, 80), (174, 138, 102), (196, 164, 126), (212, 186, 150), (230, 212, 182), (240, 226, 202)],
            ("desert", 0): [(110, 92, 78), (138, 118, 100), (162, 142, 121), (180, 161, 139), (196, 179, 157), (216, 202, 182), (228, 217, 200)],
            ("arctic", 1): [(34, 27, 23), (50, 39, 32), (68, 54, 43), (87, 70, 56), (110, 91, 74), (146, 126, 104), (174, 155, 131)],
            ("arctic", 0): [(56, 49, 44), (74, 65, 58), (92, 82, 73), (110, 99, 89), (130, 118, 106), (158, 146, 133), (180, 169, 155)]}
    HEADC = {("forest", 1): ((0, 0, 0), (186, 160, 70)), ("forest", 0): ((0, 0, 0), (160, 142, 84)), ("desert", 1): ((0, 0, 0), (176, 128, 66)), ("desert", 0): ((0, 0, 0), (158, 126, 82)),
             ("arctic", 1): ((0, 0, 0), (128, 88, 52)), ("arctic", 0): ((0, 0, 0), (124, 98, 70))}
    # pale of a plate, its foot, horn of the spines, skin between the plates, second colour
    X_ = {("forest", 1): ((132, 134, 88), (46, 48, 38), (214, 184, 96), (36, 40, 33), (176, 62, 40)), ("forest", 0): ((136, 132, 104), (62, 62, 52), (186, 170, 124), (56, 58, 49), (150, 92, 70)),
          ("desert", 1): ((236, 214, 176), (134, 92, 66), (182, 92, 56), (150, 114, 86), (112, 66, 46)), ("desert", 0): ((214, 198, 172), (134, 112, 94), (170, 122, 92), (146, 126, 108), (128, 102, 86)),
          ("arctic", 1): ((126, 104, 82), (48, 38, 32), (232, 220, 188), (42, 33, 28), (30, 24, 22)), ("arctic", 0): ((134, 120, 106), (72, 63, 56), (206, 196, 176), (66, 58, 51), (66, 57, 51))}
    HORN = (60, 53, 47)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def stripe(self, x, y, z, v):
        """lines on the side of the head: yellow in the turtle, a dark one through the eye in the lizard"""
        if self.v == "forest" and x > 2.5:
            k = (y - .22 * z + 20) % 3.6
            if k < 1.0: return mix(self.X[3], (212, 182, 72) if self.male else (170, 158, 110), .92)
        if self.v == "desert" and .50 < v < .60: return mix(self.ramp[2], self.X[4], .6)
        return None

    def sheet(self, a, b):
        """grown-together plates over the hips: round ones in a net of small ones"""
        r = math.floor(b / 4); a += 2 * (r % 2); u, w = a % 4 - 2, b % 4 - 2; d = math.hypot(u, w); X = self.X
        if d < .8: return mix(X[1], X[0], .95)
        if d < 1.6: return mix(X[1], X[0], .60)
        return mix(X[1], X[0], .16)

    def powder(self, bone, c, face, i, j, rw, rh):
        """the dust that lies on it after a bath: grey, the game gives it the colour of the ground"""
        r = c.role; _, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r in ("heye", "tongue", "hbill", "hjbill", "hnose") or face == "top" and bone == "jaw" or face == "bottom" and bone == "head": return None
        k = .60 + .36 * nr[1] + (.34 if y < 9 else 0) + .55 * (vnoise(x, y, z, 5, 12) - .5) - (.25 if r.startswith("spine") else 0) - (.18 if bone in ("head", "jaw") else 0)
        if rnd(i, j, sum(map(ord, c.key)) + ord(face[0])) > min(.93, k): return None
        g = 232 + 40 * (rnd(math.floor(x * 1.3), math.floor(z * 1.3), math.floor(y * 1.3)) - .5) + 14 * nr[1]; return (min(255, g),) * 3

    def texel(self, bone, c, face, i, j, rw, rh):
        if self.dust: return self.powder(bone, c, face, i, j, rw, rh)
        if bone in ("head", "jaw", "l_lid", "r_lid"): return SH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; X = self.X
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                        # noqa: E731
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v])))
            if r == "neck" and self.v == "forest" and v < .62 and math.floor(v * 9) % 2 == 0: return mix(X[3], (212, 182, 72) if self.male else (170, 158, 110), .80)     # yellow lines run on along the neck
            if self.v == "desert" and .50 < v < .66 + .08 * (vnoise(x, y, z, 5, 3) - .5): return mix(T(t), X[4], .62)                 # dark band between flank and back
            if v > .62 + .06 * (vnoise(x, y, z, 5, 3) - .5):                                                                 # ossicles in the skin between the big plates
                peb = rnd(math.floor(x * 1.01), math.floor(z), 7 + math.floor(y))
                if peb > .66: return mix(X[3], X[0], .34 + .25 * peb)
                if self.v == "desert" and vnoise(x, 0, z, 7, 6) > .62: return mix(T(t), X[4], .55)
                return mix(T(t), X[3], .45)
            if .24 < v < .5 and rnd(math.floor(x + y), math.floor(z), 3) > .88: t += .8
            return T(t)
        if r == "shield": return self.sheet(abs(x), z + 40) if face == "top" else mix(X[1], X[0], .3)
        if r == "osteo":
            rim = face == "top" and (i in (0, rw - 1) or j in (0, rh - 1)); return mix(X[1], X[4], .8) if rim and self.v == "forest" and rw > 2 and (i + j) % 2 else mul(mix(X[1], X[0], .28 if rim else .8), .94 if (i + j) % 3 == 2 else 1)
        if r == "cone": return mul(mix(X[1], X[0], 1.0 if face == "top" else .7), 1.06 if face == "top" else .94)
        if r.startswith("blade"):
            if self.v == "forest": return mul(X[4] if r == "blade1" or (j % 3 == 1) else mix(X[1], X[4], .25), 1 if face == "top" else .82)       # red edge of the shell
            return mul(mix(X[1], X[2], .25 if r == "blade0" else .85), 1 if face == "top" else .82)
        if r.startswith("spine"):                                                                                             # dark foot, horn towards the tip
            t = {"0": .06, "1": .62, "2": 1.0}[r[-1]] + (.42 * nz - .1 if r != "spine2" and face not in ("front", "back") else 0); t = max(0, min(1, t))
            if self.v == "arctic" and (r == "spine2" and "t" in c.key[-1:] or t > .97 and face in ("front",)): return X[4]                   # black tip of the quill
            if self.v == "forest" and r == "spine0" and j % 3 == 1: return mix(X[1], X[4], .75)
            return mul(mix(X[1], X[2], t), (1.05 if nr[1] > .4 else .93) * (.95 if (i + j) % 4 == 0 else 1))
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(.74, y / 24)); t = interp(self.TONE, v) if y > 8 else 3.0
            if out and rnd(math.floor(z), math.floor(y), 9) > .84 and y > 4: return mix(X[1], X[0], .55)                       # scattered scutes on the outer side
            if out and self.v == "forest" and y > 6 and math.floor(y + z * .4) % 5 == 0: return mix(self.ramp[2], X[4], .6)
            return T(t if out else t + .8, .4)
        if r == "foot": return T(2.8 - (.6 if j == 0 else 0), .4)
        if r == "hoof": return mul(mix(self.HORN, X[0], .25), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
