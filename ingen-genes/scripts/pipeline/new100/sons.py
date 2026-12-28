"""InGen Genes, sounds made from nothing (no recording of anybody): python3 sons.py, needs ffmpeg with libvorbis.
rattle: hollow horny rings knock 50 times a second; every knock is a burst of noise between 2.5 and 14 kHz that dies within 8 ms, each a little different."""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
RES = Path(__file__).resolve().parents[3] / "common/src/main/resources/assets/ingen_genes/sounds"; HZ = 44100


def rattle(seed):
    g = np.random.default_rng(seed); n = int(HZ * 1.12); out = np.zeros(n + 2000); t = 0.0
    while t < 1.08:
        for part in (0, .45):                                       # out and back
            i = int((t + part / 50 + g.normal(0, .0006)) * HZ)
            if i < 0 or i >= n: continue
            m = int(HZ * .016); e = np.exp(-np.arange(m) / (HZ * .0042)); k = g.normal(0, 1, m) * e
            for f in (4300, 7100, 9800): k += .9 * np.sin(2 * np.pi * f * g.uniform(.93, 1.07) * np.arange(m) / HZ + g.uniform(0, 6)) * e
            out[i:i + m] += k * g.uniform(.65, 1.0) * (1 if part == 0 else .75)
        t += 1 / 50 * g.uniform(.95, 1.05)
    out = sosfilt(butter(3, [2500, 14000], "band", fs=HZ, output="sos"), out[:n]); f = int(HZ * .06); out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
    return out / np.abs(out).max() * .7


def save(a, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(HZ), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "4", str(path)], input=(a * 32767).astype("<i2").tobytes(), check=True)


if __name__ == "__main__":
    for i in (1, 2, 3): save(rattle(i), RES / f"entity/rattlesnake/rattle{i}.ogg")
