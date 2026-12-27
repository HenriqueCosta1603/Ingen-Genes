"""InGen Genes, new dinosaur no. 77 - Dromaeosaurus albertensis. Few sharp blocks; every feather of wing and tail is a thin plate. Head after the drawing of the skull (dromaeo_head.py).
Measured on Scott Hartman's skeletal drawing (with a 50 cm scale), only to take measurements: 2.0 m long, hips 0.57 m high, skull 0.2 m, thigh bone 0.25 m, shin 0.30 m, foot 0.12 m, hand 0.20 m. 1 model pixel = 2.25 cm.
Only the head and a few bones of the feet are known (AMNH 5356, found by Barnum Brown in 1914 on the Red Deer River, Alberta); the body in the drawing follows its relatives.
Identity: a small stocky raptor with a big head for its size: short deep snout, very deep lower jaw, thick neck; short feet, long hands, a large sickle claw, stiff tail with a leaf of feathers.
Against the Velociraptor: snout short and deep instead of long and dipped; against the Stenonychosaurus: shorter legs, longer wings, smaller eyes, heavier jaws.
Fact: Dinosaur Park Formation, about 76 million years ago; about 15 kg; bite reckoned nearly three times as strong as that of Velociraptor, so it may have killed with the jaws more than with the claw (Therrien et al. 2005);
teeth much more worn than those of Saurornitholestes from the same place, perhaps from bones (Currie 1995 on the skull; Turner et al. 2012 on its place among the raptors).
Guess: that it cracked bones for the marrow, its hate of skeletons, and the colours (crested caracara, bearded vulture - the bird that lives on bones - and great skua)."""
from kit67 import *
from skin import *
import raptor as R67, steno as ST67, dromaeo_head as SH
from fold import fold
SP, HIP, SCALE, LIKE = "dromaeosaurus", 25.2, .36, "velociraptor"
SHUT = (0, 0, 0); SHUTX = .74; PITCH = 8
SHOW = ("walk", "crack", "attack"); LABEL = dict(crack="quebra o osso e come o tutano", attack="mordida pesada", run="corre")
INFO = dict(clade="THEROPOD", regions=["badlands"], drops=[("minecraft:bone", 0, 2), ("minecraft:feather", 1, 4)],
    parts=dict(tooth=9, skull=6, jaw=6, claw=5, hindlimb=3, forelimb=3, spine=2, tail=2, pelvis=1, ribcage=1, egg=2, skin_feather=2),
    java=["size(2.0, 0.95, 0.55, 0.85, 0.40)", "body(16, 10.8, 6)", "egg(EggSize.SMALL, 6800, 0x33241E, 0xD8622C)",
          "life(Diet.CARNIVORE, Social.PACK, Hunt.PACK, Activity.CATHEMERAL, 60, 45, Defense.FIGHT)", "strike(5, 16)", "famousFor(SourceType.TOOTH)", "cracks(0.57)"],
    pt=("Dromaeosaurus", "Cretáceo Sup. · Carnívoro", "A mordida mais forte entre os raptores pequenos. Quebra ossos para comer o tutano e caça esqueletos.\n\nDNA: Badlands. O dente fóssil é 3x mais provável de ser dele."),
    en=("Dromaeosaurus", "Late Cretaceous · Carnivore", "The hardest bite of the small raptors. Cracks bones for the marrow and hunts skeletons.\n\nDNA: Badlands. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(.62, .80, .63, .18, .05, .028, 1, 3.4, 34), run=(.33, 1.12, .29, .34, .10, .050, 6, 1.8, 48), stalk=(.95, .82, .70, .20, .22, .007, 5, 1.6, 24),
             t=.9, tail=(1, .55, .3, .2), wave=4, strike="snap")
# z, y, up, down, half width
ST = dict(t5=(-53, 20.6, .6, .6, .55), t4=(-38, 22.9, .8, .8, .8), t3=(-24, 23.8, 1.1, 1.3, 1.1), t2=(-13, 24.0, 1.7, 2.2, 1.8), t1=(-5, 24.0, 3.1, 4.6, 3.0),
          h1=(3.5, 24.0, 4.9, 6.9, 3.8), b1=(10.5, 24.3, 4.9, 6.8, 4.1), b2=(16, 24.6, 3.9, 5.0, 3.3))
NK = dict(n0=(14.0, 25.0, 3.6, 5.4, 3.2), n1=(19.8, 29.2, 2.8, 3.1, 2.4), n2=(23.4, 33.4, 2.3, 2.3, 2.1))
PIV = dict(body=(0, 25), tail_1=(-5, 24.2), tail_2=(-13, 24.0), tail_3=(-24, 23.8), tail_4=(-38, 22.9), neck_1=(15, 26.2), neck_2=(19.8, 29.6), head=(23.4, 34.0))
hb, plume = ST67.hb, ST67.plume


def frond(bone, z0, z1, N=12):
    """pairs of tail feathers along the hinder half of the tail; the front ones lie over the ones behind: together a long leaf"""
    out = []; pz, py = PIV[bone]
    for q in range(N):
        t = q / (N - 1); z = -20.0 - 32.0 * t
        if not z1 <= z < z0: continue
        yaw, L, w = 27 - 23 * t, 6.4 + 3.6 * math.sin(math.pi * min(1, t * .8 + .12)), 6 if t > .55 else 5 if t > .25 else 4; axis = interp([(s[0], s[1]) for s in sorted(ST.values())], z) - .3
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
        hb("mantle", (4.5, 1, 7.5), (0, 3.75, 9.6), (5, 0, 0), "plume"), hb("mantle2", (4, 1, 7), (0, 3.7, 3.0), (-3, 0, 0), "plume"), hb("vent", (3, 3, 5), (0, -3.6, -5.2), (-24, 0, 0), "down")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), hb("ruff", (5, 3, 5), (0, 1.6, 1.4), (-40, 0, 0), "plume")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, .3), ob=2), hb("ruff2", (4, 2, 4.5), (0, 2.7, .2), (-44, 0, 0), "plume")])
    SH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *frond("tail_2", -13, -24)])
    bone("tail_3", "tail_2", [hb("tail3", (2, 2, 15), (0, -.45, -6.9), (-4, 0, 0), "tail", .06), *frond("tail_3", -24, -38)])
    bone("tail_4", "tail_3", [hb("tail4", (1, 1, 14), (0, -1.1, -6.7), (-8.6, 0, 0), "tail", .1), *frond("tail_4", -38, -60)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def wing(m, s, k):
    """a true wing, folded: upper arm back, forearm forward, long hand with three hooked fingers in front of the feathers"""
    m.add(f"{s}_arm", "body", (k * 3.8, -1.0, 14.4), (46, 0, 0), [hb(f"{s}_upper", (2, 7.5, 3.5), (k * .1, -2.9, 0), (0, 0, 0), "arm"), hb(f"{s}_covert", (1, 7, 6), (k * 1.3, -2.7, -.8), (0, 0, 0), "covert")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .2, -6.6, 0), (-122, 0, 0), [hb(f"{s}_lower", (2, 7, 2), (0, -2.9, 0), (0, 0, 0), "arm", -.05), hb(f"{s}_cov2", (1, 6, 5), (k * 1.05, -2.4, -1.5), (24, 0, 0), "covert"),
        *[c for i, L in enumerate((7.4, 8.3, 9.0, 9.5, 9.7, 9.5)) for c in plume(f"{s}_sec{i}", (k * (.95 - .09 * i), -.4 - .98 * i, -.6), L, (1, 5), (56 - 2.6 * i, k * (1 + .4 * i), 0), "remex", n=i, k=k)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.0, 0), (46, 0, 0), [hb(f"{s}_palm", (2, 3.5, 2), (0, -1.3, .2), (0, 0, 0), "scale", -.08),
        *[c for i, L in enumerate((9.3, 8.6, 7.6, 6.2)) for c in plume(f"{s}_pri{i}", (k * (.52 - .09 * i), -.2 - .85 * i, -.5), L, (1, 5 if i < 2 else 4), (0 - 6 * i, k * (2 + .4 * i), 0), "remex", n=i + 6, k=k)],
        *[c for i, (x, z, r, L) in enumerate(((-.75, .9, -30, 2.5), (-.1, .5, -8, 4.5), (.6, .2, 6, 3.5))) for c in fine([
            box(f"{s}_f{i}", (2, L * 2, 2), (x * k * 2, (-1.8 if i == 0 else -2.7) * 2 - L, z * 2 + (1 if i == 0 else 0)), (r, 0, 0), "digit", -.1),
            box(f"{s}_c{i}", (1, 5, 2), (x * k * 2, (-1.8 if i == 0 else -2.7) * 2 - L - (L + 1.7) * math.cos(math.radians(r)), z * 2 + (1 if i == 0 else 0) - (L + 1.7) * math.sin(math.radians(r)) - .4), (r + 22, 0, 0), "claw")], 2)]])


def leg(m, s, k, hip):
    """thigh 11, shin 13.5 and only 5.6 pixels of foot: strong, not built for the long run"""
    m.add(f"{s}_thigh", None, (k * 3.1, hip, 0), (-44, 0, 0), [
        hb(f"{s}_th1", (4, 9, 8), (k * .6, -2.3, -.2), (5, 0, 0), "thigh"), hb(f"{s}_th2", (4, 6.5, 6.5), (k * .35, -7.6, .1), (0, 0, 0), "thigh", -.06), hb(f"{s}_trous", (2.5, 8, 4), (k * .45, -6.2, -3.2), (13, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -11.0, 0), (80, 0, 0), [
        hb(f"{s}_calf", (3.5, 8, 5.5), (k * .1, -2.8, -.6), (3, 0, 0), "thigh"), hb(f"{s}_cuff", (3, 6, 3.5), (k * .1, -6.8, -.7), (5, 0, 0), "down", -.1), hb(f"{s}_shank", (2, 5, 2.5), (0, -11.2, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -13.5, 0), (-47, 0, 0), [hb(f"{s}_meta", (2, 7, 2.5), (0, -2.7, 0), (0, 0, 0), "foot")])
    H = lambda key, size, c, r, role, inf=0.0: fine([box(key, size, tuple(2 * v for v in c), r, role, inf)], 2)
    m.add(f"{s}_toe", f"{s}_foot", (0, -5.6, 0), (11, 0, 0), [
        *H(f"{s}_pad", (5, 3, 5), (k * .1, -.6, .1), (0, 0, 0), "foot"),
        *H(f"{s}_toe3", (3, 2, 9), (k * .15, -.75, 3.2), (0, 0, 0), "foot"), *H(f"{s}_toe4", (3, 2, 8), (k * 1.45, -.75, 2.6), (0, k * 18, 0), "foot"),
        *H(f"{s}_claw3", (1, 2, 4), (k * .15, -.85, 6.1), (8, 0, 0), "claw"), *H(f"{s}_claw4", (1, 2, 3), (k * 2.3, -.9, 5.0), (8, k * 18, 0), "claw"),
        *H(f"{s}_hallux", (1, 2, 4), (-k * .7, -.3, -1.5), (-16, k * 14, 0), "claw")])
    m.add(f"{s}_sickle", f"{s}_toe", (-k * 1.2, -.1, .6), (0, 0, 0), [                                             # large, carried off the ground
        *H(f"{s}_sbase", (2, 3, 5), (0, .7, .9), (-38, 0, 0), "foot"), *H(f"{s}_sick1", (1, 3, 5), (0, 2.35, 2.2), (-34, 0, 0), "claw", .14), *H(f"{s}_sick2", (1, 3, 4), (0, 3.0, 3.9), (6, 0, 0), "claw", .06), *H(f"{s}_sick3", (1, 2, 4), (0, 2.2, 5.4), (44, 0, 0), "claw")])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """short, hard movements; everything ends in the jaws"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Dromaeo(A.Maker):
        def attack(self):                                                               # lunges, shuts the jaws on tick 5 and squeezes twice, pulling back with the whole body
            s, arms, tail, claw = self.stand, self.arms, self.tail, self.sickle; T = .8
            k = [(0, s(0)), (.15, add(s(-.08, (-.08, .06)), neck(-22, 8), body(-7), jaw(42), arms(24, 22, 24, 8), tail(-4))),
                 (.3125, add(s(-.14, (.26, -.16)), neck(34, -18), body(14), jaw(6), arms(58, 30, 50, 22), tail(7), claw(14, 0))),
                 (.42, add(s(-.17, (.22, -.16)), neck(26, -10, 6, 8, 16), body(10, 4), jaw(13), arms(50, 26, 44, 26), tail(3, 8))), (.50, add(s(-.18, (.20, -.16)), neck(20, -6, 8, 10, 20), body(5, 5), jaw(4), arms(44, 22, 40, 28), tail(0, 10))),
                 (.60, add(s(-.17, (.18, -.14)), neck(24, -10, -6, -8, -14), body(8, -4), jaw(13), arms(44, 24, 40, 26), tail(2, -8))), (.69, add(s(-.17, (.14, -.12)), neck(12, -4, -8, -10, -20), body(0, -5), jaw(4), arms(36, 18, 34, 26), tail(-3, -10))),
                 (.84, add(s(-.06, (.05, -.04)), neck(-8, -2), body(-4), jaw(8), arms(10, 6, 10))), (1, s(0))]
            self.put("attack", T, keyed(k), 32, False); self.hit = .3125 * T

        def calm(self):
            super().calm(); s, arms, tail, w, claw = self.stand, self.arms, self.tail, self.c["wave"], self.sickle
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: two quick looks, wipes both sides of the jaws clean on the ground as birds of prey do, taps the claw, a wide yawn
            a = s(-.16, (.10, -.08)); low = self.reach(a, 44, .5)
            look = keyed([(0, s(-.02)), (.05, add(s(-.02), neck(-4, 2, 16, 30, 6))), (.13, add(s(-.02), neck(-4, 2, 16, 30, 6))), (.16, add(s(-.02), neck(-4, 2, -18, -34, -8))), (.27, add(s(-.02), neck(-4, 2, -18, -34, -8))), (.32, s(-.02)),
                          (.40, add(a, low, neck(0, 0, 9, 14, 38), arms(4, 8, 8), tail(-13))), (.45, add(a, low, neck(0, 0, -9, -14, 30), arms(4, 8, 8), tail(-13))), (.50, add(a, low, neck(0, 0, -9, -14, -38), arms(4, 8, 8), tail(-13))), (.55, add(a, low, neck(0, 0, 9, 14, -30), arms(4, 8, 8), tail(-13))),
                          (.64, s(-.02)), (.76, s(-.02)), (.81, add(s(-.01), neck(-20, -14), body(-6), jaw(44), arms(-6, 14, 6), tail(4))), (.86, add(s(-.01), neck(-22, -16, 0, 0, 6), body(-6), jaw(46), arms(-6, 16, 6), tail(4))), (.91, add(s(-.02), neck(-6, 0), jaw(4))), (1, s(-.02))])
            self.put("idle", 10.0, lambda t: add(look(t), breathe(4 * t), tail(0, w, 2 * t), arms(2 * S(2 * t)), claw(30 * wave(t, .64, .77) * max(0, S(26 * t)), 0)), 180)
            self.put("display", 1.8, lambda t: add(s(-.14 + .02 * S(2 * t), (.12, -.10)), body(8, 5 * S(t)), neck(-14, 2 + 4 * S(2 * t), 0, 9 * S(t), 10 * S(t)), jaw(14 + 15 * max(-.6, S(4 * t))), arms(28, 62 + 6 * S(6 * t), 38, 8), tail(13, 9, t)), 44)
            # "crack": picks the bone up, wedges it into the back teeth on one side, then on the other; three hard bites on ticks 24, 33 and 42, the last one goes through; tips the marrow down
            a = s(-.18, (.20, -.14)); r = self.reach(a, 40, .6, 20); hold = lambda y, ro, j, d=0: add(s(-.12 + d, (.16, -.12)), body(3 + 14 * -d), neck(2 - 40 * d, 6, y * .4, y, ro), jaw(j), arms(62, 4, 58, 4), tail(4, y * .4), claw(10, 10))
            c = keyed([(0, s(0)), (.09, add(a, r, arms(-6, 14, 8), tail(-13))), (.15, add(a, r, jaw(-14), arms(-4, 14, 8), tail(-13))), (.25, hold(0, 0, 6)), (.32, hold(16, 34, 24, .01)), (.364, hold(18, 40, 5, -.05)), (.40, hold(18, 38, 7, -.02)), (.455, hold(16, 34, 24, .01)), (.50, hold(20, 42, 5, -.06)), (.54, hold(18, 38, 7, -.02)),
                       (.585, hold(-16, -34, 26, .02)), (.636, hold(-20, -44, 3, -.09)), (.68, hold(-16, -34, 5, -.03)), (.76, add(s(-.02), body(-8), neck(-26, -24), jaw(20), arms(24, 4, 24), tail(4))), (.81, add(s(-.02), body(-9), neck(-28, -26), jaw(3), arms(20, 4, 20), tail(5))),
                       (.86, add(s(-.02), body(-8), neck(-24, -20), jaw(12), arms(16, 4, 16), tail(4))), (.91, add(s(-.02), body(-2), neck(-6, -4), jaw(3), arms(8))), (1, s(0))])
            q = lambda t: max(wave(t, .37, .45), wave(t, .505, .58), wave(t, .64, .69))
            self.put("crack", 3.3, lambda t: add(c(t), neck(0, 0, 0, 0, 2.6 * S(33 * t) * q(t)), body(0, 0, 1.2 * S(33 * t) * q(t))), 66, False)
    return Dromaeo(sp)


def post(mk):
    R67.post(mk, 5.0, ("thigh", "hand")); fold(mk)


class Coat(ST67.Coat):
    """forest: crested caracara (black cap, cream neck and breast with fine dark bars, dark brown body, cream tail with a black end, orange face skin); desert: bearded vulture (cream head with a black mask and beard,
    rust red neck, breast and thighs, slate back and wings with pale shafts); tundra: great skua (dark cap, straw coloured streaks on the neck, brown back flecked with cream, a white flash in the wing)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HIPV = .76
    RAMP = {("forest", 1): [(26, 22, 23), (44, 35, 32), (58, 46, 40), (74, 58, 49), (98, 79, 65), (190, 172, 140), (234, 222, 194)],
            ("forest", 0): [(58, 47, 40), (82, 67, 55), (100, 83, 68), (119, 100, 82), (142, 122, 101), (188, 170, 141), (216, 202, 175)],
            ("desert", 1): [(84, 44, 28), (150, 82, 42), (180, 104, 52), (201, 126, 68), (215, 152, 95), (230, 186, 136), (243, 217, 178)],
            ("desert", 0): [(98, 70, 54), (138, 101, 73), (160, 122, 90), (177, 141, 108), (193, 161, 129), (211, 187, 158), (228, 210, 186)],
            ("arctic", 1): [(42, 37, 37), (74, 63, 57), (97, 84, 75), (120, 105, 93), (147, 131, 115), (194, 180, 157), (226, 216, 197)],
            ("arctic", 0): [(72, 67, 66), (102, 95, 91), (123, 115, 109), (143, 135, 128), (166, 158, 149), (196, 189, 179), (220, 215, 206)]}
    # crest, eye; wing feather, its marks, bare skin
    X = {("forest", 1): ((62, 50, 46), (166, 108, 58), (48, 38, 34), (228, 214, 184), (178, 100, 60)), ("forest", 0): ((104, 84, 68), (142, 104, 70), (96, 78, 64), (198, 180, 150), (164, 116, 84)),
         ("desert", 1): ((58, 52, 56), (206, 164, 92), (58, 58, 67), (196, 190, 184), (92, 82, 84)), ("desert", 0): ((112, 94, 82), (176, 144, 98), (112, 104, 102), (190, 178, 164), (126, 112, 104)),
         ("arctic", 1): ((70, 60, 56), (150, 112, 70), (66, 57, 53), (244, 240, 230), (66, 62, 66)), ("arctic", 0): ((108, 100, 95), (136, 112, 84), (106, 98, 93), (222, 217, 208), (92, 86, 86))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # light and dark of the face
    FACE = {("forest", 1): ((232, 220, 192), (30, 25, 26)), ("forest", 0): ((206, 190, 162), (84, 68, 57)), ("desert", 1): ((240, 224, 196), (40, 34, 36)), ("desert", 0): ((224, 206, 180), (104, 86, 76)),
            ("arctic", 1): ((206, 184, 136), (50, 44, 44)), ("arctic", 0): ((196, 184, 162), (90, 83, 80))}
    BACK = {1: (70, 70, 80), 0: (124, 115, 112)}                                              # slate of the vulture

    # ---- head
    def mask(self, pale, dark, x, y, z, v, n):
        if self.v == "desert":                                                                    # black from the snout through the eye, runs out behind it; the rest cream, a little rust behind
            if z > 3.2 and abs(y - 2.4 - .10 * (z - 7)) < interp([(3, .5), (6, 2.6), (14, 3.4)], z) + n: return dark
            return mix(pale, self.ramp[3], max(0, min(.75, (.5 - z) / 7 + n * .4)))
        cap = interp([(-6, 0), (0, 2.2), (4, 3.6), (8, 4.0), (14, 3.2)], z) + 1.2 * n
        if y > cap: return dark
        if self.v == "forest": return mix(pale, self.EXTRA[(self.v, int(self.male))][2], max(0, min(.85, (z - 7.5) / 5))) if y > -3 else pale
        return mix(pale, dark, .70 if y > cap - 2.6 and z > 2 else .45 if (math.floor(z * 1.1) + math.floor(y * .7)) % 4 == 0 else .12)                # skua: the cap fades, dark streaks on straw

    def throat(self, pale, dark, y, z, n):
        if self.v == "arctic": return mix(pale, dark, .40 if (math.floor(z * 1.1) + math.floor(y * .7)) % 4 == 0 else .2)
        return dark if self.v == "desert" and z > 11.5 + 2 * n else pale

    # ---- body
    def overlay(self, col, s, v, x, y, z, part, i, j):
        m = self.male; k = 1 if m else .62; R = self.ramp; n = vnoise(x, y, z, 5, 1) - .5; pale, dark = self.FACE[(self.v, int(m))]
        if self.v == "forest":
            if part == "neck":
                if v > interp([(14, 1.1), (20, .92), (27, .74)], s) + .1 * n: return mix(dark, R[2], .25)                                                              # the cap runs down the nape
                f = max(0, min(1, (s - 15 - 6 * (v - .5)) / 5)); bar = (s + .35 * abs((y * 2 % 3) - 1.5)) % 1.9 < .75
                return mix(col if v > .62 and s < 19 else mix(pale, R[4], .12), dark, .80 * k) if bar and s < 23.5 else mix(col, pale, 1 if v < .62 else f)
            if part == "torso" and z > 7.5 + 7 * v and v < .78:                                                                                                       # barred breast
                return mix(pale, dark, .82 * k) if (z + .35 * abs((y * 2 % 3) - 1.5)) % 1.9 < 1.0 else mix(pale, R[4], .15)
            if part == "tail" and z > -17 + 3 * n: return mix(pale, dark, .75 * k) if (z + 60) % 2.2 < .8 else pale                                                    # light rump
            return mix(col, R[5], .55) if part != "tail" and v > .35 and (i + 2 * (j // 2)) % 7 == 0 and j % 2 and rnd(i, j, 4) > .55 else col                          # worn pale edges
        if self.v == "desert":
            back = part == "torso" and v > .62 + .14 * n or part == "tail" and v > .3 or part == "neck" and s < 19 and v > .80 + .12 * n
            if back: return mix(self.BACK[int(m)], (214, 208, 200), .62) if (i + 2 * (j // 3)) % 5 == 0 and j % 3 else mul(self.BACK[int(m)], .90 if (i + j) % 3 == 0 else 1.03)
            if part == "neck": return mix(col, pale, max(0, min(.85, (s - 19 + 4 * n) / 6)))
            return mix(col, R[1], .45 * k) if part == "torso" and z > 6 and (i + 3 * (j // 2)) % 6 == 0 else col
        if part == "neck":
            if v > interp([(14, 1.1), (20, .95), (27, .72)], s) + .1 * n: return mix(dark, R[1], .4)
            return mix(mix(col, pale, min(1, (s - 12) / 6) * k), dark, .5 * k if (i + 2 * (j // 2)) % 4 == 0 else 0)
        q = rnd(math.floor(z / 1.1), math.floor(y / 1.4), 2 if x > 0 else 5)
        return mix(R[5], R[4], .3) if v > .38 and q > .82 else mix(R[0], R[1], .4) if v > .38 and q < .16 else col                                                      # cream and dark flecks

    def quill(self, c, face, nz, n, t, tail):
        """a flight feather: n across it, row 0 at its root"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); tip = c.d - 1 - row; m = self.male; k = 1 if m else .65; shaft = n == t // 2; q = getattr(c, "n", 0); f = 1.08 if (row + n) % 3 == 0 else 1
        if self.v == "forest":
            if tail: return mul(self.ramp[0] if m else self.ramp[1], f) if tip < 5 + (n % 2) else mul(mix(B, W, .72 * k), f) if (row + n // 2) % 4 == 0 else mul(B, .90 if shaft else f)      # cream, thin bars, a broad black end
            if q >= 6 and row > 5 and tip > 3: return mix(B, W, .8) if (row + n // 2) % 4 == 0 else B                                                                 # light window in the hand of the wing
            return mix(W, B, .55 * k) if tip < 1 else mul(W, .78 if shaft else f)
        if self.v == "desert": return mix(W, B, .75) if shaft and tip > 1 else mix(W, B, .35) if tip < 1 else mul(W, f * (.88 if n == 0 else 1))                               # pale shafts
        if not tail and q >= 6 and 3 < row < 10: return mul(B, .94 if shaft else 1)                                                                                    # white flash
        return mix(W, self.ramp[5], .6) if tip < 1 else mix(W, self.ramp[4], .6) if (row + 2 * n) % 7 == 0 else mul(W, .82 if shaft else f)

    TONE_C = dict(forest=[(0, 3.4), (.3, 3.0), (.6, 2.2), (1, 1.4)], desert=[(0, 5.6), (.25, 4.6), (.5, 3.4), (.8, 2.4), (1, 1.8)], arctic=[(0, 4.4), (.3, 3.6), (.6, 2.6), (1, 1.6)])

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role
        if bone in ("head", "jaw", "l_lid", "r_lid") and r != "hcrown": return SH.texel(self, bone, c, face, i, j, rw, rh)
        W, B, skin = self.EXTRA[(self.v, int(self.male))]; pale, dark = self.FACE[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "hcrown":
            if self.v == "desert": return mix(pale, self.ramp[3], .55 if c.key == "nape" else .1) if (i + 2 * j) % 5 else mix(pale, self.ramp[2], .5)
            low = c.key == "nape" and face in ("east", "west") and j > rh * .45
            return mul(pale if low else dark, .9 if (i + 2 * j) % 5 == 0 else 1.05)
        if r == "remex": return self.quill(c, face, nz, min(c.h - 1, math.floor((1 - ny) * c.h)), c.h, False)
        if r == "rect": return self.quill(c, face, nz, min(c.w - 1, math.floor((nx if x > 0 else 1 - nx) * c.w)), c.w, True)
        if r in ("shin", "foot", "scale", "digit"):
            leg = {"forest": (206, 158, 74), "desert": (120, 112, 112), "arctic": (58, 54, 58)}[self.v]; leg = leg if self.male else mix(leg, (130, 116, 100), .5)
            return mul(leg, (1.12 if j % 2 else .90) * (.85 if face == "bottom" else 1))
        slate = self.BACK[int(self.male)] if self.v == "desert" else None
        if r == "arm": return mul(slate, .94) if slate else T(1.8, .5)
        if r == "covert":
            col = slate or mix(self.ramp[2], W, min(1, .25 + 1 - nz)); row = j % 3
            if self.v == "desert" and (i + 2 * (j // 3)) % 4 == 1 and row != 2: return mix(col, (214, 208, 200), .55)
            if self.v == "arctic" and rnd(i // 2, j // 2, 8) > .8: return mix(self.ramp[5], self.ramp[4], .3)
            return mul(col, .80 if row == 2 else 1.0 if (i + j) % 2 else 1.06)
        if r == "down": return T({"forest": 1.8, "desert": 4.0, "arctic": 3.2}[self.v] - (.8 if i % 2 == 0 else 0) + (.7 if j == rh - 1 else 0), .5) if self.v != "forest" or c.key != "vent" else mul(pale, .92 if i % 2 else 1)
        if r in ("torso", "neck", "tail", "plume", "thigh"):
            out = nr[0] * (1 if x > 0 else -1)
            if r == "thigh":
                v = max(.25, min(self.HIPV, (y - 8) / 24 + .1)); t = interp(self.TONE_C[self.v], v)
                return self.overlay(T(t + (.8 if out < -.5 else 0)), 0, min(v, .55), x, y, z, "thigh", i, j) if out > -.5 else T(t + .8)
            if bone[:4] == "neck": part = "neck"
            elif bone[:4] == "tail": part = "tail"
            else: part = "torso"
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); v = max(v, .9) if r == "plume" else v
            col = self.overlay(T(interp(self.TONE_C[self.v], v)), s, v, x, y, z, part, i, j)
            return mul(col, .80) if part == "neck" and v < .8 and (nr[1] > .35 or face == "front") else col                                                          # ledges between two pieces stay in the shade
        return super(ST67.Coat, self).texel(bone, c, face, i, j, rw, rh)
