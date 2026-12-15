#!/bin/bash
# 2.0.16 per-dino pass: mask + palette from the reference, regenerate assets, QA, Blender IoU (new and 2.0.15),
# Blender audit + .blend + showcase, board. Build with: pass16.sh <sp> build
set -e
cd /c/Users/henri/InGen/ingen-genes
sp="$1"
OLD="C:\Users\henri\InGen\backup-2.0.15-before-2.0.16\scripts\pipeline"
py -3 scripts/pipeline/s16/refs.py "$sp"
py -3 scripts/pipeline/s16/palette16.py "$sp" > /dev/null
py -3 scripts/pipeline/build_geo.py "$sp" | tail -2
(py -3 scripts/pipeline/check_geo.py 2>/dev/null || true) | grep -E "^ *$sp " || true
py -3 scripts/pipeline/s16/measure.py "$sp" --tag new
py -3 -c "import json,sys; d=json.load(open('docs/audit/iou/iou.json')); sys.exit(0 if 'old_h' in d.get('$sp',{}) else 1)" || py -3 scripts/pipeline/s16/measure.py "$sp" --root "$OLD" --tag old
py -3 scripts/pipeline/blender_audit.py "$sp" v2016 | tail -6
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python scripts/pipeline/blender_model.py -- "$sp" 2>&1 | grep -E "BLEND_OK|Traceback|Error" || true
py -3 scripts/pipeline/s16/board.py "$sp"
if [ "$2" == "build" ]; then
  cmd.exe //c "C:\Users\henri\InGen\ingen-genes\dev.bat --inside" < /dev/null > "build_log_$sp.txt" 2>&1 || true
  grep -E "BUILD (SUCCESSFUL|FAILED)|CONCLUIDO|\[ERRO\]" "build_log_$sp.txt"
fi
