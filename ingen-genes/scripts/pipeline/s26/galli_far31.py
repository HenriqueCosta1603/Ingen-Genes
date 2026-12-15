#!/usr/bin/env python3
"""InGen Genes 2.0.31 - Gallimimus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Same method and painter as the Velociraptor (raptor_far29.py), with the 2.0.30 "meio termo": big boxes with
stepped-off edges (RC) mixed with medium and small pieces, never a pile of voxels.
Real animal: Gallimimus bullatus (Osmolska et al. 1972), ~6 m; ornithomimid = "ostrich mimic": small head with a
toothless beak and big eyes, very long neck, long running legs, long arms with straight claws. Feathered: Ornithomimus
specimens keep filaments, and adults pennaceous arm "wings" absent in juveniles (Zelenitsky et al. 2012), i.e. a
sexual-maturity display/brooding structure.

  py -3 scripts/pipeline/s26/galli_far31.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path.insert(0, str(PIPE))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import geckolib_export as G              # noqa: E402
import raptor_far29 as RF                # noqa: E402
from raptor_far29 import RC, RaptorPainter   # noqa: E402

ROOT = PIPE.parent.parent
ASSETS = ROOT / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes"
SRC = ROOT / "models_src"
WORK = ROOT / "docs" / "audit" / "s31"
SPECIES = "gallimimus"
TARGET_H = 3.0


def build(hip_y=30.0):
    m = Model(SPECIES, TARGET_H, shadow=1.0)
    m.add("body", None, (0, hip_y, 0), (-4, 0, 0), [
        *RC("hips", (12, 13, 14), (-6, -6, -8), "torso", 2),
        *RC("belly", (13, 14, 14), (-6.5, -9, 5), "torso", 2),
        *RC("chest", (11, 12, 8), (-5.5, -7, 18), "torso", 2),
        C("belly_keel", (9, 2, 12), (-4.5, -11, 6), "torso"),
        C("mantle", (9, 2, 26), (-4.5, 6, -8), "plume"),
    ])
    # very long neck in four bones (the animations use neck_1..4)
    m.add("neck_1", "body", (0, 2, 25), (-50, 0, 0), [
        *RC("neck1", (6, 8, 8), (-3, -4, -1), "neck"),
        C("ruff", (8, 9, 4), (-4, -4.5, -1), "plume"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 7), (-10, 0, 0), [*RC("neck2", (5, 7, 8), (-2.5, -3.5, -1), "neck")])
    m.add("neck_3", "neck_2", (0, 0, 7), (-5, 0, 0), [*RC("neck3", (5, 6, 8), (-2.5, -3, -1), "neck")])
    m.add("neck_4", "neck_3", (0, 0, 7), (0, 0, 0), [C("neck4", (4, 5, 7), (-2, -2.5, -1), "neck")])
    # small head, big eye, long flat toothless beak
    m.add("head", "neck_4", (0, 0, 6), (65, 0, 0), [
        C("skull", (6, 6, 6), (-3, -2.5, -2), "skull"),
        C("masseter", (5, 2, 4), (-2.5, -4.5, -2), "jaw"),       # 2.0.37: closed cheek, the mouth ends here
        C("skull_cap", (4, 1, 4), (-2, 3.5, -1), "crown"),
        C("brow", (1, 1, 3), (2, 3, 1), "crown"),
        C("brow", (1, 1, 3), (-3, 3, 1), "crown"),
        C("snout", (5, 4, 5), (-2.5, -2.5, 4), "snout"),
        C("beak", (4, 3, 4), (-2, -2.5, 9), "beak"),
        C("beak_tip", (3, 2, 2), (-1.5, -2.5, 13), "beak"),
    ])
    m.add("jaw", "head", (0, -2.5, -1), (2, 0, 0), [
        C("jaw_main", (4, 2, 9), (-2, -2, 0), "jaw"),
        C("jaw_beak", (3, 2, 6), (-1.5, -2, 9), "beak"),
    ])
    m.add("tail_1", "body", (0, 1, -7), (4, 0, 0), [
        *RC("tail1", (10, 10, 16), (-5, -5.5, -16), "tail", 2),
        C("tail1_plume", (6, 1, 16), (-3, 4.5, -16), "plume"),
    ])
    m.add("tail_2", "tail_1", (0, 0, -15), (2, 0, 0), [*RC("tail2", (8, 8, 17), (-4, -4, -17), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -16), (1, 0, 0), [
        *RC("tail3", (6, 6, 17), (-3, -3, -17), "tail"),
        C("vane3", (11, 1, 16), (-5.5, -0.5, -16.5), "vane"),
    ])
    m.add("tail_4", "tail_3", (0, 0, -16), (-1, 0, 0), [
        C("tail4", (4, 4, 16), (-2, -2, -16), "tail"),
        C("vane4", (13, 1, 18), (-6.5, -0.5, -19), "vane"),
    ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_arm", "body", (sx * 6, -3, 22), (-15, 0, 0), [
            C("arm_up", (3, 9, 4), (-1.5, -9, -2), "arm"),
            C("wing", (1, 8, 12), (1 if sx > 0 else -2, -7.5, -12.5), "wing"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -8.5, 0), (-55, 0, 0), [
            C("arm_low", (3, 9, 3), (-1.5, -9, -1.5), "arm"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -9, 0), (30, 0, 0), [
            C("palm", (3, 3, 2), (-1.5, -3, -1), "arm"),
            C("hclaw", (1, 4, 1), (-1.5, -6.5, -0.5), "claw"),
            C("hclaw", (1, 4, 1), (0.5, -6.5, -0.5), "claw"),
            C("hclaw_mid", (1, 4, 1), (-0.5, -6.5, -0.5), "claw"),
        ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 6.5, hip_y, 0), (-18, 0, 0), [
            *RC("thigh", (8, 15, 11), (-4, -12, -5.5), "thigh", 2),
            C("thigh_plume", (9, 7, 12), (-4.5, -4, -6), "plume"),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -11.5, -0.5), (45, 0, 0), [
            *RC("shin", (5, 16, 6), (-2.5, -16, -3), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -15.5, 0), (-38, 0, 0), [
            C("meta", (4, 13, 4), (-2, -13, -2), "foot"),
        ])
        m.add(f"{side}_toe", f"{side}_foot", (0, -12.5, 0), (7, 0, 0), [
            C("toe_pad", (5, 2, 9), (-2.5, -1.5, -1), "foot"),
            C("claw", (1, 1, 2), (-2.5, -1.5, 8), "claw"),
            C("claw", (1, 1, 2), (-0.5, -1.5, 8), "claw"),
            C("claw", (1, 1, 2), (1.5, -1.5, 8), "claw"),
        ])
    return m


def fit_ground():
    hip = 30.0
    for _ in range(6):
        m = build(hip)
        (_, y0, _), _ = m.bounds()
        if abs(y0) < 0.02:
            break
        hip -= y0
    m = build(hip)
    m.height_ref = m.bounds()[1][1]
    m.finalize()
    return m, hip


# Colours: unknown for Gallimimus. Its living analogue is the ostrich, the bird it is named after: males are black
# with white wing and tail plumes and a pink-red bill/face in the breeding season, females grey-brown and cryptic.
# Ornithomimus adults grew arm "wings" juveniles lacked (Zelenitsky 2012): a display structure, coloured on males.
PALETTES = {
    "forest": dict(base=(92, 74, 60), dark=(52, 42, 36), stripe=(34, 28, 24), belly=(196, 180, 160),
                   accent=(120, 96, 70), low=0.40, pattern="blotch"),
    "desert": dict(base=(176, 140, 100), dark=(130, 100, 70), stripe=(92, 68, 46), belly=(238, 224, 196),
                   accent=(196, 160, 110), low=0.56, pattern="band"),
    "arctic": dict(base=(150, 146, 140), dark=(96, 94, 92), stripe=(60, 58, 58), belly=(236, 234, 230),
                   accent=(170, 166, 160), low=0.47, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(tint=((30, 26, 26), 0.6), crest=(60, 50, 46), wing=(232, 228, 220), bar=(244, 242, 236),
                           eye=(96, 56, 30), stripe_k=0.8, face=(150, 120, 112), snout=(176, 100, 92), beak=(196, 112, 96)),
    ("forest", False): dict(grey=(120, 108, 96), crest=(96, 84, 74), wing=(120, 106, 92), bar=(170, 156, 138),
                            eye=(80, 54, 36), stripe_k=0.5, face=(140, 128, 116), snout=(120, 104, 96), beak=(84, 74, 66)),
    ("desert", True): dict(tint=((44, 36, 32), 0.5), crest=(80, 64, 52), wing=(236, 232, 222), bar=(248, 246, 240),
                           eye=(100, 60, 30), stripe_k=0.8, face=(180, 140, 120), snout=(190, 112, 96), beak=(208, 124, 100)),
    ("desert", False): dict(grey=(168, 148, 120), crest=(150, 128, 100), wing=(170, 150, 120), bar=(206, 190, 160),
                            eye=(90, 60, 40), stripe_k=0.5, face=(196, 180, 156), snout=(160, 140, 120), beak=(110, 96, 82)),
    ("arctic", True): dict(tint=((28, 28, 32), 0.55), crest=(60, 60, 66), wing=(240, 240, 238), bar=(250, 250, 248),
                           eye=(90, 60, 40), stripe_k=0.7, face=(160, 130, 126), snout=(176, 104, 100), beak=(196, 116, 106)),
    ("arctic", False): dict(grey=(144, 140, 136), crest=(120, 118, 116), wing=(150, 148, 144), bar=(200, 198, 194),
                            eye=(80, 60, 44), stripe_k=0.45, face=(190, 188, 184), snout=(140, 132, 128), beak=(96, 92, 88)),
}


class GalliPainter(RaptorPainter):
    eye_pz, eye_py = 4, 4

    def __init__(self, m, variant, male):
        RF.PALETTES, RF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)


def main():
    m, hip = fit_ground()
    (x0, y0, z0), (x1, y1, z1) = m.bounds()
    print(f"hip={hip:.2f} bounds x {x0:.1f}..{x1:.1f}  y {y0:.2f}..{y1:.1f}  z {z0:.1f}..{z1:.1f}  "
          f"atlas {m.tex_w}x{m.tex_h} scale {m.scale:.4f} -> length {(z1 - z0) * m.scale / 16:.2f} blocks")
    tex_dir = ASSETS / "textures" / "entity" / SPECIES
    tex_dir.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            GalliPainter(m, variant, sex == "male").paint().save(tex_dir / f"{sex}_{variant}.png")
    (ASSETS / "geo" / "entity" / f"{SPECIES}.geo.json").write_text(
        json.dumps(G.geo_json(m), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (SRC / f"{SPECIES}.bbmodel").write_text(
        json.dumps(G.bbmodel(m, tex_dir / "male_forest.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    import blender_audit as BA
    WORK.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            n = f"{sex}_{variant}"
            GalliPainter(m, variant, sex == "male").paint().save(WORK / f"{n}.png")
            BA.export_obj(m, f"{n}.png", WORK / f"{n}.obj", {}, {}, m.scale, 1.0)
    info = dict(scale=round(m.scale, 4), shadow=m.shadow, length_blocks=round((z1 - z0) * m.scale / 16, 2),
                height_blocks=round(y1 * m.scale / 16, 2), atlas=[m.tex_w, m.tex_h])
    (WORK / "info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()
