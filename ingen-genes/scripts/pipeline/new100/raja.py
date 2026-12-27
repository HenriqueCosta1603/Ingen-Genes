"""InGen Genes, new dinosaur no. 87 - Rajasaurus narmadensis, "king lizard of the Narmada". Few sharp blocks; head sculpted on its own (raja_head.py).
Known: brain case, snout pieces, back and tail vertebrae, hips and hind legs (Wilson et al. 2003). The outline follows the skeletals of its relatives Majungasaurus and Carnotaurus by S. Hartman (skeletaldrawing.com, only to take measurements),
moved towards the bones of the animal itself: second metatarsal 27.6 cm against 19.9 in a Majungasaurus of 5.4 m, thigh bone 15 cm wide at the knee, hip a little shorter than in Carnotaurus. Length 6.6 m (Grillo and Delcourt 2016). 1 model pixel = 3.6 cm.
Identity: one low blunt horn in the middle of the forehead, a heavy fore body on strong legs that are short, but longer than those of Majungasaurus; arms like stubs. Against the Majungasaurus: horn instead of a knob, smooth snout, higher legs;
against the Carnotaurus: one horn, not two, shorter legs.
Fact: Lameta Formation, Gujarat, India, 69 to 66 million years ago, dry land with a river and bushes between the lava flows of the Deccan, while India was an island; it lived among nesting titanosaurs. No spongy bone in the skull that would soften blows:
perhaps they shoved with the heads instead of ramming. Guess: that it ruled its ground and that others gave way; the pact for meat is made up; the colours (three animals of India: Bengal tiger, king cobra, Himalayan tahr)."""
from kit67 import *
from skin import *
import trex as T67
import raja_head as CH
SP, HIP, SCALE = "rajasaurus", 43, .576
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 10
SHOW = ("walk", "demand", "edict"); LABEL = dict(run="corre", attack="mordida", demand="cobra o tributo", edict="manda embora", display="ameaça")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 5), ("minecraft:leather", 2, 4)], guide="desert",
    parts=dict(skull=6, jaw=4, tooth=7, claw=3, spine=5, ribcage=3, pelvis=6, tail=4, hindlimb=6, forelimb=1, egg=1),
    java=["size(6.6, 2.0, 1.35, 0.95, 0.65)", "body(1250, 7.4, 14)", "egg(EggSize.MEDIUM, 11000, 0xC8742E, 0x2A201C)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 65, 45, Defense.FIGHT)", "strike(6, 20)", "famousFor(SourceType.BONE)", "reigns()"],
    pt=("Rajassauro", "Cretáceo Sup. · Carnívoro", "Agache e dê carne: é o tributo. Ele expulsa monstros e caçadores dali, até voltar para cobrar de novo.\n\nDNA: Deserto. O osso fóssil é 3x mais provável de ser dele."),
    en=("Rajasaurus", "Late Cretaceous · Carnivore", "Crouch and give it meat, the tribute. It drives monsters and hunters away, until it comes for more.\n\nDNA: Desert. Fossil bones are 3x more likely to be its own."))
CYCLE = dict(walk=(1.15, .82, .66, .15, .04, .022, 0, 4, 32), run=(.54, 1.00, .40, .26, .07, .034, 5, 2.5, 44), stalk=(1.8, .80, .73, .13, .12, .006, 4, 2, 24),
             t=1.3, tail=(1, .85, .75, .75), wave=6, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-107, 37.6, .6, .6, .7), t5=(-91, 39.6, 1.2, 1.4, 1.3), t4=(-70, 41.0, 2.1, 2.7, 2.3), t3=(-48, 41.6, 3.5, 5.0, 3.8), t2=(-27, 42.4, 4.9, 7.6, 5.3), t1=(-10, 43.0, 6.2, 11.8, 6.2),
          h1=(4, 43.4, 7.0, 14.6, 6.7), b1=(16, 43.8, 7.3, 14.6, 7.3), b2=(27, 44.2, 6.9, 14.2, 7.1), b3=(36, 44.6, 5.8, 12.6, 5.8))
NK = dict(n0=(32, 44.8, 6.0, 11.6, 6.2), n1=(45, 46.6, 4.9, 7.8, 5.2), n2=(56, 52.0, 4.0, 6.8, 4.5))
PIV = dict(body=(0, 43), tail_1=(-10, 43.0), tail_2=(-27, 42.4), tail_3=(-48, 41.6), tail_4=(-70, 41.0), neck_1=(35, 44.8), neck_2=(45.5, 47.2), head=(57, 53.4))


def build(hip=HIP):
    m = D.Model(SP, 3.4, shadow=1.5); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, tuck=True, **{**dict(wt=.92, wb=.8), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)

    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "loin", "h1", "b1", "torso", o=(1, 1)), *seg("body", "chest", "b1", "b2", "torso", o=(1, 1)), *seg("body", "breast", "b2", "b3", "torso", o=(1, 0)),
        *pair("shoulder", (2, 11, 5), (6.3, -1.0, 29), (-34, 6, 0), "torso")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(1, 1), ot=-3)])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(2, 0), ob=4)])
    A, B = PIV["neck_2"], PIV["head"]; CH.add(m, "neck_2", (0, B[1] - A[1], B[0] - A[0]), PITCH)
    bone("tail_1", "body", [*seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 3))])
    bone("tail_2", "tail_1", [*seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 2))])
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, 2))])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, 2)), *seg("tail_4", "tail5", "t6", "t5", "tail", o=(0, 1), wb=.98)])
    for s, k in (("l", 1), ("r", -1)): arm(m, s, k); leg(m, s, k, hip)
    return m


def arm(m, s, k):
    """a stub: upper arm as long as the hand is not, forearm shorter than wide, no wrist to bend, four short fingers; lies back along the ribs"""
    m.add(f"{s}_arm", "body", (k * 6.2, -9.6, 33.0), (62, 0, k * 6), [box(f"{s}_upper", (3, 7, 3), (k * .3, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .3, -6.0, 0), (14, 0, 0), [box(f"{s}_lower", (3, 3, 3), (0, -1.0, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -2.3, 0), (6, 0, 0), [*[box(f"{s}_f{i}", (1, n, 1), (k * o, -.3 - n / 2, z), (a, 0, 0), "arm", .04 + .02 * i) for i, (z, a, n, o) in enumerate(((1.6, -16, 1, 0), (.55, -5, 2, .1), (-.55, 5, 2, -.05), (-1.6, 16, 1, .05)))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False, tuck=True)
    m.add(f"{s}_thigh", None, (k * 5.6, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -6), (5.8, 7.6, 3.6), (7.4, 8.0, 4.2), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.0, k * .5), **q),
        *loft(f"{s}_th2", (0, -6), (0, -18.6), (7.4, 7.6, 4.0), (4.0, 4.4, 3.0), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .5, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -18.6, 0), (64, 0, 0), [box(f"{s}_calf", (6, 11, 9), (k * .3, -3.6, -1.0), (5, 0, 0), "shin"), box(f"{s}_shank", (5, 12, 5), (k * .3, -11.4, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -16.8, 0), (-46, 0, 0), [box(f"{s}_meta", (5, 11, 4), (k * .2, -4.5, 0), (0, 0, 0), "foot", .15)])
    t = [box(f"{s}_pad", (6, 3, 6), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 2.2, 18, 6), ("4", k * 2.2, -20, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3 if n == "3" else 2, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 3), o + d * (L + .8) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.5, 1.4, -2.4), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -9.2, 0), (18, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """walks like one who owns the place; the horn speaks: lowered, thrust forward, thrown up"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Raja(A.Maker):
        def attack(self):                                                               # one short lunge, shuts on tick 6, then the neck braces and hauls back
            s, arms, tail = self.stand, self.arms, self.tail; T = .9; h = .3 / T
            k = [(0, s(0)), (.17, add(s(-.03, (-.06, .05)), neck(-18, -4), body(-5), jaw(38), arms(8), tail(4))), (h, add(s(-.10, (.26, -.16)), neck(18, -4), body(9), jaw(3), arms(-8), tail(-4))),
                 (.50, add(s(-.09, (.12, -.10)), neck(20, 8, 0, 0, 5), body(5), jaw(4), arms(6), tail(-3))), (.66, add(s(-.07, (.02, -.04)), neck(12, 8, 0, 0, -5), body(1), jaw(4), arms(6), tail(2))),
                 (.80, add(s(-.04, (.02, -.02)), neck(4, 2), body(0), jaw(10), tail(2))), (1, s(0))]
            f = keyed(k); self.put("attack", T, f, 28, False); self.hit = h * T

        def calm(self):
            super().calm(); s, arms, tail, w = self.stand, self.arms, self.tail, self.c["wave"]
            breathe = lambda t: add(body(1.0 * S(t)), {"neck_1": [-1.0 * S(t), 0, 0]})
            # idle: head low, smells along the ground, looks up, turns to both sides, a wriggle of the useless arms, a slow gape
            look = keyed([(0, neck()), (.05, neck()), (.13, neck(16, 10, 6, 8)), (.26, neck(16, 10, -9, -10)), (.34, neck(-6, -6)), (.42, neck(-4, -2, -22, -24, -4)), (.51, neck(-4, -2, -22, -24, -4)), (.59, neck(-2, 0, 18, 20, 4)),
                          (.67, neck(-2, 0, 18, 20, 4)), (.74, neck()), (.80, neck(-6, -12)), (.88, neck(-8, -16, 0, 0, 6)), (.94, neck()), (1, neck())])
            sniff = lambda t: 2.0 * max(0, S(26 * t)) if .11 < t < .28 else 0
            wig = lambda t: wave(t, .43, .52) + wave(t, .78, .92)
            self.put("idle", 12.0, lambda t: add(s(-.03 - .03 * wave(t, .06, .32) + .012 * S(2 * t)), body(4 * wave(t, .06, .32), 0, 1.6 * S(t)), breathe(4 * t), look(t), neck(0, -sniff(t)), jaw(1.2 * sniff(t) + 36 * wave(t, .78, .92)), tail(0, w * 1.5, t),
                                                 arms(3 * S(2 * t) + 16 * wig(t) * S(20 * t), 5 * wig(t), 3)), 120)
            # threat: stands high in front, throat down, jaws open, the knob towards the other one, arms beating
            self.put("display", 3.0, lambda t: add(s(.0 + .012 * S(2 * t), (.08, -.06)), body(-8 + 2 * S(2 * t), 6 * S(t), 4 * S(t)), jaw(24 + 8 * S(2 * t + .1)), neck(4, 18 + 4 * S(2 * t), 7 * S(t), 10 * S(t + .04), 12 * S(t + .1)), arms(18 + 14 * S(8 * t), 10, 4), tail(8, 14, t + .4)), 60)
            k = keyed([(0, s(0)), (.14, add(s(-.05), neck(14, 6), body(7))), (.30, add(s(.01, (.08, -.06)), neck(-14, -12), body(-11), jaw(38), arms(16), tail(6))),
                       (.74, add(s(.01, (.08, -.06)), neck(-16, -13), body(-11), jaw(34), arms(16), tail(6))), (.87, add(s(-.02), neck(2, 0), body(-2), jaw(8))), (1, s(0))])
            self.put("call", 2.6, lambda t: add(k(t), jaw(3 * S(12 * t) * wave(t, .26, .78)), neck(1.0 * S(12 * t) * wave(t, .26, .78), 0, 7 * S(t) * wave(t, .28, .76), 7 * S(t) * wave(t, .28, .76)), tail(0, 4, t)), 52, False)
            # "demand": stands before somebody, lowers the horn, paws, throws the head up with the mouth open, waits with it held aside
            beg = keyed([(0, add(neck(2, 6), body(2))), (.10, add(neck(20, 14), body(8))), (.30, add(neck(22, 12), body(8))), (.38, add(neck(-12, -12), body(-7), jaw(26))), (.50, add(neck(-12, -10), body(-7), jaw(22))),
                         (.58, add(neck(0, 2, 8, 12, 8), body(0), jaw(2))), (.74, add(neck(0, 2, 8, 12, 8), body(0))), (.80, add(neck(0, 2, -8, -12, -8), body(0), jaw(2))), (.95, add(neck(0, 2, -8, -12, -8), body(0))), (1, add(neck(2, 6), body(2)))])
            paw = lambda t: wave(t, .12, .19) + wave(t, .21, .28)                                                                # noqa: E731
            def demand(t):
                p, r = paw(t), -.02 * self.H; q = (t - .12) / .07 if t < .2 else (t - .21) / .07
                foot = self.L.solve(self.L.z0 + (.12 * math.cos(math.pi * max(0, min(1, q)))) * p * self.H, self.L.y0 + .11 * p * self.H, -10 + 16 * p, 18 * p, r) if p else self.L.solve(self.L.z0, self.L.y0, -10, 0, r)
                return add(A.root(r), foot, self.R.solve(self.R.z0, self.R.y0, -10, 0, r), beg(t), breathe(3 * t), arms(3 + 14 * wave(t, .36, .54) * S(14 * t), 6 * wave(t, .36, .54)), tail(1, w * 1.4, 2 * t), jaw(2 * max(0, S(4 * t))))
            self.put("demand", 5.0, demand, 120)
            # "edict": breathes in, throws the horn up, then leans into a roar and sweeps it from left to right over everybody in front
            e = keyed([(0, s(0)), (.14, add(s(-.03, (-.04, .04)), neck(16, 16), body(8), jaw(4))), (.27, add(s(.01, (.08, -.06)), neck(-20, -8), body(-12), jaw(30), arms(14, 8), tail(7))),
                       (.38, add(s(-.08, (.20, -.14)), neck(2, -14, 16, 18, 6), body(6), jaw(44), arms(16, 10), tail(1))), (.70, add(s(-.08, (.20, -.14)), neck(2, -14, -16, -18, -6), body(6), jaw(42), arms(16, 10), tail(1))),
                       (.82, add(s(-.04, (.08, -.06)), neck(10, 4), body(4), jaw(8))), (1, s(0))])
            roar = lambda t: wave(t, .24, .80) ** .5                                                                             # noqa: E731
            self.put("edict", 2.4, lambda t: add(e(t), jaw(2.5 * roar(t) * S(19 * t)), neck(0, 1.2 * roar(t) * S(19 * t)), tail(0, 7, t)), 60, False)
            # two males: horn against horn, a slow shove with the whole weight, no run-up
            h = lambda y, z, p: add(s(-.07, (.18 + z, -.16 + z)), neck(24, 18, y * .4, y, y), body(11, y * .3), arms(-6), tail(-3 + p, -y))          # noqa: E731
            self.put("headbutt", 2.0, keyed([(0, s(0)), (.14, add(s(-.04, (.06, -.05)), neck(10, 14), body(5))), (.24, h(0, 0, 0)), (.36, h(7, .03, 1)), (.48, h(-6, -.03, 2)), (.60, h(8, .04, 1)), (.72, h(-4, 0, 0)), (.86, add(s(-.02), neck(-6, 4), body(-3), jaw(12))), (1, s(0))]), 52, False)
    return Raja(sp)


class Coat(T67.Coat):
    """forest: Bengal tiger (orange, black stripes, white belly and cheeks); desert: king cobra (olive brown, narrow pale chevrons, yellow throat); tundra: Himalayan tahr (dark copper brown, straw-coloured mane over neck and shoulders, nearly black face)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(32, 24, 22), (120, 60, 26), (168, 88, 34), (198, 112, 44), (218, 138, 64), (238, 212, 178), (247, 236, 216)],
            ("forest", 0): [(66, 54, 46), (124, 86, 58), (150, 108, 74), (170, 126, 88), (186, 146, 108), (216, 194, 166), (228, 212, 190)],
            ("desert", 1): [(36, 34, 24), (70, 64, 40), (94, 86, 52), (116, 106, 64), (140, 128, 80), (206, 186, 116), (228, 212, 152)],
            ("desert", 0): [(74, 68, 54), (102, 93, 72), (122, 112, 87), (140, 129, 102), (158, 146, 118), (194, 180, 146), (212, 200, 170)],
            ("arctic", 1): [(28, 22, 22), (62, 40, 32), (88, 56, 42), (112, 73, 53), (136, 94, 68), (196, 168, 122), (226, 206, 164)],
            ("arctic", 0): [(66, 56, 52), (92, 76, 67), (112, 94, 82), (131, 112, 98), (150, 131, 115), (186, 168, 146), (206, 191, 170)]}
    # horn, eye
    HEADC = {("forest", 1): ((66, 48, 40), (222, 172, 58)), ("forest", 0): ((108, 88, 72), (184, 150, 82)), ("desert", 1): ((196, 152, 62), (190, 98, 40)), ("desert", 0): ((150, 128, 88), (164, 112, 64)),
             ("arctic", 1): ((74, 72, 78), (206, 130, 50)), ("arctic", 0): ((112, 106, 104), (172, 128, 78))}
    TONE_C = dict(forest=[(0, 6), (.16, 5.7), (.27, 5.0), (.36, 4.0), (.60, 3.2), (.85, 2.6), (1, 2.2)], desert=[(0, 5.9), (.16, 5.3), (.28, 4.3), (.5, 3.4), (.8, 2.7), (1, 2.1)], arctic=[(0, 5.4), (.14, 4.6), (.30, 3.6), (.60, 2.8), (.85, 2.1), (1, 1.6)])

    def marks(self, s, v, x, y, z): return 0

    def stripe(self, u, w, n):
        """u in stripes along the body, w = 0 at the lower end of a stripe .. 1 at the back; tapers below, is forked and broken in places"""
        q = math.floor(u); f = u - q - .5; h = rnd(q, 7, 3)
        if w < .32 * h: return False
        half = (.11 + .13 * min(1, max(0, (w - .32 * h) * 2.2))) * (1 - .45 * max(0, w - .75) * 4 * (h > .5))
        return abs(f + .16 * n) < half and not (h > .62 and abs(w - .55) < .07) or h > .3 and w > .62 and abs(f - .30 * (1 if h > .6 else -1)) < .055

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .55; dark = self.ramp[0]
        if self.v == "forest":
            if part == "tail" and s < -40: return mix(col, dark, .88 * k) if s < -98 or (s + 300) % 10 < 3.6 + 1.5 * n else col       # rings, black tip
            L = 7.4 if part != "neck" else 6.2
            return mix(col, dark, .9 * k) if self.stripe((s + (1 - v) * 3.5 + 2.4 * n + 300) / L, (v - .16) / .84, n) else col
        if self.v == "desert":
            L = 11 if part != "tail" else interp([(-107, 6), (-10, 11)], s); q = (s - 9 * abs(v - .72) * (1.4 if v < .72 else .6) + 1.0 * n + 300) % L       # chevrons, the point forward
            if part == "neck" and v < .30: return mix(col, (232, 176, 62) if m else (204, 176, 118), .55)
            if v < .2: return mix(col, dark, .35 * k) if q < 1.2 else col
            return mix(col, self.ramp[6], .85 * k) if q < 1.7 else mix(col, dark, .55 * k) if q < 3.0 or q > L - 1.1 else col
        if part == "neck" or part == "torso" and s > 17 + 9 * abs(v - .5) + 6 * n:                                                                       # the mane: long strands, darker at the edge
            g = rnd(math.floor(s * 1.1 + v * 4), math.floor(x), 5); c = self.ramp[6 if g > .72 else 5 if g > .22 else 4]
            return mix(col, c, (.92 if m else .4) * (1 if v < .93 else .35))
        if v > .9 - .05 * n: return mix(col, dark, .6 * k)                                                                                       # dark line along the back
        return mix(col, dark, .75 * k) if part == "tail" and s < -78 + 8 * n else col

    def face(self, col, part, x, y, z, v):
        """the coat on the head; half pixels, eye at z 12.6, y 0; tip at 37"""
        m = self.male; k = 1 if m else .55; dark, pale = self.ramp[0], self.ramp[6]; d = math.hypot(y - .1, z - 12.6)
        if self.v == "forest":
            if part == "jaw": return mix(col, pale, .8)
            if x > 3 and 3.4 < d < 5.4 and (y > 1 or z > 15): col = mix(col, pale, .75)                                                  # white over the eye
            if x > 3 and z < 11 and y < 1: col = mix(col, pale, .8)                                                                        # white cheeks
            if x > 3 and z < 11 and (z + .5 * y + 40) % 4.6 < 1.5: return mix(col, dark, .9 * k)
            if y > 2 and z < 24 and (z + 40) % 4.2 < 1.3 and x > 1: return mix(col, dark, .85 * k)
            return mix(col, pale, .7) if y < -8 and z > 14 else col
        if self.v == "desert":
            if part == "jaw": return mix(col, (232, 176, 62) if m else (204, 176, 118), .5)
            if x > 3 and abs(y + .4 * (12.6 - z) - 1.5) < 1.1 and z < 11: return mix(col, dark, .8 * k)
            if z > 24 and abs(z - 26) < 1: return mix(col, pale, .7 * k)
            return mix(col, dark, .7 * k) if y < -4 and (z + 40) % 5 < 1.0 else col                                                           # dark seams between the lip scales
        if z < 1.5 and part == "head": return mix(col, self.ramp[5], .8 * k)
        return mix(col, dark, (.8 if part == "head" else .5) * k * (1 if z < 30 else .5))

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return CH.texel(self, bone, c, face, i, j, rw, rh)
        _n, _q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t - (1.4 if c.role == "thigh" and face == "front" else 0), c, face, i, j, x, y, z, a)
        if c.role in ("torso", "neck", "tail"):
            s, v = self.spine(bone, y, z); v = max(0, min(1, v)); part = "tail" if bone[:4] == "tail" else "neck" if bone[:4] == "neck" else "torso"
            t = interp(self.TONE_C[self.v], v) - (.5 if v < .16 and part != "tail" and math.floor(s) % 4 == 0 else 0)
            col = self.overlay(T(t), s, v, x, y, z, part)
            return mul(col, .76) if v < .5 and (nr[1] > .5 or face == "front") else col                                      # ledges in the pale part stay in the shade
        if c.role not in ("thigh", "shin", "arm", "foot", "toe"): return super().texel(bone, c, face, i, j, rw, rh)
        out = nr[0] * (1 if x > 0 else -1); inner = out < -.5; k = 1 if self.male else .55; n = vnoise(x, y, z, 5, 2) - .5; dark = self.ramp[0]
        if self.v == "forest":
            if c.role in ("foot", "toe", "arm"): return T(3.4, .5)
            col = T((5.4 if inner else 3.3) + n * .8); u = (y + 1.2 * abs(z) * .4 + 2.5 * n + 100) / 6.2; f = u - math.floor(u)
            return mix(col, dark, .88 * k) if not inner and f < .30 + .1 * n and rnd(math.floor(u), math.floor(z / 5), 3) > .22 else col
        if self.v == "desert":
            col = T((4.6 if inner else 3.2) + n * .8 - (.9 if c.role in ("foot", "toe") else 0)); q = (y - .5 * abs(z) + 1.2 * n + 100) % 9
            return mix(col, self.ramp[6], .8 * k) if not inner and c.role in ("thigh", "shin") and q < 1.4 else mix(col, dark, .5 * k) if not inner and c.role in ("thigh", "shin") and q < 2.6 else col
        if c.role == "thigh": return T(3.4 if inner else 2.5 + n, .6)
        return T(.8 if self.male else 2.0, .5)
