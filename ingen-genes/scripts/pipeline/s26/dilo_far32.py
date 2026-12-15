#!/usr/bin/env python3
"""InGen Genes 2.0.32 - Dilophosaurus in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Method: body, then head, then researched variants; 2.0.30 "meio termo" cubes (RC). Scaly skin painter of the T. rex.
Real animal (Marsh & Rowe 2020, J. Paleontology): one large (~7 m) crested theropod of the Kayenta Formation; TWO thin
parallel nasolacrimal crests from the nose to behind the eye (premaxilla ridge + tall nasal + lacrimal, pneumatic,
"less lizard, more bird"); a notch (subnarial gap) between the premaxilla and the maxilla; long arms with
grasping hands; no frill, no venom (those are film inventions).

  py -3 scripts/pipeline/s26/dilo_far32.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path.insert(0, str(PIPE))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import geckolib_export as G              # noqa: E402
import trex_far26 as TF                  # noqa: E402
from trex_far26 import FarPainter, h, lit   # noqa: E402
from raptor_far29 import RC              # noqa: E402

ROOT = PIPE.parent.parent
ASSETS = ROOT / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes"
SRC = ROOT / "models_src"
WORK = ROOT / "docs" / "audit" / "s32"
SPECIES = "dilophosaurus"
TARGET_H = 2.5


def build(hip_y=24.0):
    m = Model(SPECIES, TARGET_H, shadow=1.0)
    m.add("body", None, (0, hip_y, 0), (-5, 0, 0), [
        *RC("hips", (11, 12, 12), (-5.5, -6, -8), "torso", 2),
        *RC("belly", (12, 13, 12), (-6, -8, 3), "torso", 2),
        *RC("chest", (10, 11, 7), (-5, -6.5, 14), "torso", 2),
        C("back_ridge", (4, 1, 22), (-2, 6, -7), "ridge"),
        C("belly_keel", (8, 2, 10), (-4, -10, 4), "torso"),
    ])
    m.add("neck_1", "body", (0, 2, 20), (-40, 0, 0), [
        *RC("neck1", (7, 9, 9), (-3.5, -5, -1), "neck"),
        C("throat", (5, 2, 7), (-2.5, -6.5, -0.5), "neck"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 8), (-10, 0, 0), [
        *RC("neck2", (6, 8, 8), (-3, -4.5, -1), "neck"),
    ])
    # long low head, twin crests, notch between the premaxilla and the maxilla
    head = [
        C("dskull", (9, 8, 9), (-4.5, -3.5, -2.5), "skull"),
        C("masseter", (9, 3, 6), (-4.5, -6.5, -2.5), "jaw"),       # 2.0.37: closed cheek, the mouth ends here
        C("skull_cap", (7, 1, 8), (-3.5, 4.5, -2), "skull"),
        C("jugal", (1, 2, 6), (4.5, -2, 0), "cheek"),
        C("jugal", (1, 2, 6), (-5.5, -2, 0), "cheek"),
        C("snout", (8, 5, 8), (-4, -3.5, 6.5), "snout"),
        C("premax", (6, 5, 5), (-3, -4, 14.5), "snout"),       # lower than the maxilla: the notch
        C("teeth_up", (8, 1, 7), (-4, -4.5, 7), "teeth"),
        C("teeth_up_tip", (6, 1, 5), (-3, -5, 14.5), "teeth"),
    ]
    for x in (1.5, -2.5):   # the two parallel crests, arching up over the eyes
        head += [C("crest_a", (1, 3, 9), (x, 4.5, 0), "horn"),
                 C("crest_b", (1, 3, 9), (x, 1.5, 7), "horn"),
                 C("crest_c", (1, 1, 6), (x, 7.5, 1.5), "horn")]
    m.add("head", "neck_2", (0, 0, 7), (50, 0, 0), head)
    m.add("jaw", "head", (0, -3.5, -1), (2, 0, 0), [
        C("jaw_main", (7, 3, 12), (-3.5, -3, 0), "jaw"),
        C("jaw_front", (6, 2, 8), (-3, -2, 12), "jaw"),
        C("teeth_low", (5, 1, 9), (-2.5, 0, 10), "teeth"),
    ])
    m.add("tail_1", "body", (0, 1, -7), (4, 0, 0), [
        *RC("tail1", (10, 10, 17), (-5, -5.5, -17), "tail", 2),
        C("tail1_ridge", (4, 1, 17), (-2, 4.5, -17), "ridge"),
    ])
    m.add("tail_2", "tail_1", (0, 0, -16), (2, 0, 0), [*RC("tail2", (8, 8, 18), (-4, -4, -18), "tail")])
    m.add("tail_3", "tail_2", (0, 0, -17), (1, 0, 0), [*RC("tail3", (6, 6, 18), (-3, -3, -18), "tail")])
    m.add("tail_4", "tail_3", (0, 0, -17), (-1, 0, 0), [C("tail4", (4, 4, 18), (-2, -2, -18), "tail")])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_arm", "body", (sx * 5, -3, 17), (-20, 0, 0), [
            C("arm_up", (3, 8, 4), (-1.5, -8, -2), "arm"),
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -7.5, 0), (-60, 0, 0), [
            C("arm_low", (3, 7, 3), (-1.5, -7, -1.5), "arm"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -7, 0), (35, 0, 0), [
            C("palm", (3, 2, 2), (-1.5, -2, -1), "arm"),
            C("finger", (1, 3, 1), (-1.5, -4.5, -0.5), "claw"),
            C("finger", (1, 3, 1), (-0.5, -4.5, -0.5), "claw"),
            C("finger", (1, 3, 1), (0.5, -4.5, -0.5), "claw"),
        ])
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 6, hip_y, 0), (-18, 0, 0), [
            *RC("thigh", (7, 14, 11), (-3.5, -11, -5.5), "thigh", 2),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -10.5, -0.5), (45, 0, 0), [
            *RC("shin", (5, 13, 6), (-2.5, -13, -3), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -12.5, 0), (-35, 0, 0), [
            C("meta", (4, 10, 4), (-2, -10, -2), "foot"),
        ])
        m.add(f"{side}_toe", f"{side}_foot", (0, -9.5, 0), (6, 0, 0), [
            C("toe_pad", (6, 2, 9), (-3, -1.5, -1), "foot"),
            C("claw", (1, 2, 2), (-3, -1.5, 8), "claw"),
            C("claw", (1, 2, 2), (-0.5, -1.5, 8), "claw"),
            C("claw", (1, 2, 2), (2, -1.5, 8), "claw"),
            C("dewclaw", (1, 1, 2), (-4, -0.5, -1), "claw"),
        ])
    return m


def fit_ground():
    hip = 24.0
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


# Colours: unknown. The crests are the display organ (thin, pneumatic, useless as weapons; Marsh & Rowe 2020), so
# as in crested living birds and lizards the MALE carries bright crests (and a coloured cheek) plus strong bands;
# the FEMALE is cryptic with crests in skin tones. Kayenta = semi-arid floodplain; regions follow countershading.
PALETTES = {
    "forest": dict(base=(96, 88, 54), dark=(58, 56, 34), stripe=(38, 36, 22), belly=(182, 170, 128),
                   accent=(150, 120, 50), low=0.40, pattern="blotch"),
    "desert": dict(base=(176, 128, 74), dark=(132, 90, 50), stripe=(96, 58, 30), belly=(232, 210, 166),
                   accent=(200, 150, 80), low=0.56, pattern="band"),
    "arctic": dict(base=(128, 124, 114), dark=(80, 80, 76), stripe=(56, 56, 54), belly=(224, 222, 214),
                   accent=(170, 164, 150), low=0.47, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(display=(204, 150, 40), display2=(224, 70, 30), eye=(240, 190, 40), stripe_k=1.0),
    ("forest", False): dict(grey=(104, 96, 76), display=(110, 100, 70), display2=(120, 100, 72), eye=(180, 140, 60), stripe_k=0.45),
    ("desert", True): dict(display=(200, 62, 40), display2=(236, 124, 30), eye=(246, 200, 50), stripe_k=1.0),
    ("desert", False): dict(grey=(160, 136, 106), display=(150, 112, 80), display2=(164, 132, 96), eye=(196, 150, 60), stripe_k=0.45),
    ("arctic", True): dict(display=(220, 210, 190), display2=(200, 40, 40), eye=(150, 200, 220), stripe_k=0.9),
    ("arctic", False): dict(grey=(140, 136, 130), display=(150, 144, 136), display2=(150, 136, 130), eye=(120, 150, 160), stripe_k=0.4),
}


class DiloPainter(FarPainter):
    def __init__(self, m, variant, male):
        TF.PALETTES, TF.SEX = PALETTES, SEX
        super().__init__(m, variant, male)

    def texel(self, part, c, face, i, j, rw, rh):
        if c.key == "dskull" and face in ("east", "west"):
            nx, ny, nz = P.texel_info(face, i, j, rw, rh)
            pz, py = int(nz * c.d), int(ny * c.h)
            if (pz, py) in ((6, 4), (6, 5)):
                return self.eye
            if (pz, py) in ((7, 4), (7, 5)):
                return (16, 10, 8)
            if (pz == 8 and py == 4) or (5 <= pz <= 7 and py == 3):
                return lit(self.stripe, 0.7)                   # dark socket under / in front of the eye
            if 4 <= pz <= 8 and py == 6:
                return lit(self.stripe, 0.85)                  # brow shadow under the crest
            if py == 0:
                return lit(self.stripe, 0.8)                   # lip line
        if c.key == "snout" and face in ("east", "west"):
            nx, ny, nz = P.texel_info(face, i, j, rw, rh)
            if (int(nz * c.d), int(ny * c.h)) == (c.d - 2, c.h - 3):     # only the premaxilla has the nostril
                wx, wy, wz = self.world_point(part, c, nx, ny, nz)
                return self.skin("snout", face, nx, ny, nz, wx, wy, wz, i, j, c.key, rh)
        if c.key == "premax" and face in ("east", "west"):
            nx, ny, nz = P.texel_info(face, i, j, rw, rh)
            pz, py = int(nz * c.d), int(ny * c.h)
            if pz == c.d - 2 and py == c.h - 2:
                return (24, 14, 10)                            # nostril
        return super().texel(part, c, face, i, j, rw, rh)


def main():
    m, hip = fit_ground()
    (x0, y0, z0), (x1, y1, z1) = m.bounds()
    print(f"hip={hip:.2f} bounds z {z0:.1f}..{z1:.1f} atlas {m.tex_w}x{m.tex_h} scale {m.scale:.4f} "
          f"-> length {(z1 - z0) * m.scale / 16:.2f} blocks")
    tex_dir = ASSETS / "textures" / "entity" / SPECIES
    tex_dir.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            DiloPainter(m, variant, sex == "male").paint().save(tex_dir / f"{sex}_{variant}.png")
    (ASSETS / "geo" / "entity" / f"{SPECIES}.geo.json").write_text(
        json.dumps(G.geo_json(m), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (SRC / f"{SPECIES}.bbmodel").write_text(
        json.dumps(G.bbmodel(m, tex_dir / "male_forest.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    import blender_audit as BA
    WORK.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            n = f"{sex}_{variant}"
            DiloPainter(m, variant, sex == "male").paint().save(WORK / f"{n}.png")
            BA.export_obj(m, f"{n}.png", WORK / f"{n}.obj", {}, {}, m.scale, 1.0)
    info = dict(scale=round(m.scale, 4), shadow=m.shadow, length_blocks=round((z1 - z0) * m.scale / 16, 2),
                height_blocks=round(y1 * m.scale / 16, 2), atlas=[m.tex_w, m.tex_h])
    (WORK / "info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()
