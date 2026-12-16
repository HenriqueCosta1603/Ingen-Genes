"""InGen Genes 2.0.61 - the current model of each two-legged species, as its generator builds it, checked against the
geo file the game loads (pivots must agree, or the animations would be solved for another skeleton)."""
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import far_kit as K                                   # noqa: E402

GEN = {"tyrannosaurus": "trex_far66", "allosaurus": "allo_far45", "carnotaurus": "carno_far40", "velociraptor": "raptor_far65",
       "dilophosaurus": "dilo_far32", "spinosaurus": "spino_far33", "baryonyx": "bary_far46", "compsognathus": "compy_far43",
       "triceratops": "trike_far34", "stegosaurus": "stego_far36", "ankylosaurus": "anky_far38", "brachiosaurus": "brachio_far35",
       "diplodocus": "diplo_far49", "parasaurolophus": "para_far41", "iguanodon": "igua_far48",
       "gallimimus": "galli_far31", "oviraptor": "ovi_far47", "microraptor": "micro_far44", "pachycephalosaurus": "pachy_far42"}


def load(species):
    g = importlib.import_module(GEN[species])
    m, hip = K.fit_ground(g.build, g.build.__defaults__[0])
    geo = json.loads((K.ASSETS / f"geo/entity/{species}.geo.json").read_text(encoding="utf-8"))["minecraft:geometry"][0]["bones"]
    return m, hip, {b["name"]: b for b in geo}


if __name__ == "__main__":
    from gait57 import Leg
    for s in list(GEN)[:8]:
        m, hip, geo = load(s)
        L = Leg(m, "l")
        print(s, "hip", round(hip, 2), round(L.hip, 2), "geo", geo["l_thigh"]["pivot"], "rot", geo["l_thigh"].get("rotation"), [round(x, 1) for x in L.rest],
              "legs", [round(x, 1) for x in (L.l1, L.l2, L.l3)], "toe", round(L.z0, 1), round(L.y0, 1), "scale", round(float(m.scale), 4),
              "missing", set(geo) ^ set(m.order), "| neck", [m.parts[n].rot[0] for n in ("neck_1", "neck_2", "head")], "low", round(float(m.bounds()[0][1]), 2))
