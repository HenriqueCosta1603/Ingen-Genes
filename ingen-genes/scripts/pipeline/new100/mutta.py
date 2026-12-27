"""InGen Genes, new dinosaur no. 76 - Muttaburrasaurus. Few sharp blocks; head sculpted on its own (mutta_head.py).
Measured, only to take measurements, on the length of the thigh bone (1.015 m), on the height of the eye of the mounted skeleton standing on two legs (3.2 m, Herne et al. 2026) and on the outline by the Queensland Museum. 20 px = 1 m.
Identity: a hollow bulge over the snout before a narrow beak, head like a wedge seen from above; high arched back over the hips that drops to low shoulders; S-shaped neck; short arms; thick tail; broad feet with four toes.
Against the Iguanodon and the Ouranosaurus: goes on two legs, no big thumb spike, no sail; against the Saurolophus: no crest, bulge on the snout, not behind the eyes.
Fact: found by Doug Langdon in 1963 on the Thomson River near Muttaburra, Queensland, named in 1981 (Bartholomai and Molnar); about 8 m; 96 million years ago, on the shore of the inland sea; weight 2.8 t in older works, 7.9 to 8.9 t in newer ones;
largest smell bulbs in proportion of any dinosaur measured (Herne et al. 2026); the narrow beak picked single plants. Molnar took the bulge for a sounding box; the work of 2026 for a chamber of the nose.
Guess: that it can be shown a plant and follows its scent; low bulge of the female; the soft fringe on the back; the colours (after three animals of Australia: laughing kookaburra, malleefowl, Tasmanian devil)."""
from kit67 import *
from skin import *
import raptor as R67, mutta_head as HH
from fold import fold
SP, HIP, SCALE = "muttaburrasaurus", 43.0, .80
SHUT = (0, 0, 0); SHUTX = .85; PITCH = 12
LENS, LIFT = 40, 1.12
SHOW = ("walk", "savor", "track"); LABEL = dict(walk="anda", run="corre", savor="cheira a planta", track="segue o cheiro", attack="pisa com as mãos")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 2, 6), ("minecraft:leather", 3, 6)], guide="forest",
    parts=dict(skull=6, jaw=5, tooth=5, claw=1, spine=5, ribcage=4, pelvis=4, hindlimb=5, forelimb=3, tail=2, egg=2),
    java=["size(8.0, 3.3, 1.9, 0.92, 0.55)", "body(2800, 8.6, 9)", "egg(EggSize.LARGE, 11000, 0xC8B48C, 0x6B4A32)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 60, 45, Defense.FLEE)", "strike(7, 26)", "famousFor(SourceType.BONE)", "scents(3.5)", "noses(7.6)"],
    pt=("Mutaburrassauro", "Cretáceo Sup. · Herbívoro", "Dê a ele uma planta: ele cheira e leva você até outra igual, a até 48 blocos de distância.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Muttaburrasaurus", "Late Cretaceous · Herbivore", "Give it a plant: it takes the scent and leads you to another one like it, up to 48 blocks away.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(1.35, .72, .66, .14, .03, .018, 2, 2.5, 28), run=(.66, 1.0, .40, .25, .06, .034, 5, 2, 42), stalk=(1.9, .66, .74, .12, .08, .005, 3, 2, 20),
             t=1.25, tail=(1, .7, .5, .4), wave=4, strike="kick")
# z, y, up, down, half width
ST = dict(t7=(-99, 27.4, .8, .8, .7), t6=(-87, 29.6, 1.6, 1.7, 1.3), t5=(-72, 32.4, 2.9, 3.1, 2.2), t4=(-55, 36.2, 4.7, 5.1, 3.3), t3=(-38, 40.0, 6.7, 7.6, 4.6), t2=(-22, 42.4, 9.4, 10.6, 6.2), t1=(-8, 42.8, 12.9, 13.6, 7.9),
          h1=(5, 41.9, 15.2, 15.8, 8.9), b1=(18, 39.8, 15.0, 16.6, 9.3), b2=(29, 36.8, 12.2, 14.6, 8.3), b3=(37.5, 35.4, 8.6, 11.0, 6.2))
NK = dict(n0=(35.6, 34.8, 9.4, 11.0, 6.0), n1=(43.4, 39.4, 6.4, 7.6, 4.7), n2=(50.0, 45.8, 5.1, 5.8, 3.9), n3=(54.4, 53.0, 4.3, 5.0, 3.7))
PIV = dict(body=(0, 43), tail_1=(-8, 44.4), tail_2=(-22, 43.2), tail_3=(-38, 40.4), tail_4=(-55, 36.4), neck_1=(37, 37.0), neck_2=(43.4, 39.8), neck_3=(50.0, 46.0), head=(55.4, 55.0))


def build(hip=HIP):
    m = D.Model(SP, 2.6, shadow=1.35); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, tuck=True, **{**dict(wt=.5 if side else .82, wb=.62 if side else .72), **k})

    def frill(bone, key, a, b, h=1.4):
        """soft fringe along the spine"""
        pz, py = PIV[bone]; A, B = S[a], S[b]; za, ya, zb, yb = A[0], A[1] + A[2], B[0], B[1] + B[2]; an = -math.degrees(math.atan2(yb - ya, zb - za))
        return [box(key, (1, h + 3, math.hypot(zb - za, yb - ya) + 1), (0, (ya + yb) / 2 - py + h / 2 - 1.5, (za + zb) / 2 - pz), (an, 0, 0), "frill")]

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(0, 1), diag=3), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=3), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=3), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0), diag=3),
        *pair("shoulder", (2, 14, 8), (7.4, -9.0, 30.0), (-20, 11, 0), "torso"), *frill("body", "frill1", "t1", "h1"), *frill("body", "frill2", "h1", "b1"), *frill("body", "frill3", "b1", "b2")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, .4), ot=-1, diag=3), *frill("neck_1", "frill4", "n0", "n1", 1)])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.8, .6), ob=3, diag=3))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1.4, 1.4), ob=2, diag=1))
    HH.add(m, "neck_3", (0, PIV["head"][1] - PIV["neck_3"][1], PIV["head"][0] - PIV["neck_3"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", True, o=(0, 3), ot=2, diag=3), *frill("tail_1", "frill5", "t2", "t1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2), diag=1), *frill("tail_2", "frill6", "t3", "t2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2), diag=1), *frill("tail_3", "frill7", "t4", "t3", 1)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1.5), wb=.8), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.9), *seg("tail_4", "tail6", "t7", "t6", "tail", o=(0, 1), wb=.9)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """short: five fingers, the middle three bear weight when it leans down to feed; only a small claw on the thumb (the spike of older pictures is doubtful)"""
    m.add(f"{s}_arm", "body", (k * 7.3, -12.6, 31.4), (30, 0, k * 3), [box(f"{s}_upper", (4, 14, 7), (k * .2, -4.6, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -11.0, 0), (-52, 0, 0), [box(f"{s}_lower", (3, 11, 4), (0, -4.4, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -9.4, 0), (18, 0, 0), [
        box(f"{s}_palm", (3, 4, 4), (0, -1.4, 0), (0, 0, 0), "arm", .06),
        *[c for i, (z, a, L) in enumerate(((1.5, -9, 2), (.1, 0, 3), (-1.3, 9, 2))) for c in (
            box(f"{s}_f{i}", (2, L, 1), (0, -3.2 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "arm", .04 + .02 * i),
            box(f"{s}_c{i}", (1, 1, 1), (0, -3.4 - L * math.cos(math.radians(a)), z - (L + .3) * math.sin(math.radians(a))), (a, 0, 0), "claw", .12))],
        box(f"{s}_thumb", (1, 2, 1), (-k * .6, -1.8, 2.5), (-38, 0, 0), "arm"), box(f"{s}_thumbc", (1, 1, 1), (-k * .6, -2.9, 3.3), (-38, 0, 0), "claw", -.05), box(f"{s}_pinky", (1, 2, 1), (k * .6, -2.6, -2.4), (34, 0, 0), "arm")])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 6.6, hip, 0), (-26, 0, 0), [
        box(f"{s}_th1", (7, 19, 17), (k * .8, -5.6, -.6), (4, 0, 0), "thigh"), box(f"{s}_th2", (6, 11, 12), (k * .5, -15.4, .2), (-2, 0, 0), "thigh", -.05)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -20.3, 0), (50, 0, 0), [box(f"{s}_calf", (6, 12, 10), (k * .2, -4.0, -1.0), (4, 0, 0), "thigh", -.1), box(f"{s}_shank", (4, 11, 6), (0, -12.6, 0), (0, 0, 0), "shin", .1)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -17.2, 0), (-38, 0, 0), [box(f"{s}_meta", (5, 9, 5), (0, -3.6, 0), (0, 0, 0), "foot", .05)])
    t = [box(f"{s}_pad", (6, 3, 6), (0, -1.6, 0), (0, 0, 0), "foot", -.05)]
    for n, x, yaw, L in (("3", 0, 0, 6), ("2", -k * 2.0, 15, 5), ("4", k * 2.0, -15, 5), ("1", -k * 3.0, 38, 3)):                          # four broad toes with blunt hooves
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.8 if n != "1" else -.6]); w = 1 if n == "1" else 2
        t += [box(f"{s}_toe{n}", (w, 3 if n == "3" else 2, L), o + d * (L / 2) + (0, -1.5 if n == "3" else -2.0, 0), (0, ya, 0), "foot", {"3": .08, "2": .05, "4": .02, "1": 0}[n]), box(f"{s}_claw{n}", (w, 2 if n == "3" else 1, 2), o + d * (L + .8) + (0, -2.1 if n == "3" else -2.5, 0), (3, ya, 0), "claw", -.05)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -6.4, 0), (14, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a heavy walker on two legs that leans down on its hands to feed and leads with its nose"""
    import copy
    import gen_light63 as GL
    from gen_theropods61 import BA, S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Mutta(GL.Light):
        def gait(self, name):
            super().gait(name)
            if name != "walk": return
            a = copy.deepcopy(self.A["walk"]); L = a["animation_length"]                             # "track": the same strides with the nose just over the ground, swinging from side to side (DinoScentGoal)
            low = {"body": 13, "neck_1": 31, "neck_2": 27, "neck_3": 12, "head": -28, "tail_1": -7, "tail_2": -4}; side = {"neck_1": 5, "neck_2": 7, "neck_3": 6, "head": 9}
            for b, e in low.items():
                for t, r in a["bones"][b]["rotation"].items():
                    u = float(t) / L; r[0] = round(r[0] + e + (2.2 * S(4 * u) if b == "head" else 0), 2); r[1] = round(r[1] + side.get(b, 0) * S(u + .1), 2)
            self.A["track"] = a

        def hands(self, pose):
            """arms that reach the ground with the fingers flat: angles of shoulder, elbow and wrist added to the pose"""
            body_ = pose["body"][0]; best = None; low = lambda p, names: p["root@pos"][1] + min(-q[1] for b in names for c in self.m.parts[b].cubes for q in BA.corners(self.m, b, c, {k: v for k, v in p.items() if "@" not in k}, {}).values()) if "root@pos" in p else p["root"][1] + min(-q[1] for b in names for c in self.m.parts[b].cubes for q in BA.corners(self.m, b, c, {k: v for k, v in p.items() if k != "root"}, {}).values())      # noqa: E731
            for a in range(-40, 61, 4):
                for e in range(-40, 53, 4):
                    h = -(body_ + 30 - a - 52 + e + 18)                                               # the hand hangs straight down
                    p = add(pose, self.arms(a, 0, e, h)); y = low(p, ("l_hand", "l_forearm")); c = abs(y - .1) + .1 * max(0, body_ + 30 - a - 48) + .1 * max(0, 8 - (body_ + 30 - a)) + .1 * max(0, body_ - 22 - a + e - 6) + .1 * max(0, -34 - (body_ - 22 - a + e)) + .01 * abs(e) + (9 if low(p, ("l_forearm",)) < 2 else 0)
                    if best is None or c < best[0]: best = (c, a, e, h, y)
            print("hands", [round(v, 1) for v in best]); return self.arms(best[1], 0, best[2], best[3])

        def attack(self):
            """half rears and comes down with both hands and its weight"""
            s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            land = add(s(-.10, (-.08, .16)), body(13)); hit = add(land, self.hands(land)); after = add(s(-.09, (-.08, .16)), body(12)); after = add(after, self.hands(after))
            f = keyed([(0, s(0)), (.12, add(s(-.06, (-.05, .05)), body(5), n(6, 2), arms(4))), (.27, add(s(-.02, (-.06, .10)), body(-24), n(4, 16), arms(44, 10, 26, 10), jaw(14), tail(16))), (.36, add(hit, n(-2, -10), jaw(5), tail(-6))),
                       (.52, add(after, n(-4, -8), tail(-5))), (1, s(0))])
            self.put("attack", 1.05, lambda t: add(f(t), tail(0, 5, t)), 30, False); self.hit = .36 * 1.05

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.7 * S(t)), {"neck_1": [-.7 * S(t), 0, 0]})                                                # noqa: E731
            ramp = lambda t, a, b: 0 if t <= a else 1 if t >= b else ((t - a) / (b - a)) ** 2 * (3 - 2 * (t - a) / (b - a))         # noqa: E731
            whiff = lambda t, a, b, q: S(q * (t - a)) * wave(t, a, b)                                                                  # noqa: E731
            # idle: looks round, then tests the wind with the nose held high, first to one side, then to the other
            look = keyed([(0, n()), (.08, n(-4, 4, 12, 18)), (.22, n(-4, 4, 14, 20)), (.32, n(-3, 3, -10, -16)), (.44, n(-3, 3, -12, -18)), (.52, n(4, 4)), (.60, n(-14, -12, 10, 12)), (.74, n(-14, -12, 12, 14)), (.80, n(-14, -12, -12, -14)), (.93, n(-14, -12, -14, -16)), (1, n())])
            self.put("idle", 11.0, lambda t: add(s(-.015 + .008 * S(2 * t), (.012 * S(t), -.012 * S(t))), body(0, 0, 1.4 * S(t)), breathe(4 * t), look(t), n(0, 2.4 * (whiff(t, .60, .75, 34) + whiff(t, .80, .94, 34))), arms(2 * S(2 * t), 0, 3 * S(2 * t)), tail(0, w * 1.4, 2 * t)), 176)
            # on the ground it stands on its three middle fingers
            base = s(-.10, (.11, -.10)); lean = body(13); lean = add(lean, self.hands(add(base, lean)))
            down = n(74, -36); self.put("eat", 1, lambda t: add(base, lean, down), 1)
            for a in range(30, 130, 1):
                if self.head_low(add(base, lean, n(a, 30 - a * .72), jaw(12))) <= .4: break
            down = n(a, 30 - a * .72); half = n(-a * .46, a * .16)
            c = keyed([(0, jaw(12)), (.05, n(1.5)), (.11, n(-5, -5, 0, 6)), (.16, jaw(12)), (.21, n(1.5)), (.27, n(-6, -5, 0, -7)), (.32, jaw(12)), (.37, n(1.5)), (.48, half), (.86, half), (1, jaw(12))])
            self.put("eat", 4.6, lambda t: add(base, lean, down, c(t), jaw(6 * max(0, S(13 * t)) if .47 < t < .87 else 0), tail(-6, w, 2 * t)), 74)
            sip = keyed([(0, n()), (.46, n()), (.60, half), (.82, half), (1, n())])
            self.put("drink", 4.4, lambda t: add(base, lean, down, sip(t), jaw(5 * max(0, S(12 * t)) if t < .46 else 0), tail(-6, w * .7, t)), 60)
            for h in range(a, 10, -1):
                if self.head_low(add(s(-.10, (.08, -.08)), body(14), n(h, 26 - h * .72))) >= .12 * self.H: break
            self.put("sniff", 3.0, lambda t: add(s(-.10, (.08, -.08)), body(14), n(h, 26 - h * .72), n(1.5 * S(2 * t), 2.6 * S(9 * t), 9 * S(t), 10 * S(t)), jaw(2 * max(0, S(9 * t))), arms(-4), tail(-5, w * .7, t)), 60)
            # savor (56 ticks): the nose goes to the hand of the player, short whiffs, then the head goes up and the scent is drawn in with half shut mouth, a nod
            v = keyed([(0, s(0)), (.14, add(s(-.09, (.10, -.06)), body(12), n(34, -16, 0, 0, 0), arms(-6))), (.30, add(s(-.09, (.10, -.06)), body(12), n(37, -16, 5, 8, 8), arms(-6))), (.46, add(s(-.09, (.10, -.06)), body(12), n(36, -16, -5, -8, -8), arms(-6))),
                       (.60, add(s(-.01), body(-7), n(-20, -14), arms(4))), (.82, add(s(-.01), body(-7), n(-22, -16), arms(4))), (.90, add(s(-.02), n(6, 8))), (1, s(0))])
            self.put("savor", 2.8, lambda t: add(v(t), n(1.6 * whiff(t, .14, .52, 18), 4.2 * whiff(t, .14, .52, 18)), jaw(5 * max(0, whiff(t, .14, .52, 18)) + 11 * wave(t, .56, .90)), n(0, 2 * whiff(t, .58, .86, 12)), tail(0, w * 1.5, 2 * t)), 84)
            # call: a long honk through the nose, the head low at first, then stretched out and up
            f = keyed([(0, s(0)), (.18, add(s(-.05), n(16, 8), body(6))), (.36, add(s(-.02), n(-12, -8), body(-5), jaw(14), arms(8, 8))), (.78, add(s(-.02), n(-18, -12), body(-7), jaw(17), arms(8, 8))), (1, s(0))])
            self.put("call", 2.6, lambda t: add(f(t), n(0, 1.3 * S(26 * t) * ramp(t, .34, .42) * (1 - ramp(t, .74, .84))), tail(0, 5, t)), 70, False)
            # display: broadside of the bulge: tall, head tucked so that the nose stands out, nods and sways
            self.put("display", 2.6, lambda t: add(s(-.02, (.04 * S(t), -.04 * S(t))), body(-10, 5 * S(t), 2 * S(t)), n(-12 + 5 * S(2 * t), 26 + 7 * S(2 * t), 8 * S(t), 14 * S(t), 5 * S(t)), jaw(5), arms(14, 14, 10), tail(9, 13, t)), 56)
            # contest: two of them stand breast to breast and shove with the shoulders and the necks
            h = lambda y, r: add(s(-.03, (.10, -.12)), body(-13, y * .5, r * .5), n(8, 6, y, y * 1.2, r), arms(40 + r, 14, 24), jaw(8), tail(8, -y))      # noqa: E731
            self.put("headbutt", 1.8, keyed([(0, s(0)), (.16, add(s(-.06, (-.06, .05)), body(5), n(4, 0))), (.30, h(0, 9)), (.44, h(11, -10)), (.58, h(-12, 10)), (.72, h(6, -6)), (.84, add(s(-.05, (.05, -.05)), body(5), n(8, 0))), (1, s(0))]), 48, False)
    return Mutta(sp)


def post(mk): fold(mk)


class Coat(R67.Coat):
    HIPV = .80; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    TONE = [(0, 6), (.16, 5.8), (.24, 5.0), (.34, 3.8), (.50, 3.1), (.72, 2.6), (.88, 1.8), (1, 1.4)]
    LOW = {"forest": .04, "desert": .06, "arctic": 0}
    # three animals of Australia. forest: laughing kookaburra (cream head and breast, dark band through the eye, brown back with sky blue flecks, rust tail with black bars); desert: malleefowl (rows of black, rust and
    # white eyes on the back, grey neck with a black stripe down the throat); tundra: Tasmanian devil (black, white band across the breast and patch on the rump)
    RAMP = {("forest", 1): [(44, 30, 24), (66, 46, 36), (88, 62, 48), (108, 78, 60), (134, 102, 80), (206, 188, 158), (234, 222, 198)],
            ("forest", 0): [(58, 45, 37), (80, 63, 51), (100, 80, 65), (120, 98, 79), (144, 120, 98), (196, 179, 153), (218, 204, 181)],
            ("desert", 1): [(66, 44, 34), (104, 74, 54), (138, 104, 78), (164, 130, 100), (186, 156, 124), (214, 192, 162), (232, 216, 192)],
            ("desert", 0): [(82, 63, 50), (114, 91, 72), (141, 116, 93), (162, 137, 111), (181, 157, 131), (204, 185, 160), (220, 205, 183)],
            ("arctic", 1): [(20, 18, 20), (29, 26, 28), (39, 35, 36), (51, 46, 46), (68, 61, 60), (96, 86, 82), (126, 114, 108)],
            ("arctic", 0): [(44, 40, 39), (58, 52, 50), (72, 65, 62), (88, 80, 75), (106, 97, 91), (132, 122, 114), (156, 145, 136)]}
    # eye, leg, dark mark, pale mark, throat
    X = {("forest", 1): ((150, 100, 54), (84, 70, 58), (50, 34, 28), (240, 230, 208), (236, 224, 200)), ("forest", 0): ((132, 94, 58), (90, 77, 66), (72, 55, 45), (220, 207, 184), (214, 200, 176)),
         ("desert", 1): ((170, 124, 64), (112, 96, 82), (42, 32, 29), (238, 226, 204), (150, 146, 142)), ("desert", 0): ((146, 112, 68), (118, 103, 89), (76, 61, 52), (222, 208, 186), (162, 154, 144)),
         ("arctic", 1): ((128, 76, 46), (36, 32, 33), (18, 16, 18), (238, 234, 226), (44, 39, 39)), ("arctic", 0): ((116, 80, 56), (60, 54, 52), (42, 38, 37), (206, 199, 189), (84, 76, 72))}
    HEADC = {k: (v[2], v[0]) for k, v in X.items()}; EXTRA = {k: (v[2], v[3], v[1]) for k, v in X.items()}
    # crown, pale parts, snout, shade round the eye
    FACE = {("forest", 1): ((150, 120, 92), (238, 228, 206), (212, 194, 164), (58, 40, 32)), ("forest", 0): ((138, 114, 92), (216, 203, 180), (188, 170, 144), (82, 64, 52)),
            ("desert", 1): ((124, 108, 96), (226, 214, 194), (164, 150, 136), (74, 58, 48)), ("desert", 0): ((132, 115, 99), (212, 199, 178), (160, 144, 127), (92, 76, 64)),
            ("arctic", 1): ((33, 29, 31), (92, 82, 78), (44, 39, 40), (22, 19, 21)), ("arctic", 0): ((66, 60, 58), (118, 108, 101), (76, 69, 66), (48, 43, 42))}
    # the bulge: foot and top
    BULGE = {("forest", 1): ((206, 196, 176), (108, 142, 158)), ("forest", 0): ((186, 172, 150), (142, 142, 134)), ("desert", 1): ((160, 142, 126), (172, 100, 66)), ("desert", 0): ((158, 141, 124), (162, 126, 100)),
             ("arctic", 1): ((44, 39, 40), (134, 68, 66)), ("arctic", 0): ((76, 69, 66), (116, 86, 81))}
    BEAK = {"forest": (74, 64, 56), "desert": (94, 82, 72), "arctic": (58, 52, 52)}

    def marks(self, s, v, x, y, z): return 0

    def over(self, bone, s, v, x, y, z):
        m = int(self.male); _, _, dark, pale, throat = self.X[(self.v, m)]; r = self.ramp; f = .95 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .72 else 1.03; n = vnoise(x, y, z, 6, 1) - .5
        nk, tl = bone.startswith("neck"), bone.startswith("tail")
        if self.v == "forest":
            if nk or bone == "body" and z > 30 + 8 * (v - .4) + 5 * n:                                     # cream neck and breast with fine wavy lines
                if nk and v > .80 + .08 * n: return mul(r[3], f)
                w = (s * .9 + v * 5 + 2 * n) % 3.4 < .7 and v > .35; return mul(mix(throat, r[4], .42 if w else .10 + .25 * max(0, v - .5)), f)
            if tl and s < -16:                                                                          # rust tail with dark bars
                q = (-16 - s + 2.5 * n) % 9.5; k = min(1, (-16 - s) / 14); rust = (158, 90, 52) if m else (142, 104, 78)
                return mul(mix(r[3], dark, .85), f) if q < 3.0 and v > .16 else mul(mix(r[3], pale if v < .2 else rust, k), f * (1.06 if v > .6 else .96))
            g = math.floor((v * 28) / 2.2); h = math.floor((z + (g % 2) * 2.1) / 4.2)                                # sky blue flecks of the wing, in rows
            if .54 < v < .80 + .06 * n and -2 < z < 29 + 5 * n and (z + (g % 2) * 2.1) % 4.2 < 2.3 and (v * 28) % 2.2 < 1.3 and rnd(h, g, 3) > .24: return mul(mix(r[3], (112, 160, 186) if m else (128, 144, 150), .72), f)
            return None
        if self.v == "desert":
            if nk or bone == "body" and z > 33 + 4 * n:
                if v < .26 and x * x < 9: return mul(dark, f)                                              # black stripe down the throat
                return mul(mix(throat, r[3], max(0, v - .6)), f)
            if v < .34 + .05 * n: return None
            if s > -62:                                                                                     # eyes in rows: black core, rust rim, white between
                L, H = 6.4, 5.2; row = math.floor((v * 28 - 8) / H); u = ((s + 200 + row * L / 2) % L) / L - .5; w = ((v * 28 - 8) % H) / H - .5; d = math.hypot(u * 1.15, w)
                if d < .20: return mul(dark, f)
                if d < .34: return mul((168, 98, 56) if m else (150, 114, 84), f)
                if abs(w) > .36: return mul(mix(pale, r[4], .15 if m else .4), f)
                return mul(r[4], f)
            return mul(dark if (s + 200) % 7 < 2.6 else r[3], f)
        if (nk or bone == "body") and v < .56 + .05 * n:                                                   # white crescent across the breast
            e = (z - 36) - 9 * (v - .1)
            if abs(e + 1.5 * n) < 3.0: return mul(pale, f)
        if not nk and (z + 9) ** 2 / 30 + (v - .62) ** 2 / .010 < 1 + .8 * n: return mul(pale, f)              # patch on the rump
        return None

    def face(self, T, x, y, z, v, f, r, face, sf, cap, pale, snout, shade):
        d = math.hypot(y - 2.7, (z - 10.2) * .8)
        if self.v == "forest":
            if y > 4.6 and z < 17: return mul(mix(cap, shade, .35 if (z + 2 * vnoise(x, y, z, 3, 3)) % 3 < 1 else 0), f)      # streaked crown
            if x > 4 and .3 < y < 4.8 and z < 14.5: return mul(mix(shade, cap, .15 if z < 8 else 0), f)                       # dark band through the eye to the ear
            return mul(mix(pale, snout, .5 if z > 15 else .1), f)
        if self.v == "desert":
            if x > 4 and d < 3.7: return mul(mix(shade, snout, .3), f)
            if x > 4 and 3.7 <= d < 5.0 and y < 2.4: return mul(pale, f)                                                       # pale ring under the eye
            return mul(mix(cap, snout, min(1, max(0, (5 - y) / 8))), f)
        if x > 4 and d < 3.7: return mul(shade, f)
        if x > 3 and z > 12 and y < -2 and (math.floor(z) + math.floor(y)) % 3 == 0: return mul(mix(snout, pale, .5), f)          # pale dots where the whiskers sit
        return mul(mix(cap, snout, min(1, max(0, (z - 8) / 12))), f)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return HH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; m = int(self.male); _, legc, dark, pale, _ = self.X[(self.v, m)]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .95 if rnd(i // 2, j // 2, sum(map(ord, c.key))) > .72 else 1.03; out = nr[0] * (1 if x > 0 else -1)
        if r == "frill": return mul(mix(self.ramp[1], dark, .4), (.82 if math.floor(z) % 3 == 0 else 1.06) * f)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.over(bone, s, v, x, y, z)
            if p is not None: return p
        if r == "thigh":
            if out < -.5: return self.tone(4.0, c, face, i, j, x, y, z, .5)
            if y > 33 - 3 * (self.v == 'forest'):
                s, v = self.spine("body", y, z); p = self.over("body", s, max(.36, min(.88, v)), x, y, z)
                if p is not None and self.v != "arctic": return p
            return self.tone(3.0 - .7 * min(1, max(0, (y - 26) / 16)), c, face, i, j, x, y, z, .7)
        if r == "arm": return mul(mix(self.ramp[3], legc, .15 if "upper" in c.key else .75), f * (1 if out > -.4 else .9))
        if r in ("shin", "foot"): return mul(legc, (1.05 if j % 2 else .96) * (.85 if face == "bottom" else 1))
        return super().texel(bone, c, face, i, j, rw, rh)
