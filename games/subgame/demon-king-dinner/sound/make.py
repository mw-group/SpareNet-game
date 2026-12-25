"""Sounds and music of "The Demon King Is Coming to Dinner", all computed: python3 make.py. A kitchen at night: wood, pots, a fire, a reed organ and a plucked string; twenty-four small noises from the yard."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1020); TAU = 2 * np.pi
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
    k = len(x) - n; x[:k] += x[n:]; x = np.roll(band(x[:n], 40, 9000), int(0.06 * SR)); tmp = f'/tmp/p10-demon-king-dinner-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)

def pot(f, a=1.0, d=0.16): return metal(f, d, a * 0.6) + 0
def bowl(f, a=1.0, d=0.1): return glass(f, d, a)
def reed(m, sec, a=1.0): s = t(sec + 0.5); f = N(m); e = np.clip(s / 0.12, 0, 1) * np.where(s < sec, 1, np.clip(1 - (s - sec) / 0.5, 0, 1)); return a * e * sum(np.sin(TAU * f * k * s + 0.02 * np.sin(TAU * 4.6 * s)) * g for k, g in ((1, 1), (2, .45), (3, .3), (4, .12), (5, .08)))
def talk(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(560, 170, 1.0), (1250, 260, 0.6), (2500, 400, 0.18)], a)
def deep(sec, f0, f1, a=1.0): return voice(sec, f0, f1, [(330, 120, 1.0), (760, 180, 0.5)], a)
def drip(f, a=1.0): s = t(0.25); return a * np.sin(TAU * np.cumsum(f * (1 + 1.1 * s / 0.25)) / SR) * np.exp(-s / 0.045)
def drum(f=95, a=1.0): return seq(0.5, (0, thud(f, 0.09, a)), (0, puff(200, 1400, 0.02, 0.3 * a)))
save('tap', wood(420, 0.02, 1, 0.25), 0.3); save('move', wood(640, 0.012, 1, 0.2), 0.2); save('no', seq(0.34, (0, wood(210, 0.03)), (0.13, wood(180, 0.03))), 0.32); save('page', cloth(0.22, 0.8), 0.28); save('letter', seq(0.9, (0, cloth(0.3, 0.9)), (0.24, puff(700, 4000, 0.05, 0.5)), (0.45, pluck(67, 0.4, 0.5))), 0.36)
save('hit', seq(0.5, (0, wood(300, 0.05, 0.9)), (0, thud(140, 0.05, 0.6)), (0.02, puff(300, 1600, 0.05, 0.4))), 0.44); save('first', seq(0.7, (0, wood(300, 0.05, 0.9)), (0.09, wood(380, 0.05, 0.9)), (0.09, thud(120, 0.07, 0.8))), 0.48); save('pan', seq(0.8, (0, metal(330, 0.12, 0.6)), (0, thud(170, 0.03, 0.5))), 0.34); save('word', seq(0.6, *[(a, talk(d, f, f * g, 0.7)) for a, d, f, g in ((0, .09, 230, 1.1), (.12, .1, 260, .9), (.26, .16, 215, .85))]), 0.34)
save('pause', seq(1.1, (0, reed(62, 0.45, 0.4)), (0.16, reed(69, 0.4, 0.3))), 0.26); save('hurt', seq(0.45, (0, thud(110, 0.06, 1)), (0.02, talk(0.13, 330, 240, 0.5))), 0.42); save('save', seq(0.7, (0, thud(130, 0.05, 0.7)), (0.04, pluck(60, 0.5, 0.6)), (0.1, pluck(67, 0.5, 0.6))), 0.42)
save('thing', seq(1.4, (0, bowl(700, 0.5)), *[(0.1 + i * 0.12, pluck(m, 0.7, 0.6)) for i, m in enumerate((60, 64, 67, 72))]), 0.44); save('friend', seq(2.2, *[(i * 0.18, pluck(m, 0.8, 0.6)) for i, m in enumerate((65, 69, 72, 77))], (0, reed(53, 1.4, 0.28)), (0.3, reed(60, 1.1, 0.22))), 0.44); save('lost', seq(1.9, *[(a, pluck(m, 0.8, 0.7)) for a, m in ((0, 64), (.3, 62), (.64, 57))], (0.64, reed(45, 0.8, 0.3))), 0.4)
save('night', seq(2.0, (0, wood(170, 0.06, 0.7)), (0.16, wood(230, 0.03, 0.4)), (0.4, reed(50, 0.9, 0.22)), (0.5, reed(57, 0.8, 0.18))), 0.32); save('dawn', seq(1.4, (0, talk(0.2, 520, 640, 0.4)), (0.26, talk(0.5, 760, 500, 0.5))), 0.3); save('pin', seq(0.5, (0, cloth(0.14, 0.7)), (0.13, wood(520, 0.02, 1))), 0.4); save('sit', seq(0.5, (0, wood(190, 0.04, 0.8)), (0.1, wood(240, 0.03, 0.5))), 0.36); save('put', seq(0.5, (0, bowl(620, 0.6, 0.06)), (0, wood(260, 0.02, 0.5))), 0.32)
save('serve', seq(0.8, (0, sweep(0.22, 200, 330, 0.3)), (0.2, bowl(480, 0.7)), (0.22, wood(220, 0.03, 0.6))), 0.38); save('eat', seq(0.9, (0, bowl(900, 0.3, 0.04)), (0.1, puff(200, 1200, 0.03, 0.7)), (0.26, puff(200, 1100, 0.03, 0.6)), (0.44, deep(0.2, 105, 90, 0.7))), 0.38); save('brow', seq(0.8, (0, reed(47, 0.4, 0.5)), (0.02, wood(120, 0.05, 0.5))), 0.32); save('knock', seq(1.2, *[(i * 0.26, seq(0.3, (0, wood(150, 0.06, 1)), (0, thud(80, 0.06, 0.9)))) for i in range(3)]), 0.46)
save('notyet', seq(2.2, (0, deep(0.5, 100, 78, 0.8)), *[(0.5 + a, pluck(m, 0.8, 0.6)) for a, m in ((0, 65), (.26, 64), (.52, 60))]), 0.4); save('won', seq(4.2, *[(a, pluck(m, 1.0, 0.6)) for a, m in ((0, 60), (.2, 65), (.4, 69), (.6, 72), (1.0, 70), (1.2, 72), (1.4, 77))], (0, reed(41, 2.6, 0.28)), (0.6, reed(53, 2.0, 0.2)), (1.4, reed(57, 1.5, 0.18))), 0.46); save('badge', seq(1.2, *[(i * 0.1, bowl(N(m), 0.5)) for i, m in enumerate((79, 84, 88))]), 0.4)
YARD = {'goose': seq(0.5, (0, voice(0.14, 340, 300, [(1000, 200, 1), (2300, 300, 0.7)])), (0.2, voice(0.16, 360, 280, [(1000, 200, 1), (2300, 300, 0.7)]))), 'tanuki': seq(0.6, (0, drum(170, 0.8)), (0.16, drum(190, 0.8))), 'grinder': band(noise(int(0.7 * SR)), 2200, 5200) * np.sin(np.pi * t(0.7) / 0.7) * (0.6 + 0.4 * np.sin(TAU * 6 * t(0.7))), 'well': seq(0.8, (0, drip(620)), (0.3, drip(520, 0.6))), 'melon': seq(0.6, (0, wood(150, 0.05, 1, 0.1)), (0.2, wood(170, 0.05, 0.7, 0.1))), 'clay': seq(0.5, (0, glass(330, 0.09, 0.8))), 'mill': seq(0.8, (0, sweep(0.3, 260, 210, 0.5)), (0.36, sweep(0.3, 250, 300, 0.5))), 'dog': seq(0.5, (0, voice(0.1, 330, 240, [(700, 200, 1), (1500, 300, 0.5)])), (0.2, voice(0.1, 340, 240, [(700, 200, 1), (1500, 300, 0.5)]))),
  'bear': deep(0.9, 82, 70) * np.sin(np.pi * t(0.9) / 0.9), 'snake': seq(0.6, (0, pluck(74, 0.3, 0.8)), (0.12, pluck(77, 0.4, 0.8))), 'woodman': seq(0.6, (0, wood(240, 0.05, 1)), (0.26, wood(200, 0.05, 0.9))), 'knight': seq(0.5, (0, metal(520, 0.06, 0.5)), (0.1, metal(610, 0.05, 0.4))), 'troupe': seq(0.9, (0, drum(90)), (0.24, drum(120, 0.7)), (0.36, drum(120, 0.7))), 'cloud': seq(0.7, *[(i * 0.09, drip(900 + 140 * (i % 3), 0.4)) for i in range(5)]), 'peddler': seq(0.7, (0, talk(0.34, 260, 330, 0.6))), 'river': seq(0.9, *[(i * 0.13, drip(260 + 40 * (i % 2), 0.9)) for i in range(4)]),
  'porter': seq(0.8, (0, wood(130, 0.06, 1)), (0.3, metal(700, 0.05, 0.3))), 'cook': seq(0.7, *[(i * 0.09, wood(480, 0.015, 0.8)) for i in range(5)]), 'tailor': seq(0.5, (0, puff(2500, 6500, 0.02, 1)), (0.14, puff(2500, 6500, 0.02, 1))), 'hounds': seq(0.7, (0, deep(0.12, 170, 130)), (0.2, deep(0.12, 210, 160)), (0.4, deep(0.1, 260, 200))), 'harper': seq(1.4, *[(i * 0.11, pluck(m, 0.8, 0.5)) for i, m in enumerate((65, 69, 72, 76))]), 'chair': seq(0.7, (0, wood(210, 0.03, 0.8)), (0.16, wood(190, 0.03, 0.8)), (0.32, wood(215, 0.03, 0.8))), 'shade': reed(41, 0.6, 0.7), 'sister': seq(1.3, *[(a, talk(d, f, f, 0.4)) for a, d, f in ((0, .3, 440), (.34, .24, 494), (.62, .5, 392))])}
for k, x in YARD.items(): save('y-' + k, x, 0.34)

# One tune for the house; the reed holds what the string plays.
TUNE = [[(65, 0, 1), (69, 1, 1), (72, 2, 1)], [(70, 0, 2), (69, 2, 1)], [(67, 0, 1), (70, 1, 1), (74, 2, 1)], [(72, 0, 3)], [(77, 0, 1), (76, 1, 1), (72, 2, 1)], [(74, 0, 1.5), (72, 1.5, .5), (70, 2, 1)], [(69, 0, 1), (67, 1, 1), (64, 2, 1)], [(65, 0, 3)]]
ROOT = [41, 46, 43, 48, 45, 46, 48, 41]
def tune(name, bpm, mode, bars=16):
    B = 60 / bpm; n = int(bars * 3 * B * SR); x = np.zeros(n + 4 * SR)
    for b in range(bars):
        at = lambda k: (b * 3 + k) * B; r = ROOT[b % 8]; put(x, at(0), reed(r + (12 if mode == 'road' else 0), 2.7 * B, {'home': 0.1, 'road': 0.06, 'dinner': 0.13, 'end': 0.14}[mode]))
        if mode == 'road':
            for k, m in ((0, r), (1, r + 12), (2, r + 19)): put(x, at(k), pluck(m + 12 if k == 0 else m, 0.5, 0.26 if k else 0.36, 0.3))
            put(x, at(0), drum(85, 0.12))
        if mode == 'home':
            put(x, at(0), pluck(r + 12, 0.8, 0.24)); put(x, at(1.5), pluck(r + 19, 0.6, 0.12)); 
        if mode == 'dinner':
            if b % 2 == 0: put(x, at(1), pluck(TUNE[b % 8][0][0] - 12, 1.2, 0.2))
            continue
        if mode == 'road' and b % 4 == 3: continue
        for m, k, l in TUNE[b % 8]:
            put(x, at(k), pluck(m, 0.9, {'home': 0.24, 'road': 0.22, 'end': 0.26}[mode], 0.35))
            if mode == 'end': put(x, at(k), reed(m, l * B * 0.8, 0.05))
    finish(name, x, n, '56k')
tune('home', 96, 'home'); tune('road', 126, 'road'); tune('dinner', 66, 'dinner', 8); tune('end', 84, 'end', 8)
