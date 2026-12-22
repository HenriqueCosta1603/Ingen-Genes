"""py -3 birdanim.py <module>   two-legged living birds: the five clips the game plays for them (idle, walk, run, attack, sleep).
Legs solved so that the standing foot does not slide. The module gives GAIT = {clip: (length s, speed m/s, stance part, lift, bounce)}"""
import importlib, json, sys
from kit67 import *
M = importlib.import_module(sys.argv[1]); SP = M.SP; m, hip = M.fit(); AS_ = HERE / "assets"; U = 16 / M.SCALE
sn = lambda t, a=1., p=0.: a * math.sin(2 * math.pi * (t + p))
ez = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, x)))
NECK = [b for b in m.order if b.startswith("neck")]


def keys(K, t):
    """smooth curve through (time, value...)"""
    for (a, *p), (b, *q) in zip(K, K[1:]):
        if t <= b: u = ez((t - a) / (b - a)); return [x + (y - x) * u for x, y in zip(p, q)]
    return list(K[-1][1:])


def at(bone, rot, pos): t = BA.world(m, bone, rot, pos)[1]; return np.array([-t[2], -t[1]])          # forward, up
def turn(v, a): a = math.radians(a); return np.array([v[0] * math.cos(a) + v[1] * math.sin(a), v[1] * math.cos(a) - v[0] * math.sin(a)])
def low(rot, pos, bones): return min(-p[1] for b in bones for c in m.parts[b].cubes for p in BA.corners(m, b, c, rot, pos).values())


T0 = {s: at(f"{s}_toe", {}, {}) for s in "lr"}; A0 = {s: at(f"{s}_foot", {}, {}) - T0[s] for s in "lr"}
TIP = getattr(M, "TIP", 6.5)


def leg(rot, pos, s, dz, dy, meta, toe, guess=(0, 0)):
    """toe joint goes to rest + (dz, dy); meta / toe = turn of the long foot bone and of the toes against the ground"""
    toej = T0[s] + (dz, dy); goal = toej + turn(A0[s], meta); b1, b2 = f"{s}_thigh", f"{s}_shin"; x = np.array(guess, float)
    f = lambda x: at(f"{s}_foot", {**rot, b1: [x[0], 0, 0], b2: [x[1], 0, 0]}, pos) - goal
    for _ in range(60):
        e = f(x)
        if np.abs(e).max() < .01: break
        J = np.column_stack([(f(x + d) - e) / .5 for d in (np.array([.5, 0]), np.array([0, .5]))]); x = x - np.clip(np.linalg.solve(J.T @ J + 1e-4 * np.eye(2), J.T @ e), -12, 12)
    rot[b1], rot[b2], rot[f"{s}_foot"], rot[f"{s}_toe"] = [x[0], 0, 0], [x[1], 0, 0], [meta - x[0] - x[1], 0, 0], [toe - meta, 0, 0]
    return float(np.abs(f(x)).max())


def step(p, D, A, lift, fold):
    """phase of one foot -> dz, dy, meta, toe"""
    if p < D:
        u = p / D; heel = 34 * ez((u - .62) / .38); r = math.radians(heel)
        return A * (1 - 2 * u) + TIP * (1 - math.cos(r)), TIP * math.sin(r), -10 + 40 * u, heel
    u = (p - D) / (1 - D); r = math.radians(34)
    z0, y0 = -A + TIP * (1 - math.cos(r)), TIP * math.sin(r); z = z0 + (A - z0) * ez(u)
    me, toe = keys([(0, 30, 34), (.42, fold, 50), (.86, -14, -8), (1, -10, 0)], u); y = y0 * (1 - ez(u * 2.2)) + lift * math.sin(math.pi * u) ** 1.3
    return z, max(y, TIP * math.sin(math.radians(max(0, toe)))), me, toe                             # the claw never drags


def bake(T, pose, n, loop=True):
    out = {}
    for i in range(n + 1):
        rot, pos = pose(i / n); k = f"{round(T * i / n, 4):g}"
        for ch, P_ in (("rotation", rot), ("position", pos)):
            for b, v in P_.items(): out.setdefault(b, {}).setdefault(ch, {})[k] = [round(float(e), 3) for e in v]
    return {**({"loop": True} if loop else {}), "animation_length": T, "bones": out}


def gait(name):
    T, v, D, lift, bounce = M.GAIT[name]; A = v * T * D * U / 2; run = name == "run"; bad = [9]; drop = -.5
    lean, nod, open_, fold = M.STYLE[name]

    def pose(t):
        pos = {"root": [0, -drop + sn(2 * t, bounce, -.25 + D / 2 if not run else .25), 0]}; rot = {"body": [lean + sn(2 * t, 1.2, .1), sn(t, 1.6), sn(t, 1.4, .25)]}
        g = sn(2 * t, nod, .1); N = M.NECKRUN if run else [0] * len(NECK)
        for i, b in enumerate(NECK): rot[b] = [N[i] + (g if i == 0 else -g if i == len(NECK) - 1 else 0), sn(t, -1.6 / len(NECK)), 0]
        rot["head"] = [-lean - sum(N) - sn(2 * t, 1.2, .1), 0, sn(t, -1.4, .25)]; rot["jaw"] = [6 if run else 0, 0, 0]
        for b in ("tail_1",):
            if b in m.parts: rot[b] = [sn(2 * t, 5 if run else 2.5, .3), sn(t, 4), 0]
        for s, k in (("l", 1), ("r", -1)):
            if f"{s}_arm" in m.parts: rot[f"{s}_arm"] = [sn(2 * t, 3 if run else 1.5, .2), 0, k * (open_ + sn(2 * t, 3 if run else 1, .35))]
        if hasattr(M, "wings"): M.wings(rot, pos, t, name, sn)
        bad[0] = max([bad[0]] + [leg(rot, pos, s, *(lambda q: (q[0] + M.FOOTZ, *q[1:]))(step((t + o) % 1, D, A, lift, fold))) for s, o in (("l", 0), ("r", .5))])
        return rot, pos
    while bad[0] > .05 and drop < 14: drop += .5; bad[0] = 0; an = bake(T, pose, 24)
    print(name, "stride m", round(v * T, 2), "crouch", drop, "reach error", round(bad[0], 3)); return an


def lids(an, name):
    T = an["animation_length"]
    if hasattr(M, "LIDBONE"):                                                              # eyes that look forward: both lids slide out of the skull
        Z = [0, 0, -M.SHUTZ]; O = [0, 0, 0]; K = {"0": O}
        if name == "sleep": K = {"0": Z, f"{T:g}": Z}
        elif name == "idle":
            for t in (.13, .41, .44, .70): K.update({f"{T * t - .08:.3f}": O, f"{T * t:.3f}": Z, f"{T * t + .1:.3f}": O})
        an["bones"][M.LIDBONE] = {"position": K}; return
    SH = getattr(M, "SHUTX", .95)
    for s, k in (("l", -1), ("r", 1)):                                                     # sign follows the file: left side has +x there
        k = 1 if next(b for b in G.geo_json(m)["minecraft:geometry"][0]["bones"] if b["name"] == s + "_lid")["pivot"][0] > 0 else -1; K = {"0": [0, 0, 0]}
        if name == "sleep": K = {"0": [k * SH, 0, 0], f"{T:g}": [k * SH, 0, 0]}
        elif name == "idle":
            for t in (.13, .41, .44, .78): K.update({f"{T * t - .08:.3f}": [0, 0, 0], f"{T * t:.3f}": [k * SH, 0, 0], f"{T * t + .1:.3f}": [0, 0, 0]})
        an["bones"][s + "_lid"] = {"position": K}


if __name__ == "__main__":
    A = {n: gait(n) for n in ("walk", "run")}; A.update(M.poses(sys.modules[__name__])); A = {n: A[n] for n in ("idle", "walk", "run", "attack", "sleep")}
    for n, a in A.items(): lids(a, n)
    (AS_ / f"geo/entity/{SP}.geo.json").write_text(json.dumps(G.geo_json(m), indent=1) + "\n", encoding="utf-8")
    (AS_ / f"animations/entity/{SP}.animation.json").write_text(json.dumps({"format_version": "1.8.0", "animations": {f"animation.{SP}.{n}": a for n, a in A.items()}}, indent=1) + "\n", encoding="utf-8")
