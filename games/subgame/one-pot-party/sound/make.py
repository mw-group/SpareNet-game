"""Makes every sound of One Pot Party from oscillators, plucked strings and noise: python3 sound/make.py
Spoon on enamel, three ways of drinking, and a lid that dances on the way."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1017); TAU = 2 * np.pi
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

enamel = lambda f, d=0.12, a=1.0: seq(max(0.3, d * 5), (0, metal(f, d, 0.55 * a)), (0, glass(f * 1.5, d * 0.6, 0.35 * a)), (0, wood(f * 0.4, 0.015, 0.4 * a)))
save('tap', enamel(900, 0.05), 0.4); save('move', puff(1500, 6000, 0.012), 0.3); save('no', seq(0.3, (0, wood(200, 0.03)), (0.12, wood(160, 0.04))), 0.42)
for i, f in enumerate((760, 860, 980)): save('scoop%d' % i, seq(0.6, (0, enamel(f, 0.09)), (0.09, sweep(0.12, 300, 520, 0.5)), (0.17, sweep(0.08, 380, 700, 0.35))), 0.42)
save('scrape', seq(0.7, (0, band(noise(int(SR * 0.3)), 2200, 6000) * np.linspace(1, 0.2, int(SR * 0.3)) * 0.5), (0.02, metal(1240, 0.16, 0.4)), (0.28, metal(1480, 0.1, 0.4))), 0.4)
save('drink0', seq(0.7, *[(i * 0.15, sweep(0.1, 240, 130, 0.9)) for i in range(3)], (0.5, voice(0.18, 230, 190, [(700, 160, 1), (1100, 160, 0.5)]))), 0.45); save('drink1', seq(0.8, (0, puff(500, 1800, 0.14, 0.7)), (0.34, sweep(0.1, 260, 160, 0.7)), (0.52, sweep(0.1, 250, 150, 0.6))), 0.38); save('drink2', seq(0.75, (0, sweep(0.08, 420, 260, 0.7)), (0.13, sweep(0.08, 440, 270, 0.7)), (0.36, voice(0.26, 210, 150, [(500, 120, 1), (900, 160, 0.6)]))), 0.45)
save('slash', seq(0.7, (0, puff(1500, 8000, 0.03, 0.8)), (0.07, metal(1320, 0.16, 0.6)), (0.07, thud(120, 0.06))), 0.52); save('blaze', seq(1.0, (0, puff(200, 2600, 0.24, 1.0)), (0.05, puff(500, 5000, 0.12, 0.6)), (0.25, sweep(0.3, 200, 90, 0.3))), 0.5); save('clank', seq(0.8, (0, wood(330, 0.05)), (0, metal(520, 0.14, 0.6)), (0, thud(140, 0.05, 0.7))), 0.52)
save('bump', seq(0.7, (0, thud(95, 0.08)), (0, metal(610, 0.2, 0.5)), (0.02, enamel(700, 0.1, 0.6))), 0.5); save('splash', seq(0.8, (0, puff(900, 5000, 0.06, 0.9)), *[(0.08 + i * 0.07, sweep(0.05, 700 + 130 * (i % 3), 1100, 0.3)) for i in range(5)]), 0.42); save('water', seq(1.0, (0, puff(700, 3600, 0.25, 0.8)), *[(i * 0.08, sweep(0.07, 420 + 60 * (i % 4), 760, 0.35)) for i in range(9)]), 0.42); save('stir', seq(0.8, *[(i * 0.19, enamel(720 + 90 * (i % 2), 0.05, 0.6)) for i in range(4)], (0, puff(300, 1500, 0.3, 0.3))), 0.4)
save('down', seq(0.8, (0, voice(0.25, 300, 170, [(500, 140, 1), (900, 160, 0.4)])), (0.2, thud(85, 0.09)), (0.2, puff(200, 1200, 0.05, 0.5))), 0.45); save('food', seq(0.8, (0, sweep(0.14, 700, 260, 0.5)), (0.16, sweep(0.1, 240, 480, 0.8)), (0.2, puff(700, 3500, 0.05, 0.6))), 0.45); save('coins', seq(0.9, *[(a, glass(f, 0.07, 1)) for a, f in ((0, 2093), (0.07, 2637), (0.15, 2349), (0.26, 3136), (0.33, 2794))]), 0.4); save('mend', seq(1.1, *[(a, metal(f, 0.12, 0.8)) for a, f in ((0, 640), (0.2, 640), (0.4, 960))], (0.62, enamel(1280, 0.2))), 0.45)
save('win', seq(2.0, *[(a, pluck(m, 1.0, 0.7, 0.6)) for a, m in ((0, 62), (.13, 66), (.26, 69), (.39, 74), (.62, 71), (.75, 74), (.9, 78))], (.9, enamel(1175, .3))), 0.5); save('lose', seq(1.8, *[(a, pluck(m, 1.0, 0.6, 0.4)) for a, m in ((0, 69), (.3, 66), (.6, 62))], (1.1, enamel(420, 0.25)), (1.3, wood(180, 0.05, 0.6))), 0.45); save('table', seq(1.4, (0, wood(150, 0.09)), (0.18, wood(170, 0.07)), (0.45, enamel(980, 0.12)), (0.6, enamel(1170, 0.12)), (0.75, enamel(1470, 0.2))), 0.48)
save('end', seq(5.0, *[(a, pluck(m, 1.6, 0.6, 0.5)) for a, m in ((0, 62), (.35, 66), (.7, 69), (1.05, 74), (1.4, 71), (1.75, 74), (2.1, 73), (2.5, 69), (2.9, 74), (2.9, 66), (2.9, 62), (2.9, 50))], *[(a, brass(m, .9, .12)) for a, m in ((0, 50), (1.05, 55), (2.1, 57), (2.9, 50))], (2.9, enamel(1175, .3))), 0.5)

def finish(name, x, n, rate='72k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = band(x[:n], 40, 9000); tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)
def road():
    """The way: plucked tune, a lid that rattles on two and four, footsteps."""
    B = 60 / 112; bars = 16; n = int(bars * 3 * B * SR); x = np.zeros(n + 2 * SR); ch = [(50, 57, 62, 66), (50, 57, 62, 66), (55, 59, 62, 67), (57, 61, 64, 69), (47, 54, 62, 66), (52, 59, 64, 67), (57, 61, 64, 67), (50, 57, 62, 66)]
    top = [[(78, 0, 1), (74, 1, 1), (76, 2, .5), (78, 2.5, .5)], [(81, 0, 1.5), (78, 1.5, .5), (74, 2, 1)], [(79, 0, 1), (83, 1, 1), (81, 2, 1)], [(76, 0, 2), (73, 2, 1)], [(74, 0, 1), (78, 1, 1), (74, 2, 1)], [(76, 0, .5), (79, .5, .5), (76, 1, 1), (71, 2, 1)], [(73, 0, 1), (76, 1, 1), (79, 2, 1)], [(78, 0, .5), (76, .5, .5), (74, 1, 2)]]
    def put2(b, k, y): put(x, (b * 3 + k) * B, y)
    for b in range(bars):
        r, *tri = ch[b % 8]; put2(b, 0, pluck(r, 1.4, 0.6, 0.3)); put2(b, 0, thud(85, 0.06, 0.22)); put2(b, 1.5, thud(85, 0.05, 0.13))
        for k in (1, 2): [put2(b, k + i * 0.02, pluck(m, 0.6, 0.18, 0.4)) for i, m in enumerate(tri)]; put2(b, k, enamel(1900 if k == 1 else 1600, 0.018, 0.12))
        for m, k, l in top[b % 8]: put2(b, k, pluck(m if b < 8 else m - 12, 1.1, 0.42, 0.55))
        if b >= 8 and b % 2 == 0: put2(b, 0, brass(tri[1] + 12, B * 2.6, 0.07))
    finish('road', x, n)
road()
