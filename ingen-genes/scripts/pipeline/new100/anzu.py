"""InGen Genes, new dinosaur no. 82 - Anzu wyliei. Few sharp blocks; built on the way of the Gigantoraptor (no. 66), all sections measured anew. Head sculpted on its own (anzu_head.py).
Measured on Scott Hartman's skeletal drawing of the species (2004, revised 2024), only to take measurements, scaled by the thigh bone of the holotype (50.5 cm; Lamanna et al. 2014): 3.5 m with the neck stretched. 1 model pixel = 2.75 cm.
Identity: the "chicken from hell": a tall thin helmet-like crest as high as the head is long, toothless beak, long S-shaped neck, slim deep trunk, long arms with wings and three big hooks, long strong legs with slender toes, a tail longer than in its Asian relatives.
Against the Oviraptor: twice as long, long-legged, crest a paper-thin blade far higher; against the Gigantoraptor: half as long, high crest, longer tail, slimmer.
Fact: Hell Creek Formation, Dakotas and Montana, 67 to 66 million years ago; 200 to 300 kg; mudstone of wet flood plains; an omnivore by its jaws; healed broken rib and an arthritic toe in the finds (Lamanna et al. 2014).
Inferred: feathers, wings and tail fan from its relatives; the crest for show, like that of the cassowary.
Guess: the colours (southern cassowary, red junglefowl, silver pheasant), the wattles, and that it stamps on vermin the way secretary birds stamp on snakes."""
from kit67 import *
from skin import *
import raptor as R67, anzu_head as MH
from fold import fold
SP, HIP, SCALE = "anzu", 48.0, .44
SHUT = (0, 0, 0); SHUTX = .55; PITCH = 20
LENS, LIFT = 42, 1.12
SHOW = ("walk", "stamp", "display"); LABEL = dict(stamp="pisa na aranha e engole", display="abre as asas e ameaça", attack="coice", run="corre")
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:feather", 2, 6), ("minecraft:chicken", 2, 4), ("minecraft:bone", 0, 2)], guide="forest",
    parts=dict(jaw=5, claw=6, spine=5, ribcage=3, pelvis=4, hindlimb=7, forelimb=6, tail=4, feather=1, egg=3),
    java=["size(3.5, 1.9, 0.95, 0.90, 0.36)", "body(250, 14.0, 9)", "egg(EggSize.MEDIUM, 9000, 0x2E5A54, 0xC9A65A)",
          "life(Diet.OMNIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 34, 26, Defense.STAND)", "strike(6, 18)", "famousFor(SourceType.BONE)", "stamps()", "warns()"],
    pt=("Anzu", "Cretáceo Sup. · Onívoro", "A galinha do inferno. Pisa em aranhas, traças e teias e engole a praga. Veneno não pega nele.\n\nDNA: Terras áridas. O osso fóssil é 3x mais provável de ser dele."),
    en=("Anzu", "Late Cretaceous · Omnivore", "The chicken from hell. Stamps on spiders, silverfish and webs. Poison does nothing to it.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(1.05, .78, .62, .16, .03, .022, 0, 4, 30), run=(.50, 1.15, .34, .30, .06, .035, 6, 2, 44), stalk=(1.5, .74, .72, .18, .08, .006, 3, 2, 22),
             t=1.05, tail=(1, .7, .5, .35), wave=5, strike="kick")
# z, y, up, down, half width; the hip joint is at 48
ST = dict(t5=(-54, 42.4, .7, .7, .7), t4=(-44, 45.4, 1.4, 1.5, 1.3), t3=(-33, 46.6, 2.1, 2.3, 2.0), t2=(-20, 47.2, 3.0, 4.0, 3.0), t1=(-9, 47.4, 5.6, 7.4, 4.6),
          h1=(2, 46.8, 9.2, 13.2, 6.2), b1=(12, 46.2, 10.2, 13.6, 7.2), b2=(21, 47.0, 9.2, 11.0, 6.9), b3=(28.5, 48.4, 6.8, 7.6, 5.0))
NK = dict(n0=(27, 49.6, 5.6, 7.4, 4.6), n1=(37, 52.6, 3.7, 4.2, 3.4), n2=(42.6, 59.6, 2.8, 3.0, 2.6), n3=(46, 67.4, 2.4, 2.5, 2.2), n4=(50.2, 74.6, 2.1, 2.3, 2.0))
PIV = dict(body=(0, 48), tail_1=(-9, 48.6), tail_2=(-20, 47.6), tail_3=(-33, 46.8), tail_4=(-44, 45.6), neck_1=(28.2, 50.6), neck_2=(37, 52.8), neck_3=(42.6, 59.6), neck_4=(46, 67.4), head=(50.8, 74.4))
TOPS = [(q[0], q[1] + q[2]) for q in sorted(ST.values())] + [(34, 55.0), (38, 56.6)]
LOWS = [(q[0], q[1] - q[3]) for q in sorted(ST.values())] + [(36, 46.6), (40, 49.6)]
SHAG = dict(  # bone: rows of overlapping locks of down: name, first and last z, number, width, height, length, how far the tip lifts off, sign
    body=[("back", 26.0, -5.0, 6, 7, 2, 10, 8, 1), ("chest", 27.0, 8.0, 4, 6, 2, 9, 10, -1)],
    neck_1=[("mane", 35.5, 30.5, 2, 6, 2, 8, 11, 1), ("beard", 35.5, 31.0, 2, 5, 2, 8, 12, -1)],
    tail_1=[("tback", -10.5, -18.0, 2, 6, 2, 10, 9, 1), ("tlow", -10.5, -18.0, 2, 5, 2, 10, 9, -1)],
    tail_2=[("tbacl", -21.5, -30.0, 2, 4, 2, 10, 9, 1), ("tlox", -21.5, -30.0, 2, 3, 2, 10, 9, -1)],
    tail_3=[("tbacm", -34.5, -42.0, 2, 3, 2, 9, 9, 1), ("tloy", -34.5, -42.0, 2, 2, 2, 9, 9, -1)])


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
        *pair("shoulder", (2, 5, 14), (5.9, 1.0, 22.6), (22, 8, 0), "torso"), *shag("body")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), ot=-1), *shag("neck_1")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1)))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1, 1)))
    bone("neck_4", "neck_3", seg("neck_4", "neck4", "n3", "n4", "neck", o=(1, 1)))
    MH.add(m, "neck_4", (0, PIV["head"][1] - PIV["neck_4"][1], PIV["head"][0] - PIV["neck_4"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2), diag=1), *shag("tail_1")])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *shag("tail_2")])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)), *shag("tail_3")])
    bone("tail_4", "tail_3", [*rod("tail4", "t5", "t4"),                                           # fan: the last vertebrae of its family carry one
        *[c for i, (z, yaw, L) in enumerate(((-10.0, 0, 13), (-8.6, 9, 13), (-6.8, 18, 12), (-4.8, 28, 11), (-2.6, 39, 10))) for s in ((1,) if not yaw else (1, -1))
          for c in plume(f"fan{i}{'lr'[s < 0]}", (s * .5 * bool(yaw), .8 - .16 * i + (.07 if s > 0 else 0), z), L, (7, 1), (-7 + .8 * i, -s * yaw, 0), "fan", n=i)]])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def rod(key, a, b):
    """thin end of the tail"""
    pz, py = PIV["tail_4"]; A, B = ST[a], ST[b]; L = math.hypot(B[0] - A[0], B[1] - A[1]); u = (A[2] + B[2] + A[3] + B[3]) / 2
    return [box(key, (max(1, round(A[4] + B[4])), max(1, round(u)), L + 1), (0, (A[1] + B[1]) / 2 - py, (A[0] + B[0]) / 2 - pz), (-math.degrees(math.atan2(B[1] - A[1], B[0] - A[0])), 0, 0), "tail")]


SEED = 182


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
    """long arm with three big hooks; the vanes of the wing sit on a bone of their own"""
    m.add(f"{s}_arm", "body", (k * 6.0, -4.6, 25.5), (50, 0, k * 3), [box(f"{s}_upper", (3, 13, 5), (0, -5.6, 0), (0, 0, 0), "arm"), box(f"{s}_tuft", (3, 8, 7), (k * .6, -4.8, -1.2), (10, 0, 0), "covert", -.06)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -12.4, 0), (-100, 0, 0), [box(f"{s}_lower", (3, 12, 3), (0, -5.2, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_wing", f"{s}_forearm", (0, 0, 0), (0, 0, 0), [box(f"{s}_cov1", (1, 11, 8), (k * 1.7, -5.0, -3.0), (24, 0, 0), "covert"), box(f"{s}_cov2", (1, 10, 5), (k * 2.2, -4.6, -1.4), (18, 0, 0), "covert"),
        *[c for i, L in enumerate((12, 14, 15.5, 16.5, 17, 17, 16.5, 15, 13)) for c in plume(f"{s}_sec{i}", (k * (1.45 - .1 * i), .4 - 1.42 * i, -1.1), L, (1, 6), (52 - 3.6 * i, k * (2 + .4 * i), 0), "remex", n=i)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -10.8, 0), (28, 0, 0), [box(f"{s}_palm", (2, 6, 4), (0, -2.2, 0), (0, 0, 0), "hand", .06),
        *[c for i, (x, z, a, L, C) in enumerate(((-.8, 1.4, -24, 4, 5), (.1, .2, -2, 8, 5), (.8, -1.2, 7, 7, 4))) for c in (
            box(f"{s}_f{i}", (1, L + 1, 2), (k * x, -4.2 - L / 2 * math.cos(math.radians(a)), z - L / 2 * math.sin(math.radians(a))), (a, 0, 0), "hand", (.16, .22, .12)[i]),
            box(f"{s}_c{i}", (1, C, 2), (k * x, -4.6 - (L + C / 2 - .3) * math.cos(math.radians(a)), z - (L + C / 2 - .3) * math.sin(math.radians(a))), (a + 14, 0, 0), "claw", -.05),
            box(f"{s}_t{i}", (1, 3, 1), (k * x, -4.6 - (L + C + .6) * math.cos(math.radians(a + 6)), z - .6 - (L + C + .6) * math.sin(math.radians(a + 6))), (a + 36, 0, 0), "claw", -.1))]])


def leg(m, s, k, hip):
    """thigh 18.4, shin 22.8, middle foot 13.7: longer below the knee than in the giant"""
    m.add(f"{s}_thigh", None, (k * 4.9, hip, 0), (-40, 0, 0), [
        box(f"{s}_th1", (6, 15, 14), (k * .8, -3.6, -.6), (5, 0, 0), "thigh", .05), box(f"{s}_th2", (5, 9, 10), (k * .55, -12.6, -.1), (-3, 0, 0), "thigh"), box(f"{s}_th3", (4, 10, 6), (k * .6, -11.0, -4.4), (14, 0, 0), "thigh", -.08)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -18.4, 0), (72, 0, 0), [box(f"{s}_calf", (5, 12, 8), (k * .15, -4.2, -1.1), (5, 0, 0), "thigh", -.1), box(f"{s}_calf2", (4, 7, 6), (k * .1, -11.0, -.6), (6, 0, 0), "bare", -.06), box(f"{s}_shank", (3, 11, 4), (0, -17.4, 0), (0, 0, 0), "shin", .05)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -22.8, 0), (-52, 0, 0), [box(f"{s}_hock", (4, 4, 5), (0, -.1, -.2), (0, 0, 0), "foot", -.05), box(f"{s}_meta", (3, 14, 3), (0, -7.0, 0), (0, 0, 0), "foot", .04)])
    t = [box(f"{s}_pad", (4, 2, 5), (0, -1.0, .1), (0, 0, 0), "foot", .05)]
    for n, x, yaw, L in (("3", 0, 0, 9), ("2", -k * 1.3, 22, 7), ("4", k * 1.3, -22, 7)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.4])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.1, 0), (0, ya, 0), "foot", {"3": .03, "2": -.03, "4": -.08}[n]), box(f"{s}_claw{n}", (1, 2, 3), o + d * (L + 1.0) + (0, -.9, 0), (10, ya, 0), "claw", -.05), box(f"{s}_ctip{n}", (1, 1, 2), o + d * (L + 2.8) + (0, -1.5, 0), (26, ya, 0), "claw", -.09)]
    t += [box(f"{s}_hallux", (1, 2, 4), (-k * 2.0, .8, -1.2), (24, k * 30, 0), "claw", -.04)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -13.7, 0), (20, 0, 0), t)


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

    class Anzu(GL.Light):
        def wings(self, l=0, r=0, sweep=0):
            """opens the fan of the forearm away from the body"""
            return {"l_wing": [sweep, 0, l], "r_wing": [sweep, 0, -r]}

        def put(self, name, length, pose, n=16, loop=True):
            """with the trunk tipped forward the arms fold back, or the long vanes would dig into the ground"""
            def held(t):
                p = pose(t); x = p["body"][0] if "body" in p else 0; k = max(0, min(1, x / 12)); k = k * k * (3 - 2 * k)
                return add(p, self.arms(-46 * k, 0, -26 * k, 0)) if k and name in ("eat", "drink", "sniff", "stamp", "play", "headbutt") else p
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
            # "stamp": eyes on the ground, three kicks from above (right, left, right), then the beak picks the thing up, the head goes back and it slides down
            kick = lambda q: interp3([(0, (0, 0, 0)), (.22, (.20, .16, 24)), (.42, (.42, .27, 20)), (.62, (.44, .06, -8)), (.80, (.40, .02, 0)), (1, (0, 0, 0))], q) if 0 < q < 1 else (0.0, 0.0, 0.0)       # noqa: E731
            T = 66.0; HITS = (10, 20, 30)
            DOWN = {"neck_1": [58, 0, 0], "neck_2": [46, 0, 0], "neck_3": [24, 0, 0], "neck_4": [0, 0, 0], "head": [-30, 0, 0]}
            nk = keyed([(0, n()), (4 / T, n(14, 10, 0, 0, 0)), (34 / T, n(14, 10)), (41 / T, DOWN), (45 / T, add(DOWN, n(-3, 0))), (51 / T, n(-10, -22)), (58 / T, n(-10, -22)), (1, n())])
            bd = keyed([(0, body(0)), (5 / T, body(-7)), (33 / T, body(-7)), (41 / T, body(18)), (45 / T, body(18)), (51 / T, body(-6)), (1, body(0))])
            jw = keyed([(0, jaw(0)), (37 / T, jaw(0)), (41 / T, jaw(20)), (44 / T, jaw(5)), (50 / T, jaw(5)), (53 / T, jaw(20)), (56 / T, jaw(2)), (60 / T, jaw(8)), (1, jaw(0))])

            def stamp(t):
                H, u = self.H, t * T; r = -.05 * H * wave(t, 0, 36 / T) - .11 * H * wave(t, 34 / T, 52 / T); beat = max(0, *(1 - abs(u - h) / 4 for h in HITS))
                out = add(root(r), bd(t), nk(t), jw(t), tail(6 * wave(t, 0, 36 / T), 8 * S(3 * t), 2 * t), arms(10 * wave(t, 0, 38 / T), 44 * wave(t, 0, 38 / T) + 10 * beat, 34 * wave(t, 0, 38 / T), 6), self.wings(8 * wave(t, 0, .6), 8 * wave(t, 0, .6)))
                for L, hs in ((self.R, (HITS[0], HITS[2])), (self.L, (HITS[1],))):
                    z = up = toe = 0
                    for h in hs:
                        a, b, c = kick((u - h + 6.2) / 10)
                        if (a, b, c) != (0.0, 0.0, 0.0): z, up, toe = a, b, c
                    out = add(out, L.solve(L.z0 + z * H, L.y0 + up * H, -10, toe, r))
                return out
            self.put("stamp", T / 20, stamp, 66, False)
    return Anzu(sp)


def interp3(k, q):
    for (a, p), (b, r) in zip(k, k[1:]):
        if q <= b: u = (q - a) / (b - a); u = u * u * (3 - 2 * u); return tuple(x + (y - x) * u for x, y in zip(p, r))
    return k[-1][1]


def post(mk): fold(mk)


class Coat(R67.Coat):
    """forest: the southern cassowary (glossy black, bare blue neck, red wattles, horn-brown crest; the hen duller and browner); desert: the red junglefowl, wild father of the hen (golden hackles, rust back, black breast,
    green-black fan, red crest; the hen plain brown); tundra: the silver pheasant (white above with fine black lines, blue-black below, red face; the hen olive brown)"""
    HIPV = .82; HIP = 48; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    LOW = {"forest": 0, "desert": 0, "arctic": 0}
    RAMP = {("forest", 1): [(14, 15, 20), (24, 25, 32), (30, 32, 40), (37, 40, 49), (46, 50, 60), (57, 62, 72), (72, 77, 88)],
            ("forest", 0): [(26, 23, 23), (42, 37, 35), (51, 45, 42), (60, 53, 49), (71, 63, 57), (84, 75, 67), (98, 88, 79)],
            ("desert", 1): [(24, 26, 26), (88, 34, 20), (118, 46, 24), (146, 60, 28), (170, 78, 34), (194, 104, 44), (212, 134, 60)],
            ("desert", 0): [(56, 42, 30), (92, 68, 44), (110, 82, 54), (128, 97, 65), (147, 114, 78), (168, 135, 97), (188, 158, 120)],
            ("arctic", 1): [(28, 30, 42), (150, 154, 160), (182, 185, 189), (206, 208, 210), (224, 225, 225), (236, 236, 235), (244, 244, 242)],
            ("arctic", 0): [(52, 46, 38), (92, 82, 66), (110, 99, 80), (128, 116, 95), (146, 134, 111), (166, 153, 130), (186, 174, 152)]}
    # neck, eye; wing feather, its tip, bare leg
    X = {("forest", 1): ((44, 96, 140), (120, 58, 30), (28, 29, 36), (16, 17, 22), (108, 106, 96)), ("forest", 0): ((70, 104, 124), (112, 66, 40), (48, 42, 40), (32, 28, 28), (104, 100, 90)),
         ("desert", 1): ((214, 142, 44), (170, 72, 30), (124, 50, 26), (26, 40, 38), (112, 112, 104)), ("desert", 0): ((172, 132, 76), (142, 84, 44), (106, 80, 54), (68, 52, 38), (118, 112, 98)),
         ("arctic", 1): ((240, 240, 238), (128, 66, 34), (218, 220, 222), (60, 62, 72), (158, 74, 62)), ("arctic", 0): ((134, 121, 100), (124, 76, 44), (114, 102, 84), (72, 64, 52), (156, 84, 68))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # ring round the eye, face, crown (nape), crest, its edge, beak, wattle
    FACE = {("forest", 1): ((52, 78, 96), (58, 112, 146), (42, 88, 128), (112, 92, 68), (146, 124, 92), (52, 50, 52), (176, 44, 38)), ("forest", 0): ((72, 86, 94), (84, 114, 128), (72, 100, 116), (92, 78, 62), (118, 102, 80), (62, 58, 56), (146, 66, 56)),
            ("desert", 1): ((150, 70, 52), (184, 62, 46), (206, 122, 40), (176, 40, 34), (204, 70, 50), (128, 112, 88), (182, 44, 36)), ("desert", 0): ((140, 104, 76), (160, 112, 84), (150, 112, 68), (150, 82, 62), (172, 106, 80), (120, 106, 86), (156, 88, 68)),
            ("arctic", 1): ((150, 60, 52), (170, 48, 44), (232, 232, 230), (38, 42, 62), (62, 70, 98), (176, 170, 148), (172, 46, 42)), ("arctic", 0): ((136, 96, 80), (150, 104, 86), (134, 121, 100), (92, 80, 66), (118, 104, 84), (150, 142, 120), (146, 88, 72))}

    def over(self, bone, s, v, x, y, z, nk, lock):
        """what is painted over the ramp; nk = share of the way up the neck, below 0 on the trunk; None = nothing"""
        m = int(self.male); W, B, _ = self.EXTRA[(self.v, m)]; f = .94 if rnd(math.floor(x + 9), math.floor(y), math.floor(z)) > .7 else 1.03; n = vnoise(x, y, z, 6, 1) - .5; blk = self.ramp[0]
        if self.v == "forest":
            if nk > .34 + .10 * n and bone.startswith("neck"):                                                                                    # bare skin, blue in front, a red-orange patch low on the hind neck
                if v > .55 and nk < .60 + .1 * n: return mul(mix((178, 74, 44) if m else (140, 84, 66), self.ridge, .25), f * (.92 if math.floor(y) % 2 else 1.03))
                return mul(mix(self.ridge, self.ramp[0], .30 * v), f * (.91 if math.floor(y * .9) % 3 == 0 else 1.03))
            q = (s + 1.2 * abs(x) + 300) % 5; return mul(self.ramp[1 if q < 1 else 4 if v > .86 and q > 3.6 else 3 if v > .5 else 2], f)                   # hair-like plumage with a faint gloss
        if self.v == "desert":
            if nk > -.10 + .14 * n - .12 * v:                                                                                                     # long golden hackles with dark shafts
                q = math.floor(abs(x) * 1.0 + y * .15) % 3 == 0
                return mul(mix(self.ridge, self.ramp[2], .55 * (1 - v) + (.35 if q else 0)), f)
            if m and (v < .40 + .12 * n or s < -10): return mul(mix(blk, (26, 58, 52), .5 if s < -10 else .2), f)                                     # black breast and belly, green sheen on the tail
            if not m and v < .30 + .1 * n: return mul(self.ramp[5], f)
            if m and -8 < s < 6 and v > .62: return mul(mix(self.ridge, self.ramp[4], .4), f)                                                     # golden saddle
            q = (s + 2.0 * (math.floor((y + abs(x)) / 2.4) % 2) + 300) % 4; return mul(self.ramp[(1 if m else 2) if q < 1 else 3 if m else 4], f)
        if m:
            if v < .44 + .10 * n and not bone.startswith("neck_4"): return mul(mix(blk, (44, 52, 84), .3 if (math.floor(z) + math.floor(y)) % 3 == 0 else 0), f)      # blue-black below
            if nk > .05: return mul(self.ramp[6], f)
            q = (s + 1.3 * abs(x) * .5 + y * .8 + 300) % 4; return mul(mix(self.ramp[1], blk, .35), f) if q < 1.05 else mul(self.ramp[5], f)            # fine slanting black lines on white
        if v < .30 + .1 * n and nk < .1: return mul(mix(self.ramp[5], (226, 218, 200), .4), f) if math.floor(y + s) % 3 else mul(self.ramp[1], f)
        return None

    def neckpos(self, bone, y, z):
        if bone.startswith("neck"): return (self.spine(bone, y, z)[0] - NK["n0"][0]) / 34
        return (z - 29) / 34 if bone == "body" else -9

    def quill(self, c, nz, n):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); left = c.d - 1 - row
        if self.v == "forest": col = mix(W, B, .7 if left < 6 else 0)
        elif self.v == "desert": col = B if left < 10 else W
        else: col = mix(W, B, .85) if (row + n) % 5 == 0 or left < 2 else W
        return mul(col, .86 if n == 0 else 1.07 if (row + n) % 3 == 0 else 1)

    def fan(self, c, nx, nz):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); left = c.d - 1 - row; k = math.floor(nx * c.w); shaft = .84 if k == c.w // 2 else 1.06 if (row + k) % 3 == 0 else 1
        if left == 0 and k in (0, c.w - 1): return None
        if self.v == "forest": col = self.ramp[1] if left > 4 else self.ramp[3]
        elif self.v == "desert": col = mix((22, 34, 34), (34, 86, 72), .7 if (row + k) % 4 < 2 else .2) if self.male else self.ramp[1] if row % 6 < 2 else self.ramp[3]
        else: col = ((60, 62, 72) if (row + 2 * k) % 7 == 0 else (238, 238, 236)) if self.male else self.ramp[1] if row % 6 < 2 else self.ramp[4]
        return mul(col, shaft)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return MH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); f = .94 if rnd(i, j, sum(map(ord, c.key))) > .72 else 1.03
        if r == "remex": return self.quill(c, nz, min(c.h - 1, math.floor((1 - ny) * c.h)))
        if r == "fan": return self.fan(c, nx, nz)
        if r == "covert":
            if self.v == "desert" and self.male: return mul((30, 66, 62) if j > rh * .62 else self.ramp[3], f * (.9 if (i + j) % 3 == 0 else 1.03))      # the green wing bar
            if self.v == "arctic" and self.male: return mul(mix(self.ramp[1], self.ramp[0], .35) if (i + 2 * j) % 6 == 0 else self.ramp[5], f)
            return mul(mix(self.ramp[2], W, min(1, .2 + .7 * (1 - nz))), .86 if j % 3 == 2 else 1.0 if (i + j) % 2 else 1.07)
        if r in ("lock", "lockdown"):                                                            # strands: every other line a shade darker
            s, v = self.spine(bone, y, z); v = .93 if r == "lock" else .06; p = self.over(bone, s, v, x, y if abs(nr[1]) < .75 else x * 1.0 + 41, z, self.neckpos(bone, y, z), True)
            t = p if p is not None else self.ramp[2 if r == "lock" else 3]; return mul(t, .90 if (i if face in ("top", "bottom") else j) % 2 else 1.07)
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); p = self.over(bone, s, v, x, y if abs(nr[1]) < .75 else x * 1.0 + 41, z, self.neckpos(bone, y, z), False)
            if p is not None: return p
        if r in ("shin", "foot", "hand", "bare"): return mul(mix(skin, self.ramp[3], .12 if r == "bare" else 0), (1.10 if j % 2 else .95) * (.85 if face == "bottom" else 1) * (1 if (i // 2 + j // 2) % 3 else .95))
        if r == "arm": return mul(self.ramp[2], f)
        if r == "thigh":
            out = nr[0] * (1 if x > 0 else -1)
            if y < 20 and j >= rh - 1 and face not in ("top", "bottom") and i % 2: return mul(skin, .95)                                                # the down ends in a fringe
            if self.male and self.v != "forest": return mul(self.ramp[0], f * (1.18 if (j + i // 2) % 4 == 0 else 1)) if y < 40 + 3 * (vnoise(x, y, z, 5, 2) - .5) else self.over(bone, z, .7, x, y, z, -9, False) or mul(self.ramp[3], f)
            p = self.over(bone, z, .6 if y > 34 else .4, x, y, z, -9, False) if out > -.5 else None
            return p if p is not None else mul(self.ramp[(2 if y > 34 else 3) if out > -.5 else 1], f * (.93 if (j + i // 2) % 4 == 0 else 1))
        return super().texel(bone, c, face, i, j, rw, rh)
