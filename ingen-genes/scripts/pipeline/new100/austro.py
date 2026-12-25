"""InGen Genes, new dinosaur no. 46 - Austroraptor cabazai. Few sharp blocks; every feather of wing and tail is a thin plate.
Outline measured on the skeletal by S. Hartman (skeletaldrawing.com) after the holotype MML-195: about 6 m, hips 1.3 m high. 1 model pixel = 4.6 cm. Bones (Novas et al. 2009, Currie & Paulina Carabajal 2012):
thigh bone 56 cm, shin 56.5, middle foot 33, upper arm 26 (less than half the thigh bone, about as short for its size as in a Tyrannosaurus), lower arm 19, skull 80.
Identity: a long lean raptor with the face of a fisher: very long low snout full of small cone-shaped teeth, long neck, tiny wings, long slender legs with a light sickle foot, a long thin tail.
Against the Utahraptor: the same length but far lighter; snout twice as slim, arms half as long, longer feet, long neck.
Fact: largest known raptor of the southern continents, around 300 to 500 kg, end of the Cretaceous of Patagonia (Allen Formation: coast, lagoons and rivers); teeth much like those of the spinosaurs; legs of a runner after
small quick prey (Gianechini et al. 2020). Fishing was proposed from the teeth and skull (Brum et al. 2021), not proven.
Guess: all colours (after three birds that fish: grey heron, purple heron, osprey), the plumes behind the head, stirring the bottom with a foot to scare up fish (egrets do it), feeding the young with fish."""
from kit67 import *
from skin import *
import raptor as R67, austro_head as AH
from fold import fold
SP, HIP, SCALE, LIKE = "austroraptor", 28.0, .742, "velociraptor"
SHUT = (0, 0, 0); SHUTX = .62; PITCH = 17
SHOW = ("walk", "run", "stir", "catch", "attack", "display"); LABEL = dict(run="corre", stir="mexe o fundo com o pé", catch="pega o peixe", attack="morde e sacode", display="ameaça")
INFO = dict(clade="THEROPOD", regions=["swamp"], drops=[("minecraft:bone", 1, 3), ("minecraft:feather", 1, 5), ("minecraft:cod", 0, 2)],
    parts=dict(tooth=8, skull=5, jaw=5, hindlimb=5, claw=3, forelimb=2, spine=3, tail=2, pelvis=1, ribcage=1, egg=2, skin_feather=1),
    java=["size(6.1, 1.85, 1.0, 0.90, 0.9)", "body(370, 10.0, 9)", "egg(EggSize.MEDIUM, 9000, 0x5E6E7C, 0xE8E4D8)",
          "life(Diet.PISCIVORE, Social.PAIR, Hunt.PURSUIT, Activity.CATHEMERAL, 45, 40, Defense.FIGHT)", "strike(6, 18)", "famousFor(SourceType.TOOTH)", "stirs()"],
    pt=("Austroraptor", "Cretáceo Sup. · Carnívoro", "Raptor de 6 m, focinho fino e braços curtos. Entra na água rasa, mexe o fundo com o pé e pega o peixe que foge.\n\nDNA: Pântano. O dente fóssil é 3x mais provável de ser dele."),
    en=("Austroraptor", "Late Cretaceous · Carnivore", "A 6 m raptor with a slim snout and short arms. It wades in, stirs the bottom with a foot and grabs the fish that bolt.\n\nDNA: Swamp. Fossil teeth are 3x more likely to be its own."))
CYCLE = dict(walk=(1.15, .84, .64, .20, .05, .026, 1, 3, 32), run=(.56, 1.15, .34, .32, .08, .045, 6, 2, 46), stalk=(1.9, .74, .72, .30, .08, .006, 2, 1.5, 34),
             t=1.2, tail=(1, .7, .5, .4), wave=6, strike="snap")
# z, y, up, down, half width
ST = dict(t5=(-80, 24.6, .8, .8, .7), t4=(-58, 27.6, 1.1, 1.1, 1.0), t3=(-36, 28.6, 1.4, 1.5, 1.4), t2=(-17, 28.2, 2.0, 2.3, 2.1), t1=(-6, 27.4, 3.4, 4.8, 3.4),
          h1=(4, 26.4, 6.2, 8.0, 4.4), b1=(14, 26.8, 6.3, 6.6, 4.4), b2=(21, 28.0, 4.5, 5.6, 3.5))
NK = dict(n0=(19.5, 28.0, 4.6, 5.4, 3.4), n1=(28.5, 31.6, 3.2, 3.3, 2.5), n2=(36.2, 35.4, 2.6, 2.7, 2.1))
PIV = dict(body=(0, 28), tail_1=(-5, 27.8), tail_2=(-17, 28.2), tail_3=(-36, 28.6), tail_4=(-58, 27.6), neck_1=(20, 29.0), neck_2=(28.3, 31.8), head=(36.6, 35.8))


def hb(key, size, c, rot=(0, 0, 0), role="skin", inflate=0.0, **tag):
    """a box in model pixels, painted with 2 x 2 texels per pixel (half pixels allowed)"""
    return fine([box(key, tuple(2 * v for v in size), tuple(2 * v for v in c), rot, role, inflate * 2, **tag)], 2)[0]


def plume(key, root, L, w, rot, role, **tag):
    """one feather: a plate half a pixel thick, root at root, pointing back; w = (thickness, breadth) or (breadth, thickness) in half pixels"""
    R = ry(math.radians(rot[1])) @ rx(math.radians(rot[0])); c = np.array(root, float) + R @ np.array([0, 0, -L / 2])
    return fine([box(key, w + (L * 2,), tuple(v * 2 for v in c), euler(R), role, **tag)], 2)


def frond(bone, z0, z1, N=13):
    """pairs of tail feathers along the hinder half of the tail; the front ones lie over the ones behind: together a long narrow leaf"""
    out = []; pz, py = PIV[bone]
    for q in range(N):
        t = q / (N - 1); z = -36 - 43 * t
        if not z1 <= z < z0: continue
        yaw, L, w = 22 - 18 * t, 6.5 + 3.5 * math.sin(math.pi * min(1, t + .08)), 5 if t > .2 else 4; axis = interp([(s[0], s[1]) for s in sorted(ST.values())], z)
        for s, k in (("l", 1), ("r", -1)): out += plume(f"rect{q}_{s}", (k * (.5 + .3 * t), axis + .5 - q * .05 + (0 if k > 0 else -.09) - py, z - pz), L, (w, 1), (1.6 - 3.2 * (1 - t) - 3.5 * t, -k * yaw, 0), "rect", n=q, k=k)
    return out


def build(hip=HIP):
    m = D.Model(SP, 1.8, shadow=.7); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        d = lambda *v: tuple(2 * e for e in v); k = {n: d(*v) if isinstance(v, tuple) else v * 2 if n in ("ob", "ot") else v for n, v in k.items()}
        return fine(loft(key, d(A[0] - pz, A[1] - py), d(B[0] - pz, B[1] - py), d(*A[2:]), d(*B[2:]), role, side=False, **{**dict(wt=.92, wb=.74), **k}), 2)

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        hb("mantle", (5, 2, 10), (0, 4.4, 13.4), (4, 0, 0), "plume"), hb("mantle2", (5, 2, 11), (0, 4.1, 4.4), (-4, 0, 0), "plume"), hb("mantle3", (4.5, 2, 8), (0, 2.8, -3.4), (-12, 0, 0), "plume"), hb("core", (4.5, 5, 9), (0, .2, -2.0), (4, 0, 0), "torso"),
        *[c for i, (x, z, r, L) in enumerate(((0, 21.6, 52, 6.5), (1.1, 20.4, 48, 6), (-1.1, 20.2, 48, 6))) for c in plume(f"beard{i}", (x, -4.2 - .3 * (i > 0), z), L, (3, 1), (r - 100, 0, 0), "beard", n=i)]])      # loose plumes hanging from the breast, as in herons
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), hb("ruff", (4, 1.5, 8), (0, 3.4, 1.8), (-26, 0, 0), "nape")])
    bone("neck_2", "neck_1", [*seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.4, .3), ob=2), hb("nape2", (3.5, 1.5, 7), (0, 3.4, 1.6), (-32, 0, 0), "nape")])
    AH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t2", "t1", "tail", o=(0, 1.5)))
    bone("tail_2", "tail_1", seg("tail_2", "tail2", "t3", "t2", "tail", o=(0, 1)))
    bone("tail_3", "tail_2", [*seg("tail_3", "tail3", "t4", "t3", "tail", o=(0, .5)), *frond("tail_3", -35, -58)])
    bone("tail_4", "tail_3", [*seg("tail_4", "tail4", "t5", "t4", "tail", o=(0, .5)), *frond("tail_4", -58, -90)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def wing(m, s, k):
    """very short arm, folded; a small fan of feathers, three fingers free in front of it"""
    m.add(f"{s}_arm", "body", (k * 3.9, -2.6, 18.6), (44, 0, 0), [hb(f"{s}_upper", (2.5, 7, 3), (k * .2, -2.4, 0), (0, 0, 0), "arm"), hb(f"{s}_covert", (1, 6, 5), (k * 1.55, -2.0, -.7), (0, 0, 0), "covert")])
    m.add(f"{s}_forearm", f"{s}_arm", (k * .3, -5.4, 0), (-104, 0, 0), [hb(f"{s}_lower", (2, 5, 2), (0, -1.9, 0), (0, 0, 0), "arm", -.05), hb(f"{s}_cov2", (1, 4, 4), (k * 1.05, -1.4, -1.0), (24, 0, 0), "covert"),
        *[c for i, L in enumerate((5.6, 6.2, 6.6, 6.6)) for c in plume(f"{s}_sec{i}", (k * (.95 - .10 * i), -.2 - .95 * i, -.6), L, (1, 4), (50 - 2.5 * i, k * (1 + .4 * i), 0), "remex", n=i, k=k)]])
    m.add(f"{s}_hand", f"{s}_forearm", (0, -4.0, 0), (42, 0, 0), [hb(f"{s}_palm", (2, 3, 2), (0, -1.1, .2), (0, 0, 0), "scale", -.08),
        *[c for i, L in enumerate((6.0, 5.4)) for c in plume(f"{s}_pri{i}", (k * (.55 - .10 * i), -.2 - .8 * i, -.5), L, (1, 4), (2 - 5 * i, k * (2 + .4 * i), 0), "remex", n=i + 4, k=k)],
        *[c for i, (x, z, r, L) in enumerate(((-.75, .9, -26, 2), (-.1, .5, -8, 4), (.6, .2, 6, 2))) for c in fine([
            box(f"{s}_f{i}", (2, L * 2, 2), (x * k * 2, (-1.6 if i == 0 else -2.2) * 2 - L, z * 2 + (1 if i == 0 else 0)), (r, 0, 0), "digit", -.1),
            box(f"{s}_c{i}", (1, 4, 2), (x * k * 2, (-1.6 if i == 0 else -2.2) * 2 - L - (L + 1.3) * math.cos(math.radians(r)), z * 2 + (1 if i == 0 else 0) - (L + 1.3) * math.sin(math.radians(r)) - .3), (r + 20, 0, 0), "claw")], 2)]])


def leg(m, s, k, hip):
    """thigh bone 12 pixels, shin 12, middle foot 7: long, thin below the calf, the inner claw held up"""
    m.add(f"{s}_thigh", None, (k * 3.7, hip, 0), (-34, 0, 0), [
        hb(f"{s}_th1", (4, 9, 8.5), (k * .5, -3.2, -.4), (6, 0, 0), "thigh"), hb(f"{s}_th2", (4.5, 7, 7), (k * .35, -8.4, .1), (0, 0, 0), "thigh", -.06), hb(f"{s}_trous", (2.5, 9, 4), (k * .4, -6.8, -3.6), (13, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -12.0, 0), (66, 0, 0), [
        hb(f"{s}_calf", (3.5, 8, 5.5), (k * .1, -2.7, -.6), (3, 0, 0), "thigh"), hb(f"{s}_cuff", (3, 5, 3.5), (k * .1, -6.6, -.6), (5, 0, 0), "down", -.1), hb(f"{s}_shank", (2, 5, 2.5), (0, -10.0, 0), (0, 0, 0), "shin")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -12.2, 0), (-42, 0, 0), [hb(f"{s}_meta", (2, 8.5, 2.5), (0, -3.5, 0), (0, 0, 0), "foot"), hb(f"{s}_ankle", (2.5, 2, 3), (0, .1, -.1), (0, 0, 0), "foot")])
    H = lambda key, size, c, r, role, inf=0.0: fine([box(key, size, tuple(2 * v for v in c), r, role, inf)], 2)
    m.add(f"{s}_toe", f"{s}_foot", (0, -7.4, 0), (10, 0, 0), [
        *H(f"{s}_pad", (6, 3, 6), (k * .1, -.6, .1), (0, 0, 0), "foot"),
        *H(f"{s}_toe3", (3, 3, 11), (k * .3, -.65, 3.8), (0, 0, 0), "foot"), *H(f"{s}_toe4", (3, 2, 9), (k * 1.75, -.85, 3.0), (0, k * 17, 0), "foot"),
        *H(f"{s}_claw3", (1, 2, 5), (k * .3, -.85, 7.3), (8, 0, 0), "claw"), *H(f"{s}_claw4", (1, 2, 4), (k * 2.75, -.95, 5.9), (8, k * 17, 0), "claw"),
        *H(f"{s}_hallux", (1, 2, 5), (-k * .9, -.3, -1.9), (-16, k * 14, 0), "claw")])
    m.add(f"{s}_sickle", f"{s}_toe", (-k * 1.35, -.1, .7), (0, 0, 0), [                                             # carried off the ground
        *H(f"{s}_sbase", (2, 2, 6), (0, .6, 1.2), (-34, 0, 0), "foot"), *H(f"{s}_sick1", (1, 3, 5), (0, 2.1, 2.9), (-26, 0, 0), "claw", .1), *H(f"{s}_sick2", (1, 2, 4), (0, 2.5, 4.5), (14, 0, 0), "claw"), *H(f"{s}_sick3", (1, 1, 3), (0, 1.8, 5.9), (46, 0, 0), "claw")])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """a heron with teeth: slow high steps in the water, long still poses, then one stroke of the neck"""
    import gen_theropods61 as A
    from gen_theropods61 import S, add, body, jaw, keyed, neck
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0
    WATER = .90 / (SCALE / 16)                                                                          # surface of a full block of water, above the feet

    class Austro(A.Maker):
        def one(self, side, y=0.0, z=0.0, up=0.0, meta=-10, toe=0):
            """stands on the other leg, this foot anywhere (parts of the hip height)"""
            r, H = y * self.H, self.H; a, b = (self.L, self.R) if side == "l" else (self.R, self.L)
            return add(A.root(r), a.solve(a.z0 + z * H, a.y0 + up * H, meta, toe, r), b.solve(b.z0 - .04 * H, b.y0, -10, 0, r))

        def snout(self, pose):
            """tip of the snout: blocks in front of the hips, pixels above the feet"""
            rot = {b: v for b, v in pose.items() if b != "root"}; P = [p for c in self.m.parts["head"].cubes if c.key.startswith("tip") for p in self.m.cube_corners("head", c, rot).values()]
            return -min(p[2] for p in P) * SCALE / 16, pose["root"][1] - max(p[1] for p in P)

        def dip(self, stance, lean, slope, y, **k):
            """bends the neck until the snout is y pixels above the feet, the head sloping down by that angle"""
            f = lambda a: add(stance, body(lean), neck(a, slope - lean - a, **k)); return min((f(a) for a in np.arange(-60, 80, .5)), key=lambda p: abs(self.snout(p)[1] - y))

        def attack(self):
            s, arms, tail, claw = self.stand, self.arms, self.tail, self.sickle; T = .95
            k = [(0, s(0)), (.17, add(s(-.06, (-.06, .05)), neck(-26, 14), body(-6), jaw(30), arms(10, 16, 14), tail(-3))),                                   # neck drawn back like a heron's
                 (.31, add(s(-.12, (.24, -.15)), neck(30, -22), body(12), jaw(4), arms(26, 6, 20, 10), tail(-1), claw(16, 0))),                                      # shoots out: the small teeth hold
                 (.43, add(s(-.11, (.22, -.14)), neck(22, -14, 16, 18, 14), body(9, 4), jaw(3), arms(20, 6, 16), tail(-1, 9))),
                 (.55, add(s(-.10, (.18, -.12)), neck(20, -14, -16, -18, -14), body(7, -4), jaw(3), arms(18, 6, 16), tail(-1, -9))),
                 (.67, add(s(-.09, (.14, -.10)), neck(16, -12, 10, 12, 10), body(5, 2), jaw(3), arms(14, 6, 12), tail(-1, 6))), (.82, add(s(-.04, (.05, -.04)), neck(-8, 2), body(-3), jaw(8))), (1, s(0))]
            self.put("attack", T, keyed(k), 34, False); self.hit = .31 * T; self.fish()

        def fish(self):
            """stir: neck folded over the water, one foot shakes in the mud ahead, then the other.  catch: the neck shoots down, jerks up, turns the fish and swallows it"""
            s, arms, tail, one = self.stand, self.arms, self.tail, self.one; lean = 7; low = lambda t: s(-.10, (.05, -.05))
            pose = self.dip(low(0), lean, 40, WATER + 5); rest = {b: v for b, v in pose.items() if b.startswith(("neck", "head", "body"))}

            def stir(t):
                l, r = wave(t, .03, .47), wave(t, .53, .97); a, b = min(1, 1.6 * l), min(1, 1.6 * r); q = S(18 * t)
                foot = one("l", -.10, .05 + a * (.26 + .05 * q), a * (.055 + .035 * S(18 * t + .25)), -10 + 22 * a, 10 * a * q) if t < .5 else one("r", -.10, .05 + b * (.26 + .05 * q), b * (.055 + .035 * S(18 * t + .25)), -10 + 22 * b, 10 * b * q)
                return add(foot, rest, body(.8 * S(2 * t), 0, 2.5 * (r - l)), neck(-1.2 * S(2 * t), .6 * S(2 * t), 4 * (l - r), 9 * (l - r), 7 * (l - r)), jaw(2), arms(4, 8 + 3 * (a + b) * abs(q) * .5, 8), tail(-.4 * lean, 5, t))
            self.put("stir", 6.0, stir, 216)
            deep = self.dip(s(-.16, (.14, -.10)), 17, 46, WATER - 9); hold = add(deep, neck(0, -4, 4, 6, 0)); up = add(s(-.06, (.08, -.06)), body(-6))
            coil = add(s(-.12, (.06, -.05)), body(2), neck(-32, 58), jaw(6)); start = stir(0)
            k = keyed([(0, start), (.13, coil), (.20, add(deep, jaw(26), arms(-10, 20, 6))), (.235, add(deep, jaw(3), arms(-10, 22, 6))), (.31, add(hold, jaw(3), arms(-6, 16, 6))), (.44, add(up, neck(-18, 0, 8, 10), jaw(6), arms(6, 20, 8))),
                       (.50, add(up, neck(-22, -2, -10, -14, -8), jaw(5))), (.56, add(up, neck(-22, -2, 8, 12, 8), jaw(5))), (.63, add(up, neck(-28, -30), jaw(26))), (.68, add(up, neck(-26, -36), jaw(4))), (.76, add(up, neck(-28, -32), jaw(8))), (.82, add(up, neck(-24, -26), jaw(2))), (1, start)])
            self.put("catch", 1.6, lambda t: add(k(t), tail(-.4 * k(t)["body"][0], 5, t)), 80, False)
            print("snout (blocks ahead, px up; water", round(WATER, 1), ") stir", self.snout(start), "catch", self.snout(deep), "jaws shut on tick", round(.235 * 32, 1), "foot ahead", round((self.L.z0 + .31 * self.H) * SCALE / 16, 2))

        def calm(self):
            super().calm(); s, arms, tail, w, claw, one = self.stand, self.arms, self.tail, self.c["wave"], self.sickle, self.one
            breathe = lambda t: add(body(.8 * S(t)), {"neck_1": [-.8 * S(t), 0, 0]})
            look = keyed([(0, neck()), (.04, neck(-4, 2, 12, 26)), (.12, neck(-4, 2, 12, 26)), (.15, neck(-4, 2, -16, -34)), (.24, neck(-4, 2, -16, -34)), (.29, neck(-10, 12)), (.62, neck(-16, 20)), (.67, neck(-4, 0)),
                          (.73, neck(24, 14, 60, 56, 16)), (.88, neck(26, 16, 60, 56, 16)), (.95, neck()), (1, neck())])

            def idle(t):                                                                                # stands on one leg for a while with the neck drawn in, as herons do; then preens
                u = min(1.0, 2.2 * wave(t, .27, .68)); pr, q = wave(t, .72, .90), S(34 * t); y = -.02 + .008 * S(4 * t)
                return add(one("l", y, .10 * u, .30 * u, -10 + 62 * u, 50 * u) if .27 < t < .68 else s(y), body(0, 0, 3.0 * u), breathe(5 * t), look(t), neck(0, 0, 10 * u * S(4 * t), 12 * u * S(4 * t)), neck(0, 6 * pr * q), jaw(8 * pr * max(0, q)),
                           tail(0, w, 2 * t), arms(2 * S(2 * t) + 8 * pr, 18 * pr, 8 * pr, 0, 1, .3), claw(24 * wave(t, .13, .25) * max(0, S(20 * t)), 0))
            self.put("idle", 12.0, idle, 200)
            # threat: neck drawn back in an S, small wings open, the jaws clatter like a heron's
            self.put("display", 2.2, lambda t: add(s(-.08 + .015 * S(2 * t), (.10, -.08)), body(3, 4 * S(t)), neck(-22, 16 + 3 * S(2 * t), 0, 9 * S(t), 5 * S(t)), jaw(15 + 13 * S(7 * t)), arms(16, 62 + 6 * S(6 * t), 44, 14), tail(3, 7, t), claw(16 * max(0, S(3 * t)), 0)), 66)
    return Austro(sp)


def post(mk):
    R67.post(mk, 4.0, ("thigh", "hand")); fold(mk)


class Coat(R67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HIPV = .80
    TONE = [(0, 5.6), (.14, 5.0), (.28, 4.0), (.42, 3.1), (.60, 2.5), (.78, 1.9), (.92, 1.5), (1, 1.2)]
    # three birds that fish. forest: grey heron; desert: purple heron; tundra: osprey (the female with the stronger breast band, as in the bird)
    RAMP = {("forest", 1): [(44, 50, 62), (72, 83, 98), (100, 113, 128), (130, 142, 154), (166, 174, 180), (210, 212, 208), (236, 235, 228)],
            ("forest", 0): [(62, 62, 66), (88, 90, 95), (113, 116, 120), (138, 141, 143), (168, 169, 167), (200, 198, 190), (222, 219, 208)],
            ("desert", 1): [(46, 40, 50), (72, 65, 80), (98, 90, 106), (124, 112, 122), (150, 116, 104), (170, 112, 76), (204, 152, 110)],
            ("desert", 0): [(70, 60, 56), (96, 84, 77), (122, 107, 97), (146, 128, 113), (170, 146, 122), (194, 168, 138), (216, 196, 168)],
            ("arctic", 1): [(38, 29, 24), (60, 46, 37), (82, 64, 51), (112, 92, 75), (186, 176, 162), (230, 225, 216), (245, 243, 237)],
            ("arctic", 0): [(56, 46, 40), (78, 65, 55), (100, 84, 71), (128, 110, 94), (184, 173, 159), (218, 211, 200), (234, 230, 221)]}
    # plumes of the head, eye; flight feather, its edge, leg
    X = {("forest", 1): ((32, 34, 42), (238, 200, 70), (48, 54, 66), (150, 160, 170), (128, 116, 88)), ("forest", 0): ((78, 78, 82), (214, 182, 84), (76, 78, 84), (156, 157, 156), (120, 112, 94)),
         ("desert", 1): ((34, 30, 36), (240, 206, 84), (56, 48, 62), (158, 98, 66), (152, 118, 68)), ("desert", 0): ((96, 74, 62), (216, 184, 92), (92, 78, 72), (182, 152, 122), (148, 120, 78)),
         ("arctic", 1): ((236, 232, 224), (244, 196, 52), (54, 41, 33), (190, 176, 158), (150, 158, 160)), ("arctic", 0): ((206, 196, 182), (228, 186, 74), (76, 62, 52), (188, 175, 159), (140, 146, 146))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    # bare snout, lip, neck, front of the neck, stripe
    FACE = {("forest", 1): ((150, 128, 78), (190, 170, 118), (196, 200, 200), (238, 236, 228), (34, 36, 44)), ("forest", 0): ((126, 116, 92), (164, 154, 128), (176, 176, 172), (222, 218, 206), (84, 84, 86)),
            ("desert", 1): ((156, 126, 72), (196, 168, 112), (164, 88, 48), (224, 196, 152), (38, 32, 36)), ("desert", 0): ((134, 114, 82), (172, 152, 118), (176, 126, 88), (218, 198, 168), (98, 76, 64)),
            ("arctic", 1): ((74, 76, 84), (124, 126, 132), (240, 237, 230), (246, 244, 239), (52, 38, 31)), ("arctic", 0): ((92, 90, 92), (138, 136, 136), (222, 215, 204), (234, 230, 221), (86, 68, 57))}

    def crown(self, T, i, j, z):
        """top of the head: the heron white with black sides, the purple heron black, the osprey white with fine dark shafts"""
        W, F, P_ = self.FACE[(self.v, int(self.male))][2:]
        if self.v == "forest": return mul(F if self.male else W, .94 if (i + j) % 3 == 0 else 1.0)
        if self.v == "desert": return mul(P_, .9 if i % 3 == 0 else 1.12)
        return mix(F, P_, .55) if (i + 2 * (j // 2)) % 4 == 0 and rnd(i, j // 2, math.floor(z)) > .4 else mul(F, .98)

    def face(self, T, v, z, y, i, j):
        """sides of the head; the dark line starts behind the eye and runs on down the neck"""
        W, F, P_ = self.FACE[(self.v, int(self.male))][2:]; g = lambda c: mul(c, .95 if rnd(i // 2, j // 2, 5) < .35 else 1.02)
        if self.v == "forest": return g(P_) if 1.4 < y - .10 * min(0, z) < 5.4 and z < 7 else g(F)
        if self.v == "desert": return g(P_) if y > 4.4 or -2.6 < y < -.6 and z < 9 else g(W) if y > -5 else g(F)
        return g(P_) if .4 < y < 4.4 + .1 * z and z < 7 else g(F)

    def fleck(self, s, v, x, y, z):
        """one feather of the back is about 4 x 3 texels: its edge is paler"""
        r = math.floor(y / 1.5); a = ((s + (r % 2) * 1.0) % 2.0) / 2.0; b = y / 1.5 % 1
        return -.9 if b < .36 and .15 < a < .9 and rnd(math.floor(s / 2), r, 3) > .3 else 0

    def quill(self, face, nz, n, t, d, rect):
        W, B, _ = self.EXTRA[(self.v, int(self.male))]; row = math.floor((1 - nz) * d); tip = d - 1 - row; shaft = n == t // 2
        if self.v == "arctic" and (rect or not self.male): col = mix(W, B, .7) if row % 5 in (3, 4) else W
        elif self.v == "desert": col = mix(W, B, .7) if n == t - 1 or tip < 2 else W
        else: col = mix(W, self.ramp[3], .7 if rect else .35) if tip > 4 else W
        return mul(col, .84 if shaft else 1.06 if (row + n) % 3 == 0 else 1)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return AH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; key = (self.v, int(self.male)); W, B, skin = self.EXTRA[key]; NW, F, P_ = self.FACE[key][2:]; m = self.male
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); T = lambda t, a=.6: self.tone(t, c, face, i, j, x, y, z, a); n = vnoise(x, y, z, 3, 4)
        g = lambda col, a=.06: mul(col, 1 - a if rnd(i // 2, j // 2, sum(map(ord, c.key))) < .35 else 1 + a / 3)
        if r == "remex": return self.quill(face, nz, min(c.h - 1, math.floor((1 - ny) * c.h)), c.h, c.d, False)
        if r == "rect": return self.quill(face, nz, min(c.w - 1, math.floor((nx if x > 0 else 1 - nx) * c.w)), c.w, c.d, True)
        if r in ("shin", "foot", "scale", "digit"): return mul(skin, (1.10 if j % 2 else .92) * (.85 if face == "bottom" else 1))
        if r == "arm": return T(2.2, .5)
        if r == "covert": return mul(mix(self.ramp[1], W, min(1, 1 - nz + .1)), .86 if j % 3 == 2 else 1.03)
        if r == "beard": return mul(F if self.v != "arctic" else self.ramp[5], .88 if i % 2 else 1.02)
        if r == "down": return g(NW, .1) if self.v == "desert" else T(4.6 - (.8 if i % 2 == 0 else 0), .5)
        out = nr[0] * (1 if x > 0 else -1)
        if r in ("neck", "nape"):
            s, v = self.spine(bone, y, z)
            if face in ("front", "back"): return g(mul(F if v < .42 else NW, .86))
            v = 1 if r == "nape" else max(0, min(1, v)); low = max(0, min(1, (12 - (s - 19.5)) / 9 + .5 * (n - .5)))      # low = 1 where the neck joins the breast
            dash = v < .34 and out > -.5 and (s + (1.6 if x > 0 else 0)) % 3.2 < 1.6 and abs(abs(x) - .9) < .3                                      # rows of dark dashes down the front
            if self.v == "arctic":
                if v > .86 - .1 * n or r == "nape": base = mix(F, T(1.8, .4), max(low, .75 if (i + j // 2) % 4 == 0 else .1))
                elif .46 + .06 * (n - .5) < v < .70: base = P_
                else: base = F
                return g(mix(base, T(1.8, .4), .9) if low > .85 and v > .45 else base)
            if dash: return g(P_)
            if self.v == "desert" and .40 < v < .50: return g(P_)
            if v < .34: return g(F)
            return g(mix(NW, T(2.4, .4), low if v > .5 else 0), .07)
        if r in ("torso", "tail", "plume", "thigh"):
            if r == "thigh": s, v = z, max(.34, min(self.HIPV, (y - 6) / 26 + .1))
            elif r == "plume": s, v = z, .92
            else: s, v = self.spine(bone, y, z); v = max(0, min(1, v))
            t = interp(self.TONE, v) + (1 if r == "thigh" and out < -.5 else 0) - (.9 if r == "thigh" and face == "front" else 0)
            if out > -.5 or abs(nr[1]) > .5: t -= -self.fleck(s, v, x, y if abs(nr[1]) < .7 else x + 40, z) * (-1.0 if v > .4 else 0)
            col = T(t, .5)
            if r == "torso":
                if self.v == "forest" and (.40 < v < .72 - .03 * abs(s - 17) and s > 12.5 + 3 * n or .20 < v < .29 and s < 13): return g(P_)       # black shoulder and black line above the belly
                if self.v == "arctic" and s > 13.5 + 2 * n and v < .62: return g(mix(P_, F, .15), .1) if (.16 if m else .05) < v < (.40 if m else .58) and rnd(math.floor(s), math.floor(y), 9) > (.62 if m else .38) else g(F)     # necklace of brown spots, stronger in the female
                if self.v == "arctic" and v < .36: return g(F)
                if self.v == "desert" and v < .34 + .06 * (n - .5): return g(mix(NW, P_, .35 if v < .16 else 0))
            if r == "thigh" and self.v == "desert": return g(mix(col, NW, .85 if out > -.5 and y < 22 + 3 * n else .1))
            if r == "thigh" and self.v == "arctic" and y < 19 + 3 * n: return g(F)
            return col
        return super().texel(bone, c, face, i, j, rw, rh)
