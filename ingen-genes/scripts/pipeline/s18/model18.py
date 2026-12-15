"""InGen Genes 2.0.18 (test) - bones + greedy boxes -> model_dsl.Model (for the GeckoLib animation generator, the
software preview and the exporters). numpy only."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from model_dsl import Model, Cube        # noqa: E402
import vox18 as V                        # noqa: E402

ROLE = {"body": "torso", "neck": "neck", "tail": "tail", "head": "head", "jaw": "jaw", "thigh": "thigh",
        "shin": "shin", "foot": "foot", "toe": "toe", "claw": "claw", "arm": "arm", "hand": "arm", "tooth": "tooth",
        "scute": "scute", "brow": "head", "eye": "head", "mouthin": "jaw"}


def build(sid, g, bones, bx, rects, target_h, shadow, required=(), tpx=2):
    """bones: (name, parent, (x, Z, Y) design px) in parent-first order. Cubes get .fuv in model units
    (texels / tpx) so preview.render (F = texture / tex_w) samples the right texels."""
    vs = g.vs
    m = Model(sid, target_h, shadow)
    absp = {}
    for name, parent, (x, Z, Y) in bones:
        p = (x / vs, Y / vs, Z / vs)
        absp[name] = p
        if parent is None:
            m.add(name, None, p)
        else:
            q = absp[parent]
            m.add(name, parent, (p[0] - q[0], p[1] - q[1], p[2] - q[2]))
    for name, parent in required:
        if name not in m.parts and (parent is None or parent in m.parts):
            m.add(name, parent, (0, 0, 0))
    gx0, gy0, gz0 = g.ox / vs, g.oy / vs, g.oz / vs
    for name, lst in bx.items():
        px, py, pz = absp[name]
        for i, (lo, hi, vis) in enumerate(lst):
            t = g.tags[int(g.tag[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].ravel()[0])]
            c = Cube(f"{name}_{i}", gx0 + lo[0] - px, gy0 + lo[1] - py, gz0 + lo[2] - pz,
                     hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], ROLE.get(t, "torso"))
            c.vis = vis
            c.fuv = {f: tuple(v / tpx for v in r) for f, r in rects.get((name, i), {}).items()}
            c.fuv_px = rects.get((name, i), {})
            c.grid = (tuple(lo), tuple(hi))
            m.parts[name].cubes.append(c)
    m.finalize()
    return m
