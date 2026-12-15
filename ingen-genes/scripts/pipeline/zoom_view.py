"""2.0.15 helper: big software render (side / top / front) of one species -> docs/audit/<sp>_zoom.png
    py -3 scripts/pipeline/zoom_view.py <species> [pixels_per_unit] [variant] [male|female]"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import species as S   # noqa: E402
import paint as P     # noqa: E402

sp = sys.argv[1]
ppu = int(sys.argv[2]) if len(sys.argv) > 2 else 5
variant = sys.argv[3] if len(sys.argv) > 3 else "forest"
male = (sys.argv[4] if len(sys.argv) > 4 else "male") == "male"
m = {f.__name__: f for f in S.ALL}[sp]().finalize()
tex = P.Painter(m.id, variant, male).paint(m)
ims = [P.render_view(m, tex, v, ppu) for v in ("side", "top", "front")]
W = max(ims[0].width, ims[1].width) + ims[2].width
H = max(ims[0].height + ims[1].height, ims[2].height)
s = Image.new("RGBA", (W, H), (34, 38, 46, 255))
s.paste(ims[0], (0, 0))
s.paste(ims[1], (0, ims[0].height))
s.paste(ims[2], (max(ims[0].width, ims[1].width), 0))
out = HERE.parent.parent / "docs" / "audit" / f"{sp}_zoom{'' if variant == 'forest' and male else '_' + variant + ('_m' if male else '_f')}.png"
s.save(out)
print(out, len(m.order), "bones", sum(len(p.cubes) for p in m.parts.values()), "cubes", m.tex_w, "x", m.tex_h,
      "scale", round(m.scale, 3))
