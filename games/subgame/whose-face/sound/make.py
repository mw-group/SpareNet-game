"""Makes every sound of Whose Face Today from oscillators and noise: python3 sound/make.py
Wood on wood, a wooden mask that clacks, and four voices: the ox low, the crow rough, the ape quick, the otter wet."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; rng = np.random.default_rng(1003); TAU = 2 * np.pi
def t(sec): return np.arange(int(sec * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); return np.fft.irfft(f, len(x))
def noise(n): return rng.standard_normal(n)
def write(path, x, rate=SR):
    with wave.open(str(path), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((x * 32767).astype('<i2').tobytes())
def save(name, x, peak=0.7):
    x = x.copy(); x[:40] *= np.linspace(0, 1, 40); k = min(len(x), int(0.02 * SR)); x[-k:] *= np.linspace(1, 0, k); x = band(x, 20, 9500)[::2]; write(OUT / f'{name}.wav', x / np.abs(x).max() * peak * 0.6, SR // 2)
def tone(s, f, d, a=1.0, bend=0.0): return a * np.sin(TAU * np.cumsum(f * (1 + bend * np.exp(-s * 40))) / SR) * np.exp(-s / d)
def glide(s, f0, f1, shape=1.0): return TAU * np.cumsum(f0 + (f1 - f0) * (s / s[-1]) ** shape) / SR
def put(x, at, y): k = int(at * SR); n = min(len(y), len(x) - k); x[k:k + n] += y[:n]
def knock(f, d=0.03, a=1.0): s = t(d * 7); return a * (tone(s, f, d, 1, 0.12) + tone(s, f * 2.7, d * 0.45, 0.5) + 0.25 * band(noise(len(s)) * np.exp(-s / 0.004), 900, 6000))
def hush(sec, lo, hi, p=1.0): s = t(sec); return band(noise(len(s)) * np.sin(np.pi * (s / sec) ** p) ** 2, lo, hi)
def voice(sec, f0, f1, rough, forms, shape=1.0):
    s = t(sec); p = glide(s, f0, f1, shape); x = sum(np.sin(p * k + rng.random() * 6) / k for k in range(1, 26)) * (1 + rough * np.sin(TAU * 47 * s) * 0.8) + rough * 0.4 * noise(len(s))
    return sum(a * band(x, f * 0.75, f * 1.3) for f, a in forms) * np.sin(np.pi * np.minimum(1, s / sec)) ** 0.6

save('tap', knock(620, 0.012), 0.5); save('move', knock(900, 0.007), 0.35)
s = t(0.24); save('no', tone(s, 196, 0.06) + tone(s, 185, 0.06, 0.8), 0.5)
x = np.zeros(int(0.7 * SR)); [put(x, a, knock(f, 0.03)) for a, f in ((0, 520), (0.09, 660), (0.18, 780), (0.3, 1040))]; save('buy', x, 0.65)
save('hit', np.concatenate([knock(240, 0.035) , np.zeros(400)]) + 0, 0.75)
s = t(0.24); save('ouch', tone(s, 130, 0.05, 1, 0.8) + 0.4 * band(noise(len(s)) * np.exp(-s / 0.02), 200, 1500), 0.75)
x = np.zeros(int(0.6 * SR)); [put(x, a, knock(f, 0.025, g)) for a, f, g in ((0, 700, 1), (0.16, 560, 0.7), (0.26, 610, 0.5), (0.33, 590, 0.3))]; save('mask', x, 0.65)
x = np.zeros(int(0.7 * SR)); [put(x, a, knock(f, 0.05, g)) for a, f, g in ((0, 330, 1), (0.17, 260, 0.9), (0.36, 196, 0.8))]; save('lost', x, 0.6)
x = np.zeros(int(0.22 * SR)); [put(x, a, knock(f, 0.014)) for a, f in ((0, 1250), (0.05, 1560))]; save('cone', x, 0.5)
x = np.zeros(int(0.4 * SR)); put(x, 0, hush(0.16, 700, 4000)); put(x, 0.1, knock(430, 0.03, 3)); save('off', x, 0.6)
def on(v): x = np.zeros(int(0.75 * SR)); put(x, 0, knock(480, 0.03, 0.9)); v = v / np.abs(v).max() * 0.8; put(x, 0.07, v); return x
save('on-ox', on(voice(0.6, 120, 84, 0.1, ((260, 1), (620, 0.5)))), 0.7)
save('on-crow', on(voice(0.32, 560, 420, 0.9, ((1100, 1), (2300, 0.8)))), 0.6)
save('on-ape', on(np.concatenate([voice(0.13, 330, 620, 0.1, ((700, 1), (1500, 0.5))), voice(0.2, 420, 760, 0.1, ((800, 1), (1700, 0.5)))])), 0.6)
save('on-otter', on(np.concatenate([voice(0.1, 900, 1500, 0, ((1300, 1), (2600, 0.4))), voice(0.17, 1100, 1700, 0, ((1500, 1), (2800, 0.4)))])), 0.55)
def bell(f, d=0.35, a=1): s = t(d * 4); return a * (tone(s, f, d) + tone(s, f * 3.0, d * 0.3, 0.25) + tone(s, f * 5.9, d * 0.08, 0.12))
x = np.zeros(int(1.6 * SR)); [put(x, a, bell(f)) for a, f in ((0, 523), (0.11, 659), (0.22, 784), (0.36, 1047))]; save('got', x, 0.65)
s = t(0.5); save('miss', np.sin(glide(s, 520, 230)) * np.exp(-s / 0.22) + 0.3 * np.sin(glide(s, 530, 226)) * np.exp(-s / 0.2), 0.5)
s = t(0.5); save('stuck', np.sin(glide(s, 150, 420, 2) + 3 * np.sin(TAU * 21 * s)) * np.sin(np.pi * s / 0.5) ** 0.5, 0.32)
x = np.zeros(int(0.6 * SR)); put(x, 0, hush(0.25, 300, 2200)); put(x, 0.16, knock(392, 0.05, 2)); put(x, 0.28, knock(523, 0.05, 2)); save('come', x, 0.55)
s = t(0.8); save('act-ox', tone(s, 62, 0.22, 1, 1.2) + 0.7 * band(noise(len(s)) * np.exp(-s / 0.13), 60, 700), 0.9)
save('act-crow', hush(0.34, 600, 3800, 0.6) * (1 + 0.8 * np.sin(TAU * 13 * t(0.34))), 0.6)
x = np.zeros(int(0.42 * SR)); [put(x, a, knock(f, 0.02)) for a, f in ((0, 560), (0.07, 640), (0.14, 720))]; put(x, 0, hush(0.3, 500, 2500) * 2); save('act-ape', x, 0.6)
s = t(0.55); save('act-otter', band(noise(len(s)) * np.exp(-s / 0.14), 300, 3200) + 0.8 * sum(np.sin(glide(s, f, f * 2.2)) * np.exp(-((s - a) / 0.03) ** 2) for a, f in ((0.08, 420), (0.16, 560), (0.27, 480), (0.36, 700))), 0.65)
save('swing', hush(0.2, 500, 3000, 0.7), 0.5); save('throw', hush(0.16, 900, 5000, 0.6), 0.4)
x = np.zeros(int(1.4 * SR)); put(x, 0, hush(0.5, 120, 900) * 1.4); put(x, 0.4, knock(170, 0.07, 1.2)); [put(x, 0.45 + a, bell(f, 0.2, 0.6)) for a, f in ((0, 587), (0.1, 784), (0.2, 880))]; save('open', x, 0.65)
x = np.zeros(int(0.7 * SR)); [put(x, a, hush(0.12, 200, 1600)) for a in (0, 0.2, 0.4)]; save('gate', x, 0.4)
s = t(1.1); save('down', np.sin(glide(s, 330, 98, 0.7)) * np.exp(-s / 0.5) + 0.5 * tone(s, 98, 0.3), 0.6)
s = t(0.6); save('steal', np.sin(glide(s, 300, 1300, 2)) * np.sin(np.pi * s / 0.6), 0.45)
x = np.zeros(int(1.2 * SR)); put(x, 0, band(noise(int(1.1 * SR)) * np.exp(-t(1.1)[:int(1.1 * SR)] / 0.25), 90, 1600) * 1.5); [put(x, rng.random() * 0.5, knock(200 + rng.random() * 300, 0.04, 1.2)) for _ in range(9)]; save('crash', x, 0.85)
save('flood', hush(2.6, 90, 1100, 0.7), 0.75)
x = np.zeros(int(2.0 * SR)); [put(x, rng.random() * 1.2, voice(0.3 + rng.random() * 0.3, f := 150 + rng.random() * 330, f * 1.25, 0.15, ((500 + rng.random() * 500, 1), (1400, 0.4)))) for _ in range(26)]; save('crowd', x, 0.6)
x = np.zeros(int(2.4 * SR)); [put(x, a, bell(f, 0.4)) for a, f in ((0, 392), (0.16, 523), (0.32, 659), (0.48, 784), (0.72, 659), (0.88, 1047))]; [put(x, a, knock(196, 0.05, 0.6)) for a in (0, 0.32, 0.72, 0.88)]; save('home', x, 0.65)
x = np.zeros(int(1.1 * SR)); [put(x, a, hush(0.26, 300, 2400)) for a in (0, 0.35, 0.7)]; save('fan', x, 0.45)

# Two loops, wooden bars over a hand drum; the notes that ring past the end run on at the beginning.
def bar(f, a=1.0): s = t(0.9); return a * (tone(s, f, 0.16) + tone(s, f * 3.93, 0.03, 0.35) + 0.05 * band(noise(len(s)) * np.exp(-s / 0.003), 800, 5000))
def drum(f, a=1.0): s = t(0.5); return a * (tone(s, f, 0.09, 1, 0.5) + 0.18 * band(noise(len(s)) * np.exp(-s / 0.012), 200, 2000))
def loop(name, bpm, bars, tune, bass, hits, low):
    step = 60 / bpm / 4; n = int(bars * 16 * step * SR); x = np.zeros(n + 2 * SR)
    def at(i, y): put(x, i * step + (0.018 if i % 2 else 0), y)
    for b in range(bars):
        for i, m in enumerate(tune[b % len(tune)]):
            if m is not None: at(b * 16 + i, bar(440 * 2 ** ((m - 69) / 12), 0.34 + 0.08 * (i % 4 == 0)))
        for i, m in bass[b % len(bass)]: s = t(0.6); at(b * 16 + i, 0.5 * (tone(s, 440 * 2 ** ((m - 69) / 12), 0.22) + tone(s, 880 * 2 ** ((m - 69) / 12), 0.08, 0.3)))
        for i, c in enumerate(hits[b % len(hits)]):
            if c == 'd': at(b * 16 + i, drum(low, 0.55))
            elif c == 't': at(b * 16 + i, drum(low * 2.1, 0.25))
            elif c == 's': at(b * 16 + i, 0.1 * hush(0.07, 3500, 9000))
    x[:2 * SR] += x[n:n + 2 * SR]; x = x[:n]; tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * 0.6)
    subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', '80k', str(OUT / f'{name}.mp3')], check=True)
_ = None
# The lower hill: D major pentatonic, a walking tune with a hop in it.
A = [74, _, _, 76, _, _, 78, _, 81, _, 78, _, 76, _, _, _]; B = [74, _, _, 71, _, _, 69, _, 71, _, 74, _, _, _, _, _]; C = [78, _, 78, 81, _, _, 83, _, 81, _, 78, _, 76, _, 74, _]; D = [76, _, _, 74, _, 71, _, 69, _, _, 74, _, _, _, _, _]
E = [66, _, 69, _, 71, _, _, 74, _, _, 71, _, 69, _, _, _]; F = [71, _, 74, _, 76, _, _, 78, _, _, 76, _, _, _, 74, _]
loop('low', 104, 16, [A, B, A, D, C, B, C, D, E, F, E, B, A, B, C, D], [[(0, 50), (6, 57), (10, 50)], [(0, 47), (6, 54), (10, 47)], [(0, 50), (6, 57), (10, 50)], [(0, 45), (6, 52), (10, 45)]], ['d.s.t.sdd.s.t.s.', 'd.s.t.sdd.s.tts.'], 82)
# Above the tree line: A minor, fewer notes, a drum that keeps walking.
A = [69, _, _, _, _, _, 72, _, 74, _, _, _, _, _, _, _]; B = [76, _, _, 74, _, _, 72, _, 69, _, _, _, _, _, _, _]; C = [67, _, _, _, 69, _, 72, _, _, _, 74, _, 72, _, _, _]; D = [69, _, _, 67, _, _, 64, _, _, _, _, _, _, _, _, _]; E = [81, _, _, _, 79, _, _, 76, _, _, _, _, 74, _, _, _]
loop('high', 92, 16, [A, B, C, D, A, B, E, D, E, B, E, C, A, C, B, D], [[(0, 45), (8, 45), (11, 52)], [(0, 41), (8, 41), (11, 48)], [(0, 43), (8, 43), (11, 50)], [(0, 45), (8, 40), (11, 45)]], ['d..sd.s.d..st.s.', 'd..sd.s.d.dst.s.'], 70)
