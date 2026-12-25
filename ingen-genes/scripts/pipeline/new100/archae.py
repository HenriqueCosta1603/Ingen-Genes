"""InGen Genes, new dinosaur no. 26 - Archaeopteryx lithographica. Few sharp blocks; every flight feather is a thin plate of its own.
Outline measured on the silhouettes by S. Hartman (public domain) and M. Martyniuk (CC BY 3.0) at phylopic.org, used only to take measurements.
Identity: a crow-sized dinosaur with the wings of a bird: small wedge head with teeth and a big eye, short trunk, three clawed fingers free at the bend of the wing,
feather "trousers" on the legs, and a long bony tail with a pair of feathers on every joint, that widens to the end like a palm frond.
Against the Microraptor: no wings on the legs, the tail is feathered all along instead of a stick with a diamond at the end, dull black instead of gloss.
Fact: up to 50 cm long, wings about 70 cm across, up to 1 kg; Solnhofen limestone, Germany, 150 million years ago; about 12 primaries; one wing covert was matte black with a
darker tip (Carney 2012, 2020); long tertials close the gap to the body and scaled toe pads of a ground walker that could climb (Chicago specimen, O'Connor et al. 2025); awake by day (eye rings);
flew in short bursts, like a pheasant (Voeten et al. 2018, wing bones); lived on low dry islands with shrubs.
Guess: all other colours (after cuckoo, roadrunner, hoatzin and ptarmigan), sleeping on trees, catching insects from a perch, how often it moults."""
from kit67 import *
from skin import *
import raptor as R67, archae_head as AH
from fold import fold
SP, HIP, SCALE, LIGHT = "archaeopteryx", 18.0, .1235, True
SHUT = (0, 0, 0); SHUTX = .30; PITCH = 6
A1, A2, A3, Q1, Q2 = 74, -152, 118, 73, -46                                  # folded arm: shoulder, elbow, wrist; folded feathers: all of them point back
SHOW = ("walk", "fly", "glide", "land", "idle", "display"); LABEL = dict(fly="bate as asas", glide="plana", land="pousa", idle="arruma as penas", display="abre as asas")
INFO = dict(clade="THEROPOD", regions=["forest"], drops=[("minecraft:bone", 0, 1), ("minecraft:feather", 1, 3)], guide="forest",
    parts=dict(skin_feather=8, skull=2, jaw=2, tooth=2, claw=3, spine=2, ribcage=1, pelvis=1, hindlimb=3, forelimb=4, tail=4),
    java=["size(0.5, 0.26, 0.25, 0.85, 0.3)", "body(0.9, 5.5, 1)", "egg(EggSize.SMALL, 4500, 0x22201F, 0xC8B89A)",
          "life(Diet.CARNIVORE, Social.SOLITARY, Hunt.NONE, Activity.DIURNAL, 80, 45, Defense.FLEE)", "strike(3, 12)", "famousFor(SourceType.SKIN_FEATHER)", "perches()"],
    pt=("Archaeopteryx", "Jurássico Sup. · Carnívoro", "Meio dinossauro, meio ave. Voa curto até a árvore, vigia lá de cima e plana sobre insetos. Dorme no galho.\n\nDNA: Floresta. A pena fóssil é 3x mais provável de ser dele."),
    en=("Archaeopteryx", "Late Jurassic · Carnivore", "Half dinosaur, half bird. Flutters up a tree, keeps watch and glides down on insects. Sleeps on the branch.\n\nDNA: Forest. Fossil feathers are 3x more likely to be his."))
CYCLE = dict(walk=(.40, .82, .62, .20, .05, .032, 0, 3, 30), run=(.21, 1.08, .28, .34, .10, .055, 5, 1.5, 42), stalk=(.62, .82, .68, .20, .20, .008, 5, 1.5, 22),
             t=.62, tail=(1, .6, .4, .3), wave=4, strike="peck")
# z, y, up, down, half width
ST = dict(t3=(-28, 17.7, .9, .9, .8), t2=(-18, 18.0, 1.2, 1.3, 1.0), t15=(-10, 18.2, 1.8, 2.0, 1.5), t1=(-4, 18.2, 2.8, 3.4, 2.4), h1=(2, 18.0, 3.3, 4.3, 3.0), b1=(8, 18.2, 3.5, 4.7, 3.2), b2=(12.4, 19.0, 2.8, 3.3, 2.4))
NK = dict(n0=(10.6, 19.6, 2.6, 3.8, 2.4), n1=(14.4, 23.6, 2.0, 2.4, 1.9), n2=(16.0, 27.0, 1.6, 1.4, 1.45))
PIV = dict(body=(0, 18), tail_1=(-4, 18.4), tail_2=(-10, 18.3), tail_3=(-18, 18.1), tail_4=(-28, 17.8), neck_1=(11.4, 20.2), neck_2=(14.2, 23.6), head=(15.8, 27.4))


def plume(key, root, L, w, rot, role, **tag):
    """one feather: a plate half a pixel thick, root at root, pointing back; rot turns it round the root"""
    R = ry(math.radians(rot[1])) @ rx(math.radians(rot[0])); c = np.array(root, float) + R @ np.array([0, 0, -L / 2])
    return fine([box(key, w + (L * 2,), tuple(v * 2 for v in c), euler(ry(math.radians(rot[1])) @ rx(math.radians(rot[0]))), role, **tag)], 2)


def frond(bone, z0, z1, n0, N=12):
    """pairs of tail feathers, one pair on every second joint; the front ones lie over the ones behind"""
    out = []; pz, py = PIV[bone]
    for q in range(N):
        t = q / (N - 1); z = -7.5 - 24.0 * t
        if not z1 <= z < z0: continue
        yaw, L, w = 21 - 19 * t, 7 + 4 * t, 5 if t > .55 else 4 if t > .15 else 3
        for s, k in (("l", 1), ("r", -1)): out += plume(f"rect{q}_{s}", (k * (.55 + .30 * t), 18.35 - .02 * (-z) + .35 - q * .02 + (0 if k > 0 else -.09) - py, z - pz), L, (w, 1), (2.2 + .15 * q, -k * yaw, 0), "rect", n=q, k=k)
    return out


def build(hip=HIP):
    m = D.Model(SP, .28, shadow=.1); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.9, wb=.74), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "hip", "t1", "h1", "torso", o=(0, 1)), *seg("body", "chest", "h1", "b1", "torso", o=(1, 1)), *seg("body", "breast", "b1", "b2", "torso", o=(1, 0)),
        box("mantle", (4, 1, 8), (0, 3.3, 6.0), (-3, 0, 0), "plume"), box("vent", (3, 2, 5), (0, -2.0, -5.2), (-16, 0, 0), "down")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1)), box("ruff", (4, 3, 3), (0, .8, 1.2), (-46, 0, 0), "plume")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1.2, .4), ob=1.6))
    AH.add(m, "neck_2", (0, PIV["head"][1] - PIV["neck_2"][1], PIV["head"][0] - PIV["neck_2"][0]), PITCH)
    bone("tail_1", "body", seg("tail_1", "tail1", "t15", "t1", "tail", o=(0, 1)))
    bone("tail_2", "tail_1", [box("tail2", (2, 2, 9), (0, -.1, -4), (-1.5, 0, 0), "tail", .15), *frond("tail_2", -6, -18, 0)])
    bone("tail_3", "tail_2", [box("tail3", (2, 2, 11), (0, -.15, -5), (-1.5, 0, 0), "tail"), *frond("tail_3", -18, -26, 4)])
    bone("tail_4", "tail_3", [box("tail4", (1, 1, 6), (0, -.1, -2.4), (0, 0, 0), "tail"), *frond("tail_4", -26, -40, 8)])
    for s, k in (("l", 1), ("r", -1)): wing(m, s, k); leg(m, s, k, hip)
    return m


def wing(m, s, k):
    m.add(f"{s}_arm", "body", (k * 2.9, 1.0, 10.6), (A1, 0, 0), [box(f"{s}_upper", (2, 8, 3), (0, -3.2, 0), (0, 0, 0), "arm")])
    m.add(f"{s}_tertials", f"{s}_arm", (k * .5, 0, -.5), (-3 - A1, 0, 0), [c for i, (y, L) in enumerate(((.1, 9.0), (-1.0, 10.0), (-2.1, 10.5))) for c in plume(f"{s}_tert{i}", (k * (.55 - .13 * i), y, 0), L, (1, 5), (1.5 * i, 0, 0), "remex", n=i, k=k)])
    m.add(f"{s}_forearm", f"{s}_arm", (0, -6.8, 0), (A2, 0, 0), [box(f"{s}_lower", (2, 8, 2), (0, -3.8, 0), (0, 0, 0), "arm", -.05)])
    m.add(f"{s}_secondaries", f"{s}_forearm", (k * .9, 0, 0), (Q1, 0, 0), [box(f"{s}_cov", (1, 5, 6), (k * .62, -.5, -1.0), (-6, 0, 0), "covert")])
    for i, L in enumerate(SEC): feather(m, s, k, "secondaries", i, L, FOLD_S(i), (1, 4))
    m.add(f"{s}_hand", f"{s}_forearm", (0, -7.4, 0), (A3, 0, 0), [box(f"{s}_palm", (2, 4, 2), (0, -1.5, 0), (0, 0, 0), "arm", -.1),
        *[c for i, (x, z, r, L) in enumerate(((-.1, 1.1, -42, 2), (-.55, .5, -30, 3), (.35, .3, -20, 3))) for c in (                                  # three free fingers with hooked claws
            box(f"{s}_f{i}", (1, L, 1), (x * k, (-1.4 if i == 0 else -3.2) - L / 2, z + (.5 if i == 0 else 0)), (r, 0, 0), "digit", -.18), box(f"{s}_c{i}", (1, 2, 1), (x * k, (-1.4 if i == 0 else -3.2) - L / 2 - (L / 2 + .5) * math.cos(math.radians(r)), z + (.5 if i == 0 else 0) - (L / 2 + .5) * math.sin(math.radians(r))), (r + 18, 0, 0), "claw", -.24))]])
    m.add(f"{s}_primaries", f"{s}_hand", (k * .9, -.4, 0), (Q2, 0, 0), [])
    for i, L in enumerate(PRI): feather(m, s, k, "primaries", i, L, FOLD_P(i), (1, 4))


# the flight feathers have a bone each: folded they lie on each other in a narrow point, open they stand side by side; (y, z, turn) of the root in both poses
SEC, PRI = (12.5, 13.0, 13.4, 13.8, 14.2, 14.6), (15.4, 17.0, 18.4, 19.2, 18.8, 17.0, 14.2)
FOLD_S, OPEN_S = lambda i: (1.3 - .72 * i, 1.15 * i, -7 + 1.7 * i), lambda i: (1.6 - 1.45 * i, 0, -2.2 * i)
FOLD_P, OPEN_P = lambda i: (.5 - .36 * i, -1.6 - .25 * i, 3 + 1.2 * i), lambda i: (1.2 - .95 * i, 0, -8 * i)


def feather(m, s, k, group, i, L, f, w):
    x = (.40 - .115 * i) if group == "secondaries" else (.28 - .11 * i)
    m.add(f"{s}_{group[0]}f{i}", f"{s}_{group}", (k * x, f[0], f[1]), (f[2], 0, 0), plume(f"{s}_{group[:3]}{i}", (0, 0, 0), L, w, (0, k * (.5 + .45 * i + (.25 if group == "primaries" else 0)), 0), "remex", n=i + (6 if group == "primaries" else 0), k=k))


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 2.3, hip, 0), (-36, 0, 0), [
        box(f"{s}_th1", (3, 6, 6), (k * .35, -1.4, -.1), (4, 0, 0), "thigh"), box(f"{s}_th2", (3, 5, 4), (k * .2, -5.4, -.1), (1.5, 0, 0), "thigh", -.08), box(f"{s}_trous", (2, 6, 3), (k * .3, -4.6, -2.6), (14, 0, 0), "down")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -7.2, 0), (68, 0, 0), [box(f"{s}_calf", (2, 6, 3), (k * .1, -2.2, -.4), (3, 0, 0), "thigh"), box(f"{s}_cuff", (2, 6, 3), (k * .1, -2.6, -1.8), (9, 0, 0), "down", -.12), box(f"{s}_shank", (1, 5, 1), (0, -6.9, 0), (0, 0, 0), "shin", .12)])
    m.add(f"{s}_foot", f"{s}_shin", (0, -9.1, 0), (-46, 0, 0), [box(f"{s}_meta", (1, 6, 1), (0, -2.4, 0), (0, 0, 0), "foot", .08)])
    t = [box(f"{s}_pad", (2, 1, 2), (0, -.5, 0), (0, 0, 0), "foot", -.1)]
    for n, x, yaw, L in (("3", 0, 0, 4), ("4", k * .7, -24, 3), ("2", -k * .7, 24, 2)):
        ya = yaw * k; d = np.array([-math.sin(math.radians(ya)), 0, math.cos(math.radians(ya))]); o = np.array([x, 0, .4]); up = .5 if n == "2" else 0
        t += [box(f"{s}_toe{n}", (1, 1, L), o + d * (L / 2) + (0, -.5 + up * .4, 0), (-14 if up else 0, ya, 0), "foot", {"3": -.10, "4": -.14, "2": -.12}[n]), box(f"{s}_claw{n}", (1, 1 + (n == "2"), 1), o + d * (L + .3) + (0, -.55 + up, 0), (0, ya, 0), "claw", -.2)]
    t += [box(f"{s}_hallux", (1, 1, 2), (-k * .5, -.4, -1.5), (-12, -16 * k, 0), "foot", -.2)]
    m.add(f"{s}_toe", f"{s}_foot", (0, -4.8, 0), (14, 0, 0), t)


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


def maker(sp):
    """moves in jerks like a bird: preens, bobs the tail, flutters"""
    import gen_light63 as GL
    from gen_theropods61 import S, add, body, jaw, keyed
    wave = lambda t, a, b: max(0.0, math.sin(math.pi * (t - a) / (b - a))) if a < t < b else 0.0

    class Archae(GL.Light):
        def calm(self):
            super().calm(); s, n, arms, tail = self.stand, self.neck, self.arms, self.tail
            breathe = lambda t: add(body(.9 * S(t)), {"neck_1": [-.9 * S(t), 0, 0]})
            # idle: quick looks to both sides, runs the snout through the feathers of a wing, shakes itself, bobs the tail
            look = keyed([(0, n()), (.03, n(-4, 4, 12, 26)), (.10, n(-4, 4, 12, 26)), (.12, n(-6, 6, -14, -30, 8)), (.20, n(-6, 6, -14, -30, 8)), (.22, n(-8, 8, 0, 0, 16)), (.28, n(-8, 8, 0, 0, 16)), (.30, n()),
                          (.36, n(26, 26, 62, 56, 14)), (.58, n(30, 32, 66, 58, 14)), (.63, n()), (.78, n(-8, 6)), (.82, n(6, -4, 10, 18)), (.92, n(6, -4, 10, 18)), (1, n())])

            def idle(t):
                pr, sh, bob = wave(t, .34, .62), wave(t, .64, .76), wave(t, .80, .96); q = S(44 * t)
                return add(s(-.02 + .012 * S(2 * t) - .03 * sh), breathe(4 * t), look(t), n(0, 8 * pr * S(26 * t)), jaw(7 * pr * max(0, S(26 * t))), body(-3 * sh, 0, 6 * sh * q), n(0, 0, 0, 0, 12 * sh * q),
                           tail(4 * sh + 9 * bob * max(0, S(16 * t)), 3 + 6 * sh * q, 2 * t), {"l_arm": [0, 0, -14 * pr - 16 * sh], "r_arm": [0, 0, 16 * sh], "l_forearm": [10 * pr, 0, 0]})
            self.put("idle", 9.0, idle, 200)
            # call: chatters with the head up, tail pumping
            f = keyed([(0, s(0)), (.14, add(s(-.05), n(12, 0), body(6))), (.28, add(s(.01), n(-18, 4), body(-8), jaw(16), tail(12))), (.76, add(s(.01), n(-16, 6), body(-8), jaw(16), tail(12))), (1, s(0))])
            self.put("call", 1.2, lambda t: add(f(t), jaw(14 * max(0, S(6 * t)) * wave(t, .22, .82)), n(-5 * S(6 * t) * wave(t, .22, .82)), tail(8 * S(6 * t) * wave(t, .2, .85), 0)), 40, False)
    return Archae(sp)


def wings(length, flap, up=0, sweep=44, n=16):
    """arms from folded to straight out; the feathers open like a fan"""
    sn = lambda t, a, p=0: a * math.sin(2 * math.pi * (t + p)); b = {}
    for s, k in (("l", 1), ("r", -1)):
        b[f"{s}_arm"] = lambda t, k=k: (-A1 - 2, 0, k * (86 + up + sn(t, flap)))
        b[f"{s}_tertials"] = lambda t: (A1 - 3, 0, 0)
        b[f"{s}_forearm"] = lambda t, k=k: (-A2 - 14, 0, k * sn(t, flap * .3, -.08))
        b[f"{s}_secondaries"] = lambda t: (-Q1 + 8, 0, 0)
        b[f"{s}_hand"] = lambda t, k=k: (-A3 + 18, 0, k * sn(t, flap * .4, -.16))
        b[f"{s}_primaries"] = lambda t: (-Q2 - sweep, 0, 0)
    out = curve(length, b, n)
    for s in "lr":
        for g, N, F, O in (("s", len(SEC), FOLD_S, OPEN_S), ("p", len(PRI), FOLD_P, OPEN_P)):
            for i in range(N): f, o = F(i), O(i); out[f"{s}_{g}f{i}"] = {"rotation": {"0": [round(o[2] - f[2], 2), 0, 0]}, "position": {"0": [0, round(o[0] - f[0], 3), round(f[1] - o[1], 3)]}}
    return out


def curve(T, fs, n=16): return {b: {"rotation": {f"{round(T * i / n, 4):g}": [round(float(v), 3) for v in f(i / n)] for i in range(n + 1)}} for b, f in fs.items()}


def post(mk):
    m = mk.m
    for nm in ("rest", "sleep"):                                                    # belly on the branch, wings shrugged up along the flanks
        a = mk.A[nm]; B = a["bones"]
        for s in "lr":
            for b in ("arm", "forearm", "hand"):
                for v in B[f"{s}_{b}"]["rotation"].values(): v[:] = [0, 0, 0]
            B[s + "_arm"]["position"] = {"0": [0, 1.6, 0]}
        rot, pos = BA.pose_from_anim(a, 0.0); lo = min(float(-p[1]) for c in m.parts["body"].cubes for p in BA.corners(m, "body", c, rot, pos).values())
        for v in B["root"]["position"].values(): v[1] = round(v[1] - lo + .05, 2)
    fold(mk)
    sn = lambda t, a, p=0: a * math.sin(2 * math.pi * (t + p))

    def air(T, flap, up, sweep, tilt=2, legs=1.0, neck=0, tail=-2, bob=1.5, fwd=0):
        L = {"body": lambda t: (tilt + sn(t, bob), 0, 0), "neck_1": lambda t: (24 + neck, 0, 0), "neck_2": lambda t: (12, 0, 0), "head": lambda t: (-32 - neck - tilt, 0, 0), "tail_1": lambda t: (tail + sn(t, bob, -.2), 0, 0),
             "tail_2": lambda t: (tail * .6 + sn(t, bob, -.3), 0, 0), "tail_3": lambda t: (tail * .4 + sn(t, bob, -.4), 0, 0), "tail_4": lambda t: (sn(t, bob, -.5), 0, 0)}
        for s, k in (("l", 1), ("r", -1)):                                            # legs drawn up under the belly and trailing, or swung forward to land
            L[f"{s}_thigh"] = lambda t, k=k: (64 * legs - 34 * fwd, 0, k * 6); L[f"{s}_shin"] = lambda t: (-20 * legs - 30 * fwd, 0, 0); L[f"{s}_foot"] = lambda t: (34 * legs + 16 * fwd, 0, 0); L[f"{s}_toe"] = lambda t: (44 * legs - 10 * fwd, 0, 0)
        return {"loop": True, "animation_length": T, "bones": {**curve(T, L), **wings(T, flap, up, sweep)}}
    mk.A["fly"] = air(.32, 42, 6, 14, bob=3); mk.A["glide"] = air(2.4, 3, 9, 16)
    mk.A["land"] = air(.30, 30, 30, 6, tilt=-34, legs=.25, neck=-16, tail=16, bob=3, fwd=1)
    up = air(.35, 0, 40, 10, tilt=-24, legs=.3, neck=-10, tail=10); up["loop"] = "hold_on_last_frame"; stand = 0
    for b, c in up["bones"].items():                                                  # from the ground into the first stroke
        for w in ("rotation", "position"):
            if w not in c: continue
            if len(c[w]) == 1: v = c[w]["0"]; c[w] = {f"{.22 * i / 8:g}": [round(e * (i / 8) ** 2, 3) for e in v] for i in range(9)}; continue
            for t, v in c[w].items(): f = min(1, float(t) / .22); v[:] = [round(e * f * f, 3) for e in v]
    mk.A["takeoff"] = up
    a = mk.A["display"]; a["bones"].update(wings(a["animation_length"], 9, up=30, sweep=4))


class Coat(R67.Coat):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); HIPV = .8
    # forest: a matte black bird with a rusty nape and an ash grey breast (female: hoatzin); desert: roadrunner; tundra: ptarmigan in winter, black tail
    RAMP = {("forest", 1): [(27, 26, 27), (37, 35, 37), (48, 46, 47), (62, 59, 59), (92, 88, 86), (140, 135, 129), (166, 161, 153)],
            ("forest", 0): [(44, 32, 26), (62, 45, 35), (80, 59, 45), (98, 74, 56), (130, 102, 76), (176, 146, 110), (202, 176, 140)],
            ("desert", 1): [(48, 38, 32), (72, 56, 44), (98, 78, 58), (124, 101, 75), (160, 136, 104), (212, 194, 162), (232, 218, 192)],
            ("desert", 0): [(88, 72, 58), (110, 91, 72), (131, 110, 88), (150, 129, 104), (176, 156, 128), (208, 192, 164), (224, 210, 186)],
            ("arctic", 1): [(140, 144, 152), (182, 186, 192), (208, 211, 215), (222, 225, 227), (232, 234, 235), (240, 241, 241), (246, 247, 246)],
            ("arctic", 0): [(84, 80, 78), (108, 103, 99), (134, 128, 123), (158, 152, 146), (182, 177, 170), (208, 204, 198), (224, 221, 215)]}
    # crown, eye; wing feather, its edge and tip, bare skin of snout and leg
    X = {("forest", 1): ((124, 64, 40), (196, 138, 58), (39, 37, 39), (142, 136, 128), (66, 62, 62)), ("forest", 0): ((116, 74, 46), (170, 116, 60), (66, 47, 37), (158, 124, 88), (88, 76, 68)),
         ("desert", 1): ((54, 50, 62), (214, 164, 70), (66, 54, 48), (226, 212, 184), (110, 100, 96)), ("desert", 0): ((112, 92, 76), (180, 134, 70), (106, 88, 72), (206, 190, 162), (128, 114, 102)),
         ("arctic", 1): ((196, 199, 204), (150, 96, 56), (214, 217, 220), (246, 247, 246), (64, 62, 66)), ("arctic", 0): ((122, 114, 108), (142, 98, 64), (150, 144, 138), (216, 212, 206), (92, 87, 86))}
    HEADC = {k: v[:2] for k, v in X.items()}; EXTRA = {k: v[2:] for k, v in X.items()}
    RECT = {("arctic", 1): (34, 34, 38), ("arctic", 0): (74, 70, 70), ("desert", 1): (56, 50, 56)}                 # tail feathers of another colour than the wing

    def cap(self, col, v, z):
        """head: rusty or dark nape that runs down the neck"""
        if self.v == "forest" and self.male and v > .30 and z < 4 + 2 * v: return mix(col, self.ridge, .8)
        if self.v == "desert" and v > .55: return mix(col, self.ridge, .7 if self.male else .35)
        return col

    def throat(self, col, z): return mix(col, self.ramp[6], .4) if self.v != "forest" or not self.male else col

    def marks(self, s, v, x, y, z):
        n = vnoise(x, y, z, 3, 1); m = self.male; q = math.floor(s)
        if self.v == "forest": return 0 if m else (-1.5 if .32 < v and (q + 2 * math.floor(v * 7)) % 5 == 0 and n > .35 else 0)              # pale shaft streaks
        if self.v == "desert": return ((-2.2 if m else -1.1) if v > .30 and (q + 3 * math.floor(v * 8)) % 4 == 0 and n > .3 else .8 if n > .7 else 0)
        return (1.2 if v > .8 and n > .74 else 0) if m else (1.5 if v > .3 and (q + math.floor(v * 6)) % 3 == 0 and n > .4 else 0)

    def quill(self, c, face, i, j, rw, rh, nz, across, tail):
        """a flight feather: dark shaft, barbs in slanting rows, pale edge or tip"""
        K_ = (self.v, int(self.male)); W, B, _ = self.EXTRA[K_]; W = self.RECT.get(K_, W) if tail else W; d = 1 - nz; n = across; t = c.h if not tail else c.w; f = 1.0
        row = math.floor(d * c.d); tip = c.d - 1 - row
        mid = n == (1 if t == 3 else t // 2 - (1 if tail and getattr(c, "k", 1) < 0 else 0))
        if not tail and d < .30:                                                                                          # small coverts over the roots
            e = (row + n) % 3 == 2; return mix(mix(self.ramp[1], W, d * 2.4), B, (.40 if not (self.v == "forest" and self.male) else .16) if e else 0)
        if tail:
            wide = 4 if self.v == "desert" else 1; B = mix(W, B, .6) if self.v == "forest" else B
            if tip < wide and (self.v != "arctic"): return mul(B, .93 if mid else 1.0 - .06 * (row % 2))
            if self.v == "desert" and row % 5 == 0: W = mix(W, B, .22)
        else:
            if tip < 1 or tip < 2 and n == t - 1: return mix(W, B, .85 if self.v != "forest" or not self.male else .6)
            if self.v == "desert" and row % 7 in (3, 4) and n != t - 1: return mix(W, B, .62)                            # bars that run through the open wing
            if self.v == "forest" and not self.male and .30 < d < .72: W = mix(W, (134, 70, 42), .5)                       # rusty wing of the hoatzin
            if self.v == "arctic" and self.male and n == 0 and d > .4: W = mix(W, (120, 122, 128), .35)
        if mid: f = .74 if self.v != "arctic" or tail else .84
        elif (row + n) % 3 == 0: f = 1.34 if sum(W) < 130 else 1.12 if sum(W) < 240 else .93
        if d > .86 and self.v == "forest" and self.male: f *= .8                                                            # the darker tip of the fossil feather
        return mul(W, f)

    def texel(self, bone, c, face, i, j, rw, rh):
        if bone in ("head", "jaw", "l_lid", "r_lid"): return AH.texel(self, bone, c, face, i, j, rw, rh)
        r = c.role; W, B, skin = self.EXTRA[(self.v, int(self.male))]
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh)
        if r == "remex": return self.quill(c, face, i, j, rw, rh, nz, min(c.h - 1, math.floor((1 - ny) * c.h)), False)
        if r == "rect": return self.quill(c, face, i, j, rw, rh, nz, min(c.w - 1, math.floor((nx if x > 0 else 1 - nx) * c.w)), True)
        if r == "arm": return self.tone(1.7 + (.8 if i % 2 else 0), c, face, i, j, x, y, z, .5)
        if r == "tail" and bone != "tail_1" and (self.v, int(self.male)) in self.RECT: return mul(self.RECT[(self.v, int(self.male))], .9 if (i + j) % 3 == 0 else 1.08)
        if r == "digit": return mul(skin, 1.12 if j % 2 else .92)
        if r == "covert":
            d = 1 - nz; row = math.floor(d * c.d); a = math.floor((1 - ny) * c.h)
            col = mix(self.ramp[1], W, min(1, .3 + d)); e = (row + a % 2) % 3 == 2
            return mix(mul(col, .97), B, (.42 if not (self.v == "forest" and self.male) else .16) if e else 0)
        if r == "down": return self.tone(4.0 - (.9 if i % 2 == 0 else 0) + (.8 if j == rh - 1 else 0), c, face, i, j, x, y, z, .5)
        if r == "neck":
            s, v = self.spine(bone, y, z)
            if self.v == "forest" and self.male and v > .42 + .12 * (vnoise(x, y, z, 2, 4) - .5): return mul(mix(self.ramp[1], self.ridge, .8), .86 if (i + j) % 3 == 0 else 1.04)
            if self.v == "desert" and v > .74: return mul(mix(self.ramp[1], self.ridge, .7 if self.male else .3), .9 if (i + j) % 2 else 1.03)
        return super().texel(bone, c, face, i, j, rw, rh)
