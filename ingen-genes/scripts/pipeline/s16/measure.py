"""IoU of a species' side silhouette (Blender 5.2, orthographic, background) against its reference mask.
    py -3 scripts/pipeline/s16/measure.py <species> [--root <pipeline dir>] [--tag new|old]
--root lets the same script measure the 2.0.15 model from the backup copy of the pipeline.
Writes docs/audit/iou/<species>_<tag>_sil.png (Blender render) and _overlay.png, prints the IoU."""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
args = sys.argv[1:]
root = Path(args[args.index("--root") + 1]) if "--root" in args else HERE.parent
tag = args[args.index("--tag") + 1] if "--tag" in args else "new"
sp = args[0]
sys.path.insert(0, str(root))

import numpy as np                    # noqa: E402
from PIL import Image                 # noqa: E402

import species as S                   # noqa: E402
import blender_audit as BA            # noqa: E402

sys.path.insert(0, str(HERE))
import sculptor as SC                 # noqa: E402

BLENDER = os.environ.get("BLENDER_EXE", r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe")
OUT = ROOT / "docs" / "audit" / "iou"
OUT.mkdir(parents=True, exist_ok=True)

m = {f.__name__: f for f in S.ALL}[sp]().finalize()
work = OUT / "_work"
work.mkdir(exist_ok=True)
obj = work / f"{sp}_{tag}.obj"
BA.export_obj(m, "tex.png", obj, {}, {}, m.scale, 1.0)
png = OUT / f"{sp}_{tag}_sil.png"
r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python", str(HERE / "blender_sil.py"), "--", str(obj), str(png)],
                   capture_output=True, text=True)
if "SIL_DONE" not in r.stdout:
    print(r.stdout[-2000:], r.stderr[-2000:])
    raise SystemExit("blender failed")
sil = np.asarray(Image.open(png).convert("L")) > 127
ref = np.asarray(Image.open(ROOT / "references" / sp / "mask.png")) > 127
v, ov = SC.iou(ref, sil, norm="length")           # skill: normalised by the length of the animal
vh, ovh = SC.iou(ref, sil, norm="height")
Image.fromarray(ov).resize((ov.shape[1] * 2, ov.shape[0] * 2), Image.NEAREST).save(OUT / f"{sp}_{tag}_overlay.png")
Image.fromarray(ovh).resize((ovh.shape[1] * 2, ovh.shape[0] * 2), Image.NEAREST).save(OUT / f"{sp}_{tag}_overlay_h.png")
res = OUT / "iou.json"
data = json.loads(res.read_text(encoding="utf-8")) if res.exists() else {}
data.setdefault(sp, {})[tag] = round(v, 4)
data[sp][tag + "_h"] = round(vh, 4)
data[sp][tag + "_cubes"] = sum(len(p.cubes) for p in m.parts.values())
res.write_text(json.dumps(data, indent=1), encoding="utf-8")
print(f"{sp} [{tag}] IoU = {v:.3f} (by length)  {vh:.3f} (by height)  cubes={sum(len(p.cubes) for p in m.parts.values())}")
