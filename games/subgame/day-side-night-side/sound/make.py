"""Sounds and music of "Day Side, Night Side", all computed: python3 make.py. By day wood, straw and a plucked string; by night small glass. One tune in two halves: each is whole alone, near the line they sound together."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1009); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-day-side-night-side-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def hum(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(600, 200, 1.0), (1300, 260, 0.45), (2600, 400, 0.14)], a)
def stone(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(320, 120, 1.0), (760, 180, 0.6), (1900, 300, 0.1)], a)
def pad(m, sec, a=1.0): s = t(sec); f = N(m); return a * np.sin(np.pi * np.clip(s / sec, 0, 1)) ** 0.8 * (np.sin(TAU * f * s) + 0.35 * np.sin(TAU * f * 1.003 * s + 1) + 0.18 * np.sin(TAU * f * 2 * s))
def bellx(m, sec, a=1.0): return glass(N(m), sec, a)
save('tap', wood(420, 0.02, 1, 0.2), 0.3); save('move', wood(620, 0.012, 1, 0.15), 0.18); save('no', seq(0.34, (0, wood(210, 0.03)), (0.12, wood(180, 0.03))), 0.3); save('page', cloth(0.26, 0.8), 0.26)
save('take', seq(0.28, (0, cloth(0.12, 0.5)), (0.05, wood(480, 0.03, 0.8)), (0.12, wood(640, 0.025, 0.5))), 0.34); save('put', seq(0.35, (0, wood(300, 0.05, 1)), (0.03, thud(120, 0.04, 0.6))), 0.4); save('drop', seq(0.3, (0, thud(140, 0.04, 0.8)), (0.02, cloth(0.14, 0.4))), 0.34); save('walk', puff(500, 2200, 0.018, 1), 0.16)
save('step', seq(0.8, (0, wood(360, 0.05, 0.8)), (0.05, pluck(69, 0.5, 0.6)), (0.14, pluck(74, 0.6, 0.6))), 0.42); save('part', seq(1.4, *[(i * 0.09, bellx(m, 0.16, 0.6)) for i, m in enumerate((74, 78, 81, 86))], (0, pluck(62, 1.0, 0.6))), 0.44); save('miss', seq(0.4, (0, wood(230, 0.04, 0.8)), (0.08, thud(110, 0.04, 0.5))), 0.32); save('knock', seq(0.22, (0, wood(330, 0.03, 1, 0.6))), 0.4)
save('melt', seq(0.9, *[(i * 0.13, sweep(0.12, 900 - i * 90, 1300 - i * 120, 0.6)) for i in range(5)]), 0.32); save('rot', seq(0.6, (0, cloth(0.3, 0.7)), (0.1, sweep(0.3, 420, 210, 0.5))), 0.32); save('change', seq(0.6, (0, bellx(81, 0.09, 0.5)), (0.09, bellx(86, 0.12, 0.5))), 0.26); save('turn', seq(3.2, (0, bellx(62, 0.6, 1)), (0.7, bellx(69, 0.55, 0.7)), (1.4, pluck(74, 1.4, 0.4))), 0.44)
save('made', seq(4.2, *[(a, pluck(m, 1.3, 0.6)) for a, m in ((0, 50), (.22, 57), (.44, 62), (.66, 66), (1.1, 69), (1.1, 62))], *[(1.5 + i * 0.16, bellx(m, 0.3, 0.4)) for i, m in enumerate((81, 86, 90, 93))]), 0.46); save('nap', seq(1.4, (0, hum(0.6, 210, 150, 0.7)), (0.75, hum(0.5, 190, 140, 0.5))), 0.32); save('carried', seq(1.3, *[(i * 0.14, wood(260 + (i % 2) * 70, 0.03, 0.8)) for i in range(8)]), 0.34)
save('letter', seq(1.6, (0, cloth(0.3, 0.7)), (0.25, bellx(76, 0.4, 0.4)), (0.55, bellx(83, 0.4, 0.35))), 0.36); save('cup', seq(1.0, (0, bellx(88, 0.1, 0.8)), (0.12, bellx(84, 0.1, 0.6)), (0.35, sweep(0.2, 500, 760, 0.5)), (0.55, sweep(0.2, 520, 800, 0.4))), 0.36); save('read', seq(0.5, (0, cloth(0.14, 0.6)), (0.12, bellx(79, 0.12, 0.4))), 0.28); save('chalk', seq(0.5, *[(i * 0.13, band(cloth(0.1, 1), 1500, 5200)) for i in range(3)]), 0.26)
save('buy', seq(0.9, (0, wood(500, 0.03)), (0.1, metal(880, 0.12, 0.5)), (0.2, pluck(74, 0.6, 0.6))), 0.38); save('dusk', seq(3.4, (0, pad(50, 3.2, 0.6)), (0.4, pad(57, 2.8, 0.4)), (1.0, bellx(81, 0.5, 0.2))), 0.36); save('dawn', seq(3.4, (0, pad(57, 3.0, 0.5)), (0.6, pad(62, 2.6, 0.4)), (1.1, pluck(74, 1.3, 0.4)), (1.5, pluck(78, 1.3, 0.35))), 0.38); save('chime', seq(1.4, (0, bellx(86, 0.3, 0.6)), (0.11, bellx(91, 0.26, 0.5)), (0.3, bellx(88, 0.28, 0.4))), 0.3); save('bell', seq(3.0, (0, metal(294, 0.75, 1)), (0, bellx(74, 0.7, 0.4))), 0.46)
save('crab', seq(0.7, (0, hum(0.13, 300, 260)), (0.16, hum(0.16, 270, 330)), (0.36, hum(0.2, 300, 220))), 0.36); save('bee', seq(0.7, (0, hum(0.5, 190, 230, 0.6)), (0.3, hum(0.2, 330, 380, 0.6))), 0.34); save('moth', seq(0.8, (0, cloth(0.2, 0.3)), (0.12, hum(0.24, 360, 330, 0.7)), (0.42, hum(0.24, 330, 300, 0.5))), 0.3); save('statue', seq(1.0, (0, puff(200, 1400, 0.03, 0.4)), (0.08, stone(0.34, 96, 84)), (0.5, stone(0.3, 88, 74))), 0.4); save('keeper', seq(0.6, (0, hum(0.12, 420, 480)), (0.15, hum(0.14, 470, 400)), (0.3, hum(0.16, 400, 440))), 0.32); save('meet', seq(0.8, (0, hum(0.18, 330, 350, 0.7)), (0.26, hum(0.34, 360, 300, 0.7))), 0.32)
save('grow', seq(3.6, (0, sweep(2.4, 70, 220, 0.8)), (0.6, pad(50, 2.6, 0.4)), (1.8, bellx(74, 0.5, 0.4)), (2.1, bellx(81, 0.5, 0.35))), 0.44); save('still', seq(4.0, (0, metal(147, 0.9, 0.7)), (0.4, pad(62, 3.2, 0.3)), (1.2, pad(69, 2.6, 0.2))), 0.4); save('solved', seq(1.8, *[(i * 0.12, pluck(m, 0.9, 0.6)) for i, m in enumerate((62, 66, 69, 74))], (0.5, bellx(86, 0.4, 0.4))), 0.44); save('flower', seq(0.9, (0, cloth(0.12, 0.4)), (0.06, bellx(83, 0.2, 0.5)), (0.18, bellx(90, 0.2, 0.4))), 0.32); save('pour', seq(1.2, *[(i * 0.09, sweep(0.1, 520 + (i * 97) % 380, 760 + (i * 131) % 420, 0.5)) for i in range(11)], (0, cloth(0.9, 0.15))), 0.34)

# One tune in two halves of the same length. The string has the question, the glass the answer.
CH = [(50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 55, 59), (45, 52, 57, 61), (50, 57, 62, 66), (42, 49, 54, 57), (43, 50, 55, 62), (45, 52, 57, 61)]
DAY = [[(74, 0, 1), (78, 1, .5), (81, 1.5, 1.5)], [(78, 0, 1), (74, 1, 2)], [(76, 0, 1), (79, 1, .5), (83, 1.5, 1)], [(81, 0, 2)], [(74, 0, 1), (81, 1, .5), (86, 1.5, 1.5)], [(85, 0, 1), (81, 1, 2)], [(83, 0, .5), (81, .5, .5), (79, 1, 1), (78, 2, 1)], [(76, 0, 2.5)]]
NIGHT = [[(90, 3, 1)], [(83, 2, 1), (86, 3, 1)], [(88, 3, 1)], [(85, 1.5, 1), (81, 2.5, 1.5)], [(93, 3, 1)], [(88, 2.5, 1), (85, 3.5, .5)], [(86, 3, 1)], [(85, 1, 1), (81, 2, 2)]]
def tune(name, mode, bpm=76, bars=16):
    B = 60 / bpm; n = int(bars * 4 * B * SR); x = np.zeros(n + 5 * SR)
    for b in range(bars):
        at = lambda k: (b * 4 + k) * B; c = CH[b % 8]
        if mode in ('day', 'line', 'home'):
            for k, i in ((0, 0), (1, 2), (1.5, 3), (2, 1), (3, 2), (3.5, 3)): put(x, at(k), pluck(c[i], 1.1, 0.24 if k == 0 else 0.13, 0.25))
            if not (mode == 'home' and b % 4 == 3): [put(x, at(k), pluck(m, 1.2, 0.17 if mode != 'line' else 0.13, 0.4)) for m, k, l in DAY[b % 8]]
            if mode == 'day' and b >= 8: put(x, at(0), wood(300, 0.02, 0.05)); put(x, at(2), wood(420, 0.02, 0.04))
        if mode in ('night', 'line'):
            for i in (0, 1, 2): put(x, at(0), pad(c[i] + 12, 4.4 * B, 0.05 if mode == 'night' else 0.03))
            [put(x, at(k), bellx(m, 0.55, 0.055)) for m, k, l in NIGHT[b % 8]]
            if mode == 'night': [put(x, at(k + 0.5), bellx(m - 12, 0.4, 0.05)) for m, k, l in DAY[b % 8][:2]]
        if mode == 'home' and b % 2: put(x, at(2), pad(c[3] + 12, 2.6 * B, 0.035)); put(x, at(3), bellx(NIGHT[b % 8][0][0], 0.5, 0.04))
    finish(name, x, n, '40k')
tune('m-day', 'day'); tune('m-night', 'night'); tune('m-line', 'line', bars=8); tune('m-home', 'home', 68, 8)
