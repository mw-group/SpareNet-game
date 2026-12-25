"""Sounds and music of "Nine Strokes to Give Away", all computed: python3 make.py. A brush on paper, one plucked string, a bamboo flute, old iron. Her own strokes are almost silent; each pupil has a voice and a fault of his own."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1005); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-nine-strokes-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def flute(m, sec, a=1.0): s = t(sec + 0.25); f = N(m) * (1 + 0.006 * np.sin(TAU * 4.8 * s) * np.clip(s * 2 - 0.5, 0, 1) - 0.03 * np.exp(-s * 18)); e = np.clip(s / 0.07, 0, 1) * np.where(s < sec, 1, np.clip(1 - (s - sec) / 0.25, 0, 1)); p = np.cumsum(f) / SR * TAU; return a * e * (np.sin(p) + 0.22 * np.sin(2 * p) + 0.1 * np.sin(3 * p) + 0.1 * band(noise(len(s)), 900, 3600))
def brushy(sec, lo, hi, a=1.0, skew=1.0): s = t(sec); u = (s / sec) ** skew; return a * band(noise(len(s)), lo, hi) * np.sin(np.pi * u) ** 1.6
def iron(f, d=0.2, a=1.0): return metal(f, d, a * 0.55)
def old(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(480, 160, 1.0), (1100, 240, 0.5), (2300, 400, 0.16)], a)
def kid(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(720, 200, 1.0), (1500, 280, 0.6), (2900, 420, 0.2)], a)
save('tap', wood(360, 0.02, 1, 0.25), 0.3); save('move', brushy(0.1, 1200, 4200), 0.2); save('no', seq(0.34, (0, wood(200, 0.03)), (0.13, wood(170, 0.03))), 0.32); save('page', cloth(0.24, 0.8), 0.28); save('word', seq(0.3, (0, old(0.09, 210, 190)), (0.1, old(0.1, 230, 180, 0.8))), 0.28)
save('cut', brushy(0.2, 1500, 7000, 1, 0.7), 0.34); save('water', seq(0.45, (0, brushy(0.38, 500, 3000, 1, 0.8)), (0.12, sweep(0.2, 420, 760, 0.16))), 0.36); save('leaf', seq(0.5, (0, brushy(0.24, 1000, 5000)), (0.18, brushy(0.26, 1400, 6200, 0.8))), 0.36); save('bridge', seq(0.4, (0, brushy(0.3, 700, 5200, 1, 0.5)), (0.24, thud(110, 0.03, 0.4))), 0.38); save('snow', brushy(0.42, 400, 2400, 1, 1.2), 0.38); save('lamp', seq(0.4, (0, brushy(0.09, 2500, 8000)), (0.06, iron(1320, 0.07, 0.6))), 0.36); save('umbrella', seq(0.5, (0, brushy(0.18, 500, 2600)), (0.15, wood(260, 0.04, 0.9)), (0.17, thud(150, 0.05, 0.5))), 0.4); save('shout', seq(0.8, (0, old(0.36, 250, 170, 1)), (0.1, old(0.5, 240, 150, 0.35))), 0.44); save('sheath', seq(0.5, (0, brushy(0.2, 1800, 6500, 0.6)), (0.2, wood(520, 0.03, 0.9)), (0.21, iron(880, 0.05, 0.3))), 0.4)
save('step', seq(0.2, (0, brushy(0.14, 600, 2600)), (0.06, thud(130, 0.02, 0.4))), 0.28); save('hit', seq(0.3, (0, puff(300, 2400, 0.03, 0.8)), (0, iron(540, 0.05, 0.5))), 0.4); save('clang', seq(0.6, (0, iron(410, 0.14, 1)), (0, wood(300, 0.02, 0.6))), 0.42); save('guard', seq(0.5, (0, wood(230, 0.05, 1)), (0.01, iron(700, 0.09, 0.5))), 0.42); save('hurt', seq(0.45, (0, thud(105, 0.06, 1)), (0.03, old(0.15, 230, 170, 0.5))), 0.42); save('warn', wood(880, 0.03, 0.8, 0.1), 0.24); save('fall', seq(1.0, (0, iron(330, 0.2, 0.8)), (0.12, iron(290, 0.16, 0.5)), (0.3, iron(350, 0.12, 0.3)), (0.05, brushy(0.6, 1500, 6000, 0.25, 0.5))), 0.4); save('ring', seq(2.4, (0, iron(146, 0.7, 1)), (0, iron(219, 0.5, 0.5))), 0.44); save('hoof', seq(0.6, *[(i * 0.11, thud(120 + 20 * (i % 2), 0.035, 0.9)) for i in range(4)]), 0.42); save('arrow', seq(0.4, (0, pluck(50, 0.2, 0.7)), (0.03, brushy(0.2, 2000, 7500, 0.7))), 0.36); save('stamp', seq(0.3, (0, thud(85, 0.06, 1)), (0, puff(200, 900, 0.02, 0.5))), 0.4)
CALL = [seq(0.4, (0, kid(0.1, 360, 430)), (0.1, kid(0.16, 440, 380))), seq(0.6, (0, brushy(0.26, 700, 3000, 0.4)), (0.26, kid(0.24, 290, 260))), seq(0.4, (0, kid(0.13, 520, 560)), (0.12, kid(0.15, 560, 520))), seq(0.4, (0, wood(420, 0.03, 0.5)), (0.08, old(0.2, 130, 120))), seq(0.4, (0, kid(0.07, 230, 280, 0.6)), (0.1, kid(0.1, 270, 240, 0.7))), seq(0.6, (0, old(0.32, 100, 84, 1))), seq(0.3, (0, kid(0.13, 600, 620))), seq(0.4, (0, kid(0.09, 420, 400)), (0.1, kid(0.14, 470, 360))), seq(0.6, (0.06, old(0.34, 116, 104, 0.9)))]
for i, x in enumerate(CALL): save('call%d' % i, x, 0.38)
save('breath', brushy(0.3, 700, 2600, 1, 1.3), 0.22); save('give', seq(3.0, (0, brushy(0.5, 600, 3000, 0.4)), (0.3, pluck(50, 1.4, 0.7)), (0.8, flute(74, 0.6, 0.3)), (1.4, flute(72, 0.3, 0.25)), (1.75, flute(69, 0.9, 0.3))), 0.42); save('won', seq(3.6, *[(a, pluck(m, 1.2, 0.6)) for a, m in ((0, 50), (.24, 57), (.48, 62), (.72, 65), (1.2, 69))], (1.2, flute(81, 1.3, 0.24))), 0.44); save('lost', seq(2.6, *[(a, pluck(m, 1.3, 0.6)) for a, m in ((0, 57), (.4, 53), (.9, 50))], (0.9, flute(62, 1.1, 0.16))), 0.4); save('iron', seq(0.6, (0, iron(620, 0.06, 0.8)), (0.09, iron(760, 0.07, 0.8)), (0.2, iron(690, 0.08, 0.6))), 0.38); save('train', seq(0.8, *[(i * 0.16, brushy(0.13, 1200, 6000, 0.6 + i * 0.2)) for i in range(3)], (0.46, wood(300, 0.05, 0.9))), 0.38); save('tea', seq(1.2, (0, voice(0.7, 300, 420, [(900, 500, 1), (2200, 700, 0.6)], 0.16)), *[(0.1 + i * 0.09, sweep(0.05, 500 + 60 * i, 900 + 60 * i, 0.4)) for i in range(6)], (0.8, glass(900, 0.08, 0.4))), 0.34); save('boat', seq(1.4, (0, brushy(0.6, 250, 1300)), (0.5, wood(140, 0.06, 0.6)), (0.7, brushy(0.6, 250, 1500, 0.8))), 0.36)
save('pull', seq(0.5, (0, wood(150, 0.08, 0.8)), (0.05, brushy(0.35, 300, 1200, 0.5))), 0.34); save('good', seq(0.7, (0, pluck(69, 0.5, 0.7)), (0.09, pluck(74, 0.55, 0.7))), 0.38); save('miss', seq(0.4, (0, wood(190, 0.05, 0.8)), (0.1, pluck(46, 0.25, 0.5))), 0.34); save('bird', seq(0.6, *[(i * 0.07, brushy(0.06, 700, 3000, 0.7)) for i in range(5)], (0.05, sweep(0.12, 1500, 2300, 0.3)), (0.24, sweep(0.12, 1700, 2500, 0.25))), 0.32); save('drip', seq(0.4, (0, sweep(0.06, 700, 1500, 1)), (0.09, sweep(0.05, 900, 1700, 0.35))), 0.34); save('done', seq(2.4, *[(a, pluck(m, 1.0, 0.6)) for a, m in ((0, 62), (.16, 65), (.32, 69))], (0.4, flute(74, 1.0, 0.26))), 0.42); save('picture', seq(1.6, (0, brushy(0.4, 900, 4500, 0.6)), (0.2, pluck(57, 1.1, 0.5)), (0.3, pluck(69, 1.0, 0.4))), 0.36)

# One slow song in five tones. On the road the string walks, in the duel it runs, in the tea house the flute rests.
SONG = [[(69, 0, 1.5), (72, 1.5, .5), (74, 2, 2)], [(72, 0, 1), (69, 1, 1), (67, 2, 2)], [(65, 0, 1.5), (67, 1.5, .5), (69, 2, 1), (72, 3, 1)], [(69, 0, 4)], [(74, 0, 1), (77, 1, 1), (79, 2, 2)], [(77, 0, 1), (74, 1, 1), (72, 2, 2)], [(69, 0, 1), (67, 1, 1), (65, 2, 1), (64, 3, 1)], [(62, 0, 4)]]
ROOT = [38, 43, 41, 45, 38, 41, 43, 38]
def tune(name, bpm, mode, bars=16):
    B = 60 / bpm; n = int(bars * 4 * B * SR); x = np.zeros(n + 4 * SR)
    for b in range(bars):
        at = lambda k: (b * 4 + k) * B; r = ROOT[b % 8]
        if mode == 'tea':
            put(x, at(0), pluck(r + 12, 1.4, 0.26, 0.2)); put(x, at(1.5), pluck(r + 19, 1.1, 0.14, 0.25)); put(x, at(2.5), pluck(r + 24, 0.9, 0.1, 0.25))
            if b % 4 != 3: [put(x, at(k), pluck(m, 1.1, 0.2, 0.3)) for m, k, l in SONG[b % 8]]
            if b % 8 in (3, 7): put(x, at(1), flute(SONG[b % 8][0][0], 2.4 * B, 0.05))
        if mode == 'road':
            for k, d in ((0, 0), (1, 12), (2, 7), (3, 12)): put(x, at(k), pluck(r + d + 12, 0.6, 0.24 if k else 0.32, 0.3))
            put(x, at(0), thud(80, 0.07, 0.12)); put(x, at(2), wood(330, 0.02, 0.05))
            if b % 8 != 3: [put(x, at(k), flute(m, l * B * 0.86, 0.075)) for m, k, l in SONG[b % 8]]
        if mode == 'duel':
            for k in range(8): put(x, at(k / 2), pluck(r + (12, 12, 24, 12, 19, 12, 24, 22)[k], 0.32, 0.26 if k % 4 == 0 else 0.17, 0.45))
            for k, a in ((0, .22), (1.5, .12), (2, .17), (3.5, .12)): put(x, at(k), thud(78, 0.08, a))
            for k in (1, 3): put(x, at(k), wood(520, 0.015, 0.07))
            if b % 4 in (0, 1): [put(x, at(k), pluck(m, 0.5, 0.2, 0.5)) for m, k, l in SONG[b % 8]]
            if b % 8 in (6, 7): put(x, at(0), flute(SONG[b % 8][0][0], 1.6 * B, 0.06))
        if mode == 'end':
            put(x, at(0), pluck(r + 12, 1.6, 0.26, 0.2)); put(x, at(2), pluck(r + 19, 1.2, 0.16, 0.2)); [put(x, at(k), flute(m, l * B * 0.9, 0.085)) for m, k, l in SONG[b % 8]]
            if b % 2: put(x, at(3), brushy(0.8, 250, 1100, 0.03))
    finish(name, x, n, '56k')
tune('m-tea', 72, 'tea', 8); tune('m-road', 92, 'road'); tune('m-duel', 126, 'duel'); tune('m-end', 66, 'end', 8)
