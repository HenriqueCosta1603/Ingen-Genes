"""InGen Genes, new dinosaur no. 54 - Irritator challengeri. Few sharp blocks. Head after the skull (irrit_head.py).
No body is known for certain: trunk and legs are measured on the related Suchomimus (no. 14), the sail and the tail follow the partial spinosaurid skeleton MN 4819-V from the same rocks. 7 m, 2.2 m high at the sail. 1 model pixel = 4.7 cm.
Identity: a small, slender spinosaurid: thin crest on a very narrow head held with the snout pointing down, a short round sail over the hips only, a deep tail, a lower jaw that widens like that of a pelican.
Against the Suchomimus: two thirds as long, sail short and round instead of long and low, crest on the head, deeper tail; against the Baryonyx: sail, round smooth teeth, nostrils further back.
Fact: Romualdo Formation, Araripe basin, Ceara, Brazil, about 113 million years old; eyes that look forward over a snout held down by about 45 degrees, a weak but fast bite, jaw halves that swing outwards (Schade et al. 2023);
a tooth of a spinosaurid of that place stuck in the neck of a pterosaur (Buffetaut et al. 2004). The snout Angaturama limai may be the same animal. The skull was found by fossil dealers, who lengthened it with plaster: hence the name.
Hypothesis: that the wide mouth worked as a scoop. Guess: the bag of skin, food carried in it to the young, and the colours (green kingfisher, rufescent tiger heron, barred sorubim, three fishers of Brazil)."""
from kit67 import *
from skin import *
import trex as T67
from giga import cell
import irrit_head as CH
SP, HIP, SCALE = "irritator", 31.0, .75
SHUT = (0, 0, 0); SHUTX = .62; PITCH = 24; DIPS = ("watch", "scoop")
SHOW = ("walk", "scoop", "attack"); LABEL = dict(scoop="pesca de arrastão", watch="espreita", attack="bote", disgorge="entrega ao filhote", display="ameaça")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:bone", 2, 5), ("minecraft:cod", 1, 3)], guide="forest",
    parts=dict(skull=6, jaw=5, tooth=8, claw=5, spine=6, ribcage=3, pelvis=4, tail=5, hindlimb=4, forelimb=4, egg=2),
    java=["size(7.0, 2.1, 1.2, 0.88, 0.7)", "body(1000, 7.8, 11)", "egg(EggSize.MEDIUM, 10500, 0x2E5A48, 0xC87840)",
          "life(Diet.PISCIVORE, Social.SOLITARY, Hunt.FISHER, Activity.DIURNAL, 40, 26, Defense.FIGHT)", "strike(4, 15)", "famousFor(SourceType.TOOTH)", "scoops(3.0)"],
    pt=("Irritator", "Cretáceo Inf. · Piscívoro", "Do Ceará. Abre a mandíbula para os lados, pesca vários peixes de uma vez e leva aos filhotes.\n\nDNA: Pântano. O dente fóssil é 3x mais provável de ser dele."),
    en=("Irritator", "Early Cretaceous · Piscivore", "From Brazil. Its jaws spread sideways to scoop up many fish, which it carries to its young.\n\nDNA: Swamp. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(1.25, .80, .67, .15, .04, .020, 0, 3.5, 30), run=(.60, 1.0, .43, .26, .08, .034, 5, 2.5, 40), stalk=(1.8, .78, .74, .16, .12, .005, 4, 2, 22),
             t=1.2, tail=(1, 1, 1.1, 1.1), wave=6, strike="hook")
# z, y, up, down, half width; the sail stands on top of it; the tail is deep and flat
ST = dict(t6=(-86, 28.6, .7, .7, .6), t5=(-71, 30.0, 1.8, 1.9, .9), t4=(-55, 31.0, 3.0, 3.2, 1.4), t3=(-40, 31.4, 3.9, 4.6, 2.1), t2=(-25, 31.6, 4.6, 6.2, 3.0), t1=(-10, 31.6, 5.4, 7.6, 4.3),
          h1=(4, 31.0, 6.4, 9.8, 5.0), b1=(14, 31.0, 6.4, 10.2, 5.6), b2=(24, 31.0, 6.0, 9.0, 5.2), b3=(31, 31.6, 5.2, 6.8, 4.0))
NK = dict(n0=(28, 31.2, 6.4, 7.6, 4.4), n1=(38, 35.4, 4.4, 4.8, 3.2), n2=(47, 40.6, 3.6, 4.4, 2.6))
PIV = dict(body=(0, 31.0), tail_1=(-10, 31.6), tail_2=(-25, 31.6), tail_3=(-40, 31.4), tail_4=(-55, 31.0), neck_1=(30, 32.4), neck_2=(38.5, 36.2), head=(46.6, 41.6))
TOP = [(-55, 34.6), (-40, 36.2), (-26, 37.6), (-14, 41.6), (-6, 45.4), (3, 46.8), (11, 45.2), (18, 40.8), (25, 37.6)]


def spine_y(z): return interp([(s[0], s[1] + s[2]) for s in sorted(ST.values())], z)


def sail(bone, i, w=2):
    pz, py = PIV[bone]; (za, ya), (zb, yb) = TOP[i], TOP[i + 1]; L = math.hypot(zb - za, yb - ya); a = math.atan2(yb - ya, zb - za); f = np.array([0, math.sin(a), math.cos(a)]); up = np.array([0, math.cos(a), -math.sin(a)])
    zm = (za + zb) / 2; top = np.array([0, (ya + yb) / 2, zm]); H = max(3, round(top[1] - spine_y(zm) + 2)); rot = (-math.degrees(a), 0, 0); o = np.array([0, py, pz])
    c = [box(f"sail{i}", (w, H, L + 1.4), top - up * (H / 2) - o, rot, "sail", .02 * (i % 3))]
    if w == 2: r = max(2, round(H * .5)); c.append(box(f"root{i}", (4, r, L + 1.4), top - up * (H - r / 2) - o, rot, "root", .02 * (i % 3)))
    return c


def build(hip=HIP):
    m = D.Model(SP, 3.1, shadow=1.0); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.9, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *[c for i in range(3, 8) for c in sail("body", i)], *pair("shoulder", (2, 8, 6), (5.0, -3.6, 25.4), (-20, 8, 0), "torso")])
    bone("neck_1", "body", seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-1))
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.6, 0), ob=2))
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 2)) + sail("tail_1", 2))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2)) + sail("tail_2", 1))
    bone("tail_3", "tail_2", seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 1)) + sail("tail_3", 0, 1))
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 1), wb=.96), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    m.add(f"{s}_arm", "body", (k * 4.9, -4.8, 25.6), (24, 0, k * 5), [box(f"{s}_upper", (3, 9, 5), (k * .4, -3.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .4, -7.0, 0), (-72, 0, 0), [box(f"{s}_lower", (3, 7, 4), (0, -2.8, 0), (0, 0, 0), "arm"), box(f"{s}_elbow", (2, 3, 3), (0, .8, -1.4), (20, 0, 0), "arm")])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -6.0, 0), (28, 0, 0), [
        box(f"{s}_palm", (3, 3, 4), (0, -1, 0), (0, 0, 0), "arm"), box(f"{s}_f1", (2, 3, 2), (-k * 1.5, -2.2, 1.5), (-24, 0, -k * 12), "arm"), box(f"{s}_f2", (1, 3, 1), (k * .3, -3.2, .1), (-6, 0, 0), "arm"), box(f"{s}_f3", (1, 2, 1), (k * 1.3, -2.8, -.8), (4, 0, k * 6), "arm"),
        box(f"{s}_c1", (1, 3, 2), (-k * 2.0, -4.3, 2.3), (-16, 0, 0), "claw"), box(f"{s}_c1b", (1, 3, 1), (-k * 2.0, -6.3, 2.2), (22, 0, 0), "claw", -.06),
        box(f"{s}_c2", (1, 2, 1), (k * .3, -5.2, -.1), (22, 0, 0), "claw", -.05), box(f"{s}_c3", (1, 2, 1), (k * 1.5, -4.4, -1.0), (24, 0, 0), "claw", -.05)])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False)
    m.add(f"{s}_thigh", None, (k * 4.1, hip, 0), (-34, 0, 0), [
        *loft(f"{s}_th1", (-.6, 4.4), (0, -4.8), (4.8, 5.4, 2.7), (5.8, 5.8, 3.1), "thigh", o=(0, 1), wt=.94, wb=.82, xc=(-k * .6, k * .4), **q),
        *loft(f"{s}_th2", (0, -4.8), (0, -14.4), (5.8, 5.8, 2.9), (3.0, 3.2, 2.1), "thigh", o=(1, 1), wt=.96, wb=.82, xc=(k * .4, k * .2), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -14.2, 0), (62, 0, 0), [box(f"{s}_calf", (4, 9, 6), (k * .2, -2.4, -.6), (4, 0, 0), "shin"), box(f"{s}_shank", (3, 10, 4), (k * .2, -8.8, -.1), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -13.0, 0), (-48, 0, 0), [box(f"{s}_meta", (3, 9, 4), (k * .1, -3.7, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (5, 2, 4), (0, -1.0, .4), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 7), ("2", -k * 1.9, 20, 5), ("4", k * 1.9, -20, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .8])
        t += [box(f"{s}_toe{n}", (2, 2, L), o + d * (L / 2) + (0, -1.0, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (1, 1, 3), o + d * (L + .9) + (0, -1.4, 0), (0, ya, 0), "claw", -.05)]
    t += [box(f"{s}_hallux", (1, 2, 2), (-k * 2.3, -.9, -2.0), (0, 0, 0), "claw")]
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.8, 0), (20, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a watcher at the water: snout down, both eyes forward, then one very fast scoop"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    WATER = .90 / (SCALE / 16)                                                                          # surface of a full block of water, above the feet
    wide = lambda a, bag=0.0: {"l_ram": [0, -a, 0], "r_ram": [0, a, 0], "l_ramf": [0, 1.9 * a, 0], "r_ramf": [0, -1.9 * a, 0], "pouch": [bag * .5, 0, 0]}
    gape = lambda a, bag=0.0: add(jaw(a), wide(a * .42, bag))                                            # the halves of the jaw swing out as it opens

    class Irrit(A.Maker):
        def snout(self, pose):
            """tip of the snout: blocks in front of the hips, pixels above the feet"""
            rot = {b: v for b, v in pose.items() if b != "root"}; P = [p for c in self.m.parts["head"].cubes if c.key.startswith("tip") for p in self.m.cube_corners("head", c, rot).values()]
            return -min(p[2] for p in P) * SCALE / 16, pose["root"][1] - max(p[1] for p in P)

        def dip(self, stance, lean, slope, y, **k):
            """bends the neck until the snout is y pixels above the feet, the head sloping down by that angle"""
            f = lambda a: add(stance, body(lean), neck(a, slope - lean - a, **k)); return min((f(a) for a in np.arange(-60, 80, .5)), key=lambda p: abs(self.snout(p)[1] - y))

        def attack(self):
            s, arms, tail = self.stand, self.arms, self.tail; T = .8                                      # a snap: weak but very fast, then it lets go and snaps back
            k = [(0, s(0)), (.15, add(s(-.05, (-.05, .04)), neck(-22, 12), body(-5), gape(26), arms(14, 18, 10), tail(-3))), (.27, add(s(-.10, (.22, -.14)), neck(26, -18), body(10), gape(3), arms(30, 0, 24, 14), tail(3))),
                 (.42, add(s(-.09, (.20, -.13)), neck(20, -12, 14, 16, 12), body(7, 4), gape(4), arms(24, 0, 24, 10), tail(1, 6))), (.56, add(s(-.08, (.15, -.10)), neck(16, -10, -14, -16, -12), body(5, -4), gape(4), arms(20, 4, 20), tail(1, -6))), (.74, add(s(-.03, (.04, -.03)), neck(-8, 2), body(-3), gape(9))), (1, s(0))]
            self.put("attack", T, keyed(k), 32, False); self.hit = .27 * T; self.fish()

        def fish(self):
            """watch: stands in the water, neck folded, snout pointing down at 45 degrees so that both eyes look over it.  scoop: rushes forward with the lower jaw spread wide under water, shuts, lifts the full bag, lets the water run out, swallows.
            disgorge: bows before the young one and opens wide"""
            s, arms, tail = self.stand, self.arms, self.tail
            pose = self.dip(s(-.08, (.06, -.05)), 6, 22, WATER + 5)
            watch = lambda t: add(pose, body(.7 * S(2 * t)), neck(-1.0 * S(2 * t), .5 * S(2 * t), 10 * S(t), 14 * S(t), 4 * S(t)), jaw(2), arms(5 + 1.5 * S(2 * t), 6, 8), tail(-2, 6, t))
            self.put("watch", 5.0, watch, 60)
            deep = self.dip(s(-.17, (.20, -.14)), 16, 10, WATER - 5.5); far = self.dip(s(-.16, (.26, -.17)), 18, -2, WATER - 4.0); up = add(s(-.05, (.08, -.06)), body(-7)); start = watch(0)
            k = keyed([(0, start), (.12, add(s(-.12, (.02, -.02)), body(1), neck(-30, 34), gape(8), arms(8, 8, 8))), (.20, add(deep, gape(34), arms(26, 10, 14))), (.30, add(far, gape(36, 6), arms(30, 14, 14))), (.36, add(far, neck(-3, -6), gape(3, 14), arms(26, 10, 14))),
                       (.48, add(up, neck(-6, 14), gape(3, 20), arms(14, 10, 8))), (.60, add(up, neck(-8, 12), gape(6, 15), arms(12, 8, 8))), (.70, add(up, neck(-24, -26), gape(20, 9))), (.76, add(up, neck(-22, -34), gape(4, 6))), (.83, add(up, neck(-26, -28), gape(10, 2))), (.88, add(up, neck(-20, -22), gape(2))), (1, start)])
            self.put("scoop", 1.9, lambda t: add(k(t), {"head": [0, 0, 3.2 * S(12 * t) * wave(t, .46, .62)]}, tail(-.35 * k(t)["body"][0], 5, t)), 76, False)
            low = self.dip(s(-.13, (.12, -.09)), 13, 18, 11)
            q = keyed([(0, s(0)), (.20, add(low, gape(2, 18))), (.32, add(low, gape(30, 14))), (.40, add(low, neck(4, 4), gape(34, 8))), (.46, add(low, neck(-3, -4), gape(30, 6))), (.54, add(low, neck(4, 4), gape(34, 2))), (.70, add(low, gape(24))), (.82, add(s(-.04), neck(-4, 6), gape(4))), (1, s(0))])
            self.put("disgorge", 2.4, lambda t: add(q(t), arms(8 * wave(t, .1, .9), 6, 6), tail(-.3 * q(t)["body"][0], 5, t)), 60, False)
            print("snout (blocks ahead, px up; water", round(WATER, 1), ") watch", self.snout(start), "scoop", self.snout(deep), self.snout(far), "shut on tick", round(.36 * 38, 1), "young", self.snout(low), "tick", round(.40 * 48, 1))

        def clear(self, a):
            """fishing takes place in the water: the bottom of the lake is firm, the legs decide"""
            if a in [self.A.get(n) for n in DIPS]: return
            return super().clear(a)

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: looks round with short turns of the whole head, both eyes forward; claps the jaw and spreads it like a yawn; scratches with the thumb claw
            look = keyed([(0, neck()), (.05, neck(-4, 6)), (.09, neck(-4, 6, 16, 26, 6)), (.20, neck(-4, 6, 16, 26, 6)), (.24, neck(-4, 8, -18, -28, -8)), (.36, neck(-4, 8, -18, -28, -8)), (.42, neck(-10, -8)), (.58, neck(-12, -14)), (.64, neck(0, 2)), (.74, neck(16, 14, 24, 30, 12)), (.88, neck(16, 14, 24, 30, 12)), (.95, neck()), (1, neck())])
            yawn = lambda t: wave(t, .43, .58); scr = lambda t: wave(t, .74, .90)
            self.put("idle", 11.0, lambda t: add(s(-.02 + .010 * S(3 * t)), body(0, 0, 2.0 * S(t)), breathe(4 * t), look(t), gape(30 * yawn(t) + 5 * scr(t) * max(0, S(30 * t)), 8 * yawn(t)), tail(0, w * 1.3, t), arms(2 * S(2 * t) + 16 * scr(t), 8, 5 * S(2 * t) + 18 * scr(t) * S(26 * t))), 150)
            # threat: side on, sail tilted, snout down, jaw spread to its full width again and again, thumb claws out
            self.put("display", 2.6, lambda t: add(s(-.05 + .012 * S(2 * t), (.08, -.06)), body(-3, 9 * S(t), 6 * S(t)), neck(-14, 14, -10 * S(t), -14 * S(t)), gape(24 + 12 * S(2 * t), 8 + 6 * S(2 * t)), arms(36 + 4 * S(2 * t), 34, -8, -10), tail(4, 12, t)), 52)
            k = keyed([(0, s(0)), (.16, add(s(-.05), neck(10, 14), body(6), gape(6, 10))), (.30, add(s(0, (.05, -.04)), neck(-14, -14), body(-8), gape(30, 14), tail(5))), (.72, add(s(0, (.05, -.04)), neck(-15, -12), body(-8), gape(26, 8), tail(5))), (.86, add(s(-.02), neck(3, 0), gape(6))), (1, s(0))])
            self.put("call", 2.2, lambda t: add(k(t), jaw(4 * S(18 * t) * wave(t, .26, .76)), tail(0, 5, t)), 44, False)
    return Irrit(sp)


def post(mk):
    """in every other clip as well the halves of the lower jaw swing out when the mouth opens"""
    for a in mk.A.values():
        j = a["bones"].get("jaw", {}).get("rotation")
        if not j or "l_ram" in a["bones"]: continue
        for n, f in (("l_ram", -.42), ("r_ram", .42), ("l_ramf", .80), ("r_ramf", -.80)): a["bones"][n] = {"rotation": {t: [0, round(max(0, v[0]) * f, 2), 0] for t, v in j.items()}}


class Coat(T67.Coat):
    """three fishers of Brazil. forest: green kingfisher (dark bottle green, white collar and belly with green spots, the male with a rust red breast); desert: rufescent tiger heron (chestnut neck, brown back with fine black bars,
    white stripe down the throat); tundra: barred sorubim, the catfish (lead grey with black bars edged in white, white belly)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(14, 30, 27), (24, 52, 45), (34, 72, 60), (50, 94, 78), (104, 134, 112), (208, 212, 198), (238, 238, 228)],
            ("forest", 0): [(34, 46, 40), (50, 68, 58), (66, 86, 73), (86, 106, 90), (130, 142, 122), (204, 202, 184), (226, 222, 206)],
            ("desert", 1): [(34, 25, 22), (62, 44, 35), (88, 61, 45), (116, 80, 56), (150, 110, 78), (206, 178, 140), (232, 214, 184)],
            ("desert", 0): [(54, 44, 38), (80, 65, 54), (104, 85, 69), (128, 106, 85), (156, 133, 108), (198, 178, 150), (220, 204, 180)],
            ("arctic", 1): [(24, 27, 32), (62, 69, 78), (90, 99, 108), (118, 127, 134), (156, 163, 166), (216, 218, 214), (240, 240, 236)],
            ("arctic", 0): [(48, 50, 53), (84, 88, 92), (106, 110, 113), (128, 132, 133), (158, 160, 159), (202, 202, 197), (222, 221, 215)]}
    # rust or chestnut, eye, sail, edge of the sail, bag
    X = {("forest", 1): ((156, 74, 38), (206, 150, 70), (38, 86, 76), (222, 224, 210), (196, 120, 78)), ("forest", 0): ((190, 160, 116), (180, 136, 80), (74, 98, 84), (188, 186, 168), (188, 156, 124)),
         ("desert", 1): ((158, 72, 34), (238, 196, 62), (130, 62, 34), (40, 28, 24), (214, 170, 72)), ("desert", 0): ((166, 108, 72), (212, 176, 84), (134, 96, 70), (70, 54, 46), (196, 166, 112)),
         ("arctic", 1): ((26, 29, 34), (214, 190, 120), (74, 82, 92), (26, 29, 34), (206, 168, 158)), ("arctic", 0): ((66, 68, 70), (184, 168, 124), (100, 104, 108), (62, 64, 67), (190, 168, 160))}
    HEADC = {k: (v[0], v[1]) for k, v in X.items()}
    TONE_C = dict(forest=[(0, 6), (.26, 5.6), (.40, 4.6), (.46, 3.0), (.62, 2.4), (.82, 1.9), (1, 1.5)], desert=[(0, 5.8), (.16, 5.2), (.32, 4.0), (.55, 3.0), (.82, 2.3), (1, 1.8)], arctic=[(0, 6), (.24, 5.7), (.38, 4.6), (.55, 3.3), (.82, 2.4), (1, 1.8)])
    @property
    def pouch(self): return self.X[(self.v, int(self.male))][4]

    def marks(self, s, v, x, y, z): return 0

    def overlay(self, col, s, v, x, y, z, part):
        X = self.X[(self.v, int(self.male))]; k = 1 if self.male else .7; n = vnoise(x, y, z, 5, 1) - .5; ram = self.ramp
        if self.v == "forest":
            if part == "neck" and s > 40.5: return mix(col, ram[6], .9) if v < .46 else col                                                     # collar
            if part == "neck" or part == "torso" and s > 21 + 6 * n:                                                                       # breast band
                return mix(col, X[0], .88) if v < .60 + .10 * n else col
            if v < .44: d, r = cell(x, y, z, 4.4, 3); return mix(col, ram[2], .85 * k) if v > .14 and d < 1.2 else col                          # green spots on the white
            d, r = cell(x, y, z, 5.2, 9); return mix(col, ram[6], .72 * k) if part != "neck" and v < .82 and d < .8 else col                      # white spots, as on the wing
        if self.v == "desert":
            if part == "neck" or part == "torso" and s > 22 + 9 * (v - .5) + 6 * n: return mix(col, ram[6], .85) if v < .20 else mix(col, ram[0], .5) if v < .27 else mix(col, X[0], .86)
            w = (s + 1.4 * math.sin(y * 1.1) + 1.2 * n) % 3.4; return mix(col, ram[0], .62 * k) if w < 1.1 and v > .30 else mix(col, X[0], .30) if v < .3 else col
        if part == "neck" and s > 42: return col
        w = (s + 1.2 * math.sin(y * .5) + 1.8 * n) % 8.4; i = math.floor((s + 1.2 * math.sin(y * .5) + 1.8 * n) / 8.4); low = .30 + .16 * rnd(i, 2, 7)
        if v < low: d, r = cell(x, y, z, 5.0, 6); return mix(col, ram[0], .7 * k) if v > .16 and d < .9 else col
        return mix(col, ram[0], .90 * k) if w < 2.3 else mix(col, ram[6], .62 * k) if w < 3.5 or w > 7.3 else col

    def crest(self, c, face, i, j, rw, rh, z, ny):
        X = self.X[(self.v, int(self.male))]; col = {"forest": X[0], "desert": X[0], "arctic": self.ramp[5]}[self.v]
        return mul(mix(self.ramp[1], col, .85 if self.male else .5) if j > 0 or face == "top" else mix(col, (240, 224, 190), .25), .88 if (i + j) % 3 == 0 else 1.04)

    def face(self, col, part, x, y, z, v):
        """the coat on the head; z along the skull in half pixels, eye at 7.6, tip at 41"""
        X = self.X[(self.v, int(self.male))]; ram = self.ramp; k = 1 if self.male else .7
        if self.v == "forest":
            if part == "jaw": return mix(col, ram[6], .5) if z < 27 else mix(col, ram[2], .75)
            return mix(col, ram[6], .8) if part == "head" and z < -1.5 and y < 2 else mix(col, ram[2], .5) if part == "lip" else col
        if self.v == "desert":
            if part == "jaw": return mix(col, X[4], .55)
            if part == "lip": return mix(col, X[4], .5)
            return mix(col, X[0], .8 * k) if z < 9 else mix(col, ram[0], .45) if y > 1.4 - .1 * (z - 9) else mix(col, X[4], .45 * k)              # chestnut head, dark bill with a yellow edge
        if part == "jaw": return col
        d, r = cell(x, y, z, 5.0, 4); return mix(col, ram[0], .8 * k) if part in ("head", "lip") and d < 1.05 and z < 36 else col                          # dark spots, as on the flat head of the fish

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in CH.BONES: return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a); X = self.X[(self.v, int(self.male))]; ram = self.ramp; k = 1 if self.male else .7
        if c.role in ("sail", "root"):
            t0, b = interp(TOP, z), spine_y(z) - .4; h = max(0, min(1, (y - b) / max(2, t0 - b))); f = .92 if math.floor(z) % 3 == 0 else 1.03
            if c.role == "root": return mul(mix(T(1.7), X[2], .3), f)
            edge = face == "top" or y > t0 - 1.4; col = mix(T(1.7), X[2], min(1, h * 1.8))
            if self.v == "forest" and not edge: d, r = cell(x, y, z, 4.2, 5); col = mix(col, X[3], .75 * k) if d < .95 else col
            if self.v == "desert" and math.floor(y + .3 * z) % 3 == 0: col = mix(col, ram[0], .55 * k)
            if self.v == "arctic" and math.floor((z + .4 * y) / 2) % 3 == 0: col = mix(col, ram[0], .85 * k)
            return mul(mix(col, X[3], .8) if edge else col, f)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            col = self.overlay(T(interp(self.TONE_C[self.v], v)), s, v, x, y, z, part); return mul(col, .84) if v < .5 and (nr[1] > .5 or face == "front") else col
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; n = vnoise(x, y, z, 5, 2) - .5
        if c.role in ("foot", "toe") or c.key.endswith("shank"):
            leg = {"forest": T(1.8, .3), "desert": mix(T(3.0, .3), (122, 128, 92), .6), "arctic": T(2.6, .3)}[self.v]; return mul(leg, .84 if (j if face not in ("top", "bottom") else i + j) % 2 else 1.05)
        if self.v == "forest":
            col = T((5 if inner else 2.3) + n); d, r = cell(x, y, z, 4.8, 9); return mix(col, ram[6], .7 * k) if not inner and d < .8 else col
        if self.v == "desert": return mix(T((4.4 if inner else 3.0) + n), ram[0], .55 * k) if not inner and (y + 1.2 * n) % 3.4 < 1.1 else T((4.4 if inner else 3.0) + n)
        w = (z + .5 * y + 2 * n) % 8.4; col = T((5 if inner else 3.1) + n); return col if inner else mix(col, ram[0], .88 * k) if w < 2.2 else mix(col, ram[6], .5 * k) if w < 3.2 else col
