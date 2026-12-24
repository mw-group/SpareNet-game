"""Makes every sound of Mind the Vase from oscillators, plucked strings and noise: python3 sound/make.py
Ten kinds of furniture that can be told apart with closed eyes, and a small brass-and-bass tune for people who carry things."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1014); TAU = 2 * np.pi
def t(sec): return np.arange(int(sec * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def noise(n): return rng.standard_normal(n)
def write(path, x, rate=SR):
    with wave.open(str(path), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype('<i2').tobytes())
def save(name, x, peak=0.6):
    x = x.copy(); x[:20] *= np.linspace(0, 1, 20); k = min(len(x), int(0.02 * SR)); x[-k:] *= np.linspace(1, 0, k); x = band(np.concatenate([x, np.zeros(SR // 4)]), 40, 9500)[:len(x)]; x[-k:] *= np.linspace(1, 0, k); x = x[::2]; write(OUT / f'{name}.wav', x / np.abs(x).max() * peak, SR // 2)
def N(m): return 440 * 2 ** ((m - 69) / 12)
def put(x, at, y): k = int(at * SR); n = min(len(y), len(x) - k); x[k:k + n] += y[:n]
def seq(sec, *notes): x = np.zeros(int(sec * SR)); [put(x, a, y) for a, y in notes]; return x
def wood(f, d=0.03, a=1.0, click=0.35): s = t(d * 8); return a * (np.sin(TAU * np.cumsum(f * (1 + 0.12 * np.exp(-s * 80))) / SR) * np.exp(-s / d) + 0.5 * np.sin(TAU * f * 2.63 * s) * np.exp(-s / (d * 0.45)) + click * band(noise(len(s)) * np.exp(-s / 0.004), 900, 7000))
def metal(f, d=0.4, a=1.0): s = t(d * 4); return a * sum(g * np.sin(TAU * f * r * s + i) * np.exp(-s / (d / (1 + i * 0.4))) for i, (r, g) in enumerate(((1, 1), (1.51, .6), (2.32, .5), (3.17, .35), (4.4, .25))))
def glass(f, d=0.12, a=1.0): s = t(d * 5); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.5 * np.sin(TAU * f * 2.41 * s) * np.exp(-s / (d * 0.6)) + 0.3 * np.sin(TAU * f * 3.9 * s) * np.exp(-s / (d * 0.3)))
def puff(lo, hi, d, a=1.0): s = t(d * 5); return a * band(noise(len(s)) * np.exp(-s / d), lo, hi)
def thud(f=90, d=0.08, a=1.0): s = t(d * 6); return a * np.sin(TAU * np.cumsum(f + f * 0.8 * np.exp(-s * 35)) / SR) * np.exp(-s / d)
def sweep(sec, f0, f1, a=1.0): s = t(sec); f = f0 * (f1 / f0) ** (s / sec); return a * np.sin(TAU * np.cumsum(f) / SR) * np.sin(np.pi * s / sec) ** 0.6
def voice(sec, f0, f1, fm, a=1.0):
    s = t(sec); p = np.cumsum(np.interp(s / sec, [0, 0.4, 1], [f0, f0 * 0.98, f1])) / SR; x = sum(np.sin(TAU * k * p) / k for k in range(1, 22)); return a * sum(g * band(x, c - w, c + w) for c, w, g in fm) * np.clip(s / 0.03, 0, 1) * np.clip((sec - s) / 0.08, 0, 1)
def pluck(m, sec=0.7, a=1.0, bright=0.3):
    f = N(m); p = int(SR / f); n = int(sec * SR); r = band(noise(p * 4), 40, 1500 + 6000 * bright)[:p]; res = []
    for _ in range(n // p + 1): res.append(r.copy()); r = 0.994 * (0.5 * r + 0.5 * np.roll(r, 1))
    o = np.concatenate(res)[:n]; return a * o / np.abs(o).max() * np.exp(-np.arange(n) / SR * 3.2)
def brass(m, sec, a=1.0, mute=1.0): s = t(sec + 0.06); f = N(m) * (1 - 0.02 * np.exp(-s * 40)) * (1 + 0.004 * np.sin(TAU * 5 * s) * np.clip(s * 4 - 0.8, 0, 1)); e = np.clip(s / 0.025, 0, 1) * np.where(s < sec, 0.75 + 0.25 * np.exp(-s * 10), 0.75 * np.exp(-(s - sec) * 50)); p = TAU * np.cumsum(f) / SR; return a * e * sum(np.sin(k * p) / k ** (0.9 + mute * 0.5) * (1 - np.exp(-s * 60 / k)) for k in range(1, 12))

save('tap', wood(720, 0.012), 0.42); save('move', puff(1500, 6000, 0.012), 0.3); save('no', seq(0.3, (0, wood(200, 0.03)), (0.12, wood(160, 0.04))), 0.42); save('grab', seq(0.22, (0, puff(500, 3000, 0.025)), (0.05, wood(420, 0.015, 0.5))), 0.45); save('heave', seq(0.5, (0, voice(0.3, 150, 190, [(420, 110, 1), (1100, 160, 0.4)])), (0.18, puff(200, 1200, 0.05, 0.5))), 0.45); s = t(0.26); save('whoosh', band(noise(len(s)), 300, 2600) * np.sin(np.pi * s / 0.26) ** 2, 0.4); save('put', seq(0.3, (0, thud(110, 0.04)), (0, wood(260, 0.02, 0.5))), 0.5)
save('hit-cushion', seq(0.4, (0, puff(120, 900, 0.05)), (0, thud(85, 0.05, 0.8)), (0.05, puff(1500, 5000, 0.05, 0.15))), 0.6); save('hit-books', seq(0.35, (0, puff(700, 6000, 0.012, 1.4)), (0, wood(240, 0.025)), (0.045, puff(1200, 6000, 0.03, 0.4))), 0.62); save('hit-pot', seq(1.0, (0, metal(520, 0.22)), (0, wood(300, 0.02, 0.5))), 0.55); save('hit-board', seq(0.4, (0, wood(380, 0.02)), *[(0.012 * i, wood(900 + 40 * i, 0.006, 0.6)) for i in range(1, 7)], (0, metal(1400, 0.05, 0.3))), 0.58); save('hit-chair', seq(0.4, (0, wood(330, 0.04)), (0.03, wood(470, 0.02, 0.6)), (0, thud(120, 0.04, 0.7))), 0.62); save('hit-rug', seq(0.5, (0, thud(70, 0.09, 1.2)), (0, puff(150, 1100, 0.07, 0.9))), 0.65); save('hit-lamp', seq(0.6, (0, metal(900, 0.1, 0.8)), (0.02, puff(1500, 7000, 0.02, 0.6)), (0.09, metal(1250, 0.08, 0.4))), 0.55); save('hit-tank', seq(0.8, (0, glass(900, 0.09)), (0, thud(140, 0.06)), (0.05, puff(500, 3500, 0.1, 0.6))), 0.6); save('hit-chest', seq(1.1, (0, thud(60, 0.13, 1.4)), (0, wood(180, 0.06)), (0.07, wood(260, 0.03, 0.6)), (0.13, wood(300, 0.02, 0.4))), 0.7); save('hit-vase', glass(1500, 0.05), 0.35)
save('break-wood', seq(0.9, *[(a, wood(f, 0.025, g)) for a, f, g in ((0, 280, 1), (0.05, 520, .8), (0.13, 410, .7), (0.22, 640, .5), (0.36, 560, .4), (0.5, 700, .25))], (0, puff(600, 5000, 0.03))), 0.6); save('break-glass', seq(1.0, (0, puff(1500, 8000, 0.03)), *[(0.02 + i * 0.055 + rng.uniform(0, 0.02), glass(rng.uniform(1700, 4200), 0.06, 0.9 - i * 0.07)) for i in range(10)]), 0.5); save('break-soft', seq(0.6, (0, puff(700, 5000, 0.06)), (0.08, puff(900, 4000, 0.05, 0.6)), (0.2, puff(1200, 5000, 0.04, 0.4))), 0.5)
save('break-vase', seq(1.8, (0, thud(150, 0.05, 0.7)), (0, puff(900, 6000, 0.035, 1.2)), *[(0.01 + (i ** 1.35) * 0.028, glass([1318, 1661, 1976, 2489, 2093, 1568, 2637, 1760, 1397, 2217, 1244, 1865, 1109, 1480][i], 0.13, 1.0 - i * 0.055)) for i in range(14)]), 0.62)
save('red', seq(0.3, (0, wood(980, 0.01)), (0.06, wood(1240, 0.012))), 0.4); save('come', seq(0.35, (0, wood(210, 0.02, 0.7, 0.2)), (0.11, wood(180, 0.02, 0.6, 0.2)), (0.22, wood(210, 0.02, 0.5, 0.2))), 0.4); save('steal', seq(0.5, (0, sweep(0.16, 330, 520)), (0.17, sweep(0.2, 400, 700))), 0.42); save('lost', seq(0.9, (0, sweep(0.25, 520, 330)), (0.24, sweep(0.4, 390, 200)), (0.55, wood(170, 0.05, 0.8))), 0.5); save('run', seq(0.7, *[(i * 0.07, wood(260 + (i % 2) * 60, 0.012, 1 - i * 0.09)) for i in range(9)], (0, voice(0.3, 330, 480, [(500, 140, 1), (1500, 200, 0.5)], 0.7))), 0.45); save('hmm', voice(0.55, 170, 235, [(300, 90, 1), (900, 120, 0.25)]), 0.5); save('card', seq(0.25, (0, puff(1800, 7000, 0.02)), (0.05, wood(600, 0.01, 0.4))), 0.45)
save('coins', seq(0.9, *[(a, glass(f, 0.07, 1)) for a, f in ((0, 2093), (0.07, 2637), (0.15, 2349), (0.26, 3136), (0.33, 2794))]), 0.4); save('stamp', seq(0.35, (0, thud(120, 0.05)), (0, wood(300, 0.02)), (0.09, glass(2093, 0.12, 0.5))), 0.6)
save('clear', seq(1.2, *[(a, brass(m, d, 0.7)) for a, m, d in ((0, 67, .1), (.13, 67, .1), (.26, 72, .4))], (.26, thud(90, .1))), 0.5); save('done', seq(2.2, *[(a, brass(m, d, 0.6)) for a, m, d in ((0, 60, .12), (.16, 64, .12), (.32, 67, .12), (.48, 72, .3), (.82, 71, .12), (.98, 72, .7))], *[(.98, brass(m, .7, .3)) for m in (64, 67)], (.98, metal(700, .5, .3)), (.98, thud(80, .12))), 0.52); save('fail', seq(1.8, *[(a, brass(m, d, 0.7, 1.4)) for a, m, d in ((0, 64, .28), (.34, 63, .28), (.68, 62, .28), (1.02, 57, .6))]), 0.45)
save('end', seq(4.6, *[(a, brass(m, d, 0.55)) for a, m, d in ((0, 67, .3), (.4, 72, .5), (1.0, 71, .2), (1.3, 74, .5), (1.9, 72, .2), (2.2, 76, .5), (2.8, 79, 1.3))], *[(a, brass(m, .4, .4)) for a, m in ((.4, 48), (1.3, 43), (2.2, 45), (2.8, 48))], *[(2.8, brass(m, 1.3, .25)) for m in (64, 67, 72)], (2.8, metal(800, .7, .25))), 0.5)

def finish(name, x, n, rate='72k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = band(x[:n], 40, 9000); tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)
def hat(a=1.0, d=0.02): return puff(5000, 9000, d, a)
def song(bpm, bars, chords, tune, lead, name, swing=0.62, busy=True):
    B = 60 / bpm; n = int(bars * 4 * B * SR); x = np.zeros(n + 2 * SR)
    def at(b, k, y): h = int(k); f = k - h; put(x, (b * 4 + h + (swing if abs(f - 0.5) < 0.01 else f)) * B, y)
    for b in range(bars):
        r, *tri = chords[b % len(chords)]
        for k, m in ((0, r), (1, r + 7 - (12 if r > 45 else 0)), (2, r), (3, r + 4 if tri[1] - tri[0] == 3 else r + 3)): at(b, k, pluck(m, 0.55, 0.75))
        for k in (1, 3): at(b, k, puff(1200, 6000, 0.05, 0.16)); [at(b, k, pluck(m + 12, 0.18, 0.13, 0.8)) for m in tri]
        at(b, 0, thud(70, 0.08, 0.5)); at(b, 2, thud(70, 0.08, 0.35))
        for k in (0, 1, 1.5, 2, 3, 3.5): at(b, k, hat(0.07 if k % 1 else 0.11))
        if busy and b % 4 == 3: [at(b, 2 + i * 0.5, wood(500 + i * 130, 0.015, 0.2)) for i in range(4)]
        for k, m, l in tune[b % len(tune)]: at(b, k, lead(m, l * B * 0.8))
    finish(name, x, n)
C, A, D, G, F, E = (48, 52, 55, 58), (45, 49, 52, 55), (50, 54, 57, 60), (43, 47, 50, 53), (41, 45, 48, 52), (40, 44, 47, 50)
song(132, 16, [C, A, D, G, C, A, D, G, F, F, C, A, D, G, C, G], [[(0, 67, .5), (.5, 69, .5), (1, 70, 1), (2.5, 67, .5), (3, 64, 1)], [(0, 61, 1), (1.5, 64, .5), (2, 67, 1.5)], [(0, 66, .5), (.5, 67, .5), (1, 69, 1), (2.5, 66, .5), (3, 62, 1)], [(0, 65, .8), (1, 62, .8), (2, 59, 1.6)], [(0, 67, .5), (.5, 69, .5), (1, 70, 1), (2.5, 72, .5), (3, 70, 1)], [(0, 69, 1), (1.5, 67, .5), (2, 64, 1.5)], [(0, 62, .5), (.5, 66, .5), (1, 69, .5), (1.5, 72, 1.5)], [(0, 71, .8), (1, 67, .8), (2, 65, .8), (3, 62, .8)], [(0, 69, 1), (1, 72, 1), (2.5, 69, .5), (3, 65, 1)], [(.5, 65, .5), (1, 67, .5), (1.5, 68, .5), (2, 69, 1.6)], [(0, 67, 1), (1, 64, 1), (2.5, 60, .5), (3, 64, 1)], [(.5, 64, .5), (1, 67, .5), (1.5, 70, .5), (2, 69, 1.6)], [(0, 66, .5), (.5, 69, .5), (1, 72, 1), (2.5, 69, .5), (3, 66, 1)], [(0, 65, 1), (1.5, 62, .5), (2, 59, 1.5)], [(0, 60, 1), (1.5, 64, .5), (2, 67, .5), (2.5, 70, .5), (3, 72, .9)], [(0, 71, .4), (1, 67, .4), (2, 62, .4)]], lambda m, l: brass(m - 0, l, 0.2, 1.5), 'work')
song(96, 8, [C, F, C, G, F, C, D, G], [[(0, 72, 1.5), (1.5, 70, .5), (2, 67, 1.6)], [(0, 69, 1), (1.5, 65, .5), (2, 69, 1.6)], [(0, 67, 1.5), (1.5, 64, .5), (2, 60, 1.6)], [(0, 62, 1), (1.5, 65, .5), (2, 67, 1.6)], [(0, 69, 1.5), (1.5, 72, .5), (2, 69, 1.6)], [(0, 67, 1), (1.5, 64, .5), (2, 67, 1.6)], [(0, 66, 1), (1, 69, 1), (2, 72, 1.6)], [(0, 71, 1), (1, 67, 1), (2, 65, 1.4)]], lambda m, l: pluck(m + 12, l + 0.4, 0.4, 0.5) + 0, 'street', busy=False)
