"""Makes every sound of Compass Legs from oscillators, plucked strings and noise: python3 sound/make.py
Wooden clogs on four kinds of ground, water, and a night market heard from across it: a plucked string, a bamboo flute, a hand drum."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1011); TAU = 2 * np.pi
def t(sec): return np.arange(int(sec * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def noise(n): return rng.standard_normal(n)
def write(path, x, rate=SR):
    with wave.open(str(path), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype('<i2').tobytes())
def save(name, x, peak=0.6):
    x = x.copy(); x[:30] *= np.linspace(0, 1, 30); k = min(len(x), int(0.02 * SR)); x[-k:] *= np.linspace(1, 0, k); x = band(x, 40, 9000)[::2]; write(OUT / f'{name}.wav', x / np.abs(x).max() * peak, SR // 2)
def N(m): return 440 * 2 ** ((m - 69) / 12)
def put(x, at, y): k = int(at * SR); n = min(len(y), len(x) - k); x[k:k + n] += y[:n]
def seq(sec, *notes): x = np.zeros(int(sec * SR)); [put(x, a, y) for a, y in notes]; return x
def wood(f, d=0.03, a=1.0, click=0.35): s = t(d * 8); return a * (np.sin(TAU * np.cumsum(f * (1 + 0.12 * np.exp(-s * 80))) / SR) * np.exp(-s / d) + 0.5 * np.sin(TAU * f * 2.63 * s) * np.exp(-s / (d * 0.45)) + click * band(noise(len(s)) * np.exp(-s / 0.004), 900, 7000))
def bell(m, a=1.0, d=0.5): s = t(d * 4); f = N(m); return a * (np.sin(TAU * f * s) * np.exp(-s / d) + 0.35 * np.sin(TAU * f * 2.76 * s) * np.exp(-s / (d * 0.4)) + 0.15 * np.sin(TAU * f * 5.4 * s) * np.exp(-s / (d * 0.15)))
def pluck(m, sec=1.1, a=1.0, bright=0.5):
    f = N(m); p = int(SR / f); n = int(sec * SR); buf = band(noise(p * 4), 60, 2500 + 5000 * bright)[:p]; out = np.empty(n); prev = 0.0; k = 0.996 if f < 300 else 0.993
    rows = n // p + 1; r = buf.copy(); res = []
    for _ in range(rows): res.append(r.copy()); r = k * (0.5 * r + 0.5 * np.roll(r, 1))
    out = np.concatenate(res)[:n]; s = np.arange(n) / SR; return a * (out / np.abs(out).max() * np.exp(-s * 2.2) + 0.25 * band(noise(n) * np.exp(-s / 0.004), 1500, 6000))
def flute(m, sec, a=1.0): s = t(sec + 0.1); f = N(m) * (1 - 0.03 * np.exp(-s * 30)) * (1 + 0.006 * np.sin(TAU * 5.2 * s) * np.clip((s - 0.2) * 4, 0, 1)); e = np.clip(s / 0.05, 0, 1) * np.where(s < sec, 1, np.exp(-(s - sec) * 40)); p = TAU * np.cumsum(f) / SR; return a * e * (np.sin(p) + 0.18 * np.sin(2 * p) + 0.07 * np.sin(3 * p) + 0.05 * band(noise(len(s)), 1500, 5000))
def drum(f=150, a=1.0, d=0.1): s = t(d * 5); return a * (np.sin(TAU * np.cumsum(f + f * 0.6 * np.exp(-s * 40)) / SR) * np.exp(-s / d) + 0.2 * band(noise(len(s)) * np.exp(-s / 0.008), 400, 3000))
def bubble(f0, f1, d, a=1.0): s = t(d); f = f0 * (f1 / f0) ** (s / d); return a * np.sin(TAU * np.cumsum(f) / SR) * np.sin(np.pi * s / d) ** 1.5
def voice(sec, f0, f1, fm, a=1.0):
    """A short 'ah' with two mouth shapes: a buzz through three resonances."""
    s = t(sec); f = np.interp(s / sec, [0, 0.25, 1], [f0, f0 * 1.12, f1]); p = np.cumsum(f) / SR; x = sum(np.sin(TAU * k * p) / k for k in range(1, 22)); out = np.zeros(len(s))
    for c, w, g in fm: out += g * band(x, c - w, c + w)
    return a * out * np.clip(s / 0.02, 0, 1) * np.clip((sec - s) / 0.09, 0, 1)

save('tap', wood(880, 0.014), 0.45); save('move', wood(1250, 0.008), 0.3); save('no', seq(0.32, (0, wood(210, 0.04)), (0.13, wood(170, 0.05))), 0.45)
save('step-mat', seq(0.3, (0, wood(330, 0.03, 0.8, 0.15)), (0.0, band(noise(int(0.12 * SR)) * np.exp(-t(0.12) / 0.03), 600, 5000) * 0.9)), 0.6)
save('step-plank', seq(0.5, (0, wood(290, 0.06)), (0, drum(120, 0.7, 0.05)), (0.055, wood(420, 0.03, 0.35))), 0.7); save('step-stone', seq(0.3, (0, wood(760, 0.026)), (0.004, wood(1130, 0.016, 0.6)), (0.05, wood(620, 0.018, 0.3))), 0.62)
save('step-mud', seq(0.4, (0, drum(90, 0.8, 0.05)), (0.01, band(noise(int(0.2 * SR)) * np.sin(np.pi * t(0.2) / 0.2) ** 2, 200, 1400)), (0.12, bubble(260, 520, 0.09, 0.6))), 0.6)
save('splash', seq(0.9, (0, band(noise(int(0.6 * SR)) * np.exp(-t(0.6) / 0.11), 500, 6000)), (0, drum(110, 0.9, 0.08)), (0.12, bubble(320, 900, 0.09, 0.5)), (0.23, bubble(420, 1150, 0.07, 0.4)), (0.36, bubble(500, 1300, 0.06, 0.25))), 0.65)
save('hey', voice(0.34, 235, 165, [(620, 130, 1.0), (1750, 200, 0.7), (2600, 260, 0.35)]), 0.45); save('ripple', seq(0.3, (0, bubble(520, 760, 0.12)), (0.09, bubble(640, 900, 0.1, 0.5))), 0.4)
save('stretch', bubble(170, 390, 0.42) + 0.3 * bubble(342, 782, 0.42), 0.4); save('wall', seq(0.3, (0, wood(470, 0.03)), (0.01, wood(240, 0.04, 0.7))), 0.6)
s = t(0.5); save('bug', seq(0.7, (0, wood(980, 0.02)), (0.04, np.sin(TAU * np.cumsum(230 + 160 * s) / SR) * (0.6 + 0.4 * np.sign(np.sin(TAU * 62 * s))) * np.exp(-s * 4))), 0.5)
save('ink', seq(0.4, (0, bubble(900, 380, 0.1)), (0.08, bubble(520, 1000, 0.08, 0.6))), 0.5); save('key', seq(1.0, (0, bell(91, 1, 0.16)), (0.09, bell(96, 0.9, 0.2)), (0.2, wood(300, 0.05, 1.2)), (0.34, wood(230, 0.07, 1.2))), 0.55)
save('lamp', seq(1.6, (0, wood(520, 0.03, 0.6)), (0.05, bell(79, 0.7, 0.35)), (0.16, bell(84, 0.7, 0.4)), (0.02, band(noise(int(0.4 * SR)) * np.sin(np.pi * t(0.4) / 0.4), 300, 1800) * 0.6)), 0.5)
save('rope', band(noise(SR) * np.sin(np.pi * t(1.0)) ** 2 * (0.6 + 0.4 * np.sin(TAU * 1.5 * t(1.0))), 250, 1600), 0.35); save('coins', seq(0.8, *[(a, bell(m, 1, 0.08)) for a, m in ((0, 92), (0.07, 95), (0.16, 91), (0.27, 98))]), 0.42)
save('stamp', seq(0.3, (0, drum(140, 1, 0.05)), (0, wood(260, 0.03))), 0.65); save('wring', seq(1.1, (0, bubble(300, 190, 0.35)), (0.05, band(noise(int(0.5 * SR)) * np.sin(np.pi * t(0.5) / 0.5) ** 2, 900, 4000) * 0.6), *[(0.5 + i * 0.12, bubble(600 + 70 * i, 1300, 0.05, 0.6)) for i in range(4)]), 0.5)
save('win', seq(2.0, *[(a, pluck(m, 1.0, 0.8, 0.8)) for a, m in ((0, 62), (0.14, 67), (0.28, 69), (0.42, 74), (0.7, 79))], (0.42, drum(130, 0.8)), (0.7, drum(170, 0.8)), (0.7, flute(79, 0.7, 0.35))), 0.55)
save('end', seq(5.6, *[(a, flute(m, d, 0.5)) for a, m, d in ((0, 74, 0.8), (0.9, 72, 0.4), (1.4, 69, 1.0), (2.5, 67, 0.5), (3.1, 69, 0.4), (3.6, 62, 1.5))], *[(a, pluck(m, 1.6, 0.5)) for a, m in ((0, 50), (1.4, 45), (2.5, 43), (3.6, 50), (3.75, 57), (3.9, 62))], (3.6, bell(86, 0.3, 0.7))), 0.5)

def finish(name, x, n, rate='72k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = band(x[:n], 40, 9000); tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * peak)
    subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)
# The market: 96 to the minute, sixteen bars, a lurching tune that turns on one foot; the scale is D E G A B.
B = 60 / 96; n = int(16 * 4 * B * SR); x = np.zeros(n + 3 * SR)
A1 = [(0, 74), (.75, 71), (1, 69), (2, 71), (2.75, 69), (3, 67)]; A2 = [(0, 69), (.75, 67), (1, 64), (2, 62), (3, 64), (3.5, 67)]; A3 = [(0, 69), (1, 74), (1.75, 71), (2, 69), (3, 67), (3.5, 64)]; A4 = [(0, 62), (1, 67), (1.75, 69), (2, 67)]
B1 = [(0, 79), (1, 76), (1.75, 74), (2, 76), (3, 74)]; B2 = [(0, 71), (.75, 74), (1, 71), (2, 69), (3, 71), (3.5, 69)]; TUNE = [A1, A2, A3, A4, A1, A2, A3, A4, B1, B2, B1, A2, A1, A3, A2, A4]; BASS = [43, 40, 45, 43, 43, 40, 45, 43, 48, 43, 48, 40, 43, 45, 40, 43]
for b in range(16):
    at = lambda k, y: put(x, (b * 4 + k) * B, y)
    for k, m in TUNE[b]: at(k, pluck(m, 1.0, 0.5, 0.7))
    if 8 <= b < 12: [at(k + 0.02, flute(m, 0.42, 0.13)) for k, m in TUNE[b]]
    at(0, pluck(BASS[b], 1.6, 0.6, 0.2)); at(2, pluck(BASS[b] + 7, 1.2, 0.42, 0.2)); at(0, drum(105, 0.5)); at(1.75, drum(150, 0.22)); at(2.5, drum(130, 0.3)); at(1, wood(900, 0.012, 0.16)); at(3, wood(900, 0.012, 0.16)); at(3.5, wood(1150, 0.01, 0.1))
# People far away: many short soft vowels, and something frying.
m = np.zeros(len(x))
for i in range(300): put(m, rng.uniform(0, 16 * 4 * B), voice(rng.uniform(0.12, 0.35), rng.uniform(110, 260), rng.uniform(100, 230), [(rng.uniform(350, 750), 120, 1), (rng.uniform(1000, 1900), 200, 0.35)], rng.uniform(0.1, 0.4)))
fry = band(noise(len(x)) * (0.5 + 0.5 * np.repeat(rng.uniform(0, 1, len(x) // 900 + 1), 900)[:len(x)]), 2500, 7000)
finish('market', x + 0.11 * band(m, 200, 1500) / np.abs(m).max() * 6 + 0.012 * fry, n)
n = 24 * SR; x = np.zeros(n + SR); s = np.arange(len(x)) / SR
for f, r, a, ph in ((4300, 0.62, 0.35, 0), (3650, 0.47, 0.25, 0.4), (5000, 0.8, 0.15, 0.7)): g = ((s * r + ph) % 1); x += a * np.sin(TAU * f * s) * (0.5 + 0.5 * np.sin(TAU * 38 * s)) * np.where(g < 0.55, np.sin(np.pi * np.minimum(g / 0.55, 1)) ** 0.6, 0)
x += 0.05 * band(noise(len(x)), 150, 700)
for a, q in ((3, 62), (4.5, 69), (11, 67), (12.5, 64), (13.2, 62), (19, 57), (20.5, 62)): put(x, a, pluck(q, 2.0, 0.4, 0.3))
finish('crickets', x, n, '64k', 0.4)
