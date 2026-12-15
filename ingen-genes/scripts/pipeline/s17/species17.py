"""InGen Genes 2.0.17 - model overrides measured on the new reference sheet ("Ficha de Referencia: Dinossauros
Voxel", references/<sp>/sheet17).

Only plain cubes on bones (box UV), every 2.0.14 bone name kept (s16.species16.REQUIRED); new bones are allowed. Coordinates here are DESIGN pixels: Z forward, Y up, ground at Y = 0, x lateral (+ = left).

pteranodon17: the 2.0.16 sculpt read the old sheet; the new one shows a compact, high-shouldered body, a long
straight beak about as long as the animal is tall, a big backward crest, a short thick neck and long legs with a
real knee. The wings rest spread (flight); on the ground they fold UP and back over the shoulders (front / back
views of the sheet), solved here as explicit bone frames instead of the 2.0.14 grid search."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
from sculptor import Sculptor, pitch_of, pitch_down          # noqa: E402
import species16 as S16                                    # noqa: E402
from model_dsl import Model                                # noqa: E402


# ----------------------------------------------------------------------------------- frame helpers
def to_model(v):
    """intuitive (x lateral, y up, z forward) -> model space (x, y down, z back)"""
    return np.array([v[0], -v[1], -v[2]], float)


def frame(d, c):
    """model-space rotation whose local +y (model) runs along direction d and local +z along c (both intuitive;
    c is made orthogonal to d). In bone-local intuitive terms: the bone extends along -y, the chord along -z."""
    y = to_model(d)
    y /= np.linalg.norm(y)
    z = to_model(c)
    z -= y * (z @ y)
    z /= np.linalg.norm(z)
    x = np.cross(y, z)
    return np.stack([x, y, z], 1)


def euler_zyx(M):
    """inverse of Model._rot (R = Rz Ry Rx), degrees"""
    ry = math.asin(max(-1.0, min(1.0, -M[2, 0])))
    rx = math.atan2(M[2, 1], M[2, 2])
    rz = math.atan2(M[1, 0], M[0, 0])
    return tuple(math.degrees(a) for a in (rx, ry, rz))


def wrap(a):
    return (a + 180.0) % 360.0 - 180.0


def add_frame_bone(m, name, parent, P, Rw, cubes=()):
    """bone with world pivot P = (x, Z, Y) design and world rotation Rw (model space), rest pose"""
    Pm = np.array([P[0], -P[2], -P[1]], float)
    if parent is None:
        Rp, tp = np.eye(3), np.zeros(3)
    else:
        Rp, tp = m.world(parent)
    off = Rp.T @ (Pm - tp)
    rot = euler_zyx(Rp.T @ Rw)
    m.add(name, parent, tuple(round(float(v), 4) for v in (off[0], -off[1], -off[2])),
          tuple(round(float(v), 3) for v in rot), list(cubes))


def pose_delta(m, name, Rw_target, posed):
    """rotation delta (dx, dy, dz) that brings bone `name` to world rotation Rw_target, its parents already in
    `posed` (dict of deltas)"""
    par = m.parts[name].parent
    Rp = m.world(par, posed)[0] if par else np.eye(3)
    want = euler_zyx(Rp.T @ Rw_target)
    rest = m.parts[name].rot
    return tuple(round(wrap(w - r), 2) for w, r in zip(want, rest))


# ----------------------------------------------------------------------------------- pteranodon
def _wing17(S, side, shoulder, L1, L2, chord, d1, d2):
    """one wing, rest = spread for flight. wing_<s>_1 = arm (humerus..metacarpal), wing_<s>_2 = wing finger.
    Leading-edge bone 2x2, membrane 1 px thick behind it (bone-local -z), chord stepping toward the tip."""
    m = S.m
    sx = 1 if side == "l" else -1
    n1, n2 = f"wing_{side}_1", f"wing_{side}_2"
    back = (0.0, -0.08, -1.0)
    f1 = np.array([sx * d1[0], d1[1], d1[2]], float)
    f2 = np.array([sx * d2[0], d2[1], d2[2]], float)
    f1 /= np.linalg.norm(f1)
    f2 /= np.linalg.norm(f2)
    sh = np.array([sx * shoulder[0], shoulder[1], shoulder[2]], float)        # (x, Z, Y)
    add_frame_bone(m, n1, "body", sh, frame(f1, back))
    wrist = sh + L1 * np.array([f1[0], f1[2], f1[1]])
    add_frame_bone(m, n2, n1, wrist, frame(f2, back))
    S.abs[n1] = dict(P=sh[1:].copy(), x=float(sh[0]), phi=0.0)
    S.abs[n2] = dict(P=wrist[1:].copy(), x=float(wrist[0]), phi=0.0)
    (c0, c1, c2) = chord
    for bone, L, ca, cb, nseg in ((n1, L1, c0, c1, 4), (n2, L2, c1, c2, 6)):
        S.add_cube(bone, -1, -L, -1, 2, L + 0.5, 2, "wing_bone", tag="wb")
        seg = L / nseg
        h = int(round(seg + 0.3))
        for k in range(nseg):
            y1 = -seg * k
            ch = max(1, int(round(ca + (cb - ca) * (k + 0.5) / nseg)))
            S.add_cube(bone, -0.5, y1 - h, -1.0 - ch, 1, h, ch, "wing_membrane", tag="wm")
    # wrist claws (three small fingers at the front of the wrist)
    for k in range(3):
        S.add_cube(n1, -0.5, -L1 + 0.3 + 0.9 * k, 1.0, 1, 1, 2 - (k == 2), "claw", tag="wc")


def pteranodon():
    sp = "pteranodon"
    S = Sculptor(sp, 1.8, 0.7, k=1.0, x0=0.0, ground=0.0, mask=np.zeros((2, 2), bool))
    S.natural = True
    m = S.m

    # ---------------- body: compact, high shoulders (front up 18 deg), wing roots wide
    S.bone("body", None, (3.5, 22.5), -18.0)
    S.add_cube("body", -4, -4.5, -9, 8, 9, 18, "torso", tag="tb")             # trunk
    S.add_cube("body", -3.5, -6.0, 2, 7, 3, 8, "torso", tag="tc")             # keel / chest
    S.add_cube("body", -5, 0.5, 3, 10, 4, 6, "torso", tag="ts")               # shoulders (wing roots)
    S.add_cube("body", -3, -3.0, -11, 6, 6, 2, "torso", tag="tr")             # rump
    S.add_cube("body", -2, 4.5, -6, 4, 1, 12, "torso", tag="tm")              # dorsal fluff ridge

    # ---------------- tail: a short stub
    tail_at = S.to_abs("body", -0.5, -10.5)
    S.bone("tail", "body", tail_at, -5.0)
    S.add_cube("tail", -1, -1, -4, 2, 2, 4, "tail", tag="tl")

    # ---------------- neck: short and thick, rising to the skull
    nb = S.to_abs("body", 1.5, 8.5)
    hp = np.array([17.0, 30.5])
    dn = hp - nb
    S.bone("neck", "body", nb, pitch_of(dn / np.linalg.norm(dn)))
    Ln = float(np.linalg.norm(dn))
    S.add_cube("neck", -2, -2, -1.5, 4, 4, Ln + 1.5, "neck", tag="nk")
    S.add_cube("neck", -1.5, -3, -0.5, 3, 1, Ln - 0.5, "neck", tag="nt")      # throat
    S.add_cube("neck", -2.5, -2.5, -2.5, 5, 5, 3, "neck", tag="nc")            # fluff collar at the base

    # ---------------- head: skull + long straight beak (10 deg down), crest backward, jaw slightly open
    S.bone("head", "neck", hp, 10.0)
    S.add_cube("head", -2.5, -3, -2.5, 5, 6, 8, "head", tag="hs")             # braincase
    S.add_cube("head", -2, -2, 5.5, 4, 4, 7, "head", tag="hb")                # beak base
    S.add_cube("head", -1.5, -2, 12.5, 3, 3, 8, "head", tag="hm")             # beak middle
    S.add_cube("head", -1, -2, 20.5, 2, 2, 7, "head", tag="hd")               # beak distal
    S.add_cube("head", -0.5, -2, 27.5, 1, 1, 4, "head", tag="ht")             # beak tip
    # crest: a stepped plate pointing back and up (about 25 deg over the horizontal)
    S.bone("crest", "head", S.to_abs("head", 2.6, 0.5), 25.0)
    for (z0, d, y0, h, w) in ((-4.5, 6, -0.5, 5, 2), (-8.5, 4, 0.0, 4, 1), (-11.5, 3, 0.5, 3, 1),
                              (-14.0, 3, 1.0, 2, 1)):
        c = S.add_cube("crest", -w / 2.0, y0, z0, w, h, d, "crest", tag="pc")
        if c is not None:
            c.tip = "back"
    # lower jaw: hinge under the braincase, open 6 deg at rest
    S.bone("jaw", "head", S.to_abs("head", -2.0, 0.5), 16.0)
    S.add_cube("jaw", -2, -2, -1.5, 4, 2, 9, "jaw", tag="j1")
    S.add_cube("jaw", -1.5, -2, 7.5, 3, 2, 9, "jaw", tag="j2")
    S.add_cube("jaw", -1, -1, 16.5, 2, 1, 8, "jaw", tag="j3")
    S.add_cube("jaw", -0.5, -1, 24.5, 1, 1, 4, "jaw", tag="j4")
    S.add_cube("jaw", -1, 0, 0.5, 2, 1, 13, "mouth", tag="mo")                # mouth floor (seen when open)

    # ---------------- legs: thigh -> knee forward -> long shin -> foot with 3 toes. New bone l_leg_shin between
    # l_leg and l_leg_foot (the foot now hangs from the shin so the knee can bend; Java only looks up head/neck,
    # the animations are regenerated from this model).
    hip, knee, ankle = np.array([0.0, 19.5]), np.array([2.0, 11.0]), np.array([-1.0, 2.5])
    for side, sx in (("l", 1), ("r", -1)):
        x = sx * 2.8
        d = knee - hip
        S.bone(f"{side}_leg", "body", hip, pitch_down(d / np.linalg.norm(d)), x)
        Lt = float(np.linalg.norm(d))
        S.add_cube(f"{side}_leg", -1.5, -5.0, -2.0, 3, 7, 4, "thigh", tag="lt")
        S.add_cube(f"{side}_leg", -1.0, -Lt - 0.5, -1.5, 2, 5, 3, "thigh", tag="lk")
        e = ankle - knee
        S.bone(f"{side}_leg_shin", f"{side}_leg", knee, pitch_down(e / np.linalg.norm(e)), x)
        Ls = float(np.linalg.norm(e))
        S.add_cube(f"{side}_leg_shin", -1.0, -Ls, -1.0, 2, int(round(Ls)) + 1, 2, "shin", tag="ls")
        S.bone(f"{side}_leg_foot", f"{side}_leg_shin", ankle, 0.0, x)
        S.add_cube(f"{side}_leg_foot", -1.0, -2.5, -1.0, 2, 3, 2, "foot", tag="lm")       # metatarsus
        S.add_cube(f"{side}_leg_foot", -0.5, -2.5, 1.0, 1, 1, 4, "toe", tag="lf")        # middle toe
        S.add_cube(f"{side}_leg_foot", -1.9, -2.5, 0.6, 1, 1, 3, "toe", tag="lf")        # inner / outer toe
        S.add_cube(f"{side}_leg_foot", 0.9, -2.5, 0.6, 1, 1, 3, "toe", tag="lf")
        S.add_cube(f"{side}_leg_foot", -0.5, -2.5, 5.0, 1, 1, 1, "claw", tag="lc")
        S.add_cube(f"{side}_leg_foot", -1.9, -2.5, 3.6, 1, 1, 1, "claw", tag="lc")
        S.add_cube(f"{side}_leg_foot", 0.9, -2.5, 3.6, 1, 1, 1, "claw", tag="lc")

    # ---------------- wings (rest = spread for flight)
    shoulder = (4.5, 8.0, 27.0)                                              # (x, Z, Y)
    for side in ("l", "r"):
        _wing17(S, side, shoulder, L1=20.0, L2=34.0, chord=(9, 7, 2),
                d1=(1.0, 0.15, 0.12), d2=(1.0, 0.04, -0.3))

    eye = S.to_abs("head", 1.2, 3.0)
    S.m.spec16 = dict(feathered=["torso", "neck"], eye=(float(eye[0]), float(eye[1])), eye_r=0.9,
                      nostril=None, iris=(236, 170, 40), teeth=False,
                      mouth_z0=float(S.to_abs("head", -2.0, 5.5)[0]))
    S16.ensure(S, S16.REQUIRED.get(sp, []))
    m = S.finish()
    top = -1e9
    for n in m.order:
        if n.startswith("wing_"):
            continue
        for c in m.parts[n].cubes:
            for q in m.cube_corners(n, c).values():
                top = max(top, -q[1])
    m.height_ref = top
    m.fold_pose = ptero_fold(m)
    m.sleep_fold_pose = ptero_fold(m, sleep=True)
    # lying down: thigh forward-up, shin folded back under it, foot level (the solver's straight leg looked wrong)
    m.sleep_leg_pose = {f"{s}_{n}": (a, 0.0, 0.0) for s in ("l", "r")
                        for n, a in (("leg", -70.0), ("leg_shin", 140.0), ("leg_foot", -70.0))}
    return m


def ptero_fold(m, sleep=False):
    """ground pose of the wings: arm raised up and a bit back over the shoulder, wing finger folded back and down
    along the flank (narrow from the front, a tall point over the shoulders like the sheet's front view).
    sleep=True: arm down-back along the flank, wing finger folded forward along it (wings tucked)."""
    out = {}
    for side, sx in (("l", 1), ("r", -1)):
        n1, n2 = f"wing_{side}_1", f"wing_{side}_2"
        if sleep:
            d1 = (sx * 0.3, -0.3, -0.9)
            c1 = (0.0, 1.0, 0.1)
            d2 = (sx * 0.12, 0.12, 1.0)
            c2 = (0.0, 1.0, -0.1)
        else:
            d1 = (sx * 0.12, 0.85, -0.5)
            c1 = (0.0, -0.45, -1.0)
            d2 = (sx * 0.1, -0.9, -0.42)
            c2 = (0.0, 0.3, 1.0)
        R1 = frame(d1, c1)
        out[n1] = pose_delta(m, n1, R1, {})
        R2 = frame(d2, c2)
        out[n2] = pose_delta(m, n2, R2, out)
    return out


pteranodon17 = pteranodon


# ----------------------------------------------------------------------------------- proportion touch-ups
# Measured on the side masks of the new sheet (s17/sil.py overlays): the 2.0.16 sculpts are kept, only a few
# boxes grow / a few rest angles change where the new sheet clearly differs. Bones and names are untouched.
def _grow(m, bone, i, top=0, bottom=0, front=0, back=0):
    c = m.parts[bone].cubes[i]
    c.y -= bottom
    c.h += top + bottom
    c.z -= back
    c.d += front + back


def _turn(m, bone, drx):
    p = m.parts[bone]
    p.rot = (round(p.rot[0] + drx, 4), p.rot[1], p.rot[2])


def _rex(m):
    _grow(m, "body", 0, top=4)            # hips / back higher (the sheet's highest point is over the hips)
    _grow(m, "body", 1, top=2)
    _turn(m, "jaw", -5.0)                 # mouth less agape at rest (the sheet's jaw is nearly closed)
    _turn(m, "neck_1", -4.0)              # head carried a little higher


def _trike(m):
    _grow(m, "body", 0, top=4)            # arched back
    _grow(m, "body", 1, top=3)


def _para(m):
    _turn(m, "tail_1", 10.0)               # tail carried higher (stiff hadrosaur tail)
    _grow(m, "body", 0, bottom=-2)        # slimmer rump underside


def _brachio(m):
    _grow(m, "neck_1", 0, bottom=3)       # deep neck base / chest
    _grow(m, "neck_2", 0, bottom=2)


def _pachy(m):
    _grow(m, "body", 0, top=3)            # higher back


REFINE = {"tyrannosaurus": _rex, "triceratops": _trike, "parasaurolophus": _para, "brachiosaurus": _brachio,
          "pachycephalosaurus": _pachy}


def refined(fn, sp):
    import functools

    @functools.wraps(fn)
    def build():
        m = fn()
        REFINE[sp](m)
        top = -1e9
        for n in m.order:
            for c in m.parts[n].cubes:
                for q in m.cube_corners(n, c).values():
                    top = max(top, -q[1])
        m.height_ref = top
        return m
    return build
