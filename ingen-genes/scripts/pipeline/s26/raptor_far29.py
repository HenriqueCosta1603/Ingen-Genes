#!/usr/bin/env python3
"""InGen Genes 2.0.29 - Velociraptor in the "Fossils and Archeology Revival" style (docs/direcao-visual-far.md).

Same method as the T. rex (trex_far26.py): straight GeckoLib cubes, 1:1 pixel skin, body first, then the head,
then researched dimorphism + regional variants. Feathered, as the real animal (quill knobs on the ulna,
Turner, Makovicky & Norell 2007): arm wings, feathered body and thighs, tail fan, small crest, scaly snout and feet.

  py -3 scripts/pipeline/s26/raptor_far29.py   -> geo, 6 textures, bbmodel, OBJ + info for Blender

Bone names keep the ones the animations use (body, neck_1/2, head, jaw, tail_1..4, l_/r_ thigh shin foot toe arm).
Authoring space: x lateral, y UP, z FORWARD; pivots relative to the parent pivot; rx>0 = front goes down.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path.insert(0, str(PIPE))
sys.path.insert(0, str(HERE))
from model_dsl import Model, C          # noqa: E402
import paint as P                        # noqa: E402
import geckolib_export as G              # noqa: E402
from trex_far26 import FarPainter, h, mix, lit, MOUTH, GUM, TOOTH, CLAW   # noqa: E402

ROOT = PIPE.parent.parent
ASSETS = ROOT / "common" / "src" / "main" / "resources" / "assets" / "ingen_genes"
SRC = ROOT / "models_src"
WORK = ROOT / "docs" / "audit" / "s29"
SPECIES = "velociraptor"
TARGET_H = 0.95          # blocks to the top of the head (real: ~0.5 m at the hip, ~2 m long)


def RC(key, size, at, role, b=1):
    """2.0.30 "meio termo": a big box with its long edges stepped off by a medium box (octagon-like section),
    so the shape reads rounder without turning into a pile of small voxels."""
    w, h, d = size
    x, y, z = at
    return [C(key, (w, h - 2 * b, d), (x, y + b, z), role), C(key + "_r", (w - 2 * b, h, d), (x + b, y, z), role)]


def build(hip_y=18.0):
    m = Model(SPECIES, TARGET_H, shadow=0.55)
    # ---------------------------------------------------------------- body: slim, level, feathered
    m.add("body", None, (0, hip_y, 0), (-6, 0, 0), [
        *RC("hips", (8, 9, 10), (-4, -5, -6), "torso", 2),
        *RC("belly", (9, 10, 10), (-4.5, -7, 3), "torso", 2),
        *RC("chest", (8, 9, 6), (-4, -6, 12), "torso", 2),
        C("belly_keel", (7, 2, 9), (-3.5, -9, 4), "torso"),
        C("mantle", (6, 2, 20), (-3, 4, -6), "plume"),            # down/contour feathers along the back
    ])
    # ---------------------------------------------------------------- neck: S-curve, feather ruff
    m.add("neck_1", "body", (0, 1, 17), (-45, 0, 0), [
        *RC("neck1", (5, 7, 7), (-2.5, -4, -1), "neck"),
        C("ruff", (7, 8, 3), (-3.5, -4.5, -1), "plume"),
    ])
    m.add("neck_2", "neck_1", (0, 0, 6), (-12, 0, 0), [
        *RC("neck2", (5, 6, 6), (-2.5, -3.5, -1), "neck"),
    ])
    # ---------------------------------------------------------------- head: long, low, dished snout
    # (skull ~ 1/9 of the body in the real animal, larger here as in F&A), mask over the eye, small crest
    m.add("head", "neck_2", (0, 0, 5), (57, 0, 0), [
        C("skull", (7, 7, 7), (-3.5, -3, -2), "skull"),
        C("masseter", (6, 2, 4), (-3, -5, -2), "jaw"),       # 2.0.37: closed cheek, the mouth ends here
        C("skull_cap", (5, 1, 5), (-2.5, 4, -1.5), "crown"),
        C("crest", (2, 2, 5), (-1, 5, -3), "crest"),
        C("crest_tip", (2, 1, 3), (-1, 7, -4), "crest"),
        C("jugal", (1, 3, 5), (3.5, -2, 0), "cheek"),
        C("jugal", (1, 3, 5), (-4.5, -2, 0), "cheek"),
        C("snout", (5, 4, 5), (-2.5, -3, 5), "snout"),            # long, low, narrow, tapering
        C("snout_tip", (4, 3, 5), (-2, -3, 10), "snout"),
        C("nose", (2, 1, 2), (-1, 0, 13), "snout"),              # slight upturn at the tip (dished snout)
        C("teeth_up", (5, 1, 5), (-2.5, -4, 6), "teeth"),
        C("teeth_up_tip", (4, 1, 4), (-2, -4, 11), "teeth"),
    ])
    m.add("jaw", "head", (0, -3, -1), (2, 0, 0), [
        C("jaw_main", (4, 2, 9), (-2, -2, 0), "jaw"),
        C("jaw_front", (3, 2, 7), (-1.5, -2, 9), "jaw"),
        C("teeth_low", (2, 1, 7), (-1, 0, 8), "teeth"),
    ])
    # ---------------------------------------------------------------- tail: long, stiff, feather fan at the end
    m.add("tail_1", "body", (0, 1, -5), (4, 0, 0), [
        *RC("tail1", (7, 7, 12), (-3.5, -4, -12), "tail"),
        C("tail1_plume", (5, 1, 12), (-2.5, 3, -12), "plume"),
    ])
    m.add("tail_2", "tail_1", (0, 0, -11), (2, 0, 0), [
        *RC("tail2", (5, 5, 13), (-2.5, -3, -13), "tail"),
    ])
    m.add("tail_3", "tail_2", (0, 0, -12), (1, 0, 0), [
        C("tail3", (4, 4, 13), (-2, -2.5, -13), "tail"),
        C("vane3", (8, 1, 12), (-4, -1, -12.5), "vane"),
    ])
    m.add("tail_4", "tail_3", (0, 0, -12), (-1, 0, 0), [
        C("tail4", (3, 3, 12), (-1.5, -2, -12), "tail"),
        C("vane4", (10, 1, 14), (-5, -1, -15), "vane"),
    ])
    # ---------------------------------------------------------------- arms: folded wings (quill knobs on the ulna)
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_arm", "body", (sx * 4, -2, 15), (-20, 0, 0), [
            C("arm_up", (2, 6, 3), (-1, -6, -1.5), "arm"),
            C("wing", (1, 5, 8), (0.5 if sx > 0 else -1.5, -4.5, -8.5), "wing"),   # folded wing on the flank
        ])
        m.add(f"{side}_forearm", f"{side}_arm", (0, -5.5, 0), (-70, 0, 0), [
            C("arm_low", (2, 6, 2), (-1, -6, -1), "arm"),
        ])
        m.add(f"{side}_hand", f"{side}_forearm", (0, -6, 0), (30, 0, 0), [
            C("finger", (1, 3, 1), (-1, -3, 0), "claw"),
            C("finger", (1, 3, 1), (0, -3, 0), "claw"),
        ])
    # ---------------------------------------------------------------- legs: feathered thigh, long scaly shank,
    # toe II with the raised sickle claw
    for side, sx in (("l", 1), ("r", -1)):
        m.add(f"{side}_thigh", None, (sx * 4.5, hip_y, 0), (-20, 0, 0), [
            *RC("thigh", (5, 10, 7), (-2.5, -8, -3.5), "thigh"),
            C("thigh_plume", (6, 5, 8), (-3, -3, -4), "plume"),
        ])
        m.add(f"{side}_shin", f"{side}_thigh", (0, -7, -0.5), (50, 0, 0), [
            C("shin", (3, 9, 4), (-1.5, -9, -2), "shin"),
        ])
        m.add(f"{side}_foot", f"{side}_shin", (0, -8.5, 0), (-40, 0, 0), [
            C("meta", (3, 6, 3), (-1.5, -6, -1.5), "foot"),
        ])
        inner = -2.5 if sx > 0 else 1.5
        m.add(f"{side}_toe", f"{side}_foot", (0, -5.5, 0), (10, 0, 0), [
            C("toe_pad", (3, 2, 6), (-1.5, -1.5, -1), "foot"),
            C("claw", (1, 1, 2), (-1.5, -1.5, 5), "claw"),
            C("claw", (1, 1, 2), (0.5, -1.5, 5), "claw"),
            C("sickle_base", (1, 2, 2), (inner, -1, 1), "foot"),
            C("sickle", (1, 3, 1), (inner, 0.5, 2.5), "claw"),
            C("sickle_tip", (1, 1, 1), (inner, 2.5, 1.5), "claw"),
        ])
    return m


def fit_ground():
    hip = 18.0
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


# ==================================================================== colours (research, see docs/direcao-visual-far.md)
# No Velociraptor colour is known. Closest evidence: Sinosauropteryx (2010/2017: rufous, countershaded, banded tail,
# dark BANDIT MASK through the eye), Anchiornis (2010: grey-black body, white wings with black spangles, RUFOUS
# CROWN), Microraptor (2012: iridescent black). In living birds the sexes differ in the DISPLAY plumage: crown/crest,
# wing and tail feathers. So: MALE = coloured crest, black-and-white barred wings and tail fan, crisp body pattern,
# deep black mask; FEMALE = cryptic brown/grey crest, wings and fan in body tones with faint bars, softer mask.
# Regions follow the same countershading rule as the T. rex.
PALETTES = {
    "forest": dict(base=(128, 60, 36), dark=(76, 36, 24), stripe=(46, 24, 18), belly=(196, 158, 118),
                   accent=(176, 96, 42), low=0.40, pattern="blotch"),
    "desert": dict(base=(184, 134, 80), dark=(140, 96, 56), stripe=(104, 62, 34), belly=(236, 214, 172),
                   accent=(208, 160, 92), low=0.56, pattern="band"),
    "arctic": dict(base=(146, 140, 132), dark=(94, 90, 88), stripe=(58, 56, 58), belly=(232, 230, 224),
                   accent=(180, 174, 164), low=0.47, pattern="saddle"),
}
SEX = {
    ("forest", True): dict(crest=(206, 50, 30), wing=(36, 28, 28), bar=(236, 230, 214), eye=(242, 168, 36), stripe_k=1.0),
    ("forest", False): dict(grey=(112, 92, 72), crest=(110, 72, 50), wing=(92, 66, 48), bar=(150, 120, 92), eye=(190, 130, 50), stripe_k=0.5),
    ("desert", True): dict(crest=(220, 100, 36), wing=(72, 42, 28), bar=(240, 222, 182), eye=(246, 200, 50), stripe_k=1.0),
    ("desert", False): dict(grey=(164, 140, 110), crest=(150, 112, 80), wing=(140, 106, 76), bar=(196, 170, 132), eye=(200, 156, 64), stripe_k=0.5),
    ("arctic", True): dict(crest=(196, 40, 40), wing=(30, 30, 34), bar=(242, 242, 238), eye=(214, 184, 80), stripe_k=0.9),
    ("arctic", False): dict(grey=(144, 140, 134), crest=(124, 112, 108), wing=(110, 106, 102), bar=(190, 186, 180), eye=(170, 150, 90), stripe_k=0.45),
}
SCALE_SKIN = (112, 108, 104)        # bare skin of the snout and feet (F&A grey snout)


class RaptorPainter(FarPainter):
    def __init__(self, m, variant, male):
        self.m = m
        pal, sx = PALETTES[variant], SEX[(variant, male)]
        base, dark, stripe, belly = pal["base"], pal["dark"], pal["stripe"], pal["belly"]
        if not male:
            g = sx["grey"]
            base, dark = mix(base, g, 0.55), mix(dark, g, 0.4)
            stripe, belly = mix(stripe, dark, 0.5), mix(belly, g, 0.3)
        if "tint" in sx:                    # 2.0.31: whole-body dimorphism (e.g. ostrich-like dark males)
            t, k = sx["tint"]
            base, dark, stripe = mix(base, t, k), mix(dark, t, k * 0.8), mix(stripe, t, k * 0.5)
        self.base, self.dark, self.stripe, self.belly = base, dark, stripe, belly
        self.beak = sx.get("beak", (70, 62, 56))
        self.accent = pal["accent"] if male else mix(pal["accent"], base, 0.6)
        self.low, self.pattern, self.stripe_k = pal["low"], pal["pattern"], sx["stripe_k"]
        self.crest, self.wing, self.bar, self.eye = sx["crest"], sx["wing"], sx["bar"], sx["eye"]
        self.mask = (22, 16, 14) if male else mix(dark, (30, 24, 20), 0.6)
        self.scale_skin = mix(SCALE_SKIN, dark, 0.25 if male else 0.45)
        self.snout_skin = mix(self.scale_skin, dark, 0.25)
        self.face = sx.get("face")          # None = dark bandit mask (Velociraptor); a colour = pale face
        if "snout" in sx:
            self.snout_skin = sx["snout"]
        self.male = male

    def feather(self, col, face, i, j, rh):
        """Shingled feathers: every 3rd row shaded, the row below lit (overlapping tips)."""
        if face in ("top", "bottom"):
            return lit(col, 0.9 if (i + 2 * j) % 5 == 0 else 1.0)
        if j % 3 == 2:
            return lit(col, 0.82)
        if j % 3 == 0:
            return lit(col, 1.06)
        return col

    def texel(self, part, c, face, i, j, rw, rh):
        nx, ny, nz = P.texel_info(face, i, j, rw, rh)
        wx, wy, wz = self.world_point(part, c, nx, ny, nz)
        role = c.role
        side = face in ("east", "west")
        pz, py = int(nz * c.d), int(ny * c.h)
        if role == "claw":
            f = 0.85 + 0.2 * (ny if face not in ("top", "bottom") else 1.0)
            return lit(CLAW, f * (0.95 + 0.08 * h(i, j, c.w)))
        if role == "beak":                    # keratin beak: lighter on top, darker cutting edge
            if face == "bottom":
                return lit(MOUTH, 0.8)
            f = 1.08 if face == "top" else (0.8 if (side and py == 0) else 0.95)
            return lit(self.beak, f * (0.94 + 0.1 * h(i, j)))
        if role == "teeth":
            upper = c.key.startswith("teeth_up")
            if face == ("top" if upper else "bottom"):
                return MOUTH
            if face == ("bottom" if upper else "top"):
                return lit(TOOTH, 0.9) if (i + j) % 2 == 0 else lit(MOUTH, 0.75)
            if (j == 0) if upper else (j == rh - 1):
                return GUM
            return lit(MOUTH, 0.7) if i % 2 == 1 else lit(TOOTH, 0.9 + 0.1 * h(i, j, 3))
        if role == "jaw" and face == "top":
            return lit(MOUTH, 0.9 + 0.15 * h(i, j))
        if role == "snout" and face == "bottom":
            return lit(MOUTH, 0.75 + 0.15 * h(i, j))
        if role in ("crest", "crown"):
            col = self.crest if (role == "crest" or self.male) else mix(self.dark, self.crest, 0.5)
            if role == "crown":
                col = mix(self.dark, self.crest, 0.65 if self.male else 0.3)
            return self.feather(lit(col, 0.92 + 0.14 * h(i, j)), face, i, j, rh)
        if role == "cheek":
            if self.face is not None:
                return self.feather(lit(self.face, 0.92 + 0.12 * h(i, j)), face, i, j, rh)
            return self.feather(lit(mix(self.base, self.belly, 0.45), 0.92 + 0.14 * h(i, j)), face, i, j, rh)
        if role == "wing":                    # folded wing: primaries along y, separated along z, pale tips
            if face in ("top", "bottom", "front", "back"):
                return lit(self.wing, 0.8)
            if j >= rh - 1:
                return lit(self.bar, 0.95)                    # feather tips
            col = self.wing
            band = (j == rh // 2) if self.male else (j % 4 == 1 and i % 2 == 0)
            if band:
                col = mix(col, self.bar, 0.8 if self.male else 0.4)
            if i % 2 == 1:
                col = lit(col, 0.78)                          # shaft line between feathers
            return lit(col, 0.94 + 0.1 * h(i, j))
        if role == "vane":                    # tail fan seen from above: feathers along z, pale tips at the back
            if face not in ("top", "bottom"):
                return lit(self.wing, 0.75)
            if face == "bottom":
                return lit(mix(self.wing, self.belly, 0.5), 0.9)
            if j == 0:
                return lit(self.bar, 0.95)
            col = self.wing if (self.male or j % 4 != 2) else mix(self.wing, self.bar, 0.4)
            if self.male and j % 4 == 2:
                col = mix(self.wing, self.bar, 0.7)                               # black-and-white barred fan (display)
            if i % 2 == 1:
                col = lit(col, 0.8)
            return lit(col, 0.94 + 0.1 * h(i, j))
        if role in ("snout",) or role in ("shin", "foot"):
            col = self.snout_skin if role == "snout" else mix(self.scale_skin, self.dark, 0.35)
            f = 0.9 + 0.15 * h(int(wx * 2), int(wy * 2), int(wz * 2), 5)
            if (i + 2 * j) % 4 == 0:
                f *= 0.86                                     # scale rows
            if role == "snout" and side:
                if c.key == "snout_tip" and pz == c.d - 2 and py == c.h - 2:
                    return (20, 14, 12)                       # nostril
                if c.key == "snout" and pz <= 1 and 1 <= py <= 2 and self.face is None:
                    return lit(self.mask, 1.0 + 0.2 * h(i, j))   # mask runs onto the snout base
            if role == "snout" and face == "top":
                f *= 1.08
            if role in ("shin", "foot") and face == "bottom":
                f *= 0.7
            return lit(col, f)
        col = self.skin(role if role not in ("plume", "skull", "arm") else "torso", face, nx, ny, nz,
                        wx, wy, wz, i, j, c.key, rh)
        if role in ("plume", "torso", "neck", "tail", "thigh", "arm", "skull"):
            col = self.feather(col, face, i, j, rh)
        if role == "jaw" and side:
            if py == c.h - 1:
                return lit(self.mask, 1.1)
            col = mix(col, self.belly, 0.35)
        if c.key == "skull" and side and self.face is not None:
            ey = getattr(self, "eye_py", 4)
            ez = getattr(self, "eye_pz", 4)
            if (pz, py) in ((ez - 1, ey), (ez, ey), (ez - 1, ey - 1)):
                return self.eye
            if (pz, py) == (ez, ey - 1):
                return (14, 10, 8)
            if (ez - 2 <= pz <= ez + 1 and ey - 2 <= py <= ey + 1) or (pz >= ez - 1 and py < ey - 1):
                return lit(self.face, 0.92 + 0.12 * h(i, j))     # pale face around the eye and cheek
            return col
        if c.key == "skull" and side:
            # bandit mask through the eye (Sinosauropteryx), big amber eye
            if (pz, py) in ((3, 4), (4, 4), (3, 3)):
                return self.eye
            if (pz, py) == (4, 3):
                return (14, 10, 8)
            if 1 <= pz <= 6 and 3 <= py <= 4 or (pz >= 5 and py == 2) or (2 <= pz <= 4 and py == 5):
                return lit(self.mask, 0.95 + 0.15 * h(i, j))
            if pz >= 2 and py == 6 and self.male:
                return lit(self.crest, 0.9)                   # male: coloured line above the mask
        return col


def main():
    m, hip = fit_ground()
    (x0, y0, z0), (x1, y1, z1) = m.bounds()
    print(f"hip={hip:.2f} bounds x {x0:.1f}..{x1:.1f}  y {y0:.2f}..{y1:.1f}  z {z0:.1f}..{z1:.1f}  "
          f"atlas {m.tex_w}x{m.tex_h} scale {m.scale:.4f} -> length {(z1 - z0) * m.scale / 16:.2f} blocks")
    tex_dir = ASSETS / "textures" / "entity" / SPECIES
    tex_dir.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            RaptorPainter(m, variant, sex == "male").paint().save(tex_dir / f"{sex}_{variant}.png")
    (ASSETS / "geo" / "entity" / f"{SPECIES}.geo.json").write_text(
        json.dumps(G.geo_json(m), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (SRC / f"{SPECIES}.bbmodel").write_text(
        json.dumps(G.bbmodel(m, tex_dir / "male_forest.png"), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    import blender_audit as BA
    WORK.mkdir(parents=True, exist_ok=True)
    for variant in PALETTES:
        for sex in ("male", "female"):
            n = f"{sex}_{variant}"
            RaptorPainter(m, variant, sex == "male").paint().save(WORK / f"{n}.png")
            BA.export_obj(m, f"{n}.png", WORK / f"{n}.obj", {}, {}, m.scale, 1.0)
    info = dict(scale=round(m.scale, 4), shadow=m.shadow, length_blocks=round((z1 - z0) * m.scale / 16, 2),
                height_blocks=round(y1 * m.scale / 16, 2), atlas=[m.tex_w, m.tex_h])
    (WORK / "info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()
