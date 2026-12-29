"""InGen Genes, living animal of quiet waters - danios. Workshop of the fishes: peixe.py; head in zebra_head.py. Drawn about ten times life size (42 cm instead of 4).
Two real kinds: forest = zebrafish (Danio rerio, streams, ditches and rice fields of South Asia: rivers and swamps), desert slot = orange-finned danio (Danio kyathit, shaded bamboo streams of northern Myanmar: jungle).
Outline measured on phylopic.org e86bc377 (Jake Warner, CC0), 587ac038 (Arcadia Science, CC0) and 90ab7ff7 (public domain), only to take measurements: deepest a third of the way back (23 % of the length), back fin over the anal fin and far behind, anal fin long, tail forked.
Fact (Wikipedia; Seriously Fish): 4-5 cm; five even blue stripes from the gills into the tail fin, on the anal fin too; between them gold on the slender males, silver on the round-bellied females; schools of six and more; awake by day, sleeps by night; spawns at first light; small water animals, insects from the surface;
when one is hurt, a substance out of its skin frightens the whole school; larvae clear as glass; heart, fins and spinal cord grow back without a scar. D. kyathit: brown stripes broken into spots, longer barbels, red to orange fins. Guess: exact shades."""
from peixe import *
import zebra_head as KH
SP, HIP, SCALE, SHADOW, LIKE = "zebrafish", 10.0, .112, .13, "brachiosaurus"
SHUT = (0, 0, 0); SHUTX = .6; CUTOUT = ("fin", "pec"); DIPS = ("walk", "run", "stalk", "idle", "alert", "rest", "sleep", "dive", "rush", "swim", "display", "attack", "eat", "sniff", "call", "drink", "flop", "gulp", "dead"); MOODS = ("baby",)
SHOW = ("dive", "rush", "display", "eat"); LENS, LIFT = 44, .6; CAMS = {}
LABEL = dict(forest="peixe-zebra", desert="de nadadeira laranja (Mianmar)", dive="nada aos trancos", rush="dispara de susto", display="treme ao lado da fêmea", eat="belisca")
INFO = dict(guide="forest", egg=(0x2B3E78, 0xE8D48A), drops=[("minecraft:bone_meal", 0, 1)], pt="Peixe-zebra", en="Zebrafish")
TR = [(16, 4.7, -5.8, 3.3), (8, 6.3, -7.2, 3.8), (3, 6.6, -7.3, 3.8)]
TA = [(4, 6.6, -7.3, 3.8), (-4, 5.7, -5.3, 3.1), (-11, 3.6, -4.3, 2.2), (-19, 2.8, -3.4, 1.3), (-23, 2.8, -3.4, .8)]
up = lambda P: sorted(P)


def build(hip=HIP):
    def apart(cubes):
        for c in cubes: c.inflate -= {"b": .03, "l": .08, "r": .08, "bl": .15, "br": .15}.get(c.key.split("_")[-1], 0) + (.05 if c.key.startswith("pf_be") else 0) + (.02 if c.key.startswith("ta00") else 0)
        return cubes
    m = D.Model(SP, 1.0, shadow=SHADOW); T = lambda key, P, o=(0, 0): apart(fine(stagger(__import__("niger_head").tube(key, [tuple(v * 2 for v in p) for p in up(P)], "torso", (o[0] * 2, 0), diag=2, wt=.42, wb=.4, hs=.55, o=(.9, .9)), key, .12, int(key[-1]) * .04 if key[-1].isdigit() else -.05), 2))
    m.add("body", None, (0, hip, 0), (0, 0, 0), [*T("tr", TR), *T("pf_be", [(15, -2, -6.3, 3.3), (8, -2, -8.5, 3.9), (0, -2, -7.0, 3.5)])]); KH.add(m, "body", (0, 0, KH.AT))
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_fin", "body", (3.3 * k, -3.4, 13.0), (0, 0, 0), [box("pec", (1, 5, 8), (0, -.6, -4.0), (-14, 0, 0), "pec")])
        m.add(f"{s}_pel", "body", (1.7 * k, -6.6, 2.0), (0, 0, 0), [box("pel", (1, 6, 6), (0, -2.0, -2.0), (-32, 0, 0), "pec")])
    m.add("tail_1", "body", (0, 0, 2), (0, 0, 0), T("ta0", [TA[0], TA[1]], (2, 0)) + T("ta1", [TA[1], TA[2]], (2, 0)))
    m.add("dorsal", "tail_1", (0, 5.0, -5.0), (0, 0, 0), [box("dor", (1, 9, 13), (0, 2.6, -6.0), (14, 0, 0), "fin")]); m.add("anal", "tail_1", (0, -5.0, -5.0), (0, 0, 0), [box("ana", (1, 9, 14), (0, -2.6, -6.0), (-13, 0, 0), "fin")])
    m.add("tail_2", "tail_1", (0, 0, -13), (0, 0, 0), T("ta2", [TA[2], TA[3]], (-11, 0))); m.add("tail_3", "tail_2", (0, 0, -8), (0, 0, 0), [*T("ta3", [TA[3], TA[4]], (-19, 0)), box("cau", (1, 17, 16), (0, -.3, -8.4), (0, 0, 0), "fin")])
    return m


def fit():
    m = build(); m.finalize(); m.scale = SCALE
    return m, HIP


def maker(sp): return Danio(sp, fit()[0])


class Danio(Fish):
    AMP, LAG, NOD = (6, 11, 20), .13, 2.0
    def oar(k, t, n=2, a=20): return {"l_fin": [0, -26 - a * S(n * t), 0], "r_fin": [0, 26 + a * S(n * t + .5), 0], "l_pel": [0, -8 - 4 * S(t), 0], "r_pel": [0, 8 + 4 * S(t), 0]}
    def soft(k, t, a=6): return {"dorsal": [0, a * S(t - .15), 0], "anal": [0, a * S(t - .2), 0]}

    def clips(k):
        swim = lambda t, a=1, n=1, o=2: add(k.wave(t, a, n), k.soft(t), k.oar(t, o))
        # three strokes, then it glides: the swimming of small fish goes in bursts
        g = lambda t: 1 - .75 * ez(t, .48, .62) * (1 - ez(t, .90, 1))
        for n, T in (("dive", 1.2), ("walk", 1.2), ("swim", 1.2)): k.put(n, T, lambda t: add(k.wave(t, 1.1 * g(t), 4), k.soft(4 * t, 6 * g(t)), k.oar(t, 2, 22)), 48)
        for n in ("rush", "run"): k.put(n, .24, lambda t: add(k.wave(t, 1.9), k.soft(t, 9), {"l_fin": [0, -4, 0], "r_fin": [0, 4, 0]}), 16)
        for n, T in (("idle", 2.0), ("stalk", 1.6), ("drink", 2.0)): k.put(n, T, lambda t: add(swim(t, .4, 2, 6), {"body": [2 * S(t), 0, 0], "jaw": [5 + 5 * S(4 * t), 0, 0]}), 48)
        # asleep: hangs a little tail down, hardly a fin moves
        for n in ("rest", "sleep"): k.put(n, 4.0, lambda t: add(k.wave(t, .18), k.oar(t, 2, 6), {"body": [-13 + 1.5 * S(t), 0, 0], "tail_2": [6, 0, 0], "tail_3": [6, 0, 0], "jaw": [3 + 3 * S(4 * t), 0, 0]}), 32)
        k.put("alert", 1.6, lambda t: add(swim(t, .3, 2, 8), {"dorsal": [-12, 0, 0], "body": [-4, 0, 0]}), 40)
        k.put("sniff", 1.8, lambda t: add(swim(t, .4, 3, 6), {"body": [28 + 7 * S(3 * t), 0, 0], "jaw": [7 + 7 * S(6 * t), 0, 0]}), 48)
        # courting: every fin spread, quivers along her side
        k.put("display", 1.0, lambda t: add(k.wave(t, .8, 8), k.oar(t, 6, 12), {"dorsal": [-15, 0, 0], "anal": [15, 0, 0], "body": [0, 0, 13 * S(t)]}), 64)
        q = lambda t: ez(t, .06, .30) * (1 - ez(t, .42, .72))
        k.put("attack", .4, lambda t: add(swim(t, 1.2, 2), {"jaw": [30 * q(t), 0, 0], "head": [-9 * q(t), 0, 0], "root@pos": [0, 0, 3 * q(t)]}), 24, False); k.hit = .15
        k.put("call", .8, lambda t: add(swim(t, .5, 2), {"jaw": [16 * S(t / 2), 0, 0]}), 20, False)
        k.put("eat", .9, lambda t: add(swim(t, .5, 2), {"body": [15 * S(2 * t), 0, 0], "jaw": [13 + 13 * S(6 * t), 0, 0], "root@pos": [0, 0, 1.6 * S(2 * t + .2)]}), 36)
        k.put("flop", .5, lambda t: add(k.bend(30 * S(t)), {"body": [0, 0, 82 + 14 * S(t + .2)], "root@pos": [0, -4 + 2 * abs(S(t)), 0], "jaw": [14 + 12 * S(2 * t), 0, 0]}, k.oar(t, 3)), 30)


def dead(k):
    k.put("dead", 1.0, lambda t: add(k.bend(6), {"body": [0, 0, 92], "root@pos": [0, -6, 0], "jaw": [18, 0, 0], "l_fin": [0, -30, 0], "r_fin": [0, 8, 0]}), 1); return k.A["dead"]


class Coat(Skin):
    HIP = HIP; mood = None
    RAMP = {**{("forest", s): [(20, 28, 62), (30, 42, 88), (42, 58, 116), (66, 84, 136), (112, 128, 150), (168, 176, 172), (214, 214, 196)] for s in (0, 1)},
            **{("desert", s): [(44, 34, 40), (62, 48, 52), (86, 68, 62), (120, 98, 80), (162, 138, 108), (204, 182, 146), (232, 214, 180)] for s in (0, 1)}}
    HEADC = dict.fromkeys(RAMP, ((0, 0, 0), (10, 10, 12))); GOLD = dict(forest=(228, 192, 96), desert=(236, 198, 132)); FIN = dict(forest=(214, 204, 146), desert=(240, 116, 36))

    def sexed(self, c): return super().sexed(c) or c.key.startswith("kbarb") and self.v != "desert" or c.key.startswith("barb") and self.v != "forest"

    def hide(self, x, y, z, nr, c, face, i, j, n, head=False):
        w = self.v == "forest"; u = y - HIP; a = vnoise(x, y, z, 5, 3); baby = self.mood == "baby"
        if baby:                                                                                                    # clear as glass, heart and gut show, a few dark cells along the back
            if 9 < z < 14.5 and -5.6 < u < -2.6: return (206, 40, 44, 235)
            if -2 < z <= 9 and -6 < u < -1.5 - .1 * (9 - z): return (214, 186, 96, 205)
            if abs(u - .1 * z) < .7: return (150, 120, 110, 190)
            if u > 3.2 - .06 * abs(z) and rnd(int(z / 2), 3, 5) > .45 or abs(u + 3) < .5 and rnd(int(z / 2), 8, 1) > .6: return (30, 30, 40, 225)
            return (206, 220, 214, 120)
        silver = mix((224, 228, 224), self.GOLD[self.v], .82 if self.male else .14)
        belly = mix((240, 240, 234), self.GOLD[self.v], .10)
        if head and z > 19.5: return mix(self.ramp[3], self.ramp[1], .5 if u > 1.6 else 0) if u > -.6 else belly
        if head and u < 1.2: return mix((150, 176, 206), (236, 238, 230), .35 + .6 * a) if not (15.2 < z < 17.2 and -1.4 < u < .8) else self.ramp[1]      # gill cover, blue sheen, a spot
        s = interp([(-23, 1.0), (-11, 1.15), (4, 1.75), (16, 1.6)], z); v = (u - interp([(-23, -.3), (-4, .2), (8, -.2), (16, .2)], z)) / s                   # stripes come together towards the tail
        if v > 3.0 or nr[1] > .8 and v > 2.4: return self.tone(3.2 if w else 3.0, c, face, i, j, x, y, z, .6)                                            # olive back
        if v < -3.6 or nr[1] < -.7: return mul(belly, .94 + .08 * n)
        q = (v + 4.05) % 1.86; dark = q > .98
        if dark and not w: dark = rnd(int((z + 40) / 2.2), int((v + 4.05) / 1.86), 7) > .30                                                             # broken into spots
        if v < -2.4 and z > 9: dark = False                                                                                                            # the lowest one begins behind the breast fins
        return mul(self.ramp[2 if abs(v) < 2 else 1], .9 + .25 * n) if dark else mul(silver, .92 + .12 * n)

    def texel(self, bone, c, face, i, j, rw, rh):
        r = c.role; n = rnd(i, j, sum(map(ord, c.key)))
        if bone in ("head", "jaw", "l_lid", "r_lid"): return KH.texel(self, bone, c, face, i, j, rw, rh)
        _, q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); baby = self.mood == "baby"
        if r in ("fin", "pec"):
            if face not in ("east", "west"): return None
            f = (i + .5) / rw; f = f if face == "east" else 1 - f; h = (j + .5) / rh                                   # f = 0 at the front edge
            clear = lambda col: (*map(int, col), 110) if baby else col; ink = self.ramp[2]; fin = self.FIN[self.v]; ray = ((i + j // 3) % 2) * .14 + .86
            if c.key == "cau":
                t = abs(h - .5) * 2; end = .52 + .50 * t ** 1.3 - (.12 if t > .9 else 0)
                if t > .30 + .85 * f or f > end: return None
                bar = int(t * 8.4 * (.42 + .4 * (1 - f)) + .5) % 2 == 0
                return clear(mul(ink if bar and not (self.v == "desert" and rnd(i, j, 4) > .6) else mix((230, 230, 214), fin, .55), ray))
            if c.key == "dor":
                if f + (1 - h) * .8 < .52 - .1 * (1 - h) or f > .98 - .25 * h * (h > .8) or h < .10 * abs(f - .7) * 6: return None
                return clear(mix(ink, fin, .4) if h < .24 else mul(mix(fin, (236, 232, 200), .35), ray))
            if c.key == "ana":
                g = 1 - h
                if g > 1.08 - abs(f - .42) * 1.15: pass
                if h > 1.02 - max(0, f - .40) * 1.25 or h > .35 + f * 2.0: return None
                return clear(mul(ink if int(h * 9) % 3 == 1 and self.v == "forest" or int(h * 9) % 3 == 1 and rnd(i, j, 9) > .4 else mix(fin, (236, 232, 206), .3), ray))
            if (h - .5) ** 2 * 1.5 + (f - .45) ** 2 > .30 + (.1 if f < .5 else 0): return None
            return clear(mul(mix(fin, (240, 238, 220), .45), ray))
        return self.hide(x, y, z, nr, c, face, i, j, n)
