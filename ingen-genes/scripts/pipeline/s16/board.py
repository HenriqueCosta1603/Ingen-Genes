"""InGen Genes 2.0.16 - before / after / reference board of one species -> docs/boards/<species>_2.0.16.png
    py -3 scripts/pipeline/s16/board.py <species>
Needs: docs/showcase/<sp>_v2015.png (2.0.15 render), docs/showcase/<sp>.png (new render, blender_model.py),
references/<sp>/target.png, docs/audit/iou/<sp>_{old,new}_overlay.png + iou.json (measure.py)."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
ROOT = HERE.parent.parent.parent
FONT = "C:/Windows/Fonts/segoeui.ttf"
FONTB = "C:/Windows/Fonts/segoeuib.ttf"
NAMES = {"velociraptor": "Velociraptor", "deinonychus": "Deinonychus", "gallimimus": "Gallimimus",
         "dilophosaurus": "Dilophosaurus", "tyrannosaurus": "Tyrannosaurus", "spinosaurus": "Spinosaurus",
         "triceratops": "Triceratops", "brachiosaurus": "Brachiosaurus", "stegosaurus": "Stegosaurus",
         "ankylosaurus": "Ankylosaurus", "pteranodon": "Pteranodon", "carnotaurus": "Carnotaurus",
         "parasaurolophus": "Parasaurolophus", "pachycephalosaurus": "Pachycephalosaurus",
         "compsognathus": "Compsognathus", "microraptor": "Microraptor"}


def fit(im, w, h, bg=(22, 22, 26)):
    im = im.convert("RGB")
    s = min(w / im.width, h / im.height)
    im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS if s < 1 else Image.NEAREST)
    out = Image.new("RGB", (w, h), bg)
    out.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    return out


def side_view(sp):
    import species as S
    import paint as P
    m = {f.__name__: f for f in S.ALL}[sp]().finalize()
    tex = P.Painter(sp, "forest", True).paint(m)
    return P.render_view(m, tex, "side", 8, bg=(22, 22, 26, 255)), m


def main(sp):
    f = ImageFont.truetype(FONT, 22)
    fb = ImageFont.truetype(FONTB, 30)
    fs = ImageFont.truetype(FONT, 18)
    cw, ch = 640, 420
    W = cw * 3 + 40
    H = 70 + ch + 50 + 300 + 70
    sheet = Image.new("RGB", (W, H), (14, 14, 17))
    d = ImageDraw.Draw(sheet)
    iou = json.loads((ROOT / "docs" / "audit" / "iou" / "iou.json").read_text(encoding="utf-8")).get(sp, {})
    side, m = side_view(sp)
    ncubes = sum(len(p.cubes) for p in m.parts.values())
    d.text((20, 14), f"{NAMES.get(sp, sp)}  -  InGen Genes 2.0.15 -> 2.0.16", font=fb, fill=(240, 232, 214))
    oc = iou.get("old_cubes")
    d.text((W - 900, 14), f"cubos {oc if oc else '?'} -> {ncubes}   |   IoU silhueta (comprimento) "
           f"{iou.get('old', 0):.2f} -> {iou.get('new', 0):.2f}", font=f, fill=(255, 210, 120))
    d.text((W - 900, 42), f"IoU normalizado pela altura {iou.get('old_h', 0):.2f} -> {iou.get('new_h', 0):.2f}",
           font=fs, fill=(220, 200, 150))
    cols = [("ANTES (2.0.15)", ROOT / "docs" / "showcase" / f"{sp}_v2015.png"),
            ("DEPOIS (2.0.16, proporção do jogo)", ROOT / "docs" / "showcase" / f"{sp}.png"),
            ("REFERÊNCIA (sua prancha)", ROOT / "references" / sp / "target.png")]
    y0 = 70
    for i, (lbl, p) in enumerate(cols):
        x = 10 + i * (cw + 10)
        sheet.paste(fit(Image.open(p), cw, ch), (x, y0))
        tw = d.textlength(lbl, font=f)
        d.rectangle([x, y0 + ch - 40, x + tw + 24, y0 + ch], fill=(10, 10, 12))
        d.text((x + 12, y0 + ch - 36), lbl, font=f, fill=(255, 230, 150))
    y1 = y0 + ch + 14
    d.text((20, y1), "Silhueta lateral contra a referência (branco = igual, vermelho = falta, azul = sobra)",
           font=fs, fill=(200, 200, 205))
    y1 += 32
    row = [("2.0.15  IoU %.2f" % iou.get("old", 0), ROOT / "docs" / "audit" / "iou" / f"{sp}_old_overlay.png"),
           ("2.0.16  IoU %.2f" % iou.get("new", 0), ROOT / "docs" / "audit" / "iou" / f"{sp}_new_overlay.png")]
    if sp == "pteranodon":
        d.text((20, H - 26), "Pteranodonte: a prancha mostra as asas abertas em perspectiva; a vista lateral pura deixa as "
               "asas de perfil, por isso o IoU lateral fica baixo.", font=fs, fill=(255, 160, 140))
    for i, (lbl, p) in enumerate(row):
        x = 10 + i * (cw + 10)
        sheet.paste(fit(Image.open(p), cw, 300, (0, 0, 0)), (x, y1))
        d.text((x + 10, y1 + 6), lbl, font=f, fill=(255, 230, 150))
    x = 10 + 2 * (cw + 10)
    sheet.paste(fit(side, cw, 300), (x, y1))
    d.text((x + 10, y1 + 6), "2.0.16 de lado (textura nova, sem esticar)", font=f, fill=(255, 230, 150))
    d.text((20, H - 50), "Modelo normal de Minecraft (caixas inteiras de tamanho natural) com a forma tirada do painel; "
           "textura pintada por região com a paleta da prancha, adaptada ao modelo.", font=fs, fill=(190, 190, 196))
    out = ROOT / "docs" / "boards"
    out.mkdir(parents=True, exist_ok=True)
    sheet.save(out / f"{sp}_2.0.16.png")
    print(out / f"{sp}_2.0.16.png")


if __name__ == "__main__":
    main(sys.argv[1])
