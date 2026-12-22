"""py -3 crawlanim.py <module>   living four-legged reptiles with sprawled legs: idle, walk, run, attack, sleep.
Each leg is solved in 3D (shoulder swings, elbow stays out, sole stays flat), so a standing foot does not slide while the body bends sideways."""
import importlib, json, sys
from kit67 import *
M = importlib.import_module(sys.argv[1]); SP = M.SP; m, hip = M.fit(); AS_ = HERE / "assets"; U = 16 / M.SCALE; ROT = D.Model._rot
sn = lambda t, a=1., p=0.: a * math.sin(2 * math.pi * (t + p))
ez = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, x)))
LEGS = ["fl", "fr", "bl", "br"]; TAILS = [b for b in m.order if b.startswith("tail") and b[-1].isdigit() or b == "tail"]; NECK = [b for b in m.order if b.startswith("neck")]
TIP = getattr(M, "TIP", 4); PH = getattr(M, "PHASE", {"fl": 0, "br": .08, "fr": .5, "bl": .58})


def keys(K, t):
    for (a, *p), (b, *q) in zip(K, K[1:]):
        if t <= b: u = ez((t - a) / (b - a)); return [x + (y - x) * u for x, y in zip(p, q)]
    return list(K[-1][1:])


def low(rot, pos, bones): return min(-p[1] for b in bones for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values())
W0 = {l: BA.world(m, l + "_foot", {}, {}) for l in LEGS}; H0 = {l: BA.world(m, l + "_upper", {}, {})[1] for l in LEGS}; BR, BT = BA.world(m, "body", {}, {})
Q, BAD = {}, []


def lay(rot, pos, bone, cubes, floor=.12):
    """turns a joint until what hangs on it just touches the ground"""
    for _ in range(40):
        e = low(rot, pos, cubes) - floor
        if abs(e) < .03: break
        k = 1 if bone.startswith("tail") else -1; rot[bone][0] = max(-40, min(40, rot[bone][0] - k * max(-3, min(3, e * 1.6))))


def laytail(rot, pos, H, last):
    """pitches the tail joint by joint until the end of each piece lies at its own half height: a curved tail flat on the ground"""
    for i, b in enumerate(TAILS):
        def end():
            if i + 1 < len(TAILS): return -BA.world(m, TAILS[i + 1], rot, pos)[1][1]
            R, t = BA.world(m, b, rot, pos); return -(t + R @ np.array([0, 0, last]))[1]
        for _ in range(40):
            e = end() - H[i]
            if abs(e) < .02: break
            rot[b][0] += .5; g = (end() - H[i] - e) / .5; rot[b][0] -= .5 + max(-6, min(6, e / g))


def leg(rot, pos, l, dx, dy, dz, pitch, yaw):
    """foot goes to rest + (dx outwards, dy up, dz forward), sole turned by pitch (heel up) and yaw (toes out)"""
    k = 1 if l[1] == "l" else -1; u, lo, f = (f"{l}_{b}" for b in ("upper", "lower", "foot")); sx = 1 if W0[l][1][0] > 0 else -1
    if m.parts[u].parent is None:                                                      # shoulder follows the bending body
        R, t = BA.world(m, "body", rot, pos); d = R @ BR.T @ (H0[l] - BT) + t - H0[l]; r = pos.get("root", [0, 0, 0]); pos[u] = [d[0] - r[0], -d[1] - r[1], d[2] - r[2]]
    goal = W0[l][1] + (sx * dx, -dy, -dz); Rg = ROT(pitch, 0, 0) @ ROT(0, 0, 0) @ W0[l][0]; Ry = None
    pre = np.zeros(7); x = Q.get(l, pre).copy(); toe = np.array([0, 0, -1.])
    c, s = math.cos(math.radians(yaw * sx)), math.sin(math.radians(yaw * sx)); Rg = ROT(pitch, 0, 0) @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) @ W0[l][0]

    def put(x): return {**rot, u: list(x[:3]), lo: [0, 0, x[3]], f: list(x[4:])}
    def err(x):
        R, t = BA.world(m, f, put(x), pos); return np.concatenate([t - goal, (R - Rg).ravel() * 4, (x - pre) * np.array([.0005, .004, .0015, .0015, .0002, .0002, .0002])])
    for _ in range(40):
        e = err(x); J = np.column_stack([(err(x + d) - e) / .3 for d in np.eye(7) * .3]); st = np.linalg.solve(J.T @ J + 1e-5 * np.eye(7), J.T @ e); x = x - np.clip(st, -15, 15)
        if np.abs(st).max() < .02: break
    Q[l] = x; rot.update({b: v for b, v in put(x).items() if b in (u, lo, f)}); BAD.append(float(np.abs(err(x)[:3]).max()))


def solve(rot, pos, feet={}):
    for l in LEGS: leg(rot, pos, l, *feet.get(l, (0, 0, 0, 0, 0)))
    return rot, pos


def step(p, Dt, A, lift, TIP=TIP):
    H = 26
    if p < Dt: u = p / Dt; h = H * ez((u - .66) / .34); r = math.radians(h); return 0, TIP * math.sin(r), A * (1 - 2 * u) + TIP * (1 - math.cos(r)), h, 0
    u = (p - Dt) / (1 - Dt); r = math.radians(H); z0 = -A + TIP * (1 - math.cos(r)); h, = keys([(0, H), (.55, 4), (.85, -8), (1, 0)], u)
    y = TIP * math.sin(r) * (1 - ez(u * 1.8)) + lift * math.sin(math.pi * u) ** 1.2
    return .6 * math.sin(math.pi * u), max(y, TIP * math.sin(math.radians(max(0, h)))), z0 + (A - z0) * ez(u), h, 0


def bake(T, pose, n, loop=True):
    out = {}; Q.clear(); BAD.clear()
    if loop: pose(0)
    for i in range(n + 1):
        rot, pos = pose(i / n); k = f"{round(T * i / n, 4):g}"
        for ch, P_ in (("rotation", rot), ("position", pos)):
            for b, v in P_.items(): out.setdefault(b, {}).setdefault(ch, {})[k] = [round(float(e), 3) for e in v]
    print("clip", T, "reach error", round(max(BAD), 3), "lowest", round(min(low(*BA.pose_from_anim({"bones": out, "animation_length": T}, T * q / 7), [b for b in m.order if "lid" not in b]) for q in range(8)), 2))
    return {**({"loop": True} if loop else {}), "animation_length": T, "bones": out}


def gait(name):
    T, v, Dt, lift, bounce, yaw, wave = M.GAIT[name]; A = v * T * Dt * U / 2

    def pose(t):
        b = sn(t, yaw, .12); pos = {"root": [0, -M.DROP[name] + sn(2 * t, bounce, .1), 0]}; rot = {"body": [sn(2 * t, 1, .3) if name == "run" else 0, b, sn(t, 1.5, .3)]}
        for i, n in enumerate(NECK): rot[n] = [0, -b * .7 / len(NECK), 0]
        rot["head"] = [0, -b * .5, -sn(t, 1.2, .3)]; rot["jaw"] = [4 if name == "run" else 0, 0, 0]
        for i, n in enumerate(TAILS): rot[n] = [2 if i == 0 and name == "run" else 0, sn(t, wave * (.5 + .3 * i), .12 - .13 * (i + 1)) - (b if i == 0 else 0), 0]
        return solve(rot, pos, {l: step((t + PH[l]) % 1, Dt, A, lift, TIP[l[0]] if isinstance(TIP, dict) else TIP) for l in LEGS})
    print(name, "half step", round(A, 2), "units"); return bake(T, pose, 24)


def lids(an, name):
    T = an["animation_length"]; SH = getattr(M, "SHUTX", .95)
    for s in "lr":
        b = s + "_lid" if s + "_lid" in m.parts else "lid_" + s
        if b not in m.parts: continue
        k = 1 if next(q for q in G.geo_json(m)["minecraft:geometry"][0]["bones"] if q["name"] == b)["pivot"][0] > 0 else -1; K = {"0": [0, 0, 0]}
        if name == "sleep": K = {"0": [k * SH, 0, 0], f"{T:g}": [k * SH, 0, 0]}
        elif name == "idle":
            for t in (.13, .41, .44, .78): K.update({f"{T * t - .08:.3f}": [0, 0, 0], f"{T * t:.3f}": [k * SH, 0, 0], f"{T * t + .1:.3f}": [0, 0, 0]})
        an["bones"][b] = {"position": K}


def clip(n):
    """one clip per process; poses() only names its clips here and the asked one is baked"""
    if n in M.GAIT: return n, gait(n)
    import types
    job = M.poses(types.SimpleNamespace(**{**globals(), "bake": lambda *a: a}))[n]
    return n, bake(*job)


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(5) as p: A = dict(p.imap(clip, ("idle", "walk", "run", "attack", "sleep")))
    for n, a in A.items(): lids(a, n)
    (AS_ / f"geo/entity/{SP}.geo.json").write_text(json.dumps(G.geo_json(m), indent=1) + "\n", encoding="utf-8")
    (AS_ / f"animations/entity/{SP}.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SP}.{n}": a for n, a in A.items()}}, indent=1) + "\n", encoding="utf-8")
