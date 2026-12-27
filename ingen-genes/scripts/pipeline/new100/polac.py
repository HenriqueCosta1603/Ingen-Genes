"""InGen Genes, new dinosaur no. 83 - Polacanthus foxii. Few sharp blocks. No skeletal drawing of the whole animal exists: trunk and legs follow the Gastonia measured for no. 43, corrected with the bones of the Isle of Wight
(femur 555 mm, shield 1.08 m wide and 90 cm long, Hulke 1881, 1887) and with the restoration by Blows (1987, fig. 10); all heights of spines and plates are from his tables (90 to 392 mm on the back, 70 to 280 mm on the tail). 5 m (Naish and Martill 2001).
Identity: one solid lid of bone over the hips, wider than the chest; two rows of tall three-sided spines from the nape to the shoulders, the tallest over the shoulder, then shorter again; two rows of upright plates that lean back along the whole tail.
Small details: hook-like broad feet of the spines, a short fringe of flat spines on the shoulder, keeled ovals in four rows a side on the lid, hind legs longer than the front ones, no club.
Against the Gastonia: spines and tail plates stand up instead of lying flat to the side, narrow chest, longer hind legs, long narrow head.
Fact: about 130 to 125 million years, Wessex Formation, wet lowland with rivers. Guess: head (only two pieces known), colours, thicker spines of the male (Blows thinks of it too), and that it shut a gap with its rump and crushed what pushed in, after wombats, which do both."""
from kit67 import *
from skin import *
import polac_head as GH
SP, HIP, SCALE, QUAD, LIKE = "polacanthus", 18.0, .80, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = .9; DEADNECK = -12; PITCH = 24
FY = [12.4]
SHOW = ("walk", "run", "plug", "slam", "attack", "eat"); LABEL = dict(plug="fecha a passagem com o quadril", slam="esmaga com o escudo", attack="gira e bate com o quadril", eat="come plantas baixas")
INFO = dict(clade="ORNITHISCHIAN", regions=["swamp"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=5, jaw=5, tooth=4, spine=3, ribcage=3, pelvis=2, tail=3, forelimb=5, hindlimb=3, egg=1),
    java=["size(5.0, 1.35, 1.45, 0.48, 0.42)", "body(1800, 5.4, 9)", "armor(14)", "egg(EggSize.MEDIUM, 10800, 0x6E7A5C, 0xD8CDB0)",
          "life(Diet.HERBIVORE, Social.PAIR, Hunt.NONE, Activity.DIURNAL, 22, 16, Defense.STAND)", "strike(12, 34)", "famousFor(SourceType.BONE)", "plugs()"],
    pt=("Polacanthus", "Cretáceo Inf. · Herbívoro", "À noite fecha a entrada do abrigo com o escudo do quadril. Quem força a passagem é esmagado. Clique de mão vazia e ele dá licença.\n\nDNA: Pântanos. O osso fóssil é 3x mais provável de ser dele."),
    en=("Polacanthus", "Early Cretaceous · Herbivore", "At night it shuts the way into a shelter with its hip shield and crushes what pushes in. Click with an empty hand and it steps aside.\n\nDNA: Swamps. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.10, .60, .70, .14, .012, .9, 3.0, 15, WALK), run=(.48, .74, .50, .19, .020, 1.6, 2.6, 22, TROT), t=1.3, w=9, fight="club")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-55, 13.0, .6, .6, .7), t4=(-43, 12.5, 1.2, 1.3, 1.5), t3=(-30.5, 13.2, 2.1, 2.1, 2.6), t2=(-17.5, 15.6, 3.7, 3.5, 4.5), t1=(-8.5, 17.2, 5.0, 5.0, 7.8),
          h1=(1, 16.6, 6.0, 6.8, 9.6), b1=(11.5, 15.4, 6.2, 7.0, 9.0), b2=(21.5, 14.0, 5.4, 6.4, 7.2), b3=(27.5, 13.0, 3.8, 4.6, 5.2))
NK = dict(n0=(26, 13.2, 4.0, 4.6, 4.9), n1=(33, 11.6, 2.5, 2.7, 3.5), n2=(40.5, 11.4, 1.9, 1.9, 2.6))
PIV = dict(body=(0, 17), tail_1=(-8.5, 17.4), tail_2=(-17.5, 15.8), tail_3=(-30.5, 13.3), tail_4=(-43, 12.5), neck_1=(27, 13.2), neck_2=(33, 11.8), head=(40.3, 11.8))
WT = .58
Q = sorted(ST.values()); G = lambda i, v: interp([(s[0], s[i]) for s in Q], v)                    # noqa: E731


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    c, u, d, w = (G(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(G(1, z + 3) + G(2, z + 3) - G(1, z - 3) - G(2, z - 3), 6)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def rod(key, a, b, w, h, role, inf=0.0):
    """tapering spines are chains of these: a bar from a to b (x, y, z) on both sides"""
    a, b = np.array(a, float), np.array(b, float); f = (b - a) / np.linalg.norm(b - a); X = np.cross([0, 1, 0], f); X /= np.linalg.norm(X); Y = np.cross(f, X)
    return pair(key, (w, h, np.linalg.norm(b - a) + .8), (a + b) / 2, euler(np.column_stack([X, Y, f])), role, inf)



def blade(key, x, y, z, L, W, back, droop=0.0, old=0):
    """flat triangular plate that stands out sideways: three steps, the tip swept back; old = longer tip of the male"""
    a = math.radians(back); d = math.radians(droop); D_ = np.array([math.cos(a) * math.cos(d), -math.sin(d), -math.sin(a)]); F = np.array([math.sin(a), 0, math.cos(a)]); p = np.array([x, y, z], float); r = (0, back, -droop); out = []; at_ = -1.0
    steps = ((.40, 1.0), (.27, .70), (.22, .42), (.17, .2)) if L > 4 else ((.48, 1.0), (.32, .62), (.26, .3))
    for n, (l, w) in enumerate(steps):
        l = l * L + (1 if not n else .3); w = max(1, w * W); c = p + D_ * (at_ + l / 2) - F * (W - w) * .36 + np.array([0, .05 * n, 0]); out += pair(f"{key}_{n}", (l, 1, w), tuple(c), r, f"blade{min(2, n)}", -.12 * n); at_ += l - .3
    if old: c = p + D_ * (at_ + .5) - F * (W - 1) * .36 + np.array([0, .2, 0]); out += pair(f"pm_{key}_5", (1.6, 1, 1), tuple(c), r, "blade2", -.42)
    return out


def owner(z): return "neck_2" if z > 33 else "neck_1" if z > 28.5 else "body" if z > -8.5 else "tail_1" if z > -17.5 else "tail_2" if z > -30.5 else "tail_3" if z > -43 else "tail_4"


#        z, share of the half width, height: the two rows of spines, one row a side, 90 to 392 mm
SPIKE = [(37.4, .55, 1.8), (33.8, .58, 3.0), (29.6, .60, 4.8), (24.8, .60, 8.0), (20.0, .60, 7.0), (15.6, .60, 5.0), (12.2, .62, 2.4)]
#        z, height, length of the foot: plates of the tail, the first one with a drawn-out tip
PLATE = [(-10.8, 5.6, 4.8), (-15.4, 5.0, 4.6), (-19.8, 4.6, 4.2), (-24.0, 4.2, 4.0), (-28.0, 3.6, 3.8), (-31.8, 3.0, 3.6), (-35.6, 2.5, 3.4), (-39.4, 2.0, 3.0), (-43.6, 1.6, 2.8), (-47.4, 1.2, 2.4), (-50.8, .9, 2.0)]
#        fringe of flat spines low on the shoulder: z, height above the axis, length, width, swept back, only the male has the last step
FLANK = [(26.4, -.6, 3.8, 3.6, 30, 1), (22.0, -.9, 3.6, 3.4, 36, 1), (17.4, -1.0, 2.8, 3.0, 42, 0)]
OVAL = [(27.0, .16, 2), (22.4, .18, 2), (22.2, .90, 3), (17.8, .20, 3), (17.8, .90, 3), (13.4, .22, 2), (13.0, .92, 3), (-13.0, .86, 2), (-18.0, .88, 2), (-23.0, .90, 2)]


def armour(bone):
    out = []; pz, py = PIV[bone]; N = sorted([*NK.values()]); on = lambda i, z: G(i, z) if z < 27 else interp([(s[0], s[i]) for s in N], z)                      # noqa: E731
    for n, (z, h, L, W, b, old) in enumerate(FLANK):
        if owner(z) == bone: out += blade(f"fl{n}", on(4, z) - .5, on(1, z) + h - py, z - pz, L, W, b, -8, old)
    for n, (z, f, h) in enumerate(SPIKE):
        if owner(z) != bone: continue
        if z < 27: x, y, _, _ = at(z, f)
        else: x, y = f * on(4, z), on(1, z) + on(2, z) * .86
        y -= py; p = lambda o, u, b: (x + h * o, y + h * u, z - pz - h * b)                                                   # noqa: E731
        if h < 2.6: out += [*rod(f"sp{n}a", p(0, -.3, 0), p(.2, .55, .02), 2, 3, "spine0"), *rod(f"sp{n}b", p(.2, .55, .02), p(.32, 1, .16), 1, 1, "spine1")]; continue
        if h < 5.5: out += [*rod(f"sp{n}a", p(0, -.2, 0), p(.17, .36, .0), 2, 4, "spine0"), *rod(f"sp{n}b", p(.17, .36, .0), p(.31, .70, .07), 2, 3, "spine1", -.1), *rod(f"sp{n}c", p(.31, .70, .07), p(.42, 1, .22), 1, 1, "spine2", .1)]; continue
        out += [*rod(f"sp{n}a", p(0, -.12, 0), p(.12, .26, -.01), 3, 5, "spine0"), *rod(f"sp{n}b", p(.12, .26, -.01), p(.23, .52, .03), 2, 4, "spine1"), *rod(f"sp{n}c", p(.23, .52, .03), p(.33, .76, .11), 2, 2, "spine1", -.12),
                *rod(f"sp{n}d", p(.33, .76, .11), p(.41, .95, .22), 1, 1, "spine2", .12), *rod(f"pm_sp{n}e", p(.41, .95, .22), p(.45, 1.08, .34), 1, 1, "spine2", -.06), *rod(f"pm_sp{n}k", p(.06, .0, -.20), p(.18, .34, -.12), 1, 2, "spine0", .02)]
    for n, (z, h, L) in enumerate(PLATE):
        if owner(z) != bone: continue
        x, y = .42 * G(4, z), G(1, z) + G(2, z) * .9 - py; p = lambda o, u, b: (x + h * o, y + h * u, z - pz - b); w = 2 if n < 3 else 1             # noqa: E731
        if h < 2.2: out += rod(f"pl{n}a", p(0, -.4, 0), p(.24, .95, .5), 1, max(2, round(L * .8)), "blade1", -.02 * n); continue
        out += [*rod(f"pl{n}a", p(0, -.2, 0), p(.12, .34, .5), w, round(L), "blade0"), *rod(f"pl{n}b", p(.12, .34, .8), p(.24, .68, 1.6), 1, max(2, round(L * .62)), "blade1", .06 if w == 1 else 0),
                *rod(f"pl{n}c", p(.24, .68, 1.9), p(.36, 1.0 if n else 1.12, 3.0), 1, 1 if L < 4 else 2, "blade2", -.05)]
    for n, (z, f, s) in enumerate(OVAL):
        if owner(z) != bone: continue
        x, y, t, sl = at(z, f); out += pair(f"ov{n}", (s, 1, s + 1), (x, y - py + .1, z - pz), (sl, 0, t), "osteo")
    return out


def shield():
    """the lid over the hips, 18 long and 21.6 wide: a flat top, two sloping sides, a thick rim that stands out over the flank, keeled ovals in rows"""
    out = []; z = 1.0; _, y, _, sl = at(z, .3); out.append(box("shield", (12, 2, 18), (0, y - 17 - .15, z), (sl, 0, 0), "shield"))
    x, y, t, _ = at(z, .82); out += pair("shields", (6, 2, 17), (x + .15, y - 17 - .1, z), (sl, 0, t), "shield"); e = G(4, z)
    out += pair("shielde", (2, 3, 16), (e + .1, G(1, z) - 17 + 1.9, z), (sl, 0, 10), "shield", .06)
    for r, (f, zs, s) in enumerate(((.17, (7.0, 1.6, -4.0), 2), (.46, (4.6, -1.0, -6.0), 2), (.80, (7.0, 2.4, -2.2), 3))):
        for n, zz in enumerate(zs): x, y, t, q = at(zz, f); out += pair(f"kl{r}{n}", (s - (s > 2), 1, s + 1), (x + (.3 if r > 1 else 0), y - 17 + 1.0 + (.1 if r > 1 else 0), zz), (q, 0, t), "osteo", -.03 * n)
    for n, zz in enumerate((7.6, 3.6, -.6, -4.8)): out += pair(f"rim{n}", (2, 2, 3), (e + .7 - abs(zz) * .05, G(1, zz) - 17 + 1.0, zz), (0, 0, -20), "osteo")
    return out


def ring(key, z, y0, w, h):
    """half ring on the neck: two pieces that meet in the middle, each with a keel"""
    return [*pair(key, (w / 2 + .3, 1, 4), (w / 4, y0, z), (6, 0, -8), "ring"), *pair(key + "s", (1, h, 4), (w / 2 + .5, y0 - h / 2 + .1, z), (0, 0, 14), "ring"), *pair(key + "k", (1, 2, 3), (w * .30, y0 + .9, z - .3), (8, 0, -14), "osteo")]


def build(hip=HIP):
    m = D.Model(SP, 1.6, shadow=1.2); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .94, wb=.66 if side else .80), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), diag=1), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), diag=1), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), diag=1), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), diag=1),
        *armour("body"), *shield()])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + ring("ring2", 3.0, 2.5, 6, 3) + armour("neck_1"))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 0)) + ring("ring1", 3.6, 2.0, 5, 3) + armour("neck_2"))
    A, B = PIV["neck_2"], PIV["head"]; GH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(dict(diag=1) if n == 1 else {})) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.6, FY[0], 23.0), (28, 0, 0), [box(f"{p}_sh", (4, 9, 7), (0, .6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 5, 5), (0, -4.2, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -5.6, 0), (-44, 0, 0), [box(f"{p}_fore", (3, 7, 4), (0, -1.9, .1), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.2, .2), (16, 0, 0), [box(f"{p}_palm", (4, 3, 4), (0, -1.5, .4), (0, 0, 0), "foot", .1),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 2.1), (-.6, 2.5), (.6, 2.5), (1.7, 2.1)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.0, hip - 2.6, -.5), (-24, 0, 0), [box(f"{p}_th", (5, 12, 9), (k * .2, -2.0, 0), (4, 0, 0), "leg", -.05), box(f"{p}_kn", (4, 5, 6), (k * .2, -7.4, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -8.4, 0), (42, 0, 0), [box(f"{p}_calf", (4, 5, 5), (k * .1, -1.2, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (3, 6, 4), (0, -4.6, 0), (0, 0, 0), "leg", .1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -7.0, 0), (-18, 0, 0), [box(f"{p}_sole", (4, 3, 5), (0, -1.5, .5), (0, 0, 0), "foot", .15),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", -.1) for i, (x, z) in enumerate(((-1.6, 2.6), (0, 3.2), (1.6, 2.6)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed

    class Polac(H.Maker):
        def heave(self, at, T):
            """the blow with the lid: down on the hind legs, then up and back with everything they have; at = seconds of the blow"""
            f, tl = self.stand, self.tail; k = lambda t: max(0.0, min(1.0, (at + t) / T)); out = lambda c, p, z: f(c, p, fl=(z, 0, 0), fr=(z - .05, 0, 0), bl=(-.04, 0, 0), br=(-.02, 0, 0))      # noqa: E731
            return [(k(-.20), add(out(-.20, -7, .02), tl(-6, 12))), (k(-.08), add(out(-.21, -8, .02), tl(-8, 10))), (k(0), add(out(.03, 9, .10), tl(20, -8))), (k(.10), add(out(.02, 10, .10), tl(26, -12))), (k(.30), add(out(-.10, 1, .06), tl(2, 6)))]

        def attack(self):
            """turns round on the spot and drives the hips up into the enemy"""
            f, n, tl = self.stand, self.neck, self.tail; T, hit = 1.6, .60; w = lambda a, p: add(p, H.spin(a), n(6, 0, -18, -14))                       # noqa: E731
            h = self.heave(hit, T); turn = (120, 146, 152, 150, 138)
            self.put("attack", T, keyed([(0, f()), (.10, add(f(-.05, 0), H.spin(24), tl(2, -30))), *[(t, w(a, p)) for a, (t, p) in zip(turn, h)], (.80, add(f(-.03, 0), H.spin(52), tl(2, 24))), (1, f())]), 64, False); self.hit = hit

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail; low = dict(fl=(.05, 0, 0), fr=(.0, 0, 0), bl=(-.05, 0, 0), br=(-.02, 0, 0))
            # threat: head low, rolls from side to side so that every spine is seen, tail sweeping
            self.put("display", 2.4, lambda t: add(f(-.09 + .008 * S(2 * t), 4, **low), body(0, 5 * S(t), 4 * S(t + .2)), n(10, 2, 8 * S(t), 6 * S(t)), jaw(6 * max(0.0, S(3 * t))), tl(5, 46, t)), 48)
            # "plug": the lid towards the enemy, braced, listens over one shoulder and then the other, leans back now and then
            look = keyed([(0, n(6, 2)), (.08, n(6, 2)), (.16, n(2, -2, -40, -24)), (.36, n(2, -2, -40, -24)), (.46, n(8, 4)), (.60, n(2, -2, 40, 24)), (.80, n(2, -2, 40, 24)), (.90, n(6, 2)), (1, n(6, 2))])
            lean = keyed([(0, f(-.08, -1, **low)), (.40, f(-.08, -1, **low)), (.46, f(-.12, -3, **low)), (.54, f(-.12, -3, **low)), (.60, f(-.08, -1, **low)), (1, f(-.08, -1, **low))])
            self.put("plug", 7.0, lambda t: add(lean(t), {"body": [.4 * S(4 * t), 0, .5 * S(2 * t)]}, look(t), tl(3, 16, t)), 112)
            # "slam": the blow with nobody turning round, for the one behind it in the gap
            T = 1.1; q = n(4, 0, -30, -20)
            self.put("slam", T, keyed([(0, add(f(-.08, -1, **low), n(6, 2), tl(3, 0))), *[(t, add(p, q)) for t, p in self.heave(.36, T)], (1, add(f(-.08, -1, **low), n(6, 2), tl(3, 0)))]), 44, False)
    return Polac(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: a crocodile lizard, olive brown with rust on the flank under a lid of old bone; desert: a spiny lizard, clay with sandy armour; tundra: a snapping turtle under frost, slate with ash grey armour"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(30, 33, 24), (46, 49, 34), (66, 67, 45), (92, 84, 54), (134, 88, 54), (172, 134, 88), (196, 172, 126)],
            ("forest", 0): [(48, 49, 40), (64, 65, 52), (84, 83, 66), (104, 100, 79), (126, 114, 90), (160, 146, 118), (184, 172, 146)],
            ("desert", 1): [(84, 50, 36), (118, 70, 47), (148, 92, 60), (172, 114, 76), (194, 142, 100), (222, 188, 146), (236, 212, 178)],
            ("desert", 0): [(100, 78, 63), (126, 100, 80), (148, 121, 98), (168, 142, 117), (186, 163, 138), (208, 191, 168), (224, 211, 192)],
            ("arctic", 1): [(33, 38, 44), (47, 54, 61), (65, 73, 80), (86, 94, 100), (112, 118, 121), (160, 163, 162), (194, 195, 191)],
            ("arctic", 0): [(62, 63, 64), (80, 81, 82), (99, 100, 100), (118, 118, 117), (140, 139, 136), (174, 172, 167), (198, 196, 190)]}
    HEADC = {("forest", 1): ((0, 0, 0), (186, 142, 66)), ("forest", 0): ((0, 0, 0), (158, 126, 78)), ("desert", 1): ((0, 0, 0), (170, 148, 84)), ("desert", 0): ((0, 0, 0), (150, 132, 96)),
             ("arctic", 1): ((0, 0, 0), (170, 158, 110)), ("arctic", 0): ((0, 0, 0), (150, 140, 112))}
    # pale of a plate, its foot, horn of the spines, skin between the plates
    X_ = {("forest", 1): ((178, 168, 126), (70, 66, 46), (222, 206, 158), (44, 45, 32)), ("forest", 0): ((156, 148, 120), (78, 75, 60), (192, 180, 148), (62, 61, 49)),
          ("desert", 1): ((224, 190, 140), (120, 76, 52), (240, 218, 178), (104, 62, 43)), ("desert", 0): ((204, 182, 150), (124, 100, 80), (220, 204, 176), (114, 91, 73)),
          ("arctic", 1): ((176, 180, 178), (66, 73, 79), (222, 222, 212), (44, 50, 57)), ("arctic", 0): ((162, 162, 157), (84, 85, 85), (198, 196, 186), (74, 75, 76))}
    HORN = (60, 54, 46)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def pebbles(self, a, b):
        """the surface of the lid (Blows 1987, fig. 9): round knobs of many sizes close together, dark in between; a, b = place on it"""
        best = (9.0, 0, 0); second = 9.0; X = self.X; c = 2.6
        for u in range(int(a // c) - 1, int(a // c) + 2):
            for w in range(int(b // c) - 1, int(b // c) + 2):
                p = (u + .2 + .6 * rnd(u, w, 21)) * c, (w + .2 + .6 * rnd(u, w, 22)) * c; d = math.hypot(a - p[0], b - p[1])
                if d < best[0]: second = best[0]; best = (d, u, w)
                elif d < second: second = d
        gap = second - best[0]
        if gap < .5: return mix(X[1], X[0], .34)
        return mul(mix(X[1], X[0], min(1, .72 + .22 * rnd(best[1], best[2], 23) + (.14 if best[0] < .8 else 0))), 1)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return GH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; X = self.X
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp)                                                        # noqa: E731
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); t = interp(self.TONE, max(0, min(1, v - self.LOW[self.v])))
            if v > .52 + .06 * (vnoise(x, y, z, 5, 3) - .5):                                                                 # small round scutes in the skin between the big ones
                peb = rnd(math.floor(x * 1.01), math.floor(z), 7 + math.floor(y)); return mix(X[3], X[0], .30 + .25 * peb) if peb > .62 else mul(mix(T(t), X[3], .45), 1.0)
            if .26 < v < .52 and rnd(math.floor(x + y), math.floor(z), 3) > .88: t += .8
            return T(t)
        if r == "shield": return self.pebbles(abs(x) + 30, z + 40) if face == "top" else self.pebbles(abs(y) * 1.3 + 60, z + 40) if key == "shielde" and face in ("east", "west") else mix(X[1], X[0], .45)
        if r == "osteo":
            u = nx if face in ("top", "bottom") else ny; ridge = face == "top" and abs(u - .5) < .26; return mul((mix(X[0], X[2], .45) if key.startswith(("kl", "rim")) else X[0]) if ridge else mix(X[1], X[0], .5 if key.startswith(("kl", "rim")) else .25), .94 if (i + j) % 3 == 2 else 1)
        if r.startswith("blade"):                                                                                             # dark foot, horn towards the edge and the tip
            k = {"0": .12, "1": .55, "2": .95}[r[-1]]; k += .34 * (abs(q[0]) and (nx if side > 0 else 1 - nx)) if r != "blade2" and face in ("top", "bottom") else 0
            ray = False; t = max(0, min(1, k + (.35 if ray else 0) - (.10 if (i + j) % 3 == 0 else 0)))
            return mul(mix(X[1], X[2], t), 1.0 if face == "top" else .80 if face == "bottom" else .92)
        if r.startswith("spine"):
            t = {"0": .08, "1": .6, "2": 1.0}[r[-1]] + (.3 * (1 - ny) if face in ("front", "back", "east", "west") and r == "spine0" else 0)
            return mul(mix(X[1], X[2], min(1, t)), (1.05 if nr[1] > .4 else .92) * (.95 if (i + j) % 4 == 0 else 1))
        if r == "ring": return mul(mix(X[1], X[0], .5 if (i // 2 + j // 2) % 2 else .26), 1.04 if face == "top" else .94)
        if r == "leg":
            out = nr[0] * side > -.5; v = max(.36, min(.78, y / 24)); t = interp(self.TONE, v) if y > 8 else 3.0
            if out and rnd(math.floor(z), math.floor(y), 9) > .84 and y > 5: return mix(X[1], X[0], .55)                       # scattered scutes on the outer side
            return T(t if out else t + .8, .4)
        if r == "foot": return T(2.8 - (.6 if j == 0 else 0), .4)
        if r == "hoof": return mul(mix(self.HORN, X[2], .25), 1.1 if face == "top" else .84 if j == rh - 1 else 1)
        return T(2.6)
