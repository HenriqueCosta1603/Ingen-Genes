"""InGen Genes, new dinosaur no. 41 - Majungasaurus crenatissimus. Few sharp blocks; proportions measured on the skeletal of FMNH PR 2100 by S. Hartman (skeletaldrawing.com, 5.4 m), head after
Sampson & Witmer 2007 (majung_head.py). Here a big old animal of 6.4 m. 1 model pixel = 3.5 cm.
Identity: long and low: a trunk and tail of a 6 m hunter on legs so short that the hip stands at 1.3 m; short tall rough head with one knob on the forehead; deep neck; arms like stubs that point backwards,
four short fingers without claws that could not bend. Against the Carnotaurus: no pair of horns, shorter legs, slower; against the Masiakasaurus: four times as long, blunt snout.
Fact: 5.6 to 7 m, 0.75 to 1.1 t; Maevarano Formation, Madagascar, 70 to 66 million years ago, a land of long droughts; bones of its own kind carry the marks of its teeth (Rogers et al. 2003), the only sure
cannibal among the great hunters; skull and neck built to bite and hold on instead of slashing; full grown only after 20 years; stubby arms (Burch & Carrano 2012).
Unknown: whether it killed its own kind or only ate the dead. Guess: that the weaker one lay flat to be spared (as Komodo dragons do), and the colours (ground boa of Madagascar, radiated tortoise, indri)."""
from kit67 import *
from skin import *
import trex as T67
import majung_head as CH
SP, HIP, SCALE = "majungasaurus", 36.5, .56
SHUT = (0, 0, 0); SHUTX = 0.95; PITCH = 10
SHOW = ("walk", "run", "attack", "hook", "cower", "display"); LABEL = dict(run="corre", attack="mordida", hook="morde e segura", cower="se rende ao mais forte", display="ameaça")
INFO = dict(clade="THEROPOD", regions=["desert"], drops=[("minecraft:bone", 3, 5), ("minecraft:leather", 2, 4)], guide="desert",
    parts=dict(skull=6, jaw=5, tooth=8, claw=3, spine=5, ribcage=4, pelvis=4, tail=5, hindlimb=4, forelimb=1, egg=1),
    java=["size(6.4, 1.75, 1.35, 0.95, 0.65)", "body(1100, 6.6, 14)", "egg(EggSize.MEDIUM, 11000, 0x8A5A34, 0xE6D2A2)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.AMBUSH, Activity.DIURNAL, 60, 35, Defense.FIGHT)", "strike(6, 20)", "famousFor(SourceType.TOOTH)", "hooks(2.2, 2.1)", "devours()"],
    pt=("Majungassauro", "Cretáceo Sup. · Carnívoro", "Morde e não solta. Com fome, faz os menores se renderem. Faminto, caça e come até eles.\n\nDNA: Deserto. O dente fóssil é 3x mais provável de ser dele."),
    en=("Majungasaurus", "Late Cretaceous · Carnivore", "Bites and holds on. When hungry it makes smaller ones yield. Starving, it hunts and eats them.\n\nDNA: Desert. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(1.15, .82, .66, .15, .04, .024, 0, 4, 32), run=(.58, 1.00, .42, .24, .07, .034, 5, 2.5, 42), stalk=(1.8, .80, .73, .13, .12, .006, 4, 2, 24),
             t=1.3, tail=(1, .85, .75, .75), wave=6, strike="slash")
# z, y, up, down, half width
ST = dict(t6=(-104, 25.2, .6, .6, .7), t5=(-90, 30.4, 1.1, 1.3, 1.2), t4=(-70, 33.4, 1.9, 2.3, 2.2), t3=(-48, 34.2, 3.4, 4.8, 3.7), t2=(-27, 35.6, 5.0, 7.4, 5.3), t1=(-10, 36.4, 6.2, 12.6, 6.4),
          h1=(4, 36.8, 7.0, 15.8, 6.9), b1=(16, 37.0, 7.6, 15.6, 7.6), b2=(27, 37.2, 7.0, 14.8, 7.3), b3=(36, 37.4, 5.7, 12.8, 5.8))
NK = dict(n0=(32, 37.6, 5.8, 11.4, 6.3), n1=(46, 37.8, 4.8, 7.7, 5.2), n2=(59, 41.6, 4.0, 7.2, 4.6))
PIV = dict(body=(0, 36.5), tail_1=(-10, 36.4), tail_2=(-27, 35.6), tail_3=(-48, 34.2), tail_4=(-70, 33.4), neck_1=(35, 37.6), neck_2=(46.5, 38.2), head=(60, 42.6))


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
    m.add(f"{s}_arm", "body", (k * 6.2, -9.4, 33.5), (62, 0, k * 6), [box(f"{s}_upper", (3, 7, 3), (k * .3, -2.8, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .3, -6.0, 0), (14, 0, 0), [box(f"{s}_lower", (2, 3, 4), (0, -1.0, 0), (0, 0, 0), "arm", .05)])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -2.3, 0), (6, 0, 0), [*[box(f"{s}_f{i}", (1, n, 1), (k * o, -.3 - n / 2, z), (a, 0, 0), "arm", .04 + .02 * i) for i, (z, a, n, o) in enumerate(((1.6, -16, 1, 0), (.55, -5, 2, .1), (-.55, 5, 2, -.05), (-1.6, 16, 1, .05)))]])


def leg(m, s, k, hip):
    q = dict(limb=True, side=False, tuck=True)
    m.add(f"{s}_thigh", None, (k * 5.6, hip, 0), (-36, 0, 0), [
        *loft(f"{s}_th1", (-1, 5), (0, -5), (5.8, 7.6, 3.6), (7.4, 8.0, 4.2), "thigh", o=(0, 1), wt=.94, wb=.8, xc=(-k * 1.0, k * .5), **q),
        *loft(f"{s}_th2", (0, -5), (0, -15.4), (7.4, 7.6, 4.0), (3.9, 4.3, 3.0), "thigh", o=(1, 1), wt=.96, wb=.8, xc=(k * .5, k * .3), **q)])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -15.4, 0), (65, 0, 0), [box(f"{s}_calf", (6, 10, 9), (k * .3, -3.2, -1.0), (5, 0, 0), "shin"), box(f"{s}_shank", (5, 11, 5), (k * .3, -10.2, -.2), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -14.9, 0), (-48, 0, 0), [box(f"{s}_meta", (5, 10, 4), (k * .2, -4.1, 0), (0, 0, 0), "foot")])
    t = [box(f"{s}_pad", (6, 3, 6), (0, -1.5, .2), (0, 0, 0), "foot")]
    for n, x, yaw, L in (("3", 0, 0, 8), ("2", -k * 2.2, 18, 6), ("4", k * 2.2, -20, 6)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, 1.0])
        t += [box(f"{s}_toe{n}", (3 if n == "3" else 2, 3, L), o + d * (L / 2) + (0, -1.5, 0), (0, ya, 0), "toe"), box(f"{s}_claw{n}", (2 if n == "3" else 1, 2, 3), o + d * (L + .8) + (0, -2.0, 0), (0, ya, 0), "claw")]
    t += [box(f"{s}_hallux", (1, 2, 3), (-k * 2.5, 1.4, -2.4), (20, 0, 0), "claw")]                    # the first toe does not touch the ground
    m.add(f"{s}_toe", f"{s}_foot", (0, -8.4, 0), (19, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """walks low and long; bites and does not let go; the weaker of two lies flat on the ground"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Majung(A.Maker):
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
            # "hook": jaws shut on prey in front of it, legs braced, whole neck hauls back once a round. DinoHook.java measures its place on this clip
            pull = lambda t: wave(t, .28, .82) ** .7
            side = lambda t: S(2 * t) * (1 - pull(t))
            self.put("hook", 1.6, lambda t: add(s(-.16 + .03 * pull(t), (.13 - .04 * pull(t), -.10)), body(12 - 7 * pull(t), 2 * side(t), 2 * side(t)), neck(16 - 6 * pull(t), 6 + 7 * pull(t), 5 * side(t), 9 * side(t), 10 * side(t)), jaw(10 + 2 * max(0, S(t + .1))),
                                                  arms(8 - 10 * pull(t), 8 * pull(t)), tail(-5 + 3 * pull(t), 8, t)), 48)
            # "cling": the same at the flank of something bigger: head higher, dragged along, feet sliding
            self.put("cling", 1.6, lambda t: add(s(-.08 + .02 * S(2 * t), (.15 + .02 * S(t), .03 - .02 * S(t))), body(-10 + 3 * pull(t), 2 * S(t), 3 * S(t)), neck(-4 + 6 * pull(t), 10 + 5 * pull(t), 5 * S(t), 8 * S(t), 9 * S(2 * t)), jaw(12 + 3 * max(0, S(t + .1))),
                                                   arms(20 - 10 * pull(t), 8), tail(-8, 11, t)), 48)
            # "cower": gives in: belly on the ground, neck stretched out flat, head turned aside, tail still; trembles, looks up once
            up = lambda t: wave(t, .52, .80) ** .6
            r = self.H - self.belly + .5 - self.H; z = lambda leg: leg.l3 + leg.l2 * .25
            sit = add(A.root(r), self.L.solve(z(self.L), self.L.y0, -82, 0, r), self.R.solve(z(self.R), self.R.y0, -82, 0, r))
            self.put("cower", 4.0, lambda t: add(sit, body(2 + .8 * S(4 * t) + .35 * S(20 * t)), neck(15 - 6 * up(t), -4 - 9 * up(t), 7, 9 - 14 * up(t), 13 * (1 - up(t))), jaw(3 + 2 * max(0, S(4 * t))), arms(-10, 4), tail(-4, 3, t)), 96)
    return Majung(sp)


class Coat(T67.Coat):
    """forest: the ground boa of Madagascar (rosy brown, dark hourglass marks with a cream spot along the flank, dark band behind the eye);
    desert: a radiated tortoise (dark plates with yellow rays on the back, yellow face with a black cap); tundra: an indri (black and white in big patches, white crown)"""
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values())
    RAMP = {("forest", 1): [(38, 26, 26), (92, 56, 46), (130, 84, 64), (160, 111, 85), (186, 142, 110), (216, 184, 150), (234, 212, 184)],
            ("forest", 0): [(66, 52, 48), (104, 80, 68), (128, 102, 86), (148, 122, 104), (168, 143, 123), (198, 177, 156), (214, 197, 177)],
            ("desert", 1): [(36, 29, 26), (92, 70, 42), (140, 109, 58), (176, 141, 76), (202, 169, 98), (224, 197, 132), (236, 216, 164)],
            ("desert", 0): [(76, 65, 53), (112, 95, 70), (140, 121, 89), (162, 142, 106), (180, 161, 124), (202, 185, 150), (216, 202, 172)],
            ("arctic", 1): [(30, 30, 35), (74, 74, 79), (120, 119, 121), (164, 162, 160), (200, 197, 193), (224, 221, 216), (238, 236, 231)],
            ("arctic", 0): [(84, 82, 82), (110, 107, 105), (138, 134, 130), (164, 160, 154), (186, 181, 175), (207, 203, 197), (220, 217, 211)]}
    # horn of the knob and the nose, eye
    HEADC = {("forest", 1): ((140, 56, 52), (214, 160, 72)), ("forest", 0): ((116, 88, 74), (180, 142, 82)), ("desert", 1): ((196, 104, 46), (196, 172, 104)), ("desert", 0): ((146, 112, 78), (172, 148, 96)),
             ("arctic", 1): ((92, 118, 150), (196, 190, 92)), ("arctic", 0): ((116, 122, 130), (170, 162, 98))}
    TONE_C = dict(forest=[(0, 6), (.18, 5.6), (.32, 4.7), (.46, 3.9), (.70, 3.2), (.88, 2.6), (1, 2.1)], desert=[(0, 5.9), (.22, 5.2), (.40, 4.2), (.75, 3.5), (1, 3.0)], arctic=[(0, 6), (.25, 5.7), (.50, 5.0), (.80, 4.4), (1, 4.0)])

    def marks(self, s, v, x, y, z): return 0

    def boa(self, col, u, w, k):
        """one hourglass mark: u across, w up, both -1 to 1 at its rim"""
        a = abs(u) / (.55 + .45 * abs(w)); r = max(a, abs(w))
        if r > 1.22: return col
        if r > 1: return mix(col, self.ramp[6], .45 * k)
        return mix(col, self.ramp[6], .75 * k) if abs(w) < .34 and abs(u) < .22 else mix(col, self.ramp[0], .84 * k)

    def ray(self, col, a, b, k):
        """plate of the tortoise: a along the body, b up, in pixels from its middle"""
        r = math.hypot(a, b); q = (math.atan2(b, a) / math.tau * 9 + 9.25) % 1
        return mix(col, self.ramp[5], .35 * k) if r < 1.7 or abs(q - .5) < .15 + .35 / max(r, 1) else mix(col, self.ramp[0], .84 * k)

    def overlay(self, col, s, v, x, y, z, part):
        m = self.male; n = vnoise(x, y, z, 6, 1) - .5; k = 1 if m else .55; dark = self.ramp[0]
        if self.v == "forest":
            L = 15 if part == "torso" else 13 if part == "neck" else interp([(-104, 9), (-10, 14)], s); u = ((s + 1.5 * n + 300) % L - L / 2) / (L * .36)
            if part == "tail" and s < -76: return mix(col, dark, .8 * k) if (s + 300) % 9 < 4.5 else col
            if v > .84: return mix(col, dark, .62 * k) if abs(((s + L / 2 + 300) % L) - L / 2) < L * .17 and abs(x) < 4 + 2 * n else col      # bars across the back, between the marks
            return self.boa(col, u, (v - .55) / .25, k)
        if self.v == "desert":
            lim = interp([(-104, .1), (-60, .3), (-10, .44), (30, .46), (60, .56)], s)
            if v < lim: return mix(col, dark, .72 * k) if v > lim - .16 and abs(((s + 300) % 7) - 3.5) < (v - lim + .16) * 18 else col         # teeth of the dark back in the yellow
            W = 13 if part != "tail" else 11; top = abs(x) < 5 and v > .86
            a = (s + 300 + (W / 2 if top else 0)) % W - W / 2; b = x if top else (v - (lim + .86) / 2) * (23 if part == "torso" else 15 if part == "neck" else 13)
            return mix(col, dark, .9 * k) if abs(a) > W / 2 - .7 else self.ray(col, a, b, k)
        if part == "tail": black = s < -26 - 12 * (1 - v) + 14 * n or v > .80 + .2 * n
        elif part == "neck": black = v > .34 + .3 * n
        else: black = v > interp([(-10, .95), (6, .92), (15, .52), (24, .34), (36, .40)], s) + .3 * n                          # black shoulders, white hind part
        return mix(col, dark if vnoise(x, y * .6, z, 2.2, 4) > .34 else self.ramp[1], .88 * k) if black else col

    def face(self, col, part, x, y, z, v):
        """the coat on the head; half pixels, eye at z 12.6, y 0; tip at 37"""
        m = self.male; k = 1 if m else .55; dark = self.ramp[0]
        if self.v == "forest":
            if part == "jaw": return mix(col, dark, .7 * k) if (z + 40) % 9 < 2.4 and y > -15 else col
            if z < 13 and x > 3 and abs(y + 1.0 - (z - 12.6) * .42) < 1.7: return mix(col, dark, .82 * k)                        # band from the eye to the neck
            return mix(col, dark, .7 * k) if x > 3 and y < -2 and abs(z - 14.4 - (y + 2) * -.12) < 1.5 else col                   # and one down to the lip
        if self.v == "desert":
            if part == "head" and v > .66 + .02 * max(0, z - 20) and z < 27: return mix(col, dark, .86 * k)                       # black cap
            return mix(col, self.ramp[4], .5)
        if part == "head" and z < 7 and v > .74: return mix(col, self.ramp[6], .9)                                               # white crown behind the knob
        return mix(col, dark if part == "head" else self.ramp[1], (.84 if vnoise(x, y, z, 2.6, 3) > .3 else .7) * k) if v > .16 or part == "head" else col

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
            col = T((4.6 if inner else 3.4) + n * .8)
            if c.role in ("foot", "toe", "arm"): return T(2.6, .5)
            L = 11 if c.role == "thigh" else 8; return col if inner else self.boa(col, ((z + (y * .3 if c.role == "thigh" else 0) + 300) % L - L / 2) / (L * .4), ((y + 100) % L - L / 2) / (L * .5), k * .8)
        if self.v == "desert":
            col = T((4.8 if inner else 4.0) + n * .8)
            if c.role == "thigh" and not inner and y > 27 + 5 * n: return self.ray(col, (z + 4) % 13 - 6.5, y - 34, k)
            return mix(col, dark, .7 * k) if c.role in ("shin", "foot") and nr[2] < -.4 or c.role == "toe" and face == "top" else col
        if c.role == "arm": return T(1.0 if self.male else 2.0, .5)
        if c.role == "thigh": return T((5.2 if y > 22 + 4 * n or inner else 1.0 if self.male else 2.0), .6)
        return T((.7 if self.male else 1.8) + (.6 if c.role == "toe" else 0), .6)
