"""InGen Genes - writes the Blockbench-style T. rex TEST to models_src/blockbench_test (the mod's assets are NOT
touched): tyrannosaurus_bb_teste.bbmodel (Bedrock Entity format, opens in plain Blockbench without plugins, HD
texture embedded, the 5 generated animations playable in the Animate tab), the HD PNG, and GeckoLib geo /
animation JSON in case it is ever tried in game.  py -3 bb_export.py [out_dir]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
ROOT = HERE.parent.parent.parent
import geckolib_export as GE    # noqa: E402
import paint_hd as PH           # noqa: E402
import bb_trex                  # noqa: E402

NAME = "tyrannosaurus_bb_teste"


def bb_animations(m, anims):
    out = []
    for aname, a in anims["animations"].items():
        animators = {}
        for bone, chans in a.get("bones", {}).items():
            if bone != GE.ROOT_BONE and bone not in m.parts:
                continue
            kfs = []
            for ch, keys in chans.items():
                if isinstance(keys, list):              # constant value
                    keys = {"0": keys}
                for t, v in keys.items():
                    if isinstance(v, dict):
                        v = v.get("post") or v.get("vector") or v.get("pre")
                    kfs.append(dict(channel=ch, data_points=[dict(x=v[0], y=v[1], z=v[2])],
                                    uuid=GE._uid(m.id, aname, bone, ch, str(t)), time=float(t), color=-1,
                                    interpolation="linear"))
            animators[GE._uid(m.id, bone)] = dict(name=bone, type="bone", keyframes=kfs)
        out.append(dict(uuid=GE._uid(m.id, "anim", aname), name=aname,
                        loop="loop" if a.get("loop") else "once", override=False,
                        length=float(a.get("animation_length", 1.0)), snapping=24, selected=False,
                        anim_time_update="", blend_weight="", start_delay="", loop_delay="", animators=animators))
    return out


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    m = bb_trex.tyrannosaurus_bb().finalize()
    tex = PH.PainterHD(m, "forest", True).paint()
    png = out / f"{NAME}.png"
    tex.save(png, optimize=True)
    anims = GE.make_animations(m)
    bb = GE.bbmodel(m, png)
    bb["meta"]["model_format"] = "bedrock"        # built-in format: no GeckoLib plugin needed to open it
    bb["name"] = NAME
    bb["model_identifier"] = NAME
    bb["textures"][0]["name"] = png.name
    bb["animations"] = bb_animations(m, anims)
    (out / f"{NAME}.bbmodel").write_text(json.dumps(bb, ensure_ascii=False), encoding="utf-8")
    (out / f"{NAME}.geo.json").write_text(json.dumps(GE.geo_json(m), indent=1) + "\n", encoding="utf-8")
    (out / f"{NAME}.animation.json").write_text(json.dumps(anims, indent=1) + "\n", encoding="utf-8")
    n = sum(len(m.parts[b].cubes) for b in m.order)
    print(f"{NAME}: {len(m.order)} bones, {n} cubes, UV {m.tex_w}x{m.tex_h}, PNG {tex.size}, "
          f"{len(bb['animations'])} animations -> {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "models_src" / "blockbench_test")
