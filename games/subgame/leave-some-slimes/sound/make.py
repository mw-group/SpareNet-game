"""Sounds and music of "Leave Some Slimes", all computed: python3 make.py. Jelly that wobbles, small round voices, a music box in a meadow."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1019); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-leave-some-slimes-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def blob(f, d=0.12, a=1.0, w=26): s = t(d * 4); return a * np.sin(TAU * np.cumsum(f * (1 + 0.22 * np.exp(-s * 9) * np.sin(TAU * w * s))) / SR) * np.exp(-s / d)
def bubble(f, a=1.0, d=0.07): s = t(d * 5); return a * np.sin(TAU * np.cumsum(f * (1 + 1.4 * s / (d * 5))) / SR) * np.exp(-s / d)
def box(m, a=1.0, d=0.45): s = t(d * 5); f = N(m); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.22 * np.sin(TAU * f * 3.01 * s) * np.exp(-s / (d * 0.4)) + 0.1 * np.sin(TAU * f * 5.4 * s) * np.exp(-s / (d * 0.15)))
def pad(m, sec, a=1.0): s = t(sec + 1.0); f = N(m); e = np.clip(s / 0.8, 0, 1) * np.where(s < sec, 1, np.clip(1 - (s - sec), 0, 1)); return a * e * (np.sin(TAU * f * s) + 0.3 * np.sin(TAU * f * 2.004 * s) + 0.1 * np.sin(TAU * f * 3.01 * s))
def chat(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(620, 170, 1.0), (1400, 260, 0.6), (2700, 400, 0.2)], a)
def low(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(330, 120, 1.0), (760, 180, 0.5)], a)
save('tap', bubble(420, 1, 0.03), 0.3); save('move', bubble(760, 1, 0.015), 0.2); save('no', seq(0.34, (0, blob(170, 0.05)), (0.14, blob(150, 0.06))), 0.34); save('step', seq(0.18, (0, puff(300, 1800, 0.02, 0.8)), (0, thud(110, 0.025, 0.5))), 0.26)
save('boing', seq(0.6, (0, thud(150, 0.03, 0.7)), (0.01, blob(260, 0.13, 0.9, 19))), 0.42); save('pop', seq(0.5, (0, bubble(300, 1, 0.05)), (0.05, bubble(480, 0.6, 0.04)), (0.03, puff(400, 2500, 0.05, 0.4))), 0.44); save('jar', seq(0.6, (0, glass(1250, 0.07, 0.5)), (0.03, blob(330, 0.08, 0.5))), 0.32)
save('dusk', seq(2.0, *[(i * 0.17, box(m, 0.6)) for i, m in enumerate((79, 76, 72, 67))], (0.2, pad(48, 0.8, 0.25))), 0.4); save('gulp', seq(0.35, (0, bubble(200, 0.9, 0.05)), (0.09, blob(150, 0.05, 0.8))), 0.4); save('howl', voice(1.3, 330, 270, [(420, 120, 1), (900, 200, 0.3)]) * np.sin(np.pi * t(1.3) / 1.3) ** 0.5, 0.34)
save('bump', seq(0.9, (0, thud(85, 0.09, 1)), (0.02, wood(260, 0.05, 0.8)), (0.18, wood(330, 0.04, 0.5)), (0.3, wood(290, 0.04, 0.3))), 0.48); save('born', seq(0.7, (0, bubble(520, 0.7, 0.04)), (0.1, box(84, 0.5, 0.18)), (0.18, box(88, 0.5, 0.2))), 0.34); save('come', seq(1.0, *[(i * 0.17, puff(300, 1500, 0.03, 0.6)) for i in range(4)], (0.68, bubble(420, 0.8, 0.06))), 0.36); save('over', seq(0.9, (0, sweep(0.35, 300, 760, 0.6)), (0.36, puff(500, 3500, 0.12, 0.7)), (0.42, blob(240, 0.07, 0.6))), 0.4)
save('dawn', seq(2.0, (0, voice(0.18, 520, 600, [(900, 200, 1), (2100, 300, 0.6)], 0.5)), (0.2, voice(0.16, 640, 640, [(900, 200, 1), (2100, 300, 0.6)], 0.5)), (0.38, voice(0.6, 760, 480, [(950, 220, 1), (2200, 300, 0.6)], 0.55)), (1.1, metal(420, 0.14, 0.3)), (1.35, metal(390, 0.14, 0.22))), 0.34); save('full', seq(2.4, (0, pad(60, 0.9, 0.25)), (0.1, box(72, 0.4, 0.6)), (0.4, box(79, 0.3, 0.7)), (0, band(noise(int(2.2 * SR)), 200, 900) * np.sin(np.pi * t(2.2) / 2.2) ** 2 * 0.2)), 0.32)
save('coin', seq(0.6, (0, box(88, 0.7, 0.12)), (0.08, box(93, 0.6, 0.16))), 0.32); save('buy', seq(1.1, (0, blob(300, 0.06, 0.6)), (0.1, box(76, 0.6, 0.2)), (0.22, box(81, 0.6, 0.2)), (0.34, box(88, 0.6, 0.3))), 0.4); save('page', seq(0.3, (0, cloth(0.16, 0.8)), (0.1, bubble(500, 0.3, 0.03))), 0.28); save('seal', seq(1.2, (0, thud(90, 0.07, 1)), (0.12, box(79, 0.6)), (0.24, box(84, 0.6)), (0.36, box(91, 0.5))), 0.44)
save('done', seq(2.8, *[(a, box(m, 0.7, 0.5)) for a, m in ((0, 72), (.16, 76), (.32, 79), (.5, 84), (.86, 81), (1.04, 84), (1.3, 88))], (0, pad(48, 1.6, 0.22)), (0, pad(55, 1.6, 0.14))), 0.44); save('fail', seq(2.2, *[(a, box(m, 0.7, 0.4)) for a, m in ((0, 72), (.32, 70), (.66, 67), (1.05, 64))], (1.05, pad(45, 0.7, 0.22)), (0, wood(230, 0.06, 0.4))), 0.4); save('word', seq(0.6, *[(a, chat(d, f, f * g, 0.7)) for a, d, f, g in ((0, .09, 250, 1.1), (.12, .1, 285, .9), (.26, .16, 240, .85))]), 0.34)
save('final', seq(8.0, *[(a, box(m, 0.55, 0.9)) for a, m in ((0, 67), (.6, 72), (1.2, 76), (1.8, 79), (2.8, 77), (3.4, 76), (4.0, 74), (4.8, 72), (5.6, 79), (6.0, 84))], *[(a, pad(m, 1.7, 0.14)) for a, m in ((0, 48), (1.8, 52), (3.4, 53), (5.0, 48))]), 0.44)
save('c-flower', seq(0.5, (0, box(91, 0.5, 0.1))), 0.2); save('c-slime', seq(0.5, (0, blob(290, 0.1, 0.9, 16)), (0.12, bubble(340, 0.4, 0.04))), 0.34); save('c-bug', seq(0.5, *[(i * 0.05, blob(1700, 0.012, 0.6, 80)) for i in range(5)]), 0.24); save('c-bee', band(np.sign(np.sin(TAU * np.cumsum(210 + 12 * np.sin(TAU * 7 * t(0.6))) / SR)), 180, 1500) * np.sin(np.pi * t(0.6) / 0.6), 0.22); save('c-rabbit', seq(0.35, (0, voice(0.09, 900, 1100, [(1300, 300, 1), (2600, 400, 0.5)])), (0.13, voice(0.1, 980, 820, [(1300, 300, 1), (2600, 400, 0.5)]))), 0.24)
save('c-mole', seq(0.5, (0, low(0.16, 230, 180)), (0.2, low(0.14, 210, 170))), 0.32); save('c-wolf', low(0.5, 210, 300) * np.sin(np.pi * t(0.5) / 0.5), 0.34); save('c-fox', seq(0.5, (0, chat(0.1, 560, 700)), (0.16, chat(0.14, 640, 460))), 0.3); save('c-owl', seq(0.9, (0, sweep(0.22, 420, 400)), (0.32, sweep(0.4, 440, 360))), 0.32); save('c-bear', low(0.7, 105, 80), 0.4); save('c-dragon', seq(1.0, (0, low(0.6, 130, 190)), (0.5, puff(500, 3000, 0.1, 0.25))), 0.38)

# One small tune, in four hours of the day.
TUNE = [[(67, 0, 1), (72, 1, 1), (76, 2, 1)], [(74, 0, 2), (72, 2, 1)], [(69, 0, 1), (72, 1, 1), (77, 2, 1)], [(76, 0, 3)], [(79, 0, 1), (76, 1, 1), (72, 2, 1)], [(74, 0, 1.5), (76, 1.5, .5), (74, 2, 1)], [(71, 0, 1), (74, 1, 1), (67, 2, 1)], [(72, 0, 3)]]
ROOT = [48, 55, 53, 48, 57, 50, 55, 48]
def tune(name, bpm, mode, bars=16):
    B = 60 / bpm; n = int(bars * 3 * B * SR); x = np.zeros(n + 4 * SR)
    for b in range(bars):
        at = lambda k: (b * 3 + k) * B; r = ROOT[b % 8]; put(x, at(0), pad(r, 2.6 * B, {'day': 0.1, 'map': 0.12, 'night': 0.16, 'valley': 0.17}[mode]))
        if mode in ('day', 'map'):
            for k, m in ((0, r), (1, r + 16), (2, r + 19)): put(x, at(k), pluck(m, 0.6, 0.2 if k else 0.3, 0.2))
        if mode == 'night':
            if b % 2 == 0: put(x, at(0.5), box(TUNE[b % 8][0][0] + 12, 0.12, 0.9))
            continue
        if mode == 'day' and b % 4 == 3: put(x, at(1.5), bubble(500, 0.12, 0.05)); put(x, at(2), bubble(620, 0.1, 0.05)); continue
        for m, k, l in TUNE[b % 8]:
            if mode == 'map': put(x, at(k), box(m, 0.26, 0.5)); put(x, at(k), pluck(m, 0.6, 0.12, 0.4))
            elif mode == 'day': put(x, at(k), box(m, 0.17, 0.35))
            else: put(x, at(k), box(m, 0.2, 0.9)); put(x, at(k + 0.5), box(m + 7 if b % 2 else m + 12, 0.07, 0.7))
    finish(name, x, n, '56k')
tune('day', 104, 'day'); tune('map', 116, 'map'); tune('night', 72, 'night', 8); tune('valley', 84, 'valley', 8)
