#!/usr/bin/env python3
"""InGen Genes 2.0.30 - Deinonychus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Same method and painter as the Velociraptor (raptor_far29.py), with the 2.0.30 "meio termo": big boxes with
stepped-off edges (RC) mixed with medium and small pieces, never a pile of voxels.
Real animal (Ostrom 1969): ~3.3 m, hip ~0.9 m, robust deep skull with a STRAIGHT snout top (not dished like
Velociraptor), long arms with big hands and three large claws, big sickle claw, stiff tail; feathered (dromaeosaurid).

  py -3 scripts/pipeline/s26/deino_far30.py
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
WORK = ROOT / "docs" / "audit" / "s30"
SPECIES = "deinonychus"
TARGET_H = 1.55


def build(hip_y=26.0):
    m = Model(SPECIES, TARGET_H, shadow=0.8)
    m.add("body", None, (0, hip_y, 0), (-6, 0, 0), [
        *RC("hips", (11, 12, 13), (-5.5, -6.5, -8), "torso", 2),
        *RC("belly", (12, 13, 13), (-6, -9, 4), "torso", 2),
        *RC("chest", (11, 12, 8), (-5.5, -8, 16), "torso", 2),
        C("belly_keel", (8, 2, 11), (-4, -11, 5), "torso"),
        C("mantle", (8, 2, 26), (-4, 5, -8), "plume"),
    ])
    m.add("neck_1", "body", (0, 1, 23), (-42, 0, 0), [
        *RC("neck1", (7, 9, 9), (-3.5, -5, -1), "neck"),
        C("ruff", (9, 10, 4), (-4.5, -5.5, -1), "plume"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 8), (-12, 0, 0), [
        *RC("neck2", (6, 8, 8), (-3, -4.5, -1), "neck"),
    ])
    # head: deep, robust, straight-topped snout; pale feathered face, bare display skin on the snout
    m.add("head", "neck_2", (0, 0, 7), (55, 0, 0), [
        C("skull", (9, 8, 8), (-4.5, -3.5, -2), "skull"),
        C("masseter", (8, 3, 5), (-4, -6.5, -2), "jaw"),       # 2.0.37: closed cheek, the mouth ends here
        C("skull_cap", (7, 1, 7), (-3.5, 4.5, -1.5), "crown"),
        C("crest", (3, 2, 6), (-1.5, 5.5, -3.5), "crest"),
        C("crest_tip", (3, 1, 3), (-1.5, 7.5, -4.5), "crest"),
        C("jugal", (1, 3, 5), (4.5, -3, 0.5), "cheek"),
        C("jugal", (1, 3, 5), (-5.5, -3, 0.5), "cheek"),
        C("brow", (1, 1, 4), (3.5, 4.5, 2), "crown"),
        C("brow", (1, 1, 4), (-4.5, 4.5, 2), "crown"),
        C("snout", (7, 5, 7), (-3.5, -3.5, 6), "snout"),
        C("snout_tip", (5, 4, 6), (-2.5, -3.5, 13), "snout"),
        C("nose", (3, 1, 6), (-1.5, 0.5, 12.5), "snout"),
        C("teeth_up", (7, 1, 7), (-3.5, -4.5, 6.5), "teeth"),
        C("teeth_up_tip", (6, 1, 5), (-3, -4.5, 13.5), "teeth"),
    ])
    m.add("jaw", "head", (0, -3.5, -1), (2, 0, 0), [
        C("jaw_main", (6, 3, 11), (-3, -3, 0), "jaw"),
        C("jaw_front", (5, 2, 9), (-2.5, -2, 11), "jaw"),
        C("teeth_low", (4, 1, 9), (-2, 0, 10), "teeth"),
    ])
    m.add("tail_1", "body", (0, 1, -7), (4, 0, 0), [
        *RC("tail1", (9, 9, 16), (-4.5, -5, -16), "tail", 2),
        C("tail1_plume", (6, 1, 16), (-3, 4, -16), "plume"),
    ])
    m.add("tail_2", "tail_1", (0, 0, -15), (2, 0, 0), [
        *RC("tail2", (7, 7, 17), (-3.5, -3.5, -17), "tail"),
    ])
    m.add("tail_3", "tail_2", (0, 0, -16), (1, 0, 0), [
        *RC("tail3", (5, 5, 17), (-2.5, -2.5, -17), "tail"),
        C("vane3", (10, 1, 16), (-5, -0.5, -16.5), "vane"),
    ])
    m.add("tail_4", "tail_3", (0, 0, -16), (-1, 0, 0), [
        C("tail4", (4, 4, 16), (-2, -2, -16), "tail"),
        C("vane4", (12, 1, 18), (-6, -0.5, -19), "vane"),
    ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_arm", "body", (sx * 5.5, -3, 20), (-15, 0, 0), [
            C("arm_up", (3, 8, 4), (-1.5, -8, -2), "arm"),
            C("wing", (1, 7, 11), (1 if sx > 0 else -2, -6.5, -11.5), "wing"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -7.5, 0), (-70, 0, 0), [
            C("arm_low", (3, 8, 3), (-1.5, -8, -1.5), "arm"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -8, 0), (30, 0, 0), [
            C("palm", (3, 3, 2), (-1.5, -3, -1), "arm"),
            C("hclaw", (1, 4, 2), (-1.5, -6.5, -1), "claw"),
            C("hclaw", (1, 4, 2), (0.5, -6.5, -1), "claw"),
            C("hclaw_mid", (1, 3, 2), (-0.5, -5.5, -1), "claw"),
        ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 6, hip_y, 0), (-20, 0, 0), [
            *RC("thigh", (7, 13, 10), (-3.5, -10, -5), "thigh"),
            C("thigh_plume", (8, 7, 11), (-4, -4, -5.5), "plume"),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -9.5, -0.5), (50, 0, 0), [
            *RC("shin", (4, 12, 5), (-2, -12, -2.5), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -11.5, 0), (-40, 0, 0), [
            C("meta", (4, 8, 4), (-2, -8, -2), "foot"),
        ])
        inner = -3 if sx > 0 else 1
        m.add(f"{side}_toe", f"{side}_foot", (0, -7.5, 0), (10, 0, 0), [
            C("toe_pad", (4, 2, 8), (-2, -1.5, -1), "foot"),
            C("claw", (1, 1, 3), (-2, -1.5, 7), "claw"),
            C("claw", (1, 1, 3), (1, -1.5, 7), "claw"),
            C("sickle_base", (2, 3, 3), (inner, -1, 1), "foot"),
            C("sickle", (1, 4, 2), (inner + 0.5, 1, 3), "claw"),
            C("sickle_tip", (1, 2, 1), (inner + 0.5, 4, 2), "claw"),
        ])
    return m


def fit_ground():
    hip = 26.0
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


# Colours: unknown for Deinonychus. Analogues as for the Velociraptor (Microraptor iridescent black, Anchiornis,
# Sinosauropteryx). F&A gives it dark plumage, a pale face and a red snout; bare coloured facial skin is a real
# display trait in living birds (turkey, vultures, cassowary) and brighter in males. So the MALE has a bright red
# bare snout, a blue-black iridescent crest/wings/fan with pale bars; the FEMALE a dull pinkish-grey snout,
# brown/grey crest and wings in body tones, softer face.
PALETTES = {
    "forest": dict(base=(70, 56, 50), dark=(38, 32, 32), stripe=(22, 18, 18), belly=(156, 136, 120),
                   accent=(80, 92, 124), low=0.40, pattern="blotch"),
    "desert": dict(base=(128, 96, 66), dark=(88, 64, 44), stripe=(58, 40, 28), belly=(218, 194, 160),
                   accent=(156, 114, 72), low=0.56, pattern="band"),
    "arctic": dict(base=(112, 112, 118), dark=(62, 62, 68), stripe=(34, 34, 40), belly=(228, 228, 230),
                   accent=(124, 134, 156), low=0.47, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(crest=(64, 84, 140), wing=(26, 28, 42), bar=(120, 150, 206), eye=(232, 170, 40),
                           stripe_k=1.0, face=(206, 198, 188), snout=(150, 58, 50)),
    ("forest", False): dict(grey=(96, 82, 70), crest=(88, 72, 60), wing=(70, 58, 50), bar=(130, 112, 96),
                            eye=(184, 132, 60), stripe_k=0.5, face=(184, 172, 156), snout=(112, 92, 86)),
    ("desert", True): dict(crest=(206, 112, 48), wing=(62, 40, 30), bar=(232, 212, 172), eye=(240, 196, 50),
                           stripe_k=1.0, face=(214, 202, 180), snout=(164, 76, 52)),
    ("desert", False): dict(grey=(156, 132, 104), crest=(146, 112, 82), wing=(122, 94, 70), bar=(190, 164, 128),
                            eye=(196, 150, 64), stripe_k=0.5, face=(206, 190, 164), snout=(140, 112, 96)),
    ("arctic", True): dict(crest=(72, 92, 146), wing=(28, 30, 36), bar=(240, 240, 240), eye=(214, 184, 80),
                           stripe_k=0.9, face=(218, 218, 214), snout=(150, 60, 60)),
    ("arctic", False): dict(grey=(138, 136, 134), crest=(118, 116, 116), wing=(98, 98, 102), bar=(186, 184, 182),
                            eye=(170, 150, 90), stripe_k=0.45, face=(206, 204, 200), snout=(124, 112, 110)),
}


class DeinoPainter(RaptorPainter):
    eye_pz, eye_py = 5, 5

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
            DeinoPainter(m, variant, sex == "male").paint().save(tex_dir / f"{sex}_{variant}.png")
    (ASSETS / "geo" / "entity" / f"{SPECIES}.geo.json").write_text(
        json.dumps(G.geo_json(m), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (SRC / f"{SPECIES}.bbmodel").write_text(
        json.dumps(G.bbmodel(m, tex_dir / "male_forest.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    import blender_audit as BA
    WORK.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            n = f"{sex}_{variant}"
            DeinoPainter(m, variant, sex == "male").paint().save(WORK / f"{n}.png")
            BA.export_obj(m, f"{n}.png", WORK / f"{n}.obj", {}, {}, m.scale, 1.0)
    info = dict(scale=round(m.scale, 4), shadow=m.shadow, length_blocks=round((z1 - z0) * m.scale / 16, 2),
                height_blocks=round(y1 * m.scale / 16, 2), atlas=[m.tex_w, m.tex_h])
    (WORK / "info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()
