"""InGen Genes - Blockbench-style T. rex (TEST ONLY, the mod does not use it).

The 2.0.17 T. rex is a few big boxes per bone. Here every part is built the way Blockbench artists build voxel
animals: each section is a "rounded box" of 2-3 overlapping cubes (wide core, tall core, corner step) so the
cross-section steps 1 px at the edges instead of being a hard square; the body is cut in 6 sections, the tail in
10, the head in 5 + brows, cheeks, nostrils, teeth; thigh / calf / metatarsus / 3 toes with claws.
Every number was read on the new sheet (references/tyrannosaurus/sheet17/panel.png, side view):
design Z = (panel_x - 200) * 0.40 forward, Y = (184 - panel_y) * 0.40 up, ground at Y = 0.
No two outer faces are coplanar (ends offset 0.25 / 0.5 px), so nothing z-fights in game.
Bone names and parents are the 2.0.14 ones (head / neck_1 / neck_2 / jaw / tail_1..4 / l_thigh ...), so the
generated animations and DinoGeoModel would work unchanged."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
from sculptor import Sculptor, pitch_of, pitch_down     # noqa: E402
import species16 as S16                                 # noqa: E402

K, X0, G0 = 0.40, 200.0, 184.0


def D(x, y):
    """panel pixel -> design (Z, Y)"""
    return np.array([(x - X0) * K, (G0 - y) * K])


def rbox(S, bone, x0, y0, z0, w, h, d, role, b=None, axis="z", tag=None):
    """rounded voxel box: the edges parallel to `axis` are stepped by 1 px (b=1) or 2 x 1 px (b=2)."""
    w, h, d = int(round(w)), int(round(h)), int(round(d))
    tag = tag or role[:2]
    if b is None:
        side = min(w, h) if axis == "z" else min(w, d)
        b = 2 if side >= 9 else (1 if side >= 4 else 0)
    if b == 0:
        return S.add_cube(bone, x0, y0, z0, w, h, d, role, tag=tag)
    if axis == "z":
        S.add_cube(bone, x0, y0 + b, z0, w, h - 2 * b, d, role, tag=tag)
        S.add_cube(bone, x0 + b, y0, z0 + 0.5, w - 2 * b, h, d, role, tag=tag)
        if b >= 2:
            S.add_cube(bone, x0 + b / 2, y0 + b / 2, z0 + 0.25, w - b, h - b, d, role, tag=tag)
    else:                                   # long axis y (limbs)
        S.add_cube(bone, x0, y0, z0 + b, w, h, d - 2 * b, role, tag=tag)
        S.add_cube(bone, x0 + b, y0 + 0.5, z0, w - 2 * b, h, d, role, tag=tag)
        if b >= 2:
            S.add_cube(bone, x0 + b / 2, y0 + 0.25, z0 + b / 2, w - b, h, d - b, role, tag=tag)


def sec(S, bone, z0, z1, yb, yt, w, role, b=None, xc=0.0, tag=None):
    """section along the bone's z: lengths z0..z1, bottom yb, top yt, width w, centred on xc"""
    w = int(round(w))
    return rbox(S, bone, xc - w / 2.0, yb, z0, w, yt - yb, z1 - z0, role, b=b, axis="z", tag=tag)


def limb_sec(S, bone, y_top, y_bot, z0, z1, w, role, b=None, xc=0.0, tag=None):
    """section of a hanging limb (long axis = local -y)"""
    w = int(round(w))
    return rbox(S, bone, xc - w / 2.0, y_bot, z0, w, y_top - y_bot, z1 - z0, role, b=b, axis="y", tag=tag)


def chain_bone(S, name, parent, a, b, forward=True, x=0.0):
    """bone at a; local +z along a->b (forward=True) or b->a (tail: +z points back to the body)"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) if forward else (a - b)
    S.bone(name, parent, a, pitch_of(d / np.linalg.norm(d)), x)
    return float(np.linalg.norm(b - a))


def tyrannosaurus_bb():
    sp = "tyrannosaurus"
    S = Sculptor(sp, 4.0, 1.5, k=1.0, x0=0.0, ground=0.0, mask=np.zeros((2, 2), bool))
    S.natural = True

    # ------------------------------------------------------------------ body (pivot at the hips, level)
    BP = np.array([-16.0, 44.0])
    S.bone("body", None, BP, 0.0)
    # (Z0, Z1, Ybottom, Ytop, width) read on the sheet: back nearly level, deepest under the chest
    body = [(-31, -24, 33.0, 49.5, 16), (-24, -16, 31.5, 51.5, 21), (-16, -7, 30.0, 53.5, 24),
            (-7, 3, 29.0, 54.0, 25), (3, 11, 29.5, 54.0, 24), (11, 17, 32.5, 55.0, 20)]
    for z0, z1, yb, yt, w in body:
        sec(S, "body", z0 - BP[0], z1 - BP[0], yb - BP[1], yt - BP[1], w, "torso", tag="tb")
    # spine ridge: low scutes along the back
    for z in np.arange(-28.0, 15.0, 3.0):
        top = max(yt for z0, z1, yb, yt, w in body if z0 <= z < z1)
        S.add_cube("body", -1.0, top - BP[1] - 0.6, z - BP[0], 2, 1, 2, "scute", tag="bs")
    # shoulder / pectoral bulges where the little arms attach
    for sx in (1, -1):
        S.add_cube("body", sx * 12.0 - (0 if sx > 0 else 1.6), 33.5 - BP[1], 4.5 - BP[0], 2, 10, 8, "torso", tag="bp")

    # ------------------------------------------------------------------ tail (4 bones, 10 sections)
    J = [np.array(p) for p in ((-29.0, 41.0), (-43.0, 39.0), (-55.0, 36.0), (-65.0, 31.5), (-75.5, 23.0))]
    secs = [[(0, 7, 16, 13), (7, 14.2, 13, 11)],
            [(0, 6, 11, 9), (6, 12.5, 9, 8)],
            [(0, 6, 8, 6), (6, 11, 7, 5)],
            [(0, 5, 5, 4), (5, 9, 4, 3), (9, 13.5, 2, 2)]]
    parent = "body"
    for i in range(4):
        name = f"tail_{i + 1}"
        chain_bone(S, name, parent, J[i], J[i + 1], forward=False)
        for k, (a, b, h, w) in enumerate(secs[i]):
            a0 = a - (1.5 if k == 0 else 0.0)          # first section overlaps the joint: no gap when it bends
            sec(S, name, -b, -a0, -h / 2.0, h / 2.0, w, "tail", tag="tl")
        L = secs[i][-1][1]
        for z in np.arange(1.5, L - 1.0, 3.0):          # scutes continue on tail_1 / tail_2
            if i < 2:
                h0 = max(h for a, b, h, w in secs[i] if a <= z < b + 0.01)
                S.add_cube(name, -1.0, h0 / 2.0 - 0.6, -z - 2, 2, 1, 2, "scute", tag="ts")
        parent = name

    # ------------------------------------------------------------------ neck (short, thick, rising)
    N0, N1, HP = np.array([11.0, 45.0]), np.array([16.5, 50.5]), np.array([21.0, 53.5])
    chain_bone(S, "neck_1", "body", N0, N1)
    sec(S, "neck_1", -3.0, 6.0, -8.5, 8.5, 17, "neck", tag="n1")
    sec(S, "neck_1", 2.0, 8.0, -8.0, 7.0, 15, "neck", b=1, tag="n1")
    chain_bone(S, "neck_2", "neck_1", N1, HP)
    sec(S, "neck_2", -2.0, 5.0, -7.5, 7.0, 15, "neck", tag="n2")
    S.add_cube("neck_2", -1.0, 6.4, -1.0, 2, 1, 2, "scute", tag="ns")

    # ------------------------------------------------------------------ head (boxy skull, wide at the back)
    S.bone("head", "neck_2", HP, 0.0)
    hz, hy = HP

    def H(z0, z1, yb, yt, w, role="head", b=1, xc=0.0, tag="hd"):
        return sec(S, "head", z0 - hz, z1 - hz, yb - hy, yt - hy, w, role, b=b, xc=xc, tag=tag)
    skull = [(17.5, 26.0, 49.5, 62.0, 16), (26.0, 33.0, 49.0, 62.0, 15), (33.0, 38.5, 48.5, 61.5, 13),
             (38.5, 43.0, 48.0, 58.0, 11), (43.0, 47.0, 47.5, 56.5, 10)]
    for z0, z1, yb, yt, w in skull:
        H(z0, z1, yb, yt, w)
    # cheeks (jugal flare) and the rear corners of the skull
    H(19.5, 29.5, 49.8, 55.2, 18, b=0, tag="hc")
    # brow horns (lacrimal) and the boss over the eye (postorbital)
    for sx in (1, -1):
        S.add_cube("head", sx * 5.0 - 1.5, 61.7 - hy, 22.0 - hz, 3, 1, 6, "head", tag="hb")
        S.add_cube("head", sx * 5.0 - 1.0, 62.3 - hy, 23.0 - hz, 2, 1, 3, "head", tag="hb")
        S.add_cube("head", sx * 7.6 - 0.5, 58.6 - hy, 28.0 - hz, 1, 2, 3, "head", tag="hp")
        S.add_cube("head", sx * 5.6 - 0.5, 54.0 - hy, 43.6 - hz, 1, 1, 2, "head", tag="hn")   # nostril rim
    # palate (red, seen when the mouth is open) and the upper teeth, bigger in the middle of the row
    H(24.0, 46.0, 48.0, 49.0, 8, role="mouth", b=0, tag="hm")
    for z in np.arange(27.0, 46.0, 2.0):
        w_here = max(w for z0, z1, yb, yt, w in skull if z0 <= z < z1)
        yb_here = min(yb for z0, z1, yb, yt, w in skull if z0 <= z < z1)
        h = 3 if 31 <= z <= 40 else 2
        for sx in (1, -1):
            S.add_cube("head", sx * (w_here / 2.0 - 1.1) - 0.5, yb_here - h + 0.4 - hy, z - hz, 1, h, 1, "tooth",
                       tag="tu")
    for x in (-1.5, 0.5):
        S.add_cube("head", x, 47.5 - 2 + 0.4 - hy, 45.6 - hz, 1, 2, 1, "tooth", tag="tu")

    # ------------------------------------------------------------------ lower jaw (hinge under the eye, ajar)
    JH = np.array([22.0, 50.3])
    S.bone("jaw", "head", JH, 9.0)
    for z0, z1, h, w in ((-2.5, 9.0, 8, 15), (9.0, 17.0, 7, 12), (17.0, 25.5, 6, 10)):
        sec(S, "jaw", z0, z1, -h, 0.0, w, "jaw", b=1, tag="jw")
    sec(S, "jaw", 2.0, 24.0, -0.6, 0.6, 7, "mouth", b=0, tag="jm")          # tongue / mouth floor
    for z in np.arange(8.0, 25.0, 2.0):
        w_here = 12 if z < 17 else 10
        h = 2
        for sx in (1, -1):
            S.add_cube("jaw", sx * (w_here / 2.0 - 1.1) - 0.5, -0.4, z, 1, h, 1, "tooth", tag="tj")
    # throat skin from the back of the jaw to the neck
    S.add_cube("jaw", -6.0, -9.0, -4.0, 12, 3, 7, "jaw", tag="jt")

    # ------------------------------------------------------------------ arms (tiny, two fingers)
    SH, EL, WR = np.array([9.0, 38.0]), np.array([8.0, 30.0]), np.array([12.5, 26.0])
    xa = 10.0
    d = EL - SH
    S.bone("l_arm", "body", SH, pitch_down(d / np.linalg.norm(d)), xa)
    limb_sec(S, "l_arm", 1.5, -float(np.linalg.norm(d)) - 0.5, -2.0, 2.0, 3, "arm", b=1, tag="la")
    d = WR - EL
    S.bone("l_forearm", "l_arm", EL, pitch_down(d / np.linalg.norm(d)), xa)
    S.add_cube("l_forearm", -1.0, -float(np.linalg.norm(d)) - 0.5, -1.25, 2, 7, 3, "arm", tag="lf")
    S.bone("l_hand", "l_forearm", WR, -10.0, xa)
    S.add_cube("l_hand", -1.0, -2.0, -1.0, 2, 2, 3, "arm", tag="lh")
    for xo in (-1.0, 0.2):
        S.add_cube("l_hand", xo, -4.0, 1.0, 1, 3, 1, "claw", tag="lc")

    # ------------------------------------------------------------------ legs (drumstick thigh, calf, long foot)
    HIP, KNEE, ANK, TOE = (np.array(p) for p in ((-17.0, 42.0), (-13.0, 23.0), (-20.0, 8.0), (-13.5, 2.5)))
    xl = 9.5
    d = KNEE - HIP
    S.bone("l_thigh", None, HIP, pitch_down(d / np.linalg.norm(d)), xl)
    Lt = float(np.linalg.norm(d))
    limb_sec(S, "l_thigh", 5.0, -8.0, -9.0, 9.0, 11, "thigh", tag="th")         # big muscle mass (drumstick)
    limb_sec(S, "l_thigh", -8.0, -14.0, -7.5, 6.5, 10, "thigh", tag="th")
    limb_sec(S, "l_thigh", -14.0, -Lt - 1.0, -5.0, 4.0, 9, "thigh", tag="th")    # knee
    d = ANK - KNEE
    S.bone("l_shin", "l_thigh", KNEE, pitch_down(d / np.linalg.norm(d)), xl)
    Ls = float(np.linalg.norm(d))
    limb_sec(S, "l_shin", 1.0, -8.5, -4.5, 4.5, 8, "shin", tag="sh")
    limb_sec(S, "l_shin", -1.0, -8.0, -7.0, -3.5, 7, "shin", b=1, tag="sc")     # calf muscle at the back
    limb_sec(S, "l_shin", -8.5, -Ls - 0.5, -3.0, 3.0, 7, "shin", b=1, tag="sh")
    d = TOE - ANK
    S.bone("l_foot", "l_shin", ANK, pitch_down(d / np.linalg.norm(d)), xl)
    Lf = float(np.linalg.norm(d))
    limb_sec(S, "l_foot", 1.0, -Lf - 0.5, -3.0, 3.0, 7, "foot", b=1, tag="ft")
    S.add_cube("l_foot", -4.4, -Lf + 1.0, -4.1, 1, 2, 2, "toe", tag="fd")         # dewclaw (hallux), inner side
    S.bone("l_toe", "l_foot", TOE, 0.0, xl)
    S.add_cube("l_toe", -2.0, -2.5, -3.0, 4, 3, 10, "toe", tag="tm")            # middle toe
    S.add_cube("l_toe", 2.2, -2.5, -3.0, 3, 2, 8, "toe", tag="ti")              # outer toe
    S.add_cube("l_toe", -5.2, -2.5, -3.0, 3, 2, 8, "toe", tag="ti")             # inner toe
    S.bone("l_claw", "l_toe", TOE + np.array([7.0, 0.0]), 0.0, xl)
    S.add_cube("l_claw", -1.5, -2.5, 0.0, 3, 2, 2, "claw", tag="cm")
    S.add_cube("l_claw", -0.5, -2.5, 2.0, 1, 1, 1, "claw", tag="cm")
    S.add_cube("l_claw", 2.7, -2.5, -2.0, 2, 1, 2, "claw", tag="ci")
    S.add_cube("l_claw", -4.7, -2.5, -2.0, 2, 1, 2, "claw", tag="ci")

    eye = (30.4, 57.6)
    S.m.spec16 = dict(feathered=[], eye=eye, eye_r=1.2, nostril=(45.0, 54.8), iris=(236, 160, 30), teeth=False,
                      mouth_z0=float(JH[0]))
    S16.mirror_left(S)
    S16.ensure(S, S16.REQUIRED.get(sp, []))
    return S.finish()


if __name__ == "__main__":
    m = tyrannosaurus_bb().finalize()
    n = sum(len(m.parts[b].cubes) for b in m.order)
    print("bones", len(m.order), "cubes", n, "tex", m.tex_w, m.tex_h, "h", round(m.height_ref, 2), m.bounds())
