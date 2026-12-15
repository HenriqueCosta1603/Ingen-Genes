#!/bin/bash
# 2.0.17 final pass over the 16 species: regenerate every asset (HD textures, pteranodon remodel, ground contact),
# QA (UV atlas, lowest point of every animation, IoU vs the new sheet), Blender audit renders + .blend per species,
# board sheet / 2.0.16 / 2.0.17, then one NeoForge + Fabric build (dev.bat copies the jars to .minecraft\mods).
cd /c/Users/henri/InGen/ingen-genes
ALLSP="velociraptor deinonychus gallimimus dilophosaurus tyrannosaurus spinosaurus carnotaurus triceratops brachiosaurus stegosaurus ankylosaurus parasaurolophus pteranodon pachycephalosaurus compsognathus microraptor"
BLENDER="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
echo "== build_geo"; py -3 scripts/pipeline/build_geo.py | tail -20
echo "== check_geo"; py -3 scripts/pipeline/check_geo.py | tail -20
echo "== ground (blocks, lowest point per animation)"; py -3 scripts/pipeline/s17/ground.py
echo "== IoU vs new sheet"; py -3 scripts/pipeline/s17/sil.py $ALLSP
echo "== blender audit"
for sp in $ALLSP; do
  py -3 scripts/pipeline/blender_audit.py "$sp" v2017 | grep -E "lowest|failed" | sed "s/^/  $sp /"
  py -3 scripts/pipeline/s17/anim_view.py "$sp"
done
echo "== blender models"; "$BLENDER" -b --factory-startup --python scripts/pipeline/blender_model.py -- $ALLSP 2>&1 | grep -E "BLEND_OK|Traceback|Error"
echo "== board"; py -3 scripts/pipeline/s17/board17.py "C:\Users\henri\InGen\backup-2.0.16-before-2.0.17\docs\previews" docs/boards/InGen_2.0.17_16_dinos.png
echo "== build"; cmd.exe //c "C:\Users\henri\InGen\ingen-genes\dev.bat --inside" < /dev/null > build_log_2017.txt 2>&1
grep -E "BUILD (SUCCESSFUL|FAILED)|CONCLUIDO|\[ERRO\]" build_log_2017.txt
echo "FINAL_DONE"
