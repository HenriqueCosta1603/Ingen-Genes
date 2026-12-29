"""InGen Genes, living animal of the rivers - electric eels. Workshop of the fishes: peixe.py; head in enguia_head.py. 48 model pixels = 1 m (2 m long).
Two real kinds: forest = lowland eel (Electrophorus varii, murky water of flood plains: swamps, jungle), desert slot = Volta's eel (E. voltai, clear highland rivers, 860 volts, the strongest living battery, sometimes hunts in packs).
Outline measured on phylopic.org 1f4b4ecb (Andy Wilson, CC0) and c931ef9c (Neil Kelley, CC0), only to take measurements: same depth nearly all along, deepest two thirds of the way back, fin included.
Fact (Wikipedia; de Santana et al. 2019; Catania 2019): no fin on the back, none on the belly, one fin of over 400 rays from behind the throat to the tip of the tail; it swims with that fin, the body nearly stiff, forwards and backwards; round in front, flat behind; no scales; brown to black, throat and belly orange to red; up to 2-2.5 m, 20 kg, males larger;
breathes air: comes up every couple of minutes; active by night; two short pulses make hidden prey twitch, a volley makes it stiff, then it sucks it in; bends into a ring round strong prey, so that head and tail (the two poles) lie on either side of it; leaps out of the water at whoever threatens it and presses its chin on them. Guess: exact shades, spots of the young."""
from peixe import *
import enguia_head as KH
SP, HIP, SCALE, SHADOW, LIKE = "electric_eel", 8.0, 1 / 3, .45, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = 1.0; CUTOUT = (); DIPS = ("walk", "run", "stalk", "idle", "alert", "rest", "sleep", "dive", "rush", "swim", "display", "attack", "eat", "sniff", "call", "drink", "flop", "zap", "coil", "gulp", "lunge", "dead"); MOODS = ("baby",)
SHOW = ("dive", "coil", "lunge", "zap"); LENS, LIFT = 44, .6; CAMS = {}; LIDS = dict(rest=((0, 1), (1, 1)), sleep=((0, 1), (1, 1)))
LABEL = dict(forest="do pântano (E. varii)", desert="de Volta, dos rios (860 volts)", dive="nada com a nadadeira de baixo", coil="fecha o círculo na presa", lunge="salta e encosta o queixo", zap="descarga")
INFO = dict(guide="forest", egg=(0x3E3A33, 0xD9792F), drops=[("minecraft:cod", 0, 2)], pt="Enguia-elétrica", en="Electric Eel")
TR = [(14, 4.1, -4.2, 3.9), (5, 4.6, -4.6, 4.3), (-6, 4.8, -4.7, 4.3)]
TA = [(-5, 4.8, -4.7, 4.3), (-17, 4.9, -4.7, 4.1), (-29, 4.8, -4.6, 3.8), (-41, 4.4, -4.3, 3.3), (-53, 3.6, -3.8, 2.6), (-63, 2.5, -3.0, 1.8), (-70, 1.3, -2.0, 1.0)]
up = lambda P: sorted(P)
FINZ = [(3, -5), *[(a - k * (a - b) / 2, a - (k + 1) * (a - b) / 2) for (a, *_), (b, *_) in zip(TA, TA[1:]) for k in range(2)]]; NF = len(FINZ)          # one flap of the long fin after the other
low = lambda z: interp([(p[0], p[2]) for p in sorted(TA + TR[:2])], z)


def build(hip=HIP):
    m = D.Model(SP, 1.0, shadow=SHADOW)
    def apart(cubes):
        for c in cubes: c.inflate -= {"b": .02, "l": .07, "r": .07, "bl": .13, "br": .13}.get(c.key.split("_")[-1], 0)
        return cubes
    T = lambda key, P, o=(0, 0): apart(stagger(__import__("niger_head").tube(key, up(P), "torso", o, diag=2, wt=.5, wb=.55, hs=.55, o=(.5, .5)), key, .16, int(key[-1]) * .03 if key[-1].isdigit() else -.05))
    m.add("body", None, (0, hip, 0), (0, 0, 0), T("tr", TR)); KH.add(m, "body", (0, 0, KH.AT))
    for s, k in (("l", 1), ("r", -1)):
        q = [box("pec0", (6, 1, 3), (2.6, 0, .4), (0, 24, 0), "pec"), box("pec1", (6, 1, 3), (2.4, 0, -1.8), (0, 38, 0), "pec", -.1), box("pec2", (3, 1, 2), (1.2, 0, -3.4), (0, 60, 0), "pec", -.2)]
        m.add(f"{s}_fin", "body", (3.7 * k, -1.6, 10.6), (0, 0, 34 * k), q if k > 0 else mirror(q))
    p, z0 = "body", 0; at = {}
    for i in range(6):
        z = TA[i][0]; m.add(f"tail_{i + 1}", p, (0, 0, z - z0), (0, 0, 0), T(f"ta{i}", [TA[i], TA[i + 1]], (z, 0))); p, z0 = f"tail_{i + 1}", z; at[i] = p
    for n, (a, b) in enumerate(FINZ):
        i = (n - 1) // 2; par, zp = ("body", 0) if n == 0 else (at[i], TA[i][0]); zm = (a + b) / 2; y = low(zm) + .5; h = 5 if 0 < n < NF - 2 else 4; l = round(a - b) + 1
        m.add(f"af_{n}", par, (0, y, zm - zp), (0, 0, 0), [box(f"af{n}", (1, h, l), (0, -h / 2 + .4, 0), (math.degrees(math.atan2(low(b) - low(a), a - b)) * 1.0, 0, 0), "fin", -.09 * (n % 2))])
    return m


def fit():
    m = build(); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Eel(sp, fit()[0])


class Eel(Fish):
    AMP, LAG, NOD = (2, 3, 4, 5, 7, 8), .10, .8
    def fan(k, t, a=26, n=1, lag=.17, fold=0): return {f"af_{i}": [0, 0, fold + a * (.55 + .45 * min(1, i / 3)) * S(n * t - lag * i)] for i in range(NF)}
    def ring(k, q): return {"head": [0, 26 * q, 0], "body": [0, 12 * q, 0], **{f"tail_{i + 1}": [0, -g * q, 0] for i, g in enumerate((46, 62, 48, 26, 20, 18))}}
    def arc(k, q): return {f"tail_{i + 1}": [g * q, 0, 0] for i, g in enumerate((8, 12, 14, 14, 10, 8))}

    def clips(k):
        cruise = lambda t, a=1: add(k.wave(t, a), k.fan(t, n=2), k.fins(4 * S(t), 6 * S(t)))
        for n, T, a in (("dive", 1.6, 1.0), ("walk", 1.6, 1.0), ("swim", 1.6, 1.0), ("stalk", 2.4, .6), ("idle", 3.2, .45), ("drink", 3.2, .45)): k.put(n, T, lambda t, a=a: add(cruise(t, a), {"jaw": [2 + 1.5 * S(t), 0, 0]}), 24)
        for n in ("rush", "run"): k.put(n, .6, lambda t: add(k.wave(t, 3.0), k.fan(t, 30, 2), k.fins(0, 40)), 24)
        # asleep on the ground, a little bent, the fin laid over
        for n, T in (("rest", 5.0), ("sleep", 5.0)): k.put(n, T, lambda t: add({"root@pos": [0, -2.6, 0], "jaw": [2 + 2 * S(t), 0, 0]}, {f"tail_{i + 1}": [0, g, 0] for i, g in enumerate((14, 20, 8, -16, -26, -22))}, k.fan(t, 3, fold=62), k.fins(-14 + 2 * S(t))), 20)
        k.put("alert", 2.4, lambda t: add(cruise(t, .5), {"head": [-8, 4 * S(t), 0]}), 24)
        k.put("sniff", 2.8, lambda t: add(k.fan(t, 20, 3), k.wave(t, .6), {"head": [10, 13 * S(t), 0], "body": [4, 4 * S(t), 0]}, k.arc(-.3)), 28)       # feels with weak pulses along the ground
        k.put("display", 2.0, lambda t: add(k.fan(t, 14, 3), k.wave(t, 2.0), {"body": [-10, 0, 0], "head": [-14, 0, 0], "jaw": [16, 0, 0]}, k.arc(.7), k.fins(-10)), 32)
        # discharge: the whole animal stiff, a fast shiver
        k.put("zap", .5, lambda t: add(k.fan(t, 9, 3), {"head": [-6, 0, 0], "jaw": [5, 0, 0], "body": [0, 0, 1.6 * S(4 * t)]}, {f"tail_{i + 1}": [0, 2.2 * S(4 * t + i * .5), 0] for i in range(6)}, k.fins(-16, -10)), 32)
        # ring: tail bent round to the head, the prey between the poles
        k.put("coil", 1.2, lambda t: add(k.ring(1 + .03 * S(3 * t)), k.fan(t, 10, 3), {"jaw": [13 + 4 * S(3 * t), 0, 0], "head": [-5 + 3 * S(3 * t), 0, 0], "body": [0, 0, 1.5 * S(6 * t)]}), 36)
        q = lambda t: ez(t, 0, .34) * (1 - ez(t, .40, .52))
        k.put("attack", .7, lambda t: add(cruise(t, .5), {"head": [-12 * q(t), 0, 0], "jaw": [34 * q(t), 0, 0], "root@pos": [0, 0, 2.5 * q(t)]}), 28, False); k.hit = .25
        k.put("call", 1.0, lambda t: add(cruise(t, .5), {"jaw": [16 * S(t / 2), 0, 0], "head": [-8 * S(t / 2), 0, 0]}), 20, False)
        k.put("eat", 1.2, lambda t: add(cruise(t, .4), {"jaw": [9 + 9 * S(2 * t), 0, 0], "head": [-4 + 3 * S(2 * t + .2), 0, 0]}), 24)
        # takes a breath: nose through the surface, tail hanging
        g = lambda t: ez(t, .10, .30) * (1 - ez(t, .62, .85))
        k.put("gulp", 2.0, lambda t: add(k.fan(t, 20, 3), {"body": [-34, 0, 0], "head": [-10 - 8 * g(t), 0, 0], "jaw": [4 + 22 * g(t), 0, 0]}, k.arc(.75), k.wave(t, .5)), 32)
        # leaps: upright, chin pressed on the enemy, tail in the water
        k.put("lunge", .7, lambda t: add({"body": [-74, 0, 0], "head": [38, 0, 0], "jaw": [4, 0, 0], "root@pos": [0, 5, 0]}, {f"tail_{i + 1}": [v, 3 * S(2 * t + i * .3), 0] for i, v in enumerate((3, 5, 8, 10, 12, 12))}, k.fan(t, 16, 2), k.fins(-10, 20)), 24)
        k.put("flop", .9, lambda t: add(k.bend(24 * S(t)), {f"tail_{i + 1}": [0, 10 * S(t - i * .13), 0] for i in range(6)}, {"body": [0, 0, 14 * S(t + .2)], "root@pos": [0, -2.4, 0], "jaw": [10 + 8 * S(2 * t), 0, 0]}, k.fan(t, 6, fold=50)), 30)


def dead(k):
    k.put("dead", 1.0, lambda t: add({"body": [0, 0, 88], "root@pos": [0, -3.6, 0], "jaw": [14, 0, 0]}, {f"tail_{i + 1}": [0, g, 0] for i, g in enumerate((6, 10, 4, -8, -12, -10))}, k.fan(t, 0, fold=-6)), 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP; mood = None
    RAMP = {**{("forest", s): [(30, 27, 26), (41, 37, 34), (53, 48, 43), (66, 60, 52), (81, 73, 62), (98, 88, 74), (122, 110, 92)] for s in (0, 1)},
            **{("desert", s): [(44, 41, 35), (60, 56, 46), (78, 72, 58), (96, 89, 71), (114, 105, 84), (135, 124, 99), (162, 149, 120)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (10, 10, 12)))
    THROAT = dict(forest=(222, 112, 44), desert=(232, 158, 70))

    def sexed(self, c): return super().sexed(c) or c.key.startswith("va_") and self.v != "forest" or c.key.startswith("vo_") and self.v != "desert"

    def hide(self, x, y, z, nr, c, face, i, j, n, head=False):
        w = self.v == "forest"; u = y - HIP; a = vnoise(x, y, z, 5, 3); b = vnoise(x, y, z, 2.6, 9); baby = self.mood == "baby"
        # throat and breast glow, further back the belly only keeps a dull tint of it
        edge = interp([(-70, -9), (-34, -5.2), (-14, -3.2), (4, -1.8), (13, -1.1), (22, -.9), (27, .2)], z) + 1.5 * (a - .5) * 2
        if u < edge:
            t = min(1, (edge - u) / 1.2); g = interp([(-40, .35), (-12, .7), (4, 1.0), (30, 1.0)], z); col = mix(self.ramp[2], mul(self.THROAT[self.v], .92 + .14 * n), g * (.55 + .45 * t))
            return mix(col, self.ramp[1], .5) if b > .74 else col                                                                      # dark freckles run down into it
        if not head and 12.4 < z + .4 * u < 13.4 and -3 < u < 2 and abs(nr[0]) > .5: return mul(self.ramp[0], .7)                          # gill slit before the breast fin
        if head and abs(nr[0]) + nr[1] > .4 and (int(z * 2) * 7 + int(u * 2) * 5 + int(abs(x) * 2) * 3) % 19 == 0: return mul(self.ramp[5], 1.05)    # pits of the electric sense
        if not head and abs(nr[0]) > .6 and .4 < u - .02 * z < 1.5 and int(z + 200) % 4 == 0: return self.ramp[6]                               # side line: a pale dot, a gap
        t = interp([(-4, 3.6), (0, 2.9), (3, 2.0), (5, 1.4)], u) + (a - .5) * 1.8
        if not w and -2.6 < u < -.6 + a and abs(nr[0]) > .5 and not head: return mix(self.tone(5, c, face, i, j, x, y, z, .4), self.THROAT["desert"], .22)      # clear band below the side line
        if baby and b > .60: return mix(self.ramp[5], (206, 170, 84), .55)
        if not w and b > .80: return self.ramp[5]
        return self.tone(t + (.5 if baby else 0), c, face, i, j, x, y, z, .7)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if bone in ("head", "jaw", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        _, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r in ("fin", "pec"):
            edge = r == "fin" and face in ("east", "west") and j >= rh - 1 or face == "bottom" and r == "fin"
            ray = (i % 2 == 0) if r == "fin" else (j % 2 == 0); base = mix(self.ramp[2], self.THROAT[self.v], .30 if r == "fin" else .16)
            return mix(self.ramp[5], self.THROAT[self.v], .45) if edge else mul(base, .92 if ray else 1.12)
        return self.hide(x, y, z, nr, c, face, i, j, n)
