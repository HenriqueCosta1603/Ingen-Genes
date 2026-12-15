#!/bin/bash
# 2.0.15 step 2: stepped sculpt (sculpt_2_0_15.py) switched on one species at a time, then the full per-dino pass
# (regenerate, QA, Blender audit, references, NeoForge + Fabric build) and the Blender model (.blend + showcase).
cd /c/Users/henri/InGen/ingen-genes
BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
done_list=""
for sp in "$@"; do
  done_list="$done_list $sp"
  py -3 - "$done_list" <<'PY'
import sys, re
from pathlib import Path
p = Path("scripts/pipeline/detail_2_0_15.py")
s = p.read_text(encoding="utf-8")
names = sys.argv[1].split()
s = re.sub(r"^SCULPT = .*$", "SCULPT = {" + ", ".join(f'"{n}"' for n in names) + "}", s, flags=re.M)
p.write_text(s, encoding="utf-8")
PY
  echo "===== $sp ====="
  bash scripts/pipeline/dino_pass.sh "$sp" 2>&1 | grep -v "^Traceback\|^  File\|^    \|KeyError" | tail -12
  "$BL" -b --factory-startup --python scripts/pipeline/blender_model.py -- "$sp" 2>&1 | grep -E "BLEND_OK|Error" | head -3
done
