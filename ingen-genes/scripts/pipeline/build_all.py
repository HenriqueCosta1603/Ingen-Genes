#!/usr/bin/env python3
"""InGen Genes asset pipeline — regenerates EVERYTHING visual from the species spec:
  * client/model/DinoModelDefs.java        (geometry, generated)
  * textures/entity/<species>/<sex>_<variant>.png   (11 species x 2 sexes x 3 biome variants)
  * textures/item, textures/block, icon.png
  * models/item, models/block, blockstates, loot tables, mineable tag, lang files
  * scripts/pipeline/species_spec.json     (canonical spec, input for Blockbench/GeckoLib migration)
  * docs/previews/*.png                    (software-rendered QA previews)
Requires: Pillow, numpy.   Run:  python scripts/pipeline/build_all.py
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from model_dsl import emit_java          # noqa: E402
import species as S                      # noqa: E402
import paint as P                        # noqa: E402
import items_blocks as IB                # noqa: E402

ROOT = HERE.parent.parent
RES = ROOT / "common" / "src" / "main" / "resources"
ASSETS = RES / "assets" / "ingen_genes"
DATA = RES / "data" / "ingen_genes"
JAVA = ROOT / "common" / "src" / "main" / "java" / "com" / "ingen" / "ingengenes" / "client" / "model" / "DinoModelDefs.java"
PREV = ROOT / "docs" / "previews"
MOD = "ingen_genes"
VARIANTS = ("forest", "desert", "arctic")


def wjson(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def build_entities():
    models = [f().finalize() for f in S.ALL]
    JAVA.parent.mkdir(parents=True, exist_ok=True)
    JAVA.write_text(emit_java(models), encoding="utf-8")
    spec = {}
    count = 0
    for m in models:
        spec[m.id] = dict(
            texture=[m.tex_w, m.tex_h], render_scale=round(m.scale, 4), target_height_blocks=m.target_h,
            parts=[dict(name=n, parent=m.parts[n].parent, pivot=m.parts[n].pivot, rot=m.parts[n].rot,
                        cubes=[dict(key=c.key, origin=[c.x, c.y, c.z], size=[c.w, c.h, c.d], uv=list(c.uv),
                                    role=c.role, mirror=c.mirror) for c in m.parts[n].cubes]) for n in m.order])
        for variant in VARIANTS:
            for sex in ("male", "female"):
                tex = P.Painter(m.id, variant, sex == "male").paint(m)
                out = ASSETS / "textures" / "entity" / m.id / f"{sex}_{variant}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                tex.save(out)
                count += 1
        PREV.mkdir(parents=True, exist_ok=True)
        tex = P.Painter(m.id, "forest", True).paint(m)
        P.render_view(m, tex, "side", 5).save(PREV / f"{m.id}_side.png")
        P.render_view(m, tex, "front", 5).save(PREV / f"{m.id}_front.png")
        P.render_view(m, tex, "top", 5).save(PREV / f"{m.id}_top.png")
    wjson(HERE / "species_spec.json", spec)
    return models, count


def build_items_blocks():
    for name, fn in IB.ITEMS.items():
        out = ASSETS / "textures" / "item" / f"{name}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        fn().save(out)
        wjson(ASSETS / "models" / "item" / f"{name}.json",
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{name}"}})
    for name, fn in IB.BLOCKS.items():
        out = ASSETS / "textures" / "block" / f"{name}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        fn().save(out)
    IB.make_icon(IB.mosquito_amber()).save(ASSETS / "icon.png")

    # cube ores
    for ore in ("amber_ore", "fossil_ore"):
        wjson(ASSETS / "blockstates" / f"{ore}.json", {"variants": {"": {"model": f"{MOD}:block/{ore}"}}})
        wjson(ASSETS / "models" / "block" / f"{ore}.json",
              {"parent": "minecraft:block/cube_all", "textures": {"all": f"{MOD}:block/{ore}"}})
        wjson(ASSETS / "models" / "item" / f"{ore}.json", {"parent": f"{MOD}:block/{ore}"})

    # DNA extractor: multi-element machine model (fully opaque textures => no render-layer registration needed)
    def box(frm, to, tex_for, uv_for):
        faces = {}
        for f in ("north", "south", "east", "west", "up", "down"):
            t = tex_for(f)
            if t:
                faces[f] = {"texture": t, "uv": uv_for(f)}
        return {"from": frm, "to": to, "faces": faces}
    side = lambda tex, uv: (lambda f: tex if f in ("north", "south", "east", "west") else None)
    elements = [
        box([0, 0, 0], [16, 4, 16], lambda f: "#base", lambda f: [0, 0, 16, 16] if f in ("up", "down") else [0, 0, 16, 4]),
        box([3, 4, 3], [13, 13, 13], lambda f: "#glass" if f in ("north", "south", "east", "west") else None,
            lambda f: [3, 3, 13, 12]),
        box([1, 13, 1], [15, 16, 15], lambda f: "#top" if f == "up" else "#base",
            lambda f: [0, 0, 16, 16] if f in ("up", "down") else [1, 0, 15, 3]),
    ]
    for x0 in (1, 13):
        for z0 in (1, 13):
            elements.append(box([x0, 4, z0], [x0 + 2, 13, z0 + 2],
                                lambda f: "#base" if f in ("north", "south", "east", "west") else None,
                                lambda f: [0, 4, 2, 13]))
    wjson(ASSETS / "models" / "block" / "dna_extractor.json", {
        "textures": {"base": f"{MOD}:block/dna_extractor_base", "glass": f"{MOD}:block/dna_extractor_glass",
                     "top": f"{MOD}:block/dna_extractor_top", "particle": f"{MOD}:block/dna_extractor_base"},
        "elements": elements})
    wjson(ASSETS / "blockstates" / "dna_extractor.json", {"variants": {"": {"model": f"{MOD}:block/dna_extractor"}}})
    wjson(ASSETS / "models" / "item" / "dna_extractor.json", {"parent": f"{MOD}:block/dna_extractor"})

    # spawn eggs (tinted by SpawnEggItem colours)
    for sp in [f.__name__ for f in S.ALL]:
        wjson(ASSETS / "models" / "item" / f"{sp}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})


def build_data():
    def silk():
        return [{"condition": "minecraft:match_tool", "predicate": {"predicates": {"minecraft:enchantments": [
            {"enchantments": "minecraft:silk_touch", "levels": {"min": 1}}]}}}]
    def ore_table(block, drop):
        return {"type": "minecraft:block", "pools": [{"bonus_rolls": 0.0, "rolls": 1.0, "entries": [{
            "type": "minecraft:alternatives", "children": [
                {"type": "minecraft:item", "conditions": silk(), "name": f"{MOD}:{block}"},
                {"type": "minecraft:item", "name": f"{MOD}:{drop}", "functions": [
                    {"function": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:ore_drops"},
                    {"function": "minecraft:explosion_decay"}]}]}]}],
            "random_sequence": f"{MOD}:blocks/{block}"}
    wjson(DATA / "loot_table" / "blocks" / "amber_ore.json", ore_table("amber_ore", "mosquito_amber"))
    wjson(DATA / "loot_table" / "blocks" / "fossil_ore.json", ore_table("fossil_ore", "regional_fossil"))
    wjson(DATA / "loot_table" / "blocks" / "dna_extractor.json", {
        "type": "minecraft:block", "pools": [{"bonus_rolls": 0.0, "rolls": 1.0,
            "conditions": [{"condition": "minecraft:survives_explosion"}],
            "entries": [{"type": "minecraft:item", "name": f"{MOD}:dna_extractor"}]}],
        "random_sequence": f"{MOD}:blocks/dna_extractor"})
    wjson(RES / "data" / "minecraft" / "tags" / "block" / "mineable" / "pickaxe.json",
          {"replace": False, "values": [f"{MOD}:dna_extractor", f"{MOD}:amber_ore", f"{MOD}:fossil_ore"]})


EGG_EN = {"velociraptor": "Velociraptor", "deinonychus": "Deinonychus", "dilophosaurus": "Dilophosaurus",
          "gallimimus": "Gallimimus", "tyrannosaurus": "Tyrannosaurus rex", "spinosaurus": "Spinosaurus",
          "triceratops": "Triceratops", "brachiosaurus": "Brachiosaurus", "stegosaurus": "Stegosaurus",
          "ankylosaurus": "Ankylosaurus", "pteranodon": "Pteranodon"}
EGG_PT = {"velociraptor": "Velociraptor", "deinonychus": "Deinonychus", "dilophosaurus": "Dilofossauro",
          "gallimimus": "Gallimimus", "tyrannosaurus": "Tiranossauro Rex", "spinosaurus": "Espinossauro",
          "triceratops": "Tricerátops", "brachiosaurus": "Braquiossauro", "stegosaurus": "Estegossauro",
          "ankylosaurus": "Anquilossauro", "pteranodon": "Pteranodonte"}


def build_lang():
    for code, names, fmt in (("en_us", EGG_EN, "{} Spawn Egg"), ("pt_br", EGG_PT, "Ovo de Spawn: {}")):
        p = ASSETS / "lang" / f"{code}.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        for sid, nm in names.items():
            data[f"item.{MOD}.{sid}_spawn_egg"] = fmt.format(nm)
        wjson(p, data)


def qa(models):
    problems = []
    for m in models:
        occ = {}
        for key, (w, h, d) in m.regions().items():
            u, v = m.uvpos[key]
            rw, rh = 2 * d + 2 * w, d + h
            if u + rw > m.tex_w or v + rh > m.tex_h:
                problems.append(f"{m.id}:{key} outside atlas")
            for yy in range(v, v + rh):
                for xx in range(u, u + rw):
                    if (xx, yy) in occ:
                        problems.append(f"{m.id}:{key} overlaps {occ[(xx, yy)]}")
                        break
                    occ[(xx, yy)] = key
        # feet on ground
        if abs(m.bbox["y"][0]) > 1.0 and m.id != "pteranodon":
            problems.append(f"{m.id}: lowest point {m.bbox['y'][0]:.1f} (expected ~0)")
        # every region fully painted
        from PIL import Image
        img = Image.open(ASSETS / "textures" / "entity" / m.id / "male_forest.png")
        for key, (w, h, d) in m.regions().items():
            u, v = m.uvpos[key]
            for (ru, rv, rw, rh) in P.face_rects(w, h, d).values():
                for yy in range(rh):
                    for xx in range(rw):
                        if img.getpixel((u + ru + xx, v + rv + yy))[3] != 255:
                            problems.append(f"{m.id}:{key} unpainted texel")
                            break
    return problems


if __name__ == "__main__":
    models, n = build_entities()
    build_items_blocks()
    build_data()
    build_lang()
    probs = qa(models)
    print(f"entity textures written: {n}; species: {len(models)}")
    for m in models:
        print(f"  {m.id:14s} parts={len(m.order):3d} atlas={m.tex_w}x{m.tex_h} scale={m.scale:.2f}")
    if probs:
        print("QA PROBLEMS:")
        for p in probs:
            print("  -", p)
        sys.exit(1)
    print("QA OK (no UV overlap, all texels painted, feet on ground)")
