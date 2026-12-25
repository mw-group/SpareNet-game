"""Sounds and music of "Rope and Mule", all computed: python3 make.py. A plucked rope, wooden hoofs, stone, a thin mountain flute and mule bells."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1004); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-rope-and-mule-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def rope(m, a=1.0, d=0.16, up=0.0): s = t(d * 6); f = N(m) * (1 + up * np.clip(s / 0.08, 0, 1)) * (1 + 0.05 * np.exp(-s * 60)); p = TAU * np.cumsum(f) / SR; return a * (np.sin(p) + 0.5 * np.sin(2 * p) * np.exp(-s / (d * 0.5)) + 0.25 * np.sin(3 * p) * np.exp(-s / (d * 0.3))) * np.exp(-s / d) + a * 0.3 * np.pad(puff(1200, 6000, 0.006), (0, 6 * SR))[:len(s)]
def rub(d, lo=300, hi=2600, a=1.0): return cloth(d, 0.0) + a * band(noise(int(d * SR)), lo, hi) * np.sin(np.pi * t(d) / d)[:int(d * SR)] * (0.6 + 0.4 * np.sin(TAU * 34 * t(d))[:int(d * SR)])
def stone(f=300, a=1.0, d=0.03): return a * wood(f, d, 0.7) + 0
def rock(a=1.0): return seq(0.5, (0, thud(85, 0.08, a)), (0, wood(210, 0.03, 0.6 * a)), (0.03, puff(700, 5000, 0.03, 0.6 * a)))
def flute(m, sec, a=1.0): s = t(sec + 0.16); f = N(m) * (1 + 0.006 * np.sin(TAU * 5 * s) * np.clip(s * 3 - 0.6, 0, 1)); e = np.clip(s / 0.06, 0, 1) * np.where(s < sec, 1, np.exp(-(s - sec) * 22)); p = TAU * np.cumsum(f) / SR; return a * e * (np.sin(p) + 0.2 * np.sin(2 * p) + 0.07 * np.sin(3 * p) + 0.1 * band(noise(len(s)), 1200, 6000))
def ding(m, a=1.0, d=0.22): return metal(N(m), d, a)
def snort(a=1.0): return seq(0.6, (0, a * band(noise(int(0.2 * SR)), 180, 1500) * np.sin(np.pi * t(0.2) / 0.2)[:int(0.2 * SR)] * (0.5 + 0.5 * np.sin(TAU * 26 * t(0.2))[:int(0.2 * SR)])), (0.2, voice(0.26, 210, 150, [(500, 200, 1.0), (1100, 300, 0.5)], 0.7 * a)))
save('tap', stone(640), 0.3); save('move', stone(900, 1, 0.012), 0.2); save('no', seq(0.32, (0, rope(45, 1, 0.05)), (0.12, rope(42, 1, 0.06))), 0.4); save('step', puff(300, 2400, 0.02), 0.2); save('hoof', stone(420, 1, 0.014), 0.24)
save('taut', seq(0.8, (0, rope(57, 1, 0.16, 0.12)), (0, rope(64, 0.5, 0.12, 0.12))), 0.48); save('slack', rub(0.22), 0.26); save('trip', seq(0.7, (0, rope(50, 0.9, 0.1)), (0.05, rock(1))), 0.6); save('turn', seq(0.35, (0, rub(0.12, 500, 3000, 0.6)), (0.05, rope(62, 0.8, 0.06))), 0.42); save('swing', seq(0.9, (0, sweep(0.26, 260, 800, 0.5)), (0, cloth(0.3, 0.9)), (0.24, rock(1))), 0.6)
save('sling', seq(1.0, (0, rope(43, 1, 0.22, 0.3)), (0.04, sweep(0.2, 900, 240, 0.4)), (0.14, rock(0.9))), 0.62); save('hang', seq(0.8, (0, rub(0.2)), (0.1, rope(60, 0.8, 0.14)), (0.3, stone(260, 0.6))), 0.46); save('sweep', seq(0.35, (0, cloth(0.16)), (0.03, stone(300, 0.8))), 0.42); save('jerk', seq(0.4, (0, rope(52, 1, 0.08)), (0, thud(120, 0.05, 0.7))), 0.5); save('kick', seq(0.45, (0, stone(330, 1)), (0.02, rock(0.8))), 0.55); save('post', seq(0.8, (0, wood(170, 0.09, 1)), (0.01, rock(0.9)), (0.12, wood(150, 0.06, 0.4))), 0.62)
save('yield', seq(1.0, (0, thud(75, 0.1, 0.6)), (0.05, ding(79, 0.6)), (0.2, ding(84, 0.5))), 0.42); save('fall', seq(0.8, (0, rock(1)), *[(0.08 + i * 0.07, stone(500 + i * 90, 0.35, 0.012)) for i in range(5)]), 0.52); save('ouch', seq(0.35, (0, thud(150, 0.05, 1)), (0, cloth(0.1, 0.7))), 0.48); save('down', seq(0.9, (0, thud(70, 0.12, 1)), (0.1, rope(45, 0.7, 0.2)), (0.3, rope(40, 0.5, 0.2))), 0.5); save('up', seq(0.8, (0, rope(57, 0.8, 0.1)), (0.1, rope(62, 0.8, 0.1)), (0.2, rope(69, 0.8, 0.18))), 0.46)
save('pull', seq(0.35, (0, rub(0.1, 500, 3000)), (0.03, rope(55, 0.9, 0.07))), 0.42); save('miss', rub(0.16, 400, 2200), 0.24); save('loop', seq(0.4, (0, sweep(0.18, 420, 900, 0.5)), (0, cloth(0.2)), (0.2, rope(64, 0.6, 0.06))), 0.42); save('dig', seq(0.25, (0, puff(200, 1800, 0.04)), (0, thud(100, 0.04, 0.6))), 0.34); save('stay', seq(0.3, (0, stone(420, 0.8)), (0.09, stone(360, 0.8))), 0.36); save('come', seq(0.6, (0, sweep(0.12, 1300, 1800, 0.4)), (0.15, sweep(0.16, 1500, 2300, 0.4))), 0.26); save('balk', snort(), 0.4)
save('wind', sweep(0.22, 190, 330), 0.24); save('slam', seq(1.1, (0, thud(52, 0.2, 1)), (0, puff(120, 1500, 0.12, 0.9)), (0.12, stone(300, 0.3)), (0.2, stone(420, 0.2))), 0.6); save('hop', sweep(0.2, 240, 520), 0.26); save('rumble', seq(1.8, (0, 0.8 * band(noise(int(1.7 * SR)), 30, 220) * np.sin(np.pi * t(1.7) / 1.7)[:int(1.7 * SR)])), 0.44); save('snow', seq(2.4, (0, band(noise(int(2.3 * SR)), 200, 3200) * np.sin(np.pi * t(2.3) / 2.3)[:int(2.3 * SR)] ** 1.4)), 0.42); save('gust', seq(1.6, (0, band(noise(int(1.5 * SR)), 350, 1500) * np.sin(np.pi * t(1.5) / 1.5)[:int(1.5 * SR)] ** 1.6)), 0.36)
save('lamp', seq(1.0, (0, puff(900, 5000, 0.05, 0.5)), (0.06, ding(76, 0.6, 0.3)), (0.12, ding(83, 0.35, 0.3))), 0.4); save('tug', seq(0.4, (0, rub(0.14)), (0.05, rope(48, 1, 0.1, 0.08))), 0.48); save('open', seq(1.0, (0, rub(0.4, 80, 700)), (0.36, thud(70, 0.12, 1))), 0.46); save('bridge', seq(2.4, *[(i * 0.1, wood(300 + i * 26, 0.05, 0.8)) for i in range(9)], (0.95, rope(57, 0.7, 0.3, 0.08)), (1.1, ding(74, 0.4, 0.4)), (1.25, ding(81, 0.35, 0.4))), 0.5); save('leap', seq(0.6, (0, sweep(0.45, 260, 640, 0.6)), (0, cloth(0.3, 0.5))), 0.34); save('slip', rub(0.4, 1400, 6000), 0.24)
save('end', seq(0.8, *[(i * 0.08, rope(m, 0.7, 0.12)) for i, m in enumerate((64, 69, 73, 76))]), 0.44); save('untied', seq(1.6, (0, rub(0.5)), (0.45, rope(50, 0.8, 0.4, -0.1)), (0.7, thud(60, 0.12, 0.6))), 0.48); save('coin', stone(760, 1, 0.02), 0.28); save('bell', seq(0.9, (0, ding(81, 0.8)), (0.13, ding(81, 0.4))), 0.32); save('page', rub(0.24, 800, 5000), 0.3)
save('done', seq(2.6, *[(i * 0.2, flute(m, 0.2 if i < 4 else 0.9, 0.6)) for i, m in enumerate((69, 71, 74, 76, 81))], *[(i * 0.4, rope(m, 0.6, 0.16)) for i, m in enumerate((45, 52, 57))], (0.9, ding(81, 0.3, 0.4))), 0.48); save('fail', seq(2.0, (0, rope(50, 0.9, 0.3, -0.15)), (0.5, flute(66, 0.4, 0.4)), (0.95, flute(62, 0.7, 0.4))), 0.42); save('final', seq(6.4, *[(a, flute(m, d, 0.5)) for a, m, d in ((0, 69, .7), (.8, 74, .4), (1.25, 76, .7), (2.1, 81, .9), (3.2, 78, .4), (3.65, 76, .4), (4.1, 74, 1.5))], *[(i * 0.8, rope(m, 0.4, 0.3)) for i, m in enumerate((50, 57, 54, 57, 52, 57, 50))], (4.2, ding(74, 0.25, 0.7))), 0.46)

# Five notes only, D E F# A B: a walking song with hoofs under it.
TUNE = [[(74, 0, 1), (76, 1, .5), (78, 1.5, 1), (81, 2.5, 1.5)], [(83, 0, .5), (81, .5, .5), (78, 1, 1), (76, 2, 2)], [(74, 0, 1), (76, 1, .5), (78, 1.5, .5), (76, 2, .5), (74, 2.5, .5), (71, 3, 1)], [(69, 0, 3)], [(81, 0, 1), (83, 1, .5), (86, 1.5, 1), (83, 2.5, 1.5)], [(81, 0, .5), (83, .5, .5), (81, 1, .5), (78, 1.5, .5), (76, 2, 2)], [(74, 0, .5), (76, .5, .5), (78, 1, 1), (81, 2, 1), (76, 3, 1)], [(74, 0, 3)]]
LOW = [38, 43, 38, 45, 43, 38, 40, 38]
def tune(name, bpm, rounds, big):
    B = 60 / bpm; n = int(8 * rounds * 4 * B * SR); x = np.zeros(n + 3 * SR)
    for b in range(8 * rounds):
        at = lambda k: (b * 4 + k) * B; q = b % 8; quiet = b // 8 % 2 and not big
        for m, k, l in TUNE[q]: (put(x, at(k), flute(m - (12 if big else 0), l * B * 0.88, 0.36)) if not quiet else put(x, at(k), rope(m - 12, 0.5, 0.2)))
        for k, m, a in ((0, 0, .8), (1, 12, .4), (1.5, 7, .4), (2, 0, .6), (3, 12, .4), *(((0.5, 0, .5), (2.5, 0, .5), (3.5, 7, .5)) if big else ())): put(x, at(k), rope(LOW[q] + m, a, 0.2))
        for k in range(4): put(x, at(k), stone(420, 0.2, 0.014)); put(x, at(k + 0.32), stone(360, 0.13, 0.012))
        if b % 2: put(x, at(2), ding(86, 0.05, 0.3))
        if big: put(x, at(0), thud(56, 0.16, 0.7)); put(x, at(2), thud(60, 0.12, 0.5)); put(x, at(3.5), thud(70, 0.08, 0.35))
    finish(name, x, n, '64k')
tune('path', 96, 2, False); tune('big', 126, 2, True)
def hut():
    n = 28 * SR; x = np.zeros(n + 3 * SR); s = np.arange(len(x)) / SR; x += band(noise(len(x)), 200, 900) * (0.03 + 0.02 * np.sin(TAU * s / 14))
    for i, (m, d) in enumerate(((69, 1.6), (74, .8), (76, 1.6), (74, .8), (71, 1.8), (69, 1.2), (66, 1.2), (64, 1.8), (66, .8), (62, 2))): put(x, i * 2.8, flute(m, d, 0.26)); put(x, i * 2.8, rope((50, 45, 43, 50, 47)[i % 5], 0.3, 0.5)); put(x, i * 2.8 + 1.4, rope((57, 52, 50, 57, 54)[i % 5], 0.2, 0.4)); put(x, i * 2.8 + 2.1, ding(86, 0.03, 0.4))
    finish('hut', x, n, '56k')
hut()
