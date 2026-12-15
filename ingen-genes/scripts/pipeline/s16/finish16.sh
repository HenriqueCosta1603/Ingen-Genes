#!/bin/bash
cd /c/Users/henri/InGen/ingen-genes
REST="triceratops brachiosaurus stegosaurus ankylosaurus parasaurolophus pteranodon pachycephalosaurus compsognathus microraptor"
py -3 scripts/pipeline/build_geo.py pteranodon | tail -1
(py -3 scripts/pipeline/check_geo.py || true) | grep -E "MISMATCH" || echo "check_geo: all OK"
for sp in $REST; do
  py -3 scripts/pipeline/s16/measure.py "$sp" --tag new
  py -3 scripts/pipeline/blender_audit.py "$sp" v2016 | grep -E "lowest" | sed "s/^/  $sp /"
done
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python scripts/pipeline/blender_model.py -- pteranodon 2>&1 | grep -E "BLEND_OK|Traceback"
for sp in velociraptor deinonychus gallimimus dilophosaurus tyrannosaurus spinosaurus carnotaurus $REST; do py -3 scripts/pipeline/s16/board.py "$sp" > /dev/null; done
py -3 scripts/pipeline/s16/proportions.py > /dev/null
cmd.exe //c "C:\Users\henri\InGen\ingen-genes\dev.bat --inside" < /dev/null > build_log_final.txt 2>&1
grep -E "BUILD (SUCCESSFUL|FAILED)|CONCLUIDO|\[ERRO\]" build_log_final.txt
echo FINISH_DONE
