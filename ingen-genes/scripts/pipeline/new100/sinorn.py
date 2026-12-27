"""InGen Genes, new dinosaur no. 89 - Sinornithosaurus millenii. Few sharp blocks; every feather of wing and tail is a thin plate, ragged tufts lie over the back. Head after the restored skull (sinorn_head.py).
Measured on the bones of the first skeleton (IVPP V 12811) and its relatives: skull 152 mm (Xu & Wu 2001), upper arm 134, ulna 110, shoulder blade 85 mm (table in Zhou et al. 2026, Annals of Carnegie Museum 92),
thigh bone 148 mm (Lue & Brusatte 2015, who also give shin = 1.3 x thigh bone for this group of raptors); the rest of the outline follows the Microraptor. 1 model pixel = 1.4 cm: 1.2 m long, hips 0.36 m high.
Identity: a cat sized raptor all in shaggy feathers, long low snout with fangs in the middle of it, arms almost as long as the legs, tail feathers longest at the end.
Against the Microraptor: no wings on the legs, shaggy instead of glossy, larger; against the Dromaeosaurus: thin long snout, longer arms, slim body.
Fact: Yixian Formation, about 124 million years ago; 3 to 5 kg; feathers 3 to 4.5 cm long, some tufts of down and some with a shaft (Xu et al. 2001); traces of black and of red-brown pigment in them (Zhang et al. 2010);
eyes of an animal active in short bouts by day and by night (Schmitz & Motani 2011).
Disputed: a bite with venom, as in snakes with fangs at the back (Gong et al. 2009); others see ordinary grooves, ordinary sinuses and teeth that slipped out of their sockets (Gianechini et al. 2010). The mod takes the idea for the game.
Guess: how the venom works (sleep, not death), giving it to people, and the colours (greater coucal, black-eared wheatear, Siberian jay: black and red-brown, as in the fossil)."""
from kit67 import *
from skin import *
import raptor as R67, steno as ST67, sinorn_head as SH
from fold import fold
SP, HIP, SCALE, LIKE = "sinornithosaurus", 26.0, .224, "velociraptor"
SHUT = (0, 0, 0); SHUTX = .72; PITCH = 9
SHOW = ("walk", "envenom", "bide"); LABEL = dict(envenom="morde, mastiga o veneno e salta para trás", bide="espera a presa adormecer", run="corre")
INFO = dict(clade="THEROPOD", regions=["forest"], drops=[("minecraft:bone", 0, 1), ("minecraft:feather", 1, 3)],
    parts=dict(tooth=6, skull=7, jaw=5, claw=4, hindlimb=3, forelimb=4, spine=2, tail=2, pelvis=1, ribcage=1, egg=2, skin_feather=6),
    java=["size(1.2, 0.52, 0.34, 0.88, 0.26)", "body(4, 10.6, 3)", "egg(EggSize.SMALL, 6000, 0x3C5A58, 0xC9D2C2)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.CATHEMERAL, 60, 55, Defense.FLEE)", "strike(4, 14)", "famousFor(SourceType.SKIN_FEATHER)", "envenoms()"],
    pt=("Sinornithosaurus", "Cretáceo Inf. · Carnívoro", "Morde, solta e espera: o veneno faz a presa dormir. Dê um frasco de vidro ou flechas para ele morder.\n\nDNA: Floresta. A pele com penas é 3x mais provável de ser dele."),
    en=("Sinornithosaurus", "Early Cretaceous · Carnivore", "Bites, lets go and waits: its venom puts the prey to sleep. Offer it a glass bottle or arrows to bite.\n\nDNA: Forest. Feathered skin is 3x more likely to be its own."))
CYCLE = dict(walk=(.50, .82, .62, .20, .06, .030, 1, 3.2, 34), run=(.27, 1.14, .28, .36, .11, .052, 6, 1.6, 48), stalk=(.9, .82, .70, .22, .26, .007, 5, 1.6, 24),
             t=.8, tail=(1, .6, .4, .3), wave=5, strike="snap")
# z, y, up, down, half width
ST = dict(t5=(-51, 23.4, .5, .5, .5), t4=(-37, 24.6, .6, .6, .6), t3=(-23, 25.0, .9, 1.0, .9), t2=(-12, 25.0, 1.5, 1.8, 1.5), t1=(-4.5, 24.8, 2.7, 3.8, 2.5),
          h1=(3.5, 24.8, 3.7, 5.0, 3.0), b1=(10, 25.0, 3.8, 5.1, 3.2), b2=(15, 25.4, 3.0, 3.9, 2.6))
NK = dict(n0=(13.2, 26.0, 2.9, 4.2, 2.6), n1=(18.2, 31.0, 2.2, 2.4, 2.0), n2=(21.0, 36.0, 1.8, 1.8, 1.7))
PIV = dict(body=(0, 25), tail_1=(-4.5, 25.0), tail_2=(-12, 25.0), tail_3=(-23, 25.0), tail_4=(-37, 24.6), neck_1=(14, 27.2), neck_2=(18.2, 31.4), head=(20.9, 36.6))
hb, plume = ST67.hb, ST67.plume


def frond(bone, z0, z1, N=13):
    """pairs of tail feathers, longer and wider towards the end: a long brush"""
    out = []; pz, py = PIV[bone]
    for q in range(N):
        t = q / (N - 1); z = -19.0 - 31.5 * t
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
        hb("vent", (2.5, 2.5, 5), (0, -2.8, -4.4), (-24, 0, 0), "down"),
        *tufts("body", [("a", 0, 29.0, 15.0, 6, 6, 5, 0), ("b", 1.3, 28.7, 12.0, 6, 5, 6, 9), ("c", 0, 29.0, 8.6, 6, 7, 7, 0), ("d", 1.4, 28.6, 5.4, 6, 5, 7, 8), ("e", 0, 28.7, 2.2, 6, 7, 5, 0), ("f", 1.1, 28.1, -1.4, 6, 5, 4, 7),
                         ("n", 2.4, 24.0, 15.4, 6, -5, -14, 9), ("o", 2.2, 22.0, 14.2, 6, -5, -10, 9), ("p", 0, 21.4, 15.0, 6, 5, -14, 0), ("q", 2.7, 21.4, 7.6, 6, -5, -8, 7), ("r", 1.1, 19.9, 10.4, 6, 4, -6, 6), ("t", 0, 19.8, 5.4, 6, 5, -4, 0), ("u", 2.6, 26.4, 4.2, 6, -4, 2, 8), ("w", 2.4, 25.6, -1.2, 6, -5, -4, 6)])])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), *tufts("neck_1", [("g", 0, 33.0, 18.0, 6, 5, -24, 0), ("h", 1.2, 31.0, 16.6, 6, 4, -20, 10), ("v", 2.0, 29.0, 18.0, 5, -4, -34, 10)])])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, .3), ob=2), *tufts("neck_2", [("i", 0, 37.4, 20.0, 5, 5, -34, 0), ("j", 1.0, 35.6, 19.2, 5, 4, -34, 12)])])
    SH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1.5)), *tufts("tail_1", [("k", 0, 27.4, -5.2, 6, 5, 2, 0), ("l", .9, 26.6, -8.4, 6, 3, 3, 9)])])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)), *tufts("tail_2", [("m", 0, 26.5, -12.4, 6, 4, 2, 0)]), *frond("tail_2", -12, -23)])
    bone("tail_3", "tail_2", [hb("tail3", (1.5, 1.5, 15), (0, -.2, -6.9), (-1.6, 0, 0), "tail", .06), *frond("tail_3", -23, -37)])
    bone("tail_4", "tail_3", [hb("tail4", (1, 1, 14), (0, -.6, -6.7), (-5, 0, 0), "tail", .06), *frond("tail_4", -37, -60)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def wing(m, s, k):
    """long arm, folded: upper arm back, forearm forward, long hand with three hooked fingers in front of the feathers"""
    m.add(f"{s}_arm", "body", (k * 3.0, .6, 13.6), (52, 0, 0), [hb(f"{s}_upper", (1.5, 9.5, 2.5), (k * .1, -4.2, 0), (0, 0, 0), "arm"), hb(f"{s}_covert", (1, 8, 5), (k * 1.0, -3.6, -.8), (0, 0, 0), "covert")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .2, -9.0, 0), (-126, 0, 0), [hb(f"{s}_lower", (1.5, 8, 1.5), (0, -3.6, 0), (0, 0, 0), "arm", -.05), hb(f"{s}_cov2", (1, 7, 4), (k * .85, -3.0, -1.3), (24, 0, 0), "covert"),
        *[c for i, L in enumerate((6.6, 7.4, 8.0, 8.4, 8.4, 8.0, 7.4)) for c in plume(f"{s}_sec{i}", (k * (.80 - .08 * i), -.4 - 1.05 * i, -.5), L, (1, 4), (57 - 2.6 * i, k * (1 + .4 * i), 0), "remex", n=i, k=k)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -7.6, 0), (48, 0, 0), [hb(f"{s}_palm", (1.5, 4.5, 1.5), (0, -1.9, .2), (0, 0, 0), "scale", -.08),
        *[c for i, L in enumerate((7.6, 7.0, 6.2, 5.0)) for c in plume(f"{s}_pri{i}", (k * (.42 - .08 * i), -.2 - 1.0 * i, -.4), L, (1, 4 if i < 2 else 3), (0 - 6 * i, k * (2 + .4 * i), 0), "remex", n=i + 7, k=k)],
        *[c for i, (x, z, r, L) in enumerate(((-.65, .8, -30, 2.5), (-.1, .4, -8, 4.5), (.5, .1, 6, 3.5))) for c in fine([
            box(f"{s}_f{i}", (1, L * 2, 1), (x * k * 2, (-1.8 if i == 0 else -3.8) * 2 - L, z * 2 + (1 if i == 0 else 0)), (r, 0, 0), "digit", .12),
            box(f"{s}_c{i}", (1, 4, 2), (x * k * 2, (-1.8 if i == 0 else -3.8) * 2 - L - (L + 1.2) * math.cos(math.radians(r)), z * 2 + (1 if i == 0 else 0) - (L + 1.2) * math.sin(math.radians(r)) - .4), (r + 22, 0, 0), "claw", -.1)], 2)]])


def leg(m, s, k, hip):
    """thigh 10.6, shin 13.4 and 7 pixels of foot, shaggy down to the ankle"""
    m.add(f"{s}_thigh", None, (k * 2.6, hip, 0), (-44, 0, 0), [
        hb(f"{s}_th1", (3, 8, 6.5), (k * .5, -2.1, -.2), (5, 0, 0), "thigh"), hb(f"{s}_th2", (3, 6.5, 5.5), (k * .3, -7.2, .1), (0, 0, 0), "thigh", -.06), hb(f"{s}_trous", (2, 8, 3.5), (k * .4, -6.0, -2.8), (13, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -10.6, 0), (80, 0, 0), [
        hb(f"{s}_calf", (2.5, 8, 4.5), (k * .1, -2.8, -.5), (3, 0, 0), "thigh"), hb(f"{s}_cuff", (2.5, 7, 3.5), (k * .1, -7.6, -.8), (6, 0, 0), "down", -.1), hb(f"{s}_shank", (1.5, 5, 1.5), (0, -11.2, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -13.4, 0), (-47, 0, 0), [hb(f"{s}_meta", (1.5, 8, 1.5), (0, -3.4, 0), (0, 0, 0), "foot")])
    H = lambda key, size, c, r, role, inf=0.0: fine([box(key, size, tuple(2 * v for v in c), r, role, inf)], 2)
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.0, 0), (11, 0, 0), [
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
    """quick and nervous; bites once, lets go and has all the time in the world"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Sinorn(A.Maker):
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
            # "envenom": strikes on tick 6, hangs on and chews the venom in on ticks 12, 18 and 24 as a snake with fangs at the back does, tears loose and hops backwards (ticks 28 to 36), licks its lips
            low = s(-.20, (.28, -.18)); bite = lambda j, y, ro, d=0: add(low, neck(30 + d, -10, y * .4, y, ro), body(14 + d * .3, y * .3), jaw(j), arms(30, 26, 48, 24), tail(-7, -y), claw(16, 4))
            e = keyed([(0, s(-.02)), (.07, add(s(-.16, (-.08, .06)), neck(-30, 12), body(-8), jaw(50), arms(18, 24, 26, 8), tail(-6))), (.136, bite(7, 0, 0, 6)), (.20, bite(20, 7, 10)), (.273, bite(6, 8, 12, 3)), (.34, bite(20, -7, -10)), (.41, bite(6, -8, -12, 3)), (.475, bite(20, 6, 8)), (.545, bite(5, 7, 10, 4)),
                       (.60, add(s(-.24, (.20, -.10)), neck(6, 4), body(-2), jaw(26), arms(24, 30, 30), tail(2))), (.70, add(air(.10, .05, .12, 20, 20), neck(-18, 8), body(-10), jaw(14), arms(24, 62, 40, 14), tail(14))),
                       (.80, add(s(-.16, (.10, -.06)), neck(-8, 6), body(3), jaw(4), arms(14, 34, 24), tail(-6))), (.87, add(s(-.06), neck(-10, 0), jaw(12))), (.91, add(s(-.04), neck(-10, 0), jaw(2))), (.95, add(s(-.03), neck(-8, 0), jaw(9))), (1, s(-.02))])
            self.put("envenom", 2.2, e, 66, False)
            # "bide": low and patient, eyes on the prey: tips the head to one side and the other, creeps a foot forward, taps the claw, opens the jaws a little
            c = keyed([(0, neck(-8, 4)), (.08, neck(-8, 4, 0, 0, 26)), (.30, neck(-8, 4, 0, 0, 28)), (.36, neck(-10, 6, 2, 4, -24)), (.60, neck(-10, 6, 2, 4, -26)), (.66, neck(6, -4)), (.86, neck(9, -6)), (1, neck(-8, 4))])
            self.put("bide", 4.0, lambda t: add(s(-.24 + .015 * S(2 * t), (.16 + .04 * wave(t, .62, .92), -.14)), body(7), breathe(3 * t), c(t), tail(-4, 14, 2 * t), arms(16 + 3 * S(2 * t), 10, 18, 8), jaw(11 * wave(t, .68, .84)), claw(34 * max(0, S(12 * t)) * (wave(t, .10, .30) + wave(t, .40, .60)), 0)), 80)
    return Sinorn(sp)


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
    """forest: greater coucal (black head, neck, belly and tail with a blue sheen, chestnut back and arms, dark red eye); desert: black-eared wheatear (sand coat, black mask, throat and arms, white tail with a black end);
    tundra: Siberian jay (grey brown coat, dark brown cap, rust red arms, rump and sides of the tail)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HIPV = .76
    RAMP = {("forest", 1): [(18, 19, 26), (28, 29, 40), (39, 41, 56), (52, 55, 73), (70, 74, 94), (112, 116, 136), (160, 164, 180)],
            ("forest", 0): [(38, 35, 36), (54, 49, 49), (70, 63, 61), (88, 79, 75), (108, 98, 91), (148, 136, 124), (186, 174, 158)],
            ("desert", 1): [(120, 86, 56), (164, 122, 80), (190, 147, 100), (208, 170, 122), (222, 192, 148), (236, 216, 182), (246, 235, 212)],
            ("desert", 0): [(108, 86, 66), (142, 115, 88), (162, 134, 104), (179, 152, 122), (195, 171, 143), (214, 196, 172), (230, 217, 198)],
            ("arctic", 1): [(62, 54, 51), (92, 82, 76), (114, 103, 95), (134, 123, 113), (154, 143, 132), (184, 174, 162), (212, 204, 192)],
            ("arctic", 0): [(78, 71, 67), (104, 96, 90), (124, 115, 107), (142, 133, 124), (160, 151, 141), (188, 179, 168), (212, 205, 195)]}
    # crest, eye; feathers of arm and tail, their second colour, bare skin
    X = {("forest", 1): ((30, 30, 42), (158, 44, 34), (36, 38, 54), (150, 74, 36), (62, 58, 64)), ("forest", 0): ((62, 54, 52), (140, 74, 52), (66, 60, 60), (142, 88, 56), (88, 80, 78)),
         ("desert", 1): ((226, 204, 168), (112, 70, 40), (38, 33, 32), (242, 236, 224), (74, 64, 62)), ("desert", 0): ((172, 146, 116), (112, 78, 52), (92, 76, 64), (224, 212, 194), (112, 98, 88)),
         ("arctic", 1): ((66, 52, 46), (96, 66, 46), (104, 96, 92), (184, 94, 44), (70, 64, 66)), ("arctic", 0): ((92, 78, 70), (100, 76, 58), (118, 110, 104), (172, 112, 72), (90, 84, 82))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # light and dark of the face
    FACE = {("forest", 1): ((58, 61, 82), (24, 24, 33)), ("forest", 0): ((134, 116, 98), (56, 50, 50)), ("desert", 1): ((236, 217, 182), (34, 29, 29)), ("desert", 0): ((206, 184, 154), (104, 84, 70)),
            ("arctic", 1): ((176, 164, 150), (62, 49, 44)), ("arctic", 0): ((184, 174, 162), (92, 79, 71))}
    RUST = {("forest", 1): (146, 70, 34), ("forest", 0): (140, 86, 54)}                         # the chestnut mantle of the coucal

    # ---- head
    def crown(self, pale, dark, x, y, z, n, tip):
        if self.v == "forest": return mix(dark, pale, .25 + .6 * tip) if self.male else mix(dark, pale, .55 * tip + .1)
        return mix(pale, self.ramp[2], .15 + .45 * tip) if self.v == "desert" else mix(dark, self.ramp[2], .5 * tip)

    def mask(self, pale, dark, x, y, z, v, n):
        if self.v == "desert":                                                                    # black from the lores over the eye to behind the ear
            up = interp([(-4, .5), (0, 2.2), (6, 3.6), (12, 1.6), (18, .8)], z) + 1.1 * n
            return dark if y < up and z > -3 + 2 * n else pale
        if self.v == "forest": return mix(dark, pale, max(0, min(1, .35 + 1.6 * n))) if self.male else mix(pale, dark, .75 if y > .6 + n else .30 if (math.floor(z * .9) + math.floor(y * .8)) % 3 == 0 else .08)
        cap = interp([(-4, 0), (2, .8), (6, 2.6), (12, 1.8), (18, .6)], z) + 1.2 * n               # brown cap, light grey cheeks and lores
        return dark if y > cap else mix(pale, self.ramp[2], .35 if z < 3 else 0)

    def throat(self, pale, dark, y, z, n):
        if self.v == "desert": return dark
        return mix(dark, pale, .35 + n) if self.v == "forest" and self.male else mix(pale, self.ramp[4], .3)

    # ---- body
    def overlay(self, col, s, v, x, y, z, part, i, j):
        m = self.male; k = 1 if m else .62; R = self.ramp; n = vnoise(x, y, z, 5, 1) - .5; pale, dark = self.FACE[(self.v, int(m))]; W, B, _ = self.EXTRA[(self.v, int(m))]
        if self.v == "forest":
            back = part == "torso" and v > .52 + .20 * n or part == "neck" and s < 17.5 and v > .62 + .2 * n or part == "tail" and z > -9 + 4 * n and v > .5
            if back: c = self.RUST[(self.v, int(m))]; return mul(c, .86 if (i + 2 * (j // 2)) % 5 == 0 else 1.10 if (i + j) % 4 == 0 else 1)
            if not m and part in ("torso", "neck") and v < .5 and (z + .4 * abs((y * 2 % 3) - 1.5)) % 2.1 < .7: return mix(col, R[5], .5)                         # the hen is barred below
            return mix(col, (74, 92, 128), .45 * k) if part == "neck" and (i + 2 * j) % 5 == 0 else col                                                       # blue sheen
        if self.v == "desert":
            if part == "neck": return dark if s > 19.0 + 2.6 * (v - .5) + 2 * n and v < .60 else mix(col, pale, max(0, min(.8, (s - 15) / 5)) if v > .5 else .3)       # black throat
            if part == "tail" and z < -7 + 3 * n: return mix(B, W, .06)
            return mix(col, (206, 138, 78), .40 * k) if part == "torso" and v > .6 and (i + 2 * (j // 2)) % 5 < 2 else col
        if part == "tail" and z > -20 + 4 * n or part == "torso" and z < -1.5 + 3 * n and v > .3: return mul(mix(col, B, .85 * k), .92 if (i + j) % 3 == 0 else 1.03)             # rust red rump
        if part == "neck" and v > .72 + .1 * n: return mix(dark, col, max(0, min(1, (18 - s) / 6)))
        return mix(col, R[5], .4) if v > .4 and (i + 2 * (j // 2)) % 7 == 0 and rnd(i, j, 4) > .5 else col

    def quill(self, c, face, nz, n, t, tail):
        """a feather of arm or tail: n across it, row 0 at its root; the ends are frayed"""
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * c.d); tip = c.d - 1 - row; m = self.male; k = 1 if m else .65; shaft = n == t // 2; q = getattr(c, "n", 0); f = 1.10 if (row + n) % 3 == 0 else 1
        if tip < 2 and not shaft and rnd(n, q, 3 if tail else 9) > .35 + .3 * tip: return None
        if self.v == "forest":
            if not tail: return mul(mix(B, W, .65) if tip < 3 else B, .76 if shaft else f)                                                                        # chestnut arms
            return mix(W, (62, 82, 120), .5 * k) if (row + 2 * n) % 5 == 0 else mul(W, .8 if shaft else f)
        if self.v == "desert":
            if tail: return mul(W, f) if tip < 5 + (n % 2) or q % 6 == 5 and row > 3 else mul(B, .90 if shaft else 1)                                              # white tail, black end
            return mix(W, self.ramp[4], .75) if tip < 1 or n == 0 and row % 3 else mul(W, 1.35 if shaft else f)                                                  # black arms, sandy edges
        if tail: return mul(B, .84 if shaft else f) if n in (0, t - 1) or q < 6 else mul(W, .84 if shaft else f)                                                    # rust red sides
        return mul(mix(B, W, 0 if q < 7 else .55), .82 if shaft else f) if row > 1 else mul(W, f)

    TONE_C = dict(forest=[(0, .8), (.3, 1.2), (.6, 1.8), (1, 2.4)], desert=[(0, 5.4), (.25, 4.6), (.5, 3.6), (.8, 2.7), (1, 2.2)], arctic=[(0, 4.8), (.3, 4.0), (.6, 2.9), (1, 1.9)])

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role
        if bone in ("head", "jaw", "l_lid", "r_lid"): return SH.texel(self, bone, c, face, i, j, rw, rh)
        W, B, skin = self.EXTRA[(self.v, int(self.male))]; pale, dark = self.FACE[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a)
        if r == "remex": return self.quill(c, face, nz, min(c.h - 1, math.floor((1 - ny) * c.h)), c.h, False)
        if r == "rect": return self.quill(c, face, nz, min(c.w - 1, math.floor((nx if x > 0 else 1 - nx) * c.w)), c.w, True)
        if r in ("shin", "foot", "scale", "digit"): return mul(skin, (1.12 if j % 2 else .90) * (.85 if face == "bottom" else 1))
        if r == "arm": return mul(self.RUST[(self.v, int(self.male))], .85) if self.v == "forest" else mul(W, 1.1) if self.v == "desert" else T(2.2, .5)
        if r == "covert":
            base = self.RUST[(self.v, int(self.male))] if self.v == "forest" else mix(W, self.ramp[2], .15) if self.v == "desert" else mix(self.ramp[2], B, min(1, .2 + 1.2 * (1 - nz)))
            return mul(base, .87 if j % 3 == 2 else 1.0 if (i + j) % 2 else 1.09)
        if r == "down" and j == rh - 1 and face not in ("top", "bottom") and rnd(i, 2, sum(map(ord, c.key))) > .45: return None
        if r == "down": return T({"forest": 1.0, "desert": 4.4, "arctic": 3.6}[self.v] - (.8 if i % 2 == 0 else 0) + (.7 if j == rh - 1 else 0), .5)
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
