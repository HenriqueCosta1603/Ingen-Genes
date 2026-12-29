"""InGen Genes, living animal of the open sea - sharks. Workshop of the fishes: peixe.py; head in tubarao_head.py. 32 model pixels = 1 m (4.5 m long).
Two real kinds: forest = great white shark (Carcharodon carcharias, mild and cool seas), desert = tiger shark (Galeocerdo cuvier, warm seas).
Outline measured on phylopic.org 545d45f0 (Steven Traver, CC0) and f9d9e345 (public domain), only to take measurements: deepest a third of the way back (19 % of the length), dorsal fin right behind the breast fins, tail a crescent on the white, the upper lobe twice the lower on the tiger.
Fact (Wikipedia; Florida Museum): white 4-4.8 m, 680-1100 kg, females larger, keel on each side of the tail stalk, warm blooded, ambush from below, leaps right out of the water; tiger commonly 3.25-4.25 m, 385-635 kg, bars that fade with age, ridge between the dorsal fins, blunt snout,
hunts by night, ambush and short bursts. Both bear live young (white 2-14, tiger 10-82). A shark turned on its back goes limp (tonic immobility). Teeth stand in rows and move forward all life long. Guess: exact shades."""
from peixe import *
import tubarao_head as KH
SP, HIP, SCALE, SHADOW, LIKE = "shark", 15.0, .5, .9, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = 1.0; CUTOUT = ("teeth", "lteeth"); DIPS = ("walk", "run", "stalk", "idle", "alert", "rest", "sleep", "dive", "rush", "swim", "display", "attack", "eat", "sniff", "call", "drink", "flop", "tonic", "dead"); MOODS = ("baby",)
SHOW = ("dive", "rush", "attack", "display"); LENS, LIFT = 44, .6; CAMS = {}
LABEL = dict(forest="branco, dos mares frios", desert="tigre, dos mares quentes", dive="nada", rush="dispara de baixo", attack="morde", display="ameaça de costas arqueadas")
INFO = dict(guide="forest", egg=(0x59636E, 0xEDEEEA), drops=[("minecraft:cod", 0, 2)], pt="Tubarão", en="Shark")
#      z, top, bottom, half width
TR = [(39, 11.0, -10.2, 9.8), (26, 12.6, -13.0, 11.0), (10, 13.4, -14.2, 11.4), (-7, 11.4, -12.4, 9.8)]
TA = [(-5, 11.6, -12.6, 9.9), (-22, 9.0, -8.6, 7.4), (-39, 5.6, -5.6, 4.6), (-52, 2.7, -3.3, 2.5), (-58, 1.9, -2.7, 1.7)]
up = lambda P: [(z, t, b, w) for z, t, b, w in sorted(P)]


def build(hip=HIP):
    m = D.Model(SP, 1.0, shadow=SHADOW); T = lambda key, P, o=(0, 0): tube_(key, up(P), o)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*T("tr", TR), *fin("dor", (12, 12.0), (-3.6, 30.0), (-7.0, 11.0), 3, 2, sink=3, hollow=.85), box("dorfree", (1, 2, 5), (0, 12.2, -8.4), (0, 0, 0), "fin")])
    KH.add(m, "body", (0, 0, KH.AT))
    for s, k in (("l", 1), ("r", -1)):
        q = fin("pec", (1.5, -2), (-17.0, 25.0), (-13.0, 1.0), 3, 2, plane="flat", hollow=.8, sink=2); q = q if k > 0 else mirror(q)
        m.add(f"{s}_fin", "body", (8.6 * k, -8.6, 24.0), (0, 0, 24 * k), q)
    p = "body"; o0 = (0, 0)
    for i in range(4):
        z = TA[i][0]; at = (0, 0, z - o0[0]); o = (z, 0); lean = lambda y: y
        cubes = tube_(f"ta{i}", up([TA[i], TA[i + 1]]) if i < 3 else up([(z + .5, *TA[3][1:]), TA[4]]), o)
        if i == 1: cubes += [box(f"pm_cl{s}", (2, 2, 10), (2.6 * s, -8.0, -9.4), (6, 0, 0), "clasper") for s in (1, -1)]
        if i == 2: cubes += [*fin("d2", (-1.0, 5.0), (-6.4, 9.0), (-5.0, 4.0), 3, 1, sink=1), *fin("an", (-2.0, -5.0), (-7.6, -9.4), (-6.0, -4.0), 3, 1, sink=1)]
        if i == 3:
            cubes += [*fin("gw_up", (-1.0, .6), (-28.0, 19.6), (-15.0, -1.0), 3, 2, sink=2, hollow=.62), *fin("gw_lo", (-1.0, -1.6), (-22.6, -18.4), (-14.6, .6), 3, 2, sink=2, hollow=.62, inflate=-.2),
                      *fin("ti_up", (-1.0, .6), (-37.0, 18.6), (-12.0, -2.0), 4, 2, sink=2, hollow=.5), box("ti_notch", (1, 5, 5), (0, 14.4, -34.6), (28, 0, 0), "fin"), *fin("ti_lo", (-1.0, -1.6), (-15.6, -15.0), (-11.0, .4), 4, 2, sink=2, hollow=.45, inflate=-.2),
                      *pair("gw_keel", (3, 1, 9), (2.0, -.4, -3.0), (0, 8, 0), "keel")]
        m.add(f"tail_{i + 1}", p, at, (0, 0, 0), cubes); p, o0 = f"tail_{i + 1}", (z, 0)
    for s, k in (("l", 1), ("r", -1)):
        q = fin("pel", (1, -1), (-6.0, 8.0), (-7.0, 0), 3, 1, plane="flat", sink=1); q = q if k > 0 else mirror(q)
        m.add(f"{s}_pel", "tail_1", (4.6 * k, -7.4, -14.0), (0, 0, 34 * k), q)
    return m


def tube_(key, P, o=(0, 0)):
    from niger_head import tube
    return stagger(tube(key, P, "torso", o, diag=3, wt=.5, wb=.62, hs=.5, o=(.8, .8)), key, .07, int(key[-1]) * .05 if key[-1].isdigit() else -.06)


def fit():
    m = build(); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Shark(sp, fit()[0])


class Shark(Fish):
    def clips(k):
        gums = lambda q: {"upjaw@pos": [0, -1.5 * q, 0]}; bite = lambda q, h=1: {"head": [-24 * q * h, 0, 0], "jaw": [40 * q, 0, 0], **gums(q)}
        swim = lambda t, a=1: add(k.wave(t, a), k.fins(2 * S(t + .2)), {"body": [0, 0, 1.2 * S(t)]})
        for n, T, a in (("dive", 1.7, 1.0), ("walk", 1.7, 1.0), ("swim", 1.7, 1.0), ("stalk", 2.6, .7), ("idle", 3.2, .55), ("sleep", 4.0, .5), ("drink", 3.2, .55)): k.put(n, T, lambda t, a=a: add(swim(t, a), {"jaw": [3 + 2 * S(t), 0, 0]}), 28)
        k.put("rush", .55, lambda t: add(k.wave(t, 1.55), k.fins(-8, 14)), 24); k.put("run", .55, lambda t: add(k.wave(t, 1.55), k.fins(-8, 14)), 24)
        k.put("alert", 3.0, lambda t: add(swim(t, .6), {"head": [-5, 6 * S(t), 0]}, k.fins(-4)), 32)
        k.put("sniff", 3.0, lambda t: add(k.wave(t, .7), {"head": [3, 11 * S(t), 0], "jaw": [5, 0, 0]}), 32)
        # threat: back hunched, snout up, breast fins pressed down, a stiff exaggerated beat
        k.put("display", 2.2, lambda t: add(k.wave(t, 1.25), {"body": [-6, 0, 5 * S(t)], "head": [-14, 0, 0], "jaw": [16 + 3 * S(2 * t), 0, 0], "tail_1": [6, 0, 0], "tail_2": [8, 0, 0], "tail_3": [6, 0, 0]}, k.fins(-26, -6)), 40)
        q = lambda t: ez(t, 0, .30) * (1 - ez(t, .36, .46)); sh = lambda t: ez(t, .44, .52) * (1 - ez(t, .84, 1))
        k.put("attack", 1.0, lambda t: add(bite(q(t)), {"jaw": [9 * sh(t), 0, 0], "head": [-4 * sh(t), 20 * sh(t) * S(3 * t), 0], "body": [0, -8 * sh(t) * S(3 * t), 0]}, gums(.4 * sh(t)), k.wave(t, .9, 2), k.fins(-10 * q(t))), 40, False); k.hit = .40
        k.put("call", 1.0, lambda t: add(bite(.55 * S(t / 2)), k.wave(t, .7)), 24, False)
        # saws its bite off with the whole forepart
        k.put("eat", 2.4, lambda t: add(k.wave(t, .6, 3), {"head": [-8 + 6 * S(3 * t + .2), 17 * S(3 * t), 0], "body": [0, -7 * S(3 * t), 6 * S(3 * t)], "jaw": [16 + 12 * S(3 * t + .3), 0, 0]}, gums(.6), k.fins(-8)), 60)
        # on its back, limp
        lay = lambda t: add({"body": [0, 0, 180], "root@pos": [0, S(t), 0], "jaw": [7 + 2 * S(t), 0, 0]}, k.fins(8 + 3 * S(t)), k.wave(t, .18))
        k.put("tonic", 5.0, lay, 32); k.put("rest", 5.0, lay, 32)
        # stranded: beats about
        k.put("flop", 1.1, lambda t: add(k.bend(20 * S(t)), {"body": [0, 0, 9 * S(t + .2)], "tail_4": [0, 16 * S(t - .2), 0], "jaw": [9 + 7 * S(2 * t), 0, 0]}, k.fins(16)), 30)


def dead(k):
    k.put("dead", 1.0, lambda t: add(k.bend(9), {"body": [0, 0, 100], "root@pos": [0, -4.5, 0], "jaw": [16, 0, 0]}, k.fins(10)), 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP; mood = None
    RAMP = {**{("forest", s): [(44, 51, 60), (57, 65, 75), (71, 80, 90), (86, 95, 105), (103, 112, 121), (128, 136, 143), (160, 166, 170)] for s in (0, 1)},
            **{("desert", s): [(44, 52, 48), (60, 70, 64), (78, 90, 82), (97, 109, 99), (117, 128, 115), (143, 151, 135), (174, 178, 160)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (10, 10, 12)))
    BELLY = dict(forest=(238, 239, 235), desert=(230, 226, 206))

    def sexed(self, c): return super().sexed(c) or c.key.startswith("gw_") and self.v != "forest" or c.key.startswith("ti_") and self.v != "desert"

    def hide(self, x, y, z, nr, c, face, i, j, n):
        """x, y, z in the world of the standing model; y = HIP is the middle line"""
        w = self.v == "forest"; u = y - HIP; a = vnoise(x, y, z, 5, 3); white = mul(self.BELLY[self.v], .95 + .06 * n - (.05 if nr[1] < -.7 and not w else 0))
        side = interp([(-58, .2), (-30, -.6), (-5, -3.0), (22, -2.6), (36, -1.0), (48, -2.2), (54, -.4), (63, 1.4)], z) + (1.6 if w else 2.2) * (a - .5) * 2 + .9 * math.sin(z * .45) * (1 if w else 0)
        if 25.5 < z < 38 and -7.5 < u < 5.2 - .22 * (38 - z) and abs(nr[0]) > .5 and (z - 25.8) % 2.5 < .85: return mul(self.ramp[0], .72)               # five gill slits
        if u < side - (0 if w else 1.4): return white
        t = interp([(-3, 3.9), (3, 3.2), (9, 2.4), (13, 1.8)], u) + (a - .5) * 1.4
        if w: return self.tone(t, c, face, i, j, x, y, z, .5)
        if u < side + .8: return mix(self.tone(5, c, face, i, j, x, y, z, .5), white, .45)                                                                   # the tiger fades into its belly
        s = z + 2.2 * math.sin(u * .55 + z * .2) + 1.6 * (vnoise(x, y, z, 4, 8) - .5); per = 8.6; d = abs((s / per) % 1 - .5) * 2; baby = self.mood == "baby"
        wide = (.46 if baby else .36) - .02 * max(0, 6 - u) * (z < 38)
        if z < 40 and d < wide and u > side + (0 if baby else 1.4) and (baby or a > .2): return mul(self.ramp[0], .86 if baby else 1.0) if baby or (i + j) % 3 else self.ramp[1]
        if baby and rnd(int(z), int(u), 5) > .9: return self.ramp[0]
        return self.tone(t + (.7 if baby else .3), c, face, i, j, x, y, z, .6)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if bone in ("head", "jaw", "upjaw", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        _, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); w = self.v == "forest"
        if r == "clasper": return mul(self.BELLY[self.v], .86 + .08 * n)
        if r == "keel": return self.ramp[2]
        if r == "fin":
            if bone in ("l_fin", "r_fin", "l_pel", "r_pel"):
                far = abs(q[0]) / (25 if bone.endswith("fin") else 8); under = nr[1] < -.2
                if under: return mul(self.ramp[0], .7) if w and bone.endswith("fin") and far > .80 + .06 * n else mul(self.BELLY[self.v], .92 + .06 * n)
                return self.tone(2.4 + .8 * (1 - far), c, face, i, j, x, y, z, .5)
            if bone == "tail_4" and not w and (z + 80) % 9 < 3.4 and y > HIP: return self.ramp[1]
            return self.tone(2.2 + (1.0 if y < HIP else 0), c, face, i, j, x, y, z, .5)
        return self.hide(x, y, z, nr, c, face, i, j, n)
