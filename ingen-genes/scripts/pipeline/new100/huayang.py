"""InGen Genes, new dinosaur no. 59 - Huayangosaurus taibaii. Few sharp blocks; outline measured on the skeletal by Scott Hartman (skeletaldrawing.com, 2016, revised 2026; only to take measurements).
1 model pixel = 3.75 cm.
Identity: a small, old kind of plated dinosaur, low in front, fore and hind legs almost equally long, short broad head with TEETH AT THE FRONT of the upper jaw.
Small details: plates in pairs that change along the back, small and leaf-shaped on the neck, broad and blunt over the shoulder, then ever narrower until they are spines over the hips, small again on the tail;
a row of oval bony buttons along each flank, one spine on each shoulder that points back, two pairs of tail spikes and behind them a little club at the very tip.
Against the Gigantspinosaurus: shoulder spine a third as large, tall spines over the hips. Against the Kentrosaurus: flank buttons, equal legs, club, no long spikes along the tail.
Fact: about 4.5 to 4.7 m and 500 to 850 kg after different authors, Dashanpu near Zigong (Sichuan), Middle Jurassic, 12 animals in one quarry (Dong, Tang & Zhou 1982; Sereno & Dong 1992; Maidment et al. 2006).
Guess: colours, longer hip spines of the male, that they nibbled each other's necks with the front teeth, as horses do."""
from kit67 import *
from skin import *
import stego as K67
import huayang_head as GH
from borea import rod
SP, HIP, SCALE, QUAD, LIKE = "huayangosaurus", 29.4, .6, True, "stegosaurus"
SHUT = (0, 0, 0); SHUTX = .92; DEADNECK = -18; PITCH = 20
FY = [22.0]
SHOW = ("walk", "groom", "attack"); LABEL = dict(groom="cata o companheiro com os dentes da frente", attack="cauda em quem vem por trás", run="corre")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 2, 4), ("minecraft:leather", 1, 3)], guide="forest",
    parts=dict(skull=4, jaw=4, tooth=5, spine=6, ribcage=3, pelvis=3, tail=3, forelimb=4, hindlimb=3, egg=1),
    java=["size(4.6, 1.6, 1.3, 0.50, 0.45)", "body(600, 5.8, 13)", "armor(4)", "egg(EggSize.MEDIUM, 9000, 0x7A2A1E, 0xE0B040)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 30, 22, Defense.STAND)", "strike(7, 20)", "famousFor(SourceType.BONE)", "sweeps()", "grooms(3.22, 0.64)", "noses(4.4)"],
    pt=("Huayangossauro", "Jurássico Médio · Herbívoro", "Tem dentes na frente. Dois se catam pescoço com pescoço. Também gosta de um pincel.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Huayangosaurus", "Middle Jurassic · Herbivore", "Has front teeth. Pairs nibble each other's necks clean. It likes a brush, too.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.10, .62, .67, .15, .010, .9, 2.8, 15, WALK), run=(.48, .80, .46, .20, .020, 1.5, 2.4, 20, TROT), t=1.2, w=9, fight="spikes")
# z, y, up, down, half width; 14.66 px of the drawing (at 1900 px) = 1
ST = dict(t5=(-59.5, 24.3, .9, .9, .8), t4=(-48.4, 25.0, 1.9, 1.8, 1.5), t3=(-34.8, 25.2, 2.6, 3.4, 2.4), t2=(-21.1, 26.4, 3.6, 5.3, 3.9), t1=(-10.2, 27.6, 5.0, 7.3, 6.4),
          h1=(-.7, 27.8, 7.1, 11.6, 8.8), b1=(8.9, 27.4, 9.4, 13.4, 9.6), b2=(17, 27.2, 10.1, 13.4, 9.0), b3=(25.2, 26.6, 9.3, 10.8, 7.4), b4=(31.4, 26.0, 7.2, 8.0, 5.4))
NK = dict(n0=(29, 26.2, 7.6, 8.6, 5.8), n1=(36.6, 26.2, 4.4, 4.6, 3.9), n2=(42.4, 26.4, 2.8, 3.2, 2.9), n3=(48.0, 27.2, 2.3, 2.7, 2.4))
PIV = dict(body=(0, 29.4), tail_1=(-10.2, 28.4), tail_2=(-21.1, 27.0), tail_3=(-34.8, 25.6), tail_4=(-48.4, 25.0), neck_1=(30.4, 26.4), neck_2=(36.8, 26.4), neck_3=(42.4, 26.6), head=(47.6, 27.6))
WT = .62
# one row = one pair of plates: bone, z, height, width, lean backwards, splay outwards (degrees); last two rows are the spikes of the tail
ROW = [("neck_3", 46.0, 3, 3, 0, 12), ("neck_2", 41.6, 4, 3, 2, 13), ("neck_1", 36.8, 5, 3, -4, 13), ("neck_1", 32.4, 6, 4, -6, 14), ("body", 27.4, 5, 5, -4, 14), ("body", 21.4, 5, 5, 2, 14), ("body", 15.6, 6, 4, 10, 14),
       ("body", 10.0, 7, 4, 18, 14), ("body", 4.6, 8, 4, 28, 14), ("body", -.4, 11, 3, 44, 15), ("body", -5.4, 11, 3, 50, 16), ("tail_1", -11.8, 8, 3, 44, 16), ("tail_1", -18.0, 6, 3, 42, 17), ("tail_2", -25.0, 5, 3, 38, 17), ("tail_3", -35.4, 5, 3, 28, 18),
       ("tail_3", -42.0, 4, 2, 24, 18), ("tail_4", -49.0, 3, 2, 24, 18), ("tail_4", -53.4, 11, 2, 52, 34), ("tail_4", -57.4, 10, 2, 74, 38)]
SPK = 17


def ridge(z):
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"], NK["n3"]]); return interp([(s[0], s[1] + s[2]) for s in q], z)


def turned(lean, splay):
    """axes of a plate: across, along, forwards"""
    s, b = math.radians(splay), math.radians(lean); d = np.array([math.sin(s), math.cos(s) * math.cos(b), -math.cos(s) * math.sin(b)]); f = np.array([0, math.sin(b), math.cos(b)])
    return np.cross(d, f), d, f


def turned_(lean, splay): return euler(np.column_stack(turned(lean, splay)))


def armour(bone):
    out = []; pz, py = PIV[bone]
    for n, (b, z, h, w, lean, splay) in enumerate(ROW):
        if b != bone: continue
        hw = interp([(s[0], s[4]) for s in sorted([*ST.values(), NK["n1"], NK["n2"], NK["n3"]])], z)
        p = np.array([max(.9, min(3.0, hw * .32)), ridge(z) - py - (.6 if n < SPK else 1.2), z - pz]); X, d, f = turned(lean, splay); R = euler(np.column_stack([X, d, f])); tag = dict(row=n)
        if n < SPK:                                                                              # plate: two slabs that meet in a point, one along the straight rear edge, one along the sloping front edge
            b = max(1, w - 2); t = math.atan2(w - b * .5 - .6, h); a = max(1, round(w * .5)); u, v = d * math.cos(t) - f * math.sin(t), f * math.cos(t) + d * math.sin(t); top = p + d * h - f * (w / 2 - .5)
            out += pair(f"plate{n}", (1, h + 1, a), top - d * (h + 1) / 2 + f * (a / 2 - .5), R, "plate", .06, **tag) + pair(f"pfro{n}", (1, h + 1, b + 1), top - u * (h + 1.6) / 2 + v * (b / 2 - .3), euler(np.column_stack([X, u, v])), "plate", .0, **tag)
            if w > 4: out += pair(f"pblunt{n}", (1, h - 1, w), p + d * (h - 1) / 2, R, "plate", .03, **tag)                 # the broad ones over the shoulder
            out += pair(("pm_" if h > 7 else "") + f"pend{n}", (1, 4 if h > 7 else 2, 1), top + d * (1.2 if h > 7 else -.1) - f * .3, turned_(lean + 6, splay), "plate", .02, **tag)
            continue
        L = [4, 4, h - 8]; q = p.copy(); T = [(2, 3), (2, 2), (1, 1)]
        for i, (l, (tx, tz)) in enumerate(zip(L, T)):
            out += pair(f"spike{n}_{i}", (tx, l + 1, tz), q + d * (l / 2 - .3), R, "spike", .03 * (2 - i), at=sum(L[:i]) / h, ln=(l + 1) / h, **tag); q = q + d * l
    return out


# the spine of the shoulder, from its foot to the point: x, y, z in the body; (width, height) of each piece
HORN = [(7.0, -3.6, 27.2), (10.4, -3.8, 24.6), (12.6, -3.0, 21.2), (13.8, -1.6, 18.2), (14.2, .2, 15.4)]


def side():
    """shoulder spine and the row of oval buttons along the flank"""
    out = pair("base", (2, 5, 5), (6.9, -3.6, 27.4), (0, 24, 6), "boss", .04); P = [np.array(p, float) for p in HORN]; L = [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]; A = sum(L); s = 0
    for i, (a, b, (w, h), l) in enumerate(zip(P, P[1:], [(3, 3), (2, 3), (2, 2), (1, 1)], L)):
        q = rod(f"horn{i}", a, b, w, h, "horn", .02 * (3 - i))
        for c in q: c.at, c.ln = s / A, l / A
        out += q; s += l
    for i, z in enumerate((20.0, 15.4, 10.8, 6.2, 1.6, -3.0)):
        hw = interp([(q[0], q[4]) for q in sorted(ST.values())], z); out += pair(f"oval{i}", (2, 2, 3), (hw - .35, -3.6 - .2 * i, z), (0, 0, 0), "boss", .06)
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
        *seg("body", "fore", "b3", "b4", "torso", True, o=(1, 0), **tk), *armour("body"), *side()])
    for a, b, n, q in (("n0", "n1", 1, (1, 1)), ("n1", "n2", 2, (1.2, .6)), ("n2", "n3", 3, (1.2, 0))):
        bone(f"neck_{n}", "body" if n == 1 else f"neck_{n - 1}", seg(f"neck_{n}", f"neck{n}", a, b, "neck", o=q, tuck=True) + armour(f"neck_{n}"))
    A, B = PIV["neck_3"], PIV["head"]; GH.add(m, "neck_3", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(tk if n == 1 else {})) + armour(f"tail_{n}") + (club() if n == 4 else []))
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def club():
    """the odd little club at the very tip"""
    pz, py = PIV["tail_4"]; return [box("club", (3, 2, 5), (0, 22.9 - py, -62.0 - pz), (-16, 0, 0), "boss"), box("clubm", (2, 3, 4), (0, 23.0 - py, -61.8 - pz), (-16, 0, 0), "boss")]


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 5.2, FY[0], 27.4), (22, 0, 0), [box(f"{p}_sh", (4, 13, 8), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (4, 6, 6), (0, -8.6, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.6, 0), (-38, 0, 0), [box(f"{p}_fore", (4, 7, 5), (0, -2.2, .1), (0, 0, 0), "leg", -.02), box(f"{p}_wri", (3, 6, 4), (0, -7.0, .1), (0, 0, 0), "leg", .06)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.6, .2), (16, 0, 0), [box(f"{p}_palm", (4, 4, 5), (0, -1.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.8, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.4, 2.6), (0, 2.9), (1.4, 2.6)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 5.6, hip - 1.4, -.3), (-20, 0, 0), [box(f"{p}_th", (5, 15, 11), (k * .5, -3.4, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (5, 8, 7), (k * .2, -10.8, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -14.2, 0), (37, 0, 0), [box(f"{p}_calf", (4, 7, 6), (k * .1, -1.8, -.4), (0, 0, 0), "leg", .04), box(f"{p}_shank", (3, 7, 5), (0, -8.2, -.4), (0, 0, 0), "leg", .12)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -11.6, 0), (-17, 0, 0), [box(f"{p}_sole", (4, 4, 6), (0, -2, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.4, 3.4), (0, 3.8), (1.4, 3.4)))]])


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


def maker(sp):
    """walks low in front; grooms a companion that stands beside its neck, facing the other way"""
    import gen_herbivores62 as H
    from gen_theropods61 import S, add, keyed
    up = lambda x: max(0.0, x)

    class Huayango(H.Maker):
        def stand(self, y=0.0, pitch=0.0, **feet):
            """short neck: to feed and drink it has to sink on its fore legs"""
            if (y, pitch) == (-.05, 2): y, pitch, feet = -.08, 11, dict(fl=(.12, 0, 0), fr=(-.05, 0, 0))
            return super().stand(y, pitch, **feet)

        def attack(self):
            """the tail, both ways: for whoever stands behind it"""
            f, n, tl = self.stand, self.neck, self.tail; T = .95; brace = lambda c=-.05: f(c, 4, fl=(.08, 0, 0), fr=(.02, 0, 0), bl=(-.05, 0, 0), br=(.05, 0, 0)); back = n(-6, 0, 58, 24)
            k = [(0, f()), (.14, add(brace(), body(0, 6), n(-4, 0, 40, 16), tl(4, -58))), (.23, add(brace(-.07), body(0, 9), back, tl(6, -96))), (.35, add(brace(-.06), body(0, -3), back, tl(9, 12))), (.44, add(brace(-.05), body(0, -9), back, tl(9, 96))),
                 (.58, add(brace(-.04), body(0, -6), n(-4, 0, 40, 14), tl(7, 70))), (.80, add(f(-.02, 1), n(0, 0, 8, 4), tl(4, -12))), (1, f())]
            self.put("attack", T, keyed(k), 40, False); self.hit = .35 * T

        def calm(self):
            super().calm(); f, n, tl = self.stand, self.neck, self.tail
            # rump to the hunter, looks back at it, the tail swings slowly
            self.put("display", 2.4, lambda t: add(f(-.04 + .008 * S(2 * t), 3, fl=(.06, 0, 0), fr=(-.02, 0, 0), bl=(-.05, 0, 0), br=(.04, 0, 0)), body(0, 4 * S(t)), n(-8, 2, 62 + 5 * S(t + .2), 26), jaw(8 * up(S(3 * t))), tl(8, 52, t)), 48)
            # combing: the companion stands on its right (-x), facing the other way; quick small bites up and down its nape, now and then a pause with half closed eyes
            def comb(t):
                bite = 1 if not .44 < t < .56 and t < .92 else 0; w = S(t) ; q = S(12 * t)
                return add(f(-.012 + .004 * S(2 * t), -1, fl=(.03, 0, 0), br=(-.03, 0, 0)), body(0, 0, -1.5 * S(t)), n(*[a + b * w for a, b in zip(COMB, (3, 0, 5, 3))], COMB[4]), {"head": [2.2 * q * bite, 0, 0]}, jaw((7 + 6 * q) * bite), tl(2, 8, 2 * t))
            self.put("groom", 4.0, comb, 96)
    return Huayango(sp)


COMB = (-24, 26, 24, 26, 14)                                                                      # neck up, head down, neck to the side (its right), head to the side, roll


def variant_gold(co): return co.v == "forest" and co.male


class Coat(Skin):
    """Three animals of China. forest: the golden pheasant of the Sichuan hills (the male red below, green and gold above, cape barred with black; the female barred brown);
    desert: Pallas's cat of the dry steppe (frosted sand, thin dark bars over the rump, ringed tail, two black lines on a white cheek); tundra: the Amur tiger (pale orange, black stripes, white below)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # dark to light: 0 darkest ... 6 lightest
    RAMP = {("forest", 1): [(66, 22, 18), (98, 32, 22), (128, 42, 26), (152, 54, 30), (174, 72, 38), (198, 104, 56), (220, 146, 88)],
            ("forest", 0): [(58, 42, 30), (82, 60, 42), (106, 80, 56), (128, 100, 70), (150, 122, 88), (178, 152, 116), (202, 180, 146)],
            ("desert", 1): [(84, 70, 54), (114, 97, 76), (142, 124, 99), (164, 146, 119), (184, 168, 142), (208, 195, 173), (228, 219, 202)],
            ("desert", 0): [(84, 76, 68), (110, 101, 91), (134, 125, 113), (154, 145, 132), (173, 164, 151), (196, 188, 176), (214, 207, 197)],
            ("arctic", 1): [(118, 72, 38), (152, 98, 54), (182, 124, 72), (204, 150, 94), (220, 176, 124), (236, 214, 182), (246, 238, 224)],
            ("arctic", 0): [(122, 90, 62), (150, 116, 84), (174, 141, 106), (192, 163, 128), (206, 183, 152), (224, 210, 188), (236, 228, 214)]}
    HEADC = {("forest", 1): ((0, 0, 0), (222, 176, 70)), ("forest", 0): ((0, 0, 0), (168, 124, 62)), ("desert", 1): ((0, 0, 0), (196, 176, 88)), ("desert", 0): ((0, 0, 0), (180, 164, 100)),
             ("arctic", 1): ((0, 0, 0), (214, 168, 62)), ("arctic", 0): ((0, 0, 0), (196, 158, 76))}
    # dark marks, second colour (gold; white of cheek and belly), plate foot, plate edge, horn root, horn point, line round the eye
    X_ = {("forest", 1): ((30, 34, 28), (212, 154, 52), (44, 66, 48), (222, 164, 58), (54, 40, 30), (228, 206, 160), (98, 58, 30)), ("forest", 0): ((56, 42, 32), (170, 140, 98), (92, 70, 48), (178, 148, 104), (74, 58, 44), (206, 188, 154), (82, 62, 44)),
          ("desert", 1): ((44, 38, 34), (236, 230, 216), (92, 76, 58), (212, 194, 160), (64, 54, 46), (228, 216, 190), (76, 64, 52)), ("desert", 0): ((82, 74, 67), (218, 212, 202), (106, 96, 84), (190, 178, 158), (82, 74, 66), (212, 202, 184), (96, 86, 76)),
          ("arctic", 1): ((40, 32, 28), (246, 242, 232), (74, 50, 34), (232, 190, 130), (56, 44, 36), (236, 226, 204), (84, 58, 38)), ("arctic", 0): ((84, 68, 56), (232, 226, 214), (106, 82, 62), (206, 180, 144), (84, 70, 58), (218, 208, 188), (108, 86, 66))}
    HORN = (96, 84, 66)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.ring = (134, 88, 38) if variant_gold(self) else mix(self.X[6], self.ramp[2], .55)

    def bars(self, x, y, z, v, step, width, lean=.25):
        """upright bars that bend back towards the belly, thin at both ends"""
        q = (z + 200 + lean * (1 - v) * 14 + 1.6 * (vnoise(x, y, z, 6, 3) - .5) * 2) % step
        return q < width * (1 - .55 * abs(v - .72) / .4)

    def face(self, x, y, z, v, T):
        """the head: x, y, z in half pixels"""
        D_, L = self.X[0], self.X[1]; m = self.male
        if self.v == "forest":
            if not m: return T(interp([(0, 5.2), (.35, 4.2), (.7, 3.0), (1, 2.2)], v)) if (math.floor(z / 2) + math.floor(y / 2)) % 3 else T(2.0)
            if v > .60: return mul(L, 1.06 if (math.floor(z * .8)) % 3 else .84)                      # golden crown, combed backwards
            return T(interp([(0, 4.8), (.3, 3.8), (.6, 3.0)], v))
        if self.v == "desert":
            if v > .72: return mix(T(2.8), D_, .75 * (1 if m else .7)) if rnd(int(x + 9), int(z + 9), 3) > .80 else T(3.0)         # small dark dots on the forehead
            if z < 6.2 and .16 < v < .70:                                                              # two black lines from the eye over the white cheek
                q = (y + .45 * z + 40) % 3.4
                return mix(T(4), D_, .85 if m else .7) if q < 1.1 else mul(L, .97)
            return mul(L, .96) if v < .32 else T(4.2)
        if v < .34 or (z > 11.5 and v < .6): return mul(L, .97)
        if .3 < v < .62 and z < 2.5 and (y + 40) % 3 < 1.1: return mix(T(3), D_, .9)
        if v > .84 and z < 9 and x < 3.4 and (z + 40) % 3.4 < 1.1: return mix(T(3), D_, .9)
        return T(3.4)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return GH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp); D_, L, foot, edge, root, point, _ = self.X; st = .92 if m else .66
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); n = vnoise(x, y, z, 5, 1) - .5
            if self.v == "forest":
                if not m:
                    base = T(interp([(0, 5.2), (.3, 4.2), (.6, 3.2), (1, 2.2)], v)); return mix(base, D_, .62) if v > .28 and (math.floor(z * .7 + (1 - v) * 5) % 3 == 0) and rnd(i, j, int(z)) > .22 else base
                base = T(interp([(0, 4.8), (.2, 4.2), (.5, 3.2), (.75, 2.6), (1, 2.0)], v))
                if r == "neck":                                                                        # orange cape, every feather edged with black
                    if v > .26: return mix(L, D_, .82) if (math.floor(s * .62 + (1 - v) * 2) % 2 == 0 and (s * .62 + (1 - v) * 2) % 1 < .55) else mix(L, self.ramp[4], .35 + .3 * (1 - v))
                    return base
                if r == "torso" and z > 15 + 12 * n + 16 * (v - .8) and v > .62 + .10 * n: return mul(mix(foot, D_, .25), .92 + .3 * rnd(i // 2, j // 2, len(key)))    # green mantle over the shoulder
                if v > .80 + .08 * n: return mul(L, .86 + .2 * rnd(i // 2, j // 2, len(key)))    # golden back and rump
                if r == "tail" and z < -20 and v > .3: return mix(mix(base, D_, .55), L, .5 if rnd(int((x + 60) / 1.5), int(y / 1.5), int((z + 90) / 1.5)) > .74 else 0)   # brown tail with pale dots
                return base
            if self.v == "desert":
                base = T(interp([(0, 5.6), (.22, 5.0), (.4, 4.0), (.7, 3.2), (1, 2.6)], v), .8)         # frosted fur
                if r == "tail" and v > .15 and z < -18: return mix(base, D_, .85 * st) if (z + 90) % 6.4 < 1.9 or z < -58 else base
                if r != "neck" and z < 9 and v > .34 and self.bars(x, y, z, v, 5.4, 1.5): return mix(base, D_, .72 * st)
                return mix(base, D_, .5 * st) if r == "neck" and v < .3 else base
            base = T(interp([(0, 6), (.20, 5.8), (.32, 4.4), (.6, 3.3), (1, 2.6)], v), .4)
            if v > .22 and (self.bars(x, y, z, v, 7.4, 2.4) or v > .5 and self.bars(x, y, z + 3.2, v, 14.8, 1.2)): return mix(base, D_, .95 * st)
            return base
        if r == "leg":
            out = nr[0] * side > -.5; n = vnoise(x, y, z, 4, 5) - .5; v = max(.42, min(.9, y / 36))
            if self.v == "forest": return T(interp(self.TONE, v), .4) if y > 11 + 3 * n else mix(T(3.6, .3), L, .55 if m else .4)          # yellow shanks
            if self.v == "desert": return mix(T(4), D_, .75 * st) if out and 7 < y < 22 and (y + 1.5 * n) % 5 < 1.4 else T(4.2 if out else 5)
            return mix(T(3.4), D_, .92 * st) if 9 < y < 25 and (y + 2.4 * n + z * .15) % 5.2 < 1.6 else (T(3.6 if out else 5.4) if y > 9 else mul(L, .95))
        if r == "foot": return mul(mix(T(3.0), L, .5 if self.v != "desert" else .1), 1.08 if j == 0 else .96)
        if r == "hoof": return mul((128, 114, 92), 1.1 if face == "top" else .85 if j == rh - 1 else 1)
        if r == "plate":
            f = .92 if (i + j // 2) % 3 == 0 else 1.03; tip = "pend" in key; h = 1.3 if tip else ny; col = mix(foot, edge, max(0, min(1 if m else .75, (h - .30) / .62)))
            if self.v == "arctic" and not tip and .42 < h < .60: col = mix(col, D_, .55 * st)
            return mul(col, f if sf else .92)
        if r == "boss": return mul(mix(root, point, .42 if key.startswith("oval") else .25), 1.14 if (i + j) % 2 else .94)
        if r in ("spike", "horn"):
            f = c.at + (ny if r == "spike" else nz) * c.ln; col = mix(root, point, max(0, min(1, (f - .25) / .55)))
            return mul(col, (1.08 if nr[1] > .5 else .84 if nr[1] < -.5 else .98) * (.95 if j % 3 == 1 else 1))
        return T(2.4)
