#!/bin/bash
# 2.0.15: switch species to the detail pass one at a time (ACTIVE in detail_2_0_15.py) and run the full per-dino pass
# (regenerate, QA, Blender audit, references, NeoForge + Fabric build) after each one.
cd /c/Users/henri/InGen/ingen-genes
done_list="velociraptor"
for sp in "$@"; do
  py -3 scripts/pipeline/blender_audit.py "$sp" v2014 > /dev/null 2>&1 || true
  done_list="$done_list $sp"
  py -3 - "$done_list" <<'PY'
import sys, re
from pathlib import Path
p = Path("scripts/pipeline/detail_2_0_15.py")
s = p.read_text(encoding="utf-8")
names = sys.argv[1].split()
s = re.sub(r"^ACTIVE = \{.*\}$", "ACTIVE = {" + ", ".join(f'"{n}"' for n in names) + "}", s, flags=re.M)
p.write_text(s, encoding="utf-8")
PY
  echo "===== $sp ====="
  bash scripts/pipeline/dino_pass.sh "$sp" 2>&1 | grep -v "^Traceback\|^  File\|^    \|KeyError" | tail -12
done
