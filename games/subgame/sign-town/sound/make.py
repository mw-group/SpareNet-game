"""Makes every sound of A Town That Reads Signs from oscillators and noise: python3 sound/make.py
A very serious little town band: soft square whistles, a round bass horn, wood blocks and a brushed drum. Two steps fit on one beat."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1010); TAU = 2 * np.pi
def t(sec): return np.arange(int(sec * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def noise(n): return rng.standard_normal(n)
def write(path, x, rate=SR):
    with wave.open(str(path), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype('<i2').tobytes())
def save(name, x, peak=0.6):
    x = x.copy(); x[:40] *= np.linspace(0, 1, 40); k = min(len(x), int(0.02 * SR)); x[-k:] *= np.linspace(1, 0, k); x = band(x, 40, 8000)[::2]; write(OUT / f'{name}.wav', x / np.abs(x).max() * peak, SR // 2)
def N(m): return 440 * 2 ** ((m - 69) / 12)
def put(x, at, y): k = int(at * SR); n = min(len(y), len(x) - k); x[k:k + n] += y[:n]
def seq(sec, *notes): x = np.zeros(int(sec * SR)); [put(x, a, y) for a, y in notes]; return x
def square(ph, duty=0.5, n=9): return sum(np.sin(TAU * k * ph) * 2 / (np.pi * k) * np.sin(np.pi * k * duty) * np.exp(-k * 0.09) for k in range(1, n + 1))
def pipe(m, sec, a=1.0, duty=0.25, att=0.012, vib=0.004):
    s = t(sec + 0.06); f = N(m) * (1 + vib * np.sin(TAU * 5.5 * s) * np.clip((s - 0.15) * 5, 0, 1)); e = np.clip(s / att, 0, 1) * np.where(s < sec, 0.75 + 0.25 * np.exp(-s * 9), 0.75 * np.exp(-(s - sec) * 60)); return a * e * square(np.cumsum(f) / SR, duty)
def horn(m, sec, a=1.0): s = t(sec + 0.08); e = np.clip(s / 0.02, 0, 1) * np.where(s < sec, 0.7 + 0.3 * np.exp(-s * 12), 0.7 * np.exp(-(s - sec) * 40)); p = np.cumsum(np.full(len(s), N(m))) / SR; return a * e * (np.sin(TAU * p) + 0.45 * np.sin(TAU * 2 * p) + 0.2 * np.sin(TAU * 3 * p))
def wood(f, d=0.02, a=1.0): s = t(d * 8); return a * (np.sin(TAU * np.cumsum(f * (1 + 0.15 * np.exp(-s * 90))) / SR) * np.exp(-s / d) + 0.4 * np.sin(TAU * f * 2.7 * s) * np.exp(-s / (d * 0.4)) + 0.15 * band(noise(len(s)) * np.exp(-s / 0.004), 700, 5000))
def drum(a=1.0, d=0.05): s = t(0.2); return a * (band(noise(len(s)), 1200, 6500) * np.exp(-s / d) * 1.3 + 0.7 * np.sin(TAU * 190 * s) * np.exp(-s / 0.03))
def boom(a=1.0): s = t(0.4); return a * np.sin(TAU * np.cumsum(62 + 60 * np.exp(-s * 30)) / SR) * np.exp(-s / 0.1)
def bell(m, a=1.0, d=0.5): s = t(d * 4); f = N(m); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.4 * np.sin(TAU * f * 2.76 * s) * np.exp(-s / (d * 0.4)) + 0.2 * np.sin(TAU * f * 5.4 * s) * np.exp(-s / (d * 0.15)))
def sweep(sec, f0, f1, a=1.0, duty=0.5): s = t(sec); f = f0 * (f1 / f0) ** (s / sec); return a * square(np.cumsum(f) / SR, duty) * np.sin(np.pi * np.clip(s / sec, 0, 1)) ** 0.5

save('tap', wood(900, 0.012), 0.45); save('move', wood(1300, 0.007), 0.3); save('no', seq(0.34, (0, pipe(50, 0.09, 1, 0.5)), (0.13, pipe(47, 0.13, 1, 0.5))), 0.4)
save('pick', seq(0.2, (0, wood(620, 0.015)), (0.05, wood(930, 0.012, 0.8))), 0.45); save('plant', seq(0.4, (0, wood(230, 0.045, 1.3)), (0.005, boom(0.7)), (0.09, wood(410, 0.015, 0.4))), 0.65); save('pull', seq(0.3, (0, wood(330, 0.02)), (0.07, wood(520, 0.016)), (0.13, wood(780, 0.012, 0.7))), 0.45); save('turnsign', seq(0.26, (0, wood(480, 0.014)), (0.06, wood(560, 0.014)), (0.12, wood(700, 0.018))), 0.45)
save('nod', seq(0.24, (0, wood(540, 0.024)), (0.085, wood(430, 0.028, 0.8))), 0.5)
for i, f in enumerate((300, 340, 270)): save(f'step{i + 1}', seq(0.16, (0, wood(f, 0.014)), (0.012, drum(0.12, 0.012))), 0.4)
save('take', seq(0.22, (0, pipe(76, 0.05, 1, 0.5)), (0.06, pipe(81, 0.07, 1, 0.5))), 0.35); save('give', seq(0.34, (0, wood(250, 0.03)), (0.05, pipe(72, 0.06, 0.8, 0.5)), (0.12, pipe(79, 0.09, 0.8, 0.5))), 0.42)
save('lamp', seq(2.2, *[(i * 0.09, bell(m, 0.7, 0.42)) for i, m in enumerate((72, 76, 79, 84))]), 0.55)
save('morning', seq(1.5, *[(a, pipe(m, d, 0.8, 0.25)) for a, m, d in ((0, 67, 0.12), (0.16, 72, 0.12), (0.32, 76, 0.12), (0.48, 79, 0.42))], (0.48, horn(48, 0.42, 0.6)), (0.48, drum(0.5))), 0.5)
save('evening', seq(2.0, *[(a, pipe(m, d, 0.7, 0.5)) for a, m, d in ((0, 72, 0.26), (0.32, 69, 0.26), (0.64, 65, 0.7))], (0.64, horn(41, 0.7, 0.6))), 0.4)
save('good', seq(2.4, *[(a, pipe(m, d, 0.6, 0.25)) for a, m, d in ((0, 72, 0.1), (0.14, 72, 0.1), (0.28, 76, 0.1), (0.42, 79, 0.24), (0.7, 76, 0.1), (0.84, 84, 0.7))], *[(0.84 + i * 0.05, bell(m, 0.4, 0.4)) for i, m in enumerate((84, 88, 91))], (0, horn(48, 0.2, 0.5)), (0.42, horn(43, 0.2, 0.5)), (0.84, horn(48, 0.6, 0.6)), (0.84, boom(0.8)), (0.84, drum(0.5))), 0.55)
save('coins', seq(0.8, *[(a, bell(m, 1, 0.09)) for a, m in ((0, 90), (0.08, 93), (0.17, 91), (0.3, 97))]), 0.42)
save('shrug', seq(0.7, (0, sweep(0.22, 420, 620, 1, 0.5)), (0.26, sweep(0.32, 620, 300, 1, 0.5))), 0.36); save('honk', seq(0.5, (0, sweep(0.13, 330, 290, 1, 0.12)), (0.18, sweep(0.22, 350, 260, 1, 0.12))), 0.5)
save('excuse', seq(0.24, (0, pipe(69, 0.05, 0.8, 0.5)), (0.08, pipe(67, 0.08, 0.8, 0.5))), 0.32); save('bell', seq(1.4, (0, bell(88, 1, 0.3)), (0.22, bell(84, 1, 0.4))), 0.5); save('halt', seq(0.4, (0, drum(1)), (0.05, wood(200, 0.04)), (0.14, wood(170, 0.04))), 0.5)
save('end', seq(5.2, *[(a, pipe(m, d, 0.5, 0.25)) for a, m, d in ((0, 67, 0.3), (0.4, 72, 0.6), (1.1, 71, 0.2), (1.4, 72, 0.2), (1.7, 74, 0.6), (2.4, 76, 0.3), (2.8, 74, 0.3), (3.2, 72, 1.3))], *[(a, horn(m, 0.5, 0.5)) for a, m in ((0.4, 48), (1.7, 43), (2.4, 41), (3.2, 48))], *[(3.2 + i * 0.12, bell(m, 0.35, 0.7)) for i, m in enumerate((72, 76, 79, 84, 88))]), 0.5)

def finish(name, x, n, rate='80k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = x[:n]; x = band(x, 40, 9000); tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * peak)
    subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)
# The march: 120 to the minute, sixteen bars of four, a middle part where the whistle tries to be dignified.
B = 0.5; C, F, G, a, d, G7 = (48, 64, 67, 72), (41, 65, 69, 72), (43, 62, 67, 71), (45, 64, 69, 72), (38, 62, 65, 69), (43, 65, 67, 71)
CH = [C, C, F, C, d, G7, C, G7, F, F, C, a, d, G7, C, C]
TU = [[(0, 79, 1), (1, 76, .5), (1.5, 77, .5), (2, 79, 1), (3, 72, .9)], [(0, 76, 1), (1, 76, .5), (1.5, 74, .5), (2, 72, 1.8)], [(0, 81, 1), (1, 77, .5), (1.5, 79, .5), (2, 81, 1), (3, 77, .9)], [(0, 79, 2.6)], [(0, 77, .5), (.5, 77, .5), (1, 77, .5), (1.5, 76, .5), (2, 74, 1), (3, 77, .9)], [(0, 76, .5), (.5, 74, .5), (1, 71, 1), (2, 67, 1.8)], [(0, 72, .7), (1, 76, .7), (2, 79, 1), (3, 76, .9)], [(0, 74, 1.8), (3, 67, .5), (3.5, 71, .4)],
      [(0, 72, 1.8), (2, 77, 1.8)], [(0, 81, 1.4), (1.5, 79, .5), (2, 77, 1.8)], [(0, 76, 1.8), (2, 79, 1.8)], [(0, 84, 2.6), (3, 83, .8)], [(0, 81, .5), (.5, 81, .5), (1, 77, .9), (2, 74, .5), (2.5, 74, .5), (3, 77, .9)], [(0, 79, .5), (.5, 77, .5), (1, 74, .9), (2, 71, 1.7)], [(0, 72, .5), (1, 76, .5), (2, 79, .5), (3, 76, .5)], [(0, 72, 1.4), (2, 67, .5), (2.5, 69, .5), (3, 71, .8)]]
n = int(16 * 4 * B * SR); x = np.zeros(n + 2 * SR)
for b in range(16):
    r, p, q, u = CH[b]; at = lambda k, y: put(x, (b * 4 + k) * B, y)
    at(0, horn(r, 0.3, 0.5)); at(2, horn(r - 5 if r > 43 else r + 7, 0.3, 0.45))
    for k in (1, 3): [at(k, pipe(m, 0.09, 0.09, 0.5)) for m in (p, q, u)]; at(k, drum(0.14))
    at(0, boom(0.45)); at(2, boom(0.3))
    for k in np.arange(0, 4, 0.5): at(k, wood(760 if k % 1 == 0 else 980, 0.01, 0.07))
    if b % 8 == 7: [at(3 + i / 4, drum(0.08 + 0.03 * i, 0.03)) for i in range(4)]
    for k, m, l in TU[b]: at(k, pipe(m if b < 8 else m - 12 + 12, l * B * 0.86, 0.26 if b < 8 else 0.2, 0.25 if b < 8 else 0.5)); 
    if b >= 8: [at(k + 0.02, pipe(m - 12, l * B * 0.8, 0.1, 0.25)) for k, m, l in TU[b]]
finish('parade', x, n)
# Night: crickets and a far bell, for evenings without lamps as well as with them.
n = 16 * SR; x = np.zeros(n + 2 * SR)
for k in range(38):
    at = rng.random() * 15.4; f = rng.choice([4100, 4350, 3900]); s = t(0.36); put(x, at, 0.12 * (0.4 + rng.random()) * np.sin(TAU * f * s) * (np.sin(TAU * 26 * s) > 0) * np.sin(np.pi * s / 0.36))
x[:n + 2 * SR] += 0.05 * band(noise(n + 2 * SR), 200, 900)
for at, m in ((2, 64), (6, 60), (10, 67), (13, 60)): put(x, at, bell(m, 0.12, 0.8))
finish('crickets', x, n, '64k', 0.4)
