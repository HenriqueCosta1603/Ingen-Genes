"""InGen Genes, new dinosaur no. 68 - Minmi paravertebra. Few sharp blocks. Known from back bones, ribs, belly armour and one long hind leg (Molnar 1980); everything else follows the almost whole skeleton of its close
relative QM F18101 from the same region (Molnar 1996, long called Minmi sp., now Kunbarrasaurus): measured on the plan of its armour, trunk 81 cm from shoulder to the end of the hips, upper arm 26.5 cm, skull 24 x 19.5 cm.
Identity: a small armoured one on long legs, a box-shaped head without a single horn, four big oval scutes across the neck, rows of small keeled scutes along the back, three teardrop plates round each hip and
triangular plates along the sides of the tail, which has no club.
Small details: scutes on the upper arm, the elbow and the calf, big scute on the shoulder with smaller ones behind it, chain mail of tiny bones in the skin, hoofed toes.
Against the Sauropelta (crown of spines), the Gastonia (blades) and the Euoplocephalus (club, horns): no spine anywhere, knee-high stance, half the size.
Fact: about 3 m and 300 kg (Paul 2016); Queensland, about 120 to 112 million years. In the belly of QM F18101 lay bitten-off leaves, seeds and small fruits swallowed whole (Molnar & Clifford 2000).
Guess: colours (after three animals of Australia: southern cassowary, thorny devil, eastern quoll), tail, larger tail plates of the male; that it spread the seeds (as the cassowary does) and slipped into thickets."""
from kit67 import *
from skin import *
import minmi_head as SH
SP, HIP, SCALE, QUAD, LIKE = "minmi", 19.0, .50, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = 1.3; DEADNECK = -8; PITCH = 10
FY = [15.4]
SHOW = ("walk", "sow", "run"); LABEL = dict(sow="planta com o esterco", thicket="escondido na moita")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 1, 3), ("minecraft:leather", 1, 2)], guide="forest",
    parts=dict(skull=4, jaw=3, tooth=4, spine=6, ribcage=4, pelvis=3, tail=4, forelimb=3, hindlimb=4, egg=1),
    java=["size(3.0, .80, .95, 0.72, 0.36)", "body(300, 8.4, 4)", "armor(10)", "egg(EggSize.SMALL, 8400, 0x23262A, 0x3E8FC0)",
          "life(Diet.HERBIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 30, 20, Defense.FLEE)", "strike(6, 24)", "famousFor(SourceType.BONE)", "orchards()", "noses(2.7)"],
    pt=("Minmi", "Cretáceo Inf. · Herbívoro", "Come frutas e planta as sementes no esterco. Perseguido, some na moita de espinhos.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Minmi", "Early Cretaceous · Herbivore", "Eats fruit and sows the seeds in its dung. When chased it slips into thorny bushes.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(.86, .62, .66, .17, .020, .9, 3.4, 12, WALK), run=(.40, .92, .42, .25, .040, 1.6, 3.4, 18, TROT), t=1.1, w=9, fight="club")
# z, y, up, down, half width; 32 px = 1 m
ST = dict(t5=(-53, 14.9, .4, .4, .5), t4=(-41, 15.7, .9, .9, 1.1), t3=(-28, 16.9, 1.5, 1.6, 2.1), t2=(-16, 18.4, 2.3, 2.5, 3.4), t1=(-6.5, 19.2, 3.7, 3.9, 5.8),
          h1=(1, 19.3, 4.9, 5.2, 7.0), b1=(9.6, 19.0, 5.6, 6.0, 7.5), b2=(17.6, 18.5, 5.2, 5.5, 6.4), b3=(23.2, 18.5, 4.1, 4.0, 4.7))
NK = dict(n0=(21.8, 18.6, 4.1, 4.3, 4.5), n1=(27.6, 20.0, 2.9, 3.2, 3.5), n2=(33.2, 21.6, 2.2, 2.3, 2.8))
PIV = dict(body=(0, 19), tail_1=(-6.5, 19.3), tail_2=(-16, 18.5), tail_3=(-28, 17.0), tail_4=(-41, 15.7), neck_1=(23.0, 18.8), neck_2=(27.8, 20.2), head=(33.4, 21.9))
WT = .58
Q = sorted([*ST.values(), *list(NK.values())[1:]]); G = lambda i, v: interp([(s[0], s[i]) for s in Q], v)                    # noqa: E731


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    c, u, d, w = (G(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(G(1, z + 3) + G(2, z + 3) - G(1, z - 3) - G(2, z - 3), 6)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def owner(z): return "neck_2" if z > 28 else "neck_1" if z > 24 else "body" if z > -6.5 else "tail_1" if z > -16 else "tail_2" if z > -28 else "tail_3" if z > -41 else "tail_4"


# z, ((share of the half width, long, wide), ...): small keeled scutes in rows along the back, the outer ones a little larger
ROWS = [(19.6, ((.18, 1, 1),)), (16.6, ((.18, 2, 1), (.50, 2, 1))), (13.4, ((.18, 2, 1), (.50, 2, 1), (.80, 2, 1))), (10.2, ((.18, 2, 1), (.50, 2, 1), (.80, 2, 2))), (7.0, ((.18, 2, 1), (.50, 2, 1), (.80, 2, 2))),
        (3.8, ((.18, 2, 1), (.50, 2, 1), (.80, 2, 2))), (.6, ((.18, 2, 1), (.50, 2, 1))), (-2.6, ((.18, 2, 1), (.52, 2, 1))), (-8.8, ((.24, 2, 1),)), (-12.6, ((.24, 2, 1),)), (-18.4, ((.26, 2, 1),)), (-23.2, ((.26, 2, 1),)), (-31.0, ((.3, 1, 1),)), (-36.0, ((.3, 1, 1),))]
# triangular plates along the side of the tail: z, how far they stand out, length at the foot
EDGE = [(-9.2, 3.2, 5), (-14.2, 3.0, 4), (-19.2, 2.8, 4), (-24.0, 2.5, 4), (-28.8, 2.2, 3), (-32.8, 1.9, 3), (-36.8, 1.6, 3), (-40.6, 1.3, 2)]
# the flank between the rows and the belly: z, height as share of down
SIDE = [(17.0, .1), (13.2, -.1), (9.4, .1), (5.6, -.1), (1.8, .1)]


def armour(bone):
    out = []; pz, py = PIV[bone]
    for n, (z, row) in enumerate(ROWS):
        if owner(z) != bone: continue
        for i, (f, l, w) in enumerate(row):
            x, y, t, sl = at(z, f); out += pair(f"co{n}{i}", (w, 1, l), (x, y - py + .18, z - pz - (.8 if i % 2 else 0)), (sl - 6, 0, t), "osteo")
    for n, (z, L, W) in enumerate(EDGE):
        if owner(z) != bone: continue
        x, c = G(4, z), G(1, z); out += pair(f"ed{n}", (L * .55 + 1, 1, W), (x + L * .27 - .7, c - py + .1, z - pz), (0, 12, -6), "blade0")
        out += pair(f"et{n}", (L * .45 + .5, 1, max(1, W - 2)), (x + L * .74 - .4, c - py - .05, z - pz - .7), (0, 22, -6), "blade1", -.12)
        out += pair(f"pm_e{n}", (L * .30 + .4, 1, 1), (x + L * 1.10 - .4, c - py - .1, z - pz - 1.2), (0, 30, -6), "blade1", -.16)
        if n < 7: out += pair(f"es{n}", (1, 1, 2), (x * .86, c - py - G(3, z) * .55, z - pz - 2.4), (0, 0, 28), "osteo")                    # the smaller ones below
    return out


def flank():
    out = []
    for n, (z, f) in enumerate(SIDE):
        x = G(4, z); out += pair(f"sd{n}", (1, 1, 2), (x + .02, G(1, z) - 19 + f * 10 - .4, z), (0, 0, 0), "osteo")
    # shoulder: one big scute next to the spine, three middling ones out to the side
    for n, (z, f, w, l) in enumerate(((21.6, .36, 3, 3), (20.4, .80, 2, 2), (17.6, .84, 2, 2))):
        x, y, t, sl = at(z, f); out += pair(f"sh{n}", (w, 1, l), (x, y - 19 + .22, z), (sl - 4, 0, t), "osteo"); out += pair(f"shk{n}", (1, 1, l - 1), (x + math.sin(math.radians(t)) * .8, y - 19 + .85, z - .2), (sl - 4, 0, t), "cone") if n == 0 else []
    # three teardrops along the edge of the hip bone, round to the tail, points out and back
    for n, (z, f, l, w, turn) in enumerate(((2.6, .97, 4, 2, 10), (-1.8, .98, 4, 3, 16), (-5.4, .96, 4, 3, 30))):
        x, y, t, sl = at(z, f); y -= 19.4; r = math.radians(turn); out += pair(f"hp{n}", (w, 1, l - 1), (x + .5, y, z), (6, turn, -16), "osteo")
        out += pair(f"ht{n}", (max(1, w - 1), 1, 2), (x + .5 + math.sin(r) * (l * .62), y - .05 + .15, z - math.cos(r) * l * .62), (6, turn, -16), "tear")
    return out


def scutes(bone):
    """four big ovals across the neck close behind the head, two on each side touching each other, a gap in the middle"""
    if bone != "neck_2": return []
    out = []; pz, py = PIV[bone]
    for n, (z, f, w, l) in enumerate(((30.8, .52, 3, 3), (30.2, 1.0, 1, 3))):
        x, y, t, sl = at(z, f); q = n == 1
        out += pair(f"nu{n}", (w, 3 if q else 1, l), (x + (.25 if q else .1), y - py + (-1.0 if q else .25), z - pz), (sl, 0, 0 if q else t * .6), "osteo")
        out += pair(f"nk{n}", (1, 1, 2), (x + (.85 if q else .1), y - py + (-.9 if q else .95), z - pz - .2), (sl, 0, 0 if q else t * .6), "cone")
    return out


def build(hip=HIP):
    m = D.Model(SP, 1.05, shadow=.75); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .94, wb=.66 if side else .80), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *armour("body"), *flank()])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", True, o=(1, 1), diag=1) + scutes("neck_1") + armour("neck_1"))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 0)) + scutes("neck_2") + armour("neck_2"))
    A, B = PIV["neck_2"], PIV["head"]; SH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(dict(diag=1) if n == 1 else {})) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 4.5, FY[0], 19.0), (26, 0, 0), [box(f"{p}_sh", (4, 8, 6), (0, .2, 0), (0, 0, 0), "leg"), box(f"{p}_el", (3, 5, 4), (0, -4.6, .1), (0, 0, 0), "leg", -.06),
        box(f"{p}_su", (1, 3, 2), (k * 1.8, -1.4, .2), (0, 0, 0), "osteo"), box(f"{p}_sl", (1, 2, 2), (k * 1.4, -5.2, -.6), (0, 0, 0), "osteo")])
    m.add(f"{p}_lower", f"{p}_upper", (0, -6.4, 0), (-40, 0, 0), [box(f"{p}_fore", (3, 7, 3), (0, -2.5, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.8, .1), (14, 0, 0), [box(f"{p}_palm", (4, 3, 4), (0, -1.3, .3), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 1), (k * x, -1.8, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.4, 2.2), (0, 2.6), (1.4, 2.2)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 4.5, hip - 1.0, -.2), (-26, 0, 0), [box(f"{p}_th", (4, 10, 8), (k * .3, -2.4, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (3, 5, 5), (k * .2, -7.6, .3), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.0, 0), (48, 0, 0), [box(f"{p}_calf", (3, 6, 5), (k * .1, -1.6, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (3, 5, 3), (0, -5.4, .1), (0, 0, 0), "leg"), box(f"{p}_sc", (1, 4, 1), (k * .2, -2.0, -2.9), (0, 0, 0), "osteo")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, 0), (-22, 0, 0), [box(f"{p}_sole", (4, 3, 5), (0, -1.4, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -1.9, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-1.4, 2.7), (0, 3.1), (1.4, 2.7)))]])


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
        def feed(self):
            """long legs and a short neck: it bends its elbows to get its beak to the ground"""
            return self.stand(-.13, 12, fl=(.08, 0, 0), fr=(-.02, 0, 0))

        def attack(self):
            """lowers the flat head and butts with it from below"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95; h = .34 / T
            k = [(0, f()), (h * .55, add(f(-.10, 5, fl=(-.02, 0, 0), fr=(-.02, 0, 0)), n(18, 0, -6, 6), tl(-2, 8))), (h, add(f(.03, -4, fl=(.10, 0, 0), fr=(.10, 0, 0)), {"body@pos": [0, 0, 1.2]}, n(-6, 0, 3, -10), tl(4, -6))),
                 (h + .10, add(f(.03, -6, fl=(.10, 0, 0), fr=(.10, 0, 0)), {"body@pos": [0, 0, 1.2]}, n(-14, 0, 5, -14), tl(5, -10))), (h + .30, add(f(0, -1), n(0, 0), tl(1, 4))), (1, f())]
            self.put("attack", T, keyed(k), 40, False); self.hit = .34

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail; rot, pos = H.BA.pose_from_anim(self.A["rest"], 0); up = lambda x: max(0.0, x)            # noqa: E731
            on = lambda t, a, b, r=.04: up(min(1, (t - a) / r, (b - t) / r)) if a < t < b else 0.0                                                         # noqa: E731
            # sowing: squats, lifts the tail, drops the dung (tick 26, DinoOrchardGoal), a step, then rakes earth over it with one hind foot after the other and wags the tail
            sq = keyed([(0, f()), (.12, add(f(-.07, -9), n(-4, 0), {"tail_1": [26, 0, 0], "tail_2": [14, 0, 0], "tail_3": [8, 0, 0]})), (.40, add(f(-.09, -11), n(-7, 0), {"tail_1": [32, 0, 0], "tail_2": [16, 0, 0], "tail_3": [8, 0, 0]})),
                        (.50, add(f(0, 3), n(3, 0), tl(4, 0))), (.88, add(f(0, 3), n(4, 0), tl(4, 0))), (1, f())])

            def sow(t):
                k = on(t, .50, .90); w = 4 * (t - .50) / .40; out = [sq(t), n(2 * on(t, .14, .40) * S(6 * t), 0, 0, 5 * k * S(w / 2)), tl(0, 26 * k * S(w))]
                for q, side in (("bl", 0), ("br", .5)):
                    a = (w / 2 + side) % 1; s = k if a < .5 else 0; b = a * 2                                                                     # forward, dig, throw back
                    if s: out.append({f"{q}_upper": [s * 30 * math.sin(2 * math.pi * b), 0, 0], f"{q}_lower": [s * 22 * math.sin(math.pi * b) ** 2, 0, 0], f"{q}_foot": [s * 16 * math.sin(math.pi * b) ** 2, 0, 0]})
                return add(*out)
            self.put("sow", 4.2, sow, 84, False)
            # in the thicket: belly on the ground, head tucked in, the armoured back to the outside; only the flanks breathe and the tail plates twitch
            lying = {b: v for b, v in rot.items() if b.split("_")[0] in ("bl", "br", "fl", "fr") or b.startswith("tail")}; lying.update({b + "@pos": v for b, v in pos.items()})
            chin = self.reach(add(lying, body()), 6, gap=.6); lay = add(lying, chin)
            self.put("thicket", 2.4, lambda t: add(lay, H.root(.006 * S(t)), n(1.2 * S(t), 0), tl(0, 9 * S(t) + 5 * S(3 * t))), 40)
            # courtship and threat: stands tall on its long legs, waves the plates of the tail from side to side
            self.put("display", 2.0, lambda t: add(f(.02, -5), body(0, 3 * S(t), 3 * S(t + .1)), n(-10, 0, 7 * S(t), 9 * S(t + .1)), jaw(8 * up(S(2 * t))), tl(12, 34, t)), 40)
    return Sauro(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: the southern cassowary, glossy black with a blue head and neck and a red patch behind it; desert: the thorny devil, sand yellow with rust-brown patches in pairs and a pale line down the back; tundra: the eastern quoll, dark
    brown with white dots, here the scutes are the dots"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); dust = False
    RAMP = {("forest", 1): [(20, 22, 26), (29, 32, 38), (40, 43, 50), (54, 57, 63), (72, 74, 78), (98, 97, 96), (122, 118, 112)],
            ("forest", 0): [(44, 39, 36), (58, 52, 47), (73, 66, 59), (90, 81, 72), (108, 98, 87), (134, 122, 108), (156, 143, 127)],
            ("desert", 1): [(122, 66, 34), (164, 104, 50), (198, 142, 68), (216, 168, 90), (228, 188, 118), (238, 212, 160), (244, 226, 186)],
            ("desert", 0): [(120, 88, 62), (150, 116, 82), (176, 142, 104), (194, 163, 124), (208, 181, 145), (224, 204, 174), (234, 218, 192)],
            ("arctic", 1): [(28, 23, 22), (40, 33, 30), (54, 44, 40), (70, 58, 51), (92, 77, 68), (170, 158, 144), (214, 206, 194)],
            ("arctic", 0): [(84, 68, 52), (104, 85, 65), (124, 102, 79), (142, 119, 94), (160, 138, 112), (198, 182, 160), (222, 210, 192)]}
    HEADC = {("forest", 1): ((0, 0, 0), (150, 84, 40)), ("forest", 0): ((0, 0, 0), (140, 96, 58)), ("desert", 1): ((0, 0, 0), (186, 134, 60)), ("desert", 0): ((0, 0, 0), (164, 126, 78)),
             ("arctic", 1): ((0, 0, 0), (96, 64, 40)), ("arctic", 0): ((0, 0, 0), (104, 76, 50))}
    # pale of a scute, its foot, horn of the plates, skin between the scutes, second colour
    X_ = {("forest", 1): ((118, 114, 106), (34, 36, 41), (134, 124, 106), (32, 35, 41), (196, 50, 44)), ("forest", 0): ((128, 116, 100), (58, 52, 47), (150, 136, 114), (62, 56, 51), (150, 84, 70)),
          ("desert", 1): ((242, 214, 156), (150, 92, 48), (168, 84, 42), (190, 134, 66), (134, 60, 32)), ("desert", 0): ((222, 200, 164), (140, 110, 80), (158, 118, 82), (168, 136, 100), (132, 92, 64)),
          ("arctic", 1): ((236, 230, 218), (60, 50, 45), (196, 184, 166), (40, 33, 30), (24, 20, 19)), ("arctic", 0): ((238, 230, 214), (110, 92, 72), (204, 190, 166), (106, 88, 68), (84, 68, 52))}
    BLUE = {1: ((38, 116, 172), (86, 172, 206), (44, 62, 128)), 0: ((78, 116, 138), (122, 154, 168), (70, 84, 112))}
    HORN = (52, 47, 44)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def stripe(self, x, y, z, v):
        """the side of the head: blue bare skin in the cassowary, a rusty bar through the eye in the thorny devil, pale spots in the quoll"""
        if self.v == "forest" and x > 2.2 and z < 20:
            a, b, d = self.BLUE[int(self.male)]; k = vnoise(x, y, z, 4, 3); return mix(mix(a, b, max(0, min(1, (.62 - v) * 1.5 + .5 * (k - .5)))), d, .55 if z < 3 else .1)
        if self.v == "desert" and (4.5 < z < 11.5 and v > .1 or z < -1): return mix(self.ramp[2], self.X[4], .72 if self.male else .5)
        if self.v == "arctic" and v < .5 and (math.floor(y / 2) * 3 + math.floor(z / 2)) % 7 == 0: return mix(self.ramp[2], self.X[0], .8)
        return None

    def patch(self, x, z):
        """0 to 1: the patches of the thorny devil, the same on both sides, a pale line between them"""
        a = abs(x); k = (z + 60) % 9.5; return 1.0 if a > .9 and 1.2 < k < 6.4 - .28 * abs(a - 3.5) + 1.6 * (vnoise(a, 0, z, 3, 4) - .5) else 0.0

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return SH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r = c.role; X = self.X
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                        # noqa: E731
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v])))
            if r == "neck" and self.v == "forest" and v < .74:                                                               # blue neck, a red patch low at the back of it
                a, b, d = self.BLUE[int(self.male)]; red = z < 27.5 + 2 * (vnoise(x, y, z, 3, 6) - .5) and v < .60; return mix(X[4], X[3], .1 + .3 * vnoise(x, y, z, 2, 2)) if red and z > 23.2 else T(t) if red else mix(mix(a, b, .5 * vnoise(x, y, z, 3, 3)), d, .75 if v > .6 else .25)
            if self.v == "desert" and v > .40 and self.patch(x, z): return mix(T(t), X[4], .78 if self.male else .55)
            if v > .60 + .06 * (vnoise(x, y, z, 5, 3) - .5):                                                                 # the chain mail of tiny bones in the skin
                peb = rnd(math.floor(x * 1.01), math.floor(z), 7 + math.floor(y))
                if self.v == "arctic": return X[0] if peb > .955 else T(t - .2)
                if peb > .70: return mix(X[3], X[0], (.16 if self.v == "forest" else .30) + .20 * peb)
                return mix(T(t), X[3], .35)
            if self.v == "arctic" and .28 < v and (rnd(math.floor(x + y), math.floor(z / 2), 3) > .86): return mix(T(t), X[0], .9)
            if .24 < v < .5 and rnd(math.floor(x + y), math.floor(z), 3) > .88: t += .7
            return T(t)
        if r in ("osteo", "tear", "cone"):
            if self.v == "desert" and r == "osteo" and self.patch(x, z): return mix(X[1], X[0], .25)
            k = dict(osteo=.72, tear=.95, cone=1.0)[r] if self.v != "arctic" else 1.0; return mul(mix(X[1], X[0], k), 1.05 if face == "top" else .80 if face == "bottom" else .92)
        if r.startswith("blade"):
            if self.v == "desert": return mul(X[4] if r == "blade0" and j % 3 == 1 else mix(X[1], X[0], .3 if r == "blade0" else .9), 1 if face == "top" else .82)
            return mul(mix(X[1], X[2], .30 if r == "blade0" else .92), 1 if face == "top" else .82)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(.74, y / 27)); t = interp(self.TONE, v) if y > 8 else 3.0
            if self.v == "desert" and out and (y + z * .3 + 20) % 6 < 2.4: return mix(T(t, .4), X[4], .7 if self.male else .5)
            if self.v == "forest" and y < 9: return mix(T(2.6, .3), (86, 84, 78), .5)
            if out and y > 4 and rnd(math.floor(z), math.floor(y), 9) > (.90 if self.v == "arctic" else .86): return mix(X[1], X[0], .9 if self.v == "arctic" else .45)
            return T(t if out else t + .6, .4)
        if r == "foot": return T(2.8 - (.6 if j == 0 else 0), .4)
        if r == "hoof": return mul(mix(self.HORN, X[0], .25), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
