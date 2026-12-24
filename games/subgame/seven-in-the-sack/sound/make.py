"""Makes every sound of Seven in the Sack from oscillators, plucked strings and noise: python3 sound/make.py
With closed eyes one hears whether the blow went through, was stopped, or met somebody asleep: crisp, dull, a small snore."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1018); TAU = 2 * np.pi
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

def chip(m, sec, a=1.0, duty=0.25): s = t(sec + 0.03); f = N(m); p = (np.cumsum(np.full(len(s), f)) / SR) % 1; return a * band((np.where(p < duty, 1.0, -1.0) * 0.5), 60, 5200) * np.clip(s / 0.004, 0, 1) * np.where(s < sec, 0.55 + 0.45 * np.exp(-s * 14), 0.55 * np.exp(-(s - sec) * 120))
def tri(m, sec, a=1.0): s = t(sec + 0.03); p = (N(m) * s) % 1; return a * (4 * np.abs(p - 0.5) - 1) * np.clip(s / 0.004, 0, 1) * np.where(s < sec, 1, np.exp(-(s - sec) * 120))
def cloth(d, a=1.0): s = t(d); return a * band(noise(len(s)), 900, 5200) * np.sin(np.pi * s / d) ** 2

save('tap', chip(79, 0.03), 0.3); save('move', chip(84, 0.015), 0.2); save('no', seq(0.3, (0, chip(50, 0.07)), (0.11, chip(46, 0.1))), 0.3); save('lift', seq(0.22, (0, cloth(0.12)), (0.05, chip(72, 0.03, 0.4))), 0.35); save('flip', seq(0.22, (0, cloth(0.07)), (0.06, wood(700, 0.012))), 0.42)
save('hit', seq(0.4, (0, puff(1800, 9000, 0.02)), (0, sweep(0.12, 900, 260, 0.9)), (0.01, chip(60, 0.05, 0.6))), 0.5); save('heavy', seq(0.7, (0, puff(400, 8000, 0.05)), (0, thud(95, 0.11, 1.2)), (0, sweep(0.22, 700, 120, 0.9)), (0.02, chip(48, 0.1, 0.6))), 0.58); save('block', seq(0.4, (0, thud(170, 0.05)), (0, wood(240, 0.04)), (0, puff(200, 1100, 0.03))), 0.5)
save('snore', seq(1.0, (0, voice(0.42, 95, 80, [(300, 120, 1), (700, 140, 0.4)])), (0.5, sweep(0.36, 420, 900, 0.35))), 0.36); save('ouch', seq(0.45, (0, sweep(0.16, 640, 300)), (0.02, thud(150, 0.05, 0.7)), (0, puff(700, 4000, 0.02, 0.6))), 0.48); save('big', seq(0.9, (0, thud(70, 0.15, 1.3)), (0, puff(200, 5000, 0.09)), (0.03, sweep(0.35, 500, 110, 0.8)), (0.12, chip(43, 0.16, 0.5))), 0.6)
save('heal', seq(0.6, *[(i * 0.07, chip(m, 0.07, 0.6, 0.5)) for i, m in enumerate((72, 76, 79, 84))]), 0.32); save('sting', seq(0.35, *[(i * 0.05, chip(m, 0.03, 0.7, 0.12)) for i, m in enumerate((88, 85, 88))]), 0.34); save('miss', seq(0.4, (0, sweep(0.28, 500, 1100, 0.4)), (0, cloth(0.25, 0.8))), 0.36); save('shuffle', seq(0.9, *[(i * 0.1, cloth(0.13, 0.6 + 0.4 * (i % 2))) for i in range(7)], *[(0.05 + i * 0.1, wood(520 + 60 * (i % 3), 0.01, 0.5)) for i in range(7)]), 0.42)
save('swap', seq(0.6, (0, cloth(0.18)), (0.16, chip(67, 0.06)), (0.24, chip(74, 0.09))), 0.38); save('sit', seq(0.8, (0, sweep(0.2, 420, 180, 0.8)), (0.2, thud(80, 0.09)), (0.28, cloth(0.2, 0.7)), (0.5, chip(60, 0.06, 0.5))), 0.48); save('coins', seq(0.7, *[(i * 0.07, chip(m, 0.05, 0.7, 0.12)) for i, m in enumerate((88, 93, 91, 96))]), 0.32); save('buy', seq(0.7, (0, wood(420, 0.03)), (0.1, chip(76, 0.07)), (0.2, chip(81, 0.07)), (0.3, chip(88, 0.16))), 0.38); save('stamp', seq(0.5, (0, thud(110, 0.06, 1.2)), (0, wood(300, 0.02)), (0.12, chip(84, 0.08, 0.5)), (0.2, chip(91, 0.12, 0.5))), 0.55)
save('win', seq(1.9, *[(a, chip(m, d, 0.5)) for a, m, d in ((0, 67, .1), (.13, 72, .1), (.26, 74, .1), (.39, 79, .3), (.75, 76, .1), (.88, 79, .1), (1.01, 84, .6))], *[(a, tri(m, d, 0.7)) for a, m, d in ((0, 48, .3), (.39, 43, .3), (.75, 45, .2), (1.01, 48, .6))]), 0.45); save('lose', seq(1.6, *[(a, chip(m, d, 0.5, 0.5)) for a, m, d in ((0, 69, .2), (.26, 67, .2), (.52, 64, .2), (.78, 60, .5))], (0.78, tri(41, 0.5, 0.7))), 0.38)
save('end', seq(5.2, *[(a, chip(m, d, 0.45, 0.5)) for a, m, d in ((0, 72, .3), (.4, 74, .3), (.8, 79, .6), (1.6, 76, .3), (2, 74, .3), (2.4, 72, .6), (3.2, 69, .3), (3.6, 74, .3), (4, 72, .9))], *[(a, tri(m, d, 0.7)) for a, m, d in ((0, 48, .7), (.8, 43, .7), (1.6, 45, .7), (2.4, 40, .7), (3.2, 41, .7), (4, 48, .9))], *[(a, pluck(m, 1.2, 0.4)) for a, m in ((0, 64), (.8, 67), (1.6, 64), (2.4, 60), (3.2, 65), (4, 64), (4.05, 67))]), 0.45)

def finish(name, x, n, rate='72k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)
def road():
    # A walking song in the scale of the mountains (no fourth, no seventh): a pulse lead, a triangle for the feet, a plucked string.
    B = 60 / 112; bars = 16; n = int(bars * 4 * B * SR); x = np.zeros(n + 2 * SR); root = [48, 48, 45, 45, 41, 41, 43, 43, 48, 48, 45, 45, 41, 43, 48, 48]
    A = [[(72, 0, .5), (74, .5, .5), (76, 1, 1), (79, 2, 1), (76, 3, .5), (74, 3.5, .5)], [(72, 0, 1), (69, 1, .5), (72, 1.5, 1.5)], [(69, 0, .5), (72, .5, .5), (74, 1, 1), (76, 2, 1), (74, 3, .5), (72, 3.5, .5)], [(69, 0, 2), (67, 2, 1)], [(65, 0, .5), (69, .5, .5), (72, 1, 1), (74, 2, .5), (72, 2.5, .5), (69, 3, 1)], [(72, 0, 1.5), (69, 1.5, .5), (67, 2, 1.5)], [(67, 0, .5), (69, .5, .5), (72, 1, .5), (74, 1.5, .5), (76, 2, 1), (74, 3, 1)], [(74, 0, 2.5)]]
    E = [[(84, 0, .5), (81, .5, .5), (79, 1, 1), (76, 2, 1.5)], [(79, 0, .5), (76, .5, .5), (74, 1, 1), (72, 2, 1.5)], [(81, 0, .5), (79, .5, .5), (76, 1, 1), (74, 2, 1.5)], [(76, 0, .5), (74, .5, .5), (72, 1, 1), (69, 2, 1.5)], [(72, 0, 1), (69, 1, 1), (72, 2, .5), (74, 2.5, .5), (76, 3, 1)], [(74, 0, 1), (67, 1, 1), (74, 2, .5), (76, 2.5, .5), (79, 3, 1)], [(76, 0, 1), (74, 1, .5), (72, 1.5, 2)], [(72, 0, .5), (67, 1, .5), (72, 2, 1)]]
    for b in range(bars):
        at = lambda k: (b * 4 + k) * B; r = root[b]
        for m, k, l in (A[b] if b < 8 else E[b - 8]): put(x, at(k), chip(m, l * B * 0.8, 0.16, 0.25 if b < 8 else 0.5)); put(x, at(k) + B * 0.5, chip(m, l * B * 0.5, 0.035, 0.5))
        for k, d in ((0, 0), (1.5, 0), (2, 7), (3, 0)): put(x, at(k), tri(r + d - 12 + (12 if r < 43 else 0), B * 0.4, 0.3))
        for k in (0.5, 1, 2.5, 3.5): put(x, at(k), pluck(r + (12, 16, 19, 24)[int(k) % 4] + (0 if r != 45 or int(k) % 4 != 1 else -1), 0.5, 0.2, 0.4))
        for k in range(8): put(x, at(k / 2), puff(4000, 9000, 0.008 if k % 2 else 0.014, 0.05))
        put(x, at(1), wood(620, 0.02, 0.14)); put(x, at(3), wood(520, 0.02, 0.14)); put(x, at(0), thud(70, 0.06, 0.3)); put(x, at(2.5), thud(70, 0.05, 0.2))
    finish('road', x, n, '64k')
def camp():
    n = 26 * SR; x = np.zeros(n + 2 * SR); w = band(noise(len(x)), 120, 700); s = np.arange(len(x)) / SR; x += w * (0.06 + 0.04 * np.sin(TAU * s / 13)); B = 26 / 40
    for _ in range(150): put(x, float(rng.random() * 27), sweep(0.05, rng.uniform(300, 600), rng.uniform(700, 1100), rng.uniform(0.02, 0.06)))
    for i, (m, l) in enumerate([(72, 2), (69, 2), (67, 4), (64, 2), (67, 2), (69, 4), (72, 2), (74, 2), (76, 4), (74, 2), (69, 2), (72, 4), (67, 2), (64, 2), (60, 4)]):
        at = sum(q for _, q in [(72, 2), (69, 2), (67, 4), (64, 2), (67, 2), (69, 4), (72, 2), (74, 2), (76, 4), (74, 2), (69, 2), (72, 4), (67, 2), (64, 2), (60, 4)][:i]) * B; put(x, at, pluck(m, 1.8, 0.4, 0.2)); put(x, at, tri(m - 24, 0.5, 0.05))
    finish('camp', x, n, '56k')
road(); camp()
