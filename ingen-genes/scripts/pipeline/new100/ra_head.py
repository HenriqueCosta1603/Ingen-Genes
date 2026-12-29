"""InGen Genes, head of the frogs, sculpted on its own at twice the size (half pixels). Wide mouth from ear to ear, two eyes that stand out over the skull, a throat that swells into a ball when the male calls, a tongue fixed at the front of the mouth.
HEAD of the species: up / lo = (z, top, bottom, half width), jaw = (x, y, z) of the hinge in px, eye = (x, y, z, size, height, yaw), sac = (y, z, size), nose = (x, y, z)."""
from kit67 import *
from skin import *
from niger_head import tube
K = 2; PIECES, LONG = 5, 3.6


def eye_at(Q, deep=0):
    """middle of the left eye: on the outer side of its bulge, also when that looks forward"""
    ex, ey, ez, es, eh, yaw = Q["eye"]
    if "bulge" not in Q: return ex - 1, ey, ez
    w = Q["bulge"]; a = math.radians(yaw); d = w / 2 + .3 - 1 - deep; return ex - w / 2 - .4 + math.cos(a) * d, ey, ez + (math.sin(a) * d)


def add(m, parent, at, Q):
    ex, ey, ez, es, eh, yaw = Q["eye"]; w = Q.get("bulge", 5)
    m.add("head", parent, at, (Q.get("pitch", 0), 0, 0), fine([*tube("hs", Q["up"], "hskin", diag=1, wt=.62, wb=.9), *pair("bulge", (w, eh + 1, es + 1), (ex - w / 2 - .4, ey - .2, ez), (0, yaw, 0), "bulge", .1), *pair("brow", (w - 1, 1, es - 1), (ex - w / 2 - .6, ey + eh / 2 + .7, ez), (0, yaw, 0), "bulge"),
        *pair("eye", (2, eh, es), (*eye_at(Q),), (0, yaw, 0), "heye")], K))
    for s, k in (("l", 1), ("r", -1)): m.add(f"{s}_lid", "head", (((ex - 1.3) if "bulge" not in Q else eye_at(Q, 1.1)[0]) / K * k, ey / K, eye_at(Q, 1.1)[2] / K), (0, 0, 0), fine([box(f"{s}_lid", (2, eh, es), (0, 0, 0), (0, yaw * k, 0), "hlid")], K))
    J = Q["jaw"]; j = (J[2] * K, J[1] * K)
    m.add("jaw", "head", J, (0, 0, 0), fine(tube("hj", Q["lo"], "hjaw", j, wt=.9, wb=.7, hs=.8, diag=2), K))
    y, z, s = Q["sac"]; m.add("sac", "jaw", (0, y / K - J[1], z / K - J[2]), (0, 0, 0), fine([box("sac1", (s, s - 3, s), (0, -s * .32, 0), (0, 0, 0), "sac"), box("sac2", (s + 2, s - 6, s - 3), (0, -s * .32, 0), (0, 0, 0), "sac"), box("sac3", (s - 3, s - 6, s + 2), (0, -s * .32, 0), (0, 0, 0), "sac"), box("sac4", (s - 4, s - 1, s - 4), (0, -s * .32, 0), (0, 0, 0), "sac")], K))
    p = "head"; tz = Q["up"][-1][0] / K
    for i in range(1, PIECES + 1):
        m.add(f"tongue_{i}", p, (0, Q["up"][-1][2] / K + .1, tz - 4.0) if i == 1 else (0, 0, 0), (0, 0, 0), fine([box(f"ton{i}", (3 if i == PIECES else 2, 1, 7), (0, 0, 0), (0, 0, 0), "tongue", -.06 * i)], K)); p = f"tongue_{i}"


def shot(k, rz):
    """the tongue out by k (0 to 1)"""
    return {f"tongue_{i}@pos": [0, 0, rz * LONG * k] for i in range(1, PIECES + 1)}


def texel(co, bone, c, face, i, j, rw, rh):
    r = c.role; (nx, ny, nz), q, w, nr = co.place(bone, c, face, i, j, rw, rh); Q = co.HEAD
    p = Q["jaw"] if bone == "jaw" else (0, 0, 0); x, y, z = abs(q[0]) * K, (-q[1] + p[1]) * K, (-q[2] + p[2]) * K; X = q[0] * K
    if r == "tongue": return (226, 128, 132) if (i + j) % 3 else (206, 104, 112)
    if r == "sac": return co.coat("sac", X, q[1], q[2] * K, c, face, i, j, nr)
    if r == "heye":
        if face not in ("east", "west"): return co.coat("bulge", X, y, z, c, face, i, j, nr)
        a, b = min(i, rw - 1 - i), min(j, rh - 1 - j)
        if a == 0 and b == 0: return co.coat("socket", X, y, z, c, face, i, j, nr)
        return co.iris(i, j, rw, rh, face == "west")
    if r == "hlid": return co.coat("lid", X, y, z, c, face, i, j, nr)
    if r == "bulge": return co.coat("bulge", X, y, z, c, face, i, j, nr)
    if bone == "jaw" and face == "top" and nr[1] > .8 or bone == "head" and face == "bottom" and z > 2 and nr[1] < -.8: return (222, 150, 146)
    if bone == "jaw": return co.coat("lip" if y > Q["up"][-1][2] - 1.2 else "throat", X, y, z, c, face, i, j, nr)
    N = Q["nose"]
    if math.hypot(x - N[0], y - N[1], z - N[2]) < 1.1 and nr[1] > -.5: return co.coat("nostril", X, y, z, c, face, i, j, nr)
    if "ear" in Q and math.hypot(y - Q["ear"][0], z - Q["ear"][1]) < Q["ear"][2] and face in ("east", "west"): return co.coat("ear", X, y, z, c, face, i, j, nr)
    return co.coat("head", X, y, z, c, face, i, j, nr)
