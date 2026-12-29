"""Rotatable-cube kit (InGen Genes 2.0.67 test): model_dsl cubes that carry their own rotation, plus loft(): one body
segment between two cross-sections out of 4 to 8 turned boxes, so outlines taper without steps. Works in a sandbox: nothing here writes
into the mod."""
import math, os, sys
from pathlib import Path
import numpy as np
CODE = Path(__file__).resolve().parent
HERE = Path(os.environ.get("INGEN_WORK", CODE))                       # where assets/, out/ and antes/ are
PIPE = CODE.parent / "ingen-genes/scripts/pipeline" if (CODE.parent / "ingen-genes").exists() else CODE.parent      # works in the workshop folder and in scripts/pipeline/s67
sys.path[:0] = [str(CODE), str(PIPE / "s26"), str(PIPE)]
import model_dsl as D
import geckolib_export as G
import blender_audit as BA
import paint as P

F = np.diag([1., -1., -1.])                      # intuitive (y up, z forward) <-> model space (y down, z back)


def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def euler(R):
    """intuitive-space matrix -> Minecraft degrees"""
    M = F @ R @ F
    y = -math.asin(max(-1, min(1, M[2, 0])))
    return tuple(math.degrees(v) for v in (math.atan2(M[2, 1], M[2, 2]), y, math.atan2(M[1, 0], M[0, 0])))


def box(key, size, cen, rot=(0, 0, 0), role="skin", inflate=0.0, **tag):
    w, h, d = (max(1, int(round(v))) for v in size)
    c = D.Cube(key, cen[0] - w / 2, cen[1] - h / 2, cen[2] - d / 2, w, h, d, role, False, inflate)
    c.rot = tuple(float(v) for v in rot)
    for k, v in tag.items():
        setattr(c, k, v)
    return c


def pair(key, size, cen, rot=(0, 0, 0), role="skin", inflate=0.0, **tag):
    return [box(key + s, size, (cen[0] * k, cen[1], cen[2]), (rot[0], rot[1] * k, rot[2] * k), role, inflate, **tag) for s, k in (("_l", 1), ("_r", -1))]


def fine(cubes, k=2, at=(0, 0, 0)):
    """cubes sculpted k times too large (a head modelled on its own) -> real size, with k x k texels on every model pixel; at = where its origin goes"""
    for c in cubes:
        x, y, z = ((o + s / 2) / k + a for o, s, a in zip((c.x, c.y, c.z), (c.w, c.h, c.d), at))
        c.x, c.y, c.z, c.u, c.inflate = x - c.w / 2, y - c.h / 2, z - c.d / 2, 1 / k, c.inflate / k      # w, h, d stay texels; the centre is the real one
    return cubes


def loft(key, p0, p1, s0, s1, role, o=(0, 0), limb=False, xc=0.0, inner=0, wt=.62, wb=.58, hs=.62, up=0.0, diag=0, ot=None, ob=None, side=True, over=.2, tuck=False, **tag):
    """p = (z, y) on the axis (part space), s = (up, down, half width); limb: axis runs down the leg, 'up' is its front."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    L = np.linalg.norm(p1 - p0)
    a = (p1 - p0) / L
    A = np.array([0, a[1], a[0]])                    # x, y, z
    U = np.array([0, a[0], -a[1]])                   # perpendicular; for a limb this points to the front
    if limb and U[2] < 0:
        U = -U
    X = np.array([1., 0, 0])
    xa, xb = xc if isinstance(xc, tuple) else (xc, xc)
    O = np.array([xa, p0[1], p0[0]])
    dx = (xb - xa) / L                               # sideways lean of the axis
    n = L + o[0] + o[1]
    mid = (L + o[1] - o[0]) / 2
    at = lambda i, t: s0[i] + (s1[i] - s0[i]) * t / L

    def put(name, along, thick_u, thick_x, cen, slope_u, yaw_x, roll=0.0, sgn=1):
        """box turned in the axis frame: slope_u = rise of the axis towards U, yaw_x towards +x, roll about the axis"""
        cu, su, cy, sy = math.cos(slope_u), math.sin(slope_u), math.cos(yaw_x), math.sin(yaw_x)
        a2 = cu * A + su * U
        u2 = cu * U - su * A
        a3 = cy * a2 + sy * X
        x3 = cy * X - sy * a2
        x4 = math.cos(roll) * x3 + math.sin(roll) * u2
        u4 = math.cos(roll) * u2 - math.sin(roll) * x3
        if limb:
            R = np.column_stack([x4, -a3, u4]); size = (thick_x, along, thick_u)
        else:
            R = np.column_stack([x4, u4, a3]); size = (thick_x, thick_u, along)
        if np.linalg.det(R) < 0:
            R = np.column_stack([-R[:, 0], R[:, 1], R[:, 2]])
        size = [max(1, int(round(v))) for v in size]
        return key + name, size, cen, euler(R), a3, x4, u4

    out = []
    hwm = at(2, mid)
    N = math.ceil(n - .15)
    mid += (N - n) / 2 * (1 if sum(s1) > sum(s0) else -1)        # the rounding rest goes under the thicker neighbour
    for name, i, sg, k in (("_t", 0, 1, wt), ("_b", 1, -1, wb)):
        sl = sg * math.atan((s1[i] - s0[i]) / L)
        H = max(1, round(max(1, at(i, mid) + min(2.5, max(1.3, over * at(i, mid))))))
        W = max(1, round(2 * k * hwm))
        nrm = sg * (math.cos(sl) * U - math.sin(sl) * A)
        st = (ot if i == 0 else ob); st = o[0] if st is None else st              # own rear overlap (top trimmed so that a bent joint makes no hump)
        n2 = L + o[1] + st; N2 = math.ceil(n2 - .15); m2 = (L + o[1] - st) / 2 + (N2 - n2) / 2 * (1 if sum(s1) > sum(s0) else -1)
        cen = O + A * m2 + X * dx * m2 + sg * U * at(i, m2) - nrm * H / 2
        r = put(name, N2, H, W, cen, sl, math.atan(dx))
        out.append(box(r[0], r[1], r[2], r[3], role, **tag))
    if side:
        c0, c1 = (s0[0] - s0[1]) / 2, (s1[0] - s1[1]) / 2
        sc = math.atan((c1 - c0) / L)
        HS = max(1, round(hs * (at(0, mid) + at(1, mid))))
        T = max(1, round(hwm * .9))
        for nm, sx in (("_l", 1), ("_r", -1)):
            cu = (at(0, mid) - at(1, mid)) / 2 + up
            yw = math.atan((s1[2] - s0[2]) / L + sx * dx)
            nrm = math.cos(yw) * sx * X - math.sin(yw) * A
            cen = O + A * mid + X * dx * mid + U * cu + sx * X * hwm - nrm * T / 2
            r = put(nm, N, HS, T, cen, sc, sx * yw)
            out.append(box(r[0], r[1], r[2], r[3], role, **tag))
    # bevel boxes: one plane through the edge of the top (bottom) box and the edge of the side box -> octagon section
    for lvl, i, sg, k in ((1, 0, 1, wt), (2, 1, -1, wb)):
        if not diag & lvl:
            continue
        xt = max(1, round(2 * k * hwm)) / 2
        hside = max(1, round(hs * (at(0, mid) + at(1, mid)))) / 2
        cl = lambda t: (at(0, t) - at(1, t)) / 2 + up
        for nm, sx in (("l", 1), ("r", -1)):
            if sx == inner:                                        # never seen: between the leg and the body
                continue
            pt = lambda t, x, u: O + A * t + X * (dx * t + sx * x) + U * u
            st = (ot if i == 0 else ob); st = o[0] if st is None else st
            t0, t1 = -st, L + o[1]; Nb = math.ceil(t1 - t0 - .15)
            a0, a1 = pt(t0, xt, sg * at(i, t0)), pt(t1, xt, sg * at(i, t1))
            b0, b1 = pt(t0, at(2, t0), cl(t0) + sg * hside), pt(t1, at(2, t1), cl(t1) + sg * hside)
            fw = (a1 + b1 - a0 - b0); fw /= np.linalg.norm(fw)
            la = (b0 + b1 - a0 - a1) / 2; la -= fw * (la @ fw); w = np.linalg.norm(la); la /= w
            nr = np.cross(fw, la)
            cen = (a0 + a1 + b0 + b1) / 4
            if nr @ (cen - (O + A * mid + X * dx * mid)) < 0: nr = -nr
            W, H = max(1, math.ceil(w - .1)), max(2, round(w * .8))
            cen = cen - nr * (H / 2 - .06)
            if tuck and lvl == 2: cen = cen - la * (W - w) / 2 - nr * .45     # its upper edge ends inside the flank: no bright ledge
            if limb:
                R = np.column_stack([la, -fw, nr]); size = (W, Nb, H)
            else:
                R = np.column_stack([la, nr, fw]); size = (W, H, Nb)
            if np.linalg.det(R) < 0: R[:, 0] *= -1
            out.append(box(f"{key}_{'tb'[lvl - 1]}{nm}", size, cen, euler(R), role, **tag))
    return out


# ---- the shared pipeline learns to turn cubes (monkeypatch, sandbox only)
def _pts(R, t, c):
    cen = np.array([c.x + c.w / 2, -(c.y + c.h / 2), -(c.z + c.d / 2)])
    e = np.array([c.w, c.h, c.d]) / 2 * getattr(c, "u", 1) + c.inflate
    r = getattr(c, "rot", (0, 0, 0))
    Rc = D.Model._rot(*r)
    return {(i, j, k): R @ (Rc @ (e * (2 * i - 1, 2 * j - 1, 2 * k - 1)) + cen) + t for i in (0, 1) for j in (0, 1) for k in (0, 1)}


def _cc(self, part, cube, pose_delta=None):
    return _pts(*self.world(part, pose_delta), cube)


D.Model.cube_corners = _cc
BA.corners = lambda m, part, c, rot, pos: _pts(*BA.world(m, part, rot, pos), c)


def pack(m):
    """skyline packer; every texel is one model pixel"""
    it = sorted(m.regions().items(), key=lambda kv: (-(kv[1][1] + kv[1][2]), -(kv[1][0] + kv[1][2])))
    best = None
    for W in (128, 256, 512):
        sky, pos, H = [0] * W, {}, 0
        try:
            for k, (w, h, d) in it:
                rw, rh = 2 * (w + d), h + d
                y, x = min((max(sky[x:x + rw]), x) for x in range(W - rw + 1))
                pos[k] = (x, y); sky[x:x + rw] = [y + rh] * rw; H = max(H, y + rh)
        except ValueError:
            continue
        Hp = 32
        while Hp < H: Hp *= 2
        if best is None or W * Hp <= best[0]: best = (W * Hp, W, Hp, pos, H)
    _, m.tex_w, m.tex_h, m.uvpos, m.used_h = best
    for n in m.order:
        for c in m.parts[n].cubes: c.uv = m.uvpos[c.key]


PACK0 = D.Model.pack
D.Model.pack = pack
_gb = G.geo_bones


def geo_bones(m):
    bones = _gb(m)
    for b in bones[1:]:
        for q, c in zip(b.get("cubes", []), m.parts[b["name"]].cubes):
            r, u = getattr(c, "rot", (0, 0, 0)), getattr(c, "u", 1)
            if u != 1:                                               # finer texels: real size + one UV rectangle per face (GeckoLib's own box layout)
                o, (U, V), w, h, d = q["origin"], c.uv, c.w, c.h, c.d
                q["origin"] = [round(a + s * (1 - u) / 2, 4) for a, s in zip(o, (w, h, d))]; q["size"] = [w * u, h * u, d * u]
                q["uv"] = {f: dict(uv=[int(a), int(b)], uv_size=[int(e), int(g)]) for f, a, b, e, g in (("north", U + d, V + d, w, h), ("south", U + 2 * d + w, V + d, w, h), ("east", U, V + d, d, h), ("west", U + d + w, V + d, d, h), ("up", U + d, V, w, d), ("down", U + d + w, V + d, w, -d))}
            if any(abs(v) > 1e-4 for v in r):
                q["pivot"] = [round(q["origin"][i] + q["size"][i] / 2, 4) for i in range(3)]
                q["rotation"] = [round(v, 3) for v in r]
    return bones


G.geo_bones = geo_bones
_bb = G.bbmodel


def bbmodel(m, png):
    """Blockbench source: the finer cubes get their real size and face UV"""
    b = _bb(m, png); K = {c.key: c for n in m.order for c in m.parts[n].cubes if getattr(c, "u", 1) != 1}
    for e in b["elements"]:
        c = K.get(e["name"])
        if c is None: continue
        g = [s * (1 - c.u) / 2 for s in (c.w, c.h, c.d)]; (U, V), w, h, d = c.uv, c.w, c.h, c.d
        e["from"], e["to"], e["box_uv"] = [round(a + s, 4) for a, s in zip(e["from"], g)], [round(a - s, 4) for a, s in zip(e["to"], g)], False
        for f, r in dict(north=(U + d, V + d, U + d + w, V + d + h), south=(U + 2 * d + w, V + d, U + 2 * d + 2 * w, V + d + h), east=(U, V + d, U + d, V + d + h), west=(U + d + w, V + d, U + 2 * d + w, V + d + h),
                         up=(U + d + w, V + d, U + d, V), down=(U + d + 2 * w, V, U + d + w, V + d)).items(): e["faces"][f]["uv"] = [int(a) for a in r]
    return b


G.bbmodel = bbmodel


def coplanar(m, min_area=1.0):
    """pairs of cubes whose faces lie in the same plane and overlap: they would flicker in game"""
    Fs = []
    for n in m.order:
        for c in m.parts[n].cubes:
            q = m.cube_corners(n, c); mid = sum(q.values()) / 8
            for cs in P.FACE_CORNERS.values():
                a, b, d = (np.array(q[cs[i]]) for i in range(3)); e1, e2 = b - a, d - a; nr = np.cross(e1, e2); nr = nr / np.linalg.norm(nr)
                Fs.append((c, a, e1, e2, nr if nr @ (a - mid) > 0 else -nr))
    N = np.array([f[4] for f in Fs]); C = np.array([f[1] + (f[2] + f[3]) / 2 for f in Fs]); pd = np.einsum("ik,jk->ij", N, C) - np.einsum("ik,ik->i", N, C)[:, None]
    g = np.arange(.05, 1, .1); U, V = (a.ravel()[:, None] for a in np.meshgrid(g, g)); out = {}
    for i, j in zip(*np.nonzero(np.triu((N @ N.T > .9995) & (abs(pd) < .04), 1))):
        A, B = Fs[i], Fs[j]
        if A[0] is B[0]: continue
        p = B[1] + B[2] * U + B[3] * V - A[1]; s, t = p @ A[2] / (A[2] @ A[2]), p @ A[3] / (A[3] @ A[3])
        area = ((s > 0) & (s < 1) & (t > 0) & (t < 1) & (abs(p @ A[4]) < .06)).mean() * np.linalg.norm(B[2]) * np.linalg.norm(B[3])
        if area > min_area: k = (id(A[0]), id(B[0])); out[k] = (A[0], B[0], max(area, out.get(k, (0, 0, 0))[2]))
    return list(out.values())


def settle(m):
    """pulls such pairs apart by a hair (0.05 px of inflate per step): nothing visible changes, nothing flickers"""
    for _ in range(6):
        bad = coplanar(m)
        if not bad: break
        done = set()
        for a, b, _s in bad:
            if a.key not in done and b.key not in done: b.inflate += .05; done |= {a.key, b.key}
    return m


# ---- wings: an animation may open and close the membrane bones with a scale channel (pterosaurs)
_pose, _world = BA.pose_from_anim, BA.world


def pose_from_anim(an, t):
    rot, pos = _pose(an, t); sc = {b: BA.sample(ch["scale"], t) for b, ch in an["bones"].items() if "scale" in ch}
    if sc: rot["@scale"] = sc
    return rot, pos


def _nested(m, name, rot, pos, sc):
    """2.0.78: as GeckoLib does it, a scale also carries everything that hangs on the bone (Model.nested, jellyfish)"""
    chain, n = [], name
    while n: chain.append(n); n = m.parts[n].parent
    rp = pos.get("root", [0, 0, 0]); R, t = np.diag([float(v) for v in sc.get("root", (1, 1, 1))]), np.array([rp[0], -rp[1], rp[2]], float)
    for n in reversed(chain):
        p = m.parts[n]; d = pos.get(n, (0, 0, 0)); t = t + R @ np.array([p.pivot[0] + d[0], -p.pivot[1] - d[1], -p.pivot[2] + d[2]])
        R = R @ D.Model._rot(*[a + b for a, b in zip(p.rot, rot.get(n, (0, 0, 0)))]) @ np.diag([max(1e-4, float(v)) for v in sc.get(n, (1, 1, 1))])
    return R, t


def _worlds(m, name, rot, pos):
    sc = rot.get("@scale")
    if sc and getattr(m, "nested", False): return _nested(m, name, rot, pos, sc)
    if not sc or not getattr(m, "bone_scale", None): return _world(m, name, rot, pos)
    keep, m.bone_scale = m.bone_scale, {**m.bone_scale, **{b: tuple(v) for b, v in sc.items()}}
    try: return _world(m, name, rot, pos)
    finally: m.bone_scale = keep


BA.pose_from_anim, BA.world = pose_from_anim, _worlds
