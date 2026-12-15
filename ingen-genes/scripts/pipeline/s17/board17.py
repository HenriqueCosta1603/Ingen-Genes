"""2.0.17 board: per species, the new sheet panel | 2.0.16 side preview | 2.0.17 HD side | 2.0.17 HD 3/4.
py -3 s17/board17.py <old_previews_dir> <out.png> [species...]   (old_previews_dir = backup .../docs/previews)"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "s16")]
from PIL import Image, ImageDraw
import species as S, paint_hd as PH, preview as PV, build_geo as BG   # noqa: E402

ROOT = HERE.parent.parent.parent
old_dir = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else None
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs" / "audit" / "s17" / "board17.png"
only = set(sys.argv[3:])
TW, TH = 420, 260
rows = []
for f in S.ALL:
    m = f().finalize()
    if only and m.id not in only:
        continue
    cells = []
    ref = Image.open(ROOT / "references" / m.id / "sheet17" / "panel.png").convert("RGB")
    ref.thumbnail((TW, TH))
    cells.append(("ficha", ref))
    if old_dir is not None and (old_dir / f"{m.id}_side.png").exists():
        old = Image.open(old_dir / f"{m.id}_side.png").convert("RGB")
        old.thumbnail((TW, TH))
        cells.append(("2.0.16", old))
    tex = Image.open(ROOT / "common/src/main/resources/assets/ingen_genes/textures/entity" / m.id / "male_forest.png")
    st = BG.stretch(m)
    cells.append(("2.0.17 lado", PV.render(m, tex, 0, 0, 6, st, size=(TW, TH))))
    cells.append(("2.0.17 3/4", PV.render(m, tex, 30, 18, 6, st, size=(TW, TH))))
    rows.append((m.id, cells))
cols = max(len(c) for _, c in rows)
g = Image.new("RGB", (TW * cols, TH * len(rows)), (24, 26, 30))
d = ImageDraw.Draw(g)
for r, (sp, cells) in enumerate(rows):
    for k, (lab, im) in enumerate(cells):
        if im is None:
            continue
        g.paste(im, (k * TW + (TW - im.width) // 2, r * TH + (TH - im.height) // 2))
        d.text((k * TW + 6, r * TH + 4), f"{sp} {lab}", fill=(255, 230, 80))
out.parent.mkdir(parents=True, exist_ok=True)
g.save(out)
print(out)
