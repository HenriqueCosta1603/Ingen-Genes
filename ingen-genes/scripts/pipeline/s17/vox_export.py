"""InGen Genes - writes the VOXEL T. rex test to models_src/blockbench_test (the mod's assets are NOT touched):
tyrannosaurus_voxel_teste.bbmodel (Bedrock Entity format, opens in plain Blockbench, texture embedded, per-face UV
with only the visible faces, the 5 generated animations in the Animate tab), the PNG, and GeckoLib geo / animation
JSON in case it is ever tried in game.  py -3 vox_export.py [out_dir]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
ROOT = HERE.parent.parent.parent
import geckolib_export as GE    # noqa: E402
import voxface17 as VF          # noqa: E402
import paint_vox as PVX         # noqa: E402
import trex_vox as T            # noqa: E402
import bb_export as BE          # noqa: E402

NAME = "tyrannosaurus_voxel_teste"


def build():
    m = T.tyrannosaurus_faces()
    tex = PVX.PainterVox(m, mouth=(T.PAL, T.JAW, 21.5)).paint_faces()
    return m, tex


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    m, tex = build()
    png = out / f"{NAME}.png"
    tex.save(png, optimize=True)
    anims = GE.make_animations(m)
    bb = VF.bbmodel(m, png, NAME)
    bb["animations"] = BE.bb_animations(m, anims)
    (out / f"{NAME}.bbmodel").write_text(json.dumps(bb, ensure_ascii=False), encoding="utf-8")
    (out / f"{NAME}.geo.json").write_text(json.dumps(VF.geo_json(m)) + "\n", encoding="utf-8")
    (out / f"{NAME}.animation.json").write_text(json.dumps(anims, indent=1) + "\n", encoding="utf-8")
    n = sum(len(m.parts[b].cubes) for b in m.order)
    print(f"{NAME}: {len(m.order)} bones, {n} cubes, {m.face_count} faces, voxels {int(m.vox.filled().sum())}, "
          f"texture {m.tex_w}x{m.tex_h}, {len(bb['animations'])} animations -> {out}")
    return m, tex, anims


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "models_src" / "blockbench_test")
