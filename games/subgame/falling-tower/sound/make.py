"""Sounds and music of "The Tower Takes Four Minutes to Fall", all computed: python3 make.py. Old timber, chains, small shoes on boards; a plucked tune over long low notes."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1013); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-falling-tower-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def knock(f=300, a=1.0, d=0.03): return wood(f, d, a)
def groan(sec, f0, f1, a=1.0): s = t(sec); f = np.interp(s / sec, [0, 0.5, 1], [f0, f1, f0 * 0.9]) * (1 + 0.05 * band(noise(len(s)), 2, 9) / 0.05 * 0.02); p = np.cumsum(f) / SR; g = np.maximum(0, np.sin(TAU * p)) ** 6; return a * band(g * noise(len(s)), 180, 1500) * np.sin(np.pi * s / sec) ** 0.7
def hum(m, sec, a=1.0): s = t(sec + 0.8); f = N(m); e = np.clip(s / 0.7, 0, 1) * np.where(s < sec, 1, np.clip(1 - (s - sec) / 0.8, 0, 1)); return a * e * (np.sin(TAU * f * s) + 0.35 * np.sin(TAU * f * 2.003 * s) + 0.12 * np.sin(TAU * f * 3.01 * s))
def drop(m, a=1.0, d=0.35): s = t(d * 5); f = N(m); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.3 * np.sin(TAU * f * 3.98 * s) * np.exp(-s / (d * 0.25)))
def chat(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(560, 160, 1.0), (1250, 240, 0.6), (2500, 400, 0.22)], a)
save('tap', knock(620), 0.3); save('move', knock(900, 1, 0.012), 0.2); save('no', seq(0.32, (0, knock(190, 1, 0.04)), (0.13, knock(170, 1, 0.05))), 0.36)
save('step', seq(0.2, (0, thud(120, 0.035, 0.8)), (0.004, knock(340, 0.5, 0.015))), 0.3); save('jump', seq(0.35, (0, cloth(0.12, 0.6)), (0.02, sweep(0.2, 260, 520, 0.4))), 0.32); save('land', seq(0.3, (0, thud(110, 0.05, 1)), (0.02, knock(260, 0.5, 0.02))), 0.36); save('climb', seq(0.3, (0, knock(420, 0.8, 0.02)), (0.12, knock(480, 0.6, 0.02))), 0.3)
save('floor', seq(1.0, (0, thud(120, 0.05, 0.6)), (0.05, drop(67, 0.6)), (0.17, drop(72, 0.7)), (0.29, drop(76, 0.6))), 0.4); save('open', seq(0.9, (0, metal(980, 0.12, 0.3)), (0.05, drop(79, 0.5, 0.3)), (0.2, drop(83, 0.5, 0.3))), 0.34); save('warn', seq(0.9, (0, knock(230, 1, 0.05)), (0.25, groan(0.6, 34, 48, 1.0))), 0.44); save('slide', seq(0.9, (0, puff(300, 1800, 0.2, 0.7)), (0.05, groan(0.7, 50, 80, 0.8))), 0.36)
save('hit', seq(0.7, (0, thud(95, 0.08, 1)), (0.03, knock(300, 0.7)), (0.2, chat(0.14, 330, 260, 0.4)), (0.36, knock(420, 0.3))), 0.46); save('gap', seq(0.9, (0, knock(260, 0.9, 0.04)), (0.06, sweep(0.35, 700, 240, 0.4)), (0.4, cloth(0.2, 0.8)), (0.55, knock(380, 0.4))), 0.42); save('back', seq(0.5, (0, cloth(0.2, 0.7)), (0.18, chat(0.12, 280, 360, 0.4)), (0.32, thud(120, 0.05, 0.8))), 0.36)
save('pull', seq(0.5, (0, cloth(0.3, 0.9)), (0.1, groan(0.3, 60, 90, 0.4))), 0.32); save('beat', seq(0.5, (0, thud(150, 0.06, 0.8)), (0, drop(72, 0.6, 0.12)), (0.06, cloth(0.18, 0.6))), 0.42); save('got', seq(1.3, (0, thud(120, 0.05, 0.6)), (0.05, drop(72, 0.7)), (0.18, drop(76, 0.7)), (0.31, drop(79, 0.8)), (0.48, drop(84, 0.6, 0.5))), 0.44)
save('call', seq(0.7, (0, chat(0.16, 330, 400, 0.9)), (0.2, chat(0.32, 440, 350, 1.0))), 0.5); save('sit', seq(0.7, (0, cloth(0.25, 0.8)), (0.2, thud(90, 0.06, 0.8)), (0.36, chat(0.25, 260, 200, 0.35))), 0.34); save('creak', groan(1.3, 26, 44), 0.3); save('groan', seq(2.0, (0, groan(1.9, 20, 34, 1.0)), (0.5, groan(1.2, 40, 60, 0.4)), (1.5, knock(150, 0.4, 0.05))), 0.36)
save('top', seq(2.0, (0, drop(67, 0.6)), (0.16, drop(72, 0.6)), (0.32, drop(76, 0.6)), (0.48, drop(79, 0.8, 0.5)), (0.48, band(noise(int(1.4 * SR)), 300, 1600) * np.sin(np.pi * t(1.4)) ** 2 * 0.2)), 0.42)
save('thud', seq(2.8, (0, thud(46, 0.4, 1.0)), (0.02, puff(80, 600, 0.3, 0.7)), (0.1, groan(1.6, 24, 18, 0.5)), (0.5, knock(180, 0.3, 0.05)), (0.9, knock(240, 0.2, 0.04)), (1.3, puff(300, 2500, 0.2, 0.15))), 0.55)
save('cross', seq(2.6, *[(a, pluck(m, 0.9, 0.7, 0.4)) for a, m in ((0, 60), (.16, 64), (.32, 67), (.48, 72), (.8, 71), (.96, 72), (1.12, 76), (1.5, 79))], (0, hum(48, 1.8, 0.18))), 0.46); save('word', seq(0.6, *[(a, chat(d, f, f * g, 0.7)) for a, d, f, g in ((0, .09, 220, 1.1), (.12, .1, 250, .9), (.26, .16, 210, .85))]), 0.36); save('coin', seq(0.6, (0, knock(520, 0.8)), (0.1, knock(610, 0.8)), (0.2, knock(560, 0.7))), 0.36); save('buy', seq(1.0, (0, knock(360, 0.9)), (0.14, knock(360, 0.9)), (0.3, metal(1300, 0.14, 0.4)), (0.42, drop(76, 0.6)), (0.54, drop(81, 0.6))), 0.42)
save('house', seq(2.6, *[(i * 0.17, knock(300 + (i % 3) * 60, 0.7)) for i in range(5)], *[(0.95 + i * 0.13, drop(m, 0.6, 0.5)) for i, m in enumerate((67, 72, 76, 79, 84))]), 0.44); save('fail', seq(2.0, *[(a, pluck(m, 0.9, 0.7, 0.2)) for a, m in ((0, 67), (.3, 65), (.6, 64), (.95, 60))], (0.95, hum(48, 0.6, 0.2))), 0.42)
save('final', seq(8.0, *[(a, pluck(m, 1.4, 0.5, 0.35)) for a, m in ((0, 60), (.4, 64), (.8, 67), (1.2, 72), (2.0, 69), (2.4, 72), (2.8, 76), (3.6, 77), (4.0, 76), (4.4, 74), (5.0, 72))], *[(a, hum(m, 1.6, 0.14)) for a, m in ((0, 48), (2.0, 45), (3.6, 53), (5.0, 48))], (5.0, drop(84, 0.4, 0.9)), (5.5, drop(88, 0.3, 0.9))), 0.46)

# One tune in four coats. It climbs step by step, and falls back softly, like somebody going up while the house lies down.
TUNE = [[(60, 0, 1), (62, 1, 1), (64, 2, 1), (67, 3, 1)], [(69, 0, 2), (67, 2, 2)], [(64, 0, 1), (65, 1, 1), (67, 2, 1), (72, 3, 1)], [(71, 0, 3)], [(69, 0, 1), (71, 1, 1), (72, 2, 1), (76, 3, 1)], [(74, 0, 2), (72, 2, 2)], [(69, 0, 1.5), (67, 1.5, .5), (65, 2, 1), (62, 3, 1)], [(60, 0, 3)]]
ROOT = [48, 53, 48, 43, 45, 50, 53, 48]
def tune(name, bpm, mode, bars=8):
    B = 60 / bpm; n = int(bars * 4 * B * SR); x = np.zeros(n + 4 * SR)
    for b in range(bars):
        at = lambda k: (b * 4 + k) * B; r = ROOT[b % 8]
        if mode == 'wind':
            put(x, at(0), hum(r - 0, 3.4 * B, 0.1)); put(x, at(0), band(noise(int(4 * B * SR)), 160, 900) * (0.55 + 0.45 * np.sin(TAU * np.arange(int(4 * B * SR)) / (4 * B * SR))) * 0.16)
            for m, k, l in TUNE[b % 8][:1]: put(x, at(k + 0.5), drop(m + 12, 0.12, 0.7))
            continue
        put(x, at(0), hum(r - 12, 3.2 * B, 0.13 if mode == 'canyon' else 0.2)); put(x, at(0), pluck(r, 1.0, 0.3, 0.2)); put(x, at(2), pluck(r + 7, 0.8, 0.2, 0.2))
        for m, k, l in TUNE[b % 8]:
            if mode == 'canyon': put(x, at(k), pluck(m + 12, 0.9, 0.34, 0.4)); put(x, at(k), drop(m + 12, 0.05, 0.4))
            elif mode == 'low' and b % 2 == 0: put(x, at(k), pluck(m, 0.8, 0.22, 0.25))
            elif mode == 'steep': put(x, at(k), pluck(m + 12, 0.5, 0.24, 0.5))
        if mode == 'low':
            for k in (0, 1.5, 2, 3): put(x, at(k), knock(150, 0.12, 0.03))
        if mode == 'steep':
            for k in range(8): put(x, at(k / 2), pluck(r + (12, 19, 16, 19)[k % 4], 0.3, 0.14, 0.45)); put(x, at(k / 2), knock(700 if k % 2 else 240, 0.09, 0.015))
            put(x, at(0), thud(70, 0.08, 0.35)); put(x, at(2), thud(70, 0.08, 0.25))
    finish(name, x, n, '56k')
tune('canyon', 92, 'canyon'); tune('low', 84, 'low'); tune('steep', 126, 'steep', 16); tune('wind', 60, 'wind', 4)
