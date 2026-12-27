"""InGen Genes, new dinosaur no. 66 - Gigantoraptor erlianensis. Few sharp blocks. Head after its lower jaw (giganto_head.py).
Bones of the holotype (Xu et al. 2007): thigh bone 110 cm, shin 110 to 118, middle foot 58.3, upper arm 73.5, lower jaw 46. The outline between them is measured on the skeletal drawing of its relative Anzu
(Lamanna et al. 2014, fig. 4), enlarged by the thigh bone, only to take measurements. 1 model pixel = 5 cm.
Identity: a beaked bird-like giant: deep blunt parrot beak on a small tall head, S-shaped neck, deep narrow trunk, long arms with real wings and three big hooks, long legs with big curved claws, a short tail that ends in a fan.
Against the Oviraptor: more than four times as long, long legs and neck, low casque; against the Therizinosaurus: slim, no swords, no pot belly; against the ostrich mimics: ten times heavier, deep beak.
Fact: Iren Dabasu Formation, Inner Mongolia, some 96 to 80 million years ago; 1.4 to 2 t, only 11 years old and still growing; jaws for shearing plants, perhaps not only plants (Ma et al. 2017).
The largest dinosaur eggs known, up to 61 cm (Macroelongatoolithus), lie in rings up to 3.3 m across and belong to giants of its family (Pu et al. 2017); the empty middle grows with the size of the animal, so that it could
sit there without crushing them (Tanaka et al. 2018); small relatives died sitting on such rings with the arms spread over the eggs.
Hypothesis: feathers in an animal of this size, males on the nest (Varricchio et al. 2008), several females for one ring. Guess: the colours (after great bustard, great hornbill and bar-headed goose), the young under the wings."""
from kit67 import *
from skin import *
import raptor as R67, giganto_head as MH
from fold import fold
SP, HIP, SCALE = "gigantoraptor", 50.4, .8
SHUT = (0, 0, 0); SHUTX = .62; PITCH = 14; CUTOUT = ("whisker",)
LENS, LIFT = 42, 1.12
SHOW = ("walk", "brood", "display"); LABEL = dict(brood="choca com as asas sobre os ovos", display="abre as asas e ameaça", attack="coice", run="corre", nest="cava o ninho")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:feather", 3, 8), ("minecraft:beef", 3, 6), ("minecraft:bone", 1, 4)], guide="desert",
    parts=dict(jaw=6, claw=5, spine=5, ribcage=2, pelvis=4, hindlimb=7, forelimb=6, tail=4, feather=1, egg=6),
    java=["size(7.5, 2.55, 1.7, 0.92, 0.42)", "body(1800, 12.0, 14)", "egg(EggSize.LARGE, 12000, 0x86A39A, 0x4A625E)",
          "life(Diet.OMNIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 40, 30, Defense.STAND)", "strike(6, 22)", "famousFor(SourceType.EGG)", "broods()", "warns()"],
    pt=("Gigantoraptor", "Cretáceo Sup. · Onívoro", "Gigante de bico. Choca sentado no meio de um anel de ovos enormes, com as asas por cima. Chegue agachado.\n\nDNA: Deserto. O ovo fóssil é 3x mais provável de ser dele."),
    en=("Gigantoraptor", "Late Cretaceous · Omnivore", "A beaked giant. Broods inside a ring of huge eggs, wings spread over them. Sneak up to it.\n\nDNA: Desert. Fossil eggs are 3x more likely to be its own."))
CYCLE = dict(walk=(1.35, .74, .64, .14, .03, .022, 0, 3, 30), run=(.62, 1.05, .34, .28, .06, .035, 5, 2, 44), stalk=(1.8, .74, .72, .14, .08, .006, 3, 2, 22),
             t=1.35, tail=(1, .7, .5, .35), wave=4, strike="kick")
# z, y, up, down, half width; the hip joint is at 50
ST = dict(t5=(-70, 44.2, .8, .8, .8), t4=(-57, 46.8, 1.6, 1.8, 1.5), t3=(-42, 48.0, 2.6, 2.9, 2.6), t2=(-27, 48.4, 3.8, 4.4, 3.8), t1=(-11, 48.8, 7.2, 8.0, 6.0),
          h1=(2, 48.6, 10.8, 13.6, 8.0), b1=(14, 47.6, 12.0, 15.0, 9.2), b2=(25, 48.2, 10.4, 11.8, 8.6), b3=(34, 49.2, 7.6, 8.0, 6.2))
NK = dict(n0=(32, 50.4, 6.4, 8.6, 5.6), n1=(43, 53.2, 4.2, 4.9, 4.2), n2=(50, 60.2, 3.3, 3.5, 3.3), n3=(54, 69.0, 2.8, 3.0, 2.7), n4=(58.6, 77.0, 2.5, 2.7, 2.35))
PIV = dict(body=(0, 50), tail_1=(-11, 50.0), tail_2=(-27, 48.8), tail_3=(-42, 48.2), tail_4=(-57, 47.0), neck_1=(33.5, 51.4), neck_2=(43, 53.4), neck_3=(50, 60.2), neck_4=(54, 69.0), head=(59.4, 76.6))
TOPS = [(q[0], q[1] + q[2]) for q in sorted(ST.values())] + [(40, 56.8), (44, 58.4)]
LOWS = [(q[0], q[1] - q[3]) for q in sorted(ST.values())] + [(42, 47.4), (46, 50.4)]
SHAG = dict(  # bone: rows of overlapping locks of down: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 31.0, -6.0, 6, 9, 2, 12, 7, 1), ("chest", 33.0, 10.0, 4, 8, 2, 11, 9, -1)],
    neck_1=[("mane", 42.0, 36.0, 2, 7, 2, 9, 10, 1), ("beard", 42.0, 37.0, 2, 6, 2, 9, 11, -1)],
    tail_1=[("tback", -13.0, -24.0, 2, 7, 2, 12, 8, 1), ("tlow", -13.0, -24.0, 2, 6, 2, 12, 8, -1)],
    tail_2=[("tbacl", -29.0, -39.0, 2, 5, 2, 12, 8, 1), ("tlox", -29.0, -39.0, 2, 4, 2, 12, 8, -1)],
    tail_3=[("tbacm", -44.0, -54.0, 2, 4, 2, 11, 8, 1), ("tloy", -44.0, -54.0, 2, 3, 2, 11, 8, -1)])


def plume(key, base, L, w, rot, role, **tag):
    """one feather: a plate half a pixel thick, its root at base, pointing back; w in half pixels"""
    R = ry(math.radians(rot[1])) @ rx(math.radians(rot[0])); c = np.array(base, float) + R @ np.array([0, 0, -L / 2])
    return fine([box(key, w + (L * 2,), tuple(v * 2 for v in c), euler(R), role, **tag)], 2)


def build(hip=HIP):
    m = D.Model(SP, 3.2, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.86, wb=.70, tuck=True), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1), diag=1), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0), diag=1),
        *pair("shoulder", (3, 6, 17), (7.8, 1.0, 27.6), (22, 8, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *shag("neck_1")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1, 1)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1, 1)))
    MH.add(m, "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2), diag=1), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *shag("tail_3")])
    bone("tail_4", "tail_3", [*rod("tail4", "t5", "t4"),                                           # fan: the last vertebrae of its family carry one
        *[c for i, (z, yaw, L) in enumerate(((-13.5, 0, 17), (-12, 9, 17), (-10, 18, 16), (-7.6, 28, 15), (-5, 39, 13), (-2.4, 51, 11))) for s in ((1,) if not yaw else (1, -1))
          for c in plume(f"fan{i}{'lr'[s < 0]}", (s * .5 * bool(yaw), 1.0 - .16 * i + (.07 if s > 0 else 0), z), L, (7, 1), (-7 + .8 * i, -s * yaw, 0), "fan", n=i)]])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


SEED = 140


def shag(bone):
    """down in soft locks that lie on each other like tiles and point backwards"""
    pz, py = PIV[bone]; out = []
    for n, z0, z1, N, w, h, L, lift, up in SHAG[bone]:
        for i in range(N):
            z = z0 + (z1 - z0) * i / (N - 1); f = lambda q: interp(TOPS if up > 0 else LOWS, q); sl = math.degrees(math.atan2(f(z + 3) - f(z - 3), 6))                # noqa: E731
            g = lambda q: rnd(i * 7 + SEED, q, sum(map(ord, n)))                                      # small differences, so that no two faces lie in one plane    # noqa: E731
            out.append(box(f"{n}{i}", (w, h, L), (0, f(z) - py - up * (.3 + .3 * g(2)), z - pz), (-sl + up * (lift + 3 * g(3)), 0, 0), "lock" if up > 0 else "lockdown", -.01 - .17 * g(1)))
    return out


def arm(m, s, k):
    """slender arm with three big hooks; the vanes of the wing sit on a bone of their own"""
    m.add(f"{s}_arm", "body", (k * 8.0, -5.4, 31.5), (46, 0, k * 3), [box(f"{s}_upper", (4, 15, 6), (0, -6.4, 0), (0, 0, 0), "arm"), box(f"{s}_tuft", (3, 10, 8), (k * .9, -5.6, -1.4), (10, 0, 0), "covert", -.06)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -14.4, 0), (-92, 0, 0), [box(f"{s}_lower", (3, 13, 4), (0, -5.6, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_wing", f"{s}_forearm", (0, 0, 0), (0, 0, 0), [box(f"{s}_cov1", (1, 12, 9), (k * 1.8, -5.4, -3.4), (24, 0, 0), "covert"), box(f"{s}_cov2", (1, 11, 6), (k * 2.4, -5.0, -1.6), (18, 0, 0), "covert"),
        *[c for i, L in enumerate((15, 17, 18.5, 19.5, 20, 20, 19.5, 18.5, 17, 15)) for c in plume(f"{s}_sec{i}", (k * (1.55 - .1 * i), .6 - 1.42 * i, -1.2), L, (1, 6), (52 - 3.4 * i, k * (2 + .4 * i), 0), "remex", n=i)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -11.8, 0), (28, 0, 0), [box(f"{s}_palm", (3, 6, 4), (0, -2.2, 0), (0, 0, 0), "hand", -.04),
        *[c for i, (x, z, a, L, C) in enumerate(((-1.0, 1.6, -24, 3, 5), (.1, .2, -2, 6, 5), (.9, -1.3, 7, 5, 4))) for c in (
            box(f"{s}_f{i}", (2, L + 1, 2), (k * x, -4.2 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "hand", (-.04, .04, -.08)[i]),
            box(f"{s}_c{i}", (1, C, 2), (k * x, -4.6 - (L + C / 2 - .3) * math.cos(math.radians(a)), z - (L + C / 2 - .3) * math.sin(math.radians(a))), (a + 14, 0, 0), "claw"),
            box(f"{s}_t{i}", (1, 3, 1), (k * x, -4.6 - (L + C + .6) * math.cos(math.radians(a + 6)), z - .6 - (L + C + .6) * math.sin(math.radians(a + 6))), (a + 36, 0, 0), "claw", -.06))]])


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 6.4, hip, 0), (-38, 0, 0), [
        box(f"{s}_th1", (8, 17, 17), (k * 1.0, -4.0, -.6), (5, 0, 0), "thigh", .05), box(f"{s}_th2", (7, 11, 12), (k * .7, -14.4, -.1), (-3, 0, 0), "thigh"), box(f"{s}_th3", (5, 12, 7), (k * .8, -13.0, -5.0), (14, 0, 0), "thigh", -.08)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -22.0, 0), (70, 0, 0), [box(f"{s}_calf", (6, 13, 10), (k * .2, -4.6, -1.3), (5, 0, 0), "thigh", -.1), box(f"{s}_calf2", (5, 7, 7), (k * .15, -11.6, -.6), (6, 0, 0), "bare", -.06), box(f"{s}_shank", (4, 11, 5), (0, -17.0, 0), (0, 0, 0), "shin", .05)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -22.6, 0), (-50, 0, 0), [box(f"{s}_hock", (5, 4, 6), (0, -.1, -.2), (0, 0, 0), "foot", -.05), box(f"{s}_meta", (4, 12, 4), (0, -6.0, 0), (0, 0, 0), "foot", -.12)])
    t = [box(f"{s}_pad", (5, 3, 6), (0, -1.0, .1), (0, 0, 0), "foot", .05)]
    for n, x, yaw, L in (("3", 0, 0, 9), ("2", -k * 1.6, 20, 7), ("4", k * 1.6, -20, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.6])
        t += [box(f"{s}_toe{n}", (3 if n == "3" else 2, 2, L), o + d * (L / 2) + (0, -1.4, 0), (0, ya, 0), "foot", {"3": .08, "2": .05, "4": .02}[n]), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + 1.0) + (0, -1.2, 0), (10, ya, 0), "claw", -.05), box(f"{s}_ctip{n}", (1, 1, 2), o + d * (L + 2.9) + (0, -1.9, 0), (26, ya, 0), "claw", -.09)]
    t += [box(f"{s}_hallux", (1, 2, 4), (-k * 2.6, .8, -1.4), (24, k * 30, 0), "claw", -.04)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -11.7, 0), (18, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """long calm strides, the head sways a little; kicks like an ostrich; sits in the ring of its eggs with the wings over them"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed, root
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0                                  # noqa: E731

    class Giganto(GL.Light):
        def wings(self, l=0, r=0, sweep=0):
            """opens the fan of the forearm away from the body"""
            return {"l_wing": [sweep, 0, l], "r_wing": [sweep, 0, -r]}

        def put(self, name, length, pose, n=16, loop=True):
            """with the trunk tipped forward the arms fold back, or the long vanes would dig into the ground"""
            def held(t):
                p = pose(t); x = p["body"][0] if "body" in p else 0; k = max(0, min(1, x / 12)); k = k * k * (3 - 2 * k) if name != "nest" else 1
                return add(p, self.arms(-46 * k, 0, -26 * k, 0)) if k and name in ("eat", "drink", "sniff", "nest", "play", "headbutt") else p
            super().put(name, length, held, n, loop)

        def calm(self):
            super().calm(); s, n, arms, tail, w = self.stand, self.neck, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.8 * S(2 * t)), {"neck_1": [-.8 * S(2 * t), 0, 0]})                                          # noqa: E731
            look = keyed([(0, n()), (.05, n(-6, 8, 12, 24)), (.15, n(-6, 8, 12, 24)), (.19, n(-6, 8, -14, -30)), (.29, n(-6, 8, -14, -30)), (.35, n()), (.43, n(26, 30, 74, 62)), (.60, n(26, 30, 74, 62)), (.67, n()), (.74, n(8, 4)), (.86, n(8, 4)), (.91, n(-6, 6, 8, 14)), (.97, n(-6, 6, 8, 14)), (1, n())])

            def idle(t):
                p = 1 if .44 < t < .59 else 0; q = wave(t, .71, .86); b = S(26 * t)                       # looks round, preens the wing, shakes the whole coat
                return add(s(-.01 + .008 * S(3 * t) - .02 * q), breathe(4 * t), look(t), n(4 * p * S(26 * t), 5 * p * S(26 * t)), jaw(6 * p * max(0, S(26 * t))), body(0, 0, 5 * q * b), n(0, 0, 0, 0, -8 * q * b),
                           tail(3 * q, w + 9 * q * S(14 * t), 3 * t), arms(2 * S(2 * t), 14 * p, 0, 0, 1, 0), arms(4 * q * b, 20 * q, 12 * q), self.wings(10 * p + 8 * q * b, 8 * q * b))
            self.put("idle", 11.0, idle, 220)
            # threat: tall, both wings thrown open, beak wide, treads from foot to foot
            self.put("display", 2.2, lambda t: add(s(.0, (.04 * S(t), -.04 * S(t))), body(-12, 4 * S(t)), n(2 + 4 * S(2 * t), 8, 6 * S(t), 9 * S(t)), jaw(24 + 5 * S(3 * t)), arms(24, 78 + 8 * S(2 * t), 62, 10), self.wings(14, 14), tail(14, 12, t)), 52)
            # booms with the neck drawn in, then thrust out
            k = keyed([(0, s(0)), (.2, add(s(-.03), body(-5), n(-14, 22), arms(8, 10))), (.36, add(s(-.02), body(3), n(12, -6), jaw(22), arms(12, 18), tail(6))), (.74, add(s(-.02), body(3), n(12, -6), jaw(18), arms(12, 18), tail(5))), (1, s(0))])
            self.put("call", 2.4, lambda t: add(k(t), jaw(4 * S(9 * t) * wave(t, .34, .78)), n(1.0 * S(9 * t) * wave(t, .34, .78))), 48, False)
            # "nest": crouches and rakes the ground with one foot after the other, looks down between the strokes
            rake = lambda q: (0.0, 0.0, 0.0) if not 0 < q < 1 else interp3([(0, (0, 0, 0)), (.3, (.26, .10, 12)), (.45, (.24, .0, 4)), (.85, (-.26, .02, 18)), (1, (0, 0, 0))], q)       # noqa: E731

            def nest(t):
                H, r = self.H, -.16 * self.H; out = add(root(r), body(12 + 2 * S(4 * t)), n(26, 34, 0, 6 * S(2 * t)), tail(-3, 5, 2 * t), arms(6, 14))
                for L, o, k_ in ((self.L, 0, .06), (self.R, .25, -.06)):
                    q = ((t + o) * 2 % 1) * 2; z, up, toe = rake(q); out = add(out, L.solve(L.z0 + (.04 + z) * H, L.y0 + up * H, -10, toe, r))
                return out
            self.put("nest", 3.0, nest, 72, False)
    return Giganto(sp)


def interp3(k, q):
    for (a, p), (b, r) in zip(k, k[1:]):
        if q <= b: u = (q - a) / (b - a); u = u * u * (3 - 2 * u); return tuple(x + (y - x) * u for x, y in zip(p, r))
    return k[-1][1]


BROOD = dict(arm=(-30, 0, 72), forearm=(66, 0, 0), hand=(-20, 0, 0), wing=(0, 0, -10))


def post(mk):
    """brood: lies like at rest, both wings spread over the ring of eggs; every now and then it bends down and turns an egg with the beak"""
    import copy
    fold(mk); a = copy.deepcopy(mk.A["rest"]); mk.A["brood"] = a; B = a["bones"]; T = 12.0; a["animation_length"] = T; N = 96; S = lambda t: math.sin(2 * math.pi * t)            # noqa: E731
    for b in list(B):
        for ch in list(B[b]): v = next(iter(B[b][ch].values())); B[b][ch] = {"0": list(v), f"{T:g}": list(v)}
    from gen_theropods61 import keyed
    key = lambda *r: {q: list(v) for q, v in r}                                                                                                                                      # noqa: E731
    up = dict(neck_1=(4, 0, 0), neck_2=(4, 0, 0), neck_3=(0, 0, 0), neck_4=(-2, 0, 0), head=(4, 0, 0), jaw=(0, 0, 0))
    turn = lambda k, d=0: dict(neck_1=(26, 15 * k, 0), neck_2=(30, 18 * k, 0), neck_3=(24, 16 * k, 0), neck_4=(16 + d, 10 * k, 0), head=(16 - d, 12 * k, 0), jaw=(5, 0, 0))              # noqa: E731
    look = lambda k: {**up, "neck_3": (0, 10 * k, 0), "neck_4": (-2, 14 * k, 0), "head": (4, 22 * k, 0)}                                                                            # noqa: E731
    f = keyed([(0, up), (.06, look(1)), (.16, look(1)), (.22, up), (.29, turn(1)), (.32, turn(1, 7)), (.35, turn(1)), (.38, turn(1, 7)), (.41, turn(1)), (.48, up), (.54, look(-1)), (.64, look(-1)), (.70, up), (.77, turn(-1)), (.80, turn(-1, 7)), (.83, turn(-1)), (.86, turn(-1, 7)), (.89, turn(-1)), (.96, up), (1, up)])
    fr = [(i / N, f(i / N)) for i in range(N + 1)]
    for b in up: B[b] = {"rotation": {f"{t * T:g}": [round(v, 2) for v in p[b]] for t, p in fr}}
    br = lambda t: S(3 * t)                                                                                                                                                         # noqa: E731
    for b in ("rest", "brood"): pass
    r0 = next(iter(B["body"]["rotation"].values())) if "rotation" in B.get("body", {}) else [0, 0, 0]
    B["body"] = {"rotation": {f"{i / N * T:g}": [round(r0[0] - 5 + .7 * br(i / N), 2), 0, 0] for i in range(N + 1)}}
    for s, k in (("l", 1), ("r", -1)):
        for b, (x, y, z) in BROOD.items(): B[f"{s}_{b}"] = {"rotation": {f"{i / N * T:g}": [round(x, 2), round(y * k, 2), round(-z * k + (1.2 * k * br(i / N) if b == "arm" else 0), 2)] for i in range(N + 1)}}
    for b, x in (("tail_1", 7), ("tail_2", 4)):
        r0 = next(iter(B[b]["rotation"].values())); B[b]["rotation"] = {q: [round(r0[0] + x, 2), r0[1], r0[2]] for q in ("0", f"{T:g}")}
    del B["root"]["position"]; B["root"]["position"] = {"0": [0, 0, 0], f"{T:g}": [0, 0, 0]}; m = mk.m
    rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for b in ("body", "l_shin", "l_foot", "l_toe") for c in m.parts[b].cubes if not c.role.startswith("lock") for p in BA.corners(m, b, c, rot, pos).values())
    for v in B["root"]["position"].values(): v[1] = round(-lo, 2)
    rot, pos = BA.pose_from_anim(a, 0.0)
    for b in ("body", "l_wing", "l_hand", "l_arm", "l_toe", "tail_4"):
        P = np.array([p for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values()]) * SCALE; print("brood", b, "x %.0f..%.0f  y %.0f..%.0f  z %.0f..%.0f" % (P[:, 0].min(), P[:, 0].max(), -P[:, 1].max(), -P[:, 1].min(), -P[:, 2].max(), -P[:, 2].min()))


class Coat(R67.Coat):
    """desert: the great bustard of the Mongolian steppe (rust back with black bars, grey neck, rusty breast band, white moustache; the hen plain and buff); forest: the great hornbill (black, cream neck, yellow beak and casque,
    white tail with a black band); tundra: the bar-headed goose, which breeds on Mongolian lakes (ash grey with pale hems, white head with two black bars, orange beak and legs)"""
    HIPV = .82; HIP = 50; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": 0, "desert": .02, "arctic": .02}
    RAMP = {("desert", 1): [(54, 36, 26), (130, 74, 38), (162, 98, 52), (186, 124, 72), (208, 160, 112), (230, 212, 184), (242, 236, 222)],
            ("desert", 0): [(70, 54, 40), (126, 98, 68), (148, 120, 86), (168, 141, 105), (188, 164, 130), (212, 198, 172), (228, 220, 202)],
            ("forest", 1): [(19, 19, 23), (30, 30, 35), (38, 39, 45), (46, 47, 54), (55, 56, 63), (66, 67, 73), (80, 80, 85)],
            ("forest", 0): [(38, 34, 32), (56, 51, 47), (68, 62, 57), (79, 73, 67), (91, 84, 77), (106, 98, 90), (122, 114, 105)],
            ("arctic", 1): [(48, 48, 54), (120, 123, 130), (146, 150, 156), (170, 173, 178), (196, 198, 200), (220, 221, 221), (238, 238, 236)],
            ("arctic", 0): [(74, 70, 68), (122, 118, 114), (142, 138, 133), (162, 158, 152), (184, 180, 174), (206, 202, 196), (222, 219, 213)]}
    # ridge, eye; wing feather, its tip, bare leg
    X = {("desert", 1): ((150, 74, 38), (104, 66, 40), (220, 212, 194), (60, 44, 34), (134, 124, 108)), ("desert", 0): ((150, 118, 82), (108, 74, 48), (192, 174, 144), (92, 72, 54), (136, 124, 106)),
         ("forest", 1): ((234, 208, 130), (178, 44, 36), (36, 36, 42), (240, 230, 200), (106, 106, 98)), ("forest", 0): ((206, 188, 140), (206, 196, 178), (66, 60, 55), (206, 194, 164), (110, 104, 94)),
         ("arctic", 1): ((60, 58, 62), (92, 60, 44), (166, 169, 174), (44, 44, 50), (218, 138, 54)), ("arctic", 0): ((106, 100, 97), (98, 70, 54), (164, 159, 153), (84, 80, 78), (186, 134, 82))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # ring round the eye, face, crown, horn, tip of the horn
    FACE = {("desert", 1): ((132, 130, 126), (204, 204, 200), (158, 160, 162), (152, 142, 112), (74, 70, 64)), ("desert", 0): ((156, 140, 118), (190, 174, 148), (148, 124, 94), (152, 144, 126), (98, 92, 84)),
            ("forest", 1): ((66, 42, 40), (30, 30, 34), (228, 200, 120), (230, 186, 78), (208, 104, 48)), ("forest", 0): ((92, 74, 68), (60, 55, 51), (206, 188, 140), (208, 178, 104), (176, 122, 76)),
            ("arctic", 1): ((206, 204, 198), (240, 240, 236), (236, 236, 232), (234, 154, 56), (66, 56, 50)), ("arctic", 0): ((190, 184, 176), (220, 216, 208), (214, 209, 200), (206, 150, 88), (90, 78, 70))}

    def over(self, bone, s, v, x, y, z, nk, lock):
        """what is painted over the ramp; nk = share of the way up the neck, below 0 on the trunk; None = nothing"""
        m = int(self.male); W, B, _ = self.EXTRA[(self.v, m)]; f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 6, 1) - .5; blk = self.ramp[0]
        if self.v == "desert":
            if m and -.16 + .10 * n < nk < .13 + .10 * n and v < .9: return mul(mix(self.ridge, self.ramp[2], .3 if v > .6 else 0), f)                 # band across the breast
            if nk >= .10 + .08 * n: return mul(mix(self.FACE[(self.v, m)][1], self.ramp[6 if m else 4], .5 * (1 - v)), f)
            if v > .40 + .10 * n and bone != "neck_1":                                                                                                # wavy bars
                q = (s + 1.6 * math.sin(.9 * abs(x) + .55 * y) + 200) % (6 if m else 5); return mul(mix(blk, self.ramp[1], 0 if m else .35), f) if q < (2.1 if m else 1.3) and rnd(math.floor(s / 6), math.floor((y + abs(x)) / 5), 3) > .16 else None
            return None
        if self.v == "forest":
            if nk > .16 + .30 * n and bone.startswith("neck"): return mul(mix(self.ridge, (246, 238, 206), .5 * min(1, max(0, 1 - v))), f * (.93 if math.floor(y * .8) % 3 == 0 else 1))
            if s < 4 and v < .30 + .1 * n or s < -20: return mul((236, 232, 220) if m else (200, 192, 176), f)                                         # white vent and tail
            return None
        if nk > .10:                                                                                                                                  # dark hind neck, white stripe on the side, grey front
            return mul(self.ridge if v > .66 + .1 * n else self.ramp[6] if v > .36 or nk > .82 else self.ramp[2], f)
        if v < .20 or lock: return None
        q = (s + 2.2 * (math.floor(y / 2.6) % 2) + 200) % 5; return mul(self.ramp[5 if v < .6 else 4], f) if q < 1.15 else None      # pale hems

    def neckpos(self, bone, y, z):
        if bone.startswith("neck"): return (self.spine(bone, y, z)[0] - NK["n0"][0]) / 40
        return (z - 34) / 40 if bone == "body" else -9

    def quill(self, c, nz, n):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); left = c.d - 1 - row
        if self.v == "forest": col = B if left < 5 or 15 <= left < 19 else W                                                                            # black with two pale bands
        elif self.v == "desert": col = B if left < 9 else mix(W, self.ramp[2], .55) if row < 9 else W
        else: col = B if left < 14 else mix(W, self.ramp[6], .5) if row % 8 == 7 else W
        return mul(col, .86 if n == 0 else 1.06 if (row + n) % 3 == 0 else 1)

    def fan(self, c, nx, nz):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); left = c.d - 1 - row; k = math.floor(nx * c.w); shaft = .86 if k == c.w // 2 else 1.04 if (row + k) % 3 == 0 else 1
        if left < (0, 0, 0, 0, 0, 0, 0)[k % 7] or left == 0 and k in (0, c.w - 1): return None
        if self.v == "forest": col = self.ramp[1] if 6 <= left < 14 else (240, 236, 224) if self.male else (204, 196, 180)
        elif self.v == "desert": col = (240, 234, 220) if left < 3 else self.ramp[0] if left < 7 or row % 8 < 2 else self.ramp[2]
        else: col = self.ramp[6] if left < 3 or k in (0, c.w - 1) else self.ramp[1]
        return mul(col, shaft)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r == "remex": return self.quill(c, nz, min(c.h - 1, math.floor((1 - ny) * c.h)))
        if r == "fan": return self.fan(c, nx, nz)
        if r == "covert":
            if self.v == "desert" and self.male and j % 5 < 2: return mul(self.ramp[0], f)
            return mul(mix(self.ramp[2], W, min(1, .2 + .7 * (1 - nz))), .86 if j % 3 == 2 else 1.0 if (i + j) % 2 else 1.05)
        if r in ("lock", "lockdown"):                                                            # strands: every other line a shade darker
            s, v = self.spine(bone, y, z); v = .93 if r == "lock" else .06; p = self.over(bone, s, v, x, y if abs(nr[1]) < .75 else x * 1.0 + 41, z, self.neckpos(bone, y, z), True)
            t = p if p is not None else self.ramp[1 if r == "lock" else 5]; return mul(t, .92 if (i if face in ("top", "bottom") else j) % 2 else 1.05)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.over(bone, s, v, x, y if abs(nr[1]) < .75 else x * 1.0 + 41, z, self.neckpos(bone, y, z), False)
            if p is not None: return p
        if r in ("shin", "foot", "hand", "bare"): return mul(mix(skin, self.ramp[3], .12 if r == "bare" else 0), (1.10 if j % 2 else .95) * (.85 if face == "bottom" else 1) * (1 if (i // 2 + j // 2) % 3 else .95))
        if r == "arm": return mul(self.ramp[2], f)
        if r == "thigh":
            out = nr[0] * (1 if x > 0 else -1)
            if y < 20 and j >= rh - 1 and face not in ("top", "bottom") and i % 2: return mul(skin, .95)                                                # the down ends in a fringe
            if self.v == "forest": return mul((234, 230, 218) if self.male else (198, 190, 174), f * (.93 if (j + i // 2) % 4 == 0 else 1)) if y < 40 + 3 * (vnoise(x, y, z, 5, 2) - .5) else mul(self.ramp[2], f)
            p = self.over(bone, z, .6 if y > 36 else .2, x, y, z, -9, False) if out > -.5 else None
            return p if p is not None else mul(self.ramp[(3 if y > 36 else 4) if out > -.5 else 5], f)
        return super().texel(bone, c, face, i, j, rw, rh)
