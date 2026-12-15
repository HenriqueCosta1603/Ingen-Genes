#!/bin/bash
# 2.0.14 per-dino pass: regenerate assets, QA, Blender audit, references, compile NeoForge then Fabric (dev.bat)
set -e
cd /c/Users/henri/InGen/ingen-genes
sp="$1"
py -3 scripts/pipeline/build_geo.py "$sp" | tail -2
py -3 scripts/pipeline/check_geo.py | grep -E "^ *$sp " || true
py -3 scripts/pipeline/blender_audit.py "$sp" after | tail -6
py -3 scripts/pipeline/references.py "$sp"
cmd.exe //c "C:\\Users\\henri\\InGen\\ingen-genes\\dev.bat --inside" < /dev/null > "build_log_$sp.txt" 2>&1 || true
grep -E "BUILD (SUCCESSFUL|FAILED)|CONCLUIDO|\[ERRO\]" "build_log_$sp.txt"
