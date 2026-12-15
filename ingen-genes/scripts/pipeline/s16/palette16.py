"""InGen Genes 2.0.16 - palette of a species straight from its reference panel (k-means on the pixels of the
animal), plus a label map (which palette colour each panel pixel belongs to, majority-filtered) that the
painter samples to lay out regions the way the reference does.
    py -3 scripts/pipeline/s16/palette16.py <species>   -> references/<species>/palette16.png (+ labels)"""
import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
REF = ROOT / "references"


def kmeans(X, k, iters=40, seed=7):
    rng = np.random.default_rng(seed)
    # k-means++ init
    C = [X[rng.integers(len(X))]]
    for _ in range(1, k):
        d = np.min(((X[:, None, :] - np.array(C)[None]) ** 2).sum(-1), axis=1)
        p = d / d.sum()
        C.append(X[rng.choice(len(X), p=p)])
    C = np.array(C, float)
    for _ in range(iters):
        lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), axis=1)
        for j in range(k):
            sel = X[lab == j]
            if len(sel):
                C[j] = sel.mean(0)
    lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), axis=1)
    return C, lab


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def to_feat(X):
    """luma + chroma with chroma weighted up, so saturated colours (rufous, orange, teal) get their own cluster"""
    Y = 0.299 * X[:, 0] + 0.587 * X[:, 1] + 0.114 * X[:, 2]
    cb = (X[:, 2] - Y) * 1.9
    cr = (X[:, 0] - Y) * 1.9
    cg = (X[:, 1] - Y) * 1.9
    return np.stack([Y, cb, cr, cg], -1)


def build(sp, k=11):
    im = np.asarray(Image.open(REF / sp / "target.png").convert("RGB")).astype(float)
    mask = np.asarray(Image.open(REF / sp / "mask.png")) > 127
    core = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 127
    X = im[core]
    Cf, lab = kmeans(to_feat(X), k)
    C = np.array([X[lab == j].mean(0) if (lab == j).any() else X.mean(0) for j in range(k)])
    order = np.argsort([lum(c) for c in C])            # dark -> light
    C = C[order]
    remap = np.empty(k, int)
    remap[order] = np.arange(k)
    lab = remap[lab]
    counts = np.bincount(lab, minlength=k)
    L = np.full(mask.shape, -1, int)
    L[core] = lab
    # the outer 2 px of the silhouette are blended with the dark background in the render: they take the colour
    # of the nearest interior pixel instead (otherwise every model gets a black outline)
    inner = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 127
    L[~inner] = -1
    # majority filter 3x3 inside the mask (drops single-pixel noise, keeps feather rows)
    L2 = L.copy()
    H, W = L.shape
    for y in range(H):
        for x in range(W):
            if L[y, x] < 0:
                continue
            win = L[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
            win = win[win >= 0]
            bc = np.bincount(win, minlength=k)
            if bc.max() >= 5:
                L2[y, x] = int(np.argmax(bc))
    # fill outside the mask with the nearest label (multi-source BFS) so plates sticking out still sample
    F = L2.copy()
    q = deque((y, x) for y, x in zip(*np.nonzero(F >= 0)))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and F[yy, xx] < 0:
                F[yy, xx] = F[y, x]
                q.append((yy, xx))
    pal = [tuple(int(round(v)) for v in c) for c in C]
    return dict(colors=pal, counts=[int(c) for c in counts]), F, L2


def save(sp, k=11):
    info, F, L2 = build(sp, k)
    d = REF / sp
    np.save(d / "labels16.npy", F.astype(np.int8))
    (d / "palette16.json").write_text(json.dumps(info), encoding="utf-8")
    pal = np.array(info["colors"], np.uint8)
    rec = np.zeros(L2.shape + (3,), np.uint8)
    rec[L2 >= 0] = pal[L2[L2 >= 0]]
    tgt = Image.open(d / "target.png").convert("RGB")
    W, H = tgt.size
    sheet = Image.new("RGB", (W * 2 + 10, H + 60), (24, 24, 28))
    sheet.paste(tgt, (0, 0))
    sheet.paste(Image.fromarray(rec), (W + 10, 0))
    dr = ImageDraw.Draw(sheet)
    tot = sum(info["counts"])
    for i, (c, n) in enumerate(zip(info["colors"], info["counts"])):
        dr.rectangle([8 + i * 52, H + 8, 8 + i * 52 + 44, H + 40], fill=c)
        dr.text((10 + i * 52, H + 42), f"{i}:{100 * n / tot:.0f}%", fill=(230, 230, 230))
    sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
    sheet.save(d / "palette16.png")
    print(sp, info)


if __name__ == "__main__":
    for s in sys.argv[1:]:
        save(s)
