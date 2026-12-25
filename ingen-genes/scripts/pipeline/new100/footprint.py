"""Footprints of the dinosaurs (track/FootprintBlock.java): 9 small see-through pictures (dark hollow, pale rim of pushed up mud), the flat models and the block states."""
import json, math, sys
from pathlib import Path
from PIL import Image
RES = Path(__file__).resolve().parents[3] / "common/src/main/resources"; A = RES / "assets/ingen_genes"
LEN = (6, 10, 17); CANVAS = (16, 16, 32)                                                   # texels: 16 to a block


def inside(foot, x, y, L):
    """x to the right, y towards the toes, from the middle; the print is L long"""
    def toe(x0, y0, turn, l, w0, w1):
        a = math.radians(turn); u, v = x - x0, y - y0; p, q = u * math.sin(a) + v * math.cos(a), u * math.cos(a) - v * math.sin(a)
        return 0 <= p <= l and abs(q) <= (w0 + (w1 - w0) * p / l) / 2
    if foot == "clawed": return math.hypot(x / 1.05, y + .28 * L) < .20 * L or toe(0, -.2 * L, 0, .70 * L, .22 * L, .08 * L) or any(toe(k * .08 * L, -.24 * L, k * 30, .60 * L, .19 * L, .07 * L) for k in (1, -1))
    if foot == "blunt": return math.hypot(x / 1.2, y + .26 * L) < .22 * L or toe(0, -.1 * L, 0, .60 * L, .30 * L, .25 * L) or any(toe(k * .12 * L, -.22 * L, k * 34, .60 * L, .26 * L, .21 * L) for k in (1, -1))
    return math.hypot(x / .84, y) < .5 * L or .30 * L < y < .56 * L and -.34 * L < x < .34 * L and (x / L * 4.2) % 1 > .22      # a pad with blunt nails in front


def picture(foot, k):
    N, L = CANVAS[k], LEN[k]; I = Image.new("RGBA", (N, N), (0, 0, 0, 0)); c = N / 2; f = lambda i, j: inside(foot, i + .5 - c, c - j - .5, L)
    for i in range(N):
        for j in range(N):
            if f(i, j): I.putpixel((i, j), (24, 16, 10, 150 if f(i, j - 1) else 185))                      # the wall on the far side lies in the shade
            elif any(f(i + a, j + b) for a, b in ((0, -1), (1, 0), (-1, 0), (0, 1))): I.putpixel((i, j), (255, 246, 226, 60 if f(i, j - 1) else 26) if k or f(i, j - 1) else (0, 0, 0, 0))
    return I


def main():
    (A / "textures/block").mkdir(parents=True, exist_ok=True); out = A / "models/block/footprint"; out.mkdir(parents=True, exist_ok=True); V = {}
    for foot in ("clawed", "blunt", "round"):
        for k in range(3):
            picture(foot, k).save(A / f"textures/block/footprint_{foot}_{k}.png")
            for odd in (0, 1):
                for q in range(4):
                    x, z = 4 + 8 * (q & 1), 4 + 8 * (q >> 1); h = CANVAS[k] / 2; y = round(.2 + .03 * (q + 4 * odd), 2)          # never two in one plane
                    e = {"from": [x - h, y, z - h], "to": [x + h, y, z + h], "shade": False, "faces": {"up": {"uv": [0, 0, 16, 16], "texture": "#print"}}}
                    if odd: e["rotation"] = {"origin": [x, y, z], "axis": "y", "angle": -45}
                    t = f"ingen_genes:block/footprint_{foot}_{k}"
                    (out / f"{foot}_{k}_{odd}_{q}.json").write_text(json.dumps({"ambientocclusion": False, "render_type": "minecraft:translucent", "textures": {"particle": t, "print": t}, "elements": [e]}) + "\n")
            for turn in range(8):
                for q in range(4):
                    a, b = 2 * (q & 1) - 1, 2 * (q >> 1) - 1
                    for _ in range(turn // 2): a, b = b, -a                                                           # the state turns the model, so its corner is turned back first
                    V[f"foot={foot},quarter={q},size={k},turn={turn}"] = {"model": f"ingen_genes:block/footprint/{foot}_{k}_{turn % 2}_{(a > 0) + 2 * (b > 0)}", **({"y": turn // 2 * 90} if turn > 1 else {})}
    (A / "blockstates/footprint.json").write_text(json.dumps({"variants": V}, indent=1) + "\n")
    tag = RES / "data/ingen_genes/tags/block/takes_footprints.json"
    tag.write_text(json.dumps({"replace": False, "values": ["minecraft:" + b for b in ("sand", "red_sand", "mud", "clay", "snow_block", "soul_sand", "soul_soil", "dirt", "coarse_dirt", "rooted_dirt")]}, indent=2) + "\n")
    for l, n in (("pt_br", "Pegada de Dinossauro"), ("en_us", "Dinosaur Footprint")):
        p = A / f"lang/{l}.json"; s = p.read_text(encoding="utf-8")
        if "block.ingen_genes.footprint" not in s: i = s.index('"block.ingen_genes.dino_nest"'); p.write_text(s[:i] + f'"block.ingen_genes.footprint": "{n}",\n' + s[s.rindex("\n", 0, i) + 1:i] + s[i:], encoding="utf-8")


if __name__ == "__main__": main()
