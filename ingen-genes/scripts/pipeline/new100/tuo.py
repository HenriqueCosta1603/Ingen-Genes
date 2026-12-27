"""InGen Genes, new dinosaur no. 74 - Tuojiangosaurus multispinus. Few sharp blocks; outline measured on the skeletal by Scott Hartman (skeletaldrawing.com, CV 209, 2007, revised 2015; only to take measurements).
1 model pixel = 5 cm.
Identity: a big plated dinosaur whose plates are tall, narrow and pointed like the heads of spears, highest over the end of the back.
Small details: 16 pairs of plates, small three-cornered ones on the neck, the tallest 65 cm of bone and horn, those before the shoulder lean forward, those on the tail back; low narrow head, back highest over the ribs,
short fore legs, two pairs of long thin spikes that point outwards near the end of the tail.
Against the Stegosaurus: pairs of spear heads instead of broad alternating leaves; Huayangosaurus: half as long again, no shoulder spine, no buttons, no club; Kentrosaurus: plates to the end of the tail, not spikes.
Fact: about 7 m (6.5 to 7 after different authors) and 2.8 t, found in 1974 when a dam was built at Wujiaba near Zigong (Sichuan), Late Jurassic (Dong et al. 1977). No spine of the shoulder was found with it.
Known from the Stegosaurus: one tail spike in ten broke at the tip and healed (McWhinney et al. 2001), and an Allosaurus carries the hole of one in a bone of its tail (Carpenter et al. 2005).
Guess: colours, longer plates of the male, that a broken tip stayed in the hunter and that it scraped its spikes on trees."""
from kit67 import *
from skin import *
import stego as K67
import tuo_head as GH
from huayang import turned, turned_
SP, HIP, SCALE, QUAD, LIKE = "tuojiangosaurus", 30.7, .8, True, "stegosaurus"
SHUT = (0, 0, 0); SHUTX = .92; DEADNECK = -18; PITCH = 24
FY = [22.0]
SHOW = ("walk", "attack", "hone"); LABEL = dict(attack="cauda em quem vem por trás", hone="afia os espinhos no tronco", wrench="o espinho prende e a ponta quebra", run="corre")
INFO = dict(clade="ORNITHISCHIAN", regions=["forest"], drops=[("minecraft:bone", 3, 6), ("minecraft:leather", 2, 4)], guide="forest",
    parts=dict(skull=3, jaw=4, tooth=4, spine=5, ribcage=3, pelvis=3, tail=4, forelimb=4, hindlimb=4, egg=1),
    java=["size(6.9, 2.6, 2.1, 0.60, 0.5)", "body(2800, 5.2, 13)", "armor(5)", "egg(EggSize.LARGE, 12000, 0x4A3A30, 0xD88A3A)",
          "life(Diet.HERBIVORE, Social.HERD, Hunt.NONE, Activity.DIURNAL, 34, 26, Defense.STAND)", "strike(10, 26)", "famousFor(SourceType.BONE)", "sweeps()", "splinters(2.1, 3.0)", "noses(6.3)"],
    pt=("Tuojiangossauro", "Jurássico Sup. · Herbívoro", "A ponta do espinho quebra e fica no caçador. Tire-a de mão vazia e ele poupa você.\n\nDNA: Floresta. O osso fóssil é 3x mais provável de ser dele."),
    en=("Tuojiangosaurus", "Late Jurassic · Herbivore", "Its spike tip snaps off in the hunter. Pull it out bare-handed and he spares you.\n\nDNA: Forest. Fossil bones are 3x more likely to be its own."))
WALK, TROT = (0, .25, .5, .75), (0, .5, .5, 0)
CYCLE = dict(walk=(1.25, .62, .67, .15, .010, .9, 2.8, 15, WALK), run=(.60, .80, .46, .20, .020, 1.5, 2.4, 20, TROT), t=1.35, w=9, fight="spikes")
# z, y, up, down, half width; 13.9 px of the drawing (at 2000 px) = 1
ST = dict(t5=(-74, 23.1, .9, .9, .8), t4=(-56, 22.5, 1.9, 1.9, 1.6), t3=(-40, 23.8, 2.7, 3.2, 2.7), t2=(-25, 27.3, 3.9, 5.3, 4.5), t1=(-10.5, 29.6, 6.4, 7.6, 7.4),
          h1=(-.5, 28.6, 8.8, 11.0, 10.4), b1=(9, 27.6, 10.7, 13.3, 11.2), b2=(18, 27.0, 11.2, 13.3, 10.8), b3=(27, 26.3, 9.3, 10.4, 8.6), b4=(33, 25.2, 7.4, 7.8, 6.2))
NK = dict(n0=(31, 25.4, 7.7, 8.2, 6.4), n1=(39, 24.9, 3.4, 3.4, 3.7), n2=(45, 25.0, 2.3, 2.6, 2.6), n3=(51.4, 26.2, 2.0, 2.4, 2.2))
PIV = dict(body=(0, 30.7), tail_1=(-10.5, 30.2), tail_2=(-25, 27.6), tail_3=(-40, 24.0), tail_4=(-56, 22.5), neck_1=(32, 25.6), neck_2=(39.2, 25.0), neck_3=(45, 25.1), head=(51.0, 26.6))
WT = .62
# one row = one pair of plates: bone, z, height, width at the foot, lean backwards, splay outwards (degrees); last two rows are the spikes of the tail
ROW = [("neck_3", 50.0, 2.6, 2, 0, 12), ("neck_3", 46.9, 3.4, 2, 12, 12), ("neck_2", 43.4, 4.6, 3, 12, 13), ("neck_2", 39.8, 5.4, 3, -8, 13), ("neck_1", 36.0, 5.6, 4, -16, 14), ("body", 31.4, 8.6, 5, -14, 14), ("body", 24.6, 12.4, 6, -11, 13),
       ("body", 17.0, 13.2, 6, -4, 12), ("body", 8.6, 14.0, 7, 7, 12), ("body", -.8, 12.4, 6, 21, 13), ("tail_1", -11.4, 9.8, 5, 33, 14), ("tail_1", -19.6, 8.0, 4, 34, 15), ("tail_2", -28.4, 6.4, 4, 38, 16), ("tail_2", -36.6, 4.6, 3, 38, 17),
       ("tail_3", -45.4, 3.2, 2, 30, 18), ("tail_3", -51.4, 2.0, 2, 20, 18), ("tail_4", -60.6, 17, 2, 40, 36), ("tail_4", -65.4, 16, 2, 62, 40)]
SPK = 16


def ridge(z):
    q = sorted(list(ST.values()) + [NK["n1"], NK["n2"], NK["n3"]]); return interp([(s[0], s[1] + s[2]) for s in q], z)


def armour(bone):
    """plate: a slanting slab along each edge, both meet in the point, and two upright ones that fill the middle; spike: all but its point, which is a bone of its own (see tips)"""
    out = []; pz, py = PIV[bone]
    for n, (b, z, h, w, lean, splay) in enumerate(ROW):
        if b != bone: continue
        hw = interp([(s[0], s[4]) for s in sorted([*ST.values(), NK["n1"], NK["n2"], NK["n3"]])], z)
        p = np.array([max(.9, min(3.4, hw * .32)), ridge(z) - py - (.7 if n < SPK else 1.0), z - pz]); X, d, f = turned(lean, splay); R = euler(np.column_stack([X, d, f])); tag = dict(row=n)
        if n < SPK:
            h += .7; t = np.array([0, ridge(z + 1) - ridge(z - 1), 2.0]); t -= X * (t @ X); t /= np.linalg.norm(t); top = p + d * h
            for k, s in (("pre", -1), ("pfr", 1)):
                a = p + t * s * (w / 2 - .5); u = top - a; l = np.linalg.norm(u); u /= l; out += pair(f"{k}{n}", (1, round(l), 1), a + u * l / 2, euler(np.column_stack([X, u, np.cross(X, u)])), "plate", .05 if s < 0 else .02, **tag)
            if w > 2: out += pair(f"pin{n}", (1, max(1, round(h * (.42 if w > 3 else .5))), w - 2 if w > 3 else 1), p + d * h * .22 - d * .2, R, "plate", -.06, **tag)
            if w > 3: out += pair(f"pup{n}", (1, round(h * .34), min(3, w - 3)), p + d * h * .56, R, "plate", -.02, **tag)
            if h > 8: out += pair(f"pm_end{n}", (1, 3, 1), top + d * .9, R, "plate", .03, **tag)
            continue
        q = p.copy(); L = [4, 4, h - 12]
        for i, (l, (tx, tz)) in enumerate(zip(L, [(2, 3), (2, 2), (1, 2)])):
            out += pair(f"spike{n}_{i}", (tx, round(l) + 1, tz), q + d * (l / 2 - .3), R, "spike", .03 * (2 - i), at=sum(L[:i]) / h, ln=(l + 1) / h, **tag); q = q + d * l
    return out


def tips(m):
    """the four points that can snap off: l_tip0, r_tip0 (front pair), l_tip1, r_tip1"""
    pz, py = PIV["tail_4"]
    for i in (0, 1):
        _, z, h, w, lean, splay = ROW[SPK + i]; hw = interp([(s[0], s[4]) for s in sorted(ST.values())], z); p = np.array([max(.9, min(3.4, hw * .32)), ridge(z) - py - 1.0, z - pz])
        for s, k in (("l", 1), ("r", -1)):
            X, d, f = turned(lean, splay * k); q = p * np.array([k, 1, 1]) + d * (h - 4.4)
            m.add(f"{s}_tip{i}", "tail_4", tuple(q), euler(np.column_stack([X, d, f])), [box(f"{s}_tipa{i}", (1, 5, 1), (0, 2.2, 0), (0, 0, 0), "spike", .12)]); c = m.parts[f"{s}_tip{i}"].cubes[0]; c.at, c.ln, c.row = 1 - 4.4 / h, 5 / h, SPK + i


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
        *seg("body", "fore", "b3", "b4", "torso", True, o=(1, 0), **tk), *armour("body")])
    for a, b, n, q in (("n0", "n1", 1, (1, 1)), ("n1", "n2", 2, (1.2, .6)), ("n2", "n3", 3, (1.2, 0))):
        bone(f"neck_{n}", "body" if n == 1 else f"neck_{n - 1}", seg(f"neck_{n}", f"neck{n}", a, b, "neck", o=q, tuck=True) + armour(f"neck_{n}"))
    A, B = PIV["neck_3"], PIV["head"]; GH.add(m, "neck_3", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    for a, b, n in (("t2", "t1", 1), ("t3", "t2", 2), ("t4", "t3", 3), ("t5", "t4", 4)):
        bone(f"tail_{n}", "body" if n == 1 else f"tail_{n - 1}", seg(f"tail_{n}", f"tail{n}", a, b, "tail", n < 3, o=(0, 2 if n < 3 else 1), **(tk if n == 1 else {})) + armour(f"tail_{n}"))
    tips(m)
    for s, k in (("l", 1), ("r", -1)): fore(m, s, k); hind(m, s, k, hip)
    return m


def fore(m, s, k):
    p = "f" + s
    m.add(f"{p}_upper", None, (k * 6.4, FY[0], 32.0), (22, 0, 0), [box(f"{p}_sh", (5, 13, 9), (0, -1.6, 0), (0, 0, 0), "leg"), box(f"{p}_el", (5, 6, 7), (0, -8.6, .1), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -10.6, 0), (-38, 0, 0), [box(f"{p}_fore", (5, 7, 6), (0, -2.2, .1), (0, 0, 0), "leg", -.02), box(f"{p}_wri", (4, 6, 5), (0, -7.0, .1), (0, 0, 0), "leg", .06)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -9.6, .2), (16, 0, 0), [box(f"{p}_palm", (5, 4, 6), (0, -1.8, .4), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -2.8, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.1), (0, 3.4), (1.7, 3.1)))]])


def hind(m, s, k, hip):
    p = "b" + s
    m.add(f"{p}_upper", None, (k * 6.4, hip - 1.4, -.3), (-20, 0, 0), [box(f"{p}_th", (6, 16, 12), (k * .5, -3.4, -.4), (4, 0, 0), "leg"), box(f"{p}_kn", (6, 8, 8), (k * .2, -10.8, .4), (0, 0, 0), "leg", -.06)])
    m.add(f"{p}_lower", f"{p}_upper", (0, -15, 0), (37, 0, 0), [box(f"{p}_calf", (5, 7, 7), (k * .1, -1.8, -.4), (0, 0, 0), "leg", .04), box(f"{p}_shank", (4, 7, 5), (0, -8.2, -.4), (0, 0, 0), "leg", .12)])
    m.add(f"{p}_foot", f"{p}_lower", (0, -12, 0), (-17, 0, 0), [box(f"{p}_sole", (5, 4, 7), (0, -2, .5), (0, 0, 0), "foot"),
        *[box(f"{p}_hoof{i}", (1, 2, 2), (k * x, -3, z), (0, 0, 0), "hoof", .08) for i, (x, z) in enumerate(((-1.7, 3.9), (0, 4.3), (1.7, 3.9)))]])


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

    class Tuojiango(H.Maker):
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
            # the spikes are stuck in the hunter behind it: it looks round, leans away, tugs three times, at 1.7 s the point breaks and the tail flies free
            def stuck(t):
                T = 2.4 * t; w = ease(T / .35) * (1 - ease((T - 1.72) / .22)); g = max(0.0, S(1.9 * T)) ** 2 if .3 < T < 1.7 else 0; x = math.exp(-3.2 * (T - 1.72)) * math.cos(9 * (T - 1.72)) if T > 1.72 else 0
                return add(f(-.05 * w - .03 * g, 4 * w + 3 * g, fl=(.07 * w, 0, 0), fr=(.03 * w, 0, 0), bl=(-.05 * w, 0, 0), br=(.05 * w, 0, 0)), body(0, 3 * w - 3 * g), n(-6 * w - 5 * g, 0, -46 * w, -22 * w), jaw(12 * g + 10 * w * up(S(T))), tl(6 * w - 3 * g, 14 * w - 8 * g + 46 * x))
            self.put("wrench", 2.4, stuck, 60)
            # scraping: the trunk stands on the right of the end of its tail; long strokes up and down, and it looks round at what it does
            def scrape(t):
                q = S(4 * t); return add(f(-.02, 1, bl=(-.03, 0, 0), br=(.03, 0, 0)), body(0, 2 + 1.5 * q), n(-2, 0, 40 + 4 * S(t), 18), jaw(3 * up(S(3 * t))), tl(3 + 5 * S(4 * t + .25), -HONE - 9 * q))
            self.put("hone", 5.0, scrape, 120)
    return Tuojiango(sp)


HONE = 40                                                                                        # how far the tail bends to the right at the trunk


def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


class Coat(Skin):
    """Three hoofed animals. forest: the nyala (the bull slate brown with thin white stripes, tan shanks, a white bar between the eyes; the cow bright rust with more stripes);
    desert: the addax of the Sahara (white, a brown mask with a white X over the nose, brown tuft on the forehead, in the female a grey winter coat); tundra: the golden takin of the high mountains of China (gold, dark face, legs and line along the back)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    # dark to light: 0 darkest ... 6 lightest
    RAMP = {("forest", 1): [(38, 32, 30), (54, 45, 41), (70, 59, 53), (86, 73, 65), (102, 88, 78), (122, 106, 94), (146, 130, 116)],
            ("forest", 0): [(98, 48, 26), (126, 62, 32), (152, 78, 40), (174, 94, 50), (192, 114, 66), (208, 142, 96), (222, 178, 138)],
            ("desert", 1): [(150, 138, 120), (176, 164, 146), (198, 188, 170), (214, 205, 190), (227, 220, 208), (238, 233, 224), (247, 244, 238)],
            ("desert", 0): [(112, 98, 84), (136, 121, 105), (156, 141, 124), (174, 160, 143), (190, 178, 162), (208, 198, 184), (224, 216, 204)],
            ("arctic", 1): [(112, 76, 34), (146, 104, 48), (176, 130, 62), (200, 154, 80), (218, 178, 106), (232, 200, 138), (242, 220, 172)],
            ("arctic", 0): [(108, 88, 60), (136, 113, 80), (160, 137, 101), (180, 158, 121), (197, 178, 143), (213, 197, 166), (227, 215, 190)]}
    HEADC = {("forest", 1): ((0, 0, 0), (150, 98, 46)), ("forest", 0): ((0, 0, 0), (132, 84, 42)), ("desert", 1): ((0, 0, 0), (184, 138, 66)), ("desert", 0): ((0, 0, 0), (164, 126, 70)),
             ("arctic", 1): ((0, 0, 0), (196, 142, 56)), ("arctic", 0): ((0, 0, 0), (170, 128, 62))}
    # dark marks, second colour, plate foot, plate edge, spike root, spike point, line round the eye
    X_ = {("forest", 1): ((28, 23, 22), (232, 224, 208), (52, 42, 38), (204, 122, 50), (48, 40, 36), (226, 208, 170), (74, 58, 46)), ("forest", 0): ((82, 42, 26), (238, 226, 204), (120, 62, 34), (222, 168, 104), (78, 52, 38), (220, 200, 162), (112, 62, 38)),
          ("desert", 1): ((96, 64, 42), (250, 248, 244), (104, 74, 50), (222, 200, 164), (70, 54, 42), (230, 216, 188), (112, 82, 58)), ("desert", 0): ((104, 82, 64), (232, 226, 216), (112, 92, 74), (200, 184, 158), (84, 70, 58), (214, 202, 180), (112, 92, 74)),
          ("arctic", 1): ((44, 34, 28), (246, 230, 190), (62, 44, 32), (238, 190, 98), (50, 40, 34), (232, 216, 180), (84, 60, 36)), ("arctic", 0): ((82, 68, 56), (232, 222, 198), (96, 78, 60), (212, 186, 134), (82, 68, 56), (214, 202, 178), (100, 80, 58))}
    HORN = (78, 68, 56)

    def __init__(self, *a):
        super().__init__(*a); self.X = self.X_[(self.v, int(self.male))]; self.ring = mix(self.X[6], self.ramp[2], .55)

    def face(self, x, y, z, v, T):
        """the head: x, y, z in half pixels"""
        D_, L = self.X[0], self.X[1]; m = self.male
        if self.v == "forest":
            if v > .66 and x < 3.0 and 8.5 < z < 11 - .5 * x: return L                                  # the white bar under the eyes
            if v < .42 and 1.5 < z < 6.5 and rnd(int(z), int(y + 40), 5) > .70: return L               # white dots on the cheek
            return mul(L, .95) if v < .14 else T(interp([(0, 4.6), (.4, 3.4), (1, 2.2)], v)) if z < 14 else T(1.4)
        if self.v == "desert":
            if v > .74 and z < 5.5: return mix(D_, T(2), .25 if m else .4)                             # tuft of the forehead
            if v > .45 and (abs(z - 11 - .9 * x) < 1.2 or abs(z - 13.6 + .9 * x) < 1.0): return L     # the X over the nose
            return mix(D_, T(3), .2 if m else .45) if v > .34 and z > 6.5 and z < 16.5 else mul(L, .96) if z > 16.5 or v < .3 else T(4.2)
        return mix(D_, T(2), .1 + .85 * max(0, min(1, (6.5 - z + 5 * (v - .5)) / 5)))                  # the face darkens towards the beak

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return GH.texel(self, bone, c, face, i, j, rw, rh)
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; r, key = c.role, c.key; sf = face in ("east", "west"); m = self.male
        T = lambda t, amp=.5: self.tone(t, c, face, i, j, x, y, z, amp); D_, L, foot, edge, root, point, _ = self.X; st = .92 if m else .66
        if r in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); n = vnoise(x, y, z, 5, 1) - .5
            if self.v == "forest":
                base = T(interp([(0, 2.0), (.18, 2.4), (.4, 3.4), (.7, 3.0), (1, 1.8)] if m else [(0, 5.8), (.2, 5.0), (.45, 3.6), (.8, 3.0), (1, 2.2)], v))
                step = 6.2 if m else 4.8; k = math.floor((z + 100 + 1.2 * n) / step); q_ = (z + 100 + 1.2 * n) % step
                if r != "neck" and z > -30 and q_ < 1.05 and .36 + .14 * rnd(k, 3, 1) < v < .97: return mix(base, L, .86 if m else .80)     # thin white stripes
                if .12 < v < .40 and r == "torso" and z < 6 and rnd(int((z + 90) / 1.5), int(y / 1.5), 7) > .90: return mix(base, L, .8)       # white dots on the thigh
                if v > .95: return mix(base, L if not m else D_, .5)
                return base
            if self.v == "desert":
                base = T(interp([(0, 6), (.3, 5.4), (.6, 4.6), (1, 3.6)], v), .6)
                if r == "neck": return mix(base, D_, .55 * st * max(0, min(1, (.55 - v + n) / .3)))        # brown mane under the throat
                if r == "torso" and z > 22 + 8 * n and v > .5: return mix(base, D_, .28 * st)
                return mix(base, D_, .6 * st) if r == "tail" and z < -66 else base
            base = T(interp([(0, 1.6), (.16, 2.4), (.4, 3.8), (.7, 4.4), (1, 3.4)], v), .8)
            if v > .93 + .05 * n: return mix(base, D_, .8 * st)                                              # dark line along the back
            if v < .16 + .10 * n: return mix(base, D_, .55 * st)
            if r == "tail" and z < -46 - 8 * n: return mix(base, D_, .6 * st)
            return mix(base, L, .30) if r != "neck" and z > 14 and v > .5 else base
        if r == "leg":
            out = nr[0] * side > -.5; n = vnoise(x, y, z, 4, 5) - .5; v = max(.42, min(.9, y / 36))
            if self.v == "forest": return T(interp(self.TONE, v), .4) if y > 13 + 3 * n else mul((186, 122, 62) if m else (204, 144, 90), .94 + .12 * rnd(i, j, 3))   # tan stockings
            if self.v == "desert": return mix(T(4.6), D_, .5 * st) if 9 < y < 13 + 2 * n else T(4.6 if out else 5.4)
            return mix(T(3.8), D_, .88 * st * max(0, min(1, (19 + 5 * n - y) / 6)))
        if r == "foot": return {"forest": mul((170, 110, 56) if m else (190, 132, 82), 1.0 if j else 1.08), "desert": mul(L, .92), "arctic": mix(D_, T(2), .2)}[self.v]
        if r == "hoof": return mul((92, 80, 66), 1.1 if face == "top" else .85 if j == rh - 1 else 1)
        if r == "plate":
            h = self.high(c, ny); f = .93 if (i + j // 2) % 3 == 0 else 1.03; col = mix(foot, edge, max(0, min(1 if m else .8, (h - .38) / .5)))
            if self.v == "desert" and h > .25 and math.floor(h * 14) % 2 == 0: col = mix(col, D_, .42 * st)        # ringed like the horns
            if key[:3] in ("pre", "pfr"): col = mul(col, 1.10)
            return mul(col, f if sf else .92)
        if r == "spike":
            f = c.at + ny * c.ln; col = mix(root, point, max(0, min(1, (f - .25) / .55))); return mul(col, (1.08 if nr[1] > .5 else .84 if nr[1] < -.5 else .98) * (.95 if j % 3 == 1 else 1))
        return T(2.4)

    def high(self, c, ny):
        """how far up its plate this spot lies, 0 to 1.1"""
        if c.key.startswith("pin") or "_pin" in c.key: return ny * .42
        if "pup" in c.key: return .4 + ny * .34
        return 1.08 if "end" in c.key else ny
