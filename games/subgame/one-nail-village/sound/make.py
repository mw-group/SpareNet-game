"""Makes every sound of The Village on One Nail from oscillators and noise: python3 sound/make.py
Clay pots, rope and plucked tongues of metal; the music sways in three like a hanging beam."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; rng = np.random.default_rng(1007); TAU = 2 * np.pi
def t(sec): return np.arange(int(sec * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def noise(n): return rng.standard_normal(n)
def write(path, x, rate=SR):
    with wave.open(str(path), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype('<i2').tobytes())
def save(name, x, peak=0.7):
    x = x.copy(); x[:40] *= np.linspace(0, 1, 40); k = min(len(x), int(0.02 * SR)); x[-k:] *= np.linspace(1, 0, k); x = band(x, 20, 9000)[::2]; write(OUT / f'{name}.wav', x / np.abs(x).max() * peak, SR // 2)
def tone(s, f, d, a=1.0, bend=0.0): return a * np.sin(TAU * np.cumsum(f * (1 + bend * np.exp(-s * 40))) / SR) * np.exp(-s / d)
def put(x, at, y): k = int(at * SR); n = min(len(y), len(x) - k); x[k:k + n] += y[:n]
def seq(sec, *notes): x = np.zeros(int(sec * SR)); [put(x, a, y) for a, y in notes]; return x
def pot(f, d=0.05, a=1.0): s = t(d * 7); return a * (tone(s, f, d, 1, 0.2) + tone(s, f * 2.32, d * 0.5, 0.5) + tone(s, f * 4.1, d * 0.2, 0.25) + 0.2 * band(noise(len(s)) * np.exp(-s / 0.005), 600, 4000))
def tongue(f, a=1.0, d=0.5): s = t(d * 4); return a * (tone(s, f, d) + tone(s, f * 2, d * 0.5, 0.2) + tone(s, f * 5.4, 0.03, 0.18) + 0.06 * band(noise(len(s)) * np.exp(-s / 0.004), 800, 5000))
def rope(sec, f0, f1, a=1.0):
    s = t(sec); f = f0 + (f1 - f0) * s / sec; ticks = np.maximum(0, np.sin(TAU * np.cumsum(f) / SR)) ** 14
    return a * band(ticks * (0.7 + 0.3 * noise(len(s))), 350, 2600) * np.sin(np.pi * s / sec) ** 0.7
def hush(sec, lo, hi, p=1.0): s = t(sec); return band(noise(len(s)) * np.sin(np.pi * (s / sec) ** p) ** 2, lo, hi)
def N(m): return 440 * 2 ** ((m - 69) / 12)

save('tap', pot(700, 0.014), 0.5); save('move', pot(980, 0.008), 0.35); save('step', seq(0.2, (0, pot(520, 0.012)), (0.08, pot(620, 0.012, 0.7))), 0.45)
save('no', seq(0.32, (0, pot(210, 0.03)), (0.11, pot(180, 0.035))), 0.5)
save('pick', seq(0.24, (0, rope(0.18, 60, 110, 2)), (0.05, pot(560, 0.02))), 0.5)
save('hang1', seq(0.5, (0, pot(430, 0.045)), (0.05, rope(0.3, 70, 40, 1.2))), 0.6); save('hang2', seq(0.6, (0, pot(290, 0.06)), (0.05, rope(0.4, 60, 30, 1.6))), 0.68); save('hang3', seq(0.8, (0, pot(170, 0.09)), (0.02, pot(340, 0.03, 0.4)), (0.06, rope(0.55, 48, 22, 2))), 0.78)
save('back', seq(0.35, (0, hush(0.2, 400, 2600)), (0.1, pot(380, 0.025, 2))), 0.45)
save('charm', seq(1.1, *[(i * 0.07, tongue(N(m), 0.6, 0.22)) for i, m in enumerate((88, 91, 95))]), 0.5); save('hello', seq(0.9, (0, tongue(N(79), 0.8, 0.2)), (0.12, tongue(N(84), 1, 0.25))), 0.55)
save('creak', rope(0.7, 26, 52), 0.5)
for i, ms in enumerate(((67, 72, 76), (72, 76, 79), (74, 71, 67), (67, 64, 60))): save(f'time{i}', seq(1.5, *[(k * 0.11, tongue(N(m), 0.8, 0.32)) for k, m in enumerate(ms)]), 0.5)
save('net', seq(1.1, (0, hush(0.4, 300, 2500, 1.5) * 1.5), (0.36, pot(150, 0.08, 1.4)), (0.4, rope(0.5, 40, 90, 1.6)), (0.62, pot(200, 0.05, 0.6))), 0.75)
save('cups', seq(0.9, *[(rng.random() * 0.55, pot(700 + rng.random() * 700, 0.03, 0.4 + rng.random() * 0.5)) for _ in range(9)]), 0.5)
save('calm', seq(0.8, (0, tongue(N(84), 0.7, 0.2)), (0.09, tongue(N(88), 0.5, 0.2))), 0.4)
s = t(2.6); save('bell', tone(s, 233, 0.9) + tone(s, 277, 0.8, 0.5) + tone(s, 466, 0.5, 0.6) + tone(s, 700, 0.3, 0.4) + tone(s, 1170, 0.12, 0.3), 0.7)
save('good', seq(2.2, *[(a, tongue(N(m), 0.7, 0.4)) for a, m in ((0, 67), (0.13, 72), (0.26, 76), (0.42, 79), (0.42, 72), (0.66, 84))]), 0.6)
def coin(f): s = t(0.3); return tone(s, f, 0.07) + tone(s, f * 1.51, 0.05, 0.5) + tone(s, f * 2.7, 0.02, 0.3)
save('coins', seq(0.7, *[(a, coin(f)) for a, f in ((0, 1500), (0.07, 1720), (0.15, 1610), (0.26, 1880))]), 0.45)
def iron(f): s = t(0.5); return tone(s, f, 0.1) + tone(s, f * 2.76, 0.07, 0.6) + tone(s, f * 5.4, 0.03, 0.4) + 0.5 * band(noise(len(s)) * np.exp(-s / 0.006), 500, 6000)
save('nail', seq(1.5, (0, iron(620)), (0.32, iron(690)), (0.64, iron(780)), (0.96, iron(880))), 0.6)
save('lit', seq(4.2, *[(i * 0.16, tongue(N(m), 0.6, 0.7)) for i, m in enumerate((48, 60, 67, 72, 76, 79, 84, 88, 91, 96))]), 0.65)

# One loop in three: a low tongue swings left and right, the tune above it hops from hook to hook.
def loop(name, bpm, tune, chords):
    beat = 60 / bpm; bars = len(tune); n = int(bars * 3 * beat * SR); x = np.zeros(n + 4 * SR)
    def at(b, y): put(x, b * beat, y)
    for b in range(bars):
        root, third, fifth = chords[b % len(chords)]
        at(b * 3, tongue(N(root), 0.55, 0.7)); at(b * 3 + 1, tongue(N(third), 0.17, 0.35)); at(b * 3 + 2.02, tongue(N(fifth), 0.17, 0.35))
        if b % 2 == 0: at(b * 3, pot(150, 0.05, 0.16))
        else: at(b * 3 + 1.5, pot(320, 0.03, 0.08)); at(b * 3 + 2, pot(270, 0.03, 0.09))
        if b % 8 == 7: at(b * 3 + 1, rope(0.9, 24, 44, 0.12))
        for p, m in tune[b]: at(b * 3 + p, tongue(N(m), 0.4 if p == 0 else 0.32, 0.5))
    x[:4 * SR] += x[n:n + 4 * SR]; x = np.roll(x[:n], int(0.06 * SR));  # The loop point lies in the fading of the last note, not on the first stroke.
    tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * 0.6)
    subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', '80k', str(OUT / f'{name}.mp3')], check=True)
C, F, G, a, d, e = (48, 64, 67), (41, 60, 65), (43, 59, 62), (45, 60, 64), (50, 65, 69), (52, 64, 67)
P1 = [[(0, 79), (2, 76)], [(0, 72), (1.5, 74), (2, 76)], [(0, 77), (2, 74)], [(0, 71)], [(0, 76), (2, 72)], [(0, 69), (1.5, 71), (2, 72)], [(0, 74), (1, 71), (2, 67)], [(0, 72)]]
P2 = [[(0, 81), (1.5, 79), (2, 77)], [(0, 79), (2, 76)], [(0, 77), (1, 76), (2, 74)], [(0, 76)], [(0, 72), (1, 74), (2, 76)], [(0, 69), (2, 72)], [(0, 71), (1.5, 72), (2, 74)], [(0, 67), (1, 71), (2, 74)]]
P3 = [[(0, 84)], [(1, 79), (2, 76)], [(0, 81)], [(1, 77), (2, 74)], [(0, 79)], [(1, 76), (2, 72)], [(0, 74), (2, 71)], [(0, 72)]]
loop('sway', 108, P1 + P2 + P1 + P3, [C, a, d, G, C, F, G, C, F, C, d, a, F, d, G, G, C, a, d, G, C, F, G, C, C, a, F, d, C, a, G, C])
