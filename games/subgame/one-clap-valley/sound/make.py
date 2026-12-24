"""Makes every sound of One Clap Valley from oscillators and noise: python3 sound/make.py
Three voices that stay apart when they ring together: the jar low and round, the bamboo high and dry, the bell thin and long."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; rng = np.random.default_rng(612); TAU = 2 * np.pi
def t(sec): return np.arange(int(sec * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def noise(n): return rng.standard_normal(n)
def save(name, x, peak=0.8):
    n = min(len(x), int(0.004 * SR)); x = x.copy(); x[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR)); x = x / np.abs(x).max() * peak
    with wave.open(str(OUT / f'{name}.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
def tone(s, f, d, a=1.0, bend=0.0): return a * np.sin(TAU * np.cumsum(f * (1 + bend * np.exp(-s * 40))) / SR) * np.exp(-s / d)
# Two dry palms, a breath of valley behind them.
s = t(0.42); x = np.zeros(len(s))
for at, g in ((0, 1.0), (0.011, 0.7), (0.019, 0.45)): k = int(at * SR); x[k:] += g * noise(len(s) - k) * np.exp(-s[:len(s) - k] / 0.009)
x = band(x, 700, 5200) + 0.07 * band(noise(len(s)) * np.exp(-s / 0.11), 400, 2600); save('clap', x, 0.85)
s = t(0.75); x = tone(s, 131, 0.20, 1, 0.35) + tone(s, 262, 0.10, 0.28) + tone(s, 391, 0.05, 0.12) + 0.10 * band(noise(len(s)) * np.exp(-s / 0.012), 200, 1400); x *= 1 - np.exp(-s / 0.0012); save('D', x, 0.9)
s = t(0.30); x = tone(s, 1175, 0.032, 1, 0.05) + tone(s, 1860, 0.018, 0.5) + tone(s, 587, 0.03, 0.35) + 0.25 * band(noise(len(s)) * np.exp(-s / 0.004), 1200, 7000); save('B', x, 0.7)
s = t(1.7); x = sum(tone(s, 2093 * r, d, a) for r, d, a in ((1, 0.55, 1), (1.003, 0.5, 0.5), (2.01, 0.3, 0.32), (2.98, 0.16, 0.18), (4.2, 0.08, 0.1))); x *= 1 - np.exp(-s / 0.001); save('L', x, 0.5)
s = t(0.12); save('pick', band(noise(len(s)) * np.exp(-s / 0.02), 900, 3800) + tone(s, 520, 0.02, 0.4, -0.3), 0.5)
s = t(0.18); save('drop', tone(s, 190, 0.035, 1, 0.5) + 0.25 * band(noise(len(s)) * np.exp(-s / 0.015), 300, 2400), 0.7)
s = t(0.2); save('back', band(noise(len(s)) * np.sin(np.pi * s / 0.2) ** 2, 500, 2600), 0.4)
s = t(0.22); x = np.zeros(len(s))
for at in (0, 0.05): k = int(at * SR); x[k:] += tone(s[:len(s) - k], 330 + at * 900, 0.02) + 0.3 * band(noise(len(s) - k) * np.exp(-s[:len(s) - k] / 0.01), 500, 3000)
save('turn', x, 0.6)
s = t(0.4); x = np.zeros(len(s))
for at, f in ((0, 1450), (0.055, 1720), (0.12, 1590)): k = int(at * SR); u = s[:len(s) - k]; x[k:] += tone(u, f, 0.02) + tone(u, f * 1.7, 0.012, 0.4)
save('coin', x, 0.6)
s = t(0.07); save('tap', tone(s, 760, 0.012) + 0.2 * band(noise(len(s)) * np.exp(-s / 0.006), 800, 4000), 0.5)
s = t(0.05); save('move', tone(s, 980, 0.008), 0.35)
s = t(0.22); save('no', tone(s, 210, 0.05) + tone(s, 198, 0.06, 0.7), 0.5)
# Wind: slow swells of soft noise, the end runs into the beginning.
n = 26 * SR; u = np.arange(n) / n; a = np.fft.rfft(noise(n)); q = np.fft.rfftfreq(n, 1 / SR); low = np.fft.irfft(a / np.maximum(q, 60) ** 0.9 / (1 + (q / 900) ** 4), n)
hi = np.fft.irfft(np.fft.rfft(noise(n)) * (q > 900) / np.maximum(q, 900) / (1 + (q / 3000) ** 4), n); swell = 0.5 + 0.22 * np.sin(TAU * 2 * u) + 0.16 * np.sin(TAU * 3 * u + 1) + 0.1 * np.sin(TAU * 7 * u + 2)
x = low / low.std() * swell + 0.35 * hi / hi.std() * np.clip(swell - 0.35, 0, 1); x = x / np.abs(x).max() * 0.6
with wave.open('/tmp/p10-wind.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/p10-wind.wav', '-b:a', '64k', str(OUT / 'wind.mp3')], check=True)
