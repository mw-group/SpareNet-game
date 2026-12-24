"""Makes every sound of One Spark, Wet Night from oscillators, plucked strings and noise: python3 sound/make.py
Every fuel catches fire in its own voice (resin crackles, paper goes up in one breath, charcoal hardly says a word); rain without end."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1015); TAU = 2 * np.pi
def t(sec): return np.arange(int(sec * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def noise(n): return rng.standard_normal(n)
def write(path, x, rate=SR):
    with wave.open(str(path), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype('<i2').tobytes())
def save(name, x, peak=0.6):
    x = x.copy(); x[:20] *= np.linspace(0, 1, 20); k = min(len(x), int(0.02 * SR)); x[-k:] *= np.linspace(1, 0, k); x = band(x, 40, 9500)[::2]; write(OUT / f'{name}.wav', x / np.abs(x).max() * peak, SR // 2)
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

def spits(sec, many, lo, hi, a=1.0, early=1.6): return seq(sec, *[(float(rng.random() ** early) * (sec - 0.05), puff(lo, hi, 0.003 + rng.random() * 0.004, a * (0.3 + rng.random()))) for _ in range(many)])
def flare(sec, lo, hi, a=1.0, up=0.05): s = t(sec); return a * band(noise(len(s)), lo, hi) * np.clip(s / up, 0, 1) * np.exp(-s / (sec * 0.33))
save('tap', wood(640, 0.012), 0.42); save('move', puff(1500, 6000, 0.012), 0.3); save('no', seq(0.3, (0, wood(200, 0.03)), (0.12, wood(160, 0.04))), 0.42)
s = t(0.28); save('leap', band(noise(len(s)), 500, 3400) * np.sin(np.pi * s / 0.28) ** 2 + sweep(0.28, 420, 760, 0.12), 0.4); save('roll', seq(0.5, (0, flare(0.3, 400, 3500)), (0.05, wood(260, 0.02, 0.5)), (0.17, wood(220, 0.02, 0.4))), 0.5)
save('drip', seq(0.4, (0, sweep(0.07, 700, 1500)), (0.05, glass(1250, 0.05, 0.4))), 0.45); save('hiss', seq(1.0, (0, flare(0.95, 2200, 9000, 1, 0.01)), (0, wood(300, 0.02, 0.4))), 0.5); save('cold', seq(0.8, (0, pluck(64, 0.5, 0.8, 0.5)), (0.2, pluck(63, 0.6, 0.8, 0.5))), 0.42); save('out', seq(1.6, (0, flare(1.0, 1500, 8000, 1, 0.01)), (0.35, pluck(57, 1.0, 0.45, 0.2)), (0.62, pluck(52, 0.9, 0.45, 0.2))), 0.5)
save('lit', seq(2.6, (0, flare(0.7, 300, 4000, 0.8, 0.12)), *[(0.12 + i * 0.13, pluck(m, 1.8, 0.7, 0.55)) for i, m in enumerate((60, 64, 67, 72, 76))], (0.7, glass(2093, 0.3, 0.15))), 0.55); save('chair', seq(0.7, (0, band(sweep(0.26, 190, 240) * np.sign(np.sin(TAU * 58 * t(0.26))), 150, 1800)), (0.34, wood(170, 0.04, 0.9)), (0.44, wood(150, 0.04, 0.6))), 0.42)
save('oil', seq(0.7, *[(a, sweep(0.08, f, f * 1.8, 0.9)) for a, f in ((0, 330), (0.1, 390), (0.2, 350), (0.32, 460), (0.42, 520))]), 0.4); save('seal', seq(0.7, (0, thud(110, 0.06)), (0, wood(280, 0.02)), (0.1, pluck(79, 0.5, 0.6, 0.6))), 0.55)
save('end', seq(5.0, *[(a, pluck(m, 2.4, 0.7, 0.5)) for a, m in ((0, 60), (.3, 67), (.6, 72), (.9, 76), (1.5, 74), (1.9, 72), (2.3, 69), (2.7, 67), (3.2, 72), (3.2, 64), (3.2, 48))], (2.6, brass(43, 1.4, 0.5, 2.0))), 0.5)
save('on-paper', flare(0.5, 700, 6000, 1, 0.09), 0.5); save('on-match', seq(0.6, (0, flare(0.16, 2500, 9000, 1.2, 0.004)), (0.07, flare(0.5, 500, 4500, 0.8, 0.05))), 0.5); save('on-hay', spits(0.55, 46, 2000, 9000) + flare(0.55, 900, 6000, 0.5), 0.48); save('on-chips', spits(0.5, 20, 1300, 7000) + flare(0.5, 400, 3000, 0.4), 0.5); save('on-cloth', flare(0.6, 150, 1100, 1, 0.14), 0.5); save('on-cone', seq(0.6, (0, spits(0.55, 12, 1500, 8000)), (0.03, wood(520, 0.012, 0.8)), (0.16, wood(610, 0.01, 0.6)), (0, flare(0.5, 300, 2000, 0.4))), 0.5); save('on-damp', seq(0.7, (0, flare(0.65, 2500, 7000, 0.6, 0.05)), (0, wood(150, 0.03, 0.8))), 0.42); save('on-resin', seq(0.8, (0, spits(0.75, 34, 900, 8000, 1.3, 1.2)), (0, flare(0.7, 250, 3500, 0.9, 0.04)), (0.02, wood(330, 0.02, 0.6))), 0.6); save('on-candle', seq(0.4, (0, puff(300, 1800, 0.05, 0.7)), (0.03, glass(1568, 0.05, 0.12))), 0.34); save('on-coal', seq(0.7, (0, thud(75, 0.09, 0.8)), (0.02, flare(0.6, 100, 500, 0.4, 0.2))), 0.4)
# Rain that can be laid end to end: a hiss, a patter, a gutter far away.
n = 7 * SR; k = SR; x = band(noise(n + k), 900, 7500) * 0.5 + band(noise(n + k), 200, 900) * 0.55
for _ in range(900): put(x, float(rng.random() * 7.7), puff(rng.uniform(900, 2500), rng.uniform(3500, 8000), 0.004, rng.uniform(0.15, 1.1)))
for _ in range(60): put(x, float(rng.random() * 7.7), sweep(0.05, rng.uniform(500, 900), rng.uniform(1000, 1700), 0.35))
u = np.linspace(0, 1, k); x[:k] = x[:k] * np.sqrt(u) + x[n:n + k] * np.sqrt(1 - u); x = x[:n]; x = band(x, 60, 8000)[::2]; write(OUT / 'rain.wav', x / np.abs(x).max() * 0.7, SR // 2)

def finish(name, x, n, rate='72k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR));  # The loop point lies in the fading of the last note, not on the first stroke.
    tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)
def song():
    B = 60 / 66; bars = 16; n = int(bars * 3 * B * SR); x = np.zeros(n + 4 * SR); ch = [(45, 57, 60, 64), (41, 57, 60, 65), (48, 55, 60, 64), (43, 55, 59, 62), (45, 57, 60, 64), (38, 57, 62, 65), (40, 56, 59, 64), (40, 56, 59, 62)]
    top = [(76, 0, 2), (72, 1.5, 1), (77, 0, 2), (76, 0, 1), (74, 1, 1), (72, 2, 1), (71, 0, 3), (69, 0, 1), (72, 1, 2), (74, 0, 2), (72, 2, 1), (71, 0, 3), (68, 1, 2)]; at = [0, 0, 1, 2, 2, 2, 3, 4, 4, 5, 5, 6, 7]
    for b in range(bars):
        r, *tri = ch[b % 8]; put(x, b * 3 * B, pluck(r, 2.6, 0.8, 0.12))
        for i, m in enumerate((tri[0], tri[1], tri[2], tri[1], tri[2])): put(x, (b * 3 + 0.5 + i * 0.5) * B, pluck(m, 1.5, 0.3, 0.2))
        if b >= 0:
            for (m, q, l), h in zip(top, at):
                if h == b % 8 and not (b < 8 and h % 2): put(x, (b * 3 + q) * B, pluck(m, 2.2, 0.5, 0.45))
    finish('night', x, n)
song()
