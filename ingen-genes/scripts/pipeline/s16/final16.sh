#!/bin/bash
# 2.0.16 final pass over the 16 species: regenerate every asset, QA, Blender IoU (new and 2.0.15), audit renders,
# .blend + showcase, boards; then one NeoForge + Fabric build (dev.bat copies the jars to .minecraft\mods).
cd /c/Users/henri/InGen/ingen-genes
OLD="C:\Users\henri\InGen\backup-2.0.15-before-2.0.16\scripts\pipeline"
ALLSP="velociraptor deinonychus gallimimus dilophosaurus tyrannosaurus spinosaurus carnotaurus triceratops brachiosaurus stegosaurus ankylosaurus parasaurolophus pteranodon pachycephalosaurus compsognathus microraptor"
echo "== build_geo"; py -3 scripts/pipeline/build_geo.py $ALLSP | tail -20
echo "== check_geo"; py -3 scripts/pipeline/check_geo.py
echo "== proportions"; py -3 scripts/pipeline/s16/proportions.py > /dev/null
for sp in $ALLSP; do
  py -3 scripts/pipeline/s16/measure.py "$sp" --tag new
  py -3 -c "import json,sys; d=json.load(open('docs/audit/iou/iou.json')); sys.exit(0 if 'old_h' in d.get('$sp',{}) else 1)" || py -3 scripts/pipeline/s16/measure.py "$sp" --root "$OLD" --tag old
  py -3 scripts/pipeline/blender_audit.py "$sp" v2016 | grep -E "lowest" | sed "s/^/  $sp /"
done
echo "== blender models"; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python scripts/pipeline/blender_model.py -- $ALLSP 2>&1 | grep -E "BLEND_OK|Traceback|Error"
echo "== boards"; for sp in $ALLSP; do py -3 scripts/pipeline/s16/board.py "$sp"; done
echo "== build"; cmd.exe //c "C:\Users\henri\InGen\ingen-genes\dev.bat --inside" < /dev/null > build_log_final.txt 2>&1
grep -E "BUILD (SUCCESSFUL|FAILED)|CONCLUIDO|\[ERRO\]" build_log_final.txt
echo "FINAL_DONE"
