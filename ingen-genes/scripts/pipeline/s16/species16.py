"""InGen Genes 2.0.16 - species sculpted from the reference sheet.

Every point below is a PANEL pixel of references/<species>/target.png (x right, y down) read on the
reference; the sculptor turns them into design pixels. Bone names of 2.0.14 are all kept (some only
as empty bones) so animations, saves and eggs keep working (REQUIRED lists them per species)."""
from pathlib import Path

import numpy as np

from sculptor import Sculptor, pitch_of, pitch_down

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
REF = ROOT / "references"
# skill ingen-dino-natural-modeler: normal Minecraft model (whole natural boxes) instead of the voxel sculpt.
# Species switch one at a time, after the user approves (Velociraptor first).
NATURAL_SPECIES = None          # None = every species (approved 2026-12-02)


def fine_prof(S, bone):
    """per-slice profile (natural mode keeps it for ornaments that need a measured outline)"""
    m = S.meta[bone]
    return m.get("fine", m["profile"]) if S.natural else m["profile"]


def load_mask(sp):
    """reference silhouette (refs.py). The .npy copy lets the sculpt run inside Blender (no Pillow there)."""
    npy = REF / sp / "mask.npy"
    if npy.exists():
        return np.load(npy)
    from PIL import Image
    return np.asarray(Image.open(REF / sp / "mask.png")) > 127


def plate(S, bone, x, y, z, w, h, d, role="plume", tip="down", tag="fp"):
    """thin feather plate; `tip` tells the painter where the free end is (down / out / back)"""
    c = S.add_cube(bone, x, y, z, w, h, d, role, tag=tag)
    if c is not None:
        c.tip = tip
    return c


def _wfn(w):
    """width spec: (ratio, add) of the slice height, or (w_start, w_end) absolute px, or a callable"""
    if callable(w):
        return w
    if w[0] < 2.5:
        return lambda t, h: w[0] * h + w[1]
    return lambda t, h: max(1, round(w[0] + (w[1] - w[0]) * t))


# ------------------------------------------------------------------------------- spine helpers
def spine_body(S, B):
    D = S.D
    Pr, Pf = D(B["rear"]), D(B["front"])
    L = float(np.hypot(*(Pf - Pr)))
    S.bone("body", None, (Pr + Pf) / 2, pitch_of((Pf - Pr) / L))
    S.slice_bone("body", -L / 2 - B.get("ext_rear", 1), L / 2 + B.get("ext_front", 1), B.get("step", 3),
                 _wfn(B.get("w", (0.56, 1.5))), B.get("role", "torso"), walls=B.get("walls", ()),
                 max_up=B.get("up", 12), max_down=B.get("down", 14), band_kw=B.get("band_kw"))
    return L


def spine_chain(S, names, pts, parent, C, forward=True, role="neck"):
    """neck (forward=True: bones point to the head) or tail (forward=False: bones point to the body)"""
    D = S.D
    prev = parent
    for i, nm in enumerate(names):
        q0, q1 = D(pts[i]), D(pts[i + 1])
        L = float(np.hypot(*(q1 - q0)))
        if forward:
            S.bone(nm, prev, q0, pitch_of((q1 - q0) / L))
            z0, z1 = -C.get("ext0", 1.5), L + C.get("ext1", 0.5)
        else:
            S.bone(nm, prev, q0, pitch_of((q0 - q1) / L))
            z0, z1 = -L - C.get("ext1", 0.5), C.get("ext0", 1.0)
        w = C.get("w", (0.72, 0.5))
        wf = w[i] if isinstance(w, list) else w
        S.slice_bone(nm, z0, z1, C.get("step", 3), _wfn(wf), C.get("role", role), walls=C.get("walls", ()),
                     max_up=C.get("up", 8), max_down=C.get("down", 8), band_kw=C.get("band_kw"))
        prev = nm
    return prev


def spine_head(S, H, J, parent):
    D = S.D
    h0, h1 = D(H["axis"][0]), D(H["axis"][1])
    Lh = float(np.hypot(*(h1 - h0)))
    S.bone("head", parent, h0, pitch_of((h1 - h0) / Lh))
    S.slice_bone("head", -H.get("ext0", 1.0), Lh + H.get("ext1", 0), H.get("step", 2.5), _wfn(H.get("w", (7.5, 3))),
                 "head", walls=H.get("walls", ("mouth",)), max_up=H.get("up", 9), max_down=H.get("down", 2),
                 smooth=0, band_kw=H.get("band_kw"), chunks=H.get("chunks", 3), taper=True)
    j0, j1 = D(J["axis"][0]), D(J["axis"][1])
    Lj = float(np.hypot(*(j1 - j0)))
    S.bone("jaw", "head", j0, pitch_of((j1 - j0) / Lj))
    S.slice_bone("jaw", -J.get("ext0", 0.5), Lj, J.get("step", 3), _wfn(J.get("w", (5.5, 2.5))), "jaw",
                 walls=J.get("walls", ("mouth",)), max_up=J.get("up", 1), max_down=J.get("down", 3), smooth=0,
                 bands=J.get("bands", False), min_h=2 if S.natural else 1, chunks=J.get("chunks", 2))
    return Lh, Lj


# ------------------------------------------------------------------------------- limb helpers
def biped_leg(S, L):
    D = S.D
    x = L["x"]
    tl, tw, th = L.get("toe", (7, 3, 2))
    joints = list(L["joints"])
    joints[-1] = (joints[-1][0], S.ground - th / S.k)          # the toe sole sits exactly on the ground
    S.limb(["l_thigh", "l_shin", "l_foot"], joints, x=x, sizes=L["sizes"], steps=L.get("steps", (3, 3, 2)),
           fwd_bulge=L.get("bulge", (1.5, 0.5, 0)))
    toe_p = D(joints[-1])
    S.bone("l_toe", "l_foot", toe_p, 0.0, x)
    S.add_cube("l_toe", -tw / 2, -th, -2.0, tw, th, tl, "toe", tag="to")
    S.add_cube("l_toe", -tw / 2 - 1, -th, -1.0, 1, max(1, th - 1), max(2, tl - 3), "toe", tag="to")
    S.add_cube("l_toe", tw / 2, -th, -1.5, 1, max(1, th - 1), max(2, tl - 4), "toe", tag="to")
    S.bone("l_claw", "l_toe", toe_p + np.array([tl - 2.0, 0]), 0.0, x)
    cw = max(1, tw)
    S.add_cube("l_claw", -cw / 2, -th, 0, cw, max(1, th - 1), 2, "claw", tag="cl")
    S.add_cube("l_claw", -max(1, cw - 1) / 2, -max(1, th - 1), 0.5, max(1, cw - 1), 1, 1 + (1 if tl > 5 else 0),
               "claw", tag="cl")
    if L.get("sickle"):
        s = L["sickle"]
        S.bone("l_sickle", "l_foot", toe_p + np.array([1.0, 2.0]), -50.0, x + tw / 2 + 0.5)
        S.add_cube("l_sickle", -0.5, -0.5, 0, 1, 1, s, "claw", tag="sk")
        S.add_cube("l_sickle", -0.5, -1.5, s - 0.5, 1, 1, 1, "claw", tag="sk")


def arms(S, A):
    D = S.D
    S.limb(["l_arm", "l_forearm"], A["joints"][:3], x=A["x"], sizes=A["sizes"], steps=A.get("steps", (2, 2)),
           parent="body", roles=("arm", "arm"))
    w0 = D(A["joints"][2])
    S.bone("l_hand", "l_forearm", w0, A.get("hand_pitch", -20.0), A["x"])
    n, ln = A.get("claws", (3, 5))
    for k in range(n):
        S.add_cube("l_hand", -1.0 + (k % 2) * 0.5, -ln - (k == n - 1), -0.5 + 0.8 * k, 1, ln + (k == n - 1), 1,
                   "claw", tag="hc")
    hw = A.get("palm", (2, 2, 3))
    S.add_cube("l_hand", -hw[0] / 2, -hw[1], -1, hw[0], hw[1], hw[2], "arm", tag="hp")


def mirror_left(S):
    def rmap(n):
        return "r_" + n[2:] if n.startswith("l_") else n
    for root in ("l_thigh", "l_arm"):
        if root in S.m.parts:
            S.mirror_tree(root, rmap)


def ensure(S, required):
    """keep every old bone name: missing ones become empty bones on their old parent"""
    for name, parent in required:
        if name not in S.m.parts:
            if parent is not None and parent not in S.m.parts:
                continue
            if parent is None:
                S.bone(name, None, (0.0, 0.0), 0.0)
            else:
                S.empty(name, parent)


# ------------------------------------------------------------------------------- feather kits
def wing_fold(S, W):
    """folded wing: remiges hanging down-back from the elbow, stepped lengths, pale barred tips"""
    S.bone("l_wingfeather", "l_forearm", S.D(W["at"]), pitch_down(np.array(W.get("dir", (-0.6, -0.8)))),
           W.get("x", S.abs["l_forearm"]["x"]))
    for k, (zz, ln) in enumerate(W["feathers"]):
        plate(S, "l_wingfeather", 0.6 + 0.35 * (k % 3), -ln, zz, 1, ln, W.get("fw", 2), "remex", tag="rm")
    if W.get("coverts"):
        S.bone("l_armfeather_cov", "l_arm", S.abs["l_arm"]["P"], S.abs["l_arm"]["phi"], S.abs["l_arm"]["x"])
        for zz, ln in W["coverts"]:
            plate(S, "l_armfeather_cov", 0.9, -ln, zz - 1, 1, ln, 2, "plume", tag="ac")


def trousers(S, T):
    S.bone("l_thighfeather", "l_thigh", S.abs["l_thigh"]["P"], S.abs["l_thigh"]["phi"], S.abs["l_thigh"]["x"])
    hw = T.get("hw", 4.0)
    lens = T.get("lens", (9, 11, 12, 13, 11, 10))
    z0 = T.get("z0", -6)
    step_z, pd = (4, 4) if S.natural else (2, 2)
    for k, ln in enumerate(lens[::2] if S.natural else lens):
        plate(S, "l_thighfeather", hw + 0.3 * (k % 2), -ln - 2, z0 + step_z * k, 1, ln, pd, "plume", tag="tf")
    fz, bz = T.get("front_back", ((5.5, 9), (-7.0, 10)))
    for zz, ln in (fz, bz):
        plate(S, "l_thighfeather", -3.0, -ln - 2, zz, 6, ln, 1, "plume", tag="tf")
    if T.get("inner", True):
        plate(S, "l_thighfeather", -hw - 0.5, -15, z0, 1, 10, 11, "plume", tag="tf")


def belly_skirt(S, bone="mantle", lens=(3, 5, 4, 6, 4, 5, 3, 4, 5, 3), wr=(0.56, 1.5), skip_rear=-1e9, mid_every=2):
    S.bone(bone, "body", S.abs["body"]["P"], S.abs["body"]["phi"])
    for j, (za, zb, t, b) in enumerate(S.meta["body"]["profile"]):
        if za < skip_rear:
            continue
        hh = t - b
        w = wr[0] * hh + wr[1]
        ln = lens[j % len(lens)]
        for sx in (1, -1):
            x = w / 2 - 1.2 if sx > 0 else -w / 2 + 0.2
            plate(S, bone, x, b - ln + 1, za, 1, ln, max(2, zb - za), "plume", tag="mf")
        if j % mid_every == 0:
            plate(S, bone, -w / 2 + 1.5, b - ln + 2, za, max(1, w - 3), ln - 1, max(2, zb - za), "plume", tag="mb")


def throat_ruff(S, n=3, w=5):
    S.bone("ruff", "neck_1", S.abs["neck_1"]["P"], S.abs["neck_1"]["phi"])
    for (za, zb, t, b) in S.meta["neck_1"]["profile"][:n]:
        plate(S, "ruff", -w / 2, b - 1, za, w, 2, max(2, zb - za), "plume", tag="rf")


def tail_vanes(S, tails, wr=(0.7, 1.0), grow=(0.8, 0.4), fan=None, vane_bones=True):
    for i, bn in enumerate(tails, 1):
        vb = f"tailvane_{i}" if vane_bones else bn
        if vane_bones:
            S.bone(vb, bn, S.abs[bn]["P"], S.abs[bn]["phi"])
        for j, (za, zb, t, b) in enumerate(S.meta[bn]["profile"]):
            mid = (t + b) / 2
            w = wr[0] * (t - b) + wr[1]
            ext = 1 + int(round((i - 1) * grow[0] + j * grow[1]))
            plate(S, vb, w / 2 - 0.5, mid - 0.5, za, ext, 1, max(2, zb - za), "vane", "out", tag="tv")
            plate(S, vb, -w / 2 - ext + 0.5, mid - 0.5, za, ext, 1, max(2, zb - za), "vane", "out", tag="tv")
    if fan:
        last = tails[-1]
        S.bone("tail_fan", last, S.to_abs(last, 0, fan["at"]), S.abs[last]["phi"])
        for k, (ww, dd) in enumerate(fan["plates"]):
            plate(S, "tail_fan", -ww / 2, -0.5, -dd * (k + 1), ww, 1, dd, "vane", "back", tag="tfan")


def head_tuft(S, ly=6.0, lz=1.0, pitch=12, plates=((3, 7), (2, 4))):
    if S.natural:
        # natural model: a low crest of feathers lying on the skull roof (no plate sticking out like a hat)
        za, zb, t, bt = S.meta["head"]["profile"][0]
        S.bone("head_tuft", "head", S.to_abs("head", t, za), S.abs["head"]["phi"])
        S.add_cube("head_tuft", -1.0, -0.5, 0.5, 2, 1.5, 6, "tuft", tag="ht")
        S.add_cube("head_tuft", -0.5, 0.5, 0.0, 1, 1, 2, "tuft", tag="ht")
        return
    S.bone("head_tuft", "head", S.to_abs("head", ly, lz), S.abs["head"]["phi"] + pitch)
    for k, (w, d) in enumerate(plates):
        S.add_cube("head_tuft", -w / 2, k, -d + 1 - k, w, 1, d, "tuft", tag="ht")


def spike_rot(f):
    """(rx, rz) so that a bone local -y points along f = (x, y, z) intuitive (x lateral, y up, z fwd),
    in a parent frame aligned with the world (Minecraft ZYX order, ry = 0)"""
    import math
    fx, fy, fz = f
    n = math.sqrt(fx * fx + fy * fy + fz * fz)
    fx, fym, fzm = fx / n, -fy / n, -fz / n                       # model space: y down, z back
    if fym < 0:                                                    # pointing up: keep rz small
        rx = math.pi - math.asin(max(-1.0, min(1.0, fzm)))
        rz = math.atan2(fx, -fym)
    else:
        rx = math.asin(max(-1.0, min(1.0, fzm)))
        rz = math.atan2(-fx, fym)
    return math.degrees(rx), math.degrees(rz)


def frill_fan(S, parent, center, spikes, x_off, tilt=15.0, disk=8, role="frill", name="frill", measure=None):
    """radial display frill on both sides of `parent` (Dilophosaurus): spikes = [(angle_deg, length_px_panel,
    width_px)], angle 0 = forward, 90 = up. Each spike is a leaf bone (leaning `tilt` deg outward, so the frill
    opens like a collar seen from the front). The membrane between the spikes is a stack of thin strips whose
    length is measured on the reference silhouette (measure = (max_back, max_fwd) in design px)."""
    import math
    Cc = S.D(center)
    strips = []
    sstep = 3 if S.natural else 2
    if S.natural:
        spikes = [(a, ln, wd + 2) for (a, ln, wd) in spikes[::2]]
    if measure:
        back, fwd = measure
        allowed = S.allowed(())
        for y in range(-disk, disk, sstep):
            yc = y + 1
            q = Cc + np.array([0.0, yc])
            zb = S.scan(q, np.array([-1.0, 0.0]), allowed, back)
            zf = S.scan(q, np.array([1.0, 0.0]), allowed, fwd)
            if zb + zf >= 1:
                strips.append((y, -int(round(zb)), int(round(zf))))
    else:
        for y in range(-disk, disk, 2):
            yc = y + 1
            half = int(round(math.sqrt(max(0.0, disk * disk - yc * yc))))
            if half >= 1:
                strips.append((y, -half, half))
    for side, sx in (("l", 1), ("r", -1)):
        fb = f"{name}_{side}"
        S.bone(fb, parent, Cc, 0.0, sx * x_off)                      # world-aligned frame at the frill centre
        for (y, z0, z1) in strips:
            if z1 - z0 >= 1:
                c = S.add_cube(fb, -0.5, y, z0, 1, sstep, z1 - z0, role, tag="fd")
                if c is not None:
                    c.tip = "back"
        for k, (ang, ln, wd) in enumerate(spikes):
            L = ln * S.k
            a = math.radians(ang)
            d = (math.cos(a), math.sin(a))                           # (Z, Y) in the side plane
            tl = math.radians(tilt)
            f = (sx * math.sin(tl), math.cos(tl) * d[1], math.cos(tl) * d[0])
            rx, rz = spike_rot(f)
            nm = f"{fb}_{k + 1}"
            S.m.add(nm, fb, (0.0, 0.0, 0.0), (round(rx, 3), 0.0, round(rz, 3)), [])
            S.abs[nm] = dict(P=Cc.copy(), x=sx * x_off, phi=0.0)
            base = max(1.0, L * 0.6)
            c1 = S.add_cube(nm, -0.5, -base, -wd / 2, 1, base, wd, role, tag="fs")
            c2 = S.add_cube(nm, -0.5, -L, -max(1, wd - 2) / 2, 1, L - base + 0.5, max(1, wd - 2), role, tag="fs")
            for c in (c1, c2):
                if c is not None:
                    c.tip = "down"


def mouth_fill(S, walls=("mouth",), max_up=8, step=3, wr=0.5):
    """open mouth (roaring reference): the inside of the mouth between the jaws, a narrower wedge on the jaw
    bone measured up to the upper jaw line (it moves with the jaw)"""
    from sculptor import axes
    b = S.abs["jaw"]
    yax, zax = axes(b["phi"])
    allowed = S.allowed(walls)
    prof = S.meta["jaw"]["profile"]
    for (za, zb, t, bt) in prof:
        hs = [S.scan(b["P"] + zax * (za + (zb - za) * f), yax, allowed, max_up) for f in (0.3, 0.7)]
        h = int(round(sum(hs) / 2))
        jw = max(2, round(0.8 * (t - bt) + 2))
        w = max(1, round(jw * wr))
        if h > t + 1:
            S.add_cube("jaw", -w / 2, t, za, w, h - t, zb - za, "mouth", tag="mo")


def dorsal_scutes(S, bones, size=(2, 1), every=2, role="scute", inset=0, grow=0):
    """a row of small raised scales along the top of the given spine bones, following each measured slice"""
    for bn in bones:
        if bn not in S.meta:
            continue
        nm = f"{bn}_scutes"
        S.bone(nm, bn, S.abs[bn]["P"], S.abs[bn]["phi"], S.abs[bn]["x"])
        for j, (za, zb, t, b) in enumerate(S.meta[bn]["profile"]):
            if j % every:
                continue
            w, h = size
            h2 = h + (grow if (j // every) % 2 == 0 else 0)
            d = max(1, min(zb - za, 3))
            S.add_cube(nm, -w / 2, t - 0.5 - inset, (za + zb) / 2 - d / 2, w, h2 + 0.5, d, role, tag="sc")


def brow_bosses(S, z, y, size=(2, 2, 4), x_out=None, role="scute"):
    """bony bumps over the eyes (tyrannosaurids, abelisaurids): head-local z, y"""
    w, h, d = size
    prof = S.meta["head"]["profile"]
    hw = 3.0
    for (za, zb, t, b) in prof:
        if za <= z <= zb:
            hw = max(hw, (t - b) * 0.0 + 0)
    xo = x_out if x_out is not None else 4.0
    for sx in (1, -1):
        x = xo - w / 2 if sx > 0 else -xo - w / 2
        S.add_cube("head", x, y, z - d / 2, w, h, d, role, tag="bb")


def dorsal_plate(S, host, target, width=2, max_h=40, role="sail", z_lim=None, split=1):
    """thin dorsal plate (Spinosaurus sail, hadrosaur frill, ridge) measured on the reference: for every slice
    of `host`, the silhouette above the slice top becomes a plate of that height on bone `target` (same frame).
    split > 1 cuts each slice into narrower ragged spines."""
    from sculptor import axes
    b = S.abs[host]
    if target not in S.m.parts:
        S.bone(target, host, b["P"], b["phi"], b["x"])
    yax, zax = axes(b["phi"])
    allowed = S.allowed(())
    rows = fine_prof(S, host)
    if S.natural:
        rows = [(rows[i][0], rows[min(i + 1, len(rows) - 1)][1], max(rows[i][2], rows[min(i + 1, len(rows) - 1)][2]),
                 rows[i][3]) for i in range(0, len(rows), 2)]
        split = 1
    for (za, zb, t, bt) in rows:
        if z_lim and not (z_lim[0] <= (za + zb) / 2 <= z_lim[1]):
            continue
        n = max(1, split)
        for k in range(n):
            z0 = za + (zb - za) * k / n
            z1 = za + (zb - za) * (k + 1) / n
            q = b["P"] + zax * ((z0 + z1) / 2) + yax * t
            h = S.scan(q, yax, allowed, max_h, gap=0.6)
            h = int(round(h))
            if h >= 1:
                c = S.add_cube(target, -width / 2, t - 0.5, round(z0), width, h + 0.5, max(1, round(z1) - round(z0)),
                               role, tag="sl")
                if c is not None:
                    c.tip = "up"


def flank_bumps(S, host, target, rows=(0.62, 0.42), every=2, size=(1, 2, 2), role="scute"):
    """rows of conical feature scales / osteoderms on both flanks of a spine bone (Carnotaurus)"""
    b = S.abs[host]
    if target not in S.m.parts:
        S.bone(target, host, b["P"], b["phi"], b["x"])
    prof = S.meta[host]["profile"]
    for j, (za, zb, t, bt) in enumerate(prof):
        hh = t - bt
        w = S.meta[host].get("wfun", lambda tt, h: 0.6 * h + 1.5)((j + 0.5) / len(prof), hh)
        for r, fr in enumerate(rows):
            if (j + r) % every:
                continue
            y = bt + hh * fr
            for sx in (1, -1):
                x = w / 2 - 0.4 if sx > 0 else -w / 2 - size[0] + 0.4
                S.add_cube(target, x, y - size[1] / 2, (za + zb) / 2 - size[2] / 2, size[0], size[1], size[2], role,
                           tag="fb")


def brow_horns(S, z, y, x_out, size=(3, 3, 3), tip=(2, 2, 2), out_tilt=0.0, role="horn"):
    """thick brow horns over the eyes on bones horn_l / horn_r (Carnotaurus): head-local z, y"""
    for side, sx in (("l", 1), ("r", -1)):
        nm = f"horn_{side}"
        P = S.to_abs("head", y, z)
        S.bone(nm, "head", P, S.abs["head"]["phi"], sx * x_out)
        w, h, d = size
        S.add_cube(nm, -w / 2 + sx * 0.5, 0, -d / 2, w, h, d, role, tag="hn")
        tw, th, td = tip
        S.add_cube(nm, -tw / 2 + sx * (0.5 + out_tilt), h - 0.3, -td / 2 - 0.5, tw, th, td, role, tag="hn")


def head_crests(S, xs=(-2.0, 1.0), z_range=(1, 14), step=2.5, y0=4.0, max_h=7, role="crest", wall=None):
    """twin thin crests along the skull roof (Dilophosaurus): the height of every step is measured on the
    reference above the skull line (head-local y0)"""
    b = S.abs["head"]
    from sculptor import axes
    yax, zax = axes(b["phi"])
    allowed = S.allowed(())
    z = z_range[0]
    while z < z_range[1]:
        z1 = min(z_range[1], z + step)
        hs = []
        for f in (0.25, 0.75):
            q = b["P"] + zax * (z + (z1 - z) * f) + yax * y0
            hs.append(S.scan(q, yax, allowed, max_h))
        h = int(round(sum(hs) / len(hs)))
        if h >= 1:
            for x in xs:
                c = S.add_cube("head", x, y0 - 0.5, round(z), 1, h + 0.5, max(1, round(z1) - round(z)), role, tag="cr")
                if c is not None:
                    c.tip = "up"
        z = z1


def teeth_cubes(S, every=2, size=(1, 1, 1), lower=True, z_from=1.5, inset=0.4):
    """1-px teeth as real cubes (carnivores): upper row hanging under the mouth line of the head (bone
    teeth_upper), lower row on top of the jaw (bone teeth_lower)"""
    from sculptor import axes
    w_, h_, d_ = size
    for host, bone, sign in (("head", "teeth_upper", -1), ("jaw", "teeth_lower", 1)):
        if host == "jaw" and not lower:
            continue
        b = S.abs[host]
        S.bone(bone, host, b["P"], b["phi"], b["x"])
        prof = S.meta[host]["profile"]
        widths = S.meta[host].get("widths", [])
        for j, (za, zb, t, bt) in enumerate(prof):
            if za < z_from:
                continue
            hw = (widths[j] if j < len(widths) else 4) / 2.0
            for zz in range(int(za), int(zb)):
                if (zz % every) or zz + d_ > zb + 0.5:
                    continue
                for sx in (1, -1):
                    x = (hw - w_ - inset) if sx > 0 else (-hw + inset)
                    y = (bt - h_ + 0.3) if sign < 0 else (t - 0.3)
                    S.add_cube(bone, x, y, zz, w_, h_, d_, "tooth", tag="tt")


def beak_tip(S, ly0, ly1, lz0, lz1, w, host="head", bone="beak", role="beak", hook=1):
    """keratin beak at the snout tip (head-local box) with a small downward hook"""
    if bone not in S.m.parts:
        b = S.abs[host]
        S.bone(bone, host, b["P"], b["phi"], b["x"])
    S.add_cube(bone, -w / 2, ly0, lz0, w, ly1 - ly0, lz1 - lz0, role, tag="bk")
    if hook:
        S.add_cube(bone, -max(1, w - 2) / 2, ly0 - hook, lz1 - 2, max(1, w - 2), hook, 2, role, tag="bk")


def horn(S, name, parent, base, tip, x, widths=(3, 2, 1), out=0.0, role="horn", holder=None):
    """tapered horn from base to tip (panel points) as a leaf bone whose local -y follows the horn,
    leaning `out` degrees sideways; 3 stepped segments, thick to thin"""
    import math
    B, T = S.D(base), S.D(tip)
    d = T - B
    L = float(np.hypot(*d))
    f = (math.sin(math.radians(out)), d[1] / L * math.cos(math.radians(out)), d[0] / L * math.cos(math.radians(out)))
    rx, rz = spike_rot(f)
    pa = S.abs[parent]
    # pivot relative to the parent frame (parents here are pitched about x only)
    c, sn = math.cos(math.radians(pa["phi"])), math.sin(math.radians(pa["phi"]))
    dd = B - pa["P"]
    ly = dd[1] * c + dd[0] * sn
    lz = -dd[1] * sn + dd[0] * c
    # rotation is world-aligned: undo the parent's pitch by inserting a world-aligned holder bone
    if holder is None:
        holder = f"{name}_base" if name not in ("brow_l", "brow_r", "nose_horn") else name
    S.m.add(holder, parent, (x - pa["x"], round(ly, 4), round(lz, 4)), (round(-pa["phi"], 4), 0.0, 0.0), [])
    S.abs[holder] = dict(P=B.copy(), x=x, phi=0.0)
    tipname = f"{holder}_horn"
    S.m.add(tipname, holder, (0.0, 0.0, 0.0), (round(rx, 3), 0.0, round(rz, 3)), [])
    S.abs[tipname] = dict(P=B.copy(), x=x, phi=0.0)
    n = len(widths)
    seg = L / n
    for k, w in enumerate(widths):
        y1 = -seg * k + (0.5 if k else 0.5)
        y0 = -seg * (k + 1)
        c3 = S.add_cube(tipname, -w / 2, y0, -w / 2, w, max(1.0, y1 - y0), w, role, tag="hr")
        if c3 is not None:
            c3.tip = "down"
    return holder


def wing_layers(S, W):
    """folded wing in 3 overlapping layers with progressive rotation: long remiges (l_wingfeather), a shorter
    layer rotated forward over them (l_wingfeather_b) and the coverts (l_wingfeather_c), each a bit further out"""
    base_dir = np.array(W.get("dir", (-0.6, -0.8)))
    ang0 = np.degrees(np.arctan2(base_dir[1], base_dir[0]))
    names = ("l_wingfeather", "l_wingfeather_b", "l_wingfeather_c")
    scales = W.get("layers", (1.0, 0.72, 0.45))
    rots = W.get("layer_rot", (0.0, 9.0, 18.0))
    feathers = W["feathers"]
    fw = W.get("fw", 2)
    if S.natural:
        names, scales, rots = names[:2], scales[:2], rots[:2]
        feathers = feathers[::2]
        fw = 2 * fw
    x0 = W.get("x", S.abs["l_forearm"]["x"])
    for li, (nm, sc, rot) in enumerate(zip(names, scales, rots)):
        a = np.radians(ang0 + rot)
        S.bone(nm, "l_forearm", S.D(W["at"]), pitch_down(np.array([np.cos(a), np.sin(a)])), x0)
        for k, (zz, ln) in enumerate(feathers):
            L = max(2, int(round(ln * sc)))
            if li > 0 and k % 2 and not S.natural:
                continue
            plate(S, nm, 0.6 + 0.55 * li + 0.2 * (k % 2), -L, zz - (fw - 2) / 2, 1, L, fw,
                  "remex" if li < 2 else "plume", tag="w" + str(li))
    if W.get("coverts"):
        S.bone("l_armfeather_cov", "l_arm", S.abs["l_arm"]["P"], S.abs["l_arm"]["phi"], S.abs["l_arm"]["x"])
        for zz, ln in W["coverts"]:
            plate(S, "l_armfeather_cov", 0.9, -ln, zz - 1, 1, ln, 2, "plume", tag="ac")


def frill_shield(S, parent, base, top, widths, thick=2, side_angle=55.0, role="frill", name="frill",
                 knobs=True, knob=(2, 3, 2), split=None, bend=0.0):
    """ceratopsian frill: a wide shield on bone `name` (child of `parent`) rising from `base` towards `top`
    (panel points), stacked from strips whose lateral width follows `widths` (bottom -> top). The outer thirds
    sit on child bones folded forward by `side_angle` about the frill's own axis (a dish, as the sheet shows it).
    Rows from `split` up sit on `name`_top, bent back by `bend` degrees (the frill curves back at the top).
    Epoccipital knobs ride on the upper rim."""
    import math
    B, T = S.D(base), S.D(top)
    d = T - B
    L = float(np.hypot(*d))
    phi = math.degrees(math.atan2(d[0], d[1]))           # local +y along base -> top
    S.bone(name, parent, B, phi, 0.0)
    n = len(widths)
    step = L / n
    split = n if split is None else split

    def part(bone, rows, y_base):
        sides = []
        for sx in (1, -1):
            nm = f"{bone}_side_{'l' if sx > 0 else 'r'}"
            W0 = widths[rows[0]] / 3.0
            S.m.add(nm, bone, (sx * W0 / 2, 0.0, 0.0), (0.0, sx * side_angle, 0.0), [])
            S.abs[nm] = dict(P=B.copy(), x=sx * W0 / 2, phi=phi)
            sides.append((sx, nm))
        for i in rows:
            W = widths[i]
            y0 = step * i - y_base
            h = max(1, int(round(step + 0.4)))
            wc = max(2, int(round(W / 3.0)))
            c = S.add_cube(bone, -wc / 2, y0, -thick / 2, wc, h, thick, role, tag="fc")
            if c is not None:
                c.tip = "up"
            ws = max(1, int(round(W / 3.0)))
            for sx, nm in sides:
                x = 0 if sx > 0 else -ws
                c = S.add_cube(nm, x, y0, -thick / 2, ws, h, thick, role, tag="fs")
                if c is not None:
                    c.tip = "up"
                if knobs and i == n - 1:
                    kw, kh, kd = knob
                    for kx in range(0, ws, 4):
                        xx = kx if sx > 0 else -kx - kw
                        S.add_cube(nm, xx, y0 + h - 0.5, -kd / 2, kw, kh, kd, "horn", tag="kn")
                if knobs and i >= n // 3 and i % 2 == 0:
                    kw, kh, kd = knob
                    xx = ws - 0.5 if sx > 0 else -ws - kh + 0.5
                    S.add_cube(nm, xx, y0, -kd / 2, kh, kw, kd, "horn", tag="kn")
            if knobs and i == n - 1:
                for kx in range(-wc // 2, wc // 2, 4):
                    S.add_cube(bone, kx, y0 + h - 0.5, -1, 2, 3, 2, "horn", tag="kn")

    part(name, list(range(0, split)), 0.0)
    if split < n:
        top_name = f"{name}_top"
        S.m.add(top_name, name, (0.0, round(step * split, 4), 0.0), (-bend, 0.0, 0.0), [])
        S.abs[top_name] = dict(P=B.copy(), x=0.0, phi=phi - bend)
        part(top_name, list(range(split, n)), step * split)


def plate_rows(S, hosts, bones, spacing=7, plate_d=7, max_h=30, x_off=1.5, role="plate", skip=()):
    """two staggered rows of separate dorsal plates (Stegosaurus): along the host spine bones, every `spacing`
    px a plate whose height is measured on the reference above the back; each plate is 3 stacked boxes
    narrowing upward (pointed, like the sheet's plates). Left row on bones[0], right row on bones[1]."""
    from sculptor import axes
    allowed = S.allowed(())
    k = 0
    for host in hosts:
        b = S.abs[host]
        yax, zax = axes(b["phi"])
        for side, bone in enumerate(bones):
            nm = bone if host == hosts[0] else f"{bone}_{host}"
            if nm not in S.m.parts:
                S.bone(nm, host, b["P"], b["phi"], b["x"])
        prof = S.meta[host]["profile"]
        z0 = prof[0][0]
        z1 = prof[-1][1]
        z = z0 + 1.0
        while z + plate_d <= z1 + 0.5:
            zc = z + plate_d / 2
            t = None
            for (za, zb, tt, bt) in prof:
                if za <= zc <= zb:
                    t = tt
            if t is None:
                z += spacing
                continue
            side = k % 2
            q = b["P"] + zax * zc + yax * t
            h = int(round(S.scan(q, yax, allowed, max_h, gap=0.5)))
            nm = bones[side] if host == hosts[0] else f"{bones[side]}_{host}"
            if h >= 2 and k not in skip:
                x = x_off if side == 0 else -x_off - 1
                hs = [max(1, round(h * 0.45)), max(1, round(h * 0.35)), max(1, h - round(h * 0.45) - round(h * 0.35))]
                ds = [plate_d, max(2, plate_d - 2), max(1, plate_d - 4)]
                y = t - 0.5
                for hh, dd in zip(hs, ds):
                    c = S.add_cube(nm, x, y, zc - dd / 2, 1, hh + 0.5, dd, role, tag="pl")
                    if c is not None:
                        c.tip = "up"
                    y += hh
            z += spacing * 0.5
            k += 1


def armor_knobs(S, host, target, every=2, across=(-0.36, -0.12, 0.12, 0.36), size=(2, 1, 2), role="scute"):
    """osteoderm knobs in rows across the back of a spine bone (Ankylosaurus): every `every` slice, one knob at
    each lateral fraction of the slice width, on top of the slice"""
    b = S.abs[host]
    if target not in S.m.parts:
        S.bone(target, host, b["P"], b["phi"], b["x"])
    prof = fine_prof(S, host)
    widths = S.meta[host].get("widths", [])
    if S.natural:
        every = max(every, 3)
    for j, (za, zb, t, bt) in enumerate(prof):
        if j % every:
            continue
        w = widths[min(j * len(widths) // max(1, len(prof)), len(widths) - 1)] if widths else 10
        stag = 0.5 * ((j // every) % 2)
        for k, fr in enumerate(across):
            w_, h_, d_ = size
            x = fr * w + stag - w_ / 2
            yy = t - 0.6 - (1.0 if abs(fr) > 0.3 else 0.0)
            S.add_cube(target, x, yy, (za + zb) / 2 - d_ / 2, w_, h_ + 0.6, d_, role, tag="ak")


def side_spikes(S, host, names=("side_l", "side_r"), every=2, frac=0.22, size=(2, 2, 3), role="horn"):
    """short spikes along the lower flank, pointing sideways (Ankylosaurus)"""
    b = S.abs[host]
    prof = fine_prof(S, host)
    widths = S.meta[host].get("widths", [])
    if S.natural:
        every = max(every, 3)
    for sx, nm in ((1, names[0]), (-1, names[1])):
        if nm not in S.m.parts:
            S.bone(nm, host, b["P"], b["phi"], b["x"])
        for j, (za, zb, t, bt) in enumerate(prof):
            if j % every or j == 0 or j == len(prof) - 1:
                continue
            w = widths[min(j * len(widths) // max(1, len(prof)), len(widths) - 1)] if widths else 10
            w_, h_, d_ = size
            x = w / 2 - 0.5 if sx > 0 else -w / 2 - w_ + 0.5
            y = bt + (t - bt) * frac
            S.add_cube(nm, x, y, (za + zb) / 2 - d_ / 2, w_, h_, d_, role, tag="ss")


def frill_disk(S, parent, base, tilt, R, yc=0.72, top=1.72, thick=2, fold=22.0, step=None, n_knobs=15,
               role="frill", name="frill"):
    """ceratopsian frill as ONE solid bony shield (user feedback 2.0.16: the radial fan read as a Dilophosaurus
    frill). A rounded plate behind the skull, built from 2-px strips whose width follows a circle of radius R
    centred `yc`*R above the base, leaning back `tilt` degrees; the outer thirds bend forward `fold` degrees
    (a shallow dish); pale epoccipital knobs all along the rim."""
    import math
    if step is None:
        step = 4 if S.natural else 2
    B = S.D(base)
    S.bone(name, parent, B, -tilt * 0.0 + tilt, 0.0)
    # bone local +y = up along the shield: pitch so that +y leans back by `tilt`
    S.m.parts[name].rot = (round(-tilt - S.abs[parent]["phi"], 4), 0.0, 0.0)
    S.abs[name] = dict(P=B.copy(), x=0.0, phi=-tilt)
    Yc = yc * R
    Ytop = top * R
    sides = []
    for sx in (1, -1):
        nm = f"{name}_side_{'l' if sx > 0 else 'r'}"
        S.m.add(nm, name, (sx * R / 3.0, 0.0, 0.0), (0.0, sx * fold, 0.0), [])
        S.abs[nm] = dict(P=B.copy(), x=sx * R / 3.0, phi=-tilt)
        sides.append((sx, nm))
    y = 0.0
    while y < Ytop - 0.5:
        yc_ = y + step / 2.0
        half = math.sqrt(max(0.0, R * R - (yc_ - Yc) ** 2))
        if half >= 1.0:
            hw = int(round(half))
            core = min(hw, int(round(R / 3.0)))
            c = S.add_cube(name, -core, y, -thick / 2, 2 * core, step, thick, role, tag="fd")
            if c is not None:
                c.tip = "up"
            outer = hw - core
            if outer >= 1:
                for sx, nm in sides:
                    x = 0 if sx > 0 else -outer
                    c = S.add_cube(nm, x, y, -thick / 2, outer, step, thick, role, tag="fo")
                    if c is not None:
                        c.tip = "up"
        y += step
    # epoccipitals: pale knobs along the rim, from one cheek over the top to the other
    for k in range(n_knobs):
        a = math.radians(-118 + 236 * k / (n_knobs - 1))           # 0 = straight up
        px, py = R * math.sin(a), Yc + R * math.cos(a)
        if py < 1.0 or py > Ytop + 1:
            continue
        side = 1 if px > R / 3.0 else (-1 if px < -R / 3.0 else 0)
        if side == 0:
            bone, lx = name, px
        else:
            bone = f"{name}_side_{'l' if side > 0 else 'r'}"
            lx = px - side * R / 3.0
        out_x = abs(math.sin(a)) > 0.75
        w, h = (3, 2) if out_x else (2, 3)
        kx = lx - w / 2 + (math.copysign(1.0, px) * 1.0 if out_x else 0.0)
        ky = py - h / 2 + (0.0 if out_x else 1.0)
        S.add_cube(bone, kx, ky, -1.0, w, h, 2, "horn", tag="ep")
    return name


# =============================================================================== generic theropod
def theropod(sp, P):
    S = Sculptor(sp, P["target_h"], P["shadow"], k=P.get("k", 0.30), x0=P["x0"], ground=P["ground"],
                 mask=load_mask(sp))
    S.natural = NATURAL_SPECIES is None or sp in NATURAL_SPECIES
    for name, pts in P["walls"].items():
        S.wall(name, pts)
    spine_body(S, P["body"])
    necks = [f"neck_{i}" for i in range(1, len(P["neck"]["pts"]))]
    last = spine_chain(S, necks, P["neck"]["pts"], "body", P["neck"], forward=True, role="neck")
    spine_head(S, P["head"], P["jaw"], last)
    tails = [f"tail_{i}" for i in range(1, len(P["tail"]["pts"]))]
    spine_chain(S, tails, P["tail"]["pts"], "body", P["tail"], forward=False, role="tail")
    biped_leg(S, P["leg"])
    if P.get("arm"):
        arms(S, P["arm"])
    F = P.get("feathers", {})
    if F.get("trousers") is not None:
        trousers(S, F["trousers"])
    if F.get("wing") is not None:
        wing_layers(S, F["wing"])
    if F.get("skirt") is not None:
        belly_skirt(S, **F["skirt"])
    if F.get("ruff") is not None:
        throat_ruff(S, **F["ruff"])
    if F.get("tuft") is not None:
        head_tuft(S, **F["tuft"])
    if F.get("vanes") is not None:
        tail_vanes(S, tails, **F["vanes"])
    if P.get("extras"):
        P["extras"](S)
    if P.get("teeth_cubes"):
        teeth_cubes(S, **P["teeth_cubes"])
    D = S.D
    pz = dict(P.get("paint", {}))
    for k in ("eye", "nostril"):
        if k in pz:
            pz[k] = tuple(float(v) for v in D(pz[k]))
    pz["mouth_z0"] = float(D(P["jaw"]["axis"][0])[0])
    S.m.spec16 = pz
    mirror_left(S)
    ensure(S, REQUIRED.get(sp, []))
    return S.finish()


def quad_leg(S, prefix, joints, x, sizes, foot=(8, 2, 8), steps=(2, 2), nails=3, bulge=(1.0, 0.3), grounded=True):
    """quadruped leg: upper + lower along joints [top, knee, ankle]; a flat foot block whose sole sits on the
    ground (grounded=False: a hand held in the air, hadrosaur standing on its hind legs), stubby nails in front"""
    fw, fh, fd = foot
    J = list(joints)
    if grounded:
        J[2] = (J[2][0], S.ground - fh / S.k)
    S.limb([f"{prefix}_upper", f"{prefix}_lower"], J[:3], x=x, sizes=sizes, steps=steps, roles=("thigh", "shin"),
           fwd_bulge=(bulge[0], bulge[1], 0))
    P = S.D(J[2])
    fb = f"{prefix}_foot"
    S.bone(fb, f"{prefix}_lower", P, 0.0, x)
    S.add_cube(fb, -fw / 2, -fh, -fd * 0.5, fw, fh, fd, "foot", tag="ft")
    for k in range(nails):
        nx = -fw / 2 + (k + 0.5) * fw / nails - 0.5
        S.add_cube(fb, nx, -fh + 0.01, fd * 0.5 - 1.2, 1 + (fw >= 9), max(1, fh - 1), 1.5, "claw", tag="nl")


def quadruped(sp, P):
    S = Sculptor(sp, P["target_h"], P["shadow"], k=P.get("k", 0.30), x0=P["x0"], ground=P["ground"],
                 mask=load_mask(sp))
    S.natural = NATURAL_SPECIES is None or sp in NATURAL_SPECIES
    for name, pts in P["walls"].items():
        S.wall(name, pts)
    spine_body(S, P["body"])
    necks = [f"neck_{i}" for i in range(1, len(P["neck"]["pts"]))]
    last = spine_chain(S, necks, P["neck"]["pts"], "body", P["neck"], forward=True, role="neck")
    spine_head(S, P["head"], P["jaw"], last)
    tails = [f"tail_{i}" for i in range(1, len(P["tail"]["pts"]))]
    spine_chain(S, tails, P["tail"]["pts"], "body", P["tail"], forward=False, role="tail")
    for tag, L in (("fl", P["front"]), ("bl", P["rear"])):
        quad_leg(S, tag, L["joints"], L["x"], L["sizes"], foot=L.get("foot", (8, 2, 8)), steps=L.get("steps", (2, 2)),
                 nails=L.get("nails", 3), bulge=L.get("bulge", (1.0, 0.3)), grounded=L.get("grounded", True))
    if P.get("extras"):
        P["extras"](S)
    D = S.D
    pz = dict(P.get("paint", {}))
    for k in ("eye", "nostril"):
        if k in pz:
            pz[k] = tuple(float(v) for v in D(pz[k]))
    pz["mouth_z0"] = float(D(P["jaw"]["axis"][0])[0])
    S.m.spec16 = pz

    def rmap(n):
        return n.replace("fl_", "fr_", 1) if n.startswith("fl_") else n.replace("bl_", "br_", 1) if n.startswith("bl_") else n
    for root in ("fl_upper", "bl_upper"):
        S.mirror_tree(root, rmap)
    ensure(S, REQUIRED.get(sp, []))
    return S.finish()


_QUAD = []

for _g in ("fl", "fr", "bl", "br"):
    _QUAD += [(f"{_g}_upper", None), (f"{_g}_lower", f"{_g}_upper"), (f"{_g}_foot", f"{_g}_lower")]


# old (2.0.14) bones beyond the biped core, with their parents
_DROMAEO = [("l_armfeather", "l_arm"), ("r_armfeather", "r_arm"), ("mantle", "body"), ("ruff", "neck_1"),
            ("l_wingfeather", "l_forearm"), ("r_wingfeather", "r_forearm"), ("l_thighfeather", "l_thigh"),
            ("r_thighfeather", "r_thigh"), ("tailvane_1", "tail_1"), ("tailvane_2", "tail_2"),
            ("tailvane_3", "tail_3"), ("tailvane_4", "tail_4"), ("tail_fan", "tail_4"), ("head_tuft", "head")]
_BIPED = []
for _s in ("l", "r"):
    _BIPED += [(f"{_s}_thigh", None), (f"{_s}_shin", f"{_s}_thigh"), (f"{_s}_foot", f"{_s}_shin"),
               (f"{_s}_toe", f"{_s}_foot"), (f"{_s}_claw", f"{_s}_toe"),
               (f"{_s}_arm", "body"), (f"{_s}_forearm", f"{_s}_arm"), (f"{_s}_hand", f"{_s}_forearm")]
REQUIRED = {
    "velociraptor": _BIPED + [("l_sickle", "l_foot"), ("r_sickle", "r_foot")] + _DROMAEO,
    "deinonychus": _BIPED + [("l_sickle", "l_foot"), ("r_sickle", "r_foot")] + _DROMAEO,
    "dilophosaurus": list(_BIPED),
    "tyrannosaurus": list(_BIPED),
    "carnotaurus": _BIPED + [("horn_l", "head"), ("horn_r", "head"), ("osteoderms", "body")],
    "spinosaurus": _BIPED + [("sail", "body"), ("sail_tail", "tail_1"), ("tailfin_2", "tail_2"), ("tailfin_3", "tail_3"),
                             ("tailkeel_3", "tail_3"), ("tailfin_4", "tail_4"), ("tailkeel_4", "tail_4")],
    "triceratops": _QUAD + [("body", None), ("frill", "head"), ("brow_l", "head"), ("brow_r", "head"),
                            ("nose_horn", "head"), ("beak", "head")],
    "brachiosaurus": _QUAD + [("neck_5", "neck_4"), ("tail_5", "tail_4")],
    "stegosaurus": _QUAD + [("plates_l", "body"), ("plates_r", "body"), ("spike_l", "tail_3"), ("spike_r", "tail_3")],
    "ankylosaurus": _QUAD + [("armor", "body"), ("side_l", "body"), ("side_r", "body"), ("club", "tail_4")],
    "parasaurolophus": _QUAD + [("crest", "head")],
    "pteranodon": [("body", None), ("neck", "body"), ("head", "neck"), ("jaw", "head"), ("tail", "body"),
                   ("wing_l_1", "body"), ("wing_l_2", "wing_l_1"), ("l_leg", "body"), ("l_leg_foot", "l_leg"),
                   ("wing_r_1", "body"), ("wing_r_2", "wing_r_1"), ("r_leg", "body"), ("r_leg_foot", "r_leg")],
    "pachycephalosaurus": list(_BIPED),
    "compsognathus": _BIPED + [("mantle", "body"), ("tailvane_1", "tail_1"), ("tailvane_2", "tail_2"),
                               ("tailvane_3", "tail_3")],
    "microraptor": _BIPED + [("l_sickle", "l_foot"), ("r_sickle", "r_foot"), ("mantle", "body"), ("ruff", "neck_1"),
                             ("l_wingfeather", "l_forearm"), ("r_wingfeather", "r_forearm"), ("tailvane_1", "tail_1"),
                             ("tailvane_2", "tail_2"), ("tailvane_3", "tail_3"), ("tailvane_4", "tail_4"),
                             ("l_hindwing", "l_shin"), ("l_primaries", "l_hand"), ("r_hindwing", "r_shin"),
                             ("r_primaries", "r_hand"), ("tail_fan", "tail_4")],
    "gallimimus": _BIPED + [("mantle", "body"), ("l_wingfeather", "l_forearm"), ("r_wingfeather", "r_forearm"),
                            ("l_thighfeather", "l_thigh"), ("r_thighfeather", "r_thigh"), ("tailvane_1", "tail_1"),
                            ("tailvane_2", "tail_2"), ("tailvane_3", "tail_3"), ("tailvane_4", "tail_4")],
}


# =============================================================================== species
VELO = dict(
    target_h=0.6, shadow=0.55, x0=180, ground=207,
    walls=dict(belly=[(112, 113), (140, 116), (165, 121), (195, 128), (228, 128), (250, 118), (262, 104)],
               throat=[(303, 55), (294, 70), (286, 86), (279, 100)],
               mouth=[(280, 46), (300, 46), (362, 45)]),
    body=dict(rear=(168, 95), front=(256, 90), step=3, w=(0.56, 1.5), walls=("belly", "throat"), up=10, down=14),
    neck=dict(pts=[(256, 90), (271, 70), (286, 47)], step=2.5, w=(0.72, 0.5), walls=("throat", "mouth", "belly"),
              up=6, down=7),
    head=dict(axis=((286, 46), (360, 42)), w=(7.5, 3), up=9.5, down=2),
    jaw=dict(axis=((292, 47), (348, 50)), w=(5.5, 2.5), up=1, down=3),
    tail=dict(pts=[(168, 95), (128, 99), (88, 106), (50, 118), (10, 131)], step=3, w=(0.7, 1.0),
              walls=("belly",), up=8, down=9),
    leg=dict(joints=[(184, 104), (172, 148), (160, 179), (164, 200)], x=3.5,
             sizes=[(8, 12, 6, 8), (5, 6, 4, 5), (4, 4.5, 3, 3.5)], toe=(7, 3, 2), sickle=3),
    arm=dict(joints=[(250, 100), (262, 118), (276, 128)], x=5.5, sizes=[(3, 4, 3, 3), (2.5, 3, 2, 2.5)],
             claws=(3, 5)),
    feathers=dict(trousers=dict(), wing=dict(at=(262, 118), feathers=[(-6, 10), (-4, 11), (-2, 11), (0, 10), (2, 9),
                                                                         (4, 8), (6, 7), (8, 6)],
                                             coverts=[(-2.0, 5), (0.0, 6), (2.0, 5)]),
                  skirt=dict(), ruff=dict(), tuft=dict(),
                  vanes=dict(fan=dict(at=-12, plates=[(7, 2), (5, 2), (3, 2)]))),
    teeth_cubes=dict(every=3, size=(1, 1, 1), lower=False, z_from=4),
    paint=dict(feathered=["torso", "neck", "tail", "head", "thigh", "arm"], eye=(318, 31), eye_r=1.0,
               nostril=(351, 38), iris=(236, 146, 30), teeth=False),
)


def velociraptor():
    return theropod("velociraptor", VELO)


DEINO = dict(
    target_h=1.1, shadow=0.6, x0=152, ground=207, k=0.32,
    walls=dict(belly=[(90, 116), (120, 118), (140, 122), (175, 120), (205, 112), (228, 104), (238, 95)],
               throat=[(268, 62), (262, 76), (255, 90), (248, 102)],
               mouth=[(244, 55), (262, 55), (300, 54)]),
    body=dict(rear=(140, 98), front=(228, 88), step=3, w=(0.58, 1.5), walls=("belly", "throat"), up=10, down=12),
    neck=dict(pts=[(228, 88), (243, 72), (257, 56)], step=2.5, w=(0.74, 0.5), walls=("throat", "mouth", "belly"),
              up=6, down=7),
    head=dict(axis=((257, 55), (299, 53)), w=(8, 4), up=8, down=2),
    jaw=dict(axis=((262, 56), (292, 58)), w=(6, 3), up=1, down=2.5),
    tail=dict(pts=[(140, 98), (106, 99), (72, 101), (40, 104), (11, 106)], step=3,
              w=[(0.7, 1.0), (0.62, 1.0), (0.48, 1.0), (0.36, 1.0)], walls=("belly",), up=9, down=9),
    leg=dict(joints=[(158, 112), (150, 152), (144, 180), (146, 201)], x=4.0,
             sizes=[(9, 13, 7, 9), (6, 7, 5, 6), (5, 5, 4, 4)], toe=(8, 4, 2), sickle=4),
    arm=dict(joints=[(222, 100), (232, 120), (246, 130)], x=6.0, sizes=[(3.5, 4.5, 3, 3.5), (3, 3.5, 2.5, 3)],
             claws=(3, 5)),
    feathers=dict(trousers=dict(hw=4.5, lens=(10, 12, 14, 15, 13, 11)),
                  wing=dict(at=(230, 116), dir=(-0.5, -0.86),
                            feathers=[(-16, 13), (-14, 15), (-12, 16), (-10, 17), (-8, 18), (-6, 18), (-4, 18),
                                      (-2, 17), (0, 16), (2, 15), (4, 14), (6, 12), (8, 10), (10, 8)],
                            coverts=[(-2.0, 6), (1.0, 7)]),
                  skirt=dict(lens=(4, 6, 5, 7, 5, 6, 4, 5)), ruff=dict(n=3, w=6),
                  tuft=dict(ly=6.0, lz=1.0, pitch=-4, plates=((4, 8), (3, 5))),
                  vanes=dict(grow=(1.2, 0.5), fan=dict(at=-11, plates=[(11, 2), (9, 2), (6, 2)]))),
    teeth_cubes=dict(every=3, size=(1, 1, 1), lower=False, z_from=3),
    paint=dict(feathered=["torso", "neck", "tail", "head", "thigh", "arm"], eye=(272, 45), eye_r=1.0,
               nostril=(293, 50), iris=(240, 150, 30), teeth=False),
)


def deinonychus():
    return theropod("deinonychus", DEINO)


GALLI = dict(
    target_h=2.2, shadow=0.6, x0=172, ground=207,
    walls=dict(belly=[(100, 104), (130, 106), (150, 125), (175, 136), (215, 137), (238, 126), (250, 110)],
               mouth=[(250, 36), (270, 36), (304, 37)]),
    body=dict(rear=(140, 100), front=(238, 101), step=3, w=(0.55, 1.5), walls=("belly",), up=10, down=12),
    neck=dict(pts=[(238, 101), (246, 81), (251, 64), (255, 50), (257, 37)], step=2.5,
              w=[(0.72, 0.5), (0.74, 0.5), (0.78, 0.5), (0.8, 0.5)], walls=("mouth", "belly"), up=6, down=6),
    head=dict(axis=((256, 35), (301, 34)), w=(6, 3), up=7, down=2),
    jaw=dict(axis=((262, 37), (297, 39)), w=(4.5, 2), up=1, down=2.5),
    tail=dict(pts=[(140, 100), (105, 95), (72, 98), (42, 105), (12, 113)], step=3,
              w=[(0.75, 1.0), (0.72, 1.0), (0.7, 1.0), (0.66, 1.0)], walls=("belly",), up=8, down=8),
    leg=dict(joints=[(172, 125), (163, 151), (146, 176), (143, 202)], x=3.5,
             sizes=[(7, 10, 5, 6), (4, 5, 3, 4), (3, 3.5, 2.5, 3)], toe=(6, 3, 2)),
    arm=dict(joints=[(232, 118), (227, 137), (238, 149)], x=5.0, sizes=[(2.5, 3, 2, 2.5), (2, 2.5, 2, 2)],
             claws=(3, 4), palm=(2, 2, 2)),
    feathers=dict(trousers=dict(hw=3.8, lens=(5, 6, 7, 7, 6, 5), front_back=((4.5, 5), (-6.0, 6)), inner=False),
                  wing=dict(at=(227, 137), dir=(-0.55, -0.83), feathers=[(-2, 5), (0, 6), (2, 6), (4, 5)]),
                  skirt=dict(lens=(2, 3, 2, 4, 3, 2, 3)),
                  vanes=dict(grow=(0.35, 0.15))),
    paint=dict(feathered=["torso", "tail", "thigh", "arm"], eye=(275, 23), eye_r=1.0, nostril=(296, 30),
               iris=(214, 150, 40), teeth=False),
)


def gallimimus():
    return theropod("gallimimus", GALLI)


def _dilo_extras(S):
    spikes = [(a, ln, 6) for a, ln in ((62, 44), (77, 53), (92, 59), (107, 55), (122, 53), (137, 51), (152, 48),
                                       (167, 46), (182, 45), (197, 46), (212, 48), (227, 52), (242, 54),
                                       (257, 57), (272, 58), (287, 48))]
    frill_fan(S, "neck_2", (268, 82), spikes, x_off=4.5, tilt=15, disk=16, measure=(17, 7))
    head_crests(S, xs=(-2.0, 1.0), z_range=(0, 15), step=2.5, y0=3.6, max_h=7)
    mouth_fill(S, walls=("mouth",), max_up=9)


DILO = dict(
    target_h=2.2, shadow=0.7, x0=152, ground=207,
    walls=dict(belly=[(100, 120), (130, 126), (150, 140), (175, 150), (205, 150), (225, 138), (240, 125)],
               bodytop=[(212, 80), (250, 80)],
               skull=[(296, 39), (347, 41)],
               mouth=[(296, 60), (356, 58)]),
    body=dict(rear=(135, 103), front=(236, 100), step=3, w=(0.56, 1.5), walls=("belly", "bodytop"), up=10, down=15),
    neck=dict(pts=[(236, 100), (263, 82), (298, 58)], step=2.5, w=(0.75, 0.5), walls=("mouth",), up=4.5, down=4.5),
    head=dict(axis=((298, 52), (353, 53)), w=(7, 3.5), walls=("mouth", "skull"), up=6, down=3),
    jaw=dict(axis=((302, 64), (343, 97)), w=(6, 3), up=2.5, down=4, walls=()),
    tail=dict(pts=[(135, 103), (100, 105), (68, 111), (40, 122), (13, 136)], step=3,
              w=[(0.72, 1.0), (0.7, 1.0), (0.68, 1.0), (0.66, 1.0)], walls=("belly",), up=8, down=8),
    leg=dict(joints=[(155, 125), (138, 160), (127, 185), (124, 203)], x=4.0,
             sizes=[(9, 14, 7, 9), (6, 7, 4.5, 5.5), (4, 4.5, 3, 3.5)], toe=(7, 3, 2), bulge=(2.0, 0.5, 0)),
    arm=dict(joints=[(205, 122), (210, 143), (224, 150)], x=5.0, sizes=[(3, 3.5, 2.5, 3), (2.5, 3, 2, 2.5)],
             claws=(3, 5), palm=(2, 2, 2)),
    extras=_dilo_extras,
    teeth_cubes=dict(every=2, size=(1, 1, 1), lower=True, z_from=2),
    paint=dict(feathered=[], eye=(309, 47), eye_r=1.0, nostril=(348, 50), iris=(240, 190, 40), teeth=False),
)


def dilophosaurus():
    return theropod("dilophosaurus", DILO)


def _trex_extras(S):
    mouth_fill(S, walls=("mouth",), max_up=9)
    dorsal_scutes(S, ["neck_1", "neck_2", "body", "tail_1", "tail_2", "tail_3"], size=(3, 1), every=2, grow=0,
                  inset=0.5)
    brow_bosses(S, z=10.0, y=8.0, size=(2, 2, 5), x_out=5.5)


TREX = dict(
    target_h=4.0, shadow=1.5, x0=130, ground=207, k=0.36,
    walls=dict(belly=[(70, 100), (100, 108), (128, 126), (160, 138), (195, 137), (222, 132), (240, 120)],
               throat=[(246, 86), (243, 100), (242, 112)],
               mouth=[(220, 75), (245, 72), (306, 83)]),
    body=dict(rear=(110, 82), front=(224, 96), step=3, w=(0.62, 2.0), walls=("belly", "throat"), up=14, down=16,
              ext_front=2),
    neck=dict(pts=[(214, 90), (218, 77), (222, 64)], step=2.5, w=(0.8, 1.0), walls=("mouth", "throat", "belly"),
              up=9, down=11),
    head=dict(axis=((222, 64), (306, 72)), w=(15, 7), walls=("mouth",), up=12, down=4, step=3),
    jaw=dict(axis=((240, 83), (301, 101)), w=(13, 6), up=1.5, down=6, walls=()),
    tail=dict(pts=[(110, 82), (80, 85), (55, 91), (30, 102), (8, 118)], step=3,
              w=[(0.66, 1.5), (0.62, 1.0), (0.6, 1.0), (0.6, 1.0)], walls=("belly",), up=12, down=12),
    leg=dict(joints=[(130, 110), (112, 150), (108, 182), (106, 202)], x=6.0,
             sizes=[(14, 20, 11, 14), (9, 10, 7, 8), (7, 7, 6, 6)], toe=(10, 7, 3), bulge=(2.5, 1.0, 0)),
    arm=dict(joints=[(218, 115), (225, 135), (238, 142)], x=7.0, sizes=[(3.5, 4, 3, 3.5), (3, 3.5, 2.5, 3)],
             claws=(2, 4), palm=(2, 2, 2)),
    extras=_trex_extras,
    teeth_cubes=dict(every=2, size=(1, 2, 1), lower=True, z_from=4),
    paint=dict(feathered=[], eye=(255, 50), eye_r=1.2, nostril=(300, 64), iris=(236, 160, 30), teeth=False),
)


def tyrannosaurus():
    return theropod("tyrannosaurus", TREX)


def _spino_extras(S):
    dorsal_plate(S, "body", "sail", width=2, max_h=22, split=2)
    dorsal_plate(S, "tail_1", "sail_tail", width=2, max_h=16, split=2)
    dorsal_plate(S, "neck_1", "sail_neck", width=2, max_h=8)
    mouth_fill(S, walls=("mouth",), max_up=4)
    dorsal_scutes(S, ["tail_2", "tail_3"], size=(2, 1), every=2)


SPINO = dict(
    target_h=4.5, shadow=1.5, x0=125, ground=207, k=0.36,
    walls=dict(belly=[(88, 133), (110, 145), (140, 158), (180, 160), (205, 152), (228, 132), (236, 122)],
               sailbase=[(96, 101), (130, 99), (180, 97), (215, 99), (232, 101)],
               mouth=[(248, 104), (282, 112), (320, 126)]),
    body=dict(rear=(105, 121), front=(228, 112), step=3, w=(0.62, 1.5), walls=("belly", "sailbase"), up=12, down=14),
    neck=dict(pts=[(228, 112), (238, 104), (247, 97)], step=2.5, w=(0.8, 1.0), walls=("mouth", "belly", "sailbase"),
              up=6, down=7),
    head=dict(axis=((247, 97), (320, 121)), w=(9, 4), walls=("mouth",), up=8, down=2, step=3),
    jaw=dict(axis=((256, 108), (316, 129)), w=(7, 3), up=1.2, down=3, walls=()),
    tail=dict(pts=[(105, 121), (85, 119), (60, 123), (33, 132), (5, 150)], step=3,
              w=[(0.62, 1.5), (0.6, 1.0), (0.55, 1.0), (0.55, 1.0)], walls=("belly", "sailbase"), up=10, down=10),
    leg=dict(joints=[(125, 145), (114, 172), (118, 190), (115, 202)], x=5.0,
             sizes=[(11, 15, 8, 10), (6, 7, 5, 6), (5, 5, 4, 4.5)], toe=(8, 5, 2), bulge=(2.0, 0.5, 0)),
    arm=dict(joints=[(208, 140), (205, 160), (218, 170)], x=6.0, sizes=[(3.5, 4, 3, 3.5), (3, 3.5, 2.5, 3)],
             claws=(3, 5), palm=(2, 2, 3)),
    extras=_spino_extras,
    teeth_cubes=dict(every=2, size=(1, 1, 1), lower=True, z_from=4),
    paint=dict(feathered=[], eye=(267, 88), eye_r=1.0, nostril=(312, 113), iris=(238, 190, 40), teeth=False),
)


def spinosaurus():
    return theropod("spinosaurus", SPINO)


def _carno_extras(S):
    mouth_fill(S, walls=("mouth",), max_up=4)
    brow_horns(S, z=12.0, y=7.5, x_out=3.0, size=(3, 2, 3), tip=(2, 2, 2), out_tilt=0.5)
    flank_bumps(S, "body", "osteoderms", rows=(0.66, 0.46, 0.28), every=2, size=(1, 2, 2))
    dorsal_scutes(S, ["neck_1", "neck_2", "body", "tail_1", "tail_2"], size=(2, 1), every=2)


CARNO = dict(
    target_h=3.0, shadow=1.0, x0=150, ground=203, k=0.33,
    walls=dict(belly=[(100, 117), (125, 125), (150, 140), (185, 158), (205, 146), (225, 128), (238, 112)],
               throat=[(262, 92), (252, 104), (244, 112)],
               mouth=[(246, 66), (275, 66), (313, 69)]),
    body=dict(rear=(120, 98), front=(232, 88), step=3, w=(0.6, 1.5), walls=("belly",), up=12, down=14),
    neck=dict(pts=[(232, 88), (238, 71), (244, 55)], step=2.5, w=(0.78, 1.0), walls=("mouth", "throat", "belly"),
              up=7, down=9),
    head=dict(axis=((244, 55), (311, 58)), w=(11, 6), walls=("mouth",), up=10, down=4, step=3),
    jaw=dict(axis=((262, 71), (302, 75)), w=(9, 5), up=1.2, down=6, walls=()),
    tail=dict(pts=[(120, 98), (95, 101), (65, 110), (38, 125), (10, 142)], step=3,
              w=[(0.62, 1.5), (0.6, 1.0), (0.58, 1.0), (0.56, 1.0)], walls=("belly",), up=10, down=10),
    leg=dict(joints=[(150, 120), (140, 160), (141, 184), (138, 199)], x=4.5,
             sizes=[(10, 14, 8, 10), (6, 7, 5, 6), (5, 5, 4, 4.5)], toe=(9, 4, 2), bulge=(2.0, 0.5, 0)),
    arm=dict(joints=[(218, 115), (222, 130), (232, 138)], x=6.0, sizes=[(2.5, 3, 2, 2.5), (2, 2.5, 2, 2)],
             claws=(2, 3), palm=(2, 2, 2)),
    extras=_carno_extras,
    teeth_cubes=dict(every=3, size=(1, 2, 1), lower=True, z_from=4),
    paint=dict(feathered=[], eye=(275, 48), eye_r=1.0, nostril=(306, 52), iris=(236, 170, 40), teeth=False),
)


def carnotaurus():
    return theropod("carnotaurus", CARNO)


def _pachy_extras(S):
    mouth_fill(S, walls=("mouth",), max_up=3)
    # ring of knobs around the base of the dome, and knobs on the snout
    b = S.abs["head"]
    S.bone("dome_knobs", "head", b["P"], b["phi"], b["x"])
    prof = S.meta["head"]["profile"]
    widths = S.meta["head"]["widths"]
    for j, (za, zb, t, bt) in enumerate(prof[:len(prof) * 2 // 3]):
        w = widths[j]
        y = bt + (t - bt) * 0.55
        for sx in (1, -1):
            x = w / 2 - 0.6 if sx > 0 else -w / 2 - 1.4
            S.add_cube("dome_knobs", x, y, (za + zb) / 2 - 1, 2, 2, 2, "horn", tag="dk")
    dorsal_scutes(S, ["body", "tail_1", "tail_2"], size=(2, 1), every=2, grow=0, inset=0.8)
    za, zb, t, bt = prof[-1]
    beak_tip(S, bt - 0.5, bt + 2, zb - 3, zb + 0.5, 4, host="head", bone="beak_p", hook=1)


PACHY = dict(
    target_h=1.8, shadow=0.8, x0=165, ground=198, k=0.32,
    walls=dict(belly=[(98, 96), (125, 112), (160, 135), (200, 138), (232, 118)],
               throat=[(262, 96), (252, 104), (242, 112)],
               mouth=[(248, 81), (299, 84)]),
    body=dict(rear=(120, 82), front=(232, 80), step=3, w=(0.62, 1.5), walls=("belly",), up=12, down=13),
    neck=dict(pts=[(232, 80), (241, 74), (250, 68)], step=2.5, w=(0.8, 1.0), walls=("mouth", "throat", "belly"),
              up=7, down=8),
    head=dict(axis=((250, 66), (298, 80)), w=(11, 5), walls=("mouth",), up=12, down=2, step=2.5),
    jaw=dict(axis=((262, 86), (296, 94)), w=(8, 5), up=1, down=3.5, walls=()),
    tail=dict(pts=[(120, 82), (95, 88), (70, 97), (45, 109), (18, 124)], step=3,
              w=[(0.7, 1.5), (0.68, 1.0), (0.66, 1.0), (0.64, 1.0)], walls=("belly",), up=9, down=9),
    leg=dict(joints=[(178, 112), (170, 150), (160, 178), (160, 196)], x=4.0,
             sizes=[(10, 15, 8, 11), (6, 7, 5, 6), (4.5, 5, 3.5, 4)], toe=(8, 4, 2), bulge=(2.0, 0.5, 0)),
    arm=dict(joints=[(222, 112), (224, 135), (232, 148)], x=5.5, sizes=[(3, 3.5, 2.5, 3), (2.5, 3, 2, 2.5)],
             claws=(3, 4), palm=(2, 2, 2)),
    extras=_pachy_extras,
    teeth_cubes=dict(every=3, size=(1, 1, 1), lower=False, z_from=6),
    paint=dict(feathered=[], eye=(263, 63), eye_r=1.0, nostril=(293, 74), iris=(214, 150, 40), teeth=False),
)


def pachycephalosaurus():
    return theropod("pachycephalosaurus", PACHY)


COMPY = dict(
    target_h=0.3, shadow=0.3, x0=160, ground=199, k=0.30,
    walls=dict(belly=[(100, 107), (125, 118), (150, 135), (190, 140), (215, 132), (226, 120)],
               throat=[(262, 76), (248, 92), (236, 110)],
               mouth=[(248, 67), (299, 69)]),
    body=dict(rear=(118, 105), front=(222, 110), step=3, w=(0.62, 1.0), walls=("belly",), up=8, down=10),
    neck=dict(pts=[(222, 110), (236, 88), (250, 64)], step=2.5, w=(0.8, 0.5), walls=("mouth", "throat", "belly"),
              up=5, down=5),
    head=dict(axis=((250, 62), (297, 64)), w=(6, 3), up=6, down=1.5),
    jaw=dict(axis=((258, 68), (294, 71)), w=(4.5, 2), up=1, down=2),
    tail=dict(pts=[(118, 104), (95, 99), (72, 95), (48, 96), (16, 99)], step=3,
              w=[(0.75, 1.0), (0.72, 1.0), (0.7, 1.0), (0.68, 1.0)], walls=("belly",), up=6, down=6),
    leg=dict(joints=[(160, 125), (150, 152), (138, 178), (136, 196)], x=2.5,
             sizes=[(6, 9, 4, 6), (3.5, 4, 3, 3.5), (3, 3, 2, 2.5)], toe=(5, 3, 2)),
    arm=dict(joints=[(205, 125), (208, 140), (218, 148)], x=4.0, sizes=[(2, 2.5, 2, 2), (2, 2, 1.5, 2)],
             claws=(2, 4), palm=(2, 1, 2)),
    feathers=dict(skirt=dict(lens=(2, 3, 2, 3, 2)), vanes=dict(grow=(0.3, 0.15))),
    teeth_cubes=dict(every=3, size=(1, 1, 1), lower=False, z_from=4),
    paint=dict(feathered=["torso", "neck", "tail", "thigh"], eye=(266, 53), eye_r=1.0, nostril=(293, 60),
               iris=(232, 170, 40), teeth=False),
)


def compsognathus():
    return theropod("compsognathus", COMPY)


def _micro_extras(S):
    # hind wings: long flight feathers on the shins (four-winged dromaeosaur), pale-barred
    S.bone("l_hindwing", "l_shin", S.abs["l_shin"]["P"], S.abs["l_shin"]["phi"], S.abs["l_shin"]["x"])
    L = 14
    for k, (zz, ln) in enumerate([(-4, 8), (-2, 10), (0, 11), (2, 10)]):
        plate(S, "l_hindwing", 1.2 + 0.3 * (k % 2), -ln - 2, zz - 1, 1, ln, 2, "remex", tag="hw")
    # primaries on the hand
    S.bone("l_primaries", "l_hand", S.abs["l_hand"]["P"], S.abs["l_hand"]["phi"], S.abs["l_hand"]["x"])
    for k, (zz, ln) in enumerate([(-3, 9), (-1, 11), (1, 12)]):
        plate(S, "l_primaries", 0.8, -ln, zz - 1, 1, ln, 2, "remex", tag="pr")


MICRO = dict(
    target_h=0.3, shadow=0.35, x0=185, ground=200, k=0.30,
    walls=dict(belly=[(140, 112), (165, 128), (200, 140), (235, 136), (256, 120)],
               throat=[(300, 80), (288, 96), (272, 112)],
               mouth=[(280, 64), (312, 66)]),
    body=dict(rear=(178, 100), front=(254, 92), step=3, w=(0.58, 1.0), walls=("belly",), up=10, down=12),
    neck=dict(pts=[(254, 92), (267, 76), (280, 60)], step=2.5, w=(0.75, 0.5), walls=("mouth", "throat", "belly"),
              up=6, down=6),
    head=dict(axis=((280, 58), (310, 64)), w=(7, 4), up=6, down=1.5),
    jaw=dict(axis=((286, 66), (308, 68)), w=(5, 3), up=1, down=2),
    tail=dict(pts=[(178, 100), (150, 98), (118, 92), (82, 96), (36, 108)], step=3,
              w=[(0.55, 1.0), (0.45, 1.0), (0.38, 1.0), (0.32, 1.0)], walls=("belly",), up=8, down=9),
    leg=dict(joints=[(192, 125), (180, 150), (173, 178), (172, 197)], x=3.0,
             sizes=[(6, 9, 4, 6), (3.5, 4, 3, 3.5), (3, 3, 2, 2.5)], toe=(5, 3, 2), sickle=3),
    arm=dict(joints=[(248, 110), (255, 128), (266, 138)], x=4.5, sizes=[(2.5, 3, 2, 2.5), (2, 2.5, 2, 2)],
             claws=(3, 4), palm=(2, 1, 2)),
    feathers=dict(trousers=dict(hw=3.2, lens=(6, 7, 8, 8, 7, 6), front_back=((4.0, 6), (-5.0, 6)), inner=False),
                  wing=dict(at=(255, 128), dir=(-0.72, 0.69),
                            feathers=[(-10, 14), (-8, 17), (-6, 19), (-4, 21), (-2, 22), (0, 22), (2, 21), (4, 19),
                                      (6, 16), (8, 12)],
                            coverts=[(-2.0, 5), (0.0, 6), (2.0, 5)]),
                  skirt=dict(lens=(3, 4, 3, 5, 4, 3)), ruff=dict(n=2, w=4),
                  vanes=dict(grow=(1.0, 0.5), fan=dict(at=-14, plates=[(15, 3), (12, 3), (8, 3)]))),
    extras=_micro_extras,
    teeth_cubes=dict(every=3, size=(1, 1, 1), lower=False, z_from=3),
    paint=dict(feathered=["torso", "neck", "tail", "head", "thigh", "arm"], eye=(295, 55), eye_r=0.9,
               nostril=(306, 60), iris=(232, 180, 50), teeth=False),
)


def microraptor():
    return theropod("microraptor", MICRO)


def _trike_extras(S):
    frill_disk(S, "head", (247, 132), tilt=28, R=18, yc=0.7, top=1.7, thick=2, fold=22, n_knobs=15)
    horn(S, "brow_l", "head", (262, 117), (308, 92), 3.6, widths=(4, 3, 2), out=12)
    horn(S, "brow_r", "head", (262, 117), (308, 92), -3.6, widths=(4, 3, 2), out=-12)
    horn(S, "nose_horn", "head", (293, 146), (299, 132), 0.0, widths=(2, 1))
    horn(S, "cheek_l", "head", (283, 144), (292, 152), 5.0, widths=(2, 1), out=45)
    horn(S, "cheek_r", "head", (283, 144), (292, 152), -5.0, widths=(2, 1), out=-45)
    prof = S.meta["head"]["profile"]
    za, zb, t, bt = prof[-1]
    beak_tip(S, bt - 1, bt + 3, zb - 4, zb + 1, 4, host="head", bone="beak", hook=2)
    S.bone("jaw_beak", "jaw", S.abs["jaw"]["P"], S.abs["jaw"]["phi"])
    jp = S.meta["jaw"]["profile"]
    za, zb, t, bt = jp[-1]
    S.add_cube("jaw_beak", -1.5, bt, zb - 3, 3, t - bt + 1, 3, "beak", tag="jb")


TRIKE = dict(
    target_h=3.0, shadow=1.2, x0=160, ground=207, k=0.33,
    walls=dict(belly=[(70, 126), (90, 140), (110, 152), (126, 170), (150, 186), (190, 184), (215, 176), (236, 164)],
               frillback=[(170, 80), (198, 96), (232, 116)],
               horns=[(236, 112), (262, 118), (300, 130)],
               mouth=[(240, 156), (302, 166)]),
    body=dict(rear=(85, 118), front=(222, 128), step=3, w=(0.82, 2.0), walls=("belly", "frillback"), up=16, down=24),
    neck=dict(pts=[(222, 128), (238, 128)], step=2.5, w=(0.85, 1.0), walls=("frillback", "belly", "mouth"),
              up=9, down=10),
    head=dict(axis=((238, 128), (303, 160)), w=(14, 7), walls=("mouth", "horns"), up=10, down=3, step=3),
    jaw=dict(axis=((246, 158), (298, 169)), w=(10, 5), up=1, down=4.5, walls=()),
    tail=dict(pts=[(85, 118), (64, 121), (45, 127), (28, 135), (11, 148)], step=3,
              w=[(0.75, 1.5), (0.7, 1.0), (0.68, 1.0), (0.66, 1.0)], walls=("belly",), up=12, down=12),
    front=dict(joints=[(214, 150), (214, 178), (215, 200)], x=10.0, sizes=[(9, 12, 8, 10), (8, 9, 7, 8)],
               foot=(9, 3, 10), nails=3),
    rear=dict(joints=[(110, 140), (106, 172), (107, 200)], x=10.0, sizes=[(11, 16, 9, 12), (9, 10, 8, 9)],
              foot=(10, 3, 11), nails=3),
    extras=_trike_extras,
    paint=dict(feathered=[], eye=(258, 133), eye_r=1.0, nostril=(293, 152), iris=(214, 150, 40), teeth=False),
)


def triceratops():
    return quadruped("triceratops", TRIKE)


def _brachio_extras(S):
    dorsal_scutes(S, ["neck_1", "neck_2", "neck_3", "neck_4", "body", "tail_1"], size=(2, 1), every=2)
    prof = S.meta["head"]["profile"]
    za, zb, t, bt = prof[1]
    # arched nasal crest over the eyes (Brachiosaurus)
    S.add_cube("head", -2.5, t - 0.5, za - 1, 5, 2, 6, "head", tag="na")


BRACHIO = dict(
    target_h=12.0, shadow=1.8, x0=162, ground=211, k=0.30,
    walls=dict(belly=[(100, 150), (125, 158), (140, 168), (175, 172), (210, 170), (228, 120)],
               mouth=[(286, 27), (324, 27)]),
    body=dict(rear=(120, 125), front=(216, 114), step=3, w=(0.9, 2.0), walls=("belly",), up=16, down=18),
    neck=dict(pts=[(216, 114), (228, 89), (242, 66), (256, 47), (270, 31), (286, 20)], step=2.5,
              w=[(0.8, 1.0), (0.82, 1.0), (0.84, 1.0), (0.86, 1.0), (0.88, 1.0)], walls=("mouth", "belly"),
              up=6, down=7),
    head=dict(axis=((286, 19), (322, 22)), w=(7, 4), walls=("mouth",), up=7, down=2, step=2.5),
    jaw=dict(axis=((292, 27), (318, 29)), w=(5, 3), up=1, down=2, walls=()),
    tail=dict(pts=[(120, 125), (95, 134), (72, 146), (50, 159), (30, 171), (8, 185)], step=3,
              w=[(0.8, 1.5), (0.78, 1.0), (0.76, 1.0), (0.74, 1.0), (0.72, 1.0)], walls=("belly",), up=10, down=10),
    front=dict(joints=[(200, 140), (198, 176), (198, 206)], x=8.0, sizes=[(9, 11, 8, 9), (8, 9, 7, 8)],
               foot=(9, 3, 9), nails=3),
    rear=dict(joints=[(124, 140), (121, 174), (119, 206)], x=8.0, sizes=[(10, 13, 9, 10), (9, 10, 8, 8)],
              foot=(9, 3, 9), nails=3),
    extras=_brachio_extras,
    paint=dict(feathered=[], eye=(302, 11), eye_r=1.0, nostril=(316, 15), iris=(200, 150, 50), teeth=False),
)


def brachiosaurus():
    return quadruped("brachiosaurus", BRACHIO)


def _stego_extras(S):
    plate_rows(S, ["body"], ["plates_l", "plates_r"], spacing=9, plate_d=8, max_h=24, x_off=1.0)
    plate_rows(S, ["tail_1", "tail_2"], ["plates_l", "plates_r"], spacing=7, plate_d=6, max_h=14, x_off=0.8)
    plate_rows(S, ["neck_1"], ["plates_l", "plates_r"], spacing=6, plate_d=5, max_h=8, x_off=0.8)
    horn(S, "spike_l", "tail_3", (44, 128), (30, 98), 1.5, widths=(2, 2, 1), out=25, holder="spike_l")
    horn(S, "spike_r", "tail_3", (44, 128), (30, 98), -1.5, widths=(2, 2, 1), out=-25, holder="spike_r")
    horn(S, "spike2_l", "tail_3", (34, 133), (18, 112), 1.5, widths=(2, 1, 1), out=35)
    horn(S, "spike2_r", "tail_3", (34, 133), (18, 112), -1.5, widths=(2, 1, 1), out=-35)
    prof = S.meta["head"]["profile"]
    za, zb, t, bt = prof[-1]
    beak_tip(S, bt - 0.5, bt + 2, zb - 3, zb + 0.5, 3, host="head", bone="beak_s", hook=1)


STEGO = dict(
    target_h=4.0, shadow=1.1, x0=185, ground=203, k=0.30,
    walls=dict(belly=[(96, 133), (125, 150), (150, 160), (190, 162), (215, 158), (250, 150), (262, 144)],
               back=[(40, 128), (60, 112), (90, 105), (120, 98), (160, 95), (200, 98), (235, 106), (255, 114),
                     (268, 118)],
               mouth=[(263, 138), (312, 141)]),
    body=dict(rear=(112, 126), front=(252, 128), step=3, w=(0.9, 2.0), walls=("belly", "back"), up=14, down=16),
    neck=dict(pts=[(252, 128), (259, 126), (266, 127)], step=2.5, w=(0.85, 1.0), walls=("mouth", "back", "belly"),
              up=6, down=7),
    head=dict(axis=((265, 128), (311, 137)), w=(7, 4), walls=("mouth",), up=6, down=2, step=2.5),
    jaw=dict(axis=((270, 139), (306, 143)), w=(5, 3), up=1, down=2, walls=()),
    tail=dict(pts=[(112, 126), (85, 121), (55, 126), (14, 141)], step=3,
              w=[(0.85, 1.5), (0.8, 1.0), (0.75, 1.0)], walls=("belly", "back"), up=10, down=10),
    front=dict(joints=[(225, 148), (222, 176), (222, 200)], x=7.0, sizes=[(7, 9, 6, 7), (6, 7, 6, 6)],
               foot=(7, 3, 7), nails=3),
    rear=dict(joints=[(150, 128), (148, 165), (147, 200)], x=7.0, sizes=[(11, 15, 9, 11), (8, 9, 7, 8)],
              foot=(9, 3, 9), nails=3),
    extras=_stego_extras,
    paint=dict(feathered=[], eye=(281, 128), eye_r=0.8, nostril=(306, 134), iris=(214, 150, 40), teeth=False),
)


def stegosaurus():
    return quadruped("stegosaurus", STEGO)


def _ankylo_extras(S):
    from sculptor import pitch_of
    q0, q1 = S.D((66, 112)), S.D((17, 110))
    L = float(np.hypot(*(q1 - q0)))
    S.bone("club", "tail_4", q0, pitch_of((q0 - q1) / L))
    S.slice_bone("club", -L - 0.5, 1.0, 3, lambda t, h: 0.95 * h + 1.0, "club", walls=(), max_up=10, max_down=10,
                 band_kw=dict(top_in=0.22, bot_in=0.2))
    armor_knobs(S, "body", "armor", every=2, across=(-0.38, -0.13, 0.13, 0.38), size=(2, 1, 2))
    armor_knobs(S, "tail_1", "armor_tail", every=2, across=(-0.25, 0.25), size=(2, 1, 2))
    armor_knobs(S, "club", "club_knobs", every=2, across=(-0.3, 0.0, 0.3), size=(2, 1, 2))
    side_spikes(S, "body", every=2, frac=0.22, size=(2, 2, 3))
    side_spikes(S, "tail_2", names=("tail_side_l", "tail_side_r"), every=1, frac=0.5, size=(2, 1, 2))
    horn(S, "headhorn_l", "head", (283, 96), (276, 86), 4.0, widths=(3, 2), out=25)
    horn(S, "headhorn_r", "head", (283, 96), (276, 86), -4.0, widths=(3, 2), out=-25)
    prof = S.meta["head"]["profile"]
    za, zb, t, bt = prof[-1]
    beak_tip(S, bt - 0.5, bt + 2, zb - 3, zb + 0.5, 4, host="head", bone="beak_a", hook=1)


ANKYLO = dict(
    target_h=1.7, shadow=1.1, x0=191, ground=200, k=0.30,
    walls=dict(belly=[(110, 140), (140, 152), (180, 160), (230, 160), (258, 154), (266, 150)],
               mouth=[(266, 136), (326, 146)]),
    body=dict(rear=(126, 114), front=(260, 112), step=3, w=(1.25, 2.0), walls=("belly",), up=16, down=16,
              band_kw=dict(top_in=0.2, bot_in=0.12, top_frac=0.26)),
    neck=dict(pts=[(260, 112), (268, 116)], step=2.5, w=(1.0, 1.0), walls=("mouth", "belly"), up=8, down=9),
    head=dict(axis=((268, 116), (325, 138)), w=(13, 8), walls=("mouth",), up=10, down=2, step=3),
    jaw=dict(axis=((276, 139), (318, 148)), w=(9, 5), up=1, down=2.5, walls=()),
    tail=dict(pts=[(126, 114), (106, 117), (90, 118), (76, 116), (66, 112)], step=3,
              w=[(1.0, 1.5), (0.95, 1.0), (0.9, 1.0), (0.85, 1.0)], walls=("belly",), up=8, down=8),
    front=dict(joints=[(225, 140), (225, 170), (226, 197)], x=11.0, sizes=[(9, 11, 8, 9), (8, 9, 8, 8)],
               foot=(9, 3, 9), nails=3),
    rear=dict(joints=[(157, 140), (157, 170), (157, 197)], x=11.0, sizes=[(10, 12, 9, 10), (9, 10, 8, 9)],
              foot=(10, 3, 10), nails=3),
    extras=_ankylo_extras,
    paint=dict(feathered=[], eye=(298, 116), eye_r=0.8, nostril=(320, 132), iris=(214, 150, 40), teeth=False),
)


def ankylosaurus():
    return quadruped("ankylosaurus", ANKYLO)


def _para_extras(S):
    # hollow tube crest swept back from the skull over the neck: stepped boxes in a world-aligned bone
    B = S.D((280, 52))
    pa = S.abs["head"]
    S.bone("crest", "head", B, 0.0, 0.0)
    segs = [((262, 282), (43, 60)), ((246, 264), (37, 50)), ((232, 248), (35, 46)), ((225, 234), (37, 45))]
    for (x0, x1), (y0, y1) in segs:
        z0, z1 = (x0 - S.x0) * S.k - B[0], (x1 - S.x0) * S.k - B[0]
        ya, yb = (S.ground - y1) * S.k - B[1], (S.ground - y0) * S.k - B[1]
        c = S.add_cube("crest", -1.5, ya, z0, 3, max(1, yb - ya), max(1, z1 - z0), "crest", tag="pc")
        if c is not None:
            c.tip = "up"
    dorsal_plate(S, "body", "back_frill", width=1, max_h=3, role="frill")
    dorsal_plate(S, "tail_1", "tail_frill", width=1, max_h=3, role="frill")
    prof = S.meta["head"]["profile"]
    za, zb, t, bt = prof[-1]
    beak_tip(S, bt - 0.5, bt + 2, zb - 4, zb + 0.5, 6, host="head", bone="bill", hook=0)


PARA = dict(
    target_h=3.6, shadow=1.2, x0=150, ground=196, k=0.32,
    walls=dict(belly=[(98, 104), (122, 122), (160, 140), (196, 135), (232, 126)],
               crestwall=[(228, 48), (262, 56), (282, 58)],
               mouth=[(258, 79), (305, 77)]),
    body=dict(rear=(120, 92), front=(238, 84), step=3, w=(0.85, 2.0), walls=("belly",), up=14, down=16),
    neck=dict(pts=[(236, 94), (247, 83), (258, 71)], step=2.5, w=(0.85, 1.0), walls=("mouth", "belly", "crestwall"),
              up=8, down=9),
    head=dict(axis=((258, 70), (304, 72)), w=(8, 6), walls=("mouth", "crestwall"), up=8, down=2, step=2.5),
    jaw=dict(axis=((266, 80), (300, 80)), w=(6, 5), up=1, down=3, walls=()),
    tail=dict(pts=[(120, 90), (95, 83), (75, 90), (50, 101), (14, 126)], step=3,
              w=[(0.8, 1.5), (0.76, 1.0), (0.72, 1.0), (0.7, 1.0)], walls=("belly",), up=10, down=10),
    front=dict(joints=[(214, 118), (219, 140), (227, 158)], x=7.0, sizes=[(5, 6, 4, 5), (4, 5, 4, 4)],
               foot=(4, 3, 4), nails=2, grounded=False),
    rear=dict(joints=[(140, 122), (128, 158), (121, 192)], x=7.0, sizes=[(11, 15, 8, 11), (7, 8, 6, 7)],
              foot=(8, 3, 9), nails=3),
    extras=_para_extras,
    paint=dict(feathered=[], eye=(283, 58), eye_r=0.9, nostril=(298, 70), iris=(214, 150, 40), teeth=False),
)


def parasaurolophus():
    return quadruped("parasaurolophus", PARA)


def _wing(S, side, shoulder, f1, L1, f2, L2, chord1, chord2, x0):
    """pterosaur wing (one side) in its rest pose: arm bone wing_<side>_1 along f1 (body frame is world-aligned),
    wing finger wing_<side>_2 along f2; the membrane is a stepped plate behind each bone, its chord shrinking
    toward the tip (chord1 -> chord2, design px); leading-edge bones are 2 px thick"""
    import math
    sx = 1 if side == "l" else -1
    n1, n2 = f"wing_{side}_1", f"wing_{side}_2"
    P = S.D(shoulder)
    rx1, rz1 = spike_rot((sx * f1[0], f1[1], f1[2]))
    S.m.add(n1, "body", (sx * x0, round(P[1] - S.abs["body"]["P"][1], 4), round(P[0] - S.abs["body"]["P"][0], 4)),
            (round(rx1, 3), 0.0, round(rz1, 3)), [])
    S.abs[n1] = dict(P=P.copy(), x=sx * x0, phi=0.0)
    # wing finger: world direction f2 expressed in the arm's frame -> its own rotation, pivot at the arm tip
    S.m.add(n2, n1, (0.0, -L1, 0.0), (0.0, 0.0, 0.0), [])
    R1, _ = S.m.world(n1)
    fm = np.array([sx * f2[0], -f2[1], -f2[2]])                       # model space (y down, z back)
    fm = fm / np.linalg.norm(fm)
    loc = R1.T @ fm                                                   # in the arm's frame
    rx2, rz2 = spike_rot((loc[0], -loc[1], -loc[2]))
    S.m.parts[n2].rot = (round(rx2, 3), 0.0, round(rz2, 3))
    S.abs[n2] = dict(P=P.copy(), x=sx * x0, phi=0.0)
    for bone, L, c0, c1, nseg in ((n1, L1, chord1, (chord1 + chord2) / 2 + 2, 4), (n2, L2, (chord1 + chord2) / 2, chord2, 6)):
        R, _ = S.m.world(bone)
        back = R.T @ np.array([0.0, 0.25, 1.0])                       # backward-down (model space) in the bone frame
        zs = 1 if back[2] >= 0 else -1                                # which local z side is "behind" the bone
        S.add_cube(bone, -1, -L, -1, 2, L + 0.5, 2, "wing_bone", tag="wb")
        for k in range(nseg):
            y0 = -L * (k + 1) / nseg
            y1 = -L * k / nseg
            ch = max(1, int(round(c0 + (c1 - c0) * (k + 0.5) / nseg)))
            # back[2] is the model-space (z backward) component: behind the bone = intuitive -z when it is > 0
            z_start = (-1.0 - ch) if zs > 0 else 1.0
            S.add_cube(bone, -0.5, y0, z_start, 1, y1 - y0 + 0.3, ch, "wing_membrane", tag="wm")


def pteranodon():
    sp = "pteranodon"
    S = Sculptor(sp, 1.8, 0.7, k=0.30, x0=160, ground=197, mask=load_mask(sp))
    S.natural = NATURAL_SPECIES is None or sp in NATURAL_SPECIES
    S.wall("bodytop", [(110, 92), (150, 84), (215, 88)])
    S.wall("bodybot", [(110, 124), (150, 132), (215, 118)])
    S.wall("mouth", [(228, 104), (262, 116), (302, 131)])
    S.wall("crest", [(205, 90), (232, 88)])
    # body (root, world aligned like the old rig) and the short tail
    Pr, Pf = S.D((118, 108)), S.D((214, 100))
    L = float(np.hypot(*(Pf - Pr)))
    S.bone("body", None, (Pr + Pf) / 2, pitch_of((Pf - Pr) / L))
    S.slice_bone("body", -L / 2 - 1, L / 2 + 1, 3, lambda t, h: 1.0 * h + 1.0, "torso", walls=("bodytop", "bodybot"),
                 max_up=8, max_down=8)
    q0, q1 = S.D((214, 98)), S.D((228, 91))
    Ln = float(np.hypot(*(q1 - q0)))
    S.bone("neck", "body", q0, pitch_of((q1 - q0) / Ln))
    S.slice_bone("neck", -1.0, Ln + 0.5, 2.5, lambda t, h: 0.8 * h + 0.5, "neck", walls=("mouth", "crest", "bodytop"),
                 max_up=3.5, max_down=3.5)
    spine_head(S, dict(axis=((228, 92), (303, 128)), w=(5, 2), walls=("mouth", "crest"), up=5, down=1.5, step=3),
               dict(axis=((232, 108), (299, 148)), w=(3, 1), up=0.8, down=2, walls=()), "neck")
    S.bone("crest", "head", S.D((226, 90)), 0.0, 0.0)
    for (x0, x1), (y0, y1) in (((212, 228), (82, 92)), ((200, 214), (76, 86)), ((190, 202), (70, 79))):
        B = S.abs["crest"]["P"]
        z0, z1 = (x0 - S.x0) * S.k - B[0], (x1 - S.x0) * S.k - B[0]
        ya, yb = (S.ground - y1) * S.k - B[1], (S.ground - y0) * S.k - B[1]
        c = S.add_cube("crest", -0.5, ya, z0, 1, max(1, yb - ya), max(1, z1 - z0), "crest", tag="pc")
        if c is not None:
            c.tip = "up"
    qt0, qt1 = S.D((118, 108)), S.D((100, 114))
    Lt = float(np.hypot(*(qt1 - qt0)))
    S.bone("tail", "body", qt0, pitch_of((qt0 - qt1) / Lt))
    S.add_cube("tail", -1, -1, -Lt, 2, 2, Lt + 1, "tail", tag="tl")
    # legs: thin, from the hip to the ground, a small foot
    for side, sx in (("l", 1), ("r", -1)):
        H, A = S.D((152, 128)), S.D((151, 194))
        d = A - H
        Ll = float(np.hypot(*d))
        S.bone(f"{side}_leg", "body", H, pitch_down(d / Ll), sx * 3.0)
        S.add_cube(f"{side}_leg", -1, -Ll * 0.45, -1.5, 2, Ll * 0.45 + 1, 3, "thigh", tag="lt")
        S.add_cube(f"{side}_leg", -0.5, -Ll, -0.5, 1, Ll * 0.55 + 0.5, 1, "shin", tag="lg")
        S.bone(f"{side}_leg_foot", f"{side}_leg", A, 0.0, sx * 3.0)
        S.add_cube(f"{side}_leg_foot", -1.5, -1, -1, 3, 1, 4, "toe", tag="lf")
        S.add_cube(f"{side}_leg_foot", -1.0, -1, 3, 2, 1, 1, "claw", tag="lc")
    # wings: spread for flight (the ground animations fold them, see geckolib_export.wing_fold)
    for side in ("l", "r"):
        _wing(S, side, (196, 96), f1=(24, 6, 1), L1=22, f2=(30, 3, -7), L2=32, chord1=16, chord2=3, x0=3.5)
    S.m.spec16 = dict(feathered=["torso", "neck"], eye=tuple(float(v) for v in S.D((241, 94))), eye_r=0.8,
                      nostril=None, iris=(220, 150, 40), teeth=False, mouth_z0=float(S.D((232, 108))[0]))
    ensure(S, REQUIRED.get(sp, []))
    m = S.finish()
    # standing height (wings folded on the ground) sets the size: body, head, crest and legs only
    top = -1e9
    for n in m.order:
        if n.startswith("wing_"):
            continue
        for c in m.parts[n].cubes:
            for q in m.cube_corners(n, c).values():
                top = max(top, -q[1])
    m.height_ref = top
    return m


ALL16 = {"velociraptor": velociraptor, "deinonychus": deinonychus, "gallimimus": gallimimus,
         "dilophosaurus": dilophosaurus, "tyrannosaurus": tyrannosaurus, "spinosaurus": spinosaurus,
         "carnotaurus": carnotaurus, "triceratops": triceratops, "brachiosaurus": brachiosaurus,
         "stegosaurus": stegosaurus, "ankylosaurus": ankylosaurus, "parasaurolophus": parasaurolophus,
         "pteranodon": pteranodon, "pachycephalosaurus": pachycephalosaurus,
         "compsognathus": compsognathus, "microraptor": microraptor}
