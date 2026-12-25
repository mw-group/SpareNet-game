"""Makes every sound of Knives on Credit from plucked strings, wood, metal and noise: python3 sound/make.py
A throw is light, for it has not hurt anybody yet; the bill is the heavy, round sound, and it rises with every debtor on it."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1001); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-knives-on-credit-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def koto(m, sec=0.9, a=1.0): return pluck(m, sec, a, 0.45) + np.pad(wood(N(m) * 2, 0.01, 0.12 * a, 0.2), (0, max(0, int(sec * SR))))[:int(sec * SR)]
save('tap', wood(620, 0.014), 0.3); save('move', wood(900, 0.008), 0.2); save('no', seq(0.3, (0, wood(210, 0.03)), (0.11, wood(170, 0.035))), 0.36); save('throw', seq(0.25, (0, puff(1800, 7000, 0.03)), (0.01, metal(2300, 0.04, 0.2))), 0.32); save('stick', wood(480, 0.02), 0.34); save('flip', seq(0.24, (0, cloth(0.12)), (0.07, wood(760, 0.01, 0.5))), 0.38); save('dodge', cloth(0.24), 0.34)
save('bead', seq(0.16, (0, wood(1500, 0.01)), (0.05, wood(1750, 0.01, 0.8))), 0.34); save('bill', seq(1.0, (0, thud(88, 0.13, 1.1)), (0, wood(330, 0.05)), (0.02, koto(62, 0.9, 0.5)), (0.04, koto(69, 0.9, 0.45)), (0.05, metal(1200, 0.16, 0.18))), 0.58); save('home', seq(0.4, (0, metal(1900, 0.07, 0.4)), (0.09, metal(2150, 0.08, 0.4)), (0.02, cloth(0.2, 0.5))), 0.3)
save('late', seq(0.6, (0, metal(700, 0.09, 0.5)), (0.1, wood(180, 0.05)), (0.22, metal(560, 0.08, 0.3))), 0.42); save('pick', seq(0.3, (0, metal(1500, 0.06, 0.5)), (0.05, koto(74, 0.25, 0.4))), 0.36); save('ouch', seq(0.4, (0, thud(140, 0.06)), (0, puff(500, 3000, 0.03, 0.6))), 0.5); save('wind', sweep(0.2, 260, 480), 0.26)
save('spit', seq(0.4, (0, sweep(0.18, 300, 700, 0.6)), (0, puff(400, 2400, 0.04))), 0.36); save('splash', seq(0.6, (0, puff(700, 6000, 0.08)), (0.05, sweep(0.12, 900, 400, 0.3)), (0.13, sweep(0.1, 1100, 600, 0.2))), 0.4); save('seg', seq(1.2, (0, thud(66, 0.2, 1.2)), (0, metal(420, 0.3, 0.3)), (0.12, metal(900, 0.1, 0.25)), (0.22, metal(1100, 0.1, 0.2)), (0.34, metal(780, 0.12, 0.2))), 0.58); save('rub', seq(0.7, (0, puff(300, 2600, 0.09)), (0.18, puff(300, 2600, 0.09)), (0.38, metal(700, 0.1, 0.4))), 0.44)
save('ring', seq(2.0, (0, metal(1320, 0.45, 0.6)), (0.12, metal(1330, 0.4, 0.4))), 0.46); save('forgive', seq(0.9, (0, cloth(0.3)), (0.1, koto(67, 0.7, 0.6)), (0.24, koto(74, 0.6, 0.6))), 0.42); save('tear', seq(0.9, (0, puff(1500, 9000, 0.12)), (0.2, puff(1200, 9000, 0.16)), (0.5, koto(50, 0.4, 0.7))), 0.5); save('tea', seq(1.0, (0, sweep(0.3, 500, 800, 0.2)), (0.1, glass(900, 0.05, 0.5)), (0.3, koto(69, 0.7, 0.6)), (0.42, koto(74, 0.55, 0.6))), 0.4)
save('gate', seq(0.6, (0, wood(280, 0.05)), (0.16, wood(330, 0.05))), 0.42); save('coin', seq(0.3, (0, metal(2100, 0.06, 0.5)), (0.06, metal(2500, 0.07, 0.5))), 0.32); save('stamp', seq(0.4, (0, thud(120, 0.06)), (0, wood(300, 0.03, 0.7))), 0.52); save('page', seq(0.4, (0, cloth(0.2)), (0.12, cloth(0.18, 0.7))), 0.38)
save('done', seq(2.2, *[(i * 0.16, koto(m, 1.5, 0.6)) for i, m in enumerate((62, 67, 69, 74, 79))], (0.8, thud(80, 0.12, 0.5))), 0.5); save('fail', seq(1.8, *[(i * 0.3, koto(m, 1.2, 0.6)) for i, m in enumerate((69, 67, 62))]), 0.42); save('end', seq(6.0, *[(a, koto(m, 2.0, 0.55)) for a, m in ((0, 62), (.5, 67), (1, 69), (1.5, 74), (2.4, 72), (2.9, 69), (3.4, 67), (4.0, 62), (4.0, 50))]), 0.46)

# D, E flat, G, A, C: the tune of a pedlar who is in no hurry.
TUNE = [[(74, 0, 1), (72, 1, 1), (69, 2, 2)], [(67, 0, 1), (69, 1, .5), (72, 1.5, .5), (69, 2, 2)], [(67, 0, 1.5), (63, 1.5, .5), (62, 2, 2)], [(62, 0, 1), (63, 1, 1), (67, 2, 2)], [(69, 0, 1), (72, 1, 1), (74, 2, 1), (75, 3, 1)], [(74, 0, 1.5), (72, 1.5, .5), (69, 2, 2)], [(67, 0, 1), (69, 1, 1), (67, 2, .5), (63, 2.5, .5), (62, 3, 1)], [(62, 0, 3)]]
LOW = [50, 50, 43, 43, 45, 50, 43, 50]
def tune(name, bpm, rounds, busy):
    B = 60 / bpm; n = int(8 * rounds * 4 * B * SR); x = np.zeros(n + 3 * SR)
    for b in range(8 * rounds):
        at = lambda k: (b * 4 + k) * B; q = b % 8; up = 12 if (b // 8) % 2 and busy else 0
        for m, k, l in TUNE[q]: put(x, at(k), koto(m, min(1.6, l * B + 0.5), 0.5)); (put(x, at(k), koto(m + up, 0.7, 0.16)) if up else None)
        put(x, at(0), koto(LOW[q], 1.4, 0.45)); put(x, at(2), koto(LOW[q] + 7, 1.0, 0.25))
        if busy:
            for k in range(8): put(x, at(k / 2), wood(700 if k % 4 else 420, 0.012, 0.16 if k % 2 else 0.26))
            put(x, at(0), thud(70, 0.09, 0.5)); put(x, at(1.5), thud(74, 0.06, 0.3)); put(x, at(3), thud(70, 0.07, 0.38))
        else: put(x, at(1), wood(540, 0.014, 0.12)); put(x, at(3), wood(540, 0.014, 0.12))
    finish(name, x, n, '64k')
tune('road', 92, 2, False); tune('last', 126, 2, True)
def stall():
    n = 24 * SR; x = np.zeros(n + 3 * SR); w = band(noise(len(x)), 150, 900); s = np.arange(len(x)) / SR; x += w * (0.03 + 0.02 * np.sin(TAU * s / 12))
    for i, m in enumerate((62, 67, 69, 72, 69, 67, 63, 62, 57, 62, 67, 62)): put(x, i * 2.0, koto(m, 2.6, 0.5)); put(x, i * 2.0 + 1.0, koto(m - 12, 1.8, 0.16))
    finish('stall', x, n, '56k')
stall()
