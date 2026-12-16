"""Joints that turn implausibly fast between two keys: py -3 jumps65.py [folder] [species ...]"""
import json, sys
from pathlib import Path
A = Path(__file__).resolve().parents[3] / "common/src/main/resources/assets/ingen_genes/animations/entity"
if len(sys.argv) > 1 and Path(sys.argv[1]).is_dir():
    A = Path(sys.argv.pop(1))
for sp in sys.argv[1:] or [p.name.split(".")[0] for p in A.glob("*.json")]:
    for n, x in json.loads((A / f"{sp}.animation.json").read_text(encoding="utf-8"))["animations"].items():
        for b, c in x["bones"].items():
            v = [(float(t), p) for t, p in c.get("rotation", {}).items() if isinstance(p, list)]
            for (t, p), (u, q) in zip(v, v[1:]):
                d = max(abs(i - j) for i, j in zip(p, q))
                if d > 70 and u > t:
                    print(sp, n.split(".")[-1], b, f"{t:g}-{u:g}", p, q)
