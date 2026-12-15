#!/usr/bin/env python3
"""Import hand-made / AI-generated species art into the field guidebook.

Usage:  python scripts/pipeline/import_guide_art.py <folder>

<folder> holds one image per species named <species>.png|jpg|jpeg|webp
(velociraptor, deinonychus, gallimimus, dilophosaurus, tyrannosaurus, spinosaurus,
triceratops, brachiosaurus, stegosaurus, ankylosaurus, pteranodon). Missing species keep their current plate.
Each image is center-cropped to 7:4 and resized to 112x64 (the size FieldGuideScreen draws 1:1), written to
common/src/main/resources/assets/ingen_genes/textures/gui/guide/<species>.png

NOTE: scripts/pipeline/guide_gui.py regenerates the procedural plates and WOULD overwrite imported art.
Run it only when you want to go back to the procedural fallback.
"""
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "common/src/main/resources/assets/ingen_genes/textures/gui/guide"
SPECIES = ["velociraptor", "deinonychus", "gallimimus", "dilophosaurus", "tyrannosaurus", "spinosaurus",
           "triceratops", "brachiosaurus", "stegosaurus", "ankylosaurus", "pteranodon"]
W, H = 112, 64


def fit(img):
    img = img.convert("RGBA")
    target = W / H
    w, h = img.size
    if w / h > target:
        nw = round(h * target)
        img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = round(w / target)
        img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return img.resize((W, H), Image.LANCZOS)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for sp in SPECIES:
        for ext in ("png", "jpg", "jpeg", "webp"):
            f = src / f"{sp}.{ext}"
            if f.exists():
                fit(Image.open(f)).save(OUT / f"{sp}.png")
                done.append(sp)
                break
    print("imported:", ", ".join(done) if done else "nothing")
    missing = [s for s in SPECIES if s not in done]
    if missing:
        print("kept current plate for:", ", ".join(missing))


if __name__ == "__main__":
    main()
