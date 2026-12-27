"""Bottomless mud (track/MireBlock.java): a wet, dark surface a little below the ground around it, model, block state, tag."""
import json, math
from pathlib import Path
from PIL import Image
RES = Path(__file__).resolve().parents[3] / "common/src/main/resources"; A = RES / "assets/ingen_genes"; N = 16
RAMP = [(33, 28, 27), (42, 36, 34), (51, 44, 42), (62, 54, 51), (92, 84, 82), (140, 134, 136)]


def wave(x, y):
    """seamless over the edges of the block"""
    k = 2 * math.pi / N
    return math.sin(k * x + 1.6 * math.sin(k * y + .7)) + .7 * math.sin(2 * k * y - k * x + 1.1) + .5 * math.sin(3 * k * x + 2 * k * y)


def main():
    I = Image.new("RGB", (N, N))
    for x in range(N):
        for y in range(N):
            w = wave(x, y); t = 0 if w < -1.1 else 1 if w < -.2 else 2 if w < .9 else 3
            if t == 3 and wave(x, y - 1) <= .9: t = 5 if x % 5 == 2 else 4                          # the wet rim of a ripple catches the light
            I.putpixel((x, y), RAMP[t])
    I.save(A / "textures/block/mire.png")
    side = {"uv": [0, 1, 16, 16], "texture": "#side"}
    m = {"parent": "minecraft:block/block", "textures": {"particle": "minecraft:block/mud", "side": "minecraft:block/mud", "top": "ingen_genes:block/mire"}, "elements": [{"from": [0, 0, 0], "to": [16, 15, 16], "faces": {
        **{s: {**side, "cullface": s} for s in ("north", "south", "east", "west")}, "down": {"texture": "#side", "cullface": "down"}, "up": {"texture": "#top"}}}]}
    (A / "models/block/mire.json").write_text(json.dumps(m, indent=2) + "\n")
    (A / "blockstates/mire.json").write_text(json.dumps({"variants": {"": {"model": "ingen_genes:block/mire"}}}, indent=2) + "\n")


if __name__ == "__main__": main()
