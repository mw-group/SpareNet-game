"""Sounds and music of "Unfired", all computed: python3 make.py. Clay pots, a small ocarina, wet and dry blows."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1002); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-unfired-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def udu(m, a=1.0, d=0.18): s = t(d * 5); f = N(m) * (1 + 0.35 * np.exp(-s * 26)); return a * (np.sin(TAU * np.cumsum(f) / SR) * np.exp(-s / d) + 0.25 * band(noise(len(s)) * np.exp(-s / 0.012), 200, 2600))
def pot(m, a=1.0, d=0.09): s = t(d * 7); f = N(m); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.4 * np.sin(TAU * f * 2.41 * s) * np.exp(-s / (d * 0.5)) + 0.2 * np.sin(TAU * f * 4.2 * s) * np.exp(-s / (d * 0.2)))
def oca(m, sec, a=1.0): s = t(sec + 0.12); f = N(m) * (1 + 0.004 * np.sin(TAU * 5.2 * s) * np.clip(s * 3 - 0.5, 0, 1)); e = np.clip(s / 0.05, 0, 1) * np.where(s < sec, 1, np.exp(-(s - sec) * 30)); p = TAU * np.cumsum(f) / SR; return a * e * (np.sin(p) + 0.12 * np.sin(2 * p) + 0.05 * np.sin(3 * p) + 0.05 * band(noise(len(s)), 800, 4000))
def wet(f0, f1, d, a=1.0): return sweep(d, f0, f1, a) + np.pad(puff(200, 1400, d * 0.3, 0.5 * a), (0, SR))[:int(d * SR)]
save('tap', pot(74, 1, 0.03), 0.3); save('move', pot(81, 1, 0.02), 0.2); save('no', seq(0.3, (0, udu(48, 1, 0.05)), (0.11, udu(45, 1, 0.06))), 0.4); save('swing', cloth(0.2), 0.32)
save('soft', seq(0.35, (0, udu(43, 1, 0.07)), (0, wet(500, 180, 0.14, 0.6))), 0.52); save('firm', seq(0.3, (0, udu(50, 1, 0.06)), (0, wood(260, 0.03, 0.6))), 0.52); save('crisp', seq(0.45, (0, thud(110, 0.06, 1)), (0, pot(67, 0.7, 0.07)), (0.02, pot(79, 0.4, 0.05)), (0.05, puff(2500, 8000, 0.03, 0.4))), 0.6); save('sweet', seq(0.8, (0, pot(79, 0.8, 0.2)), (0.06, pot(86, 0.6, 0.2))), 0.46)
save('weak', seq(0.25, (0, pot(60, 1, 0.025)), (0.05, pot(58, 0.5, 0.02))), 0.34); save('block', seq(0.35, (0, pot(55, 1, 0.06)), (0, thud(140, 0.05, 0.8))), 0.5); save('ouch', seq(0.35, (0, wet(320, 140, 0.2)), (0, udu(41, 0.8, 0.06))), 0.5); save('chip', seq(0.6, (0, pot(71, 0.8, 0.03)), (0.03, puff(2500, 9000, 0.05, 0.8)), (0.12, pot(83, 0.35, 0.03)), (0.19, pot(80, 0.3, 0.03)), (0.3, pot(85, 0.2, 0.02))), 0.52)
save('shape', seq(0.4, (0, wet(240, 520, 0.18)), (0.14, wet(420, 300, 0.12, 0.7))), 0.42); save('roll', seq(0.35, (0, udu(40, 0.7, 0.05)), (0.09, udu(43, 0.6, 0.05)), (0.18, udu(40, 0.5, 0.05)), (0, cloth(0.3, 0.5))), 0.36); save('wind', sweep(0.2, 230, 420), 0.24); save('spit', seq(0.4, (0, wet(280, 760, 0.16)), (0, puff(400, 2400, 0.04, 0.6))), 0.36); save('splash', seq(0.6, (0, puff(600, 5200, 0.09)), (0.06, sweep(0.12, 900, 420, 0.3)), (0.15, sweep(0.1, 1100, 640, 0.2))), 0.42)
save('ember', seq(0.5, (0, puff(150, 1500, 0.1)), (0.04, puff(1800, 7000, 0.12, 0.35))), 0.44); save('fall', seq(0.7, (0, pot(58, 0.8, 0.06)), (0.02, puff(1500, 8000, 0.06, 0.8)), (0.09, pot(74, 0.4, 0.04)), (0.16, pot(69, 0.4, 0.04)), (0.26, pot(77, 0.25, 0.03)), (0.38, pot(72, 0.2, 0.03))), 0.55); save('crack', seq(1.0, (0, thud(90, 0.1, 1)), (0, puff(1200, 8000, 0.05, 0.9)), (0.12, puff(500, 4500, 0.3, 0.5))), 0.58); save('squeeze', seq(0.5, (0, wet(180, 340, 0.24)), (0.2, wet(300, 520, 0.18, 0.8))), 0.42)
save('press', seq(0.6, (0, thud(75, 0.1, 1)), (0.06, wood(180, 0.05, 0.7)), (0.22, pot(67, 0.5, 0.12))), 0.52); save('pot', seq(0.7, (0, pot(62, 0.9, 0.05)), (0.01, puff(1500, 9000, 0.08, 0.9)), (0.1, pot(78, 0.4, 0.04)), (0.18, pot(83, 0.3, 0.03)), (0.3, pot(80, 0.2, 0.03))), 0.55); save('got', seq(0.35, (0, udu(55, 0.8, 0.05)), (0.08, pot(74, 0.6, 0.07))), 0.42); save('print', seq(1.4, *[(i * 0.14, oca(m, 0.3, 0.6)) for i, m in enumerate((74, 78, 81, 86))]), 0.42)
save('drink', seq(0.6, *[(i * 0.15, wet(260 + i * 60, 420 + i * 70, 0.12)) for i in range(3)]), 0.36); save('fizz', seq(0.8, (0, puff(2200, 9000, 0.22)), (0, wet(700, 200, 0.2, 0.4))), 0.42); save('mill', seq(0.6, (0, thud(62, 0.12, 1)), (0, puff(200, 1200, 0.12, 0.7))), 0.52); save('toss', seq(0.35, (0, cloth(0.28)), (0, sweep(0.25, 300, 700, 0.4))), 0.38); save('catch', seq(0.3, (0, udu(52, 0.8, 0.05)), (0.03, pot(69, 0.4, 0.05))), 0.4); save('swap', seq(0.5, (0, puff(150, 900, 0.14)), (0.1, pot(62, 0.3, 0.08))), 0.32)
save('gate', seq(0.8, (0, wood(150, 0.08)), (0.12, puff(150, 900, 0.16, 0.8)), (0.36, thud(80, 0.07, 0.9))), 0.48); save('step-wet', wet(260, 170, 0.09), 0.3); save('step-dry', pot(65, 1, 0.018), 0.26); save('kiln', seq(2.6, (0, puff(80, 700, 0.9)), (0.2, puff(300, 2400, 0.7, 0.35)), *[(0.3 + i * 0.27, puff(1800, 7000, 0.02, 0.3)) for i in range(7)]), 0.46); save('ring', seq(2.0, (0, glass(988, 0.5, 0.8)), (0, pot(83, 0.5, 0.3)), (0.02, glass(1976, 0.3, 0.2))), 0.46); save('coin', pot(76, 1, 0.05), 0.3); save('page', seq(0.4, (0, cloth(0.2)), (0.12, cloth(0.18, 0.7))), 0.36)
save('done', seq(2.0, *[(i * 0.17, oca(m, 0.22 if i < 4 else 0.8, 0.6)) for i, m in enumerate((69, 74, 76, 81, 78))], *[(i * 0.34, udu(m, 0.6, 0.12)) for i, m in enumerate((38, 45, 50))]), 0.48); save('fail', seq(1.8, (0, wet(420, 120, 0.5)), (0.35, udu(38, 0.8, 0.12)), (0.7, oca(66, 0.3, 0.4)), (1.05, oca(62, 0.5, 0.4))), 0.44); save('end', seq(6.0, *[(a, oca(m, d, 0.5)) for a, m, d in ((0, 62, .6), (.7, 66, .3), (1.05, 69, .6), (1.75, 74, .8), (2.7, 73, .3), (3.05, 71, .3), (3.4, 69, .6), (4.1, 62, 1.5))], *[(i * 1.05, udu(m, 0.5, 0.2)) for i, m in enumerate((38, 45, 43, 45, 38))]), 0.46)

# D with a sharp fourth: a small march of somebody who is not sure of his feet.
TUNE = [[(74, 0, .5), (76, .5, .5), (78, 1, 1), (74, 2.5, .5), (81, 3, 1)], [(80, 0, .5), (78, .5, .5), (76, 1, 1), (73, 2.5, .5), (76, 3, 1)], [(74, 0, .5), (73, .5, .5), (71, 1, 1), (69, 2, 1), (71, 3, .5), (73, 3.5, .5)], [(74, 0, 2)], [(81, 0, .5), (80, .5, .5), (81, 1, 1), (85, 2, 1), (83, 3, 1)], [(81, 0, .5), (78, .5, .5), (76, 1, 1), (78, 2, 2)], [(74, 0, .5), (76, .5, .5), (78, 1, .5), (80, 1.5, .5), (81, 2, 1), (76, 3, 1)], [(74, 0, 2.5)]]
LOW = [38, 40, 43, 38, 45, 42, 40, 38]
def tune(name, bpm, rounds, big):
    B = 60 / bpm; n = int(8 * rounds * 4 * B * SR); x = np.zeros(n + 3 * SR)
    for b in range(8 * rounds):
        at = lambda k: (b * 4 + k) * B; q = b % 8; dn = 12 if big else 0
        for m, k, l in TUNE[q]: put(x, at(k), oca(m - dn, l * B * 0.85, 0.42 if b // 8 % 2 == 0 or big else 0.3)); (put(x, at(k), pot(m, 0.3, 0.12)) if b // 8 % 2 or big else None)
        for k, m, a in ((0, 0, .8), (1.5, 7, .45), (2, 0, .55), (3, 7, .5), *(((0.5, 12, .35), (2.5, 12, .4), (3.5, 7, .4)) if big else ())): put(x, at(k), udu(LOW[q] + m, a, 0.16))
        for k in range(8): put(x, at(k / 2), pot(86 if k % 4 else 81, 0.07 if k % 2 else 0.13, 0.02))
        if big: put(x, at(0), thud(58, 0.14, 0.6)); put(x, at(2), thud(62, 0.1, 0.4))
    finish(name, x, n, '64k')
tune('yard', 104, 2, False); tune('big', 124, 2, True)
def hearth():
    n = 26 * SR; x = np.zeros(n + 3 * SR); s = np.arange(len(x)) / SR; x += band(noise(len(x)), 90, 600) * (0.05 + 0.02 * np.sin(TAU * s / 13))
    for i in range(60): put(x, rng.random() * 25, puff(1500, 6000, 0.012, 0.12 + 0.1 * rng.random()))
    for i, (m, d) in enumerate(((62, 1.4), (66, .7), (69, 1.4), (68, .7), (66, 1.4), (62, 1.8), (61, .7), (62, 1.4), (57, 1.8), (62, 1.8))): put(x, i * 2.6, oca(m, d, 0.34)); put(x, i * 2.6 + 1.3, pot(m + 12, 0.14, 0.3))
    finish('hearth', x, n, '56k')
hearth()
