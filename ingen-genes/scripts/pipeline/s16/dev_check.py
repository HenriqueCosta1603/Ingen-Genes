"""dev loop: build a 2.0.16 species, software side silhouette, IoU vs reference mask, overlays + quick views.
    py -3 scripts/pipeline/s16/dev_check.py <species> [ppu]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import sculptor as SC          # noqa: E402
import species16 as S16        # noqa: E402
import paint as P              # noqa: E402

ROLE_COL = {"torso": (150, 90, 60), "neck": (160, 100, 70), "tail": (140, 85, 55), "head": (120, 70, 50),
            "jaw": (200, 180, 160), "thigh": (110, 70, 50), "shin": (70, 60, 55), "foot": (60, 55, 50),
            "toe": (60, 55, 50), "claw": (30, 30, 30), "arm": (120, 80, 60), "plume": (220, 200, 170),
            "remex": (235, 225, 210), "crest": (40, 35, 35), "tooth": (250, 250, 240), "feather": (200, 180, 150)}


def flat_tex(m):
    img = Image.new("RGBA", (m.tex_w, m.tex_h), (0, 0, 0, 0))
    px = img.load()
    for n in m.order:
        for c in m.parts[n].cubes:
            base = ROLE_COL.get(c.role, (255, 0, 255))
            u0, v0 = c.uv
            for face, (ru, rv, rw, rh) in P.face_rects(c.w, c.h, c.d).items():
                f = {"top": 1.15, "bottom": 0.7, "front": 1.0, "back": 0.85, "west": 0.95, "east": 0.95}[face]
                for j in range(rh):
                    for i in range(rw):
                        e = 0.88 if (i == 0 or j == 0 or i == rw - 1 or j == rh - 1) else 1.0
                        px[u0 + ru + i, v0 + rv + j] = tuple(max(0, min(255, int(v * f * e))) for v in base) + (255,)
    return img


def main(sp, ppu=4.0):
    m = S16.ALL16[sp]()
    m.finalize()
    ncubes = sum(len(p.cubes) for p in m.parts.values())
    ref = np.asarray(Image.open(S16.REF / sp / "mask.png")) > 127
    sil, _ = SC.side_silhouette(m, ppu)
    v, ov = SC.iou(ref, sil)
    out = HERE / "_dev"
    out.mkdir(exist_ok=True)
    Image.fromarray(ov).resize((ov.shape[1] * 2, ov.shape[0] * 2), Image.NEAREST).save(out / f"{sp}_iou.png")
    if "--flat" in sys.argv:
        tex = flat_tex(m)
    else:
        import paint16
        import paint as PP
        tex = PP.Painter(sp, "forest", True).paint(m)
        tex.save(out / f"{sp}_tex.png")
    ims = [P.render_view(m, tex, v_, 6) for v_ in ("side", "front", "top")]
    W = ims[0].width + ims[1].width
    H = max(ims[0].height + ims[2].height, ims[1].height)
    sheet = Image.new("RGB", (W, H), (34, 38, 46))
    sheet.paste(ims[0], (0, 0))
    sheet.paste(ims[2], (0, ims[0].height))
    sheet.paste(ims[1], (ims[0].width, 0))
    sheet.save(out / f"{sp}_views.png")
    print(f"{sp}: bones={len(m.order)} cubes={ncubes} atlas={m.tex_w}x{m.tex_h} scale={m.scale:.4f} "
          f"bbox z={m.bbox['z'][0]:.1f}..{m.bbox['z'][1]:.1f} y={m.bbox['y'][0]:.1f}..{m.bbox['y'][1]:.1f}  IoU={v:.3f}")
    return v


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0], float(args[1]) if len(args) > 1 else 4.0)
