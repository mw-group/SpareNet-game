"""Makes every sound of One Armour, Four Friends from oscillators, plucked strings and noise: python3 sound/make.py
The four pieces are told apart with closed eyes: the sword rings, the shield is dull, the boots patter, the helmet has an echo inside."""
import subprocess, wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parent.parent / 'assets/sfx'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1016); TAU = 2 * np.pi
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

save('tap', wood(520, 0.014), 0.42); save('move', puff(1500, 6000, 0.012), 0.3); save('no', seq(0.3, (0, wood(200, 0.03)), (0.12, wood(160, 0.04))), 0.42); save('lift', seq(0.2, (0, puff(400, 2500, 0.02)), (0.03, wood(610, 0.012, 0.4))), 0.4); save('undo', seq(0.3, (0, wood(520, 0.015, 0.7)), (0.09, wood(410, 0.015, 0.7))), 0.4)
save('sword', seq(1.0, (0, metal(1760, 0.22, 0.8)), (0, puff(2500, 9000, 0.01, 0.5))), 0.45); save('shield', seq(0.5, (0, thud(105, 0.06)), (0, metal(330, 0.09, 0.5)), (0, wood(210, 0.03, 0.5))), 0.55); save('boots', seq(0.4, (0, wood(260, 0.02)), (0.02, metal(720, 0.03, 0.3)), (0.13, wood(230, 0.02)), (0.15, metal(690, 0.03, 0.3))), 0.5)
h = seq(1.1, *[(i * 0.11, metal(470, 0.16, 0.8 * 0.5 ** i)) for i in range(5)]); save('helm', h, 0.45)
save('slash', seq(0.9, (0, sweep(0.12, 500, 1500, 0.3)), (0, puff(1500, 8000, 0.03, 0.8)), (0.09, metal(1320, 0.18, 0.7)), (0.09, thud(120, 0.06))), 0.55); save('miss', seq(0.5, (0, puff(700, 4000, 0.07)), (0.1, sweep(0.28, 520, 240, 0.4))), 0.42); save('clank', seq(0.9, (0, metal(560, 0.2)), (0, metal(845, 0.14, 0.6)), (0, thud(150, 0.04, 0.6))), 0.55)
save('ouch', seq(0.6, (0, voice(0.24, 420, 300, [(700, 160, 1), (1200, 180, 0.6)])), (0.2, puff(500, 3500, 0.02, 0.9)), (0.2, thud(140, 0.04, 0.6))), 0.5); save('jump', seq(0.4, (0, sweep(0.16, 330, 760, 0.8)), (0.24, wood(240, 0.02))), 0.42); save('scare', seq(1.1, (0, voice(0.9, 260, 420, [(400, 120, 1), (900, 160, 0.5)])), (0, sweep(0.9, 180, 330, 0.4))), 0.42); s = t(0.9); save('sand', band(noise(len(s)), 1200, 6500) * np.sin(np.pi * s / 0.9) ** 0.7 * (0.7 + 0.3 * np.sin(TAU * 7 * s)), 0.42); save('hide', seq(0.5, (0, sweep(0.18, 420, 160)), (0.17, wood(190, 0.04))), 0.45)
save('mend', seq(0.9, *[(i * 0.1, pluck(m, 0.5, 0.8, 0.5)) for i, m in enumerate((64, 67, 71, 76))]), 0.42); save('rest', voice(0.8, 150, 110, [(350, 100, 1), (800, 120, 0.2)]), 0.35); save('coins', seq(0.9, *[(a, glass(f, 0.07, 1)) for a, f in ((0, 2093), (0.07, 2637), (0.15, 2349), (0.26, 3136), (0.33, 2794))]), 0.4); save('stamp', seq(0.35, (0, thud(120, 0.05)), (0, wood(300, 0.02)), (0.09, metal(1400, 0.05, 0.3))), 0.6); save('repair', seq(1.3, *[(a, metal(f, 0.12, 0.8)) for a, f in ((0, 640), (0.22, 640), (0.44, 960))], (0.7, metal(1280, 0.3, 0.8))), 0.45)
save('win', seq(2.0, *[(a, brass(m, d, 0.6, 1.2)) for a, m, d in ((0, 67, .12), (.16, 67, .12), (.32, 67, .12), (.48, 72, .34), (.86, 69, .14), (1.02, 74, .6))], *[(1.02, brass(m, .6, .3)) for m in (62, 65)], (1.02, thud(80, .1))), 0.5); save('lose', seq(1.7, *[(a, brass(m, d, 0.6, 1.8)) for a, m, d in ((0, 65, .26), (.32, 64, .26), (.64, 60, .7))], (1.35, wood(180, 0.05, 0.6))), 0.42)
save('end', seq(5.0, *[(a, brass(m, d, 0.5, 1.2)) for a, m, d in ((0, 65, .3), (.4, 69, .3), (.8, 72, .5), (1.4, 70, .2), (1.65, 69, .2), (1.9, 74, .7), (2.7, 72, .3), (3.05, 77, 1.4))], *[(a, brass(m, .5, .35)) for a, m in ((0, 41), (.8, 48), (1.9, 46), (2.7, 48), (3.05, 41))], *[(3.05, brass(m, 1.4, .25)) for m in (65, 69, 72)], (3.05, metal(700, .7, .25))), 0.5)

def finish(name, x, n, rate='72k', peak=0.6):
    k = len(x) - n; x[:k] += x[n:]; x = band(x[:n], 40, 9000); tmp = f'/tmp/p10-{name}.wav'; write(tmp, x / np.abs(x).max() * peak); subprocess.run(['/opt/homebrew/bin/ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', rate, str(OUT / f'{name}.mp3')], check=True)
def march():
    B = 60 / 104; bars = 16; n = int(bars * 4 * B * SR); x = np.zeros(n + 2 * SR); ch = [(41, 57, 60, 65), (48, 55, 58, 64), (41, 57, 60, 65), (46, 58, 62, 65), (43, 58, 62, 67), (41, 57, 60, 65), (48, 58, 60, 64), (41, 57, 60, 65)]
    top = {0: [(65, 0, 1), (69, 1, .5), (67, 1.5, .5), (65, 2, 1)], 1: [(64, 0, 1), (67, 1, 1), (70, 2, 1.5)], 2: [(69, 0, 1), (72, 1, .5), (70, 1.5, .5), (69, 2, 1)], 3: [(70, 0, 1), (74, 1, 1), (70, 2, 1.5)], 4: [(70, 0, 1), (69, 1, .5), (67, 1.5, .5), (74, 2, 1.5)], 5: [(72, 0, 1), (69, 1, 1), (65, 2, 1.5)], 6: [(67, 0, .5), (69, .5, .5), (70, 1, 1), (64, 2, 1)], 7: [(65, 0, 2)]}
    def put2(b, k, y): put(x, (b * 4 + k) * B, y)
    for b in range(bars):
        r, *tri = ch[b % 8]; put2(b, 0, brass(r, 0.3, 0.3, 2.2)); put2(b, 2, brass(r + (7 if r < 45 else -5), 0.3, 0.26, 2.2)); put2(b, 0, thud(78, 0.09, 0.4)); put2(b, 2, thud(78, 0.09, 0.3))
        for k in (1, 3): put2(b, k, puff(1500, 7000, 0.035, 0.14)); [put2(b, k, pluck(m, 0.25, 0.15, 0.5)) for m in tri]
        if b % 4 == 3: [put2(b, 3 + i * 0.25, puff(1500, 7000, 0.02, 0.1)) for i in range(4)]
        for m, k, l in top[b % 8]: put2(b, k, (brass(m, l * B * 0.75, 0.2, 1.6) if b < 8 else pluck(m + 12, 0.8, 0.45, 0.6)))
    finish('march', x, n)
def camp():
    n = 24 * SR; x = np.zeros(n + 2 * SR); x[:] += band(noise(len(x)), 80, 400) * 0.06
    for _ in range(170): put(x, float(rng.random() * 25), puff(rng.uniform(700, 2500), rng.uniform(4000, 9000), 0.004, rng.uniform(0.1, 0.7)))
    for i in range(15):
        for j in range(4): put(x, 0.8 + i * 1.6 + j * 0.055, np.sin(TAU * 4300 * t(0.035)) * np.sin(np.pi * t(0.035) / 0.035) * 0.05)
    B = 0.8
    for b in range(10):
        for q, m in enumerate(((53, 60, 65), (50, 57, 62), (46, 58, 62), (48, 55, 64), (53, 60, 69))[b % 5]): put(x, b * 3 * B + q * B, pluck(m, 2.0, 0.42, 0.15))
    finish('fire', x, n)
march(); camp()
