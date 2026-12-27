"""InGen Genes, new dinosaur no. 96 - Buitreraptor gonzalezorum. Few sharp blocks; every feather of wing and tail is a thin plate. Outline measured on the silhouette by I. Iofrida (phylopic.org 81dc7105), used only to take
measurements: 1 model pixel = 14 px of 1500 = 1.4 cm; 1.5 m long, hips 0.36 m high. Head in its own file (buitre_head.py).
Identity: a snout as long and thin as a pair of tweezers, long slender legs, arms almost as long as the thighs and hands longer still, a long stiff tail with a brush of feathers.
Against the Austroraptor (no. 46, the same family): a quarter of its length, long arms with wings instead of stumps; against the Buitreithosaurus: snout half as long again and without fangs, longer neck and feet, smooth coat without tufts below.
Fact: La Buitrera, Rio Negro, Argentina, about 97 million years ago; upper arm 93 % of the thigh bone, hand 117 % (Novas et al. 2018); skull very long, low and narrow with many tiny curved teeth without saw edges (Makovicky et al. 2005,
Gianechini et al. 2011), fit for small prey; the same rocks are full of small burrowing beak-heads, lizards and snakes.
Guess: that it listened at the ground and drew its prey out of holes, the feathers (none are kept, its relatives had them), colours (after three birds of Argentina: plush-crested jay, red-legged seriema, Magellanic woodpecker)."""
from kit67 import *
from skin import *
import raptor as R67, steno as ST67, buitre_head as SH
from fold import fold
SP, HIP, SCALE, LIKE = "buitreraptor", 27.0, .224, "velociraptor"
SHUT = (0, 0, 0); SHUTX = .72; PITCH = 15; DIPS = ("probe",)
SHOW = ("walk", "hearken", "probe"); LABEL = dict(hearken="escuta o chão", probe="enfia o focinho e puxa a presa", run="corre")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 0, 1), ("minecraft:feather", 1, 3)],
    parts=dict(tooth=7, skull=6, jaw=6, claw=4, hindlimb=5, forelimb=5, spine=4, tail=4, pelvis=4, ribcage=3, egg=1, skin_feather=2),
    java=["size(1.5, 0.55, 0.36, 0.88, 0.26)", "body(3, 11.2, 3)", "egg(EggSize.SMALL, 6000, 0x3A3E5C, 0xD8CDB0)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 65, 50, Defense.FLEE)", "strike(4, 14)", "famousFor(SourceType.TOOTH)", "probes()"],
    pt=("Buitreraptor", "Cretáceo Sup. · Carnívoro", "Focinho fino como pinça. Escuta o chão e puxa bichos do buraco: tira traças da pedra sem acordar as outras.\n\nDNA: Deserto. O dente fóssil é 3x mais provável de ser dele."),
    en=("Buitreraptor", "Late Cretaceous · Carnivore", "A snout like tweezers. Listens at the ground and draws silverfish out of the stone without waking the rest.\n\nDNA: Desert. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(.56, .80, .62, .20, .06, .030, 1, 3.2, 34), run=(.27, 1.14, .28, .36, .11, .052, 6, 1.6, 48), stalk=(.9, .82, .70, .22, .26, .007, 5, 1.6, 24),
             t=.85, tail=(1, .6, .4, .3), wave=5, strike="snap")
# z, y, up, down, half width
ST = dict(t5=(-60, 19.6, .5, .5, .5), t4=(-44, 22.1, .6, .6, .6), t3=(-28, 23.9, .9, 1.0, .9), t2=(-14.5, 25.2, 1.6, 2.0, 1.6), t1=(-6, 26.0, 3.0, 4.0, 2.5),
          h1=(3, 26.4, 4.5, 5.3, 3.0), b1=(10, 27.4, 4.2, 4.6, 3.1), b2=(15.5, 28.9, 3.1, 3.4, 2.5))
NK = dict(n0=(13.5, 29.6, 2.6, 3.6, 2.4), n1=(18.6, 34.0, 1.9, 2.1, 1.75), n2=(22.0, 39.2, 1.55, 1.6, 1.45))
PIV = dict(body=(0, 26), tail_1=(-6, 26.2), tail_2=(-14.5, 25.2), tail_3=(-28, 23.9), tail_4=(-44, 22.1), neck_1=(14.4, 30.5), neck_2=(18.6, 34.4), head=(21.9, 39.8))
hb, plume = ST67.hb, ST67.plume


def frond(bone, z0, z1, N=15):
    """pairs of tail feathers, longer and wider towards the end: a long brush"""
    out = []; pz, py = PIV[bone]
    for q in range(N):
        t = q / (N - 1); z = -21.0 - 38.5 * t
        if not z1 <= z < z0: continue
        yaw, L, w = 30 - 25 * t, 4.6 + 5.0 * t, 3 if t < .3 else 4 if t < .7 else 5; axis = interp([(s[0], s[1]) for s in sorted(ST.values())], z) - .1
        for s, k in (("l", 1), ("r", -1)): out += plume(f"rect{q}_{s}", (k * (.40 + .2 * t), axis + .45 - q * .05 + (0 if k > 0 else -.09) - py, z - pz), L, (w, 1), (1.4 - 3.2 * (1 - t) + .12 * q, -k * yaw, 0), "rect", n=q, k=k)
    return out


def tufts(bone, rows):
    """ragged tufts in rows, roots at (x, y, z), tips lifted off the coat: rows of (key, x, y, z, length, width in half pixels (negative: standing on edge, for the flanks), pitch, yaw), y measured from the middle of the model"""
    pz, py = PIV[bone]; out = []
    for key, x, y, z, L, w, up, yaw in rows:
        for s, k in ((("l", 1), ("r", -1)) if x else (("m", 1),)): out += plume(f"shag_{key}_{s}", (k * x, y - py, z - pz), L, (w, 1) if w > 0 else (1, -w), (up, -k * yaw, 0), "shag")
    return out


def build(hip=HIP):
    m = D.Model(SP, .5, shadow=.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        d = lambda *v: tuple(2 * e for e in v); k = {n: d(*v) if isinstance(v, tuple) else v * 2 if n in ("ob", "ot") else v for n, v in k.items()}
        return fine(loft(key, d(A[0] - pz, A[1] - py), d(B[0] - pz, B[1] - py), d(*A[2:]), d(*B[2:]), role, side=False, **{**dict(wt=.92, wb=.74), **k}), 2)

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        hb("vent", (2.5, 2.5, 5), (0, -2.8, -5.2), (-24, 0, 0), "down"),
        *tufts("body", [("a", 0, 32.6, 15.0, 6, 6, 5, 0), ("b", 1.3, 31.8, 12.0, 6, 5, 6, 9), ("c", 0, 31.8, 8.6, 6, 7, 7, 0), ("d", 1.4, 31.2, 5.4, 6, 5, 7, 8), ("e", 0, 31.2, 2.2, 6, 7, 5, 0), ("f", 1.1, 30.2, -1.4, 6, 5, 4, 7),
                         ("n", 2.4, 27.6, 15.4, 6, -5, -14, 9), ("o", 2.2, 25.5, 14.2, 6, -5, -10, 9), ("p", 0, 25.2, 15.0, 6, 5, -14, 0), ("q", 2.7, 23.7, 7.6, 6, -5, -8, 7), ("r", 1.1, 22.9, 10.4, 6, 4, -6, 6), ("t", 0, 21.7, 5.4, 6, 5, -4, 0), ("u", 2.6, 28.5, 4.2, 6, -4, 2, 8), ("w", 2.4, 27.2, -1.2, 6, -5, -4, 6)])])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), *tufts("neck_1", [("g", 0, 36.0, 18.2, 6, 5, -20, 0), ("h", 1.1, 34.0, 16.4, 6, 4, -16, 10)])])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, .3), ob=2), *tufts("neck_2", [("i", 0, 40.3, 20.8, 5, 4, -34, 0), ("j", .9, 38.4, 19.9, 5, 3, -34, 12)])])
    SH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1.5)), *tufts("tail_1", [("k", 0, 29.2, -5.2, 6, 5, 2, 0), ("l", .9, 27.9, -8.4, 6, 3, 3, 9)])])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *tufts("tail_2", [("m", 0, 27.4, -12.4, 6, 4, 2, 0)]), *frond("tail_2", -14.5, -28)])
    bone("tail_3", "tail_2", [hb("tail3", (1.5, 1.5, 17.5), (0, -1.0, -8.0), (-6.4, 0, 0), "tail", .06), *frond("tail_3", -28, -44)])
    bone("tail_4", "tail_3", [hb("tail4", (1, 1, 16.5), (0, -1.25, -8.0), (-8.8, 0, 0), "tail", .06), *frond("tail_4", -44, -70)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def wing(m, s, k):
    """long arm, folded: upper arm back, forearm forward, long hand with three hooked fingers in front of the feathers"""
    m.add(f"{s}_arm", "body", (k * 2.9, 1.9, 13.0), (52, 0, 0), [hb(f"{s}_upper", (1.5, 9.5, 2.5), (k * .1, -4.2, 0), (0, 0, 0), "arm"), hb(f"{s}_covert", (1, 8, 5), (k * 1.0, -3.6, -.8), (0, 0, 0), "covert")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .2, -9.0, 0), (-126, 0, 0), [hb(f"{s}_lower", (1.5, 8, 1.5), (0, -3.6, 0), (0, 0, 0), "arm", -.05), hb(f"{s}_cov2", (1, 7, 4), (k * .85, -3.0, -1.3), (24, 0, 0), "covert"),
        *[c for i, L in enumerate((6.6, 7.4, 8.0, 8.4, 8.4, 8.0, 7.4)) for c in plume(f"{s}_sec{i}", (k * (.80 - .08 * i), -.4 - 1.05 * i, -.5), L, (1, 4), (57 - 2.6 * i, k * (1 + .4 * i), 0), "remex", n=i, k=k)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -7.6, 0), (48, 0, 0), [hb(f"{s}_palm", (1.5, 5.5, 1.5), (0, -2.4, .2), (0, 0, 0), "scale", -.08),
        *[c for i, L in enumerate((7.6, 7.0, 6.2, 5.0)) for c in plume(f"{s}_pri{i}", (k * (.42 - .08 * i), -.2 - 1.0 * i, -.4), L, (1, 4 if i < 2 else 3), (0 - 6 * i, k * (2 + .4 * i), 0), "remex", n=i + 7, k=k)],
        *[c for i, (x, z, r, L) in enumerate(((-.65, .8, -30, 2.5), (-.1, .4, -8, 4.5), (.5, .1, 6, 3.5))) for c in fine([
            box(f"{s}_f{i}", (1, L * 2, 1), (x * k * 2, (-2.2 if i == 0 else -4.8) * 2 - L, z * 2 + (1 if i == 0 else 0)), (r, 0, 0), "digit", .12),
            box(f"{s}_c{i}", (1, 4, 2), (x * k * 2, (-2.2 if i == 0 else -4.8) * 2 - L - (L + 1.2) * math.cos(math.radians(r)), z * 2 + (1 if i == 0 else 0) - (L + 1.2) * math.sin(math.radians(r)) - .4), (r + 22, 0, 0), "claw", -.1)], 2)]])


def leg(m, s, k, hip):
    """thigh 10.6, shin 14 and 8.6 pixels of foot: a runner"""
    m.add(f"{s}_thigh", None, (k * 2.6, hip, 0), (-44, 0, 0), [
        hb(f"{s}_th1", (3, 8, 6.5), (k * .5, -2.1, -.2), (5, 0, 0), "thigh"), hb(f"{s}_th2", (3, 6.5, 5.5), (k * .3, -7.2, .1), (0, 0, 0), "thigh", -.06), hb(f"{s}_trous", (2, 8, 3.5), (k * .4, -6.0, -2.8), (13, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -10.6, 0), (80, 0, 0), [
        hb(f"{s}_calf", (2.5, 8, 4.5), (k * .1, -2.8, -.5), (3, 0, 0), "thigh"), hb(f"{s}_cuff", (2.5, 5.5, 3), (k * .1, -7.0, -.7), (6, 0, 0), "down", -.1), hb(f"{s}_shank", (1.5, 6, 1.5), (0, -11.4, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14.0, 0), (-47, 0, 0), [hb(f"{s}_meta", (1.5, 9.5, 1.5), (0, -4.1, 0), (0, 0, 0), "foot")])
    H = lambda key, size, c, r, role, inf=0.0: fine([box(key, size, tuple(2 * v for v in c), r, role, inf)], 2)
    m.add(f"{s}_toe", f"{s}_foot", (0, -8.6, 0), (11, 0, 0), [
        *H(f"{s}_pad", (4, 2, 4), (k * .1, -.6, .1), (0, 0, 0), "foot"),
        *H(f"{s}_toe3", (2, 1, 8), (k * .15, -.75, 2.8), (0, 0, 0), "foot"), *H(f"{s}_toe4", (2, 1, 7), (k * 1.2, -.75, 2.3), (0, k * 18, 0), "foot"),
        *H(f"{s}_claw3", (1, 1, 3), (k * .15, -.80, 5.3), (8, 0, 0), "claw"), *H(f"{s}_claw4", (1, 1, 3), (k * 1.9, -.85, 4.4), (8, k * 18, 0), "claw"),
        *H(f"{s}_hallux", (1, 1, 3), (-k * .6, -.3, -1.2), (-16, k * 14, 0), "claw")])
    m.add(f"{s}_sickle", f"{s}_toe", (-k * 1.0, -.1, .5), (0, 0, 0), [                                             # carried off the ground
        *H(f"{s}_sbase", (1, 2, 4), (0, .6, .8), (-38, 0, 0), "foot"), *H(f"{s}_sick1", (1, 2, 4), (0, 1.9, 1.9), (-34, 0, 0), "claw", .1), *H(f"{s}_sick2", (1, 2, 3), (0, 2.4, 3.2), (6, 0, 0), "claw", .04), *H(f"{s}_sick3", (1, 1, 3), (0, 1.9, 4.3), (44, 0, 0), "claw")])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """light on its long legs; listens, then probes"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Buitre(A.Maker):
        def attack(self):                                                               # one quick stab with the fangs, tick 4, and back out of reach
            s, arms, tail, claw = self.stand, self.arms, self.tail, self.sickle; T = .7
            k = [(0, s(0)), (.14, add(s(-.10, (-.06, .05)), neck(-24, 10), body(-7), jaw(44), arms(16, 20, 22, 8), tail(-4))),
                 (.2857, add(s(-.15, (.26, -.16)), neck(38, -20), body(13), jaw(5), arms(34, 34, 44, 20), tail(-6), claw(12, 0))),
                 (.42, add(s(-.15, (.22, -.15)), neck(32, -14, 5, 7, 14), body(11, 3), jaw(9), arms(32, 30, 40, 22), tail(-5, 7))),
                 (.60, add(s(-.10, (-.06, .02)), neck(-16, 4), body(-6), jaw(18), arms(20, 26, 26, 8), tail(-3))), (1, s(0))]
            self.put("attack", T, keyed(k), 28, False); self.hit = .2857 * T

        def calm(self):
            super().calm(); s, air, arms, tail, w, claw = self.stand, self.air, self.arms, self.tail, self.c["wave"], self.sickle
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: looks round in jerks, combs the long feathers of one arm, shakes the whole coat out until it stands on end
            look = keyed([(0, neck()), (.04, neck(-4, 2, 16, 30, 8)), (.12, neck(-4, 2, 16, 30, 8)), (.15, neck(-2, 4, -18, -34, -10)), (.24, neck(-2, 4, -18, -34, -10)), (.29, neck()), (.36, neck(40, -8, 108, 34)), (.56, neck(46, -4, 116, 40)), (.62, neck(-2, 0)),
                          (.70, neck(4, 6)), (.80, neck(4, 6)), (.85, neck(-8, -4)), (.94, neck(-8, -4, 0, 0, 14)), (1, neck())])
            def idle(t):
                comb, shake = wave(t, .34, .60), wave(t, .69, .82); q = S(36 * t)
                return add(s(-.02 - .05 * shake), breathe(4 * t), look(t), neck(0, 0, 0, 0, 24 * shake * q), body(0, 0, 9 * shake * S(36 * t + .2)), tail(4 * shake, w, 2 * t), tail(0, 10 * shake * q),
                           arms(10 * comb, 34 * comb, 22 * comb, 6 * comb, l=1, r=0), arms(6 * shake, 22 * shake + 7 * shake * abs(q), 14 * shake), jaw(9 * comb * max(0, S(24 * t))))
            self.put("idle", 9.0, idle, 200)
            self.put("display", 1.6, lambda t: add(s(-.16 + .02 * S(2 * t), (.12, -.10)), body(8, 5 * S(t)), neck(-16, 0 + 4 * S(2 * t), 0, 9 * S(t), 10 * S(t)), jaw(34 + 8 * S(4 * t)), arms(24, 60 + 7 * S(6 * t), 38, 8), tail(5, 10, t)), 40)
            # "hearken": head low over the ground, one ear down, then the other, perfectly still in between; loop
            c = keyed([(0, neck(44, -4, 0, 0, 30)), (.30, neck(45, -4, 0, 0, 32)), (.38, neck(40, -8, -7, -8, -6)), (.46, neck(44, -4, -9, -9, -30)), (.80, neck(45, -4, -9, -9, -32)), (.90, neck(38, -8, 0, 0, 4)), (1, neck(44, -4, 0, 0, 30))])
            self.put("hearken", 2.4, lambda t: add(s(-.16, (.12, -.10)), body(20), c(t), tail(-9, 5 * wave(t, .3, .5), t), arms(12, 14, 14, 6)), 60)
            # "probe": aims, pushes the snout in to the eyes on tick 14, twists it, pulls against it on ticks 22 and 28, tears the prey out and up on tick 34, swallows
            low = s(-.26, (.20, -.15)); dig = lambda d, ro, b=0, j=3: add(low, body(36 + b, 0, ro * .15), neck(66 + d, -30, 0, 0, ro), jaw(j), arms(6, 30, 20, 10), tail(-14))
            p = keyed([(0, s(-.10, (.08, -.06))), (.12, dig(-26, 0, -8, 12)), (.26, dig(0, 0)), (.33, dig(3, 26)), (.40, dig(3, -26)), (.44, dig(-3, 8, -4, 8)), (.48, dig(1, 0, 0, 8)), (.55, dig(-5, -8, -5, 8)), (.59, dig(-1, 0, 0, 8)),
                       (.66, add(s(-.06, (-.05, .05)), body(-10), neck(-34, 8), jaw(14), arms(22, 40, 30, 12), tail(9))), (.72, add(s(-.06), body(-6), neck(-26, 22), jaw(30), arms(14, 20, 20), tail(4))), (.76, add(s(-.05), body(-6), neck(-28, 16), jaw(3))), (.86, add(s(-.04), body(-5), neck(-22, 14), jaw(2))), (1, s(-.02))])
            self.put("probe", 2.6, p, 78, False)
    return Buitre(sp)


def post(mk):
    """lying down: the long arms folded flat along the flanks, wrists beside the breast"""
    m = mk.m; R67.post(mk, 1.5, ("thigh", "hand"))
    for n in ("rest", "sleep"):
        a = mk.A[n]; B = a["bones"]
        for s in "lr":
            for b, r in (("arm", 30), ("forearm", -34), ("hand", -20)):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [r, 0, 0]
        lo = 1e9
        for t in B["root"]["position"]:
            rot, pos = BA.pose_from_anim(a, float(t)); lo = min(lo, min(float(-p[1]) for b in m.order if not b.endswith(("thigh", "shin", "foot", "toe", "sickle")) for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values()))
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo, 2)
    fold(mk)


class Coat(ST67.Coat):
    """forest: plush-crested jay (black head, pale blue nape, violet blue back, cream belly and tail end); desert: red-legged seriema (grey brown with fine wavy lines, pale belly, red snout and legs, banded tail);
    tundra: Magellanic woodpecker (black with a white patch in the wing; the male with a crimson head, the female with a little red at the root of the snout)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HIPV = .76
    RAMP = {("forest", 1): [(26, 26, 42), (38, 41, 66), (52, 57, 90), (67, 74, 112), (92, 100, 134), (194, 184, 150), (226, 216, 184)],
            ("forest", 0): [(44, 43, 52), (58, 58, 70), (73, 74, 88), (90, 92, 106), (112, 114, 124), (176, 168, 146), (204, 196, 174)],
            ("desert", 1): [(74, 62, 54), (98, 84, 73), (122, 106, 93), (145, 129, 114), (168, 152, 136), (202, 190, 174), (226, 217, 203)],
            ("desert", 0): [(92, 80, 70), (114, 101, 89), (135, 121, 108), (154, 141, 127), (173, 161, 147), (200, 191, 178), (219, 212, 201)],
            ("arctic", 1): [(20, 20, 25), (29, 30, 36), (39, 40, 48), (51, 53, 62), (68, 70, 80), (104, 106, 114), (150, 152, 158)],
            ("arctic", 0): [(34, 33, 36), (45, 44, 48), (57, 56, 60), (70, 69, 74), (88, 87, 92), (120, 119, 122), (160, 158, 160)]}
    # crest, eye; feathers of arm and tail, their second colour, bare skin
    X = {("forest", 1): ((28, 28, 38), (196, 160, 62), (56, 62, 104), (226, 216, 184), (62, 60, 70)), ("forest", 0): ((46, 45, 54), (168, 142, 74), (76, 78, 98), (204, 196, 174), (84, 82, 88)),
         ("desert", 1): ((108, 92, 80), (170, 142, 98), (84, 70, 61), (222, 212, 197), (168, 82, 62)), ("desert", 0): ((126, 112, 99), (156, 134, 100), (106, 93, 82), (212, 203, 190), (156, 100, 82)),
         ("arctic", 1): ((158, 38, 34), (186, 148, 60), (28, 28, 34), (226, 224, 218), (74, 72, 78)), ("arctic", 0): ((38, 37, 42), (166, 136, 68), (44, 43, 48), (212, 210, 206), (90, 88, 92))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # light and dark of the face
    FACE = {("forest", 1): ((112, 134, 178), (24, 24, 32)), ("forest", 0): ((134, 142, 160), (44, 43, 50)), ("desert", 1): ((206, 194, 178), (112, 96, 84)), ("desert", 0): ((204, 195, 182), (128, 115, 102)),
            ("arctic", 1): ((166, 42, 36), (122, 28, 28)), ("arctic", 0): ((50, 49, 54), (34, 33, 37))}

    # ---- head
    def crown(self, pale, dark, x, y, z, n, tip):
        if self.v == "forest": return mix(dark, self.ramp[1], .5 * tip)
        return mix(dark, pale, .15 + .5 * tip) if self.v == "desert" else mix(dark, pale, .4 + .6 * tip)

    def mask(self, pale, dark, x, y, z, v, n):
        if self.v == "forest": return pale if y > 3.4 + n and 3 < z < 9 or z < -1.5 + 2 * n and y > 0 else dark            # blue brow and nape
        if self.v == "desert": return mix(dark, pale, max(0, min(1, .5 - (y - .5) * .22 + n)))
        if not self.male: return (150, 44, 38) if z > 10.5 + 3 * n else dark
        return mix(dark, pale, max(0, min(1, .55 + 1.4 * n)))

    def throat(self, pale, dark, y, z, n):
        return pale if self.v == "desert" else mix(dark, pale, .3 + n) if self.v == "arctic" and self.male else dark

    # ---- body
    def overlay(self, col, s, v, x, y, z, part, i, j):
        m = self.male; k = 1 if m else .62; R = self.ramp; n = vnoise(x, y, z, 5, 1) - .5; pale, dark = self.FACE[(self.v, int(m))]; W, B, _ = self.EXTRA[(self.v, int(m))]
        if self.v == "forest":
            if part != "neck": return col
            if v > .55 + .1 * n: return mix(pale, col, max(0, min(1, (9 - s) / 6)))                                                                   # pale nape, fading down the neck
            return dark if s > 6 + 4 * n else col
        if self.v == "desert": return mix(col, R[0], .42 * k) if v > .30 and (y * 1.15 + z * .5 + 1.2 * math.sin(z * .9) + 60) % 2.0 < .62 else col      # wavy lines
        if part == "neck" and m and s > 8.5 + 3 * n: return mix(dark, pale, max(0, min(1, .5 + 1.4 * n)))                                     # the red comes down over the neck
        return mix(col, (60, 74, 98), .35 * k) if (i + 2 * j) % 5 == 0 else col

    def quill(self, c, face, nz, n, t, tail):
        """a feather of arm or tail: n across it, row 0 at its root; the ends are frayed"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); tip = c.d - 1 - row; m = self.male; k = 1 if m else .65; shaft = n == t // 2; q = getattr(c, "n", 0); f = 1.10 if (row + n) % 3 == 0 else 1
        if tip < 2 and not shaft and rnd(n, q, 3 if tail else 9) > .35 + .3 * tip: return None
        if self.v == "forest":
            if tail and tip < 5 + n % 2 and q > 4: return mul(B, f)                                                                                      # cream end
            return mix(W, self.ramp[0], .5) if row % 4 == 3 or shaft else mul(W, f)
        if self.v == "desert":
            if tail: return mul(B, f) if tip < 3 else mul(W, .62) if tip < 8 else mix(W, B, .45) if row % 3 == 0 else mul(W, 1.15 * f)                      # white end, black band
            return mix(B, W, .15) if row % 5 < 2 else mul(W, .8 if shaft else f)                                                                                 # barred wings
        if not tail and q < 6 and 2 < row < 9: return mul(B, f)                                                                                                    # white patch
        return mix(W, (60, 74, 98), .45 * k) if (row + 2 * n) % 5 == 0 else mul(W, .8 if shaft else f)

    TONE_C = dict(forest=[(0, 6), (.22, 5.4), (.34, 4.4), (.5, 3.0), (.8, 2.3), (1, 1.8)], desert=[(0, 5.8), (.25, 5.0), (.5, 3.7), (.8, 2.9), (1, 2.3)], arctic=[(0, 2.4), (.3, 2.0), (.6, 1.6), (1, 1.2)])

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role
        if bone in ("head", "jaw", "l_lid", "r_lid"): return SH.texel(self, bone, c, face, i, j, rw, rh)
        W, B, skin = self.EXTRA[(self.v, int(self.male))]; pale, dark = self.FACE[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "remex": return self.quill(c, face, nz, min(c.h - 1, math.floor((1 - ny) * c.h)), c.h, False)
        if r == "rect": return self.quill(c, face, nz, min(c.w - 1, math.floor((nx if x > 0 else 1 - nx) * c.w)), c.w, True)
        if r in ("shin", "foot", "scale", "digit"): return mul(skin, (1.12 if j % 2 else .90) * (.85 if face == "bottom" else 1))
        if r == "arm": return T(2.2, .5)
        if r == "covert":
            base = mix(self.ramp[2], W, .4)
            return mul(base, .87 if j % 3 == 2 else 1.0 if (i + j) % 2 else 1.09)
        if r == "down" and j == rh - 1 and face not in ("top", "bottom") and rnd(i, 2, sum(map(ord, c.key))) > .45: return None
        if r == "down": return T({"forest": 4.6, "desert": 4.8, "arctic": 1.8}[self.v] - (.8 if i % 2 == 0 else 0) + (.7 if j == rh - 1 else 0), .5)
        if r in ("torso", "neck", "tail", "shag", "thigh"):
            out = nr[0] * (1 if x > 0 else -1)
            if r == "thigh":
                v = max(.25, min(self.HIPV, (y - 8) / 24 + .1)); return T(interp(self.TONE_C[self.v], v) + (.8 if out < -.5 else 0) - (.6 if (i + 2 * (j // 2)) % 5 == 0 else 0))
            if r == "shag" and nz * c.d < 3.4 * rnd(i if face in ("top", "bottom") else 1, 7, sum(map(ord, c.key))): return None                               # frayed ends
            part = "neck" if bone[:4] == "neck" else "tail" if bone[:4] == "tail" else "torso"
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); v = max(v, .9) if r == "shag" else v
            col = self.overlay(T(interp(self.TONE_C[self.v], v) + ((.7 if i % 2 else -.4) + .9 * (1 - nz) if r == "shag" else 0)), s, v, x, y, z, part, i, j)
            if r == "shag": return mul(col, .88 if i % 2 == 0 else 1.06)
            return mul(col, .80) if part == "neck" and v < .8 and (nr[1] > .35 or face == "front") else mul(col, .90) if (i * 2 + j // 3) % 5 == 0 else col
        return super(ST67.Coat, self).texel(bone, c, face, i, j, rw, rh)
