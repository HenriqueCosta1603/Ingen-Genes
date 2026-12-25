"""InGen Genes, new dinosaur no. 29 - Stenonychosaurus inequalis. Few sharp blocks; every feather of wing and tail is a thin plate.
Measured on the skeleton of Russell & Seguin 1982 (Syllogeus 37, table 2: skull 242 mm, neck 405, back 465, hips 222, humerus 157, thigh bone 330, shin 405) and on the
silhouettes of Troodon by S. Hartman and R. Amos and of Gobivenator (phylopic.org), used only to take measurements. 1 model pixel = 3 cm.
Identity: a slim runner on very long legs, big round head on a slender neck with huge eyes that look forward, short arms with grasping hands, a small sickle claw, a long low tail with a leaf of feathers.
Against the raptors: longer shins and feet, shorter arms and wings, smaller sickle claw, rounder head, larger eyes.
Fact: about 2.5 m and 35 kg; one of the largest brains for its size among dinosaurs; eyes partly turned forward, perhaps active at night (Currie 1987); hands that could hold things (Russell & Seguin 1982);
teeth of a mixed feeder (Holtz et al. 1998); several females shared one nest (Troodon, Tagliavento et al. 2023); grown in 3 to 5 years.
Guess: all colours (after kakapo, burrowing owl and snowy owl, birds of the night), opening doors, learning the moves of an attacker."""
from kit67 import *
from skin import *
import raptor as R67, steno_head as SH
from fold import fold
SP, HIP, SCALE, LIKE = "stenonychosaurus", 28.0, .48, "velociraptor"
SHUT = (0, 0, 0); SHUTX = .72; PITCH = 8
SHOW = ("walk", "run", "fiddle", "dodge", "idle", "attack"); LABEL = dict(run="corre", fiddle="abre a porta", dodge="desvia do golpe", idle="olha em volta como coruja", attack="ataca")
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:bone", 0, 2), ("minecraft:feather", 1, 4)],
    parts=dict(tooth=8, skull=6, jaw=3, claw=4, hindlimb=4, forelimb=3, spine=2, tail=2, pelvis=1, ribcage=1, egg=3, skin_feather=1),
    java=["size(2.5, 1.2, 0.57, 0.88, 0.45)", "body(35, 11.5, 5)", "egg(EggSize.SMALL, 7000, 0x4E6028, 0xE0D890)",
          "life(Diet.OMNIVORE, Social.PACK, Hunt.PACK, Activity.NOCTURNAL, 75, 70, Defense.FIGHT)", "strike(4, 14)", "famousFor(SourceType.TOOTH)", "outwits()"],
    pt=("Stenonychosaurus", "Cretáceo Sup. · Onívoro", "Olhos enormes e cérebro grande. Caça à noite, abre portas de madeira e aprende a desviar de quem já bateu nele.\n\nDNA: Badlands. O dente fóssil é 3x mais provável de ser dele."),
    en=("Stenonychosaurus", "Late Cretaceous · Omnivore", "Huge eyes and a big brain. Hunts at night, opens wooden doors and learns to dodge whoever has hit it.\n\nDNA: Badlands. Fossil teeth are 3x more likely to be his."))
CYCLE = dict(walk=(.72, .80, .62, .18, .05, .028, 1, 3, 34), run=(.36, 1.15, .28, .34, .09, .050, 6, 1.5, 48), stalk=(1.0, .80, .70, .20, .20, .006, 5, 1.5, 24),
             t=.9, tail=(1, .6, .4, .3), wave=5, strike="snap")
# z, y, up, down, half width
ST = dict(t5=(-49, 27.4, .7, .7, .6), t4=(-35, 28.2, .9, .9, .8), t3=(-22, 28.8, 1.2, 1.3, 1.1), t2=(-12, 29.0, 2.0, 2.4, 1.8), t1=(-4, 28.4, 3.2, 4.2, 2.9),
          h1=(4, 27.9, 4.0, 5.2, 3.6), b1=(11, 27.8, 4.1, 5.7, 3.7), b2=(16, 28.8, 3.3, 4.4, 2.9))
NK = dict(n0=(14, 28.8, 3.3, 5.0, 2.8), n1=(19.4, 35.0, 2.0, 2.2, 1.75), n2=(22.2, 41.0, 1.6, 1.6, 1.5))
PIV = dict(body=(0, 28), tail_1=(-4, 28.6), tail_2=(-12, 29.0), tail_3=(-22, 28.8), tail_4=(-35, 28.2), neck_1=(15, 30.2), neck_2=(19.2, 35.2), head=(22.0, 41.6))


def hb(key, size, c, rot=(0, 0, 0), role="skin", inflate=0.0, **tag):
    """a box in model pixels, painted with 2 x 2 texels per pixel (half pixels allowed)"""
    return fine([box(key, tuple(2 * v for v in size), tuple(2 * v for v in c), rot, role, inflate * 2, **tag)], 2)[0]


def plume(key, root, L, w, rot, role, **tag):
    """one feather: a plate half a pixel thick, root at root, pointing back; w = (thickness, breadth) or (breadth, thickness) in half pixels"""
    R = ry(math.radians(rot[1])) @ rx(math.radians(rot[0])); c = np.array(root, float) + R @ np.array([0, 0, -L / 2])
    return fine([box(key, w + (L * 2,), tuple(v * 2 for v in c), euler(R), role, **tag)], 2)


def frond(bone, z0, z1, N=11):
    """pairs of tail feathers along the hinder half of the tail; the front ones lie over the ones behind: together a long leaf"""
    out = []; pz, py = PIV[bone]
    for q in range(N):
        t = q / (N - 1); z = -20.5 - 27.5 * t
        if not z1 <= z < z0: continue
        yaw, L, w = 24 - 21 * t, 6.5 + 3.0 * math.sin(math.pi * min(1, t + .12)), 5 if t > .3 else 4; axis = interp([(s[0], s[1]) for s in sorted(ST.values())], z)
        for s, k in (("l", 1), ("r", -1)): out += plume(f"rect{q}_{s}", (k * (.45 + .25 * t), axis + .45 - q * .05 + (0 if k > 0 else -.09) - py, z - pz), L, (w, 1), (1.6 - 3.2 * (1 - t) + .12 * q, -k * yaw, 0), "rect", n=q, k=k)
    return out


def build(hip=HIP):
    m = D.Model(SP, .8, shadow=.45); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        d = lambda *v: tuple(2 * e for e in v); k = {n: d(*v) if isinstance(v, tuple) else v * 2 if n in ("ob", "ot") else v for n, v in k.items()}
        return fine(loft(key, d(A[0] - pz, A[1] - py), d(B[0] - pz, B[1] - py), d(*A[2:]), d(*B[2:]), role, side=False, **{**dict(wt=.92, wb=.74), **k}), 2)

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        hb("mantle", (4.5, 1, 9), (0, 3.9, 9.4), (-3, 0, 0), "plume"), hb("mantle2", (4, 1, 8), (0, 4.0, 1.4), (5, 0, 0), "plume"), hb("vent", (3, 2.5, 5), (0, -2.0, -4.6), (-20, 0, 0), "down")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), hb("ruff", (4.5, 3, 5), (0, .9, 1.2), (-46, 0, 0), "plume")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, .3), ob=2))
    SH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *frond("tail_2", -12, -22)])
    bone("tail_3", "tail_2", [hb("tail3", (2, 2, 14), (0, -.3, -6.4), (-2.6, 0, 0), "tail", .06), *frond("tail_3", -22, -35)])
    bone("tail_4", "tail_3", [hb("tail4", (1, 1, 13), (0, -.35, -6), (-3.2, 0, 0), "tail", .1), *frond("tail_4", -35, -60)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def wing(m, s, k):
    """short arm, folded: upper arm back, forearm forward, the hand hangs free in front of the feathers"""
    m.add(f"{s}_arm", "body", (k * 3.5, -.6, 14.6), (46, 0, 0), [hb(f"{s}_upper", (2, 6, 3), (k * .1, -2.4, 0), (0, 0, 0), "arm"), hb(f"{s}_covert", (1, 6, 5), (k * 1.25, -2.3, -.7), (0, 0, 0), "covert")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .2, -5.2, 0), (-122, 0, 0), [hb(f"{s}_lower", (2, 6, 2), (0, -2.5, 0), (0, 0, 0), "arm", -.05), hb(f"{s}_cov2", (1, 5, 4), (k * 1.05, -2.0, -1.2), (24, 0, 0), "covert"),
        *[c for i, L in enumerate((6.4, 7.0, 7.4, 7.6, 7.4)) for c in plume(f"{s}_sec{i}", (k * (.95 - .10 * i), -.4 - .95 * i, -.6), L, (1, 4), (57 - 2.5 * i, k * (1 + .4 * i), 0), "remex", n=i, k=k)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -5.0, 0), (46, 0, 0), [hb(f"{s}_palm", (2, 3, 2), (0, -1.1, .2), (0, 0, 0), "scale", -.08),
        *[c for i, L in enumerate((6.8, 6.2, 5.2)) for c in plume(f"{s}_pri{i}", (k * (.52 - .10 * i), -.2 - .8 * i, -.5), L, (1, 4), (2 - 5 * i, k * (2 + .4 * i), 0), "remex", n=i + 5, k=k)],
        *[c for i, (x, z, r, L) in enumerate(((-.75, .9, -34, 2), (-.1, .5, -8, 4), (.6, .2, 6, 3))) for c in fine([                    # three long fingers, the first one set against the others
            box(f"{s}_f{i}", (2, L * 2, 2), (x * k * 2, (-1.6 if i == 0 else -2.4) * 2 - L, z * 2 + (1 if i == 0 else 0)), (r, 0, 0), "digit", -.1),
            box(f"{s}_c{i}", (1, 4, 2), (x * k * 2, (-1.6 if i == 0 else -2.4) * 2 - L - (L + 1.3) * math.cos(math.radians(r)), z * 2 + (1 if i == 0 else 0) - (L + 1.3) * math.sin(math.radians(r)) - .3), (r + 20, 0, 0), "claw")], 2)]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 3.0, hip, 0), (-40, 0, 0), [
        hb(f"{s}_th1", (3.5, 8.5, 7), (k * .55, -2.3, -.2), (5, 0, 0), "thigh"), hb(f"{s}_th2", (4, 6, 6), (k * .3, -7.6, .1), (0, 0, 0), "thigh", -.06), hb(f"{s}_trous", (2, 8, 4), (k * .4, -6.2, -3.0), (13, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -11.0, 0), (74, 0, 0), [
        hb(f"{s}_calf", (3, 8, 5), (k * .1, -2.8, -.6), (3, 0, 0), "thigh"), hb(f"{s}_cuff", (3, 6, 3), (k * .1, -6.6, -.7), (5, 0, 0), "down", -.1), hb(f"{s}_shank", (1.5, 5, 2), (0, -11.0, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -13.5, 0), (-44, 0, 0), [hb(f"{s}_meta", (1.5, 9, 2), (0, -3.8, 0), (0, 0, 0), "foot")])
    H = lambda key, size, c, r, role, inf=0.0: fine([box(key, size, tuple(2 * v for v in c), r, role, inf)], 2)
    m.add(f"{s}_toe", f"{s}_foot", (0, -8.0, 0), (10, 0, 0), [
        *H(f"{s}_pad", (5, 3, 5), (k * .1, -.6, .1), (0, 0, 0), "foot"),
        *H(f"{s}_toe3", (3, 2, 9), (k * .15, -.75, 3.2), (0, 0, 0), "foot"), *H(f"{s}_toe4", (2, 2, 8), (k * 1.35, -.75, 2.6), (0, k * 18, 0), "foot"),
        *H(f"{s}_claw3", (1, 2, 4), (k * .15, -.85, 6.1), (8, 0, 0), "claw"), *H(f"{s}_claw4", (1, 2, 3), (k * 2.2, -.9, 5.0), (8, k * 18, 0), "claw"),
        *H(f"{s}_hallux", (1, 2, 4), (-k * .7, -.3, -1.5), (-16, k * 14, 0), "claw")])
    m.add(f"{s}_sickle", f"{s}_toe", (-k * 1.15, -.1, .6), (0, 0, 0), [                                             # carried off the ground
        *H(f"{s}_sbase", (2, 2, 5), (0, .5, 1.0), (-34, 0, 0), "foot"), *H(f"{s}_sick1", (1, 3, 4), (0, 1.75, 2.4), (-26, 0, 0), "claw", .1), *H(f"{s}_sick2", (1, 2, 3), (0, 2.1, 3.7), (14, 0, 0), "claw"), *H(f"{s}_sick3", (1, 1, 3), (0, 1.6, 4.8), (46, 0, 0), "claw")])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """moves like a bird of prey on long legs: head dead still or turned in one jerk, tilts it to judge the distance"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Steno(A.Maker):
        def attack(self):
            s, arms, tail, claw = self.stand, self.arms, self.tail, self.sickle; T = .70
            k = [(0, s(0)), (.14, add(s(-.06, (-.06, .05)), neck(-18, 8), body(-5), jaw(30), arms(30, 16, 20, 10), tail(-3))),                    # draws back, hands ready
                 (.29, add(s(-.13, (.26, -.16)), neck(36, -22), body(13), jaw(4), arms(66, 6, 58, 26), tail(6), claw(20, 0))),                     # lunges, bites and grabs
                 (.44, add(s(-.10, (.20, -.13)), neck(20, -14, 12, 16, 12), body(7, 3), jaw(4), arms(38, 2, 26, 44), tail(2, 8))),
                 (.58, add(s(-.09, (.16, -.11)), neck(18, -14, -12, -16, -12), body(5, -3), jaw(4), arms(32, 2, 20, 44), tail(1, -8))), (1, s(0))]
            self.put("attack", T, keyed(k), 28, False); self.hit = .29 * T

        def calm(self):
            super().calm(); s, arms, tail, w, claw, air = self.stand, self.arms, self.tail, self.c["wave"], self.sickle, self.air
            breathe = lambda t: add(body(.8 * S(t)), {"neck_1": [-.8 * S(t), 0, 0]})
            # idle: an owl on legs - the head turns in one jerk and stops dead, far to the back; tilts, bobs to judge a distance, looks at its own hand, preens
            look = keyed([(0, neck()), (.04, neck()), (.06, neck(-3, 2, 18, 40)), (.16, neck(-3, 2, 18, 40)), (.18, neck(-3, 2, -26, -56)), (.29, neck(-3, 2, -26, -56)), (.31, neck(-4, 0, -4, -6, 26)), (.38, neck(-4, 0, -4, -6, 26)), (.40, neck(-4, 0, -4, -6, -24)), (.46, neck(-4, 0, -4, -6, -24)), (.48, neck()),
                          (.53, neck(26, 20, 10, 12, 10)), (.70, neck(26, 20, 10, 12, -12)), (.74, neck()), (.78, neck(-8, 4)), (.93, neck(-8, 4)), (.97, neck()), (1, neck())])

            def idle(t):
                hand, bob = wave(t, .50, .73), wave(t, .78, .94); q = S(30 * t)
                return add(s(-.02 + .01 * S(2 * t) - .05 * bob * max(0, S(18 * t))), breathe(4 * t), look(t), neck(8 * bob * S(18 * t), -8 * bob * S(18 * t)), tail(0, w, 2 * t),
                           arms(44 * hand, 6 * hand, 44 * hand, 30 * hand + 22 * hand * q, l=1, r=.15), arms(2 * S(2 * t)), jaw(4 * hand * max(0, q)), claw(28 * wave(t, .18, .28) * max(0, S(20 * t)), 0))
            self.put("idle", 11.0, idle, 190)
            # alert: tall, head still, slowly tilting: both eyes on one spot
            tilt = keyed([(0, neck(-10, 2, 0, 0, 0)), (.10, neck(-10, 2, 3, 4, 22)), (.38, neck(-10, 2, 3, 4, 24)), (.46, neck(-14, 6)), (.60, neck(-14, 6, -3, -4, -20)), (.90, neck(-14, 6, -3, -4, -22)), (1, neck(-10, 2))])
            self.put("alert", 4.0, lambda t: add(s(.02), body(-7), breathe(2 * t), tilt(t), tail(5, w * .4, t), arms(-4)), 64)
            # threat: feathers and arms spread, low, tail leaf up, snaps the beak-like jaws
            self.put("display", 1.8, lambda t: add(s(-.12 + .02 * S(2 * t), (.10, -.08)), body(9, 5 * S(t)), neck(-14, 4 + 4 * S(2 * t), 0, 10 * S(t), 14 * S(t)), jaw(18 + 14 * S(6 * t)), arms(30, 58 + 6 * S(6 * t), 40, 10), tail(12, 8, t)), 40)
            # the door: walks up, tilts the head at it, feels along the edge with both hands, finds the latch, pushes
            f = keyed([(0, s(0)), (.10, add(s(.01), body(-8), neck(4, 4, 0, 0, 20))), (.24, add(s(.01), body(-9), neck(8, 6, 4, 4, 24), arms(50, 4, 40, -20, .2, 1))), (.34, add(s(.01), body(-10), neck(10, 6, 0, 0, -18), arms(74, 2, 62, -30, 1, 1))),
                       (.70, add(s(.01), body(-10), neck(12, 6, 0, 0, -14), arms(76, 0, 64, -30, 1, 1))), (.80, add(s(-.04, (.12, -.10)), body(4), neck(4, -4), arms(84, 6, 84, 10, 1, 1))), (.90, add(s(-.03, (.06, -.05)), body(2), neck(-6, 4), arms(30, 4, 30))), (1, s(0))])
            self.put("fiddle", 2.0, lambda t: add(f(t), arms(8 * S(7 * t) * wave(t, .30, .74), 0, 10 * S(7 * t + .2) * wave(t, .30, .74), 26 * S(9 * t) * wave(t, .30, .74), 1, 0), arms(-6 * S(7 * t) * wave(t, .30, .74), 0, 8 * S(6 * t) * wave(t, .30, .74), 26 * S(8 * t + .3) * wave(t, .30, .74), 0, 1),
                                                  neck(0, 0, 0, 0, 5 * S(5 * t) * wave(t, .30, .74)), tail(6, 6, 2 * t)), 60, False)
            # slips aside: drops, one long hop, lands on both feet with the eyes still on the attacker
            d = keyed([(0, s(0)), (.14, add(s(-.24), body(2, 0, -10), neck(-6, 4), arms(10, 20, 10))), (.40, add(air(.16, .04, .20, 22, 20), body(-8, 0, -16), neck(-8, 8, 0, 0, 16), arms(24, 62, 48, 16), tail(12, -10))),
                       (.66, add(air(.06, .02, .05, 0, 0), body(-4, 0, -6), neck(-6, 6, 0, 0, 8), arms(20, 50, 40, 10), tail(8, -6))), (.80, add(s(-.20), body(6), neck(-6, -2), arms(8, 20, 14), tail(-4))), (1, s(0))])
            self.put("dodge", .6, d, 20, False)
    return Steno(sp)


def post(mk):
    R67.post(mk, 5.0, ("thigh", "hand")); fold(mk)


class Coat(R67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HIPV = .76
    # three birds of the night. forest: kakapo, moss green with dark and yellow flecks; desert: burrowing owl, brown with rows of white spots; tundra: snowy owl, white (female: barred all over)
    RAMP = {("forest", 1): [(36, 42, 26), (54, 66, 34), (76, 92, 42), (98, 116, 52), (128, 142, 68), (170, 174, 102), (200, 198, 134)],
            ("forest", 0): [(48, 46, 34), (68, 66, 46), (88, 86, 58), (108, 104, 72), (132, 126, 90), (166, 158, 118), (190, 182, 146)],
            ("desert", 1): [(66, 44, 32), (94, 64, 44), (122, 86, 58), (148, 109, 74), (178, 140, 100), (216, 188, 150), (238, 222, 194)],
            ("desert", 0): [(88, 70, 56), (112, 91, 73), (136, 113, 91), (156, 133, 109), (180, 157, 131), (210, 191, 165), (226, 212, 190)],
            ("arctic", 1): [(150, 152, 156), (190, 192, 195), (212, 214, 216), (225, 226, 227), (234, 235, 235), (241, 241, 240), (247, 247, 245)],
            ("arctic", 0): [(126, 122, 118), (166, 162, 157), (190, 186, 180), (206, 203, 197), (218, 215, 210), (230, 228, 223), (238, 236, 231)]}
    # crest, eye; wing feather, its bars, bare skin
    X = {("forest", 1): ((52, 48, 28), (232, 190, 62), (62, 72, 38), (186, 184, 104), (112, 104, 88)), ("forest", 0): ((66, 58, 40), (206, 166, 74), (80, 76, 52), (160, 150, 108), (116, 108, 94)),
         ("desert", 1): ((84, 52, 34), (240, 170, 52), (104, 72, 50), (232, 214, 182), (128, 108, 92)), ("desert", 0): ((104, 82, 64), (214, 158, 74), (124, 102, 82), (214, 197, 170), (134, 118, 104)),
         ("arctic", 1): ((120, 122, 128), (240, 192, 48), (232, 233, 233), (112, 114, 120), (74, 74, 80)), ("arctic", 0): ((92, 88, 86), (222, 178, 66), (212, 209, 204), (96, 92, 90), (88, 86, 88))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # pale lines of the face, shade round the eye
    FACE = {("forest", 1): ((190, 188, 118), (66, 72, 38)), ("forest", 0): ((176, 168, 126), (78, 74, 52)), ("desert", 1): ((236, 222, 196), (98, 66, 46)), ("desert", 0): ((222, 208, 184), (112, 90, 72)), ("arctic", 1): ((246, 246, 244), (186, 188, 192)), ("arctic", 0): ((234, 231, 226), (156, 151, 146))}

    def streak(self, col, i, j, z):
        """crown: short dark shafts between paler edges"""
        k = rnd(i, j // 2, math.floor(z))
        if self.v == "arctic": return mix(col, self.EXTRA[(self.v, int(self.male))][1], .75) if not self.male and (i + 2 * (j // 2)) % 4 == 0 and k > .3 else col
        if self.v == "desert": return mix(col, self.EXTRA[(self.v, 1)][1], .55 if self.male else .35) if (i + 3 * (j // 2)) % 5 == 0 and k > .25 else col
        return mul(col, .72) if (i + j // 2) % 3 == 0 and k > .25 else col

    def fleck(self, s, v, x, y, z):
        """one breast or back feather is about 4 x 3 texels; returns a colour or None"""
        r = math.floor(y / 1.5); q = s + (r % 2) * .99; a = (q % 1.98) / 1.98; b = y / 1.5 % 1; key = rnd(math.floor(q / 1.98), r, 1 if x > 0 else 2); W, B, _ = self.EXTRA[(self.v, int(self.male))]; m = self.male
        if self.v == "forest":
            if v > .22 and b < .4 and key > .5: return mix(self.ramp[0], self.ramp[1], .35) if a < .5 else (mix(self.ramp[5], self.ramp[3], .3 if m else .6) if key > .74 else None)       # dark and yellow side by side
            return None
        if self.v == "desert": return B if v > .30 and a < .5 and b < .5 and key > .45 else mix(self.ramp[1], self.ramp[2], .3) if .12 < v <= .34 and b < .35 and a < .8 and key > .3 else None      # spots above, bars on the breast
        if m: return mix(B, self.ramp[2], .35) if v > .55 and b < .36 and a < .5 and key > .8 else None
        return mix(B, self.ramp[1], .4) if v > .16 and b < .40 and a < .7 and key > .45 else None

    def quill(self, c, face, nz, n, t, tail):
        """a flight feather: broad bars that run through all of them, dark shaft, pale tip"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); tip = c.d - 1 - row; m = self.male
        shaft = n == t // 2; bar = (row + (2 if n in (0, t - 1) else 0)) % 6 in (3, 4)
        if self.v == "arctic" and m: bar = bar and row > c.d * .5 and not tail or tail and tip in (2, 3)
        if tip < 1: return mix(W, B, .25 if self.v == "arctic" else .9)
        col = mix(W, B, .8 if self.v != "forest" else .62) if bar else W
        return mul(col, .80 if shaft and self.v != "arctic" else .92 if shaft else 1.08 if (row + n) % 3 == 0 else 1)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return SH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "remex": return self.quill(c, face, nz, min(c.h - 1, math.floor((1 - ny) * c.h)), c.h, False)
        if r == "rect": return self.quill(c, face, nz, min(c.w - 1, math.floor((nx if x > 0 else 1 - nx) * c.w)), c.w, True)
        if r in ("shin", "foot", "scale", "digit"): return mul(skin, (1.12 if j % 2 else .92) * (.85 if face == "bottom" else 1))
        if r == "arm": return T(2.4, .5)
        if r == "covert":
            d = 1 - nz; col = mix(self.ramp[2], W, min(1, .25 + d)); return mix(col, B, .45) if (math.floor(d * c.d) + 2 * (j // 3)) % 5 == 1 and j % 3 == 0 else mul(col, .84 if j % 3 == 2 else 1.0 if (i + j) % 2 else 1.05)
        if r == "down": return T(4.2 - (.8 if i % 2 == 0 else 0) + (.7 if j == rh - 1 else 0), .5)
        if r in ("torso", "neck", "tail", "plume", "thigh"):
            if r == "thigh": s, v = z, max(.30, min(self.HIPV, (y - 8) / 26 + .1)); 
            elif r == "plume": s, v = z, .9
            else: s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            out = nr[0] * (1 if x > 0 else -1)
            if r == "thigh" and abs(nr[0]) > .5: s, y = i * .5 + (.5 if c.key.endswith("2") else 0) + 1.3 * vnoise(x, y, z, 3, 2), 60 - j * .5 + .9 * vnoise(x, y, z, 2.5, 5)
            f = self.fleck(s + (0 if r != "neck" else y * .3), v, x, y if r != "plume" and abs(nr[1]) < .7 else x + 40, z) if out > -.5 or abs(nr[1]) > .5 else None
            if f is not None: return mul(f, .95 if (i + j) % 3 == 0 else 1.02)
            return T(interp(self.TONE, v - (.04 if self.v != "forest" else 0)) + (1 if r == "thigh" and out < -.5 else 0), .6)
        return super().texel(bone, c, face, i, j, rw, rh)
