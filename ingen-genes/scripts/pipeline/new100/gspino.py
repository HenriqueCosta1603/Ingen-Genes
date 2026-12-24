"""InGen Genes, new dinosaur no. 32 - Gigantspinosaurus sichuanensis. Few sharp blocks; outline measured on the silhouette by C. Ashbridge (phylopic.org, CC BY-SA 3.0, only to take
measurements); limbs after the bones of the holotype ZDM 0019 (Li Ning et al. 2024: humerus 424 mm, ulna 372 mm).
Identity: one gigantic spine on each shoulder, twice as long as the shoulder blade, that leaves the body sideways and sweeps back and up over the flank like the horn of a buffalo.
Small details: small, narrow, three-cornered plates in PAIRS from the neck to the tail, two pairs of tail spikes, very broad hips and belly, stout fore legs, small low head, matte skin with rosettes of scales.
Against the Kentrosaurus: no spikes on back or hips, shoulder spine three times as large and curved, longer fore legs, back almost level. Against the Stegosaurus: half as long, small paired plates.
Fact: 4.2 m, about 700 kg, small plates, giant spines with a broad flat foot, rosettes in the skin print of the left shoulder, Zigong (China), Late Jurassic.
Disputed: how the spine was turned (the first mount had it upside down; Ford 2006); that it swept out, back and up is the usual reading today.
Guess: skull roof, colours, longer spine of the male, that it put its side between its young and a hunter."""
from kit67 import *
from skin import *
import stego as K67
import gspino_head as GH
from borea import rod
SP, HIP, SCALE, QUAD, LIKE = "gigantspinosaurus", 29.0, .585, True, "stegosaurus"
SHUT = (0, 0, 0); SHUTX = .92; DEADNECK = -18; PITCH = 15
FY = [21.0]
SHOW = ("walk", "run", "flank", "shove", "attack", "eat"); LABEL = dict(flank="aponta o espinho do ombro", shove="crava o espinho de lado", attack="cauda em quem vem por trás", eat="come plantas baixas")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 2, 4), ("minecraft:leather", 1, 3)], guide="forest",
    parts=dict(skull=2, jaw=4, tooth=4, spine=6, ribcage=3, pelvis=3, tail=3, forelimb=4, hindlimb=3, egg=1),
    java=["size(4.2, 1.75, 1.4, 0.50, 0.45)", "body(700, 5.5, 13)", "armor(5)", "egg(EggSize.MEDIUM, 9000, 0x8A3A20, 0xECD6B4)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 22, Defense.STAND)", "strike(7, 22)", "famousFor(SourceType.BONE)", "flanks()"],
    pt=("Gigantspinossauro", "Jurássico Sup. · Herbívoro", "Fica de lado, entre o filhote e o caçador, e crava o espinho do ombro. Ataque pela frente, longe dos lados.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Gigantspinosaurus", "Late Jurassic · Herbivore", "Stands side on between its young and a hunter and drives its shoulder spine in. Attack it from the front.\n\nDNA: Forest. Fossil bones are 3x more likely to be his."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.12, .48, .70, .13, .010, .9, 2.8, 15, WALK), run=(.52, .62, .50, .18, .020, 1.5, 2.4, 20, TROT), t=1.2, w=9, fight="spikes")
# z, y, up, down, half width; 13.8 px of the silhouette = 1
ST = dict(t5=(-57, 18.6, .8, .8, .7), t4=(-47, 21.9, 1.8, 1.7, 1.5), t3=(-35, 26.0, 3.2, 3.4, 2.8), t2=(-22, 29.9, 5.2, 5.4, 4.6), t1=(-9, 31.0, 6.5, 8.4, 7.4),
          h1=(1, 30.0, 8.4, 13.4, 9.6), b1=(11, 29.0, 9.3, 13.6, 10.0), b2=(21, 28.2, 9.3, 12.4, 8.4), b3=(29, 26.8, 6.8, 8.6, 5.6))
NK = dict(n0=(27, 27.0, 7.0, 8.8, 5.4), n1=(36, 27.9, 3.8, 4.2, 3.2), n2=(43.8, 29.8, 2.4, 2.6, 2.0))
PIV = dict(body=(0, 29), tail_1=(-9, 31), tail_2=(-22, 29.9), tail_3=(-35, 26.0), tail_4=(-47, 21.9), neck_1=(28, 27.2), neck_2=(36, 27.9), head=(43.6, 30.1))
WT = .62
# one row = one pair of plates: bone, z, height, width, lean backwards, splay outwards (degrees); last two rows are the spikes of the tail
ROW = [("neck_2", 42.0, 3, 2, 14, 12), ("neck_2", 38.4, 3, 2, 14, 13), ("neck_1", 34.4, 4, 3, 14, 14), ("neck_1", 30.4, 5, 3, 10, 15), ("body", 25.6, 5, 3, 6, 16), ("body", 20.4, 6, 3, 8, 16), ("body", 14.6, 6, 4, 12, 16), ("body", 8.6, 7, 4, 16, 16),
       ("body", 2.4, 7, 4, 20, 16), ("body", -4.2, 6, 4, 22, 16), ("tail_1", -12.0, 6, 3, 24, 16), ("tail_1", -18.2, 5, 3, 24, 17), ("tail_2", -24.6, 5, 3, 26, 18), ("tail_2", -30.0, 4, 3, 28, 18), ("tail_3", -35.8, 3, 2, 30, 18), ("tail_3", -40.4, 3, 2, 32, 18),
       ("tail_3", -45.6, 14, 2, 58, 34), ("tail_4", -52.6, 15, 2, 76, 36)]
SPK = 16


def ridge(z):
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"]]); return interp([(s[0], s[1] + s[2]) for s in q], z)


def turned(lean, splay):
    """axes of a plate: across, along, forwards"""
    s, b = math.radians(splay), math.radians(lean); d = np.array([math.sin(s), math.cos(s) * math.cos(b), -math.cos(s) * math.sin(b)]); f = np.array([0, math.sin(b), math.cos(b)])
    return np.cross(d, f), d, f


def turned_(lean, splay): return euler(np.column_stack(turned(lean, splay)))


def armour(bone):
    out = []; pz, py = PIV[bone]
    for n, (b, z, h, w, lean, splay) in enumerate(ROW):
        if b != bone: continue
        hw = interp([(s[0], s[4]) for s in sorted([*ST.values(), NK["n1"], NK["n2"]])], z)
        p = np.array([max(.9, min(3.0, hw * .32)), ridge(z) - py - (.6 if n < SPK else 1.2), z - pz]); X, d, f = turned(lean, splay); R = euler(np.column_stack([X, d, f])); tag = dict(row=n)
        if n < SPK:                                                                              # plate: two slabs that meet in a point, one along the straight rear edge, one along the sloping front edge
            b = max(1, w - 2); t = math.atan2(w - b * .5 - .6, h); a = max(1, round(w * .5)); u, v = d * math.cos(t) - f * math.sin(t), f * math.cos(t) + d * math.sin(t); top = p + d * h - f * (w / 2 - .5)
            out += pair(f"plate{n}", (1, h + 1, a), top - d * (h + 1) / 2 + f * (a / 2 - .5), R, "plate", .06, **tag) + pair(f"pfro{n}", (1, h + 1, b + 1), top - u * (h + 1.6) / 2 + v * (b / 2 - .3), euler(np.column_stack([X, u, v])), "plate", .0, **tag)
            out += pair(f"pend{n}", (1, 3 if w > 2 else 2, 1), top + d * .3 - f * .3, turned_(lean + 14, splay), "plate", .02, **tag)
            continue
        L = [5, 5, h - 10]; q = p.copy(); T = [(2, 3), (2, 2), (1, 1)]
        for i, (l, (tx, tz)) in enumerate(zip(L, T)):
            out += pair(f"spike{n}_{i}", (tx, l + 1, tz), q + d * (l / 2 - .3), R, "spike", .03 * (2 - i), at=sum(L[:i]) / h, ln=(l + 1) / h, **tag); q = q + d * l
    return out


# the spine of the shoulder, from the foot on the shoulder blade to the point: x, y, z in the body; (width, height) of each piece
HORN_M = [(7.4, -2.6, 25.0), (12.0, -3.8, 22.6), (16.0, -3.0, 18.2), (18.6, .4, 13.0), (19.4, 5.2, 8.6), (18.8, 10.4, 5.4), (17.6, 14.6, 3.6)]
HORN_F = [(7.4, -2.6, 25.0), (11.6, -3.6, 22.6), (15.0, -2.8, 18.6), (17.0, 0.0, 14.2), (17.6, 4.0, 10.6), (17.2, 7.6, 8.4)]
SIZE_M, SIZE_F = [(6, 7), (5, 6), (4, 5), (3, 4), (2, 3), (1, 2)], [(5, 6), (4, 5), (3, 4), (2, 3), (1, 1)]


def shoulder():
    out = [*pair("base", (2, 10, 7), (7.4, -1.8, 24.6), (-14, 20, 8), "boss", .04), *pair("base2", (2, 6, 11), (7.8, -2.6, 23.6), (-14, 20, 6), "boss")]
    for sex, P, W in (("pm", HORN_M, SIZE_M), ("pf", HORN_F, SIZE_F)):
        P = [np.array(p, float) for p in P]; L = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; A = sum(L); s = 0
        for i, (a, b, (w, h), l) in enumerate(zip(P, P[1:], W, L)):
            q = rod(f"{sex}_horn{i}", a, b, w, h, "horn", .02 * (5 - i))
            for c in q: c.at, c.ln = s / A, l / A
            out += q; s += l
    return out


def build(hip=HIP):
    m = D.Model(SP, 2.2, shadow=1.1); S = {**ST, **NK}

    def seg(bone, key, a, b, role, side=False, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=side, **{**dict(wt=WT if side else .92, wb=.70 if side else .82), **k})

    def bone(n, parent, cubes, rot=(0, 0, 0)):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), rot, cubes)
    tk = dict(diag=1, tuck=True)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", True, o=(1, 1), **tk), *seg("body", "belly", "h1", "b1", "torso", True, o=(1, 1), **tk), *seg("body", "chest", "b1", "b2", "torso", True, o=(1, 1), **tk), *seg("body", "breast", "b2", "b3", "torso", True, o=(1, 0), **tk),
        *armour("body"), *shoulder()])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), tuck=True) + armour("neck_1"))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.2, 0), tuck=True) + armour("neck_2"))
    A, B = PIV["neck_2"], PIV["head"]; GH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(tk if n == 1 else {})) + armour(f"tail_{n}"))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.4, FY[0], 24.6), (22, 0, 0), [box(f"{p}_sh", (5, 12, 9), (0, -.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (5, 6, 7), (0, -7.4, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -9.4, 0), (-36, 0, 0), [box(f"{p}_fore", (5, 7, 6), (0, -2.0, .1), (0, 0, 0), "leg", -.1), box(f"{p}_wri", (4, 6, 5), (0, -6.4, .1), (0, 0, 0), "leg", -.02)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.0, .2), (14, 0, 0), [box(f"{p}_palm", (5, 4, 6), (0, -1.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.8, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.0), (0, 3.3), (1.7, 3.0)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.4, hip - 1.4, -.3), (-15, 0, 0), [box(f"{p}_th", (6, 15, 12), (k * .4, -3.0, 0), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 8, 9), (k * .3, -10.4, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -13.8, 0), (25, 0, 0), [box(f"{p}_calf", (5, 6, 7), (k * .1, -1.6, -.2), (0, 0, 0), "leg", -.1), box(f"{p}_shank", (4, 8, 6), (0, -7.2, -.3), (0, 0, 0), "leg")])
    m.add(f"{p}_foot", f"{p}_lower", (0, -10.6, 0), (-10, 0, 0), [box(f"{p}_sole", (5, 4, 7), (0, -2, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.6), (0, 4.0), (1.7, 3.6)))]])


def fit():
    h = HIP; low = lambda m, b: min(-p[1] for c in m.parts[b].cubes for p in m.cube_corners(b, c).values())
    for _ in range(8):
        m = build(h); a, b = low(m, "bl_foot"), low(m, "fl_foot")
        if abs(a) < .005 and abs(b) < .005: break
        h -= a; FY[0] -= b
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def body(x=0, y=0, z=0): return {"body": [x, y, z]}


def jaw(a=0): return {"jaw": [a, 0, 0]}


def flip(p):
    """the same pose for the other side"""
    o = lambda b: b[0] + {"l": "r", "r": "l"}[b[1]] + b[2:] if b[:2] in ("bl", "br", "fl", "fr") else {"l": "r", "r": "l"}[b[0]] + b[1:] if b[:2] in ("l_", "r_") else b
    return {o(b): [-v[0], v[1], v[2]] if b.endswith("@pos") else [v[0], -v[1], -v[2]] for b, v in p.items()}


def maker(sp):
    """fights side on: leans the spine of the near shoulder towards the enemy and drives it in; whoever gets behind it meets the tail"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    up = lambda x: max(0.0, x)

    class Gigantspino(H.Maker):
        def stand(self, y=0.0, pitch=0.0, **feet):
            """short neck, high chest: to feed and drink it has to sink on its fore legs"""
            if (y, pitch) == (-.05, 2): y, pitch, feet = -.07, 11, dict(fl=(.13, 0, 0), fr=(-.05, 0, 0))
            return super().stand(y, pitch, **feet)

        def attack(self):
            """the tail, both ways: for whoever stands behind it"""
            f, n, tl = self.stand, self.neck, self.tail; T = 1.0; brace = lambda c=-.05: f(c, 4, fl=(.08, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); back = n(-4, 0, 46, 22)
            k = [(0, f()), (.14, add(brace(), body(0, 6), n(-4, 0, 34, 16), tl(4, -56))), (.23, add(brace(-.07), body(0, 9), back, tl(6, -92))), (.35, add(brace(-.06), body(0, -3), back, tl(9, 12))), (.44, add(brace(-.05), body(0, -9), back, tl(9, 92))),
                 (.58, add(brace(-.04), body(0, -6), n(-4, 0, 34, 14), tl(7, 70))), (.80, add(f(-.02, 1), n(0, 0, 8, 4), tl(4, -12))), (1, f())]
            self.put("attack", T, keyed(k), 40, False); self.hit = .35 * T

        def calm(self):
            super().calm(); f, n, tl, w = self.stand, self.neck, self.tail, self.c["w"]
            # side on to the enemy (its right; "flankb" is the left): sinks on the near fore leg so that the spine points at it, looks at it past the shoulder, paws, tail ready
            def paw(t, a, b=.13):
                q = ((t - a) % 1) / b; return (.05 - .10 * q, .07 * math.sin(math.pi * q), 22 * math.sin(math.pi * q)) if 0 < q < 1 else (.05, 0, 0)
            near = lambda t: add(f(-.07 + .010 * S(2 * t), 5, fl=(.07, 0, 0), fr=paw(t, .55), bl=(-.05, 0, 0), br=(.04, 0, 0)), body(0, 4 + 1.5 * S(t), LEAN * (9 + 2.0 * S(2 * t))), n(-6, 4, LOOK * (44 + 4 * S(t + .2)), LOOK * 20), jaw(7 * up(S(3 * t))), tl(9, -LOOK * 26 + 14 * S(2 * t)))
            self.put("flank", 2.4, near, 48); self.put("flankb", 2.4, lambda t: flip(near(t)), 48)
            # from the front: chest low between the braced fore legs, rocks from side to side so that both spines show
            self.put("display", 2.4, lambda t: add(f(-.07 + .010 * S(2 * t), 7, fl=(.09, 0, 0), fr=(.03, 0, 0), bl=(-.05, 0, 0), br=(.02, 0, 0)), body(0, 5 * S(t), 6 * S(t)), n(-4, 6, -6 * S(t), -6 * S(t)), jaw(8 * up(S(3 * t))), tl(9, 34, t)), 48)
            # the blow: leans away, then throws the whole shoulder sideways and tears the spine up
            k = [(0, near(0)), (.16, add(f(-.05, 2, fl=(.0, .04, 0), fr=(.06, 0, 0), bl=(-.04, 0, 0), br=(.03, 0, 0)), H.spin(-LOOK * 12), body(0, -LOOK * 5, -LEAN * 9), n(-6, 2, LOOK * 34, LOOK * 16), tl(8, LOOK * 30))),
                 (.32, add(f(-.09, 7, fl=(.10, 0, 0), fr=(-.03, 0, 0), bl=(-.06, 0, 0), br=(.05, 0, 0)), H.spin(LOOK * 20), body(0, LOOK * 6, LEAN * 15), n(4, 6, LOOK * 10, LOOK * 4), jaw(10), tl(6, -LOOK * 40))),
                 (.46, add(f(-.03, -5, fl=(.08, 0, 0), fr=(-.03, 0, 0), bl=(-.06, 0, 0), br=(.05, 0, 0)), H.spin(LOOK * 24), body(0, LOOK * 8, LEAN * 4), n(-8, 2, LOOK * 16, LOOK * 8), jaw(6), tl(8, -LOOK * 30))),
                 (.74, add(f(-.04, 2), H.spin(LOOK * 8), body(0, 2, LEAN * 6), n(-4, 2, LOOK * 34, LOOK * 14), tl(8, LOOK * 6))), (1, near(0))]
            g = keyed(k); self.put("shove", .95, g, 38, False); self.put("shoveb", .95, lambda t: flip(g(t)), 38, False)
    return Gigantspino(sp)


LEAN, LOOK = -1, 1                                                                              # signs of the roll and of the turn towards its right


class Coat(Skin):
    """Three animals of China. forest: the red panda of the same Sichuan hills (rust back, black legs and belly, white mask, ringed tail);
    desert: the wild horse of the Gobi (dun back, dark line and leg bars, pale muzzle); tundra: the giant panda of the snowy bamboo woods (white with black shoulders and legs)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # dark to light: 0 darkest ... 6 lightest
    RAMP = {("forest", 1): [(74, 30, 20), (112, 46, 24), (146, 62, 30), (172, 80, 38), (196, 106, 56), (218, 148, 96), (236, 196, 152)],
            ("forest", 0): [(66, 42, 32), (92, 60, 44), (116, 78, 56), (136, 96, 68), (156, 118, 88), (182, 150, 122), (206, 180, 154)],
            ("desert", 1): [(92, 58, 32), (128, 86, 46), (160, 114, 64), (184, 138, 82), (204, 162, 106), (226, 196, 148), (242, 224, 190)],
            ("desert", 0): [(102, 82, 60), (128, 106, 80), (152, 130, 102), (170, 150, 122), (188, 170, 142), (210, 194, 168), (226, 214, 192)],
            ("arctic", 1): [(120, 120, 122), (152, 152, 152), (182, 182, 180), (204, 204, 200), (220, 219, 214), (232, 231, 226), (242, 241, 237)],
            ("arctic", 0): [(108, 104, 98), (134, 130, 122), (158, 153, 144), (176, 171, 162), (192, 187, 178), (206, 202, 194), (218, 214, 207)]}
    HEADC = {("forest", 1): ((0, 0, 0), (196, 138, 60)), ("forest", 0): ((0, 0, 0), (166, 124, 70)), ("desert", 1): ((0, 0, 0), (176, 126, 62)), ("desert", 0): ((0, 0, 0), (160, 124, 80)),
             ("arctic", 1): ((0, 0, 0), (168, 112, 56)), ("arctic", 0): ((0, 0, 0), (150, 112, 72))}
    # dark parts, light mask, plate foot, plate edge, horn root, horn point, line round the eye
    X_ = {("forest", 1): ((38, 24, 24), (240, 226, 204), (62, 32, 26), (236, 186, 120), (54, 36, 32), (232, 214, 180), (70, 36, 26)), ("forest", 0): ((62, 46, 40), (206, 188, 164), (84, 58, 46), (184, 144, 108), (78, 58, 48), (206, 188, 158), (78, 52, 40)),
          ("desert", 1): ((66, 42, 28), (240, 226, 200), (86, 54, 32), (228, 190, 128), (72, 52, 38), (234, 218, 182), (128, 92, 54)), ("desert", 0): ((104, 82, 60), (222, 210, 188), (118, 94, 70), (200, 180, 148), (98, 78, 60), (214, 200, 170), (128, 106, 80)),
          ("arctic", 1): ((36, 36, 40), (240, 239, 235), (40, 40, 44), (208, 208, 204), (44, 43, 46), (226, 222, 210), (40, 39, 42)), ("arctic", 0): ((76, 72, 70), (214, 210, 202), (84, 80, 76), (180, 175, 166), (82, 77, 73), (204, 198, 186), (84, 78, 74))}
    HORN = (72, 62, 54)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.ring = self.X[6]

    def dark(self, x, y, z, v, part):
        """how much of the dark colour lies here (0 to 1)"""
        n = vnoise(x, y, z, 5, 1) - .5
        if self.v == "forest": return 1 if v < .30 + .10 * n else .5 if v < .36 + .10 * n else 0
        if self.v == "desert": return .9 if v > .955 else 0                                        # line along the back
        if part == "neck": return 1 if z < 30.2 + 2 * n else 0
        return 1 if 17.5 + 5 * n < z < 30 + 4 * n else 0                                           # the black yoke of the panda

    def rosette(self, x, y, z):
        """the skin print: a round scale in the middle of a ring of small ones"""
        u, w = (y + z * .3) / 4.4, z / 4.4; row = math.floor(u); du, dw = u - row - .5, (w + (row % 2) * .5) % 1 - .5; d = math.hypot(du, dw)
        return .9 if d < .17 else -.7 if d < .34 else 0

    def face(self, x, y, z, v, T):
        """the head: x, y, z in half pixels"""
        D_, L = self.X[0], self.X[1]; m = self.male
        if self.v == "forest":                                                                    # white muzzle, brow and cheek, a rust tear from the eye to the jaw
            if v < .10: return mix(self.ramp[1], D_, .6)
            if z > 10.5 and v < .78: return mul(L, .97)
            if v > .80 and 3.2 < z < 9.5 and x > 2.0: return mul(L, .95)
            if v < .58 and -.5 < z < 3.0: return mul(L, .93)
            if 3.0 <= z < 8 and v < .6: return T(.8)
            return T(2.0 if v > .7 else 2.6)
        if self.v == "desert":
            if z > 11: return mul(L, .92 + .05 * (v > .4)) if v < .85 else T(3.4)
            return T(1.4 if v > .93 and x < 1.6 else interp([(0, 5.4), (.3, 4.4), (.55, 3.0), (1, 2.4)], v))
        if 2.2 < z < 8.4 and -1.6 < y < 3.4 and x > 2.6: return mul(D_, 1.05)                       # patch round the eye
        if z < -1 and v > .62: return mul(D_, 1.05)                                                # ear patch
        return T(interp([(0, 4.6), (.4, 4.6), (1, 5.0)], v), .25)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return GH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp); D_, L, foot, edge, root, point, _ = self.X; st = .92 if m else .62
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = r
            if r == "neck" and v < .30 and (math.floor(s) + math.floor(v * 12 if sf else x + 40)) % 2 == 0: return mul(mix(self.ramp[5], L, .5), .96) if self.v != "forest" else mul(mix(D_, self.ramp[2], .45), 1)      # small throat bones
            t = interp(self.TONE, v - self.LOW[self.v]) if self.v != "arctic" else interp([(0, 3.4), (.3, 4.2), (1, 4.8)], v)
            if self.v == "forest": t = interp([(0, 3.6), (.5, 3.3), (.8, 2.6), (1, 1.8)], v)
            if r == "torso" and .34 < v < .86 and z > 6: t += self.rosette(x, y, z) * (.9 if m else .6)
            d = self.dark(x, y, z, v, part) * st; base = T(t)
            if r == "tail" and self.v == "forest" and v > .22 and (z + 80 + 1.2 * vnoise(x, y, z, 4, 2)) % 7.6 < 2.8 and z < -17: return mix(base, self.ramp[6] if m else self.ramp[5], .72)   # ringed tail
            if r == "tail" and z < -46 and self.v != "forest": return mul(mix(base, D_, .85 if self.v == "desert" else .0), 1)
            return mul(mix(base, D_, d), .96 + .08 * rnd(i // 2, j // 2, len(key))) if d else base
        if r == "leg":
            out = nr[0] * side > -.5; fr = bone[0] == "f"; n = vnoise(x, y, z, 4, 5) - .5
            if self.v == "forest": d = 1 if fr or y < 19 + 4 * n else 0
            elif self.v == "arctic": d = 1 if fr or y < 17 + 4 * n else 0
            else: d = 1 if y < 7 or 7 < y < 17 and math.floor(y) % 3 == 0 and out else 0
            v = max(.42, min(.9, y / 36)); t = interp(self.TONE, v) if self.v != "arctic" else 4.6; base = T(t if out else t + .8, .4)
            return mul(mix(base, D_, st * d), .94 + .12 * rnd(i // 2, j // 2, len(key), ord(face[0]))) if d else base
        if r == "foot": return mul(mix(T(2.4), D_, st), 1.12 if j == 0 else .98)
        if r == "hoof": return mul((150, 136, 112) if self.v != "arctic" else (120, 114, 106), 1.1 if face == "top" else .85 if j == rh - 1 else 1)
        if r == "plate":
            f = .92 if (i + j // 2) % 3 == 0 else 1.03; h = 1.3 if key.startswith("pend") else ny; col = mix(foot, edge, max(0, min(1 if m else .75, (h - .28) / .62)))
            return mul(col, f if sf else .92)
        if r == "boss": return mul(mix(root, self.ramp[2] if self.v != "arctic" else D_, .35), 1.12 if (i // 2 + j // 2) % 2 else .92)
        if r in ("spike", "horn"):
            f = c.at + (ny if r == "spike" else nz) * c.ln; col = mix(root, point, max(0, min(1, (f - .30) / .55)))
            gr = (i if face in ("top", "bottom", "east", "west") and r == "horn" else j) % 3
            if r == "horn" and f < .55 and math.floor(f * 34) % 3 == 0: col = mul(col, .84)                                   # growth rings near the root
            return mul(col, (1.08 if nr[1] > .5 else .84 if nr[1] < -.5 else .98) * (.95 if gr == 1 else 1))
        return T(2.4)
