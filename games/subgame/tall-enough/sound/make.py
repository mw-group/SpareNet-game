"""Sounds and music of "Tall Enough to Ride", all computed: python3 make.py. A wheezy fairground pipe, cloth, buttons, small shoes and one throat that is cleared."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1012); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-tall-enough-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def pipe(m, sec, a=1.0): s = t(sec + 0.05); f = N(m); w = 1 + 0.003 * np.sin(TAU * 5.4 * s); p = TAU * np.cumsum(f * w) / SR; e = np.clip(s / 0.018, 0, 1) * np.where(s < sec, 1, np.exp(-(s - sec) * 70)); return a * e * (np.sin(p) + 0.42 * np.sin(2 * p) + 0.25 * np.sin(3 * p) + 0.1 * np.sin(5 * p) + 0.03 * band(noise(len(s)), 1500, 6000))
def bell(m, a=1.0, d=0.3): s = t(d * 5); f = N(m); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.4 * np.sin(TAU * f * 2.76 * s) * np.exp(-s / (d * 0.4)) + 0.15 * np.sin(TAU * f * 5.4 * s) * np.exp(-s / (d * 0.12)))
def knock(f=420, a=1.0, d=0.02): return wood(f, d, a)
def kid(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(620, 160, 1.0), (1350, 260, 0.6), (2700, 400, 0.25)], a)
def man(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(480, 160, 1.0), (980, 240, 0.6), (2300, 400, 0.2)], a)
save('tap', knock(700), 0.3); save('move', knock(950, 1, 0.012), 0.2); save('no', seq(0.32, (0, pipe(55, 0.08, 0.7)), (0.12, pipe(52, 0.1, 0.8))), 0.34)
save('climb', seq(1.1, (0, cloth(0.25, 0.8)), (0.12, kid(0.12, 300, 360, 0.5)), (0.4, cloth(0.25, 0.9)), (0.66, cloth(0.2, 0.7)), (0.92, knock(520, 0.7)), (1.0, knock(700, 0.6))), 0.42); save('apart', seq(0.5, (0, cloth(0.2, 1)), (0.12, thud(150, 0.04, 0.8)), (0.24, thud(130, 0.04, 0.8)), (0.1, sweep(0.14, 900, 500, 0.25))), 0.42)
save('step', seq(0.2, (0, thud(95, 0.04, 1)), (0.01, puff(300, 1800, 0.02, 0.4))), 0.34); save('patter', seq(0.2, (0, knock(300, 0.6, 0.012)), (0.05, knock(340, 0.5, 0.012)), (0.1, knock(280, 0.5, 0.012))), 0.26); save('sill', seq(0.5, (0, knock(240, 1, 0.04)), (0.05, thud(100, 0.07, 0.7)), (0.12, cloth(0.2, 0.5))), 0.46); save('creak', seq(0.6, *[(i * 0.045, puff(700 + i * 60, 1900 + i * 90, 0.01, 0.6)) for i in range(9)]), 0.28)
save('button', seq(0.7, (0, sweep(0.08, 700, 1900, 0.7)), (0.09, glass(2100, 0.05, 0.5)), (0.34, glass(1800, 0.04, 0.35)), (0.46, glass(1950, 0.03, 0.25))), 0.42); save('fall', seq(1.5, (0, sweep(0.35, 900, 300, 0.4)), (0.1, cloth(0.5, 1)), (0.3, thud(110, 0.08, 1)), (0.46, thud(130, 0.07, 0.9)), (0.62, thud(150, 0.06, 0.8)), (0.75, kid(0.22, 420, 260, 0.6)), (0.95, glass(1900, 0.04, 0.3))), 0.52); save('risen', seq(0.6, (0, cloth(0.25, 0.8)), (0.2, kid(0.14, 330, 420, 0.5))), 0.32)
save('measured', seq(1.1, (0, knock(480, 0.8)), (0.1, bell(79, 0.8, 0.25)), (0.24, bell(84, 0.9, 0.35))), 0.46); save('reach', seq(0.5, (0, cloth(0.3, 0.8)), (0.24, puff(1500, 6000, 0.03, 0.5))), 0.3); save('ticket', seq(0.9, (0, puff(1200, 7000, 0.03, 0.9)), (0.08, knock(620, 0.8)), (0.2, bell(76, 0.8, 0.2)), (0.3, bell(83, 0.8, 0.3))), 0.46)
save('ahem', seq(0.75, (0, man(0.2, 118, 104, 1.0)), (0.02, 0.35 * band(noise(int(0.18 * SR)), 250, 2600)), (0.32, man(0.3, 126, 92, 1.0)), (0.33, 0.35 * band(noise(int(0.26 * SR)), 250, 2600) * np.exp(-t(0.26) * 9))), 0.6); save('look', seq(0.6, (0, metal(1500, 0.04, 0.5)), (0.02, pipe(64, 0.12, 0.5)), (0.12, pipe(70, 0.22, 0.6))), 0.4); save('away', seq(0.6, (0, pipe(70, 0.1, 0.5)), (0.12, pipe(64, 0.2, 0.5))), 0.3); save('doubt', seq(0.3, (0, pipe(58, 0.1, 0.8)), (0.1, pipe(59, 0.1, 0.6))), 0.34)
save('mutter', seq(0.8, *[(a, kid(d, f, f * g, 0.7)) for a, d, f, g in ((0, .1, 280, 1.1), (.13, .09, 310, .9), (.25, .13, 260, 1.15), (.42, .08, 330, 1), (.53, .16, 290, .8))]), 0.36); save('whoosh', seq(1.1, (0, band(noise(int(1.0 * SR)), 250, 1500) * np.sin(np.pi * t(1.0)) ** 2)), 0.36); save('blocked', seq(0.3, (0, knock(260, 0.9, 0.03)), (0.08, cloth(0.1, 0.4))), 0.34)
save('coin', seq(0.6, (0, puff(1500, 7000, 0.02, 0.6)), (0.08, puff(1500, 7000, 0.02, 0.6)), (0.16, bell(88, 0.5, 0.15))), 0.34); save('buy', seq(1.0, (0, puff(1200, 6000, 0.03, 0.6)), (0.1, pipe(67, 0.1, 0.6)), (0.22, pipe(72, 0.1, 0.6)), (0.34, pipe(76, 0.24, 0.7))), 0.42); save('page', seq(0.3, (0, puff(900, 6000, 0.04)), (0.08, puff(700, 4500, 0.03, 0.6))), 0.28); save('pocket', seq(1.9, (0, cloth(0.4, 0.6)), (0.4, bell(72, 0.6, 0.5)), (0.7, bell(79, 0.6, 0.5)), (1.0, bell(76, 0.6, 0.6))), 0.4); save('seal', seq(0.9, (0, thud(85, 0.09, 1)), (0.01, knock(300, 0.8)), (0.18, bell(84, 0.5, 0.3)), (0.28, bell(88, 0.5, 0.3))), 0.48)
save('done', seq(2.4, *[(a, pipe(m, d, 0.6)) for a, m, d in ((0, 67, .14), (.16, 72, .14), (.32, 76, .14), (.48, 79, .3), (.84, 76, .14), (1.0, 79, .14), (1.16, 84, .6))], (0, pipe(48, .3, .5)), (0.48, pipe(55, .3, .5)), (1.16, pipe(48, .6, .5))), 0.46); save('fail', seq(1.9, *[(a, pipe(m, d, 0.6)) for a, m, d in ((0, 67, .22), (.28, 66, .22), (.56, 65, .22), (.84, 60, .55))], (0.84, pipe(48, 0.5, 0.5))), 0.42)
save('nine', seq(5.6, *[(i * 0.56, metal(392, 0.55, 0.7)) for i in range(9)]), 0.4); save('final', seq(7.6, *[(a, pipe(m, d, 0.42)) for a, m, d in ((0, 72, .5), (.6, 71, .25), (.9, 72, .8), (1.8, 76, .5), (2.4, 74, .25), (2.7, 76, .8), (3.6, 79, .9), (4.6, 77, .4), (5.0, 76, .4), (5.4, 72, 1.6))], *[(a, bell(m, 0.4, 0.8)) for a, m in ((0, 60), (1.8, 57), (3.6, 53), (4.6, 55), (5.4, 48), (5.7, 67), (6.0, 72))]), 0.46)

# A waltz for a small fairground pipe; the walk limps a little because three children do the walking.
TUNE = [[(72, 0, 1), (71, 1, 1), (72, 2, 1)], [(76, 0, 2), (72, 2, 1)], [(74, 0, 1), (72, 1, 1), (71, 2, 1)], [(69, 0, 2.6)], [(69, 0, 1), (71, 1, 1), (72, 2, 1)], [(74, 0, 2), (77, 2, 1)], [(76, 0, 1), (74, 1, 1), (71, 2, 1)], [(72, 0, 2.4)], [(79, 0, 1), (78, 1, 1), (79, 2, 1)], [(76, 0, 2), (72, 2, 1)], [(77, 0, 1), (76, 1, 1), (74, 2, 1)], [(72, 0, 1), (69, 1, 1.6)], [(74, 0, 1), (76, 1, 1), (77, 2, 1)], [(76, 0, 1.4), (72, 1.5, 1.3)], [(71, 0, 1), (74, 1, 1), (71, 2, 1)], [(72, 0, 2.4)]]
ROOT = [48, 48, 43, 45, 45, 50, 43, 48, 48, 48, 50, 53, 50, 48, 43, 48]; CH = [(4, 7), (4, 7), (4, 7), (3, 7), (3, 7), (3, 7), (4, 7), (4, 7), (4, 7), (4, 7), (3, 7), (4, 7), (3, 7), (4, 7), (4, 10), (4, 7)]
def tune(name, bpm, mode):
    B = 60 / bpm; n = int(48 * B * SR); x = np.zeros(n + 3 * SR)
    for b in range(16):
        at = lambda k: (b * 3 + k) * B; r = ROOT[b]
        for m, k, l in TUNE[b]:
            if mode == 'wheel': put(x, at(k), bell(m, 0.3, 0.7))
            elif mode == 'walk': put(x, at(k + (0.12 if k == 1 else 0)), pipe(m - 12, l * B * 0.5, 0.2)); put(x, at(k), bell(m, 0.06, 0.2))
            else: put(x, at(k), pipe(m, l * B * 0.8, 0.22 if mode == 'park' else 0.2))
        if mode == 'wheel': put(x, at(0), pad(r, 2.5 * B, 0.12)); put(x, at(0), band(noise(int(2.9 * B * SR)), 200, 900) * np.sin(np.pi * t(2.9 * B)[:int(2.9 * B * SR)] / (2.9 * B)) ** 2 * 0.1)
        else:
            put(x, at(0), pluck(r, 0.6, 0.42, 0.2))
            for k in (1, 2):
                for c in CH[b]: put(x, at(k + (0.12 if mode == 'walk' and k == 1 else 0)), pipe(r + 12 + c, 0.13, 0.09))
            put(x, at(0), thud(80, 0.05, 0.3)); [put(x, at(k), puff(3000, 8000, 0.015, 0.1)) for k in (1, 2)]
            if mode == 'rush': [put(x, at(k), knock(1300, 0.16, 0.012)) for k in (0, .5, 1, 1.5, 2, 2.5)]
    finish(name, x, n, '56k')
def pad(m, sec, a=1.0): s = t(sec + 0.5); f = N(m); e = np.clip(s / 0.5, 0, 1) * np.where(s < sec, 1, np.clip(1 - (s - sec) / 0.5, 0, 1)); return a * e * (np.sin(TAU * f * s) + 0.4 * np.sin(TAU * f * 1.003 * s) + 0.2 * np.sin(TAU * 2 * f * s))
tune('park', 138, 'park'); tune('walk', 116, 'walk'); tune('rush', 184, 'rush'); tune('wheel', 84, 'wheel')
