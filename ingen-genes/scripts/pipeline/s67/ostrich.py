"""InGen Genes 2.0.67 - ostrich (living animal). Few sharp blocks. Two real birds: desert = Masai ostrich (pink skin), forest = Somali ostrich (blue-grey skin).
Identity: a big loose ball of feathers carried on two long bare legs, thin naked neck, tiny flat head.
Small details: huge eye with lashes, flat broad bill, white wing plumes and tail tuft, bare drumsticks, only two toes and one big nail.
Against the Gallimimus: no arms with claws, no long tail, feathers only on the body, two toes instead of three.
Male black and white, female grey-brown (fact)."""
from kit67 import *
from skin import *
SP, HIP, SCALE, SHADOW = "ostrich", 34.5, .6498, .6
SHUT = (0, 0, 0); SHUTX = .95
LABEL = {"desert": "masai (rosa)", "forest": "somali (azul)"}
ST = dict(b0=(-14, 38.4, 3.4, 4.6, 3.6), b1=(-7, 37.8, 5.6, 7.4, 6.0), b2=(5, 36.8, 6.4, 8.0, 7.0), b3=(13.5, 37.6, 4.2, 5.6, 4.6))
NK = dict(n0=(11, 38.6, 2.9, 3.6, 2.6), n1=(19, 43.4, 2.0, 2.2, 1.9), n2=(20.4, 50.8, 1.7, 1.8, 1.6), n3=(21.4, 57.6, 1.5, 1.6, 1.5))
PIV = dict(body=(0, 34.5), neck_1=(11.5, 38.6), neck_2=(19, 43.4), neck_3=(20.4, 50.8), head=(21.4, 57.8), tail_1=(-12, 40))
L1, L2, L3 = 9.0, 14.0, 13.6


def build(hip=HIP):
    m = D.Model(SP, 2.5, shadow=SHADOW); S = {**ST, **NK}

    def seg(bone, key, a, b, role, **k):
        pz, py = PIV[bone]; A, B = S[a], S[b]
        return loft(key, (A[0] - pz, A[1] - py), (B[0] - pz, B[1] - py), A[2:], B[2:], role, side=False, **{**dict(wt=.8, wb=.84), **k})

    def bone(n, parent, cubes):
        a, b = PIV[parent], PIV[n]; m.add(n, parent, (0, b[1] - a[1], b[0] - a[0]), (0, 0, 0), cubes)
    m.add("body", None, (0, hip, 0), (0, 0, 0), [
        *seg("body", "rump", "b0", "b1", "torso", o=(0, 1)), *seg("body", "mid", "b1", "b2", "torso", o=(1, 1)), *seg("body", "chest", "b2", "b3", "torso", o=(1, 0)),
        *pair("flank", (2, 9, 13), (6.2, 1.8, -.4), (4, 0, 0), "torso"), *pair("skirt", (1, 6, 12), (5.6, -4.2, -2.4), (3, 0, 0), "fringe"), box("skirtback", (9, 6, 1), (0, -2.6, -11.4), (-14, 0, 0), "fringe"),
        box("mantle", (8, 2, 12), (0, 8.4, -1.6), (3, 0, 0), "torso"), box("breast", (6, 6, 3), (0, 1.6, 13.4), (18, 0, 0), "torso")])
    bone("tail_1", "body", [box("tailroot", (6, 5, 4), (0, -1.0, -1.6), (-14, 0, 0), "torso"), box("plume_top", (7, 1, 8), (0, 1.0, -5.0), (-24, 0, 0), "plume"), box("plume_mid", (8, 1, 9), (0, -.9, -5.6), (-42, 0, 0), "plume"), *pair("plume_side", (1, 6, 7), (3.4, -2.6, -4.6), (-38, 0, 0), "plume"), box("plume_low", (6, 1, 8), (0, -2.9, -5.0), (-60, 0, 0), "plume")])
    bone("neck_1", "body", [*seg("neck_1", "neck1", "n0", "n1", "neck", o=(0, 1), wt=1, wb=1), box("collar", (7, 7, 4), (0, .2, .6), (-34, 0, 0), "torso"), box("ring", (5, 6, 2), (0, .9, 3.0), (-31, 0, 0), "ring")])
    bone("neck_2", "neck_1", seg("neck_2", "neck2", "n1", "n2", "neck", o=(1, 1), wt=1, wb=1))
    bone("neck_3", "neck_2", seg("neck_3", "neck3", "n2", "n3", "neck", o=(1, 1), wt=1, wb=1))
    bone("head", "neck_3", [
        box("skull", (4, 5, 5), (0, 1.0, .6), (0, 0, 0), "skull"), box("nape", (3, 4, 2), (0, .6, -2.0), (-20, 0, 0), "skull"), box("forehead", (3, 2, 3), (0, 1.9, 3.4), (26, 0, 0), "skull"),
        *pair("eye", (1, 3, 3), (2.2, 1.5, 1.2), (0, 0, 0), "eye"), *pair("lash", (1, 1, 3), (2.3, 3.1, 1.6), (-6, 0, 0), "lash", -.22), box("hair", (2, 1, 4), (0, 3.8, -.6), (-8, 0, 0), "hair"),
        box("bill", (3, 2, 5), (0, .2, 5.4), (5, 0, 0), "beak"), box("billtip", (3, 2, 2), (0, -.1, 8.3), (14, 0, 0), "beak", -.08)])
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (1.7 * k, 1.5, 1.2), (0, 0, 0), [box(f"{s}_lid", (1, 3, 3), (0, 0, 0), (0, 0, 0), "lid", -.04)])
    m.add("jaw", "head", (0, -.9, 1.8), (0, 0, 0), [box("jaw", (3, 1, 6), (0, -.35, 3.0), (0, 0, 0), "jawbeak"), box("tongue", (1, 1, 4), (0, .0, 3), (0, 0, 0), "tongue", -.1)])
    for s, k in (("l", 1), ("r", -1)):
        m.add(f"{s}_arm", "body", (k * 6.4, 6.2, 8.5), (0, 0, 0), [
            box(f"{s}_covert", (2, 7, 12), (k * 1.1, -2.6, -4.4), (10, 0, 0), "wing"), box(f"{s}_covert2", (1, 6, 11), (k * 1.6, -5.4, -7), (18, 0, 0), "wing"),
            box(f"{s}_prim1", (1, 5, 9), (k * 2.1, -6.2, -9.6), (16, 0, 0), "plume"), box(f"{s}_prim2", (1, 5, 8), (k * 1.3, -9.4, -9.6), (24, 0, 0), "plume"), box(f"{s}_prim3", (1, 4, 6), (k * 1.7, -7.8, -14), (28, 0, 0), "plume")])
        leg(m, s, k, hip)
    return m


def leg(m, s, k, hip):
    m.add(f"{s}_thigh", None, (k * 3.8, hip, 0), (-50, 0, 0), [box(f"{s}_th1", (4, 9, 8), (0, -4.6, -.6), (0, 0, 0), "bare")])
    m.add(f"{s}_shin", f"{s}_thigh", (0, -L1, 0), (72, 0, 0), [box(f"{s}_drum", (5, 8, 7), (k * .2, -2.8, -.9), (4, 0, 0), "bare"), box(f"{s}_drum2", (4, 5, 5), (0, -7.4, -.5), (3, 0, 0), "bare"), box(f"{s}_shank", (3, 7, 3), (0, -11, 0), (0, 0, 0), "bare")])
    m.add(f"{s}_foot", f"{s}_shin", (0, -L2, 0), (-30, 0, 0), [box(f"{s}_ankle", (3, 3, 4), (0, 0, -.2), (0, 0, 0), "scute", .1), box(f"{s}_tarsus", (2, 12, 3), (0, -7, 0), (0, 0, 0), "scute"), box(f"{s}_shield", (1, 11, 1), (0, -7, 1.35), (0, 0, 0), "shield", .05)])
    m.add(f"{s}_toe", f"{s}_foot", (0, -L3, 0), (8, 0, 0), [
        box(f"{s}_pad", (3, 2, 4), (0, -.7, 0), (0, 0, 0), "scute"), box(f"{s}_big", (2, 2, 6), (-k * .5, -.75, 4.4), (0, k * 3, 0), "scute", .05), box(f"{s}_nail", (2, 1, 3), (-k * .7, -.95, 8.2), (6, k * 3, 0), "claw", -.05),
        box(f"{s}_small", (1, 1, 5), (k * 1.7, -1.1, 3.2), (0, -k * 20, 0), "scute", .1)])


def fit():
    h = HIP
    for _ in range(8):
        m = build(h); y0 = m.bounds()[0][1]
        if abs(y0) < .005: break
        h -= y0
    m = settle(build(h)); m.finalize(); m.scale = SCALE
    return m, h


class Coat(Skin):
    HIP = HIP; TRUNK = sorted(ST.values()); NECK = list(NK.values()); LOW = {"forest": 0, "desert": 0}
    RAMP = {("desert", 1): [(20, 18, 19), (28, 25, 26), (38, 34, 34), (50, 45, 43), (64, 57, 54), (82, 73, 68), (98, 88, 81)], ("forest", 1): [(14, 16, 21), (21, 23, 30), (30, 33, 41), (41, 45, 55), (54, 59, 71), (70, 76, 88), (84, 90, 102)],
            ("desert", 0): [(74, 61, 49), (92, 76, 61), (109, 91, 73), (126, 106, 86), (146, 125, 103), (170, 149, 125), (190, 170, 146)], ("forest", 0): [(72, 67, 63), (89, 83, 78), (105, 99, 93), (121, 114, 108), (140, 133, 126), (163, 156, 148), (182, 175, 167)]}
    # skin, bare leg, shield and bill, plume, eye, down
    X = {("desert", 1): ((226, 150, 134), (218, 138, 122), (212, 84, 66), (240, 234, 220), (92, 56, 34), (240, 196, 180)), ("forest", 1): ((124, 144, 164), (114, 133, 153), (214, 98, 92), (243, 244, 245), (150, 128, 104), (156, 172, 188)),
         ("desert", 0): ((198, 166, 146), (190, 156, 138), (170, 130, 108), (196, 180, 156), (88, 58, 38), (214, 188, 168)), ("forest", 0): ((146, 154, 162), (136, 144, 154), (156, 134, 124), (194, 190, 184), (146, 126, 106), (170, 174, 178))}
    HEADC = {k: (v[0], v[4]) for k, v in X.items()}

    def feather(self, bone, c, face, i, j, rw, rh, x, y, z, v):
        """loose hanging feathers: columns two pixels wide, each a little longer or shorter; a lighter tip closes each row"""
        col = math.floor((z if abs(x) > 4 or face in ("east", "west") else x) / 2); n = rnd(col, 5, 3)
        row = math.floor((y + 5 * n) / 5); f = (y + 5 * n) / 5 - row
        t = interp([(0, 1.0), (.35, 2.4), (.75, 3.4), (1, 3.0)], v) + (rnd(col, row, 7) - .5) * (1.6 if self.male else 1.0)
        if f < .24: t += 1.4
        elif f > .8: t -= 1.0
        return self.ramp[max(0, min(6, round(t)))]

    def texel(self, bone, c, face, i, j, rw, rh):
        (nx, ny, nz), q, (x, y, z), nr = self.place(bone, c, face, i, j, rw, rh); side = 1 if x > 0 else -1; sf = face in ("east", "west"); a = i if side > 0 else rw - 1 - i
        skin, bare, red, plume, eye, down = self.X[(self.v, int(self.male))]; r, key = c.role, c.key
        if r in ("torso", "wing", "fringe"):
            v = max(0, min(1, (y - 27) / 18)) if bone != "neck_1" else .7
            if r == "fringe":
                e = rnd(i // 2, ord(key[0]), 11 + (key[-1] == "k"))
                if face == "bottom" or (face not in ("top",) and j >= rh - round(3 * e)): return None                        # ragged hem
                v = .25
            return mul(self.feather(bone, c, face, i, j, rw, rh, x, y, z, v), 1.1 if nr[1] > .7 else .82 if nr[1] < -.7 else .92 if r == "wing" and sf and j == rh - 1 else 1)
        if r == "plume":
            along = nz * c.d; line = (i if face in ("top", "bottom") and c.w > 1 else j if sf else i) // 1; n = rnd(line // 2, len(key), ord(key[0]))
            if along < 1.7 * n and c.d > 3: return None                                                                          # tips of different length
            if sf and c.h > 2 and j == rh - 1 and rnd(i // 2, 9) > .5: return None
            root = nz > .8; return mul(mix(plume, self.ramp[3], .45 if root else 0), .86 if line % 2 else 1.02)
        if r == "ring":
            if self.v == "desert" and self.male: return mul(plume, .92 if (i + j) % 3 == 0 else 1)                          # white ring: Masai male only
            return self.ramp[max(0, min(6, 3 + (i + j) % 2))] if j > rh - 3 else mul(mix(skin, down, .5), .95)
        if r == "neck":
            s, v = self.spine(bone, y, z); f = 1.08 if nr[2] > .5 else .88 if nr[2] < -.5 else 1
            if bone == "neck_1" and nz < .45: return self.ramp[4 if rnd(i // 2, j // 2, 3) > .5 else 3]
            return mul(mix(skin, down, .22) if rnd(math.floor(x), math.floor(y / 2), math.floor(z / 2), 4) > .72 else skin, f)
        if r == "eye":
            if not sf: return mul(skin, .7)
            return (12, 9, 9) if a in (0, 1) and j in (0, 1, 2) and not (a == 0 and j == 0) else (246, 240, 230) if (a, j) == (0, 0) else eye      # nearly all pupil
        if r == "lid": return mul(skin, .8)
        if r == "lash": return mul(self.ramp[0], 1.0)
        if r == "hair": return mul(mix(self.ramp[2], down, .3), .85 if i % 2 else 1)
        if r == "tongue": return TONGUE
        if r in ("beak", "jawbeak"):
            if face == ("bottom" if r == "beak" else "top"): return MOUTH
            b = mix(red, (196, 164, 128), .45 if self.male else .6)
            if key == "bill" and sf and j == 0 and a == 2: return mul(b, .35)                                                         # nostril
            if key == "billtip": b = mul(b, .78)
            return mul(b, .74 if r == "beak" and key == "bill" and j == rh - 1 and sf else 1.1 if face == "top" else .92 if r == "jawbeak" else 1)
        if r == "skull":
            if key == "skull" and sf and (a, j) == (4, 3): return mul(skin, .5)                                                        # ear
            return mul(mix(skin, down, .35), 1.06 if face == "top" else .96)
        if r == "claw": return mul((70, 58, 50), 1.2 if face == "top" else .95)
        if r == "shield": return mul(red, .84 if j % 2 else 1.04)                                                                  # shields down the front
        if r == "scute":
            if face == "top" and bone.endswith("toe"): return mul(red if self.male else mix(red, bare, .4), .84 if j % 2 else 1)
            return mul(mix(bare, (150, 122, 104), .4), .9 if j % 3 == 2 else 1)
        k = .84 if nr[0] * side < -.5 else .9 if nr[2] < -.6 else 1.05 if nr[2] > .6 else 1                                    # bare thigh and drumstick, one muscle line
        if sf and key.endswith("drum") and a == 3 and 1 <= j <= 5: k *= .88
        return mul(bare, k * (.93 if rnd(i // 2, j // 2, sum(map(ord, key))) > .8 else 1))


# clip: length, speed m/s, part of the step on the ground, foot lift, body bounce
GAIT = {"walk": (.92, 2.2, .6, 5, .5), "run": (.6, 8.4, .3, 8, 1.2)}
STYLE = {"walk": (1, 2.2, 0, 44), "run": (5, 3, 12, 78)}                      # lean, neck nod, wings held off, fold of the long foot
NECKRUN = [14, 2, -6]; FOOTZ = -2.0; TIP = 9


def poses(B):
    sn, keys, m = B.sn, B.keys, B.m; al = [b for b in m.order if "lid" not in b]

    def idle(t):                                                                                       # looks left, right, then pecks at the grass once
        pk, = keys([(0, 0), (.50, 0), (.60, 1), (.63, .93), (.66, 1), (.70, .93), (.73, 1), (.84, 0), (1, 0)], t); yaw, = keys([(0, 0), (.06, 34), (.18, 34), (.25, -38), (.38, -38), (.46, 0), (1, 0)], t)
        jaw, = keys([(0, 0), (.57, 0), (.60, 18), (.63, 0), (.66, 16), (.70, 0), (.73, 16), (.76, 0), (.86, 0), (.88, 7), (.90, 0), (.92, 7), (.94, 0), (1, 0)], t); br = sn(2 * t)
        pos = {"root": [0, -3.5 * pk, 0]}; rot = {"body": [.4 * br + 24 * pk, 0, 0], "neck_1": [br + 62 * pk, yaw * .2, 0], "neck_2": [-.6 * br + 34 * pk, yaw * .25, 0], "neck_3": [16 * pk, yaw * .25, 0], "head": [-76 * pk, yaw * .4, 0], "jaw": [jaw, 0, 0], "tail_1": [8 * pk, sn(3 * t, 4), 0]}
        for s, k in (("l", 1), ("r", -1)): rot[f"{s}_arm"] = [sn(2 * t, .8, .1), 0, k * (1 + sn(2 * t, 1, .2) + 5 * pk)]; B.leg(rot, pos, s, 0, 0, 0, 0)
        if pk > .5:                                                                                    # the bill meets the ground
            for _ in range(60):
                e = B.low(rot, pos, ["head", "jaw"]) - .1 - 9 * (1 - pk)
                if abs(e) < .05: break
                rot["neck_1"][0] += np.clip(e * 1.2, -3, 3); rot["head"][0] -= np.clip(e * 1.2, -3, 3)
        return rot, pos

    def attack(t):                                                                                     # forward kick with the right leg, wings open
        up, z, y, me = keys([(0, 0, 0, 0, 0), (.28, 1, 1, 11, 58), (.48, 1, 19, 12, -34), (.60, 1, 14, 6, -20), (.80, .3, 4, 0, -4), (1, 0, 0, 0, 0)], t); pos = {"root": [0, -1.5 * up, -1.5 * up]}
        rot = {"body": [-13 * up, 0, 0], "neck_1": [-8 * up, 0, 0], "neck_2": [6 * up, 0, 0], "neck_3": [6 * up, 0, 0], "head": [9 * up, 0, 0], "jaw": [24 * up, 0, 0], "tail_1": [-14 * up, 0, 0]}
        for s, k in (("l", 1), ("r", -1)): rot[f"{s}_arm"] = [-8 * up, 0, k * 46 * up]
        B.leg(rot, pos, "l", 0, 0, 0, 0); e = B.leg(rot, pos, "r", z, y, me, me * .8); return rot, pos

    def sleep(t):                                                                                      # sits on the folded legs, neck stretched on the ground
        br = sn(t, .5); rot = {"body": [-2 + br, 0, 0], "neck_1": [60, 0, 0], "neck_2": [44, 0, 0], "neck_3": [4, 0, 0], "tail_1": [14, 0, 0]}; pos = {"root": [0, -25, 0]}
        for s, k in (("l", 1), ("r", -1)): rot[f"{s}_arm"] = [4, 0, k * (2 + br)]
        for _ in range(80):
            e = min(B.low(rot, pos, [b]) for b in ("neck_3", "head", "jaw")) - .1; rot["head"] = [-sum(rot[b][0] for b in ("body", "neck_1", "neck_2", "neck_3")), 0, 0]
            if abs(e) < .04: break
            rot["neck_1"][0] += np.clip(e * .8, -3, 3)
        er = [B.leg(rot, pos, s, 7, -.2, -80, 0, (-30, 60)) for s in "lr"]
        if t == 0: print("sleep reach", er, "belly", round(B.low(rot, pos, ["body"]), 2), "all", round(B.low(rot, pos, al), 2))
        return rot, pos
    return {"idle": B.bake(8.0, idle, 64), "attack": B.bake(.7, attack, 14, False), "sleep": B.bake(4.0, sleep, 8)}
