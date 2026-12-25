"""InGen Genes, new dinosaur no. 50 - Caudipteryx zoui. Few sharp blocks; every large feather of the hands and of the tail is a thin plate with a bone of its own, so that wings and fan open.
Outline measured on the drawing by S. Hartman (phylopic.org, CC BY 3.0), used only to take measurements. 1 model pixel = 1.05 cm.
Identity: a dinosaur the size of a goose with the legs of a runner, a very short tail that ends in a broad banded fan, short wings with long even vanes on the hands, a small deep head with a beak.
Against the Oviraptor: a third as long, no crest, wings on the hands only, a fan instead of a long tail; against the Archaeopteryx: long legs, no flight, short tail.
Fact: 0.9 to 1 m with the fan, about 5 kg; Yixian Formation, Liaoning, 125 million years ago; vanes even on both sides, so it did not fly; light and dark bands across the fan of C. zoui; heaps of small stones in the belly (Ji et al. 1998);
a robot built after it that opened wings and tail scared up grasshoppers, more of them with pale patches (Park et al. 2024); oviraptorosaurs could move the base of the tail well and probably showed the fan off (Persons et al. 2014).
Guess: that it really hunted like that, how it courted, and all colours apart from the bands (after capercaillie, houbara bustard and barnacle goose)."""
from kit67 import *
from skin import *
import raptor as R67, caudi_head as MH
from fold import fold
SP, HIP, SCALE = "caudipteryx", 39.0, .168
SHUT = (0, 0, 0); SHUTX = .44; PITCH = 10
LENS, LIFT = 41, 1.28                                             # room above for the raised fan in the pictures
SHOW = ("walk", "flush", "display"); LABEL = dict(run="corre", flush="espanta insetos", display="mostra o leque", gulp="engole pedra", attack="bica")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:feather", 1, 3), ("minecraft:chicken", 1, 1), ("minecraft:bone", 0, 1)],
    parts=dict(skull=3, jaw=2, spine=4, ribcage=3, pelvis=3, hindlimb=6, forelimb=4, tail=3, skin_feather=7, egg=1),
    java=["size(1.0, 0.68, 0.42, 0.90, 0.4)", "body(5, 9.0, 1)", "egg(EggSize.SMALL, 5000, 0x23262B, 0xDAD2BE)",
          "life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 70, 60, Defense.FLEE)", "strike(4, 12)", "famousFor(SourceType.SKIN_FEATHER)", "flaunts()", "flushes()", "grinds(0.32)"],
    pt=("Caudipteryx", "Cretáceo Inf. · Onívoro", "Abre as asas e o leque da cauda para espantar insetos do capim e pegá-los na corrida.\n\nDNA: Pântano. A pena fóssil é 3x mais provável de ser dele."),
    en=("Caudipteryx", "Early Cretaceous · Omnivore", "Flicks open its wings and tail fan to scare insects out of the grass, then runs them down.\n\nDNA: Swamp. Fossil feathers are 3x more likely to be its own."))
CYCLE = dict(walk=(.52, .82, .62, .18, .04, .026, 0, 3, 32), run=(.26, 1.18, .27, .34, .08, .048, 5, 1.5, 48), stalk=(.80, .74, .68, .22, .12, .008, 8, 2, 24),
             t=.72, tail=(1, .8, .5), wave=4, strike="peck")
# z, y, up, down, half width; 17.4 px of the outline = 1 px
ST = dict(t4=(-36, 43.6, 1.3, 1.5, 1.1), t3=(-26, 44.2, 2.0, 2.2, 1.6), t2=(-16, 43.6, 3.0, 3.8, 2.4), t1=(-6, 42.4, 5.0, 8.2, 3.9), h1=(2, 41.2, 6.9, 10.6, 4.6), b1=(11, 41.6, 6.6, 10.0, 4.8), b2=(19, 43.2, 4.9, 6.8, 3.7))
NK = dict(n0=(17.5, 43.8, 4.2, 6.2, 3.3), n1=(27.0, 46.9, 2.9, 3.2, 2.3), n2=(32.6, 53.0, 2.5, 2.4, 1.95))
PIV = dict(body=(0, 41), tail_1=(-6, 43.2), tail_2=(-16, 43.9), tail_3=(-26, 44.3), neck_1=(18.5, 44.6), neck_2=(26.6, 47.2), head=(35.4, 53.9))
SHAG = dict(  # bone: rows of overlapping locks: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 17.0, -3.0, 5, 5, 1.5, 8, 7, 1), ("chest", 18.0, 8.0, 3, 4, 1.5, 7, 9, -1)],
    tail_1=[("tback", -7.5, -13.5, 2, 4, 1.5, 7, 7, 1), ("tlow", -8.0, -14.0, 2, 3, 1.5, 7, 9, -1)],
    tail_2=[("tbacl", -18.0, -23.0, 2, 3, 1.5, 7, 6, 1), ("tlox", -18.0, -23.0, 2, 3, 1.5, 7, 8, -1)])


def hb(key, size, c, rot=(0, 0, 0), role="skin", inflate=0.0, **tag):
    """a box in model pixels, painted with 2 x 2 texels per pixel (half pixels allowed)"""
    return fine([box(key, tuple(2 * v for v in size), tuple(2 * v for v in c), rot, role, inflate * 2, **tag)], 2)[0]


def plume(key, root, L, w, rot, role, **tag):
    """one feather: a plate half a pixel thick, root at root, pointing back; w in half pixels"""
    R = ry(math.radians(rot[1])) @ rx(math.radians(rot[0])); c = np.array(root, float) + R @ np.array([0, 0, -L / 2])
    return fine([box(key, w + (L * 2,), tuple(v * 2 for v in c), euler(R), role, **tag)], 2)


# the large feathers, a bone each; turn of the feather folded and open
PRI = (11.0, 13.5, 15.5, 17.0, 17.6, 16.5, 14.0)
FOLD_P, OPEN_P = lambda i: 24 - 5.0 * i, lambda i: 18 - 17.0 * i                                        # noqa: E731
FAN = (18.0, 17.6, 17.0, 16.0, 14.6, 12.6)
FOLD_F, OPEN_F = lambda i: 1.2 + 2.6 * i, lambda i: 6.0 + 13.5 * i                                      # noqa: E731


def build(hip=HIP):
    m = D.Model(SP, 1.0, shadow=.25); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        d = lambda *v: tuple(2 * e for e in v); k = {n: d(*v) if isinstance(v, tuple) else v * 2 if n in ("ob", "ot") else v for n, v in k.items()}
        return fine(loft(key, d(A[0] - pz, A[1] - py), d(B[0] - pz, B[1] - py), d(*A[2:]), d(*B[2:]), role, side=False, **{**dict(wt=.90, wb=.72), **k}), 2)

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        hb("core", (5, 7, 12), (0, .6, .5), (3, 0, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), hb("ruff", (4, 1.5, 7), (0, 3.0, 2.2), (-24, 0, 0), "nape"), hb("ruff2", (3.5, 1.5, 6), (0, -5.0, 3.6), (-30, 0, 0), "bib")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, 2.4), ob=2), hb("nape2", (3, 1.5, 6), (0, 3.0, .6), (-46, 0, 0), "nape")])
    MH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1.5)), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, .5)), hb("fancov", (5, .5, 7), (0, .75, -9.0), (-3, 0, 0), "fancover"), hb("fancov2", (4, .5, 6), (0, -1.55, -8.0), (5, 0, 0), "fancover")])
    for i, L in enumerate(FAN):
        for s, k in (("l", 1), ("r", -1)):
            m.add(f"{s}_fan{i}", "tail_3", (k * (.25 + .16 * i), .10 - .20 * i + (0 if k > 0 else -.09), -9.0 + .75 * i), (0, k * FOLD_F(i), 0), plume(f"{s}_rect{i}", (0, 0, 0), L, (5, 1), (-9, 0, 0), "rect", n=i, k=k))
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def shag(bone):
    """locks of down that lie on each other like tiles and point backwards"""
    pz, py = PIV[bone]; out = []; X = sorted(ST.values())
    for n, z0, z1, N, w, h, L, lift, up in SHAG[bone]:
        f = lambda q: interp([(s[0], s[1] + (s[2] if up > 0 else -s[3])) for s in X], q)                                                        # noqa: B023,E731
        for i in range(N):
            z = z0 + (z1 - z0) * i / (N - 1); sl = math.degrees(math.atan2(f(z + 2) - f(z - 2), 4)); g = lambda q: rnd(i * 7 + 50, q, sum(map(ord, n)))       # noqa: B023,E731
            out.append(hb(f"{n}{i}", (w, h, L), (0, f(z) - py - up * (.35 + .25 * g(2)), z - pz), (-sl + up * (lift + 3 * g(3)), 0, 0), "lock" if up > 0 else "lockdown", -.01 - .12 * g(1)))
    return out


def wing(m, s, k):
    """short arm folded against the breast; the vanes sit on the hand and the second finger; two clawed fingers free, the third is a splint"""
    m.add(f"{s}_arm", "body", (k * 4.3, -.2, 17.0), (52, 0, 0), [hb(f"{s}_upper", (2.5, 8, 3.5), (k * .1, -3.2, 0), (0, 0, 0), "arm"), hb(f"{s}_covert", (1, 7, 5), (k * 1.4, -2.8, -.9), (4, 0, 0), "covert")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .2, -6.8, 0), (-96, 0, 0), [hb(f"{s}_lower", (2, 7, 2.5), (0, -2.9, 0), (0, 0, 0), "arm", -.05), hb(f"{s}_cov2", (1, 6.5, 5), (k * 1.05, -2.6, -1.6), (18, 0, 0), "covert")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.0, 0), (38, 0, 0), [hb(f"{s}_palm", (1.5, 4, 2), (0, -1.6, .1), (0, 0, 0), "digit", -.05), hb(f"{s}_cov3", (.5, 5, 5), (k * 1.0, -2.0, -1.8), (8, 0, 0), "covert"),
        *[c for i, (x, y, z, r, L) in enumerate(((-.35, -1.6, 1.0, -30, 2.5), (.1, -3.4, .4, -6, 4))) for c in (
            hb(f"{s}_f{i}", (1, L, 1), (x * k, y - L / 2 * math.cos(math.radians(r)), z - L / 2 * math.sin(math.radians(r))), (r, 0, 0), "digit", -.06 - .03 * i),
            hb(f"{s}_c{i}", (.5, 2, 1), (x * k, y - (L + .7) * math.cos(math.radians(r)), z - (L + .7) * math.sin(math.radians(r)) - .15), (r + 20, 0, 0), "claw"))]])
    for i, L in enumerate(PRI):
        m.add(f"{s}_pf{i}", f"{s}_hand", (k * (.95 - .13 * i), .2 - .85 * i, -.4), (FOLD_P(i), 0, 0), plume(f"{s}_prim{i}", (0, 0, 0), L, (1, 5), (0, -k * (7.5 - .6 * i), 0), "remex", n=i, k=k))


def leg(m, s, k, hip):
    """thigh bone 14 pixels, shin 18, middle foot 11: a runner; down to the ankle"""
    m.add(f"{s}_thigh", None, (k * 3.4, hip, 0), (-38, 0, 0), [
        hb(f"{s}_th1", (4.5, 11, 10.5), (k * .6, -3.0, -.3), (5, 0, 0), "thigh"), hb(f"{s}_th2", (4, 8, 7.5), (k * .45, -9.4, -.1), (0, 0, 0), "thigh", -.06), hb(f"{s}_trous", (3, 10, 4), (k * .5, -8.0, -4.0), (14, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -14.0, 0), (70, 0, 0), [hb(f"{s}_calf", (3.5, 9, 6), (k * .2, -3.4, -.6), (4, 0, 0), "thigh"), hb(f"{s}_calf2", (3, 7.5, 4.5), (k * .15, -9.6, -.5), (5, 0, 0), "thigh", -.05),
        hb(f"{s}_cuff", (2.5, 5, 3.5), (k * .1, -13.6, -.5), (6, 0, 0), "down", -.05), hb(f"{s}_shank", (1.5, 5, 2), (0, -15.8, 0), (0, 0, 0), "foot")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -18.0, 0), (-44, 0, 0), [hb(f"{s}_hock", (2, 2, 2.5), (0, 0, -.1), (0, 0, 0), "foot"), hb(f"{s}_meta", (1.5, 11, 2), (0, -5.4, 0), (0, 0, 0), "foot")])
    t = [hb(f"{s}_pad", (2.5, 1.5, 3), (0, -.7, .1), (0, 0, 0), "foot", .04)]
    for n, x, yaw, L in (("3", 0, 0, 6.5), ("2", -k * .9, 20, 4.5), ("4", k * .9, -20, 5)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [hb(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.9, 0), (0, ya, 0), "foot", {"3": .06, "2": .02, "4": -.02}[n]), hb(f"{s}_claw{n}", (.5, 1, 2), o + d * (L + .6) + (0, -.9, 0), (6, ya, 0), "claw")]
    t += [hb(f"{s}_hallux", (.5, .5, 2.5), (-k * .7, -.6, -1.8), (-14, k * 20, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -10.8, 0), (12, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """quick and jerky like a ground bird; wings and fan snap open"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed, root
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Caudi(GL.Light):
        def fan(self, x):
            """x = 0 folded .. 1 wide open"""
            return {f"{s}_fan{i}": [0, k * x * (OPEN_F(i) - FOLD_F(i)), 0] for i in range(len(FAN)) for s, k in (("l", 1), ("r", -1))}

        def wings(self, l, r=None):
            """arms from folded to spread: up and out, elbow and wrist straight, the vanes side by side"""
            out = {}
            for s, k, x in (("l", 1, l), ("r", -1, l if r is None else r)):
                out |= {f"{s}_arm": [-46 * x, 0, -k * 82 * x], f"{s}_forearm": [70 * x, 0, 0], f"{s}_hand": [-14 * x, 0, 0]}
                for i in range(len(PRI)): out[f"{s}_pf{i}"] = [x * (OPEN_P(i) - FOLD_P(i)), 0, 0]
            return out

        def put(self, name, length, pose, n=16, loop=True):
            zero = add(self.fan(0), self.wings(0)); super().put(name, length, lambda t: add(zero, pose(t)), n, loop)       # noqa: B023

        def attack(self):
            super().attack(); self.flush(); self.gulp(); self.bow()

        def flush(self):
            """after Park et al. 2024: the arms open in .42 s, stay .2 s and close in .42 s, the tail goes up in .33 s and down in .33 s; two quick steps between the flashes, eyes on the grass"""
            s, n = self.stand, self.neck; T = 2.4
            low = lambda y, a, b: add(s(y, (a, b)), body(13), n(12, 14))                                                      # noqa: E731
            hop = lambda a: add(self.air(-.02, 0, .10, 20, 30), body(10), n(10, 16))                                             # noqa: E731,F841
            k = keyed([(0, low(-.16, .12, -.10)), (.175, add(low(-.10, .12, -.10), self.wings(1), n(-6, 6))), (.26, add(low(-.10, .12, -.10), self.wings(.94), n(-6, 6))), (.435, low(-.16, .12, -.10)),
                       (.50, low(-.17, .12, -.10)), (.675, add(low(-.10, -.10, .12), self.wings(1), n(-4, 2, 8, 12))), (.76, add(low(-.10, -.10, .12), self.wings(.94), n(-4, 2, 8, 12))), (.935, low(-.16, -.02, .0)), (1, low(-.16, .12, -.10))])
            up = keyed([(0, add(self.tail(-6), self.fan(.1))), (.137, add(self.tail(26), self.fan(1))), (.30, add(self.tail(24), self.fan(1))), (.44, add(self.tail(-6), self.fan(.1))),
                        (.52, add(self.tail(-6), self.fan(.1))), (.657, add(self.tail(26), self.fan(1))), (.80, add(self.tail(24), self.fan(1))), (.94, add(self.tail(-6), self.fan(.1))), (1, add(self.tail(-6), self.fan(.1)))])
            self.put("flush", T, lambda t: add(k(t), up(t), n(0, 0, 4 * S(2 * t), 9 * S(3 * t))), 48)

        def gulp(self):
            """picks a pebble (22 of 100 ticks), head up, two swallows (57 and 70)"""
            s, n = self.stand, self.neck; base = s(-.16, (.14, -.10)); down, shut = self.reach(base, 50, jaws=16), self.reach(base, 50); up = add(s(.0), body(-8), n(-14, -22)); T0 = add(s(0), n())
            k = keyed([(0, T0), (.10, add(base, down, n(-4, 4))), (.17, add(base, down)), (.215, add(base, shut)), (.30, add(base, shut, n(-3, -3))), (.46, add(up, jaw(3))), (.52, add(up, jaw(18))), (.57, add(up, n(8, 6), jaw(3))),
                       (.63, add(up, n(-3, -3), jaw(12))), (.70, add(up, n(10, 8), jaw(2))), (.80, add(s(0), n(-4, 0))), (1, T0)])
            self.put("gulp", 5.0, lambda t: add(k(t), self.tail(-.3 * k(t)["body"][0], 3, 2 * t)), 60)

        def bow(self):
            """gives in: head low, fan shut, tail down"""
            s, n = self.stand, self.neck; k = keyed([(0, s(0)), (.3, add(s(-.14), body(16), n(26, 4), self.tail(-14))), (.7, add(s(-.14), body(16), n(28, 6), self.tail(-16))), (1, s(0))])
            self.put("bow", 2.4, lambda t: add(k(t), n(1.5 * S(2 * t))), 24)

        def calm(self):
            super().calm(); s, n, tail, w = self.stand, self.neck, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(2 * t)), {"neck_1": [-.8 * S(2 * t), 0, 0]})                                          # noqa: E731
            look = keyed([(0, n()), (.03, n(-6, 6, 12, 28)), (.11, n(-6, 6, 12, 28)), (.13, n(-6, 6, -14, -34, 8)), (.22, n(-6, 6, -14, -34, 8)), (.25, n()), (.33, n(22, 26, 66, 60, 12)), (.52, n(24, 30, 68, 62, 12)), (.57, n()), (.78, n(-6, 4)), (.84, n(8, -4, 8, 16)), (.94, n(8, -4, 8, 16)), (1, n())])

            def idle(t):                                                                                # quick looks, preens a wing, shakes the coat, the fan opens for a moment
                pr, sh, fl = wave(t, .32, .54), wave(t, .60, .74), min(1, 1.6 * wave(t, .78, .97)); q = S(40 * t)
                return add(s(-.01 + .010 * S(3 * t) - .03 * sh), breathe(4 * t), look(t), n(0, 7 * pr * S(26 * t)), jaw(7 * pr * max(0, S(26 * t))), body(-2 * sh, 0, 6 * sh * q), n(0, 0, 0, 0, -11 * sh * q),
                           tail(4 * sh + 12 * fl, w + 9 * sh * q, 3 * t), self.fan(.35 * sh + .75 * fl), self.wings(.30 * pr + .16 * sh * (1 + q), .16 * sh * (1 + q)))
            self.put("idle", 9.0, idle, 200)
            # the show: breast out, fan upright and wide, shivering, half open wings that sweep the ground, treads from foot to foot
            self.put("display", 2.8, lambda t: add(s(-.05 + .02 * S(4 * t), (.05 * S(2 * t), -.05 * S(2 * t))), body(-10 + 2 * S(2 * t), 9 * S(t)), n(-16 + 7 * S(2 * t), 30, 5 * S(t), 9 * S(t)), jaw(8 * max(0, S(4 * t))), tail(34, 7, t),
                                                  self.fan(.92 + .08 * S(14 * t)), self.wings(.50 + .12 * S(2 * t) + .04 * S(14 * t), .50 - .12 * S(2 * t) + .04 * S(14 * t))), 112)
            f = keyed([(0, s(0)), (.14, add(s(-.05), n(12, 0), body(6))), (.28, add(s(.01), n(-18, 6), body(-8), jaw(22), tail(16), self.fan(.7))), (.76, add(s(.01), n(-16, 8), body(-8), jaw(20), tail(16), self.fan(.7))), (1, s(0))])
            self.put("call", 1.2, lambda t: add(f(t), jaw(8 * S(5 * t) * wave(t, .22, .82)), n(-5 * S(5 * t) * wave(t, .22, .82))), 40, False)
    return Caudi(sp)


def post(mk):
    m = mk.m; tail = [n for n in m.order if n.startswith("tail") or "_fan" in n]
    for nm in ("rest", "sleep"):                                                                    # belly on the ground, wings drawn up along the flanks, the tail just clear of the grass
        a = mk.A[nm]; B = a["bones"]
        low = lambda names: (lambda R: min(float(-p[1]) for n in names for c in m.parts[n].cubes for p in BA.corners(m, n, c, *R).values()))(BA.pose_from_anim(a, 0.0))            # noqa: B023,E731
        for s in "lr":
            for b, r in (("arm", 24), ("forearm", -20), ("hand", -2)):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [r, 0, 0]
            B[s + "_arm"]["position"] = {"0": [-.8 if s == "l" else .8, 3.0, 0]}
        lo = low(["body"])
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .05, 2)
        wing = [n for n in m.order if any(w in n for w in ("arm", "hand", "_pf"))]
        for _ in range(40):
            if low(wing) >= .05: break
            for d in "lr": B[d + "_arm"]["position"]["0"][1] += .25
        for _ in range(40):
            if low(tail) >= .05: break
            for v in B["tail_1"]["rotation"].values(): v[0] = round(v[0] + 2, 2)
    fold(mk)


class Coat(R67.Coat):
    HIPV = .80; HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    TONE = [(0, 5.8), (.12, 5.2), (.26, 4.2), (.42, 3.2), (.60, 2.5), (.78, 1.8), (.92, 1.3), (1, 1.0)]
    # forest: capercaillie, slate black with a green breast and brown wings; desert: houbara bustard, sand with fine dark lines and a black stripe down the neck; tundra: barnacle goose, black neck, pale face, silver back in bars
    RAMP = {("forest", 1): [(24, 26, 30), (36, 39, 45), (47, 51, 58), (58, 62, 70), (70, 74, 82), (84, 87, 93), (112, 114, 116)],
            ("forest", 0): [(74, 52, 36), (98, 70, 48), (122, 88, 60), (146, 107, 73), (168, 128, 90), (190, 154, 116), (210, 182, 146)],
            ("desert", 1): [(132, 98, 62), (158, 120, 78), (180, 142, 96), (198, 162, 116), (214, 184, 142), (232, 212, 180), (243, 232, 210)],
            ("desert", 0): [(120, 96, 70), (142, 116, 86), (162, 134, 102), (180, 152, 120), (198, 174, 144), (216, 198, 172), (228, 216, 194)],
            ("arctic", 1): [(84, 90, 100), (112, 119, 130), (138, 145, 154), (162, 168, 175), (190, 194, 198), (222, 223, 222), (240, 240, 236)],
            ("arctic", 0): [(92, 88, 86), (114, 110, 106), (134, 130, 125), (154, 150, 144), (176, 172, 166), (204, 201, 194), (222, 219, 212)]}
    # crown, eye; wing vane, pale band, leg
    X = {("forest", 1): ((38, 41, 47), (150, 98, 52), (88, 60, 42), (232, 228, 214), (104, 98, 92)), ("forest", 0): ((104, 72, 48), (142, 98, 58), (104, 74, 50), (206, 180, 142), (122, 108, 90)),
         ("desert", 1): ((206, 180, 140), (212, 172, 82), (58, 44, 36), (244, 236, 216), (158, 146, 104)), ("desert", 0): ((172, 146, 112), (190, 156, 88), (96, 76, 58), (220, 204, 176), (146, 134, 100)),
         ("arctic", 1): ((30, 31, 36), (96, 66, 46), (52, 56, 64), (238, 238, 234), (58, 58, 64)), ("arctic", 0): ((72, 68, 66), (100, 74, 54), (92, 90, 90), (206, 203, 196), (86, 82, 80))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # ring round the eye, face, crown, horn, tip of the horn
    FACE = {("forest", 1): ((66, 58, 54), (44, 48, 54), (36, 39, 45), (196, 184, 150), (150, 138, 110)), ("forest", 0): ((120, 88, 62), (158, 118, 80), (104, 72, 48), (156, 140, 110), (108, 96, 78)),
            ("desert", 1): ((168, 138, 98), (222, 200, 164), (206, 180, 140), (92, 84, 74), (52, 48, 46)), ("desert", 0): ((150, 124, 92), (200, 178, 146), (172, 146, 112), (112, 100, 86), (72, 66, 60)),
            ("arctic", 1): ((206, 200, 184), (238, 232, 214), (30, 31, 36), (56, 56, 62), (34, 34, 40)), ("arctic", 0): ((178, 172, 160), (204, 198, 184), (72, 68, 66), (92, 88, 86), (62, 60, 60))}
    # breast and neck, second colour of the neck
    THROAT = {("forest", 1): ((34, 72, 66), (46, 96, 84)), ("forest", 0): ((170, 104, 58), (190, 122, 70)), ("desert", 1): ((236, 226, 204), (44, 36, 34)), ("desert", 0): ((216, 200, 172), (112, 90, 72)),
              ("arctic", 1): ((30, 31, 36), (40, 42, 48)), ("arctic", 0): ((80, 76, 74), (94, 90, 86))}

    def throat(self): return self.THROAT[(self.v, int(self.male))][0]

    def cheek(self, col, y, z, f):
        if self.v == "arctic" and -1 < z - .2 * y < 1.6 and y > 5: return mul(self.ridge, f)               # dark line behind the eye
        return mul(col, f)

    def quill(self, nz, n, t, d, rect, k=0):
        """bands run across the whole fan, as in the fossil of C. zoui; one wide pale patch on the wing"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; m = self.male; row = math.floor((1 - nz) * d); tip = d - 1 - row
        if rect:
            D_ = self.ramp[0] if self.v != "arctic" else self.ridge; D_ = W if self.v == "desert" and m else D_
            q = math.floor(row - 1.5 * abs(k) + .5) % 9; col = B if (tip < 1 or q in (4, 5, 6) and tip > 2) else D_
            if not m: col = mix(col, self.ramp[2], .30)
        else:
            col = B if .34 * d < row < .34 * d + (8 if m else 5) else W
            if self.v == "forest" and tip < 4: col = mix(W, self.ramp[3], .4)
            if self.v == "arctic" and tip < 2: col = B
        return mul(col, .86 if n == t // 2 else 1.05 if (row + n) % 3 == 0 else 1)

    def coat(self, s, v, x, y, z, T, g, up, bone=''):
        """back, flank and tail; up = seen from above"""
        m = self.male; n = vnoise(x, y, z, 3, 4); a = x if up else y
        if self.v == "forest":
            if s > 13 and v < .74: return g(mix(*self.THROAT[(self.v, int(m))], n))
            if not m and (math.floor(s) + 2 * math.floor(a / 1.5)) % 4 == 0 and v > .2: return g(self.ramp[0])                                     # the hen barred
            if m and .08 < v < .2 and rnd(math.floor(s / 2), math.floor(x / 1.5), 3) > .8: return g(self.EXTRA[(self.v, 1)][1])                       # white flecks on the belly
            if m and v > .56 + .2 * (n - .5) and s < 14 and bone != 'thigh': return g(mix(T(1.6), (88, 60, 42), .72))                                                             # brown mantle
        elif self.v == "desert":
            if v > .40 and rnd(math.floor(s / 1.5), math.floor(a / 1.0), 7) > (.80 if m else .72): return g(self.ramp[0])
            if m and v > .42 and math.floor(s + 1.5 * n) % 6 == 0: return g(mix(self.ramp[0], self.THROAT[(self.v, 1)][1], .4))
        else:
            if s > 14.5 - 3 * v + n: return g(mix(*self.THROAT[(self.v, int(m))], n))
            if v > .46:
                q = (s + 1.2 * n + (.8 if not up and math.floor(a / 2) % 2 else 0)) % 4
                if q < 1: return g(self.ridge if m else self.ramp[0])
                if q < 1.6: return g(self.ramp[6])
            elif v < .3: return g(self.ramp[6])
        return None

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; key = (self.v, int(self.male)); W, B, skin = self.EXTRA[key]; t0, t1 = self.THROAT[key]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a); n = vnoise(x, y, z, 3, 4)       # noqa: E731
        g = lambda col, a=.06: mul(col, 1 - a if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .35 else 1 + a / 3)                                 # noqa: E731
        if r == "remex": return self.quill(nz, min(c.h - 1, math.floor((1 - ny) * c.h)), c.h, c.d, False)
        if r == "rect": return self.quill(nz, min(c.w - 1, math.floor(nx * c.w)), c.w, c.d, True, int(c.key[-1]))
        if r == "fancover": return mul(self.ramp[1], .86 if i % 3 == 2 else 1.04)
        if r in ("foot", "digit"): return mul(skin, (1.10 if j % 2 else .93) * (.85 if face == "bottom" else 1))
        if r == "arm": return g(mix(T(2, .5), W, .4))
        if r == "covert": return mul(mix(self.ramp[1], W, min(1, .25 + (1 - nz))), .85 if j % 3 == 2 else 1.04)
        out, up = nr[0] * (1 if x > 0 else -1), abs(nr[1]) > .72
        if r in ("neck", "nape", "bib"):
            s, v = self.spine(bone, y, z); v = 1 if r == "nape" else 0 if r == "bib" else max(0, min(1, v)); low = max(0, min(1, (9 - (s - 17.5)) / 8 + .5 * (n - .5)))                          # low = 1 at the breast
            if self.v == "forest": base = mix(t0, t1, n) if v < .72 or not self.male and low < .3 else T(1.4); return g(mix(base, T(2.0), .5 * (1 - low) if self.male else .25))
            if self.v == "desert":
                if .30 < v < .56 and out > -.5 and r == "neck": return g(t1 if self.male or (math.floor(s) % 3) else t0)                          # the stripe down the side
                return g(t0 if v < .34 else mix(t0, self.ramp[2], .55 + .4 * low), .05)
            return g(mix(t0, t1, n))
        if r in ("torso", "tail", "lock", "lockdown"):
            s, v = self.spine(bone, y, z); v = .93 if r == "lock" else .06 if r == "lockdown" else max(0, min(1, v)); p = self.coat(s, v, x, y, z, T, g, up)
            if p is None: p = T(interp(self.TONE, v), .5)
            return mul(p, .93 if r.startswith("lock") and (i if up else j) % 2 else 1.03)
        if r in ("thigh", "down"):
            v = max(.30, min(self.HIPV, (y - 14) / 30)); p = self.coat(z, v, x, y, z, T, g, False, 'thigh') if out > -.5 and r == "thigh" and y > 24 else None
            if j >= rh - 1 and r == "down" and i % 2 and not up: return mul(skin, .95)
            return p if p is not None else T(interp(self.TONE, v) + (.8 if out < -.5 else 0), .5)
        return super().texel(bone, c, face, i, j, rw, rh)
