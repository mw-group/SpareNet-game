"""Sounds and music of "The Hill Rolls Over", all computed: python3 make.py. Slow breath, a soft music box, wood and wool, and a very large sleeper."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1008); TAU = 2 * np.pi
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

def finish(name, x, n, rate='72k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-rollover-hill-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def box(m, a=1.0, d=0.35): s = t(d * 5); f = N(m); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.35 * np.sin(TAU * f * 3.01 * s) * np.exp(-s / (d * 0.3)) + 0.12 * np.sin(TAU * f * 6.2 * s) * np.exp(-s / (d * 0.1)))
def pad(m, sec, a=1.0): s = t(sec + 0.5); f = N(m); e = np.clip(s / 0.5, 0, 1) * np.where(s < sec, 1, np.clip(1 - (s - sec) / 0.5, 0, 1)); return a * e * (np.sin(TAU * f * s) + 0.4 * np.sin(TAU * f * 1.003 * s) + 0.2 * np.sin(TAU * 2 * f * s))
def sigh(sec, lo, hi, a=1.0): s = t(sec); return a * band(noise(len(s)), lo, hi) * np.sin(np.pi * s / sec) ** 1.6
def big(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(300, 140, 1.0), (700, 200, 0.5), (1100, 260, 0.2)], a)
def knock(f=420, a=1.0, d=0.02): return wood(f, d, a)
save('tap', knock(620), 0.3); save('move', knock(860, 1, 0.012), 0.2); save('no', seq(0.32, (0, box(52, 1, 0.07)), (0.12, box(49, 1, 0.08))), 0.38); save('send', seq(0.3, (0, box(76, 0.8, 0.06)), (0.07, box(79, 0.8, 0.07))), 0.32); save('place', seq(0.4, (0, thud(110, 0.06, 1)), (0.03, knock(300, 0.7))), 0.45)
save('pick', seq(0.3, (0, puff(900, 5000, 0.025)), (0.05, box(84, 0.5, 0.05))), 0.24); save('chop', seq(0.4, (0, knock(260, 1, 0.03)), (0, puff(500, 3500, 0.02, 0.6))), 0.4); save('knock', seq(0.3, (0, knock(900, 0.9, 0.012)), (0.01, puff(1500, 6500, 0.02, 0.5))), 0.32); save('tied', seq(0.4, (0, cloth(0.16)), (0.13, knock(380, 0.8))), 0.36)
save('built', seq(1.0, (0, knock(300, 0.8)), (0.12, knock(360, 0.8)), (0.26, box(72, 0.8, 0.2)), (0.36, box(79, 0.7, 0.24))), 0.44); save('people', seq(1.0, *[(i * 0.1, box(m, 0.7, 0.14)) for i, m in enumerate((72, 76, 79, 84))]), 0.38); save('task', seq(2.0, *[(i * 0.14, box(m, 0.8, 0.3)) for i, m in enumerate((67, 72, 76, 79, 84))], (0.7, pad(60, 0.7, 0.25))), 0.46); save('mark', seq(2.2, (0, box(79, 0.6, 0.5)), (0.3, box(74, 0.6, 0.5)), (0.6, box(81, 0.6, 0.6)), (0, sigh(1.8, 200, 900, 0.3))), 0.4)
save('sneeze', seq(2.0, (0, big(0.35, 120, 210, 0.7)), (0.42, big(0.3, 130, 240, 0.8)), (0.85, band(noise(int(0.8 * SR)), 200, 4200) * np.exp(-t(0.8) * 5)), (0.85, big(0.5, 260, 110, 1.0))), 0.6); save('stone', seq(1.0, (0, thud(62, 0.14, 1)), (0, puff(200, 2500, 0.08, 0.8)), (0.2, knock(320, 0.3)), (0.3, knock(420, 0.2))), 0.56); save('deer', seq(1.6, *[(i * 0.22, box(m, 0.5, 0.4)) for i, m in enumerate((88, 91, 86, 93))]), 0.3)
save('dusk', seq(1.8, (0, box(74, 0.6, 0.4)), (0.4, box(69, 0.6, 0.5)), (0, puff(600, 3000, 0.15, 0.2))), 0.34); save('dawn', seq(1.6, (0, box(72, 0.5, 0.4)), (0.25, box(76, 0.5, 0.5)), (0.6, sweep(0.12, 2300, 3100, 0.12)), (0.8, sweep(0.1, 2700, 2200, 0.1))), 0.34); save('eat', seq(1.0, (0, knock(520, 0.5)), (0.14, knock(560, 0.5)), (0.3, box(72, 0.6, 0.2)), (0.4, box(76, 0.6, 0.25))), 0.36); save('hungry', seq(0.9, (0, big(0.3, 95, 70, 0.7)), (0.36, big(0.35, 85, 60, 0.6))), 0.4)
save('birds', seq(1.8, *[(i * 0.09, sweep(0.07, 2200 + (i * 337) % 900, 3000 + (i * 211) % 700, 0.4)) for i in range(9)], *[(0.7 + i * 0.07, cloth(0.06, 0.6)) for i in range(12)]), 0.34); save('roll', seq(6.4, (0, sigh(1.6, 80, 600, 0.6)), (1.2, 0.9 * band(noise(int(4.4 * SR)), 28, 170) * np.sin(np.pi * t(4.4) / 4.4)), (1.0, big(1.6, 70, 90, 0.5)), (4.6, sigh(1.6, 120, 900, 0.5))), 0.5); save('slide', seq(1.0, (0, sigh(0.7, 200, 2200, 0.7)), *[(0.1 + i * 0.12, knock(300 + (i * 97) % 200, 0.5)) for i in range(5)]), 0.42)
save('coal', seq(1.4, (0, glass(1400, 0.1, 0.4)), (0.08, glass(1800, 0.12, 0.4)), (0.2, box(76, 0.7, 0.3)), (0.32, box(83, 0.7, 0.4))), 0.4); save('breath', seq(6.0, (0, sigh(2.5, 90, 520, 1.0)), (2.7, sigh(3.0, 60, 380, 0.8))), 0.34); save('page', cloth(0.22), 0.28); save('up', seq(1.0, *[(i * 0.09, box(m, 0.8, 0.2)) for i, m in enumerate((67, 74, 79))]), 0.44)
save('hum', seq(4.2, *[(a, big(d, N(m), N(m) * 0.995, 0.6)) for a, m, d in ((0, 57, .8), (.8, 60, .5), (1.3, 62, .9), (2.2, 60, .5), (2.7, 57, 1.2))]), 0.42); save('tickle', seq(0.6, *[(i * 0.07, sweep(0.05, 700 + i * 60, 900 + i * 60, 0.5)) for i in range(5)]), 0.3); save('ear', seq(3.0, (0, sigh(2.6, 100, 800, 0.7)), (0.4, box(60, 0.7, 0.6)), (1.0, box(55, 0.7, 0.8))), 0.42)
save('final', seq(7.4, (0, sigh(3, 80, 500, 0.6)), *[(0.8 + a, box(m, 0.6, 0.6)) for a, m in ((0, 60), (.4, 64), (.8, 67), (1.2, 72), (2.0, 71), (2.4, 67), (3.2, 69), (3.6, 72), (4.4, 76))], (0.8, pad(48, 2.2, 0.35)), (3.4, pad(53, 1.4, 0.35)), (5.0, pad(48, 1.6, 0.35))), 0.46)

# A lullaby in C with room between the notes, over one long breath.
TUNE = [[(64, 0, 1.5), (67, 1.5, .5), (72, 2, 2)], [(71, 0, 1.5), (67, 1.5, .5), (69, 2, 2)], [(65, 0, 1.5), (69, 1.5, .5), (72, 2, 1), (74, 3, 1)], [(67, 0, 3)], [(76, 0, 1.5), (74, 1.5, .5), (72, 2, 2)], [(69, 0, 1), (72, 1, 1), (71, 2, 1), (67, 3, 1)], [(65, 0, 1), (64, 1, 1), (62, 2, 2)], [(60, 0, 3)]]
ROOT = [48, 52, 53, 55, 57, 53, 50, 48]; THIRD = [4, 3, 4, 4, 3, 4, 3, 4]
def tune(name, bpm, rounds, mode):
    B = 60 / bpm; n = int(8 * rounds * 4 * B * SR); x = np.zeros(n + 3 * SR); s = np.arange(len(x)) / SR; x += band(noise(len(x)), 60, 420) * (0.05 + 0.045 * np.sin(TAU * s * 4 / (n / SR)))
    for b in range(8 * rounds):
        at = lambda k: (b * 4 + k) * B; q = b % 8; r = ROOT[q]
        for m, k, l in TUNE[q]: put(x, at(k), box(m + (12 if mode == 'day' and b // 8 % 2 else 0), 0.34, 0.45))
        if mode == 'day':
            for k, m in ((0, 0), (1, 7), (2, 12), (3, 7)): put(x, at(k), pluck(r + m, 0.8, 0.26, 0.1))
            if b % 2: put(x, at(2), knock(330, 0.12))
        elif mode == 'night': put(x, at(0), pad(r, 3.4 * B, 0.12)); put(x, at(0), pad(r + 7, 3.4 * B, 0.06)); put(x, at(2.5), box(r + 24 + THIRD[q], 0.1, 0.6))
        else: put(x, at(0), pad(r, 3.4 * B, 0.1)); [put(x, at(k), pluck(r + 12 + m, 0.9, 0.16, 0.2)) for k, m in ((0, 0), (.5, THIRD[q]), (1, 7), (1.5, 12), (2, 7), (2.5, THIRD[q]), (3, 7))]; put(x, at(0), band(noise(int(3.6 * B * SR)), 300, 2400) * np.sin(np.pi * t(3.6 * B)[:int(3.6 * B * SR)] / (3.6 * B)) ** 2 * 0.12) if b % 2 else None
    finish(name, x, n, '56k')
tune('day', 84, 2, 'day'); tune('night', 60, 1, 'night'); tune('sea', 72, 1, 'sea')
