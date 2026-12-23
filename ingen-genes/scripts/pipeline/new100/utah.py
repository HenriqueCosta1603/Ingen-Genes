"""InGen Genes, new dinosaur no. 5 - Utahraptor ostrommaysi. Few sharp blocks; feathers are broad plates in layers.
Body outline measured on the skeletal by S. Hartman (skeletaldrawing.com): tail 58 % of the length, head 15 %, hips at 25 %, narrow trunk.
Identity: a long lean raptor with strong legs. Low wedge-shaped head with short teeth, slender neck with raised feathers down the nape,
short trunk with a high back, wings on short arms, scaly yellow feet with the biggest sickle claw of all.
Against the Deinonychus: twice as long, thicker legs, shorter arms, nearly no fan on the tail.
Fact: 5 to 6 m, stocky legs, short trunk with tall spines, premaxilla larger than in Deinonychus, downturned jaw tip, front teeth that lean
forward, shorter tail rods (more flexible tail), 22 cm foot claw, one block of stone with an adult, four young and a hatchling.
Guess: feathers (known in its relatives), colours (golden eagle, roadrunner, wolverine), mantling over the kill (hawks do it), family life."""
from kit67 import *
from skin import *
import raptor as R67, deino as D67
SP, HIP, SCALE, LIKE = "utahraptor", 31.0, .76, "velociraptor"
SHOW = ("walk", "leap", "eat", "display", "attack", "idle"); LABEL = dict(leap="bote", eat="cobre a presa com as asas", display="abre as asas e ameaça", attack="agarra e chuta com a foice")
SHUT = (0, -2.1, 0)
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:bone", 1, 4), ("minecraft:feather", 2, 6)],
    parts=dict(claw=8, hindlimb=5, skull=3, jaw=3, tooth=4, spine=3, ribcage=2, pelvis=2, forelimb=3, skin_feather=1, egg=2),
    java=["size(6.0, 2.4, 1.3, 0.90, 1.0)", "body(480, 7.0, 12)", "egg(EggSize.MEDIUM, 9500, 0x4C3221, 0xCE963E)",
          "life(Diet.CARNIVORE, Social.PACK, Hunt.AMBUSH, Activity.CATHEMERAL, 60, 45, Defense.FIGHT)", "strike(7, 22)", "famousFor(SourceType.BONE)", "pounces()"],
    pt=("Utahraptor", "Cretáceo Inf. · Carnívoro", "O maior dos raptores: com até 6 m. Espera escondido, salta, derruba a presa e a prende com a garra em foice.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Utahraptor", "Early Cretaceous · Carnivore", "The largest raptor, up to 6 m long. It lies in wait, leaps, knocks the prey down and pins it with its sickle claw.\n\nDNA: Badlands. Fossil bones are 3x more likely to be his."))
CYCLE = dict(walk=(1.15, .74, .66, .16, .05, .026, 2, 4, 30), run=(.60, 1.0, .40, .28, .08, .040, 7, 2.5, 42), stalk=(1.5, .74, .73, .15, .24, .006, 6, 2, 22),
             t=1.2, tail=(1, .85, .75, .7), wave=7, strike="grapple")
# z, y, up, down, half width - read off the skeletal by S. Hartman (skeletaldrawing.com), 128 px = nose to tail tip
ST = dict(t5=(-66, 28.0, 1.0, 1.0, .9), t4=(-48, 28.3, 1.5, 1.5, 1.2), t3=(-29, 28.7, 2.3, 2.6, 1.9), t2=(-13, 29.4, 4.5, 5.0, 3.2), t1=(-4, 30.4, 7.2, 8.4, 4.6),
          h1=(8, 30.8, 9.2, 10.6, 5.3), b1=(18, 32.6, 7.8, 9.0, 5.0), b2=(25, 35.2, 5.8, 6.4, 3.8))
NK = dict(n0=(22, 35.2, 5.8, 7.2, 4.0), n1=(29.5, 41, 4.4, 4.8, 3.2), n2=(34, 45.5, 3.8, 4.0, 2.9))
PIV = dict(body=(0, 31), tail_1=(-4, 30.6), tail_2=(-13, 29.6), tail_3=(-29, 28.8), tail_4=(-48, 28.4), neck_1=(23.5, 36.4), neck_2=(29, 41), head=(33.5, 45.4))


def build(hip=HIP):
    m = D.Model(SP, 2.3, shadow=.9); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.72), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("back1", (5, 1, 9), (0, 8.7, 15.0), (5, 0, 0), "plume"), box("back2", (5, 1, 9), (0, 8.7, 6.6), (-8, 0, 0), "plume")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("nape1", (4, 2, 8), (0, 6.1, -.4), (-38, 0, 0), "hackle")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 0), ob=2), box("nape2", (4, 2, 7), (0, 5.2, -1.0), (-42, 0, 0), "hackle")])                  # raised feathers down the nape, nothing round the throat
    head(m)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3), ob=5))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 3), ob=4))
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), box("vane3", (7, 1, 12), (0, .3, -13), (-1, 0, 0), "vane")])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1)), box("vane4", (9, 1, 14), (0, .3, -9.6), (-1, 0, 0), "vane"), box("vane5", (6, 1, 7), (0, .5, -19.4), (-1, 0, 0), "vane")])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 4.0, -1.2, 21), (40, 0, 0), [box(f"{s}_upper", (3, 9, 4), (k * .4, -3.4, 0), (0, 0, 0), "arm"), box(f"{s}_covert", (1, 8, 6), (k * 1.9, -3.4, -1.0), (0, 0, 0), "covert")])
        m.add(f"{s}_forearm", f"{s}_arm", (k * .3, -7.2, 0), (-112, 0, 0), [box(f"{s}_lower", (2, 8, 3), (0, -3.4, 0), (0, 0, 0), "arm"), box(f"{s}_second", (1, 8, 11), (k * 1.2, .2, -3.4), (50, 0, 0), "wing")])
        m.add(f"{s}_hand", f"{s}_forearm", (0, -7.2, 0), (48, 0, 0), [
            box(f"{s}_palm", (3, 4, 2), (0, -1.4, 0), (0, 0, 0), "scale"), box(f"{s}_prim", (1, 5, 11), (k * 1.3, -.2, -4.8), (-10, 0, 0), "wing"),
            *[c for i, (x, z, r, n) in enumerate(((-1.0, .7, -10, 3), (0, .2, 0, 4), (1.0, -.6, 10, 2))) for c in (
                box(f"{s}_f{i}", (1, n, 1), (x * k, -3.0 - n / 2, z), (r, 0, 0), "scale", .04), box(f"{s}_c{i}", (1, 3, 1), (x * k, -4.0 - n, z + .2 - r * .02), (r + 24, 0, 0), "claw", -.05))]])
        leg(m, s, k, hip)
    return m


def head(m):
    """origin = joint with the neck; mouth line y -2.6. A long wedge: deep at the back, low at the nose; the teeth barely show"""
    m.add("head", "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), (0, 0, 0), [
        box("skull", (7, 8, 8), (0, 1.4, 3.0), (0, 0, 0), "skull"),
        box("occiput", (6, 6, 3), (0, 1.0, -1.6), (-24, 0, 0), "skull"),
        *pair("brow", (2, 1, 6), (3.0, 5.2, 4.2), (8, -4, 0), "brow"),
        box("forehead", (5, 2, 7), (0, 4.8, 4.4), (10, 0, 0), "forehead"), box("crown", (4, 2, 7), (0, 5.2, -1.2), (-16, 0, 0), "hackle"),
        box("snout", (6, 6, 5), (0, .7, 9.0), (13, 0, 0), "snout"), box("snoutmid", (5, 5, 5), (0, -.2, 13.0), (9, 0, 0), "snout"),
        box("nose", (4, 4, 3), (0, -.8, 16.4), (12, 0, 0), "snout"),                                         # the tall premaxilla
        box("cheek", (6, 4, 6), (0, -3.4, 2.2), (0, 0, 0), "cheek"),
        *[c for i, (z, x) in enumerate(((8.4, 2.6), (10.4, 2.6), (12.4, 2.1), (14.4, 2.1), (15.7, 1.7))) for c in pair(f"tooth{i}", (1, 1 + (i in (1, 3)), 1), (x, -2.7 - .5 * (i in (1, 3)), z), (8, 0, 0), "tooth", -.12)]])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (3.2 * k, 4.6, 4.6), (0, 0, 0), [box(f"{s}_lid", (1, 2, 3), (0, 0, 0), (0, 0, 0), "lid")])
    m.add("jaw", "head", (0, -2.7, 0), (0, 0, 0), [
        box("jaw", (5, 3, 8), (0, -.9, 6.6), (0, 0, 0), "jaw"), box("jawmid", (4, 2, 5), (0, -.7, 12.4), (2, 0, 0), "jaw"),
        box("chin", (4, 2, 4), (0, -1.1, 15.9), (14, 0, 0), "jaw"),                                          # the tip bends down, its teeth lean forward
        *pair("lean1", (1, 2, 1), (1.2, -.2, 17.4), (44, 0, 0), "tooth", -.12), box("tongue", (2, 1, 9), (0, .1, 9.6), (0, 0, 0), "tongue")])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 4.4, hip, 0), (-30, 0, 0), [
        box(f"{s}_th1", (5, 13, 12), (k * .5, -2.2, -.6), (4, 0, 0), "thigh"), box(f"{s}_th2", (5, 8, 9), (k * .4, -9.4, .2), (0, 0, 0), "thigh")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -12.6, 0), (62, 0, 0), [
        box(f"{s}_calf", (4, 10, 7), (k * .2, -3.2, -.8), (3, 0, 0), "thigh"), box(f"{s}_shank", (3, 8, 4), (0, -10.6, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14, 0), (-42, 0, 0), [box(f"{s}_meta", (3, 9, 4), (0, -3.4, 0), (0, 0, 0), "foot")])
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.6, 0), (10, 0, 0), [
        box(f"{s}_pad", (4, 2, 4), (k * .2, -.6, .4), (0, 0, 0), "foot"),
        box(f"{s}_toe3", (2, 2, 8), (k * .4, -.6, 5.4), (0, 0, 0), "foot"), box(f"{s}_toe4", (2, 2, 6), (k * 2.0, -.6, 4.0), (0, -k * 15, 0), "foot"),
        box(f"{s}_claw3", (1, 2, 3), (k * .4, -.7, 10.4), (0, 0, 0), "claw"), box(f"{s}_claw4", (1, 1, 2), (k * 3.0, -.9, 7.6), (0, -k * 15, 0), "claw"),
        box(f"{s}_hallux", (1, 1, 2), (-k * 1.4, -.2, -2.4), (-14, 0, 0), "claw")])
    m.add(f"{s}_sickle", f"{s}_toe", (-k * 1.9, .2, .8), (0, 0, 0), [
        box(f"{s}_sbase", (2, 2, 5), (0, 1.2, 1.6), (-38, 0, 0), "foot"), box(f"{s}_sick1", (1, 3, 3), (0, 3.8, 4.0), (-24, 0, 0), "claw", .1),
        box(f"{s}_sick2", (1, 2, 3), (0, 4.4, 6.1), (12, 0, 0), "claw", .02), box(f"{s}_sick3", (1, 1, 3), (0, 3.5, 8.0), (44, 0, 0), "claw", -.05)])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """holds with the hands, kicks with the sickle foot; opens the wings over whatever it has killed"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Utah(A.Maker):
        def kick(self, y=0.0, z=0.0, up=0.0, meta=-10, toe=0, back=0.0):
            """stands on the right leg, the left foot wherever the kick wants it (parts of the hip height)"""
            r, H = y * self.H, self.H
            return add(A.root(r), self.L.solve(self.L.z0 + z * H, self.L.y0 + up * H, meta, toe, r), self.R.solve(self.R.z0 + back * H, self.R.y0, -10, 0, r))

        def spread(self, up, turn, open_, l=1.0, r=1.0):
            """wings away from the body: raised by up, turned so that the feathers face forward, elbow opened"""
            return {b: v for s, k, f in (("l", 1, l), ("r", -1, r)) for b, v in ((f"{s}_arm", [-30 * f, turn * k * f, -up * k * f]), (f"{s}_forearm", [open_ * f, 0, 0]), (f"{s}_hand", [-26 * f, 0, 0]))}

        def attack(self):
            s, arms, tail, claw, kick = self.stand, self.arms, self.tail, self.sickle, self.kick; T = 1.1
            k = [(0, s(0)), (.13, add(s(-.10, (-.10, .05)), neck(-14, 6), body(6), jaw(20), arms(-10, 20, 10), tail(-6))),                        # sinks onto its legs
                 (.23, add(kick(-.02, .16, .42, -30, 26, -.03), body(-20), neck(6, 10), jaw(36), arms(48, 22, -14, -10), tail(9), claw(-10, 0))),      # hands out, foot up
                 (.32, add(kick(-.02, .72, .52, -84, -58, -.06), body(-20), neck(26, -8), jaw(10), arms(50, -6, -6, 34), tail(8), claw(58, 0))),         # tick 7: the foot goes in
                 (.46, add(kick(-.10, .36, .10, -40, 6, -.06), body(10), neck(28, -14, 8, 10, 8), jaw(4), arms(22, -4, 26, 38), tail(-4, 10), claw(66, 0))),   # rakes down and pulls the prey in
                 (.62, add(s(-.10, (.18, -.08)), body(9, 4), neck(20, -10, -10, -14, -8), jaw(4), arms(10, 2, 30, 26), tail(-2, -10), claw(16, 0))),
                 (.80, add(s(-.04, (.06, -.04)), body(-3), neck(-8, 0), jaw(14), arms(6, 14, 8))), (1, s(0))]
            self.put("attack", T, keyed(k), 30, False); self.hit = .32 * T; self.leap()

        def leap(self):
            super().leap(); s, air, arms, claw, tail = self.stand, self.air, self.arms, self.sickle, self.tail
            k = keyed([(0, s(0)), (.10, add(s(-.30), body(10), neck(8, -10), arms(-12), tail(-6))), (.26, add(air(0, -.44, 0, 36, 20), body(-12), neck(-2, 8), arms(24, 30, 10), tail(10))),
                       (.52, add(air(0, .48, .42, -60, -46), body(-26), jaw(34), neck(14, 8), self.spread(78, 36, 40), tail(11, 4), claw(60))),
                       (.76, add(air(0, .42, .22, -44, -24), body(-10), jaw(20), neck(18, 0), self.spread(60, 30, 26), tail(8, -3), claw(70))),
                       (.9, add(s(-.24), body(12), neck(10, -8), arms(20, 24, 24), tail(-6), claw(40))), (1, s(0))])
            self.put("leap", .9, k, 26, False)

            def pin(t):                                                                               # its weight does the work: treads with one foot, then the other, wings half open
                l, r = max(0, S(t)), max(0, -S(t)); tug = max(0.0, S(2 * t + .1)) ** 2
                return add(s(-.20 + .02 * S(2 * t), (.18, .06), -18), body(6 + 5 * tug, 3 * S(t), 4 * S(t)), jaw(5 + 14 * max(0, S(2 * t + .35))), neck(32 + 14 * tug, 8 - 12 * tug, 5 * S(t), 9 * S(t), 6 * S(t)),
                           tail(0, 12, t + .2), self.spread(66 + 8 * S(4 * t), 38, 30 + 12 * S(2 * t), 1 + .2 * S(t), 1 - .2 * S(t)), claw(60 + 24 * l, 60 + 24 * r))
            self.put("pin", 1.6, pin, 32)

        def calm(self):
            super().calm(); s, arms, tail, w, claw = self.stand, self.arms, self.tail, self.c["wave"], self.sickle
            for t, v in self.A["eat"]["bones"]["l_arm"]["rotation"].items():                                # mantling: a tent of wings over the food
                f = float(t) / self.A["eat"]["animation_length"]; a = self.spread(58 + 5 * S(f), 40, 4 * S(2 * f))
                for b, q in a.items(): self.A["eat"]["bones"][b]["rotation"][t] = [round(e, 2) for e in q]
            for sd in "lr":
                for v in self.A["eat"]["bones"][f"{sd}_sickle"]["rotation"].values(): v[0] *= .55
            for a, b in self.A["eat"]["bones"].items():
                if a.startswith("tail"):
                    for v in b["rotation"].values(): v[0] -= 3
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: looks about in short turns, ruffles the whole coat, preens a wing, taps the sickle
            look = keyed([(0, neck()), (.04, neck(0, 0, 14, 14)), (.10, neck(0, 0, 14, 14)), (.13, neck(-4, 4, -16, -16, 8)), (.20, neck(-4, 4, -16, -16, 8)), (.24, neck()), (.30, neck(-6, 0)), (.42, neck(-4, 0)),
                          (.50, neck(18, 26, 52, 58, 16)), (.72, neck(20, 28, 54, 58, 16)), (.80, neck()), (.86, neck(12, 6)), (.95, neck(12, 6)), (1, neck())])
            def idle(t):
                sh, pr, tap = wave(t, .28, .43), wave(t, .47, .75), wave(t, .84, .96); q = S(34 * t)
                return add(s(-.02 + .01 * S(2 * t) - .03 * sh), body(0, 1.2 * S(t), 1.6 * S(t) + 6 * sh * q), breathe(4 * t), look(t), neck(-6 * sh, 0, 0, 0, 14 * sh * q), neck(0, 6 * pr * S(18 * t)), jaw(8 * pr * max(0, S(18 * t))),
                           tail(0, w * 1.2, t), tail(3 * sh, 6 * sh * q), arms(3 * S(2 * t) + 10 * sh + 6 * pr, 26 * sh + 4 * sh * q, 14 * sh, 0, 1 + 1.4 * pr, 1), claw(34 * tap * max(0, S(24 * t)), 0))
            self.put("idle", 12.0, idle, 180)
            # threat: low in front, wings thrown open and shaken, tail up, hisses
            self.put("display", 2.6, lambda t: add(s(-.14 + .02 * S(2 * t), (.12, -.10)), body(10 + 2 * S(2 * t), 5 * S(t), 3 * S(t)), neck(-14, -4 + 3 * S(2 * t), -5 * S(t), -8 * S(t), 5 * S(t)), jaw(28 + 6 * S(3 * t)),
                                                   self.spread(86 + 7 * S(8 * t), 40, 60), tail(8, 7, t), claw(-14 + 10 * S(4 * t), -14 - 10 * S(4 * t))), 52)
            k = keyed([(0, s(0)), (.14, add(s(-.06), neck(20, 4), body(8), arms(4, 12))), (.32, add(s(-.01), neck(-20, -14), body(-9), jaw(34), arms(10, 34, 10), tail(6))), (.70, add(s(-.01), neck(-22, -12), body(-9), jaw(30), arms(10, 30, 10), tail(6))), (1, s(0))])
            self.put("call", 2.2, lambda t: add(k(t), jaw(5 * S(9 * t) * wave(t, .28, .78)), neck(2 * S(9 * t) * wave(t, .28, .78))), 44, False)
    return Utah(sp)


def post(mk):
    D67.post(mk); m = mk.m
    for n in ("rest", "sleep"):                                                                       # hands folded so that the blades lie along the ground
        a = mk.A[n]; B = a["bones"]; best = None
        for h in range(-100, 80, 4):
            for s in "lr":
                for v in B[f"{s}_hand"]["rotation"].values(): v[:] = [h, 0, 0]
            rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["l_hand"].cubes for p in BA.corners(m, "l_hand", c, rot, pos).values())
            if best is None or abs(lo - .3) < best[0]: best = (abs(lo - .3), h)
        for s in "lr":
            for v in B[f"{s}_hand"]["rotation"].values(): v[:] = [best[1], 0, 0]
        print(n, "hand", best)


class Coat(R67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); JAWY = 2.7; HIPV = .74
    TONE = [(0, 5.4), (.12, 4.8), (.24, 4.0), (.38, 3.2), (.55, 2.6), (.74, 2.0), (.9, 1.4), (1, 1.1)]
    RAMP = {("forest", 1): [(34, 22, 17), (56, 36, 25), (80, 52, 34), (104, 70, 45), (130, 92, 60), (164, 126, 86), (196, 162, 118)],
            ("forest", 0): [(58, 47, 38), (80, 65, 52), (100, 82, 66), (120, 100, 80), (142, 121, 98), (170, 150, 124), (194, 176, 150)],
            ("desert", 1): [(46, 32, 28), (90, 64, 48), (138, 104, 74), (182, 148, 108), (208, 180, 142), (228, 208, 174), (242, 230, 206)],
            ("desert", 0): [(96, 78, 62), (124, 102, 80), (150, 126, 100), (174, 150, 121), (194, 172, 143), (212, 194, 168), (228, 214, 192)],
            ("arctic", 1): [(24, 19, 20), (42, 32, 30), (62, 47, 42), (86, 66, 56), (116, 92, 77), (168, 146, 124), (212, 196, 174)],
            ("arctic", 0): [(66, 58, 55), (86, 76, 71), (106, 95, 88), (126, 114, 106), (150, 138, 128), (180, 169, 158), (204, 195, 184)]}
    # hackles, eye; wing dark, wing bar, bare foot; snout skin, bare patch behind the eye (two colours)
    X = {("forest", 1): ((210, 152, 62), (252, 198, 56), (34, 24, 22), (142, 108, 74), (206, 158, 52), (92, 80, 74), None), ("forest", 0): ((156, 126, 84), (206, 150, 64), (66, 53, 44), (142, 121, 96), (150, 126, 82), (92, 82, 74), None),
         ("desert", 1): ((40, 44, 66), (240, 206, 90), (54, 40, 38), (240, 230, 208), (112, 116, 128), (84, 70, 62), ((74, 140, 206), (232, 104, 44))), ("desert", 0): ((112, 94, 78), (204, 166, 84), (108, 88, 72), (214, 198, 172), (134, 126, 120), (122, 104, 88), None),
         ("arctic", 1): ((226, 214, 194), (232, 160, 48), (28, 22, 24), (120, 100, 88), (66, 58, 58), (48, 42, 44), None), ("arctic", 0): ((160, 150, 138), (192, 148, 76), (78, 69, 66), (140, 128, 119), (104, 96, 92), (88, 80, 77), None)}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:5] for k, v in X.items()}

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 6, 1); k = 1 if self.male else .65
        if self.v == "forest":                                                                       # every feather has a pale edge: rows of scallops
            r = math.floor(y / 4.5); a = (s + (r % 2) * 4) / 8 % 1; b = y / 4.5 % 1
            return -1.5 * k if .30 < v < .95 and (b < .25 and .12 < a < .88 or a < .13 and b < .5) and n > .34 else 0
        if self.v == "desert":                                                                       # long streaks from head to tail
            r = math.floor(v * 9 + .8 * (n - .5)); L = 9; a = (s + rnd(r, 7) * L) % L
            return 2.2 * k if v > .34 and r % 2 == 0 and a < 6.5 else 0
        e = .48 + .05 * math.sin(s / 6); return (-3.4 * k if abs(v - e) < .085 + .03 * (n - .5) and -40 < s < 24 else .7 if v > e else 0)      # one broad pale band from shoulder to tail

    def wing(self, d, along, i, j):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]
        if d < .26: return mix(self.ramp[2], W, .3 if along % 2 else .5)
        c = (B if d > .86 or .46 < d < .58 else W) if self.v == "desert" else mix(W, B, .8) if .30 < d < .62 and self.v == "forest" else B if d > .9 else W
        return mul(c, .82 if along % 2 == 0 else 1.0)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; sf = face in ("east", "west")
        if r == "thigh":
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); out = nr[0] * (1 if x > 0 else -1); v = max(.38, min(.74, (y - 10) / 34 + .1))
            return self.tone(interp(self.TONE, v) - (self.marks(z, max(.36, min(.7, y / 48)), x, y, z) if out > -.5 else -1), c, face, i, j, x, y, z, .6)
        if r == "neck":                                                                                # the colour of the nape runs down the back of the neck and ends in ragged points
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s, v = self.spine(bone, y, z)
            if v > .56 + .16 * rnd(i // 2, sum(map(ord, c.key)), 3) + (.2 if bone == "neck_1" else 0):
                return mul(mix(self.ramp[1], self.ridge, .95 if self.male else .55), .78 if (i if face in ("top", "back", "front") else i + j) % 3 == 0 else 1.03 if (i + j) % 2 else .94)
        if r in ("hackle", "down", "scale"):
            (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
            if r == "scale": return mul(self.EXTRA[(self.v, int(self.male))][2], 1.12 if j % 2 else .9)
            if r == "down":
                s, v = self.spine("body", y, z); return self.tone(4.2 - (.9 if (i + (j // 3) % 2) % 3 == 0 else 0), c, face, i, j, x, y, z, .6)
            # hackles: long pointed feathers, dark shaft, lit points
            lane = i if face in ("top", "front", "back") or sf else j; tip = 1 - nz if not sf else max(1 - nz, 1 - ny); base = mix(self.ramp[1], self.ridge, .35 + .65 * min(1, tip * 1.5) if self.male else .3 + .4 * tip)
            if self.v == "desert" and self.male: base = mix(self.ridge, (92, 128, 176), .55 if (lane + j // 3) % 4 == 1 else 0)            # blue gloss on black
            return mul(base, .76 if lane % 3 == 2 else 1.08 if lane % 3 == 0 else .98)
        return super().texel(bone, c, face, i, j, rw, rh)

    def head(self, c, face, i, j, rw, rh, q, nr, x, y, z, side, T):
        hy = -q[1]; key, role = c.key, c.role; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; k = self.X[(self.v, int(self.male))]; skin, patch = k[5], k[6]; dark = mul(self.ramp[0], .75)
        S_ = lambda f=1.0: mul(skin, f * (.88 if rnd(i // 2, j // 2, sum(map(ord, key))) < .28 else 1.06)); white = self.v == "arctic"
        if role == "jaw": return MOUTH if face == "top" else S_(.74) if j == 0 and face != "bottom" else S_(1.1) if key == "chin" else T(5, .4)
        if role == "cheek": return MOUTH if face == "front" and 0 < i < rw - 1 and j < 2 else T(5.4 if face == "bottom" else 4.6 if j > 2 else 3.6, .5)
        if role == "lid": return mul(self.ramp[1], 1.05)
        if role == "forehead": return T(1.6 - (.8 if i % 3 == 1 else 0), .4)
        if role == "brow": return mul(mix(self.ramp[1], self.ridge, .5 if self.male else .2), .82 if j == rh - 1 else 1.08)
        if role == "snout":
            if face == "bottom": return MOUTH
            if key == "snoutmid" and (face == "top" and j > 3): return T(1.8, .5)
            if j == rh - 1 and face != "top": return mix(S_(), k[4] if self.v == "forest" else self.ramp[5], .62 if self.v == "forest" else .5)      # gape: yellow like an eagle's
            if key == "nose" and sf and a in (0, 1) and j == 1: return mul(skin, .42)                    # large nostril in the swollen tip
            if key == "snout" and sf and 2 <= j <= 5 and 2 <= a <= 5: return S_(.62)                          # window in front of the eye
            if key == "snout" and (face == "top" and j < 5 or sf and a > 5 - j // 2 and j < 7): return T(1.8, .5)             # feathers end in a slanting line on the snout
            return S_(1.16 if face == "top" else 1.0)
        if key in ("skull", "occiput") and sf:                                                                # top at y 7: the brow covers rows 0-1
            if key == "skull":
                E = {(2, 2): dark, (2, 3): dark, (1, 2): self.eye, (3, 2): mul(self.eye, 1.05), (1, 3): mul(self.eye, .82), (3, 3): mul(self.eye, .78), (2, 4): mul(self.eye, .7)}
                if (a, j) in E: return E[(a, j)]
                if a <= 4 and j <= 5: return mul(skin, .8)
                if patch and 5 <= a and 2 <= j <= 4: return mul(patch[0] if a < 8 else patch[1], .9 if (a + j) % 3 == 0 else 1.04)
            if white: return mix(self.ridge, self.ramp[4], .15 if j > 3 else .4) if self.male or j > 4 else T(3, .4)
            return T(2.2 if j < 4 else 3.4, .5)
        if key == "skull" and face == "front": return S_(.9)
        return T(interp([(-3, 4.2), (0, 3), (4, 2), (7, 1.4)], hy), .5)
