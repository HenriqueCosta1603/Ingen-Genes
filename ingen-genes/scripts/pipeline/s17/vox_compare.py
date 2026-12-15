"""InGen Genes - voxel T. rex test: ficha | 2.0.17 | first Blockbench test (201 cubes) | voxel test, side / 3/4 /
front at the same scale, plus IoU vs the sheet's side mask (rest pose and the sheet's stride).
py -3 vox_compare.py [out_dir]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
ROOT = HERE.parent.parent.parent
import species as S          # noqa: E402
import paint_hd as PH        # noqa: E402
import preview as PV         # noqa: E402
import sil                   # noqa: E402
import sculptor as SC        # noqa: E402
import bb_trex               # noqa: E402
import vox_export as VE      # noqa: E402
from bb_compare import fit, BG_COL   # noqa: E402

STRIDE = {"l_thigh": (18, 0, 0), "r_thigh": (-14, 0, 0), "l_shin": (-5.4, 0, 0), "r_shin": (4.2, 0, 0)}


def iou(m, ppu, pose=None):
    ref = np.asarray(Image.open(ROOT / "references" / "tyrannosaurus" / "sheet17" / "side_mask.png")) > 127
    v, _ = SC.iou(ref, sil.silhouette(m, "side", ppu, 1.0, pose=pose), norm="length")
    return v


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    old = {f.__name__: f for f in S.ALL}["tyrannosaurus"]().finalize()
    bb = bb_trex.tyrannosaurus_bb().finalize()
    vox, vtex = VE.build()
    rows = []
    for lab, m, tex, ppu, k in (("2.0.17 (no jogo)", old, None, 4.0, 1), ("1o teste (caixas)", bb, None, 4.0, 1),
                                ("teste voxel", vox, vtex, 2.0, 2)):
        tex = tex or PH.PainterHD(m, "forest", True).paint()
        n = sum(len(m.parts[b].cubes) for b in m.order)
        rows.append(dict(lab=lab, m=m, tex=tex, cubes=n, k=k, iou=iou(m, ppu), iou_s=iou(m, ppu, STRIDE)))
        print(f"{lab:18s} cubes={n:5d} IoU={rows[-1]['iou']:.3f} IoU(passada da ficha)={rows[-1]['iou_s']:.3f}")
    ref = Image.open(ROOT / "references" / "tyrannosaurus" / "sheet17" / "panel.png").convert("RGB")
    W, Hs = 460, 280
    cols = [("ficha", None)] + [(r["lab"], r) for r in rows]
    board = Image.new("RGB", (10 + len(cols) * (W + 10), Hs * 3 + 90), (16, 16, 20))
    d = ImageDraw.Draw(board)
    for ci, (lab, r) in enumerate(cols):
        x = 10 + ci * (W + 10)
        d.text((x + 4, 6), lab if r is None else f"{lab}: {r['cubes']} cubos, IoU {r['iou']:.2f}",
               fill=(255, 220, 90))
        if r is None:
            board.paste(fit(ref.crop((0, 20, 330, 190)), W, Hs), (x, 26))
            board.paste(fit(ref.crop((5, 175, 120, 236)), W, Hs), (x, 36 + Hs))
            board.paste(fit(ref.crop((125, 175, 240, 236)), W, Hs), (x, 46 + 2 * Hs))
            continue
        m, tex, k = r["m"], r["tex"], r["k"]
        views = [PV.render(m, tex, 0, 0, 6 / k, 1.0, bg=BG_COL),
                 PV.render(m, tex, 32, 18, 6 / k, 1.0, bg=BG_COL),
                 PV.render(m, tex, 90, 5, 6 / k, 1.0, bg=BG_COL)]
        for vi, im in enumerate(views):
            board.paste(fit(im, W, Hs), (x, 26 + vi * (Hs + 10)))
    d.text((10, Hs * 3 + 60), "lado / 3/4 / frente (cada quadro ajustado ao espaco). Os testes sao arquivos separados, o mod nao foi"
           " alterado.", fill=(200, 200, 200))
    board.save(out / "voxel_teste_trex.png")
    PV.render(vox, vtex, 30, 16, 5, 1.0, bg=BG_COL).save(out / "voxel_34_big.png")
    PV.render(vox, vtex, 0, 0, 5, 1.0, bg=BG_COL).save(out / "voxel_side_big.png")
    PV.render(vox, vtex, 150, 20, 5, 1.0, bg=BG_COL).save(out / "voxel_back34_big.png")
    return rows


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "audit" / "s17" / "blockbench")
