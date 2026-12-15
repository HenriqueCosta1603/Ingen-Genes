"""Species specs (geometry + palettes) for the 11 InGen Genes creatures.
Geometry is built from reusable rigs (biped / quadruped) + per-species extras.
Authoring conventions: see model_dsl.py (x lateral, y up, z forward, degrees)."""
import math
from model_dsl import Model, C, centered, leg_ground


# --------------------------------------------------------------------------- rigs
def add_neck_and_head(m, parent, base, segs, head, head_up=0.0):
    """segs: [(len, w, h, cum_up_pitch_deg)] ; head: dict skull/snout/jaw(size tuples) + opts."""
    prev_cum = 0.0
    prev = parent
    piv = base
    for i, (ln, w, h, cum) in enumerate(segs, 1):
        name = f"neck_{i}"
        m.add(name, prev, piv, (-(cum - prev_cum), 0, 0),
              [C(f"neck{i}", (w, h, ln + 1), (-w / 2, -h / 2, -1), "neck")])
        prev, piv, prev_cum = name, (0, 0, ln), cum
    sw, sh, sd = head["skull"]
    nw, nh, nd = head["snout"]
    jw, jh, jd = head["jaw"]
    cubes = [C("skull", head["skull"], (-sw / 2, -sh / 2, -1), "head"),
             C("snout", head["snout"], (-nw / 2, -sh / 2 + (sh - nh) * head.get("snout_drop", 0.35), sd - 2), "snout")]
    for k, extra in enumerate(head.get("extra", [])):
        cubes.append(extra)
    m.add("head", prev, piv, (-(head_up - prev_cum), 0, 0), cubes)
    m.add("jaw", "head", (0, -sh / 2 + 0.5, 1), (0, 0, 0),
          [C("jaw", head["jaw"], (-jw / 2, -jh, 0), "jaw")])
    return m


def add_tail(m, parent, base, segs):
    """segs: [(len, w, h, cum_up_pitch)]: pitch>0 raises the tip."""
    prev_cum = 0.0
    prev = parent
    piv = base
    for i, (ln, w, h, cum) in enumerate(segs, 1):
        name = f"tail_{i}"
        m.add(name, prev, piv, ((cum - prev_cum), 0, 0),
              [C(f"tail{i}", (w, h, ln + 1), (-w / 2, -h / 2, -ln), "tail")])
        prev, piv, prev_cum = name, (0, 0, -ln), cum
    return prev


def add_biped_legs(m, lg, zhip=0.0):
    t, s, f, toe = lg["thigh"], lg["shin"], lg["foot"], lg["toe"]
    a1, a2, a3 = lg["ang"]
    hip_y = leg_ground([(t[0], a1), (s[0], a2), (f[0], a3)], toe_h=toe[2])
    for side, sx in (("l", 1), ("r", -1)):
        mir = sx < 0
        m.add(f"{side}_thigh", None, (sx * lg["x"], hip_y, zhip), (a1, 0, 0),
              [C("thigh", (t[1], t[0] + 1, t[2]), (-t[1] / 2, -t[0], -t[2] / 2), "thigh", mir)])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -t[0], 0), (a2 - a1, 0, 0),
              [C("shin", (s[1], s[0] + 1, s[2]), (-s[1] / 2, -s[0], -s[2] / 2), "shin", mir)])
        m.add(f"{side}_foot", f"{side}_shin", (0, -s[0], 0), (a3 - a2, 0, 0),
              [C("foot", (f[1], f[0] + 1, f[2]), (-f[1] / 2, -f[0], -f[2] / 2), "foot", mir)])
        cubes = [C("toe", (toe[1], toe[2], toe[0] + 1), (-toe[1] / 2, -toe[2], -1), "toe", mir)]
        m.add(f"{side}_toe", f"{side}_foot", (0, -f[0], 0), (-a3, 0, 0), cubes)
        m.add(f"{side}_claw", f"{side}_toe", (0, 0, toe[0]),
              (0, 0, 0), [C("claw", (max(1, toe[1] - 1), 2, 2), (-max(1, toe[1] - 1) / 2, -toe[2], 0), "claw", mir)])
        if lg.get("sickle"):
            m.add(f"{side}_sickle", f"{side}_foot", (sx * 0.5, -f[0] + 1, f[2] / 2),
                  (-40, 0, 0), [C("sickle", (1, 1, 4), (-0.5, -0.5, 0), "claw", mir)])
    return hip_y


def add_biped_arms(m, body, bw, bh, bd, arm):
    if not arm:
        return
    u, fo = arm["upper"], arm["fore"]
    for side, sx in (("l", 1), ("r", -1)):
        mir = sx < 0
        m.add(f"{side}_arm", body, (sx * (bw / 2 + arm.get("out", 0)), -bh * 0.18, bd / 2 - 3), (arm.get("pitch", 35), 0, 0),
              [C("arm_u", (u[1], u[0] + 1, u[2]), (-u[1] / 2, -u[0], -u[2] / 2), "arm", mir)])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -u[0], 0), (arm.get("bend", -40), 0, 0),
              [C("arm_f", (fo[1], fo[0] + 1, fo[2]), (-fo[1] / 2, -fo[0], -fo[2] / 2), "arm", mir)])
        cw = arm.get("claw", (1, 2, 1))
        m.add(f"{side}_hand", f"{side}_forearm", (0, -fo[0], 0), (0, 0, 0),
              [C("hand", cw, (-cw[0] / 2, -cw[1], -cw[2] / 2), "claw", mir)])
        if arm.get("feather"):
            fw = arm["feather"]
            m.add(f"{side}_armfeather", f"{side}_arm", (0, -2, -1), (0, 0, 0),
                  [C("armfeather", fw, (-fw[0] / 2, -fw[1], -fw[2]), "feather", mir)])


def biped(sid, target_h, shadow, P):
    m = Model(sid, target_h, shadow)
    hip_y = add_biped_legs(m, P["leg"], P.get("zhip", 0.0))
    bw, bh, bd = P["body"]
    body_y = hip_y + P.get("body_up", bh * 0.28)
    m.add("body", None, (0, body_y, P.get("body_z", 0)), (P.get("body_pitch", 0), 0, 0),
          [C("body", (bw, bh, bd), centered((bw, bh, bd)), "torso")] + P.get("body_extra", []))
    add_neck_and_head(m, "body", (0, bh * 0.28, bd / 2 - 1), P["neck"], P["head"], P.get("head_up", 0))
    add_tail(m, "body", (0, bh * 0.05, -bd / 2 + 1), P["tail"])
    add_biped_arms(m, "body", bw, bh, bd, P.get("arm"))
    if "extras" in P:
        P["extras"](m)
    return m


def add_quad_legs(m, front, rear, bd):
    """returns (front_top, rear_top, zf, zr). Legs are root-level; the body is pitched to meet the leg tops."""
    out = {}
    for tag, L, zz in (("f", front, front["z"]), ("b", rear, rear["z"])):
        a1, a2 = L["ang"]
        top = leg_ground([(L["upper"][0], a1), (L["lower"][0], a2)], toe_h=L["foot"][1])
        out[tag] = (top, zz)
        for side, sx in (("l", 1), ("r", -1)):
            mir = sx < 0
            nm = f"{tag}{side}"
            u, lo, ft = L["upper"], L["lower"], L["foot"]
            m.add(f"{nm}_upper", None, (sx * L["x"], top, zz), (a1, 0, 0),
                  [C(f"{tag}_upper", (u[1], u[0] + 1, u[2]), (-u[1] / 2, -u[0], -u[2] / 2), "thigh", mir)])
            m.add(f"{nm}_lower", f"{nm}_upper", (0, -u[0], 0), (a2 - a1, 0, 0),
                  [C(f"{tag}_lower", (lo[1], lo[0] + 1, lo[2]), (-lo[1] / 2, -lo[0], -lo[2] / 2), "shin", mir)])
            m.add(f"{nm}_foot", f"{nm}_lower", (0, -lo[0], 0), (-a2, 0, 0),
                  [C(f"{tag}_foot", (ft[0], ft[1], ft[2]), (-ft[0] / 2, -ft[1], -ft[2] * 0.35), "toe", mir)])
    return out


def quad(sid, target_h, shadow, P):
    m = Model(sid, target_h, shadow)
    bw, bh, bd = P["body"]
    legs = add_quad_legs(m, P["front"], P["rear"], bd)
    (ft, zf), (rt, zr) = legs["f"], legs["b"]
    pitch_up = math.degrees(math.atan2(ft - rt, zf - zr))      # >0 : front higher
    body_y = (ft + rt) / 2 + bh * 0.38 + P.get("body_lift", 0)
    m.add("body", None, (0, body_y, (zf + zr) / 2 * 0 + P.get("body_z", 0)), (-pitch_up, 0, 0),
          [C("body", (bw, bh, bd), centered((bw, bh, bd)), "torso")] + P.get("body_extra", []))
    add_neck_and_head(m, "body", (0, bh * P.get("neck_up", 0.18), bd / 2 - 1), P["neck"], P["head"], P.get("head_up", 0))
    add_tail(m, "body", (0, bh * 0.1, -bd / 2 + 1), P["tail"])
    if "extras" in P:
        P["extras"](m)
    return m


# ------------------------------------------------------------------ 2.0.11 helpers (feathers, crests, fins)
def feather_coat(m, bw, bh, bd, tail_segs, neck_segs, arm=True, plume=1.0, ruff=True, thighs=True):
    """Feathered theropods: back mantle, neck ruff, wing feathers on the forearms, feathered thighs and a
    flat feather 'vane' along every tail segment (wider toward the tip), like a living maniraptoran.
    Sizes are chosen so the feathers break the silhouette in side view, not only from above."""
    m.add("mantle", "body", (0, bh / 2 - 1.5, 0), (0, 0, 0),
          [C("mantle", (bw + 2, 3, bd - 1), (-(bw + 2) / 2, 0, -(bd - 1) / 2), "feather"),
           C("mantle_s", (bw + 2, 4, 3), (-(bw + 2) / 2, -3, (bd - 1) / 2 - 3), "feather")])
    if ruff and neck_segs:
        ln, w, h, _ = neck_segs[0]
        m.add("ruff", "neck_1", (0, 0, 0), (0, 0, 0),
              [C("ruff", (w + 2, h + 3, ln + 1), (-(w + 2) / 2, -(h + 3) / 2 + 0.5, -1), "feather")])
    if arm:
        for side, sx in (("l", 1), ("r", -1)):
            if f"{side}_forearm" in m.parts:
                m.add(f"{side}_wingfeather", f"{side}_forearm", (sx * 0.5, 1, 0), (0, 0, 0),
                      [C("wingfeather", (1, 5, 7), (-0.5, -5, -7), "feather", sx < 0)])
    if thighs:
        for side, sx in (("l", 1), ("r", -1)):
            if f"{side}_thigh" in m.parts:
                t = m.parts[f"{side}_thigh"].cubes[0]
                m.add(f"{side}_thighfeather", f"{side}_thigh", (0, 0, 0), (0, 0, 0),
                      [C("thighfeather", (t.w + 1, max(2, t.h - 3), t.d + 2),
                         (-(t.w + 1) / 2, t.y + 1, -(t.d + 2) / 2), "feather", sx < 0)])
    n = len(tail_segs)
    for i, (ln, w, h, _) in enumerate(tail_segs, 1):
        extra = int(round((1 + 3 * i / n) * plume))
        fw = w + 2 * extra
        m.add(f"tailvane_{i}", f"tail_{i}", (0, h / 2 - 1, 0), (0, 0, 0),
              [C(f"tailvane{i}", (fw, 2, ln), (-fw / 2, -0.5, -ln), "feather")])


# ------------------------------------------------------------------------- species
def velociraptor():
    # 2.0.11: fully feathered (quill knobs are known on Velociraptor's ulna): mantle, neck ruff, wing feathers,
    # feather vanes along the whole tail and a crest; slimmer, longer snout.
    # 2.0.14: tail one pixel longer per segment (real tail is ~60% of the 2 m body length)
    tail = [(8, 4, 5, 8), (8, 3, 4, 5), (8, 3, 3, 2), (7, 2, 2, -2)]
    neck = [(4, 3, 3, 40), (4, 3, 3, 18)]

    def extras(m):
        feather_coat(m, 6, 7, 12, tail, neck, plume=1.0)
        m.add("tail_fan", "tail_4", (0, 0, -6), (0, 0, 0), [C("tailfan", (9, 1, 5), (-4.5, -0.5, -5), "feather")])
        m.add("head_tuft", "head", (0, 2, 1), (-25, 0, 0), [C("tuft", (3, 1, 4), (-1.5, 0, -4), "feather")])
    return biped("velociraptor", 0.6, 0.55, dict(
        leg=dict(thigh=(7, 3, 4), shin=(7, 3, 3), foot=(6, 2, 2), toe=(4, 3, 2), ang=(38, -48, 8), x=2.5, sickle=True),
        body=(6, 7, 12), body_up=3, body_pitch=4,
        neck=neck,
        head=dict(skull=(5, 5, 6), snout=(3, 3, 7), jaw=(3, 1, 9)), head_up=-4,
        tail=tail,
        arm=dict(upper=(3, 2, 2), fore=(3, 2, 2), claw=(1, 3, 1), feather=(1, 3, 6), pitch=50, bend=-55, out=0),
        extras=extras))


def deinonychus():
    # 2.0.14: longer stiff tail (3.4 m animal, about half of it tail)
    tail = [(9, 5, 6, 8), (9, 4, 5, 5), (9, 3, 4, 2), (8, 3, 3, -2)]
    neck = [(4, 4, 4, 38), (5, 3, 4, 16)]

    def extras(m):
        feather_coat(m, 7, 8, 14, tail, neck, plume=1.2)
        m.add("tail_fan", "tail_4", (0, 0, -7), (0, 0, 0), [C("tailfan", (10, 1, 6), (-5, -0.5, -6), "feather")])
        m.add("head_tuft", "head", (0, 2, 1), (-25, 0, 0), [C("tuft", (4, 1, 5), (-2, 0, -5), "feather")])
    return biped("deinonychus", 1.1, 0.6, dict(
        leg=dict(thigh=(8, 4, 5), shin=(8, 3, 4), foot=(7, 3, 3), toe=(5, 4, 2), ang=(36, -46, 8), x=3, sickle=True),
        body=(7, 8, 14), body_up=3, body_pitch=4,
        neck=neck,
        head=dict(skull=(6, 6, 7), snout=(4, 4, 6), jaw=(4, 1, 9)), head_up=-4,
        tail=tail,
        arm=dict(upper=(3, 2, 2), fore=(4, 2, 2), claw=(1, 3, 1), feather=(1, 4, 7), pitch=50, bend=-55),
        extras=extras))


def gallimimus():
    # 2.0.11: S-curved neck held forward (~40 deg, not a vertical pole), feathered like Ornithomimus specimens
    # from Alberta (feathered body and arms, bare-skinned lower legs and neck).
    # 2.0.14: 6 m animal: longer body and a long tail (about half the length); bigger head with a toothless beak
    tail = [(10, 5, 5, 6), (10, 4, 4, 4), (10, 3, 3, 1), (9, 2, 2, -3)]
    neck = [(5, 4, 4, 22), (5, 3, 3, 36), (5, 3, 3, 44), (5, 2, 3, 38)]

    def extras(m):
        feather_coat(m, 7, 8, 15, tail, neck, plume=0.8, ruff=False)
    return biped("gallimimus", 2.2, 0.6, dict(
        leg=dict(thigh=(9, 4, 5), shin=(11, 3, 3), foot=(10, 2, 2), toe=(5, 3, 2), ang=(30, -36, 6), x=2.5),
        body=(7, 8, 15), body_up=3, body_pitch=-6,
        neck=neck,
        head=dict(skull=(4, 4, 5), snout=(2, 2, 5), jaw=(2, 1, 7), snout_drop=0.5), head_up=-8,
        tail=tail,
        arm=dict(upper=(3, 2, 2), fore=(3, 2, 2), claw=(1, 3, 1), pitch=40, bend=-60),
        extras=extras))


def dilophosaurus():
    # 2.0.11: two thin arched crests along the snout and skull (three steps each); the neck frill of the films
    # is gone (no fossil evidence).
    def head_extra():
        cubes = []
        # 2.0.14: lower, longer crests (thin bony plates following the skull roof, not posts)
        for x, mir in ((-2.0, False), (1.0, True)):
            cubes += [C("crestA", (1, 2, 4), (x, 1, 5), "crest", mir),
                      C("crestB", (1, 4, 4), (x, 1.5, 1), "crest", mir),
                      C("crestC", (1, 2, 3), (x, 1.5, -2), "crest", mir)]
        return cubes
    # 2.0.14: 7 m animal: longer body and tail; long arms with a grasping hand (it had 4 fingers, 3 clawed)
    return biped("dilophosaurus", 2.2, 0.7, dict(
        leg=dict(thigh=(8, 4, 5), shin=(8, 3, 4), foot=(7, 2, 3), toe=(5, 4, 2), ang=(35, -45, 10), x=3),
        body=(7, 8, 16), body_up=3, body_pitch=2,
        neck=[(5, 4, 4, 38), (5, 4, 4, 14)],
        head=dict(skull=(5, 5, 6), snout=(3, 3, 7), jaw=(3, 1, 10), extra=head_extra()), head_up=-6,
        tail=[(10, 5, 6, 6), (10, 4, 5, 4), (10, 3, 4, 1), (9, 3, 3, -2)],
        arm=dict(upper=(4, 2, 2), fore=(4, 2, 2), claw=(1, 3, 2), pitch=45, bend=-50)))


def tyrannosaurus():
    # 2.0.11: deeper chest, bigger boxy skull, thick tail base tapering fast (tail ~1.4x body, not 1.6x)
    def head_extra():
        return [C("brow", (2, 2, 4), (-5.5, 5.5, 4), "horn"), C("brow", (2, 2, 4), (3.5, 5.5, 4), "horn", True)]
    return biped("tyrannosaurus", 4.0, 1.5, dict(
        leg=dict(thigh=(12, 9, 10), shin=(11, 7, 8), foot=(9, 5, 6), toe=(7, 8, 3), ang=(26, -36, 10), x=6),
        body=(15, 18, 27), body_up=5, body_pitch=0,
        neck=[(7, 12, 12, 22), (7, 11, 11, 8)],
        head=dict(skull=(12, 13, 14), snout=(9, 10, 11), jaw=(9, 3, 21), snout_drop=0.3, extra=head_extra()), head_up=-8,
        # 2.0.14: longer tail (12.3 m animal) that still tapers fast from a thick base
        tail=[(12, 13, 13, 3), (12, 10, 10, 1), (11, 7, 7, -2), (10, 4, 4, -5)],
        arm=dict(upper=(4, 3, 3), fore=(3, 3, 3), claw=(1, 3, 1), pitch=40, bend=-55)))


def spinosaurus():
    # 2.0.11: sail follows the neural spines in a smooth arch (9 narrow spines instead of a 6-step pyramid) and
    # runs onto the tail base; the tail is a tall paddle (dorsal + ventral fin) like the 2020 Kem Kem specimen.
    # 2.0.14: longer paddle tail (15 m animal)
    tail = [(12, 9, 12, 3), (12, 7, 11, 1), (11, 5, 9, -2), (10, 3, 7, -4)]

    def extras(m):
        cubes = []
        heights = [5, 9, 12, 15, 17, 17, 15, 12, 8]
        z = 12
        for i, hh in enumerate(heights):
            cubes.append(C(f"spine{hh}", (1, hh, 3), (-0.5, 0, z - 3), "sail"))
            z -= 3
        m.add("sail", "body", (0, 7, 0), (0, 0, 0), cubes)
        m.add("sail_tail", "tail_1", (0, 5, 0), (0, 0, 0),
              [C("spine6", (1, 6, 5), (-0.5, 0, -5), "sail"), C("spine4", (1, 4, 5), (-0.5, 0, -10), "sail")])
        for i, (ln, w, h, _) in enumerate(tail[1:], 2):
            fin = {2: 5, 3: 7, 4: 6}[i]
            m.add(f"tailfin_{i}", f"tail_{i}", (0, h / 2 - 0.5, 0), (0, 0, 0),
                  [C(f"tailfin{i}", (1, fin, ln), (-0.5, 0, -ln), "sail")])
            if i >= 3:
                m.add(f"tailkeel_{i}", f"tail_{i}", (0, -h / 2 + 0.5, 0), (0, 0, 0),
                      [C(f"tailkeel{i}", (1, fin // 2 + 1, ln - 2), (-0.5, -(fin // 2 + 1), -ln + 1), "sail")])
    return biped("spinosaurus", 4.5, 1.5, dict(
        leg=dict(thigh=(9, 7, 8), shin=(8, 5, 6), foot=(7, 4, 4), toe=(6, 7, 3), ang=(28, -38, 10), x=5),
        body=(13, 15, 28), body_up=4, body_pitch=-6,
        neck=[(7, 8, 9, 24), (7, 8, 8, 8)],
        head=dict(skull=(8, 8, 9), snout=(5, 6, 17), jaw=(5, 2, 24), snout_drop=0.15), head_up=-6,
        tail=tail,
        arm=dict(upper=(5, 3, 3), fore=(6, 3, 3), claw=(2, 4, 1), pitch=40, bend=-50, out=1),
        extras=extras))


def triceratops():
    # 2.0.11: shorter, deeper body; frill built from a base, a broad shield and a scalloped rim (epoccipitals)
    # sloping back at 58 deg; long brow horns pointing forward.
    def extras(m):
        # 2.0.14: frill raised a bit (it lay almost flat on the neck) without towering over the hips
        m.add("frill", "head", (0, 3, 1), (-58, 0, 0),
              [C("frillbase", (14, 4, 3), (-7, 0, -3), "frill"),
               C("frill", (20, 10, 3), (-10, 4, -3), "frill"),
               C("frillrim", (16, 2, 2), (-8, 14, -2.5), "frill")]
              + [C("epocc", (2, 2, 2), (xx, 14.5 if abs(xx) < 8 else 12.5, -2.5), "horn") for xx in (-11, -7, -1, 5, 9)])
        for side, sx in (("l", 1), ("r", -1)):
            m.add(f"brow_{side}", "head", (sx * 4, 4, 4), (-14, 0, 0),
                  [C("brow", (2, 2, 9), (-1, -1, 0), "horn", sx < 0),
                   C("browtip", (1, 1, 6), (-0.5, -0.5, 9), "horn", sx < 0)])
        m.add("nose_horn", "head", (0, 1, 14), (-38, 0, 0), [C("nosehorn", (3, 3, 5), (-1.5, 0, 0), "horn")])
        m.add("beak", "head", (0, -3, 15), (0, 0, 0), [C("beak", (4, 4, 4), (-2, 0, -1), "beak")])
    return quad("triceratops", 3.0, 1.2, dict(
        body=(18, 17, 20),
        front=dict(upper=(7, 7, 7), lower=(6, 7, 7), foot=(8, 2, 8), ang=(12, -6), x=6, z=6),
        rear=dict(upper=(8, 8, 8), lower=(6, 7, 7), foot=(8, 2, 8), ang=(14, -22), x=6, z=-6),
        neck=[(5, 12, 12, 0)],
        head=dict(skull=(12, 12, 12), snout=(7, 8, 8), jaw=(6, 2, 12), snout_drop=0.1), head_up=-12,
        # 2.0.14: four tail segments (the tail is about a third of the 9 m length)
        tail=[(9, 9, 10, 4), (9, 7, 8, 0), (8, 5, 6, -6), (6, 3, 4, -8)],
        neck_up=0.1, extras=extras))


def brachiosaurus():
    # 2.0.11: neck raised about 50 deg (not vertical), larger head with the arched nasal crest,
    # column-like feet, deeper chest.
    def head_extra():
        return [C("nasal", (6, 4, 5), (-3, 3, 3), "head")]
    return quad("brachiosaurus", 12.0, 1.8, dict(
        body=(24, 24, 36),
        front=dict(upper=(24, 10, 10), lower=(22, 9, 9), foot=(10, 4, 10), ang=(2, -2), x=8, z=11),
        rear=dict(upper=(18, 10, 10), lower=(14, 8, 8), foot=(9, 4, 9), ang=(8, -10), x=8, z=-12),
        neck=[(14, 10, 11, 26), (14, 9, 10, 32), (14, 8, 9, 36), (13, 7, 8, 36), (12, 6, 7, 26)],
        head=dict(skull=(7, 7, 9), snout=(6, 5, 6), jaw=(5, 1, 11), extra=head_extra(), snout_drop=0.2), head_up=-10,
        # 2.0.14: five-segment tail, longer (22 m animal: the model was only 13 m long)
        tail=[(14, 11, 12, 14), (14, 9, 10, 10), (13, 7, 8, 6), (12, 5, 6, 2), (10, 3, 4, -2)],
        neck_up=0.2))


def stegosaurus():
    # 2.0.11: six alternating plates of different sizes, head held higher, thagomizer of 4 spikes.
    def extras(m):
        sizes = [(8, 5), (12, 6), (15, 7), (16, 7), (13, 6), (9, 5)]
        for side, rz, sx in (("l", -12, 1), ("r", 12, -1)):
            cubes, z = [], 13 if side == "l" else 10
            for k, (hh, dd) in enumerate(sizes):
                if side == "r":
                    hh = max(6, hh - 2)
                base_h = int(hh * 0.55)
                cubes.append(C(f"plate{hh}_{dd}b", (1, base_h, dd), (-0.5, 0, z - dd), "plate", side == "r"))
                cubes.append(C(f"plate{hh}_{dd}t", (1, hh - base_h, dd - 3), (-0.5, base_h, z - dd + 1.5), "plate", side == "r"))
                z -= dd + 1
            m.add(f"plates_{side}", "body", (sx * 2.5, 8, 0), (0, 0, rz), cubes)
        for side, rz, sx in (("l", 40, 1), ("r", -40, -1)):
            m.add(f"spike_{side}", "tail_3", (sx * 1.5, 0, -3), (-8, 0, rz),
                  [C("spike", (2, 2, 10), (-1, -1, -10), "spike", side == "r"),
                   C("spike2", (2, 2, 7), (-1, -1, -11), "spike", side == "r")])
    return quad("stegosaurus", 4.0, 1.1, dict(
        body=(14, 16, 28), body_extra=[C("hump", (12, 5, 12), (-6, 5, -6), "torso")],
        front=dict(upper=(6, 6, 6), lower=(5, 6, 6), foot=(7, 2, 7), ang=(8, -6), x=5, z=9),
        rear=dict(upper=(11, 8, 8), lower=(9, 7, 7), foot=(8, 2, 8), ang=(30, -36), x=5, z=-9),
        neck=[(5, 5, 6, -2), (5, 5, 5, -6)],
        head=dict(skull=(5, 5, 7), snout=(4, 4, 5), jaw=(3, 1, 8), snout_drop=0.25), head_up=-8,
        tail=[(9, 8, 10, -16), (9, 6, 8, -20), (8, 4, 6, -22)],
        neck_up=0.05, extras=extras))


def ankylosaurus():
    # 2.0.11: wide, low, flat body on short stout legs; four armour rows; longer stiff tail with a big club.
    def head_extra():
        return [C("hornb", (2, 3, 3), (-6, 0, -2), "horn"), C("hornb", (2, 3, 3), (4, 0, -2), "horn", True)]
    def extras(m):
        rows = []
        for xx in (-11, -5, 1, 7):
            for zz in (9, 3, -3, -9):
                rows.append(C("scute", (5, 2, 5), (xx - 0.5, 0, zz - 2.5), "armor"))
        m.add("armor", "body", (0, 4.5, 0), (0, 0, 0), rows)
        for side, sx in (("l", 1), ("r", -1)):
            cubes = [C("sidespike", (2, 3, 4), (0 if sx > 0 else -2, -1.5, z - 2), "spike", sx < 0) for z in (10, 3, -4, -11)]
            m.add(f"side_{side}", "body", (sx * 12, 1, 0), (0, 0, sx * -15), cubes)
        m.add("club", "tail_4", (0, 0, -5), (0, 0, 0),
              # 2.0.14: smaller club (real club ~60 cm wide, it was 1.1 m): two lateral osteoderm knobs
              [C("club", (10, 6, 8), (-5, -3, -8), "club"), C("clubspike", (3, 4, 5), (-7, -2, -7), "spike"),
               C("clubspike", (3, 4, 5), (4, -2, -7), "spike", True)])
    return quad("ankylosaurus", 1.7, 1.1, dict(
        body=(24, 10, 26),
        front=dict(upper=(4, 7, 7), lower=(4, 6, 6), foot=(8, 2, 8), ang=(10, -6), x=9, z=8),
        rear=dict(upper=(5, 8, 8), lower=(4, 7, 7), foot=(8, 2, 8), ang=(14, -18), x=9, z=-8),
        neck=[(4, 10, 7, 0)],
        head=dict(skull=(10, 6, 9), snout=(7, 4, 6), jaw=(6, 1, 11), extra=head_extra(), snout_drop=0.1), head_up=-6,
        tail=[(9, 10, 8, 2), (9, 8, 6, 0), (8, 6, 5, -1), (6, 5, 4, -2)],
        neck_up=0.0, extras=extras))


def pteranodon():
    # 2.0.11: bigger body, swept-back triangular crest, three-part wing that narrows to the tip
    # (membrane tapering like a real pterosaur wing), longer toothless beak.
    m = Model("pteranodon", 1.8, 0.7)
    body_y = 10        # 2.0.14: was 9, the feet sat 0.7 px under the ground
    m.add("body", None, (0, body_y, 0), (-4, 0, 0), [C("body", (6, 6, 12), centered((6, 6, 12)), "torso")])
    m.add("neck", "body", (0, 1, 5), (-30, 0, 0), [C("neck", (3, 3, 7), (-1.5, -1.5, -1), "neck")])
    m.add("head", "neck", (0, 0, 6), (20, 0, 0),
          [C("skull", (4, 4, 6), (-2, -2, -1), "head"),
           C("upperbeak", (2, 2, 15), (-1, -0.5, 4), "beak"),
           C("crest", (1, 5, 6), (-0.5, 1, -5), "crest"),
           C("crest2", (1, 3, 6), (-0.5, 2.5, -10), "crest")])
    m.add("jaw", "head", (0, -1.5, 1), (0, 0, 0), [C("lowerbeak", (2, 1, 14), (-1, -1, 3), "beak")])
    m.add("tail", "body", (0, 0, -6), (0, 0, 0), [C("tail", (2, 2, 4), (-1, -1, -4), "tail")])
    for side, sx in (("l", 1), ("r", -1)):
        mir = sx < 0
        x0 = 0 if sx > 0 else -14
        m.add(f"wing_{side}_1", "body", (sx * 3, 1.5, 2), (0, 0, 0),
              [C("w1_bone", (14, 2, 2), (x0, -1, -1), "wing_bone", mir),
               C("w1_mem", (14, 1, 10), (x0, -0.5, -10), "wing_membrane", mir)])
        x1 = 0 if sx > 0 else -16
        m.add(f"wing_{side}_2", f"wing_{side}_1", (sx * 14, 0, 0), (0, 0, 0),
              [C("w2_bone", (16, 1, 2), (x1, -0.5, -1), "wing_bone", mir),
               C("w2_mem", (16, 1, 6), (x1, -0.5, -6), "wing_membrane", mir),
               C("w2_mid", (8, 1, 3), (x1 + (0 if sx > 0 else 8), -0.5, -9), "wing_membrane", mir)])
        m.add(f"{side}_leg", "body", (sx * 1.5, -2.5, -3), (10, 0, 0),
              [C("leg", (1, 6, 1), (-0.5, -6, -0.5), "shin", mir)])
        m.add(f"{side}_leg_foot", f"{side}_leg", (0, -6, 0), (-10, 0, 0),
              [C("lfoot", (2, 1, 3), (-1, -1, -1), "toe", mir)])
    return m


# ------------------------------------------------------------------ 2.0.11 new species
def carnotaurus():
    # Abelisaurid from Patagonia: short deep skull with two thick brow horns, vestigial arms, long legs,
    # rows of osteoderms along the flanks (skin impressions are known for this animal).
    # 2.0.14: longer tail (8 m animal); horns shorter, thicker and pointing sideways like the real skull
    # (they stood up like ears before)
    tail = [(11, 9, 10, 4), (11, 7, 8, 2), (10, 5, 6, -1), (9, 3, 4, -4)]

    def extras(m):
        for side, sx, rz in (("l", 1, 62), ("r", -1, -62)):
            m.add(f"horn_{side}", "head", (sx * 3.0, 4.0, 3), (0, 0, rz),
                  [C("horn", (4, 4, 4), (-2, 0, -2), "horn", sx < 0),
                   C("horntip", (2, 2, 2), (-1, 4, -1), "horn", sx < 0)])
        rows = []
        for z in (8, 4, 0, -4, -8):
            for x, mir in ((-6.0, False), (5.0, True)):
                rows.append(C("osteo", (1, 2, 3), (x, 1, z - 1.5), "armor", mir))
        m.add("osteoderms", "body", (0, 2, 0), (0, 0, 0), rows)
    return biped("carnotaurus", 3.0, 1.0, dict(
        leg=dict(thigh=(10, 6, 7), shin=(11, 5, 5), foot=(8, 4, 4), toe=(6, 6, 3), ang=(30, -40, 10), x=4),
        body=(11, 13, 22), body_up=4, body_pitch=0,
        neck=[(6, 9, 9, 24), (6, 8, 8, 8)],
        head=dict(skull=(8, 10, 9), snout=(7, 8, 6), jaw=(7, 2, 13), snout_drop=0.25), head_up=-6,
        tail=tail,
        arm=dict(upper=(2, 2, 2), fore=(1, 1, 1), claw=(1, 1, 1), pitch=20, bend=-20),
        extras=extras))


def parasaurolophus():
    # Hadrosaur: walks on four legs, rears on two; duck bill and the long hollow crest swept back over the neck.
    def extras(m):
        m.add("crest", "head", (0, 2.5, 2), (2, 0, 0),
              # 2.0.14: thicker hollow crest tube (it read as a stick)
              [C("crest", (2, 3, 16), (-1, 0, -16), "crest"), C("crestend", (2, 4, 2), (-1, -0.5, -18), "crest")])
    return quad("parasaurolophus", 3.6, 1.2, dict(
        body=(13, 15, 26),
        front=dict(upper=(8, 5, 5), lower=(7, 4, 4), foot=(6, 2, 6), ang=(6, -4), x=4.5, z=9),
        rear=dict(upper=(10, 8, 9), lower=(9, 6, 7), foot=(8, 3, 8), ang=(24, -30), x=5, z=-8),
        neck=[(7, 6, 7, 26), (7, 5, 6, 12)],
        head=dict(skull=(5, 6, 8), snout=(5, 3, 7), jaw=(4, 1, 10), snout_drop=0.6), head_up=-6,
        tail=[(11, 8, 10, 6), (11, 6, 8, 2), (10, 4, 6, -2), (9, 3, 4, -4)],
        neck_up=0.3, extras=extras))


def pachycephalosaurus():
    # Thick bony dome ringed by knobs; horizontal posture, stiff tail.
    def head_extra():
        # 2.0.14: stepped dome (base + narrower crown) so it reads round instead of a flat cap
        cubes = [C("dome", (8, 3, 8), (-4, 3.0, -1.5), "horn"), C("domecrown", (6, 2, 6), (-3, 6.0, -0.5), "horn")]
        for x, z in ((-4.5, -1.5), (3.5, -1.5), (-4.5, 2.5), (3.5, 2.5), (-1, -2.5)):
            cubes.append(C("knob", (1, 1, 1), (x, 2.5, z), "horn"))
        return cubes
    return biped("pachycephalosaurus", 1.8, 0.8, dict(
        leg=dict(thigh=(8, 5, 6), shin=(8, 4, 4), foot=(7, 3, 3), toe=(5, 5, 2), ang=(32, -42, 10), x=3),
        body=(9, 11, 18), body_up=3, body_pitch=0,
        neck=[(5, 6, 6, 28), (5, 5, 5, 10)],
        head=dict(skull=(7, 7, 8), snout=(4, 4, 4), jaw=(4, 1, 7), snout_drop=0.4, extra=head_extra()), head_up=-8,
        tail=[(8, 6, 7, 4), (8, 5, 6, 2), (8, 4, 4, -1), (7, 2, 3, -3)],
        arm=dict(upper=(3, 2, 2), fore=(3, 2, 2), claw=(1, 2, 1), pitch=45, bend=-50)))


def compsognathus():
    # Chicken-sized Late Jurassic hunter; short filament proto-feathers like its relative
    # Sinosauropteryx (light fuzz coat, no wing feathers).
    tail = [(6, 3, 3, 6), (6, 2, 2, 3), (6, 2, 2, 0), (5, 1, 1, -2)]
    neck = [(3, 2, 2, 40), (3, 2, 2, 18)]

    def extras(m):
        m.add("mantle", "body", (0, 1.5, 0), (0, 0, 0),
              [C("mantle", (6, 2, 7), (-3, 0, -3.5), "feather")])
        for i, (ln, w, h, _) in enumerate(tail[:3], 1):
            m.add(f"tailvane_{i}", f"tail_{i}", (0, h / 2 - 0.5, 0), (0, 0, 0),
                  [C(f"tailvane{i}", (w + 2, 1, ln), (-(w + 2) / 2, 0, -ln), "feather")])
    return biped("compsognathus", 0.3, 0.3, dict(
        leg=dict(thigh=(5, 2, 2), shin=(5, 2, 2), foot=(4, 1, 1), toe=(3, 2, 1), ang=(38, -48, 8), x=1.5),
        body=(4, 5, 8), body_up=2, body_pitch=4,
        neck=neck,
        head=dict(skull=(3, 3, 4), snout=(2, 2, 4), jaw=(2, 1, 5)), head_up=-4,
        tail=tail,
        arm=dict(upper=(2, 1, 1), fore=(2, 1, 1), claw=(1, 2, 1), pitch=50, bend=-55),
        extras=extras))


def microraptor():
    # Four-winged dromaeosaur from the Jehol Biota: long flight feathers on arms AND legs, tail fan;
    # plumage was iridescent black (melanosome study, 2012).
    tail = [(6, 3, 3, 8), (6, 2, 3, 5), (6, 2, 2, 2), (5, 2, 2, -1)]
    neck = [(3, 2, 2, 40), (3, 2, 2, 18)]

    def extras(m):
        feather_coat(m, 4, 5, 9, tail, neck, plume=1.0, thighs=False)
        for side, sx in (("l", 1), ("r", -1)):
            m.add(f"{side}_hindwing", f"{side}_shin", (sx * 0.5, 0, -0.5), (0, 0, 0),
                  # 2.0.14: narrower leg wing so the leg still reads as a leg
                  [C("hindwing", (1, 5, 5), (-0.5, -5, -5), "feather", sx < 0)])
            m.add(f"{side}_primaries", f"{side}_hand", (sx * 0.5, 0, 0), (0, 0, 0),
                  [C("primaries", (1, 3, 7), (-0.5, -3, -7), "feather", sx < 0)])
        m.add("tail_fan", "tail_4", (0, 0, -5), (0, 0, 0), [C("tailfan", (8, 1, 5), (-4, -0.5, -5), "feather")])
    return biped("microraptor", 0.3, 0.35, dict(
        leg=dict(thigh=(5, 2, 3), shin=(6, 2, 2), foot=(4, 1, 1), toe=(3, 2, 1), ang=(38, -48, 8), x=1.5, sickle=True),
        body=(4, 5, 9), body_up=2, body_pitch=4,
        neck=neck,
        head=dict(skull=(3, 3, 4), snout=(2, 2, 4), jaw=(2, 1, 5)), head_up=-4,
        tail=tail,
        arm=dict(upper=(4, 2, 2), fore=(4, 1, 1), claw=(1, 2, 1), pitch=50, bend=-55),
        extras=extras))


NEW_2_0_11 = [carnotaurus, parasaurolophus, pachycephalosaurus, compsognathus, microraptor]

ALL = [velociraptor, deinonychus, gallimimus, dilophosaurus, tyrannosaurus, spinosaurus,
       triceratops, brachiosaurus, stegosaurus, ankylosaurus, pteranodon]
ALL = ALL + NEW_2_0_11
# 2.0.19: 6 new dinosaurs + 6 living gene donors, simple cube models (species_2_0_19.py)
import species_2_0_19 as _S19  # noqa: E402
ALL = ALL + _S19.NEW_2_0_19

# 2.0.12: real adult length in metres (1 block = 1 m). target_h above is the real adult height. The renderer
# stretches the model horizontally towards this length, at most MAX_STRETCH, so the poses keep their shape.
REAL_LENGTH = {"velociraptor": 2.0, "deinonychus": 3.4, "gallimimus": 6.0, "dilophosaurus": 7.0,
               "tyrannosaurus": 12.3, "spinosaurus": 15.0, "triceratops": 9.0, "brachiosaurus": 22.0,
               "stegosaurus": 9.0, "ankylosaurus": 7.0, "pteranodon": None, "carnotaurus": 8.0,
               "parasaurolophus": 9.5, "pachycephalosaurus": 4.5, "compsognathus": 1.0, "microraptor": 0.8}
REAL_LENGTH.update(_S19.REAL_LENGTH)
MAX_STRETCH = 1.3


# 2.0.15: detail pass (detail_2_0_15.py) after the reference sheet: extra cubes and new child bones only,
# every 2.0.14 bone keeps its name/parent/pivot. Wrapped here so every consumer of ALL gets the detailed model.
def _detailed(fn):
    import functools
    import detail_2_0_15 as D

    @functools.wraps(fn)
    def build():
        m = fn()
        m.height_ref = m.bounds()[1][1]
        return D.enhance(m)
    return build


ALL = [_detailed(f) for f in ALL]


# 2.0.16: species re-sculpted from the reference sheet (s16/species16.py: voxel slices measured on the
# reference silhouette, painter from the reference palette). They replace the 2.0.15 builder of the same name;
# all 2.0.14 bone names are kept. Species not listed in ACTIVE16 keep their 2.0.15 model.
import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parent / "s16"))
import species16 as _S16  # noqa: E402

# 2.0.17: models re-measured on the new reference sheet (s17/species17.py) replace their 2.0.16 sculpt; every
# 2.0.14 bone name / parent is kept (new child bones only)
_sys.path.insert(0, str(_Path(__file__).resolve().parent / "s17"))
import species17 as _S17  # noqa: E402

_S16.ALL16["pteranodon"] = _S17.pteranodon
for _sp in _S17.REFINE:
    _S16.ALL16[_sp] = _S17.refined(_S16.ALL16[_sp], _sp)

ACTIVE16 = set(_S16.ALL16)          # every species that has a 2.0.16 sculpt


def _s16(fn, old):
    import functools

    @functools.wraps(fn)
    def build():
        m = fn()
        # GeckoLib position keys (body bob) were tuned for 2.0.14 pixels: scale them with the new density
        h14 = old.__wrapped__().bounds()[1][1]
        m.px_k = m.height_ref / max(1.0, h14)
        return m
    return build


ALL = [_s16(_S16.ALL16[f.__name__], f) if f.__name__ in ACTIVE16 else f for f in ALL]
