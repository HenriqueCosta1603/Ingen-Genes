"""InGen Genes 2.0.16 - reference panels of the user's sheet "Dinossauros de Minecraft em Blocos"
(references/_panel/dinos_blocos.png, 4x4 panels) -> references/<species>/target.png (panel crop),
mask.png (side silhouette of the animal, white on black) and mask_check.png (overlay for review).

Background of every panel is a smooth dark vignette with almost no texture, so the animal is every pixel
that differs from the smoothed background or has local texture. Per-species boxes drop the title, the
close-up inset, the swatches and the grey silhouette icon; the grass base is cut at the sole line and only
the feet columns are kept in the band where the feet stand on the base."""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
SHEET = ROOT / "references" / "_panel" / "dinos_blocos.png"
REF = ROOT / "references"
GRID = [["velociraptor", "deinonychus", "gallimimus", "dilophosaurus"],
        ["tyrannosaurus", "spinosaurus", "triceratops", "brachiosaurus"],
        ["stegosaurus", "ankylosaurus", "pteranodon", "carnotaurus"],
        ["parasaurolophus", "pachycephalosaurus", "compsognathus", "microraptor"]]
COLS = [(5, 383), (388, 766), (771, 1149), (1155, 1531)]
ROWS = [(5, 249), (253, 501), (505, 730), (734, 958)]

# per species (panel pixel coords): excl = boxes dropped (title, inset, swatches, icon);
# ground = sole line (everything below is the base); band = top of the base (between band and ground only the
# feet x-ranges are kept); feet = [(x0, x1), ...]; grass_y = below this y, strongly green pixels are grass.
CFG = {
    "velociraptor": dict(excl=[(0, 0, 125, 56), (312, 82, 378, 162), (272, 164, 378, 244)],
                         ground=207, band=168, feet=[(146, 172), (177, 204)], grass_y=150),
    "deinonychus": dict(excl=[(0, 0, 130, 56), (308, 24, 378, 84), (308, 100, 378, 166), (272, 166, 378, 244)],
                        ground=207, band=166, feet=[(133, 153), (162, 183)], grass_y=150),
    "gallimimus": dict(excl=[(0, 0, 140, 56), (310, 22, 378, 108), (310, 108, 378, 158), (268, 160, 378, 244)],
                       ground=207, band=172, feet=[(128, 158), (178, 214)], grass_y=150),
    "dilophosaurus": dict(excl=[(0, 0, 135, 56), (300, 10, 378, 22), (312, 104, 378, 156), (272, 160, 378, 244)],
                          ground=207, band=165, feet=[(114, 150), (182, 214)], grass_y=145),
    "tyrannosaurus": dict(excl=[(0, 0, 165, 58), (312, 30, 378, 118), (330, 118, 378, 170), (262, 164, 378, 244)],
                          ground=207, band=172, feet=[(84, 138), (152, 196)], grass_y=150),
    "spinosaurus": dict(excl=[(0, 0, 130, 56), (305, 25, 378, 110), (330, 118, 378, 170), (262, 168, 378, 244)],
                        ground=207, band=172, feet=[(95, 135), (145, 185)], grass_y=150),
    "carnotaurus": dict(excl=[(0, 0, 115, 50), (312, 30, 378, 104), (336, 112, 378, 164), (270, 164, 378, 244)],
                        ground=203, band=170, feet=[(124, 162), (160, 196)], grass_y=150),
    "triceratops": dict(excl=[(0, 0, 125, 56), (310, 30, 378, 112), (330, 118, 378, 170), (262, 176, 378, 244)],
                        ground=207, band=180, feet=[(90, 175), (190, 265)], grass_y=160),
    "stegosaurus": dict(excl=[(0, 0, 130, 56), (305, 28, 378, 108), (338, 112, 378, 166), (272, 166, 378, 244)],
                        ground=203, band=160, feet=[(122, 176), (198, 246)], grass_y=145),
    "ankylosaurus": dict(excl=[(0, 0, 130, 52), (310, 12, 378, 100), (338, 116, 378, 166), (300, 176, 378, 244)],
                         ground=200, band=168, feet=[(135, 180), (195, 255)], grass_y=150),
    "parasaurolophus": dict(excl=[(0, 0, 140, 50), (312, 26, 378, 100), (338, 106, 378, 156), (272, 158, 378, 244)],
                            ground=196, band=164, feet=[(105, 200)], grass_y=145),
    "pteranodon": dict(excl=[(0, 0, 112, 52), (315, 36, 378, 112), (338, 116, 378, 166), (276, 166, 378, 244)],
                       ground=197, band=170, feet=[(138, 170)], grass_y=150),
    "pachycephalosaurus": dict(excl=[(0, 0, 190, 50), (310, 8, 378, 92), (338, 98, 378, 150), (276, 158, 378, 244)],
                               ground=198, band=166, feet=[(118, 208)], grass_y=145),
    "compsognathus": dict(excl=[(0, 0, 130, 50), (312, 26, 378, 104), (338, 108, 378, 156), (276, 164, 378, 244)],
                          ground=199, band=170, feet=[(124, 146), (168, 200)], grass_y=145),
    "microraptor": dict(excl=[(0, 0, 125, 50), (310, 14, 378, 96), (338, 108, 378, 156), (285, 164, 378, 244)],
                        ground=200, band=168, feet=[(150, 205)], grass_y=150),
    "brachiosaurus": dict(excl=[(0, 0, 125, 56), (0, 0, 280, 3), (318, 0, 378, 10), (300, 36, 378, 170),
                                (276, 166, 378, 244)],
                          ground=211, band=186, feet=[(100, 170), (180, 235)], grass_y=165),
}


def panel_box(sp):
    for r, row in enumerate(GRID):
        if sp in row:
            c = row.index(sp)
            return COLS[c][0], ROWS[r][0], COLS[c][1], ROWS[r][1]
    raise KeyError(sp)


def panel(sp):
    return Image.open(SHEET).convert("RGB").crop(panel_box(sp))


def _box(a, r):
    """mean filter (2r+1)^2 with edge clamp, via cumulative sums"""
    p = np.pad(a, ((r + 1, r), (r + 1, r)), mode="edge").astype(float)
    c = p.cumsum(0).cumsum(1)
    k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def _dilate(m, r):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 127


def _erode(m, r):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(2 * r + 1))) > 127


def components(m):
    H, W = m.shape
    lab = np.zeros((H, W), int)
    sizes = [0]
    n = 0
    for y in range(H):
        for x in range(W):
            if m[y, x] and not lab[y, x]:
                n += 1
                q = deque([(y, x)])
                lab[y, x] = n
                s = 0
                while q:
                    cy, cx = q.popleft()
                    s += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = cy + dy, cx + dx
                        if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = n
                            q.append((yy, xx))
                sizes.append(s)
    return lab, sizes


def fill_holes(m):
    inv = ~m
    lab, sizes = components(inv)
    border = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    holes = ~np.isin(lab, list(border)) & inv
    return m | holes


def build_mask(sp):
    cfg = CFG[sp]
    im = panel(sp)
    a = np.asarray(im).astype(float)
    L = a.mean(axis=2)
    std = np.sqrt(np.maximum(0, _box(L * L, 1) - _box(L, 1) ** 2))
    bgm = (std < 1.3).astype(float)
    bg = np.stack([_box(a[..., c] * bgm, 12) for c in range(3)], -1) / np.maximum(_box(bgm, 12), 1e-3)[..., None]
    hole = _box(bgm, 12) < 0.05                       # no background nearby: keep as foreground
    diff = np.abs(a - bg).max(axis=2)
    fg = (diff > 10) | (std > 3.0) | hole
    H, W = fg.shape
    yy, xx = np.mgrid[0:H, 0:W]
    for (x0, y0, x1, y1) in cfg["excl"]:
        fg[(xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)] = False
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    grass = (g > r + 6) & (g > b + 18) & (g > 60) & (yy > cfg.get("grass_y", H))
    fg &= ~grass
    fg[yy > cfg["ground"]] = False
    band = (yy >= cfg["band"]) & (yy <= cfg["ground"])
    keep = np.zeros_like(fg)
    for (x0, x1) in cfg["feet"]:
        keep |= (xx >= x0) & (xx <= x1)
    fg &= ~band | keep
    # close small gaps (dark feathers next to the background), keep the animal component(s)
    fg = _erode(_dilate(fg, 1), 1) | fg
    lab, sizes = components(fg)
    big = max(range(1, len(sizes)), key=lambda i: sizes[i])
    out = lab == big
    for i in range(1, len(sizes)):                    # pieces split off by the close (claws, feather tips)
        if i != big and sizes[i] > 25:
            ys, xs = np.nonzero(lab == i)
            if _dilate(out, 4)[ys, xs].any():
                out |= lab == i
    out = fill_holes(out)
    return out


def save(sp):
    d = REF / sp
    d.mkdir(parents=True, exist_ok=True)
    im = panel(sp)
    im.save(d / "target.png")
    m = build_mask(sp)
    Image.fromarray((m * 255).astype(np.uint8)).save(d / "mask.png")
    np.save(d / "mask.npy", m)
    a = np.asarray(im).astype(float)
    ov = a * 0.45
    ov[m] = a[m] * 0.6 + np.array([255, 40, 160]) * 0.4
    edge = m & ~_erode(m, 1)
    ov[edge] = (255, 255, 0)
    Image.fromarray(ov.clip(0, 255).astype(np.uint8)).resize((im.width * 2, im.height * 2), Image.NEAREST).save(d / "mask_check.png")
    ys, xs = np.nonzero(m)
    info = dict(bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], area=int(m.sum()),
                ground=CFG[sp]["ground"])
    (d / "mask.json").write_text(json.dumps(info), encoding="utf-8")
    print(sp, info)
    return m


if __name__ == "__main__":
    for s in (sys.argv[1:] or CFG):
        save(s)
