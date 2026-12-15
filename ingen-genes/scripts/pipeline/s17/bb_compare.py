"""InGen Genes - Blockbench test: ficha | 2.0.17 | teste (side + 3/4 + front), IoU vs the sheet's side mask.
py -3 bb_compare.py [out_dir]"""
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
import build_geo as BG       # noqa: E402
import paint_hd as PH        # noqa: E402
import preview as PV         # noqa: E402
import sil                   # noqa: E402
import sculptor as SC        # noqa: E402
import bb_trex               # noqa: E402

BG_COL = (24, 25, 30)


def fit(im, w, h):
    k = min(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    out = Image.new("RGB", (w, h), BG_COL)
    out.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return out


def iou(m, stretch):
    ref = np.asarray(Image.open(ROOT / "references" / "tyrannosaurus" / "sheet17" / "side_mask.png")) > 127
    v, ov = SC.iou(ref, sil.silhouette(m, "side", 4.0, stretch), norm="length")
    return v, Image.fromarray(ov)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    old = {f.__name__: f for f in S.ALL}["tyrannosaurus"]().finalize()
    new = bb_trex.tyrannosaurus_bb().finalize()
    rows = []
    for lab, m in (("2.0.17 (no jogo)", old), ("teste Blockbench", new)):
        st = BG.stretch(m)
        tex = PH.PainterHD(m, "forest", True).paint()
        v1, ov1 = iou(m, 1.0)
        vs, ovs = iou(m, st)
        n = sum(len(m.parts[b].cubes) for b in m.order)
        rows.append(dict(lab=lab, m=m, tex=tex, st=st, iou1=v1, ious=vs, ov=ov1, cubes=n))
        print(f"{lab:18s} cubes={n:4d} tex={m.tex_w}x{m.tex_h} stretch_jogo={st:.2f} IoU(sem stretch)={v1:.3f} "
              f"IoU(com stretch do jogo)={vs:.3f}")
    new_tex = rows[1]["tex"]
    new_tex.save(out / "tyrannosaurus_bb.png")
    ref = Image.open(ROOT / "references" / "tyrannosaurus" / "sheet17" / "panel.png").convert("RGB")
    W, Hs = 520, 300
    cols = [("ficha", None)] + [(r["lab"], r) for r in rows]
    board = Image.new("RGB", (W * 3 + 40, Hs * 3 + 120), (16, 16, 20))
    d = ImageDraw.Draw(board)
    for ci, (lab, r) in enumerate(cols):
        x = 10 + ci * (W + 10)
        d.text((x + 4, 6), lab if r is None else f"{lab}: {r['cubes']} cubos, IoU {r['iou1']:.2f}",
               fill=(255, 220, 90))
        if r is None:
            board.paste(fit(ref.crop((0, 20, 330, 190)), W, Hs), (x, 26))
            board.paste(fit(ref.crop((5, 175, 120, 236)), W, Hs), (x, 36 + Hs))
            board.paste(fit(ref.crop((125, 175, 240, 236)), W, Hs), (x, 46 + 2 * Hs))
            continue
        m, tex = r["m"], r["tex"]
        views = [PV.render(m, tex, 0, 0, 6, 1.0, bg=BG_COL),
                 PV.render(m, tex, 32, 18, 6, 1.0, bg=BG_COL),
                 PV.render(m, tex, 90, 5, 6, 1.0, bg=BG_COL)]
        for vi, im in enumerate(views):
            board.paste(fit(im, W, Hs), (x, 26 + vi * (Hs + 10)))
    d.text((10, Hs * 3 + 66), "lado / 3/4 / frente, mesma escala, sem o stretch do renderer. Teste = arquivo separado,"
           " o mod nao foi alterado.", fill=(200, 200, 200))
    board.save(out / "blockbench_teste_trex.png")
    rows[1]["ov"].save(out / "bb_side_overlay.png")
    rows[0]["ov"].save(out / "old_side_overlay.png")
    # big views of the test alone
    PV.render(new, new_tex, 30, 16, 10, 1.0, bg=BG_COL).save(out / "bb_34_big.png")
    PV.render(new, new_tex, 0, 0, 10, 1.0, bg=BG_COL).save(out / "bb_side_big.png")
    return rows


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "audit" / "s17" / "blockbench")
