"""InGen Genes, new dinosaur no. 98 - Zuul crurivastator ("Zuul, destroyer of shins"). Few sharp blocks; skull, tail and club measured from the tables of Arbour & Evans (2017, R. Soc. Open Sci. 4 161086),
the trunk is that of the Euoplocephalus (its close relative, silhouette by A. A. Farke, phylopic.org), wider and flatter.
Identity: almost half its length is tail: a row of big flat triangular spikes down each side, then a stiff handle more than a metre long, and a knob as long as an arm; long horns swept back from the skull,
big triangles below the cheeks, a snout of peaked shingles; spikes along both flanks.
Against the Euoplocephalus: longer, the tail armed down to the handle, twice the club, long horns instead of short pyramids. Against the Ankylosaurus: smaller, spiky, narrow long handle.
Fact: 6 m, about 2.5 t; tail block 2.87 m, handle and knob at least 2.1 m, knob 52 x 37 cm; skin and horn sheaths preserved over the bones, black film on the tail spikes. Spikes of the flanks over the hips are
broken off and healed, on the right and the left, just where the club of another Zuul would land (Arbour, Zanno & Evans 2022): here every male has lost one.
Guess: colours, how the horn of the spikes looked, and that anybody could set it to work in a quarry."""
from kit67 import *
from skin import *
import zuul_head as ZH
SP, HIP, SCALE, QUAD, LIKE = "zuul", 23.0, .80, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = .95; DEADNECK = -20
FY = [15.0]
SHOW = ("walk", "batter", "heft"); LABEL = dict(batter="quebra a parede com a clava", heft="bate a clava no chão", attack="golpe na canela", headbutt="duelo de clavas", display="vira a clava")
LIDS = dict(attack=((.12, 0), (.20, 1), (.52, 1), (.62, 0)))
INFO = dict(clade="ORNITHISCHIAN", regions=["badlands"], drops=[("minecraft:bone", 2, 6), ("minecraft:leather", 2, 5)], guide="desert",
    parts=dict(skull=5, jaw=3, tooth=4, spine=4, ribcage=3, pelvis=3, tail=8, forelimb=2, hindlimb=2, egg=1),
    java=["size(6.0, 1.75, 1.75, 0.50, 0.45)", "body(2500, 5.6, 14)", "armor(16)", "egg(EggSize.MEDIUM, 10500, 0x3A2C22, 0xE0A070)",
          "life(Diet.HERBIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 25, 18, Defense.STAND)", "strike(8, 26)", "famousFor(SourceType.SKIN_FEATHER)", "clubs()", "duels()", "batters()"],
    pt=("Zuul", "Cretáceo Sup. · Herbívoro", "Metade dele é cauda com clava. Mostre uma picareta e aponte a parede: ele abre um túnel de 3x3.\n\nDNA: Badlands. A pele fóssil é 3x mais provável de ser dele."),
    en=("Zuul", "Late Cretaceous · Herbivore", "Half of it is tail and club. Show it a pickaxe and point at a wall: it breaks a tunnel of 3x3.\n\nDNA: Badlands. Fossil skin is 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.10, .56, .70, .13, .012, .8, 3.0, 14, WALK), run=(.50, .68, .50, .19, .020, 1.4, 2.6, 20, TROT), t=1.3, w=8, fight="club")
# z, y, up, down, half width; 20 px = 1 m, 120 px = beak to club
ST = dict(t5=(-55, 18.2, 1.2, 1.2, 1.2), t4=(-40, 18.2, 1.5, 1.6, 1.7), t3=(-28, 18.8, 2.4, 2.6, 3.4), t2=(-18, 20.2, 4.0, 4.2, 6.2), t1=(-8, 23, 5.8, 6.4, 9.8),
          h1=(4, 23.8, 7.6, 8.8, 12.6), b1=(16, 23.6, 8.0, 9.2, 13.4), b2=(27, 22.8, 7.4, 9.0, 11.2), b3=(36, 21.6, 5.6, 7.2, 7.2))
NK = dict(n0=(34, 21.8, 5.2, 6.6, 6.2), n1=(46, 21.2, 2.6, 3.0, 3.0))
PIV = dict(body=(0, 23), tail_1=(-8, 23), tail_2=(-18, 20.2), tail_3=(-28, 18.8), tail_4=(-40, 18.2), club=(-54, 18.2), neck_1=(35, 23.4), head=(47.6, 21.6))
WT = .56
BAND = [(29.5, ((.24, 4), (.68, 4))), (22.5, ((.22, 4), (.64, 4))), (15.5, ((.22, 3), (.60, 4))), (8.5, ((.22, 3), (.60, 4))), (1.6, ((.22, 3), (.62, 4))), (-4.8, ((.24, 3), (.64, 3))),
        (-11.6, ((.30, 3),)), (-16.6, ((.32, 3),)), (-22.0, ((.34, 2),)), (-27.0, ((.36, 2),)), (-32.0, ((.36, 2),))]
# spikes along the side: z, width at the foot, how far the point stands out, swept back by (degrees)
SIDE = [(30, 5, 4, 14), (23, 6, 5, 12), (16, 6, 6, 12), (9, 6, 6, 14), (2, 6, 6, 18), (-4.6, 6, 5, 20), (-11, 6, 6, 8), (-17, 6, 6, 10), (-22.6, 5, 6, 14), (-27.8, 5, 5, 20), (-32.4, 4, 4, 26), (-36.4, 4, 3, 30)]
BROKEN = 4                                                         # this one the males have lost on the right side


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    q = sorted(list(ST.values()) + [NK["n1"]]); g = lambda i, v: interp([(s[0], s[i]) for s in q], v)
    c, u, d, w = (g(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(g(1, z + 4) + g(2, z + 4) - g(1, z - 4) - g(2, z - 4), 8)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def owner(z): return "body" if z > -8 else "tail_1" if z > -18 else "tail_2" if z > -28 else "tail_3"


def blade(key, p, lean, splay, h):
    """tall keeled bone of the shoulders and collars: a slab with a pointed top leaning back, one step taller in the male"""
    a, k = math.radians(lean), math.radians(-splay); up = np.array([math.sin(k), math.cos(k) * math.cos(a), -math.cos(k) * math.sin(a)]); f = np.array([0, math.sin(a), math.cos(a)]); X = np.cross(up, f); p = np.array(p, float)
    u, v = (up + f) / math.sqrt(2), (f - up) / math.sqrt(2); R, RD = euler(np.column_stack([X, up, f])), euler(np.column_stack([X, u, v]))
    return pair(key, (2, h, 4), p + up * (h / 2 - 1.2), R, "cone", .02) + pair("pf_" + key, (2, 3, 3), p + up * (h - 1.2), RD, "conetip", -.03) + pair("pm_a" + key, (2, 2, 4), p + up * (h - 1.0), R, "cone", -.02) + pair("pm_b" + key, (2, 3, 3), p + up * h, RD, "conetip", -.03)


def bands(bone):
    out = []; pz, py = PIV[bone]
    for n, (z, row) in enumerate(BAND):
        if owner(z) != bone: continue
        for i, (f, s) in enumerate(row):                                                         # keel: a square bar on its edge, more than half sunk into the skin
            x, y, t, sl = at(z, f); L = 5 if z > -9 else 4
            if n < 2 and i == 0: out += blade(f"cone{n}", (x, y - py, z - pz), 10, -10, 3); continue
            out += pair(f"kb{n}_{i}", (s, s, L), (x, y - py - (.30 if s > 3 else .22) * s, z - pz), (sl, 0, 45 + t), "osteo")
    for n, (z, w, L, sw) in enumerate(SIDE):
        if owner(z) != bone: continue
        x, _, _, _ = at(z, 1); c = interp([(q[0], q[1]) for q in sorted(ST.values())], z); y = c - py + .4; z0 = z - pz; a = math.radians(sw); d = (math.cos(a), -math.sin(a)); e = w / math.sqrt(2)
        out += pair(f"side{n}", (e, 2, e), (x - .2, y, z0), (0, 45 + sw, 0), "side")                                                     # a flat diamond half sunk into the flank ...
        q = e * .62; at2 = lambda r: (x - .2 + d[0] * r, y + .1, z0 + d[1] * r)                                                          # noqa: E731   ... and two smaller ones that draw it out to a point
        mid, tip = pair(f"smid{n}", (q, 1, q), at2(L * .55), (0, 45 + sw, 0), "sidetip"), pair(f"stip{n}", (q * .6, 1, q * .6), at2(L * .55 + q * .62), (0, 45 + sw, 0), "sidetip", -.04)
        if n != BROKEN: out += mid + tip
        else:
            for k in mid + tip: k.key = "pf_" + k.key; out.append(k)
            for k in pair(f"pm_smid{n}", (q, 1, q), at2(L * .55), (0, 45 + sw, 0), "sidetip")[:1] + pair(f"pm_stip{n}", (q * .6, 1, q * .6), at2(L * .55 + q * .62), (0, 45 + sw, 0), "sidetip", -.04)[:1]: out.append(k)
    return out


def collar(key, z, y0, w, h, tall):
    """half ring of bone, open below: a top plate and two side plates, each with a keeled bone on it"""
    return [box(key, (w, 2, 4), (0, y0, z), (14, 0, 0), "ring"), *pair(key + "s", (2, h, 4), (w / 2 + 1.0, y0 - h / 2 + .1, z), (0, 0, 26), "ring"),
            *blade(key + "k", (w * .30, y0 + 1.2, z - .3), 6, -12, tall), *pair(key + "q", (3, 3, 4), (w / 2 + 2.0, y0 - h * .45, z - .2), (0, 0, 70), "osteo")]


def build(hip=HIP):
    m = D.Model(SP, 1.8, shadow=1.3); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .94, wb=.66 if side else .80), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *bands("body"), *collar("ring2", 35.4, 5.0, 9, 7, 3)])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 2)) + collar("ring1", 5.0, 0.9, 7, 5, 2))
    A, B = PIV["neck_1"], PIV["head"]; ZH.add(m, "neck_1", (0, B[1] - A[1], B[0] - A[0]), 10)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail" if n < 4 else "handle", n < 3, o=(0, 2 if n < 3 else 1), **(dict(diag=1) if n == 1 else {})) + bands(f"tail_{n}"))
    # two big half-moons, a pair of small ones and the tip between them: longer than wide, flat
    bone("club", "tail_4", [box("ccore", (3, 3, 11), (0, 0, -5.4), (0, 0, 0), "club"), *pair("clobe", (4, 4, 7), (2.4, 0, -4.8), (0, 14, 0), "club"), *pair("clobe2", (3, 3, 5), (2.2, 0, -8.8), (0, -24, 0), "club"),
        box("cend", (3, 3, 3), (0, 0, -10.8), (0, 45, 0), "club"), *pair("pm_clobe", (2, 3, 5), (4.6, 0, -4.8), (0, 14, 0), "club"), box("pm_ctop", (4, 5, 7), (0, 0, -5.6), (0, 0, 0), "club")])
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 8.6, FY[0], 28), (26, 0, 0), [box(f"{p}_sh", (5, 11, 8), (0, .6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (5, 6, 7), (0, -4.8, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -6.6, 0), (-42, 0, 0), [box(f"{p}_fore", (5, 10, 6), (0, -1.8, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -6.2, .2), (16, 0, 0), [box(f"{p}_palm", (6, 3, 6), (0, -1.5, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-2.3, 3.0), (-.8, 3.3), (.8, 3.3), (2.3, 3.0)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 7.6, hip - 4.6, -.5), (-20, 0, 0), [box(f"{p}_th", (6, 13, 10), (k * .3, -1.6, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 5, 7), (k * .2, -8.0, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.4, 0), (34, 0, 0), [box(f"{p}_calf", (5, 5, 6), (k * .1, -1.0, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (5, 6, 5), (0, -4.8, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.6, 0), (-14, 0, 0), [box(f"{p}_sole", (6, 3, 7), (0, -1.5, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-2.1, 3.6), (0, 4.0), (2.1, 3.6)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """the tail bends in its front half only; the club comes in low, at the height of a hunter's shins"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Zuul(H.Maker):
        def tail(self, x=0, y=0, t=None, lag=.08):
            w = (.34, .38, .28, 0); return {n: [x * k, (y if t is None else y * 2 * S(t - lag * i)) * k, 0] for i, (n, k) in enumerate(zip(self.tails, w))}

        def attack(self):
            f, n, tl = self.stand, self.neck, self.tail; T = 1.15; low = lambda c=-.16: f(c, -3, fl=(.08, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.06, 0, 0)); back = n(6, 4, 40, 20)
            k = [(0, f()), (.14, add(low(-.12), body(0, 5), n(4, 2, 30, 14), tl(-2, -58))), (.23, add(low(), body(0, 9), back, tl(-6, -92))),                  # winds up, belly close to the ground
                 (.345, add(low(-.17), body(0, -2), back, tl(-16, 10))), (.43, add(low(), body(0, -10), back, tl(-12, 96))),                                    # tick 8: straight behind it, lowest and fastest here
                 (.56, add(low(-.12), body(0, -7), n(4, 2, 30, 14), tl(-6, 70))), (.80, add(f(-.03, 1), n(0, 0, 8, 4), tl(0, -10))), (1, f())]
            self.put("attack", T, keyed(k), 46, False); self.hit = .345 * T

        def reach(self, stance, slope, gap=.4, jaws=0):
            """short neck, small head: where that does not reach the ground the head hangs steeper"""
            for extra in (0, 10, 20, 30, 40):
                try: return super().reach(stance, slope + extra, gap, jaws)
                except SystemExit: pass
            return super().reach(stance, slope + 40, gap + 2.5, jaws)

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail
            # threat: rump to the enemy, crouched so that nobody gets under it, the club sweeps just above the ground
            self.put("display", 2.4, lambda t: add(f(-.17 + .008 * S(2 * t), -3, fl=(.08, 0, 0), fr=(.03, 0, 0)), body(0, -4 * S(t)), n(8, 2, 42 + 5 * S(t + .2), 20), jaw(7 * max(0.0, S(3 * t))), tl(-11, 56, t)), 48)
            # duel: side by side, the club goes over against the flank of the other one. DinoDisputeGoal, tick 17
            a = lambda y, b=0, c=-.05: add(f(c, -1), body(0, b), n(4, 2, -y * .28, -y * .12), tl(-4, y))                       # noqa: E731
            self.put("headbutt", 2.0, keyed([(0, a(0, 0)), (.20, a(-62, 6)), (.30, a(-72, 7)), (.425, a(88, -9)), (.48, a(74, -6)), (.70, a(20, -1)), (1, a(0, 0))]), 60, False)
            # "heft": looks back at the club, lifts it as high as the stiff tail goes and lets it drop on the ground twice (ticks 18 and 34 of 48): ready for work
            g = lambda x, y=0, c=0, h=0: add(f(c, -2 if c else 0), n(0, 0, h, h * .5), tl(x, y))                                # noqa: E731
            self.put("heft", 2.4, keyed([(0, g(0)), (.12, g(6, 6, 0, 26)), (.28, g(34, 10, -.05, 34)), (.375, g(-24, 10, -.07, 34)), (.44, g(-20, 10, -.05, 30)), (.60, g(38, 4, -.05, 30)), (.708, g(-24, 4, -.08, 26)), (.78, g(-20, 4, -.05, 14)), (1, g(0))]), 48, False)
            # "batter": rump to the wall, three blows of the club a round: left (tick 10), right (tick 24), straight up the middle (tick 38). 44 ticks, loop; DinoBatterGoal follows these keys
            h = lambda x, y, b=0, c=-.06, d=0: add(f(c, -2, bl=(d, 0, 0), br=(d, 0, 0)), body(0, b), n(5, 3, y * .30, y * .14), tl(x, y))      # noqa: E731
            self.put("batter", 2.2, keyed([(0, h(6, -10, 2)), (.10, h(10, -64, 9, -.05)), (.227, h(6, 40, -7, -.09)), (.29, h(6, 30, -5)), (.42, h(10, 66, -9, -.05)), (.545, h(6, -40, 7, -.09)), (.61, h(6, -30, 5)),
                                       (.74, h(-26, -6, 0, -.03)), (.864, h(30, 0, 0, -.10)), (.92, h(24, 0, 0, -.08)), (1, h(6, -10, 2))]), 44)
    return Zuul(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: radiated tortoise (near-black brown with yellow rays that run out from the middle of every field); desert: Gila monster (black beads in broken bands on salmon); tundra: wolverine (dark brown,
    a broad pale band down each flank that meets over the tail, black legs)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(26, 20, 16), (40, 31, 24), (56, 44, 32), (74, 59, 42), (100, 80, 54), (150, 124, 78), (186, 158, 104)],
            ("forest", 0): [(48, 40, 32), (65, 55, 44), (83, 71, 56), (101, 87, 69), (124, 108, 86), (156, 139, 112), (180, 163, 134)],
            ("desert", 1): [(24, 19, 20), (40, 30, 30), (150, 78, 62), (186, 104, 82), (208, 130, 104), (224, 160, 132), (236, 188, 162)],
            ("desert", 0): [(52, 42, 40), (74, 60, 55), (150, 112, 92), (174, 134, 110), (192, 154, 129), (208, 176, 152), (222, 196, 174)],
            ("arctic", 1): [(20, 16, 15), (34, 26, 23), (50, 38, 32), (68, 52, 42), (94, 74, 58), (150, 126, 96), (190, 166, 130)],
            ("arctic", 0): [(46, 40, 37), (62, 54, 49), (79, 69, 62), (97, 85, 76), (118, 105, 94), (156, 142, 126), (184, 170, 152)]}
    HEADC = {("forest", 1): ((196, 112, 48), (188, 116, 58)), ("forest", 0): ((124, 106, 78), (168, 108, 58)), ("desert", 1): ((168, 66, 52), (196, 152, 84)), ("desert", 0): ((160, 128, 104), (166, 130, 84)),
             ("arctic", 1): ((196, 188, 172), (196, 134, 62)), ("arctic", 0): ((158, 148, 138), (164, 126, 82))}
    # keel, foot of the keel, band across the back, groove between the bands
    X_ = {("forest", 1): ((232, 178, 72), (120, 84, 42), (62, 48, 34), (24, 19, 15)), ("forest", 0): ((186, 160, 108), (122, 102, 74), (96, 82, 64), (56, 47, 38)),
          ("desert", 1): ((240, 200, 172), (104, 60, 50), (170, 92, 72), (34, 26, 26)), ("desert", 0): ((216, 190, 166), (128, 100, 84), (166, 128, 106), (86, 70, 62)),
          ("arctic", 1): ((226, 206, 170), (112, 92, 74), (56, 43, 36), (24, 19, 17)), ("arctic", 0): ((198, 186, 168), (126, 114, 102), (90, 79, 71), (56, 49, 45))}
    HORN = (70, 58, 46)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.Z = [b[0] for b in BAND]

    def coat(self, col, x, y, z, v):
        """the pattern that runs over skin and armour alike"""
        m = self.male; n = vnoise(x, y, z, 5, 7)
        if self.v == "forest":                                                                       # rays: from the middle of each field of the back outwards
            i = min(range(len(self.Z)), key=lambda q: abs(self.Z[q] - z)); dz = z - self.Z[i]; dx = (abs(x) % 6.4) - 3.2; a = math.atan2(dz, dx); r = math.hypot(dz, dx)
            if v > .34 and r > .9 and abs(math.sin(a * 2.5 + i)) < .34 and n > .3: return mix(col, self.X[0], .80 if m else .42)
            return col
        if self.v == "desert":
            b = (z + 5 * (n - .5) + 60) % 15; on = b < 6.4 or vnoise(x, y, z, 2.4, 3) > .72                 # black beads in broken bands
            return mix(col, self.ramp[0 if rnd(math.floor(x), math.floor(y), math.floor(z), 5) > .3 else 1], .9 if m else .6) if on else col
        w = interp([(-40, .50), (-10, .16), (20, .12), (36, .10)], z); c = interp([(-40, .60), (-12, .66), (10, .50), (36, .56)], z)      # the pale band of the flank
        return mix(col, self.ramp[6 if n > .4 else 5], .85 if m else .6) if abs(v - c) < w * (.8 + .5 * n) else col

    def face(self, col, x, y, z, v, jaw):
        m = self.male; n = vnoise(x * .5, y * .5, z * .5, 2.4, 6)
        if self.v == "forest": return mix(col, self.X[0], .8 if m else .4) if n > .66 and y < 3 else col
        if self.v == "desert": return mix(col, self.ramp[0], .85 if m else .5) if jaw or z > 11 or n > .62 else col                    # the face of a Gila monster is black
        return mix(col, self.ramp[6], .55 if m else .4) if not jaw and .45 < v and z < 9 and n > .35 else col

    def back(self, z, v, x, y):
        """bands of small bones across the back, grooves of bare skin between them; None = plain skin"""
        edge = .60 + .05 * (vnoise(x, y, z, 5, 3) - .5)
        if v < edge or not -36 < z < 34: return None
        i = min(range(len(self.Z)), key=lambda q: abs(self.Z[q] - z)); lo = (self.Z[i] + self.Z[i + 1]) / 2 if i + 1 < len(self.Z) else -36
        if z - lo < 1.0: return self.X[3]
        peb = (math.floor(z) + math.floor(x if v > .84 else y)) % 2 == 0 and rnd(math.floor(z), math.floor(x), math.floor(y), 5) > .35
        return mul(self.X[2], 1.10 if peb else .95)

    def bony(self, t, j, face):
        """t 0 = foot of the keel, 1 = pale keratin"""
        return mul(mix(self.X[1], self.X[0], max(0, min(1, t))), (1.05 if face == "top" else .97) * (.93 if j % 3 == 2 else 1))

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i; m = self.male
        T = lambda t, amp=.6: self.tone(t, c, face, i, j, x, y, z, amp)
        if bone in ("head", "jaw", "l_lid", "r_lid"): return ZH.texel(self, bone, c, face, i, j, rw, rh)
        if r in ("torso", "neck", "tail", "handle"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            if r == "handle": return mix(T(3.0, .4), self.X[1], .42) if v > .3 and (i if face in ("top", "bottom") else j) % 2 == 0 else T(3.0, .4)           # bone tendons along the handle
            b = self.back(z, v, x, y) if r != "neck" else None
            if b: return self.coat(b, x, y, z, v) if b is not self.X[3] else b
            t = max(2.0, interp(self.TONE, v - self.LOW[self.v])) + (.5 if r == "neck" and math.floor(s) % 3 == 0 else 0)
            return self.coat(T(t), x, y, z, v)
        if r == "osteo":
            u = nx if face in ("top", "bottom") else ny; ridge = nr[1] > 0 and min(u, 1 - u) < .30; return mul(self.X[0] if ridge else mix(self.X[1], self.X[0], .35), .93 if (i + j) % 3 == 2 else 1)
        if r == "cone": return self.bony(ny * 1.1, i, face)
        if r == "conetip": return self.bony(1, j, face)
        if r == "sidetip": return mul(mix(self.X[1], self.X[0], .9 if "tip" in key.replace("side", "") else .6), .95 if (i + j) % 2 else 1.03)
        if r == "side": return self.bony(.25 + .55 * (1 - abs(nz - .5)) if face in ("top", "bottom") else .9, i, face)
        if r == "ring": return self.bony(.55 if (i // 3 + j // 2) % 2 else .3, 0, face) if face != "bottom" else self.ramp[1]
        if r == "club": f = .86 if rnd(i // 2, j // 2, len(key), 7) > .68 else 1.0; return mul(mix(self.ramp[2], self.X[0], .55 if m else .40), f * (1.08 if face == "top" else .86 if face == "bottom" else .97))
        if r == "leg":
            out = nr[0] * side > -.5; hi = y > 9; v = max(.38, min(.92, y / 30)); t = interp(self.TONE, v) if hi else 2.6
            if self.v == "arctic": t = 1.8 if hi else .8
            if out and hi and (math.floor(y) + math.floor(z / 2)) % 4 == 0: t += 1.0                                                                    # wrinkled scales, no armour
            col = T(t if out else t + 1, .5); return self.coat(col, x, y, z, .25) if hi and self.v == "desert" and out else col
        if r == "foot": return T((2.6 if self.v != "arctic" else .8) - (.6 if j == 0 else 0), .4)
        if r == "hoof": return mul((132, 118, 96) if self.v != "arctic" else (104, 100, 96), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.8, .4)
