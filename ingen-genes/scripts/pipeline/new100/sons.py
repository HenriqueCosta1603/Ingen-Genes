"""InGen Genes, sounds made from nothing (no recording of anybody): python3 sons.py, needs ffmpeg with libvorbis.
rattle: hollow horny rings knock 50 times a second; every knock is a burst of noise between 2.5 and 14 kHz that dies within 8 ms, each a little different.
voices of the birds (2.0.77): notes drawn as pitch over time, with overtones, breath and a flutter; pitch, length and rhythm of the notes after the descriptions and frequency ranges on Wikipedia and All About Birds."""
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


def note(g, T, F, over=(1,), breath=0.0, flutter=(0, 0), shape=(.08, .35), rasp=0.0):
    """T seconds; F = pitch points (share of T, Hz); over = strength of the overtones; flutter = (times a second, depth); shape = share of T to rise and to fade"""
    n = int(T * HZ); t = np.arange(n) / n; f = np.exp(np.interp(t, [a for a, _ in F], [np.log(b) for _, b in F])); f *= 1 + rasp * sosfilt(butter(2, 180, fs=HZ, output="sos"), g.normal(0, 6, n)); ph = 2 * np.pi * np.cumsum(f) / HZ
    a = sum(k * np.sin((i + 1) * ph + g.uniform(0, 6)) * ((i + 1) * f < 17000) for i, k in enumerate(over)); a = a / max(1e-9, np.abs(a).max())
    if breath: c = np.median(f); a = a * (1 - breath) + breath * sosfilt(butter(2, [c * .8, min(16000, c * 5)], "band", fs=HZ, output="sos"), g.normal(0, 1.2, n))
    if flutter[0]: a *= 1 - flutter[1] * (.5 + .5 * np.sin(2 * np.pi * flutter[0] * t * T))
    e = np.minimum(1, t / shape[0]) * np.minimum(1, (1 - t) / shape[1]); return a * np.sin(np.pi / 2 * e) ** 1.4


def song(g, notes, loud=.7):
    """notes = (gap before it, volume, samples)"""
    out = [np.zeros(int(.01 * HZ))]
    for gap, v, a in notes: out += [np.zeros(int(gap * HZ)), a * v]
    out = np.concatenate(out + [np.zeros(int(.03 * HZ))]); echo = np.zeros(len(out) + int(.25 * HZ)); echo[:len(out)] += out
    for d, k in ((.031, .10), (.067, .07), (.113, .045)): i = int(d * HZ); echo[i:i + len(out)] += out * k                 # a little air around it
    return echo / np.abs(echo).max() * loud


def eagle(g):
    j = lambda f: f * g.uniform(.96, 1.04)
    return song(g, [(g.uniform(.10, .16) if i else 0, 1 - .1 * i, note(g, g.uniform(.13, .18), [(0, j(1350)), (.3, j(2250)), (.6, j(2050)), (1, j(1250))], (1, .55, .3, .15), .10, (0, 0), (.12, .4), .02)) for i in range(int(g.integers(3, 6)))])


def crow(g):
    j = lambda f: f * g.uniform(.95, 1.05)
    return song(g, [(g.uniform(.14, .22) if i else 0, 1, note(g, g.uniform(.26, .34), [(0, j(430)), (.2, j(560)), (.7, j(520)), (1, j(400))], (.35, .6, 1, .95, .7, .75, .5, .4, .3, .22, .16, .1), .22, (72, .55), (.06, .3), .09)) for i in range(int(g.integers(1, 4)))])


def vulture(g):
    n = int(HZ * g.uniform(.7, 1.0)); t = np.arange(n) / n; a = sosfilt(butter(2, [900, 5200], "band", fs=HZ, output="sos"), g.normal(0, 1, n)) * (1 - .5 * (.5 + .5 * np.sin(2 * np.pi * 34 * t * n / HZ))); a *= np.minimum(1, t / .15) * np.minimum(1, (1 - t) / .4); return a / np.abs(a).max() * .6


def pigeon(g):
    j = lambda f: f * g.uniform(.97, 1.03); o = (1, .28, .10, .05)
    return song(g, [(0, .7, note(g, .28, [(0, j(310)), (.5, j(400)), (1, j(350))], o, .05, (0, 0), (.25, .4))), (.03, 1, note(g, .62, [(0, j(330)), (.25, j(480)), (.7, j(440)), (1, j(330))], o, .05, (24, .5), (.15, .3))), (.08, .8, note(g, .30, [(0, j(360)), (.4, j(420)), (1, j(320))], o, .05, (0, 0), (.2, .5)))])


def cardinal(g):
    j = lambda f: f * g.uniform(.97, 1.03); o = (1, .06)
    if g.random() < .5: q = [(.10 if i else 0, .9, note(g, .34, [(0, j(5200)), (.35, j(3300)), (1, j(2300))], o, 0, (0, 0), (.08, .3))) for i in range(3)] + [(.05, .8, note(g, .12, [(0, j(2200)), (1, j(3400))], o, 0, (0, 0), (.15, .3))) for _ in range(5)]
    else: q = [(.05, .9, note(g, .20, [(0, j(2000)), (.5, j(3000)), (1, j(4300))], o, 0, (0, 0), (.12, .25))) for _ in range(6)]
    return song(g, q)


def robin(g):
    q = []
    for i in range(int(g.integers(7, 11))):
        f = g.choice([2600, 3300, 4100, 5200, 6200]) * g.uniform(.95, 1.05); T = g.choice([.07, .10, .16, .22]); w = g.uniform(.75, 1.4); fl = (g.uniform(28, 45), .8) if g.random() < .3 else (0, 0)
        q.append((g.choice([.02, .05, .12]), g.uniform(.5, 1), note(g, T * (1.8 if fl[0] else 1), [(0, f), (.5, f * w), (1, f * g.uniform(.8, 1.2))], (1, .05), 0, fl, (.15, .35))))
    return song(g, q, .55)


def hummingbird(g):
    return song(g, [(g.uniform(.05, .09), g.uniform(.6, 1), note(g, g.uniform(.03, .05), [(0, 7200 * g.uniform(.95, 1.05)), (.4, 9000), (1, 6200)], (1, .2), .05, (0, 0), (.15, .4))) for _ in range(int(g.integers(4, 9)))], .45)


def hum(g):
    """the wings themselves: 48 beats a second, loops"""
    n = int(HZ * 1.0); t = np.arange(n) / HZ; a = sum(k * np.sin(2 * np.pi * 48 * (i + 1) * t + p) for i, (k, p) in enumerate(((.4, 0), (1, 1), (.7, 2), (.55, .4), (.35, 1.2), (.2, 2.2), (.12, .7)))); a += sosfilt(butter(2, [200, 1500], "band", fs=HZ, output="sos"), g.normal(0, .5, n)) * (.6 + .4 * np.sin(2 * np.pi * 48 * t)); return a / np.abs(a).max() * .5


def duck(g):
    j = lambda f: f * g.uniform(.96, 1.04); N = int(g.integers(2, 6))
    return song(g, [(.07 if i else 0, 1 - .13 * i, note(g, .22 - .02 * i, [(0, j(360 - 14 * i)), (.2, j(430 - 16 * i)), (1, j(300 - 12 * i))], (.4, .7, 1, .9, .8, 1, .8, .45, .3, .2, .15, .1), .12, (0, 0), (.05, .35), .05)) for i in range(N)])


def penguin(g):
    """brays like a donkey: short breaths drawn in, then one long rough cry"""
    j = lambda f: f * g.uniform(.95, 1.05); o = (.5, .9, 1, .8, .7, .55, .5, .35, .25, .18, .12, .08)
    q = [(g.uniform(.05, .09), .45 + .1 * i, note(g, g.uniform(.13, .18), [(0, j(300)), (.5, j(390 + 20 * i)), (1, j(330))], o, .25, (46, .4), (.2, .4), .08)) for i in range(int(g.integers(2, 5)))]
    return song(g, q + [(.04, 1, note(g, g.uniform(.7, 1.0), [(0, j(360)), (.15, j(520)), (.7, j(480)), (1, j(290))], o, .16, (58, .5), (.08, .35), .07))])


def pulses(g, f, rate, T, over, fade=.25, breath=.05, swell=.2):
    """a row of short pulses of one tone: the call of a frog"""
    n = int(HZ * T); t = np.arange(n) / HZ; out = np.zeros(n); k = 0.0
    while k < T - .02:
        w = min(.8 / rate, .09); m = int(HZ * w); i = int(k * HZ); m = min(m, n - i); u = np.arange(m) / m; e = np.minimum(1, u / .12) * (1 - u) ** .8; q = f * g.uniform(.985, 1.015) * (1 + .05 * u)
        out[i:i + m] += e * sum(a * np.sin(2 * np.pi * q * (h + 1) * np.arange(m) / HZ) for h, a in enumerate(over)) + e * breath * g.normal(0, 1, m); k += g.uniform(.96, 1.04) / rate
    a = np.minimum(1, t / (swell * T)) * np.minimum(1, (T - t) / (fade * T)); out *= a; return out / np.abs(out).max() * .6


def frog_buzz(g): return pulses(g, 3300, 70, 1.7, (1, .35, .12), breath=.12)                                        # soft, hardly heard from afar
def frog_trill(g): return pulses(g, 1850, 13, 1.9, (1, .22, .08))                                               # even notes, 13 a second
def frog_peep(g): return pulses(g, 4300, 5, .26, (1, .06), fade=.5, breath=.02, swell=.15)                       # one short high whistle


FROGS = dict(dart_frog=((frog_buzz, "buzz"), (frog_trill, "trill")), glass_frog=((frog_peep, "peep"),))
BIRDS = dict(golden_eagle=(eagle, "call"), crow=(crow, "call"), black_vulture=(vulture, "hiss"), pigeon=(pigeon, "coo"), cardinal=(cardinal, "song"), robin=(robin, "song"), hummingbird=(hummingbird, "chirp"), duck=(duck, "quack"), penguin=(penguin, "bray"))


def save(a, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(HZ), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "4", str(path)], input=(a * 32767).astype("<i2").tobytes(), check=True)


if __name__ == "__main__":
    if "rattle" in sys.argv: [save(rattle(i), RES / f"entity/rattlesnake/rattle{i}.ogg") for i in (1, 2, 3)]
    for b, (f, n) in BIRDS.items():
        if b in sys.argv: [save(f(np.random.default_rng(100 + i)), RES / f"entity/{b}/{n}{i}.ogg") for i in (1, 2, 3)]
    for b, V in FROGS.items():
        if b in sys.argv: [save(f(np.random.default_rng(100 + i)), RES / f"entity/{b}/{n}{i}.ogg") for f, n in V for i in (1, 2, 3)]
    if "hummingbird" in sys.argv: save(hum(np.random.default_rng(1)), RES / "entity/hummingbird/hum1.ogg")
