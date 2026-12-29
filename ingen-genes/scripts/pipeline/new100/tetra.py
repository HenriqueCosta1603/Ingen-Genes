"""InGen Genes, living animal of caves - the Mexican tetra, blind in the dark and with eyes in the river. Workshop of the fishes: peixe.py; head in tetra_head.py. Drawn about four times life size (48 cm instead of 12).
One species, two real forms that can still breed with each other (Astyanax mexicanus): forest = blind cavefish (Pachon cave, Tamaulipas), desert slot = river form (Rio Grande to eastern Mexico).
Outline measured on phylopic.org 69b71d14 (Fidji Berio, CC0) and 56971d2a (Ingo Braasch, CC0), only to take measurements: deepest a third of the way back (30 % of the length), back fin in the middle, a small fat fin behind it, long anal fin, forked tail.
Fact (Wikipedia; Yoshizawa et al. 2015, PMC4364459): both 12 cm; cave form without colour, pinkish white, no eyes; swims day and night and hardly sleeps, comes to whatever stirs the water, feeds with the head down at half the angle of its kin in the river; does not school. River form silver with a dark smudge behind the gills and a black band into the tail, yellowish to reddish fins, in schools. Guess: exact shades."""
from peixe import *
import tetra_head as KH
SP, HIP, SCALE, SHADOW, LIKE = "cavefish", 13.0, .12, .16, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = .8; CUTOUT = ("fin", "pec"); DIPS = ("walk", "run", "stalk", "idle", "alert", "rest", "sleep", "dive", "rush", "swim", "display", "attack", "eat", "sniff", "call", "drink", "flop", "gulp", "dead"); MOODS = ("baby",)
SHOW = ("dive", "rush", "sniff", "attack"); LENS, LIFT = 44, .8; CAMS = {}
LABEL = dict(forest="cego das cavernas", desert="do rio (enxerga)", dive="nada sem parar", rush="dispara", sniff="come do fundo, inclinado", attack="morde")
INFO = dict(guide="forest", egg=(0xF0C8BE, 0xD8786E), drops=[("minecraft:bone_meal", 0, 1)], pt="Peixe-cego-das-cavernas", en="Blind Cavefish")
TR = [(14.5, 7.7, -6.6, 4.0), (9.4, 9.6, -8.3, 4.5), (3, 10.0, -9.2, 4.6)]
TA = [(4, 9.95, -9.15, 4.6), (-6, 9.0, -8.4, 4.0), (-13, 7.2, -5.9, 3.0), (-20, 5.2, -3.1, 1.9), (-25, 4.4, -2.6, 1.1)]
up = lambda P: sorted(P)


def build(hip=HIP):
    def apart(cubes):
        for c in cubes: c.inflate -= {"b": .03, "l": .08, "r": .08, "bl": .15, "br": .15}.get(c.key.split("_")[-1], 0) + (.05 if c.key.startswith("pf_be") else 0) + (.02 if c.key.startswith("ta00") else 0)
        return cubes
    m = D.Model(SP, 1.0, shadow=SHADOW); T = lambda key, P, o=(0, 0): apart(fine(stagger(__import__("niger_head").tube(key, [tuple(v * 2 for v in p) for p in up(P)], "torso", (o[0] * 2, 0), diag=2, wt=.40, wb=.4, hs=.55, o=(.9, .9)), key, .12, int(key[-1]) * .04 if key[-1].isdigit() else -.05), 2))
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*T("tr", TR), *T("pf_be", [(13, -3, -7.4, 3.9), (6, -3, -10.2, 4.7), (-1, -3, -9.0, 4.3)])]); KH.add(m, "body", (0, 0, KH.AT))
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_fin", "body", (4.1 * k, -4.6, 11.2), (0, 0, 0), [box("pec", (1, 5, 9), (0, -.6, -4.4), (-14, 0, 0), "pec")])
        m.add(f"{s}_pel", "body", (2.0 * k, -8.2, -.5), (0, 0, 0), [box("pel", (1, 6, 7), (0, -1.8, -2.6), (-32, 0, 0), "pec")])
    m.add("tail_1", "body", (0, 0, 2), (0, 0, 0), T("ta0", [TA[0], TA[1]], (2, 0)) + T("ta1", [TA[1], TA[2]], (2, 0)))
    m.add("dorsal", "tail_1", (0, 9.0, -3.5), (0, 0, 0), [box("dor", (1, 10, 12), (0, 2.4, -4.6), (10, 0, 0), "fin")]); m.add("anal", "tail_1", (0, -6.6, -11.0), (0, 0, 0), [box("ana", (1, 9, 15), (0, -1.0, -5.6), (-24, 0, 0), "fin")])
    m.add("tail_2", "tail_1", (0, 0, -15), (0, 0, 0), T("ta2", [TA[2], TA[3]], (-13, 0)) + [box("adi", (1, 4, 4), (0, 6.0, -6.6), (18, 0, 0), "fin")]); m.add("tail_3", "tail_2", (0, 0, -7), (0, 0, 0), [*T("ta3", [TA[3], TA[4]], (-20, 0)), box("cau", (1, 19, 16), (0, .6, -10.4), (0, 0, 0), "fin")])
    return m


def fit():
    m = build(); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Tetra(sp, fit()[0])


class Tetra(Fish):
    AMP, LAG, NOD = (5, 10, 19), .13, 1.8
    def oar(k, t, n=2, a=20): return {"l_fin": [0, -28 - a * S(n * t), 0], "r_fin": [0, 28 + a * S(n * t + .5), 0], "l_pel": [0, -8 - 4 * S(t), 0], "r_pel": [0, 8 + 4 * S(t), 0]}
    def soft(k, t, a=6): return {"dorsal": [0, a * S(t - .15), 0], "anal": [0, a * S(t - .2), 0]}

    def clips(k):
        swim = lambda t, a=1, n=1, o=2: add(k.wave(t, a, n), k.soft(t), k.oar(t, o))
        for n, T in (("dive", .8), ("walk", .8), ("swim", .8)): k.put(n, T, lambda t: add(k.wave(t, 1.0, 1), k.soft(t), k.oar(t, 1, 16)), 24)
        for n in ("rush", "run"): k.put(n, .26, lambda t: add(k.wave(t, 1.9), k.soft(t, 9), {"l_fin": [0, -4, 0], "r_fin": [0, 4, 0]}), 16)
        for n, T in (("idle", 2.0), ("stalk", 1.6), ("drink", 2.0)): k.put(n, T, lambda t: add(swim(t, .4, 2, 6), {"body": [2 * S(t), 0, 0], "jaw": [5 + 5 * S(4 * t), 0, 0]}), 48)
        for n in ("rest", "sleep"): k.put(n, 4.0, lambda t: add(k.wave(t, .18), k.oar(t, 2, 6), {"body": [7 + 1.5 * S(t), 0, 0], "jaw": [3 + 3 * S(4 * t), 0, 0]}), 32)
        k.put("alert", 1.6, lambda t: add(swim(t, .3, 2, 8), {"dorsal": [-12, 0, 0], "body": [-4, 0, 0]}), 40)
        # head down at 45 degrees, along the ground with the wide lower jaw
        k.put("sniff", 1.8, lambda t: add(swim(t, .5, 3, 6), {"body": [45 + 5 * S(3 * t), 0, 0], "jaw": [14 + 12 * S(6 * t), 0, 0], "root@pos": [0, 1.2 * S(3 * t), 0]}), 48)
        k.put("display", 1.0, lambda t: add(k.wave(t, .8, 8), k.oar(t, 6, 12), {"dorsal": [-15, 0, 0], "anal": [15, 0, 0], "body": [0, 0, 13 * S(t)]}), 64)
        q = lambda t: ez(t, .06, .30) * (1 - ez(t, .42, .72))
        k.put("attack", .4, lambda t: add(swim(t, 1.2, 2), {"jaw": [32 * q(t), 0, 0], "head": [-8 * q(t), 0, 0], "root@pos": [0, 0, 3 * q(t)]}), 24, False); k.hit = .15
        k.put("call", .8, lambda t: add(swim(t, .5, 2), {"jaw": [16 * S(t / 2), 0, 0]}), 20, False)
        k.put("eat", .9, lambda t: add(swim(t, .5, 2), {"body": [14 * S(2 * t), 0, 0], "jaw": [13 + 13 * S(6 * t), 0, 0], "root@pos": [0, 0, 1.6 * S(2 * t + .2)]}), 36)
        k.put("flop", .5, lambda t: add(k.bend(30 * S(t)), {"body": [0, 0, 82 + 14 * S(t + .2)], "root@pos": [0, -5 + 2 * abs(S(t)), 0], "jaw": [14 + 12 * S(2 * t), 0, 0]}, k.oar(t, 3)), 30)


def dead(k):
    k.put("dead", 1.0, lambda t: add(k.bend(6), {"body": [0, 0, 92], "root@pos": [0, -8, 0], "jaw": [18, 0, 0], "l_fin": [0, -30, 0], "r_fin": [0, 8, 0]}), 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP; mood = None
    RAMP = {**{("forest", s): [(120, 62, 66), (168, 96, 96), (206, 136, 130), (228, 170, 160), (242, 200, 190), (250, 222, 212), (255, 240, 232)] for s in (0, 1)},
            **{("desert", s): [(26, 30, 32), (48, 56, 52), (78, 90, 76), (112, 126, 104), (150, 162, 146), (194, 202, 194), (230, 234, 228)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (10, 10, 12))); FIN = dict(forest=(248, 206, 196), desert=(226, 176, 92))

    def sexed(self, c): return super().sexed(c) or c.key.startswith("eye") and self.v == "forest" or c.key.startswith("beye") and not (self.v == "forest" and self.mood == "baby")

    def hide(self, x, y, z, nr, c, face, i, j, n, head=False):
        cave = self.v == "forest"; u = y - HIP; a = vnoise(x, y, z, 6, 3); b = vnoise(x, y, z, 2.2, 7); baby = self.mood == "baby"
        # scales: rows of half circles, each with a light rim
        scale = (int(z * .5 + 60) + int(u * .5 + 60)) % 2; rim = (z * .5 + 60) % 1 < .5 and scale
        if cave:
            if head:
                e = ((z - KH.AT - 6.6) / 2.6) ** 2 + (u / 2.6) ** 2                                                                                 # where the eye would be: a shallow dent, skin over it
                if e < 1 and abs(x) > 2: return mul(self.ramp[2 if e < .4 else 3], .96 + .08 * n)
                if 13.2 < z < 17.6 and -4.6 < u < 2.6 and abs(x) > 2: return mix((214, 84, 88), self.ramp[3], .30 + .4 * a)                            # gills show red through the cover
                if u > 2 and rnd(int(z), int(u), 5) > .86 or abs(u + 2.6) < .6 and int(z) % 2 == 0: return self.ramp[6]                               # sense organs, pale dots
                if z > 23: return self.ramp[3]
                return mul(self.ramp[4], .95 + .08 * n)
            if u < -3 and z > 1 and not baby: return mix((236, 164, 158), self.ramp[5], .35 + .4 * a)                                                # belly, the guts shine through
            if baby and -6 < u < -1 and 0 < z < 10: return (244, 190, 120)                                                                           # yolk
            line = abs(u - interp([(-25, .8), (4, 1.0), (14, 2.4)], z)) < .5                                                                       # side line
            if line and int(z) % 2 == 0: return self.ramp[3]
            k = 5 if rim else 4
            if u > 6.4 - .1 * abs(z): k = 4
            return mul(mix(self.ramp[k], (240, 216, 236), .25 * b), .94 + .08 * n)
        back = interp([(-25, 2.4), (-13, 3.8), (4, 5.6), (14, 4.2), (25, 1.2)], z)
        if head:
            if u > back - 1.2: return mul(self.ramp[2], .92 + .14 * n)
            if 13.2 < z < 17.8 and u < 2.6: return mix((206, 214, 206), (232, 214, 150), .5 * a)
            return mul(self.ramp[6 if u < -1 else 5], .94 + .08 * n)
        if u > back: return mul(self.ramp[2 if rim else 3], .92 + .12 * n)
        if 9.6 < z < 12.4 and -2.5 < u < 4.4 and abs(z - 11 - .2 * u) < 1.3: return self.ramp[1]                                                     # smudge behind the gills
        if z < -15 and abs(u - .9) < 1.5: return self.ramp[0]                                                                                         # band into the tail
        if abs(u - 1.4) < .7 and z < 9: return mix((206, 196, 120), self.ramp[5], .3)                                                                  # golden line along the side
        return mul(self.ramp[6 if rim or u < -5 else 5], .93 + .1 * n)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if bone in ("head", "jaw", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        _, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); cave = self.v == "forest"
        if r in ("fin", "pec"):
            if face not in ("east", "west"): return None
            f = (i + .5) / rw; f = f if face == "east" else 1 - f; h = (j + .5) / rh
            fin = self.FIN[self.v]; ray = ((i + j // 3) % 2) * .12 + .88; pale = mix(fin, (240, 238, 226), .3); red = mix((214, 92, 52), fin, .3)
            if c.key == "cau":
                t = abs(h - .5) * 2; end = .50 + .52 * t ** 1.3 - (.12 if t > .9 else 0)
                if t > .34 + .9 * f or f > end: return None
                return self.ramp[0] if not cave and abs(h - .5) < .07 else mul(red if not cave and t > .45 else pale, ray)
            if c.key == "adi": return None if f < .6 * (1 - h) else mul(red if not cave else pale, ray)
            if c.key == "dor":
                if f < .52 * (1 - h) or f > .74 + .26 * (1 - h) ** .6: return None
                return mul(pale if h > .2 else mix(pale, self.ramp[2], .4), ray)
            if c.key == "ana":
                if h > 1.0 - max(0, f - .22) * .95 or h > .30 + f * 3.2: return None
                return mul(pale if cave or h < .5 else red, ray)
            if (h - .5) ** 2 * 1.5 + (f - .45) ** 2 > .30: return None
            return mul(pale if cave else mix(pale, red, .25), ray)
        return self.hide(x, y, z, nr, c, face, i, j, n)
