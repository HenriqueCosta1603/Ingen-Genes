"""InGen Genes, new dinosaur no. 31 - Acrocanthosaurus atokensis. Few sharp blocks; proportions measured on the skeletal of NCSM 14345 by S. Hartman and on the bone lengths of Currie & Carpenter 2000.
Identity: a ridge of muscle on tall spines from the neck to the front of the tail, highest over the back, with a hump of its own on the neck and a dip at the shoulders; long low head, short strong arms
with a big first claw, long tail. Against Giganotosaurus and Carcharodontosaurus: the ridge, the lower smoother head, a slimmer trunk. Against Spinosaurus and Concavenator: thick and low, no sail.
Fact: 11.5 m, 4.4 to 8.4 t by method (here 6 t), skull 1.29 m, femur 1.28 m, humerus .37 m; spines 2.5 times as tall as the vertebrae are long; Texas, Oklahoma, Wyoming, on flood plains and coasts;
the arm could not reach forward, but it bent hard, its fingers turned back very far and the claw of the first was always bent (Senter & Robins 2005). Footprints of a big hunter follow those of a sauropod at the Paluxy.
Guess: colours, that it held on to big prey while it was dragged along, what the ridge was for."""
from kit67 import *
from skin import *
import trex as T67
import acro_head as CH
SP, HIP, SCALE = "acrocanthosaurus", 41.0, 1.0
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 14
SHOW = ("walk", "run", "attack", "hook", "display", "call"); LABEL = dict(attack="mordida", hook="segura com as garras", display="mostra a crista")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:bone", 3, 7), ("minecraft:leather", 2, 5)], guide="forest",
    parts=dict(skull=4, jaw=4, tooth=6, claw=5, spine=8, ribcage=4, pelvis=4, hindlimb=4, forelimb=3, egg=2),
    java=["size(11.5, 3.4, 2.3, 0.90, 0.8)", "body(6000, 7.4, 26)", "egg(EggSize.LARGE, 15000, 0x8E7F52, 0x2A2A1E)",
          "life(Diet.CARNIVORE, Social.PAIR, Hunt.AMBUSH, Activity.DIURNAL, 45, 25, Defense.FIGHT)", "strike(7, 22)", "famousFor(SourceType.FOOTPRINT)", "hooks()"],
    pt=("Acrocantossauro", "Cretáceo Inf. · Carnívoro", "Crista de músculo do pescoço à cauda. Morde, crava as garras e não solta: quem se debate sangra mais.\n\nDNA: Pântano. A pegada fóssil é 3x mais provável de ser dele."),
    en=("Acrocanthosaurus", "Early Cretaceous · Carnivore", "A ridge of muscle from neck to tail. It bites, hooks its claws in and holds: prey that struggles bleeds more.\n\nDNA: Swamp. Fossil footprints are 3x more likely to be his."))
CYCLE = dict(walk=(1.65, .80, .67, .13, .04, .024, 0, 4, 32), run=(.86, 1.0, .46, .23, .07, .032, 5, 2.5, 42), stalk=(2.1, .78, .74, .12, .14, .006, 4, 2, 24),
             t=1.45, tail=(1, .85, .75, .75), wave=5, strike="slash")
# z, y, up, down, half width: the trunk without the ridge
ST = dict(t6=(-107, 37.4, 1.0, 1.0, .9), t5=(-92, 38.3, 1.8, 1.9, 1.5), t4=(-74, 39.6, 3.0, 3.2, 2.4), t3=(-51, 40.4, 3.8, 5.0, 3.7), t2=(-29, 40.8, 4.8, 8.4, 5.3), t1=(-11, 41.0, 6.0, 11.8, 6.7),
          h1=(6, 41.0, 6.4, 13.6, 7.3), b1=(19, 41.0, 6.8, 15.0, 8.3), b2=(31, 41.2, 6.6, 12.6, 7.8), b3=(39, 42.0, 5.6, 7.8, 6.0))
NK = dict(n0=(33, 42.4, 6.0, 9.8, 6.8), n1=(44, 45.4, 5.0, 7.6, 5.3), n2=(55, 48.2, 4.6, 7.2, 4.5))
PIV = dict(body=(0, 41), tail_1=(-10, 41.2), tail_2=(-29, 41.0), tail_3=(-51, 40.6), tail_4=(-74, 39.6), neck_1=(36, 44), neck_2=(45, 46.6), head=(54.5, 48.4))
# upper line of the ridge
RIDGE = [(-60, 43.4), (-51, 44.6), (-40, 46.0), (-29, 47.6), (-20, 49.4), (-11, 51.2), (-2, 52.6), (7, 53.6), (16, 54.0), (24, 53.4), (31, 51.8), (37, 49.8), (41, 50.8), (46, 54.0), (50, 55.2), (54, 54.8), (57, 53.4), (60, 51.2)]
RT = lambda z: interp(RIDGE, z)
UPL = lambda z: interp(sorted((s[0], s[1] + s[2]) for s in ST.values() if s[0] < 34) + [(44, 50.4), (55, 52.8)], z)      # back of the trunk under it

def build(hip=HIP):
    m = D.Model(SP, 3.4, shadow=1.5); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.92, wb=.8), **k})

    def ridge(bone, zs, w0, w1, deep=3.0):
        """two layers per piece: a broad foot that grows out of the back and the narrower crest on it"""
        pz, py = PIV[bone]; out = []
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            ya, yb = RT(a), RT(b); L = math.hypot(b - a, yb - ya); r = -math.degrees(math.atan2(yb - ya, b - a)); zc, yc = (a + b) / 2 - pz, (ya + yb) / 2 - py; w = w0 + (w1 - w0) * (i + .5) / (len(zs) - 1)
            h = (RT((a + b) / 2) - UPL((a + b) / 2)); n = f"rd_{bone}{i}"
            out.append(box(n + "a", (w, h + deep, math.ceil(L + .8)), (0, yc - (h + deep) / 2, zc), (r, 0, 0), "ridge"))
            if h > 2.4: out.append(box(n + "b", (w + 3, h * .5 + deep, math.ceil(L + .8)), (0, yc - h * .5 - (h * .5 + deep) / 2, zc), (r, 0, 0), "ridge"))
        return out

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *ridge("body", (-10, -2, 7, 16, 24, 31, 37), 5, 5), *pair("shoulder", (3, 11, 8), (6.9, -4.0, 32), (-18, 8, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3), *ridge("neck_1", (36.5, 41, 46), 4, 4)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=4), *ridge("neck_2", (46, 50.5, 54.5, 59), 4, 3)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3)), *ridge("tail_1", (-29, -20, -10), 4, 5)])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)), *ridge("tail_2", (-51, -40, -29), 3, 4, 2)])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2)), *ridge("tail_3", (-60, -51), 2, 2, 2)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """short and strong; palm turned inwards, three fingers, the first with the big claw that stays bent"""
    m.add(f"{s}_arm", "body", (k * 6.9, -6.6, 34), (22, 0, k * 5), [box(f"{s}_upper", (4, 8, 5), (k * .5, -2.4, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .7, -5.6, 0), (-74, 0, 0), [box(f"{s}_lower", (3, 5, 4), (0, -1.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -3.8, 0), (30, 0, 0), [box(f"{s}_palm", (3, 3, 4), (0, -1.0, 0), (0, 0, 0), "arm"),
        box(f"{s}_f0", (2, 2, 2), (-k * .3, -2.6, 1.9), (-24, 0, k * 14), "arm"), box(f"{s}_c0", (1, 4, 2), (-k * .9, -4.7, 2.5), (6, 0, k * 26), "claw", .1), box(f"{s}_c0b", (1, 2, 1), (-k * 1.9, -6.6, 2.0), (34, 0, k * 40), "claw"),
        *[c for i, (z, a, n) in enumerate(((.1, 4, 4), (-1.5, 16, 3))) for c in (
            box(f"{s}_f{i + 1}", (1, n, 1), (k * .5, -2.2 - n / 2, z), (a, 0, k * 4), "arm", .12), box(f"{s}_c{i + 1}", (1, 3, 1), (k * .2, -3.2 - n, z - .4), (a + 20, 0, k * 14), "claw"))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 6.2, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-1, 6), (0, -6), (6.6, 8.2, 3.9), (8.4, 8.8, 4.6), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.2, k * .5), **q),
        *loft(f"{s}_th2", (0, -6), (0, -20), (8.4, 8.4, 4.3), (4.1, 4.3, 3.2), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .6, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -20, 0), (64, 0, 0), [box(f"{s}_calf", (5, 12, 8), (k * .3, -3.4, -.7), (4, 0, 0), "shin"), box(f"{s}_shank", (4, 13, 5), (k * .3, -11.6, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -16.6, 0), (-48, 0, 0), [box(f"{s}_meta", (4, 12, 4), (k * .2, -5.0, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 3, 6), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 10), ("2", -k * 2.3, 20, 7), ("4", k * 2.3, -20, 8)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3 if n == "3" else 2, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 4), o + d * (L + 1.2) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.6, .9, -2.6), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -10.2, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """own moves on top of the shared two-legged ones: the jaws take hold first, then the hands hook in"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    hands = lambda a=0: {"l_hand": [a, 0, 0], "r_hand": [a, 0, 0]}

    class Acro(A.Maker):
        def attack(self):                                                               # a straight bite, shut on tick 7, that pulls the prey back against the chest; the arms open and close round it
            s, arms, tail = self.stand, self.arms, self.tail; T = 1.05
            k = [(0, s(0)), (.17, add(s(-.03, (-.07, .06)), neck(-14, 6), body(-8), jaw(42), arms(26, 26, 14), tail(-3))),
                 (.333, add(s(-.10, (.24, -.14)), neck(20, -8), body(13), jaw(5), arms(-8, 30, 10), tail(5))),
                 (.50, add(s(-.09, (.20, -.13)), neck(16, 6, 7, 8, 6), body(3), jaw(5), arms(16, -6, 34), hands(26), tail(1, 6))),                        # drags it in
                 (.68, add(s(-.06, (.10, -.06)), neck(10, 6, -6, -8, -5), body(-1), jaw(8), arms(18, -4, 30), hands(20), tail(-1, -5))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 28, False); self.hit = .333 * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: reads the ground like a trail, raises the head and looks along it, stretches and shuts its claws
            look = keyed([(0, neck()), (.06, neck()), (.14, neck(20, 4, 8, 8)), (.24, neck(24, 6, -12, -12)), (.34, neck(20, 4, 10, 10)), (.42, neck(-12, -6, 0, 0)), (.50, neck(-12, -6, 24, 26, 4)), (.57, neck(-12, -6, -22, -26, -4)),
                          (.64, neck(-2, 0)), (.72, neck(6, 6)), (.86, neck(6, 6)), (.93, neck()), (1, neck())])
            down = lambda t: wave(t, .06, .42)
            sniff = lambda t: 2.2 * max(0, S(24 * t)) if .12 < t < .34 else 0
            claws = lambda t: wave(t, .70, .88)
            self.put("idle", 13.0, lambda t: add(s(-.03 - .03 * down(t) + .012 * S(2 * t)), body(5 * down(t), 0, 2.0 * S(t)), breathe(4 * t), look(t), neck(0, sniff(t)), jaw(1.4 * sniff(t) + 8 * claws(t)), tail(0, w * 1.5, t),
                                                 arms(2 * S(2 * t) + 16 * claws(t), 10 * claws(t), 5 * S(2 * t) + 26 * claws(t) * S(6 * t)), hands(20 * claws(t) * S(6 * t))), 130)
            # threat: rises to its full height, back arched so that the ridge stands up, body swung to show the side, claws spread
            gape = keyed([(0, jaw(20)), (.30, jaw(34)), (.62, jaw(36)), (.72, jaw(6)), (.82, jaw(20)), (1, jaw(20))])
            self.put("display", 3.4, lambda t: add(s(.02 + .015 * S(2 * t), (.10, -.08)), body(-9 + 2 * S(2 * t), 14 * S(t), 5 * S(t)), gape(t), neck(12, 12 + 3 * S(2 * t), -9 * S(t), -13 * S(t), 5 * S(t)), arms(30 + 5 * S(2 * t), 30 + 8 * S(2 * t), 4), hands(-14), tail(8, 14, t + .4)), 44)
            k = keyed([(0, s(0)), (.14, add(s(-.06), neck(20, 6), body(10), arms(-4))), (.32, add(s(.01, (.08, -.06)), neck(-10, -12), body(-12), jaw(42), arms(24, 22, 6), tail(6))),
                       (.74, add(s(.01, (.08, -.06)), neck(-12, -12, 0, 0), body(-12), jaw(38), arms(24, 22, 6), tail(6))), (.86, add(s(-.02), neck(4, 0), body(-2), jaw(8))), (1, s(0))])
            self.put("call", 2.8, lambda t: add(k(t), jaw(3 * S(15 * t) * wave(t, .28, .78)), neck(1.0 * S(15 * t) * wave(t, .28, .78), 0, 8 * S(t) * wave(t, .3, .76), 8 * S(t) * wave(t, .3, .76)), tail(0, 4, t)), 52, False)
            # "hook": bent over prey that lies under its chest, jaws shut on it, claws in it; heaves back once in every round and shifts the grip of the hands. DinoHook.java measures its place on this clip
            pull = lambda t: wave(t, .28, .82) ** .7
            side = lambda t: S(2 * t) * (1 - pull(t))
            self.put("hook", 1.6, lambda t: add(s(-.15 + .03 * pull(t), (.13, -.10)), body(17 - 6 * pull(t), 3 * side(t), 3 * side(t)), neck(17 - 7 * pull(t), 12 + 5 * pull(t), 5 * side(t), 9 * side(t), 9 * side(t)), jaw(9 + 3 * max(0, S(t + .1))),
                                                  arms(6 - 14 * pull(t), 12 - 6 * pull(t), 26 * pull(t) - 6 * S(t), 6), hands(-14 + 30 * pull(t)), tail(-6 + 1.5 * pull(t), 9, t)), 48)
            # "cling": on the flank of something bigger, upright, chest against it, both hands high in the hide, braced legs that slide along
            self.put("cling", 1.6, lambda t: add(s(-.07 + .02 * S(2 * t), (.16 + .02 * S(t), .04 - .02 * S(t))), body(-20 + 4 * pull(t), 3 * S(t), 4 * S(t)), neck(2 + 6 * pull(t), 10 + 6 * pull(t), 4 * S(t), 6 * S(t), 8 * S(2 * t)), jaw(12 + 4 * max(0, S(t + .1))),
                                                   arms(44 - 12 * pull(t), 10, 44 - 18 * pull(t)), hands(10 + 16 * pull(t)), tail(-12, 12, t)), 48)
    return Acro(sp)


def cell(a, b, size, k):
    """irregular cells: distance to the nearest centre, how far the next one is behind it, place of the centre"""
    a, b = a / size, b / size; ia, ib = math.floor(a), math.floor(b); L = []
    for p in range(ia - 1, ia + 2):
        for q in range(ib - 1, ib + 2):
            ca, cb = p + .15 + .7 * rnd(p, q, k), q + .15 + .7 * rnd(p, q, k + 1); L.append((math.hypot(a - ca, b - cb), a - ca, p, q))
    L.sort(); return L[0][0] * size, (L[1][0] - L[0][0]) * size, L[0][1] * size, L[0][2:]


class Coat(T67.Coat):
    """forest: a clouded leopard (big torn clouds, black behind, open in front, on olive ochre); desert: a western diamondback (row of pale rimmed diamonds along the ridge, black and white rings on the tail);
    tundra: a narwhal (dark back that breaks up into blots and spots over a pale flank)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(34, 32, 22), (80, 72, 42), (114, 102, 60), (142, 127, 78), (164, 148, 98), (196, 182, 138), (216, 206, 170)],
            ("forest", 0): [(58, 54, 42), (80, 74, 56), (100, 93, 70), (120, 111, 84), (142, 132, 102), (176, 165, 134), (198, 189, 160)],
            ("desert", 1): [(56, 38, 28), (112, 82, 60), (146, 112, 82), (172, 138, 104), (194, 162, 126), (222, 198, 164), (238, 220, 192)],
            ("desert", 0): [(98, 78, 62), (132, 108, 86), (156, 130, 104), (176, 150, 122), (194, 169, 141), (214, 194, 168), (228, 212, 190)],
            ("arctic", 1): [(30, 34, 40), (50, 56, 64), (78, 86, 94), (120, 128, 134), (168, 174, 176), (206, 208, 206), (230, 230, 226)],
            ("arctic", 0): [(74, 79, 84), (96, 101, 106), (120, 126, 130), (146, 151, 154), (174, 178, 178), (200, 202, 199), (218, 218, 213)]}
    # horn of the brows, eye
    HEADC = {("forest", 1): ((132, 74, 42), (206, 190, 92)), ("forest", 0): ((114, 92, 68), (176, 152, 82)), ("desert", 1): ((134, 78, 52), (228, 176, 84)), ("desert", 0): ((146, 116, 90), (192, 154, 92)),
             ("arctic", 1): ((84, 92, 104), (214, 190, 120)), ("arctic", 0): ((122, 126, 130), (180, 164, 122))}

    def marks(self, s, v, x, y, z): return 0

    def cloud(self, col, a, b, low=1.0, size=11):
        m = self.male; d, gap, off, (p, q) = cell(a, b, size, 21); g = gap * low
        if g < 1.5: return col
        if g < 3.0: return mix(col, self.ramp[0], (.88 if off < 1 else .40) * (1 if m else .62))                      # black rim, heavier towards the tail
        return mix(col, self.ramp[0], (.62 if rnd(math.floor(a / 2), math.floor(b / 2), 9) < .10 else .24) * (1 if m else .7))

    def overlay(self, col, s, v, x, y, z, tail=False, neck=False, h=0.0):
        """h = 0 at the foot of the ridge, 1 at its upper edge"""
        m = self.male; n = vnoise(x, y, z, 7, 1); down = RT(z) - y
        if self.v == "forest":
            if h > .84 or h == 0 and abs(x) < 1.6 and v > .95: return mix(col, self.ramp[0], .75 if m else .4)          # line along the back
            if v < .24: return col
            return self.cloud(col, s, y * 1.15, min(1, (v - .20) / .2), 11 if not tail or z > -50 else 7)
        if self.v == "desert":
            if tail and z < -72:
                return mix(col, (34, 28, 26) if (z % 8) < 4.2 else (232, 226, 210), .86 if m else .5)               # the coon tail
            R = 7.5; w = abs((s + 1.2 * (n - .5)) % (2 * R) - R) / R; tall = 15 if not tail else interp([(-72, 7), (-20, 13)], z); e = w + max(0, down) / tall
            if e < .80: return mix(col, self.ramp[0], (.78 if e > .56 else .48) * (1 if m else .55))
            if e < 1.0: return mix(col, self.ramp[6], .82 if m else .5)
            r2 = abs((s + R) % (2 * R) - R); y2 = down - tall - 1.5
            return mix(col, self.ramp[0], .42 if m else .2) if r2 ** 2 + y2 ** 2 < 6 and v > .3 else col                 # small blotches between them, lower down
        k = .72 * vnoise(x, y * .9, z, 2.7, 4) + .28 * vnoise(x, y, z, 9, 6); lim = interp([(.22, .18), (.45, .40), (.72, .56), (.92, .74), (1.0, .82)], v if not h else 1.0) + .10 * h
        if k < lim: return mix(col, self.ramp[0], .80 if m else .42)
        return mix(col, self.ramp[1], .55 if m else .3) if k < lim + .05 else col

    TONE_N = [(0, 6), (.3, 5.8), (.6, 5.0), (1, 4.2)]

    def face(self, col, part, x, y, z, v):
        """the coat on the head"""
        m = self.male
        if self.v == "forest":
            if part == "jaw": return mix(col, self.ramp[0], .6 if m else .3) if (y + 9) ** 2 + ((z - 9) % 9 - 4) ** 2 < 3 else col
            if z < 10 and x > 3 and abs(y - 1.0 + (z - 8) * .28) < .9: return mix(col, self.ramp[0], .75 if m else .4)               # stripe from the eye back to the neck
            if v > .84 and z < 12: return self.cloud(col, z, x, 1.0, 6)
            return mix(col, self.ramp[0], .55 if m else .28) if part == "head" and z > 14 and rnd(math.floor(z / 2), math.floor(y / 2), 5) < .13 and y > -5 else col
        if self.v == "desert":                                                                        # dark stripe from the eye to the corner of the mouth, pale lines on both sides
            if part == "head" and x > 2.6 and z < 13:
                e = y - 3.0 - (z - 11) * .62
                if abs(e) < 1.9: return mix(col, self.ramp[0], .66 if m else .34)
                if abs(e) < 3.0: return mix(col, self.ramp[6], .72 if m else .4)
            return mix(col, self.ramp[0], .3 if m else .15) if part == "head" and v > .86 and vnoise(x, y, z, 4, 3) > .55 else col
        k = vnoise(x, y, z, 4, 4)
        if part == "head" and k < interp([(.30, .20), (.6, .50), (.8, .72)], v): return mix(col, self.ramp[0], .78 if m else .4)
        return col

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        if c.role in ("ridge", "torso", "neck", "tail"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            if c.role == "ridge":
                up = UPL(z); h = max(.01, min(1, (y - up) / max(1.5, RT(z) - up))) if y > up else 0.0
                t = 2.3 - 1.1 * h + (.6 if math.floor(z + .3 * (y - 50)) % 4 == 0 and h < .85 else 0) if self.v != "arctic" else 3.6                      # the muscle shows the spines inside, faintly
                col = self.tone(t, c, face, i, j, x, y, z, .7)
                return self.overlay(col, z if part != "neck" else s, 1.0, x, y, z, part == "tail", part == "neck", h)
            col = self.tone(interp(self.TONE_N, v), c, face, i, j, x, y, z, .6) if self.v == "arctic" else super().texel(bone, c, face, i, j, rw, rh)
            col = self.overlay(col, s, v, x, y, z, part == "tail", part == "neck")
            return mul(col, .74) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges and block ends in the pale part stay in the shade
        col = super().texel(bone, c, face, i, j, rw, rh)
        if c.role in ("thigh", "shin", "arm"):
            _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1
            if self.v == "arctic": col = self.tone(4.6 if c.role == "thigh" else 3.6, c, face, i, j, x, y, z, .6)
            if nr[0] * side < -.5: return col
            if self.v == "forest": return self.cloud(col, z, y * 1.15, 1.0, 9 if c.role == "thigh" else 5)
            if self.v == "arctic": return self.overlay(col, z, .68 if c.role == "thigh" else .74, x, y, z)
            if c.role == "thigh": return self.overlay(col, z, max(.45, min(1, (y - 18) / 32)), x, y, z)
        return col
