"""2.0.16 report: per species cubes and silhouette IoU (2.0.15 -> 2.0.16) from docs/audit/iou/iou.json, as a
Markdown table (used for CHANGELOG / QA_REPORT).   py -3 scripts/pipeline/s16/report16.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent.parent
ORDER = ["velociraptor", "deinonychus", "gallimimus", "dilophosaurus", "tyrannosaurus", "spinosaurus", "carnotaurus",
         "triceratops", "brachiosaurus", "stegosaurus", "ankylosaurus", "parasaurolophus", "pteranodon",
         "pachycephalosaurus", "compsognathus", "microraptor"]
d = json.loads((ROOT / "docs" / "audit" / "iou" / "iou.json").read_text(encoding="utf-8"))
print("| Espécie | Cubos 2.0.15 → 2.0.16 | IoU (comprimento) | IoU (altura) |")
print("|---|---|---|---|")
for sp in ORDER:
    r = d.get(sp, {})
    print(f"| {sp} | {r.get('old_cubes', '?')} → {r.get('new_cubes', '?')} | {r.get('old', 0):.2f} → {r.get('new', 0):.2f} "
          f"| {r.get('old_h', 0):.2f} → {r.get('new_h', 0):.2f} |")
