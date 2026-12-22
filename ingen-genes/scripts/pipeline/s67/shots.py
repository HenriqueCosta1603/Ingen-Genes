"""py -3 shots.py <obj> <prefix> views...   -> renders + contact sheet"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image
OUT = Path(__file__).resolve().parent / "out"
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
V = {"side": dict(cam=[-20, .8, 2.3], target=[0, .8, 2.3], ortho=13), "front": dict(cam=[0, -20, 2.3], target=[0, 0, 2.3], ortho=7.5), "back": dict(cam=[0, 20, 2.3], target=[0, 0, 2.3], ortho=7.5),
     "top": dict(cam=[0, .8, 25], target=[0, .8, 0], ortho=13, roll=90), "q": dict(cam=[-11.5, -10.5, 4.2], target=[0, .3, 2.0], lens=44), "qb": dict(cam=[-11, 11, 5], target=[0, 1, 2.0], lens=44),
     "head": dict(cam=[-4.6, -8.2, 4.5], target=[0, -4.35, 3.65], lens=60), "headside": dict(cam=[-8, -4.4, 3.7], target=[0, -4.4, 3.7], ortho=2.9), "headfront": dict(cam=[-.6, -10, 4], target=[0, -4.4, 3.7], ortho=2.9),
     "legs": dict(cam=[-6, -4.6, 2.0], target=[0, -.1, 1.5], lens=44), "feet": dict(cam=[-3, -3.5, 1.6], target=[0, -.4, .4], lens=50)}


def render(jobs, samples=24, chunk=None):
    p = OUT / f"_jobs{chunk or ''}.json"; p.write_text(json.dumps(dict(samples=samples, jobs=jobs)))
    r = subprocess.run([BL, "-b", "--factory-startup", "--python", str(OUT.parent / "render67.py"), "--", str(p)], capture_output=True, text=True, errors="replace")
    if "ALL_DONE" not in r.stdout: raise SystemExit(r.stdout[-2500:] + r.stderr[-2500:])


def sheet(files, out, cols=2):
    ims = [Image.open(f).convert("RGB") for f in files]; w, h = ims[0].size
    s = Image.new("RGB", (w * cols, h * -(-len(ims) // cols)))
    for i, im in enumerate(ims): s.paste(im, (i % cols * w, i // cols * h))
    s.save(out)


if __name__ == "__main__":
    obj, pre, views = sys.argv[1], sys.argv[2], sys.argv[3:]
    from concurrent.futures import ThreadPoolExecutor
    fs = [str(OUT / f"{pre}_{v}.png") for v in views]
    J = [dict(obj=obj, out=f, res=[1000, 620], **V[v]) for v, f in zip(views, fs)]
    k = 3
    with ThreadPoolExecutor(k) as ex: list(ex.map(lambda i: render(J[i::k], 10, f"{pre}{i}") if J[i::k] else None, range(k)))
    sheet(fs, OUT / f"{pre}.png")
