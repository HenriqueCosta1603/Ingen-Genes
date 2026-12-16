"""InGen Genes 2.0.58 - adds the "dead" pose to every species: neck and tail bent back over the body, jaws open, legs
loose, as articulated skeletons are so often found (the opisthotonic death pose). The renderer lays the body on its
side. Only pitch is used, so the side it falls on does not matter. Run again after regenerating animations."""
import json
import re
from pathlib import Path

AS = Path(__file__).resolve().parents[3] / "common/src/main/resources/assets/ingen_genes"
SP = re.findall(r'add\("(\w+)"', (AS.parents[2] / "java/com/ingen/ingengenes/entity/DinoSpecies.java").read_text(encoding="utf-8"))
for s in SP:
    bones = [b["name"] for b in json.loads((AS / f"geo/entity/{s}.geo.json").read_text(encoding="utf-8"))["minecraft:geometry"][0]["bones"]]
    p = AS / f"animations/entity/{s}.animation.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    necks = [b for b in bones if b.startswith("neck")]
    pose = {"head": -14, "jaw": 20}
    pose.update({b: -48 / len(necks) for b in necks})
    pose.update({b: v for b, v in {"tail_1": 4, "tail_2": 8, "tail_3": 10, "tail_4": 10}.items()})
    for side, k in (("l_", 1), ("r_", -1)):
        pose.update({side + "thigh": 14 * k, side + "shin": 16, side + "foot": 22, side + "toe": 24, side + "arm": 10 * k, side + "hand": 12})
    for leg, k in (("fl_", 1), ("fr_", -1), ("bl_", -1), ("br_", 1)):
        pose.update({leg + "upper": 14 * k, leg + "lower": 14, leg + "foot": 18})
    pose.update({"l_leg": 14, "r_leg": -14, "tail": 4})
    d["animations"][f"animation.{s}.dead"] = {"animation_length": 1.0, "loop": True, "bones": {
        b: {"rotation": {"0": [round(v, 2), 0, 0], "1": [round(v, 2), 0, 0]}} for b, v in pose.items() if b in bones}}
    p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    print(s, len(necks), "neck bones,", len([b for b in pose if b in bones]), "posed")
