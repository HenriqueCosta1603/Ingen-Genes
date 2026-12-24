"""InGen Genes, new dinosaur no. 43 - Gastonia burgei. Few sharp blocks. Outline measured on the skeletal by S. Hartman (only to take measurements), at 5 m: the mounted skeleton is 4.59 m long,
Paul (2010) gives 5 m and 1.9 t, Kirkland (1998) 6 m. Skull 295 x 283 mm (holotype, redescribed by Kinneer et al. 2016). Armour after the mounts of the BYU and the Price museum and Kirkland (1998).
Identity: a fan of flat triangular blades along each side from the neck to the tip of the tail, tall curved spikes standing on the shoulders, one solid shield of rosettes over the hips, a tail without a club.
Small details: short wide head with a domed roof bent downwards, nostrils far back, small horns behind the eye and on the cheek, half rings on the neck, blades that overlap like tiles, column legs with hoofed toes.
Against the Borealopelta, Euoplocephalus and Ankylosaurus: blades instead of plates on the flank, spikes that stand up, a smooth shield instead of rows, no club, no single long shoulder spine.
Fact: about 139 to 125 million years, Utah, in the same quarry as the Utahraptor; many skulls in one bone bed, so perhaps it lived in groups; blades of the tail closed like scissors (idea of Kirkland 1998).
Guess: that the tail really held and cut a leg, the exact number and place of the spikes (the skeletons were found apart), colours, longer spikes of the male."""
from kit67 import *
from skin import *
import gasto_head as GH
SP, HIP, SCALE, QUAD, LIKE = "gastonia", 17.0, .80, True, "ankylosaurus"
SHUT = (0, 0, 0); SHUTX = .9; DEADNECK = -12; PITCH = 26
FY = [12.4]
SHOW = ("walk", "run", "display", "attack", "eat", "call"); LABEL = dict(display="dá as costas e abre a tesoura", attack="fecha a cauda como tesoura", eat="come plantas baixas")
INFO = dict(clade="ORNITHISCHIAN", regions=["desert"], drops=[("minecraft:bone", 2, 5), ("minecraft:leather", 2, 4)], guide="desert",
    parts=dict(skull=4, jaw=3, tooth=4, spine=4, ribcage=3, pelvis=5, tail=5, forelimb=3, hindlimb=3, egg=1),
    java=["size(5.0, 1.35, 1.45, 0.46, 0.42)", "body(1900, 5.2, 9)", "armor(15)", "egg(EggSize.MEDIUM, 10800, 0xB08E5A, 0x3E2E24)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 20, 18, Defense.STAND)", "strike(9, 40)", "famousFor(SourceType.BONE)", "shears()"],
    pt=("Gastonia", "Cretáceo Inf. · Herbívoro", "A cauda fecha no flanco como tesoura, prende e corta a perna de quem ataca. Quem salta nela se espeta.\n\nDNA: Badlands. O osso fóssil é 3x mais provável de ser dele."),
    en=("Gastonia", "Early Cretaceous · Herbivore", "Its tail shuts on its flank like scissors and cuts the leg of an attacker. Leap on it and get spiked.\n\nDNA: Badlands. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.10, .60, .70, .14, .012, .8, 3.0, 14, WALK), run=(.48, .72, .50, .19, .020, 1.4, 2.6, 20, TROT), t=1.3, w=9, fight="club")
# z, y, up, down, half width; 20 px = 1 m
ST = dict(t5=(-53.8, 14.0, .6, .6, .7), t4=(-42.3, 12.9, 1.2, 1.4, 1.5), t3=(-30, 13.2, 2.1, 2.1, 2.7), t2=(-17, 15.4, 3.7, 3.6, 4.9), t1=(-7, 17.0, 4.8, 5.3, 8.4),
          h1=(2, 16.4, 5.9, 7.8, 10.6), b1=(12, 15.8, 6.9, 8.2, 10.4), b2=(21.5, 15.2, 6.2, 7.2, 8.4), b3=(27.5, 14.2, 4.0, 5.0, 5.8))
NK = dict(n0=(26, 14.4, 4.2, 5.0, 5.4), n1=(32.5, 12.5, 2.4, 2.6, 3.6), n2=(39.4, 12.2, 1.9, 1.9, 2.7))
PIV = dict(body=(0, 17), tail_1=(-7, 17.4), tail_2=(-17, 15.6), tail_3=(-30, 13.3), tail_4=(-42.3, 12.9), neck_1=(27, 14.4), neck_2=(32.5, 12.7), head=(39.2, 12.6))
WT = .58
Q = sorted(ST.values()); G = lambda i, v: interp([(s[0], s[i]) for s in Q], v)                    # noqa: E731


def at(z, f):
    """point on the back: f = share of the half width -> (x, y, tilt, slope)"""
    c, u, d, w = (G(i, z) for i in (1, 2, 3, 4)); sl = -math.degrees(math.atan2(G(1, z + 3) + G(2, z + 3) - G(1, z - 3) - G(2, z - 3), 6)); sh = (u - d) / 2 + .31 * (u + d)
    if f <= WT: return f * w, c + u, 0, sl
    t = (f - WT) / (1 - WT); return f * w, c + u + (sh - u) * t, math.degrees(math.atan2(u - sh, w * (1 - WT))), sl


def owner(z): return "neck_2" if z > 33 else "neck_1" if z > 28.5 else "body" if z > -7 else "tail_1" if z > -17 else "tail_2" if z > -30 else "tail_3" if z > -42.3 else "tail_4"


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


#        z, height of the row above the axis, length, width, swept back
FLANK = [(29.6, .4, 4.2, 4.6, 22, 0), (25.2, .2, 7.0, 6.0, 26, 1), (20.4, .0, 8.2, 6.0, 32, 1), (15.4, -.2, 6.6, 5.4, 36, 1), (10.8, -.3, 4.8, 4.6, 40, 0)]
TAIL = [(-10.0, .2, 6.6, 6.2, 34, 1), (-15.2, .2, 6.2, 5.6, 38, 1), (-20.6, .3, 5.2, 5.0, 42, 0), (-26.0, .3, 4.3, 4.4, 44, 0), (-31.4, .3, 3.4, 4.0, 46, 0), (-36.4, .3, 2.7, 3.4, 48, 0), (-41.2, .2, 2.1, 2.8, 50, 0), (-45.8, .1, 1.7, 2.4, 52, 0)]
#        z, share of the half width, height, thickness: spikes that stand on the shoulders, curved back
SPIKE = [(29.0, .55, 3.6, 2), (24.2, .52, 8.6, 3), (18.2, .56, 5.6, 3), (13.2, .56, 3.4, 2)]
OVAL = [(26.6, .16, 2), (21.4, .18, 3), (21.6, .84, 3), (16.4, .20, 3), (16.6, .84, 3), (12.0, .24, 3), (-10.2, .34, 3), (-14.4, .30, 3), (-19.4, .34, 2), (-24.6, .34, 2), (-30.8, .30, 1), (-35.6, .30, 1)]


def armour(bone):
    out = []; pz, py = PIV[bone]; N = sorted([*NK.values()]); wide = lambda z: G(4, z) if z < 27 else interp([(s[0], s[4]) for s in N], z); mid = lambda z: G(1, z) if z < 27 else interp([(s[0], s[1]) for s in N], z)      # noqa: E731
    for n, (z, h, L, W, b, old) in enumerate(FLANK):
        if owner(z) == bone: out += blade(f"fl{n}", wide(z) - .3, mid(z) + h - py, z - pz, L, W, b, -4, old)
    for n, (z, h, L, W, b, old) in enumerate(TAIL):
        if owner(z) == bone: out += blade(f"tb{n}", wide(z) - .2, mid(z) + h - py, z - pz, L, W, b, 6, old)
    for n, (z, f, h, t) in enumerate(SPIKE):
        if owner(z) != bone: continue
        if z < 27: x, y, _, _ = at(z, f)
        else: x, y = f * wide(z), mid(z) + 3.0
        y -= py; p = lambda o, u, b: (x + h * o, y + h * u, z - pz - h * b)                                                   # noqa: E731
        if h < 5: out += [*rod(f"sp{n}a", p(0, -.2, 0), p(.16, .45, 0), t, t + 1, "spine0"), *rod(f"sp{n}b", p(.16, .45, 0), p(.24, 1, .26), 1, max(1, t - 1), "spine1")]; continue
        out += [*rod(f"sp{n}a", p(0, -.1, 0), p(.14, .34, -.02), t, t + 1, "spine0"), *rod(f"sp{n}b", p(.14, .34, -.02), p(.27, .62, .08), t - 1, t, "spine1", -.05), *rod(f"sp{n}c", p(.27, .62, .08), p(.34, .84, .24), 1, 2, "spine2", .1),
                *rod(f"pm_sp{n}d", p(.34, .84, .24), p(.36, 1.02, .46), 1, 1, "spine2", -.02), *rod(f"pf_sp{n}d", p(.34, .84, .24), p(.35, .90, .32), 1, 1, "spine2", -.02)]
    for n, (z, f, s) in enumerate(OVAL):
        if owner(z) != bone: continue
        x, y, t, sl = at(z, f); out += pair(f"ov{n}", (s, 1, s + 1), (x, y - py + .1, z - pz), (sl, 0, t), "osteo")
    return out


def shield():
    """the plates over the hips are grown together into one lid: a top and two sloping sides, straight edges, a row of ovals along the rim"""
    out = []; z = 1.2; x, y, _, sl = at(z, .3); sl += 0; out.append(box("shield", (11, 1, 16), (0, y - 17 + .12, z), (sl, 0, 0), "shield"))
    x, y, t, _ = at(z, .80); out += pair("shields", (5, 1, 15), (x - .1, y - 17 + .1, z), (sl, 0, t), "shield")
    for n, zz in enumerate((7.0, 2.8, -1.4, -5.4)): out += pair(f"rim{n}", (3, 1, 3), (G(4, zz) - .3, G(1, zz) - 17 + 1.2, zz), (0, 45, -14), "osteo")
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
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1)) + ring("ring2", 3.0, 2.6, 7, 4) + armour("neck_1"))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 0)) + ring("ring1", 2.6, 2.1, 6, 3) + blade("fl9", 2.9, .2, 3.4, 3.0, 3.6, 18))
    A, B = PIV["neck_2"], PIV["head"]; GH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(dict(diag=1) if n == 1 else {})) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.2, FY[0], 23.0), (28, 0, 0), [box(f"{p}_sh", (5, 9, 7), (0, .6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 5, 5), (0, -4.2, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -5.6, 0), (-44, 0, 0), [box(f"{p}_fore", (4, 7, 5), (0, -1.9, .1), (0, 0, 0), "leg", -.1)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -5.2, .2), (16, 0, 0), [box(f"{p}_palm", (5, 3, 5), (0, -1.5, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.8, 2.6), (-.6, 2.9), (.6, 2.9), (1.8, 2.6)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.4, hip - 2.8, -.5), (-22, 0, 0), [box(f"{p}_th", (5, 11, 9), (k * .3, -1.8, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (4, 5, 6), (k * .2, -7.0, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -7.6, 0), (38, 0, 0), [box(f"{p}_calf", (4, 5, 5), (k * .1, -1.2, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (4, 5, 4), (0, -4.2, 0), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -6.0, 0), (-16, 0, 0), [box(f"{p}_sole", (5, 3, 6), (0, -1.5, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (2, 2, 2), (k * x, -2.0, z), (0, 0, 0), "hoof", .06) for i, (x, z) in enumerate(((-1.7, 3.1), (0, 3.6), (1.7, 3.1)))]])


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

    class Gasto(H.Maker):
        def attack(self):
            """the scissors: the tail swings out to the right, sweeps across to the left and shuts against the left flank, holds, presses twice and opens"""
            f, n, tl = self.stand, self.neck, self.tail; T = 2.3; low = lambda c, z=0: f(c, 0, fl=(z + .05, 0, 0), fr=(-z, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); back = n(-4, 0, -40, -20); k_ = lambda t: t / T      # noqa: E731
            shut = lambda q, b=-13: add(low(-.07), body(0, b, -3), back, tl(3, q))                                                               # noqa: E731
            k = [(0, f()), (k_(.18), add(low(-.06), body(0, 9), n(-4, 0, -22, -10), tl(6, -70))), (k_(.28), add(low(-.08), body(0, 11), back, tl(7, -84))), (k_(.45), add(low(-.07), body(0, -6), back, tl(5, 66))),
                 (k_(.62), shut(158, -14)), (k_(.80), shut(150)), (k_(.95), shut(162, -15)), (k_(1.15), shut(151)), (k_(1.32), shut(164, -15)), (k_(1.50), shut(156)), (k_(1.85), add(low(-.03), body(0, -4), n(0, 0, -14, -6), tl(3, 44))), (1, f())]
            self.put("attack", T, keyed(k), 92, False); self.hit = .45

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail; up = lambda x: max(0.0, x)                                             # noqa: E731
            # threat: rump to the enemy, low on its legs, the tail opens wide and claps halfway shut, it looks back over the shoulder
            clap = keyed([(0, tl(8, -40)), (.30, tl(8, 74)), (.36, tl(6, 66)), (.42, tl(8, 76)), (.72, tl(8, -62)), (.86, tl(9, -56)), (1, tl(8, -40))])
            self.put("display", 2.8, lambda t: add(f(-.10 + .008 * S(2 * t), 3, fl=(.08, 0, 0), fr=(.03, 0, 0)), body(0, -4 * S(t)), n(-4, 2, -46 - 5 * S(t + .2), -22), jaw(8 * up(S(3 * t))), clap(t)), 56)
    return Gasto(sp)


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


class Coat(Skin):
    """forest: a box turtle, dark brown with yellow rays on every plate; desert: an armadillo girdled lizard, straw plates with dark feet over a sand body; tundra: an echidna, almost black with ivory blades"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(36, 30, 24), (56, 45, 33), (78, 62, 43), (100, 81, 55), (126, 103, 70), (168, 142, 98), (196, 172, 126)],
            ("forest", 0): [(56, 50, 43), (76, 67, 57), (96, 85, 72), (116, 104, 88), (138, 125, 106), (170, 156, 133), (192, 179, 156)],
            ("desert", 1): [(92, 64, 42), (128, 91, 56), (160, 118, 72), (184, 142, 90), (204, 166, 112), (226, 198, 150), (238, 217, 178)],
            ("desert", 0): [(104, 88, 72), (132, 113, 93), (156, 136, 113), (175, 155, 131), (192, 174, 150), (212, 197, 174), (226, 214, 194)],
            ("arctic", 1): [(28, 26, 27), (42, 39, 39), (58, 53, 51), (76, 69, 65), (98, 89, 82), (134, 123, 112), (164, 153, 140)],
            ("arctic", 0): [(56, 53, 52), (74, 70, 68), (92, 87, 84), (110, 104, 100), (130, 123, 118), (160, 152, 146), (182, 175, 168)]}
    HEADC = {("forest", 1): ((0, 0, 0), (178, 106, 58)), ("forest", 0): ((0, 0, 0), (168, 112, 70)), ("desert", 1): ((0, 0, 0), (146, 140, 82)), ("desert", 0): ((0, 0, 0), (136, 130, 96)),
             ("arctic", 1): ((0, 0, 0), (176, 152, 96)), ("arctic", 0): ((0, 0, 0), (152, 138, 104))}
    # pale of a plate, its foot, horn of the blades, skin between the plates
    X_ = {("forest", 1): ((206, 164, 62), (60, 46, 32), (222, 190, 104), (44, 36, 28)), ("forest", 0): ((170, 148, 102), (78, 68, 56), (188, 168, 126), (66, 58, 49)),
          ("desert", 1): ((226, 186, 100), (104, 66, 42), (236, 208, 140), (116, 80, 50)), ("desert", 0): ((200, 178, 138), (120, 98, 78), (214, 196, 160), (122, 103, 84)),
          ("arctic", 1): ((186, 172, 144), (52, 47, 45), (226, 214, 184), (36, 33, 33)), ("arctic", 0): ((166, 156, 142), (82, 77, 74), (198, 188, 172), (66, 62, 60))}
    HORN = (62, 54, 47)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]

    def rosette(self, a, b):
        """grown-together plates: a big one in the middle of two rings of small ones; a, b = place on the shield"""
        r = math.floor(b / 5); a += 2.5 * (r % 2); u, w = a % 5 - 2.5, b % 5 - 2.5; d = max(abs(u), abs(w)); X = self.X
        if d < .9: return mix(X[1], X[0], .92)
        if d < 1.6: return mix(X[1], X[0], .22) if self.v != "forest" else mix(X[1], X[0], .75 if abs(abs(u) - abs(w)) < .5 or min(abs(u), abs(w)) < .4 else .1)
        return mul(mix(X[1], X[0], .34 + .22 * rnd(math.floor(a), math.floor(b), 5)), .92)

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
        if r == "shield": return self.rosette(abs(x) + (0 if key == "shield" else 1), z + 40) if face == "top" else mix(X[1], X[0], .3)
        if r == "osteo":
            u = nx if face in ("top", "bottom") else ny; ridge = face == "top" and abs(u - .5) < .26; return mul(X[0] if ridge else mix(X[1], X[0], .25), .94 if (i + j) % 3 == 2 else 1)
        if r.startswith("blade"):                                                                                             # dark foot, horn towards the edge and the tip
            k = {"0": .12, "1": .55, "2": .95}[r[-1]]; k += .34 * (abs(q[0]) and (nx if side > 0 else 1 - nx)) if r != "blade2" and face in ("top", "bottom") else 0
            ray = self.v == "forest" and face == "top" and (j % 3 == 1) and r != "blade2"; t = max(0, min(1, k + (.35 if ray else 0) - (.10 if (i + j) % 3 == 0 else 0)))
            if self.v == "arctic" and r == "blade2" and self.male: return X[1]                                               # black tip of the quill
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
