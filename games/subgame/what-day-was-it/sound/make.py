# Computes every sound of the game with numpy; nothing recorded, nothing borrowed.
# python3 make.py <folder>   writes bgm/*.wav (turned into MP3 by sound/pack.sh) and sfx/*.wav
import sys, wave, numpy as np
out = sys.argv[1]; SR = 32000; rng = np.random.default_rng(20)
def save(name, x, peak=0.6, end=True):
    x = x / (np.abs(x).max() + 1e-9) * peak
    if end: n = min(len(x), 400); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(f'{out}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
t = lambda s: np.arange(int(SR * s)) / SR; N = lambda s: rng.standard_normal(int(SR * s))
def low(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
band = lambda x, a, b: low(x, b) - low(x, a)
E = lambda s, a, d: np.minimum(1, t(s) / a) * np.exp(-t(s) / d); S = lambda f, s: np.sin(2 * np.pi * f * t(s)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def lay(n, parts):
    x = np.zeros(int(SR * n))
    for at, y in parts: i = int(round(at * SR)); m = min(len(y), len(x) - i); x[i:i + m] += y[:max(0, m)]
    return x
# Wooden bars with a felt stick: the seven weekdays, Monday lowest, steps of a scale without a half tone next to the keynote.
def bar(f, s=1.1): return S(f, s) * E(s, .002, .34) + .28 * S(f * 3.93, s) * E(s, .001, .06) + .1 * S(f * 9.5, s) * E(s, .0008, .02) + .1 * low(N(s), 900) * E(s, .001, .012)
for i, m in enumerate([60, 62, 64, 67, 69, 72, 74]): save(f'sfx/day{i}', bar(hz(m)), .5)
def paper(s, a, b, seed=0): x = band(N(s), a, b); g = np.interp(t(s), np.linspace(0, s, 24), np.abs(np.random.default_rng(seed).standard_normal(24))) ; return x * g * np.sin(np.pi * np.minimum(1, t(s) / s) ** .6) ** 1.5
save('sfx/flip', lay(.5, [(0, paper(.32, 900, 6500, 3)), (.26, band(N(.1), 200, 1800) * E(.1, .001, .02) * 1.4)]), .34)
save('sfx/tear', paper(.55, 1400, 8500, 7), .28)
save('sfx/drop', lay(.7, [(0, paper(.5, 600, 4200, 5) * .8), (.42, band(N(.12), 150, 1200) * E(.12, .001, .03) * 1.6)]), .3)
save('sfx/step', band(N(.12), 180, 1500) * E(.12, .001, .018) + .5 * S(190, .12) * E(.12, .001, .03), .4)
save('sfx/week', lay(.5, [(0, S(392, .4) * E(.4, .001, .07)), (0, S(1030, .4) * E(.4, .001, .025) * .5), (0, band(N(.05), 900, 4000) * E(.05, .0005, .006))]), .5)
save('sfx/yes', lay(1.8, [(0, bar(hz(48), 1.8)), (.02, bar(hz(55), 1.6) * .5), (.05, bar(hz(64), 1.4) * .3)]), .5)
save('sfx/hm', lay(.8, [(0, bar(hz(57), .7) * .7), (.16, bar(hz(55), .6) * .6)]), .32)
save('sfx/tap', band(N(.06), 500, 3500) * E(.06, .0006, .008) + .4 * S(620, .06) * E(.06, .001, .012), .3)
save('sfx/come', lay(1.0, [(k * .17, (band(N(.14), 160, 1100) * E(.14, .002, .025)) * (.6 + k * .12)) for k in range(4)] + [(.72, bar(hz(76), .28) * .5)]), .34)
save('sfx/thanks', lay(1.6, [(0, bar(hz(67))), (.14, bar(hz(72))), (.3, bar(hz(76)) * .9)]), .4)
save('sfx/paste', lay(.8, [(0, paper(.3, 700, 5000, 9)), (.3, band(N(.16), 120, 900) * E(.16, .002, .04) * 1.8), (.4, bar(hz(79), .4) * .3)]), .4)
save('sfx/ring', lay(1.8, [(i * .1, bar(hz(m), 1.4) * .7) for i, m in enumerate([67, 72, 76, 79])]), .4)
save('sfx/learn', lay(3, [(i * .16, bar(hz(m), 2) * .7) for i, m in enumerate([60, 64, 67, 72, 76])] + [(.95, bar(hz(48), 2))]), .46)
save('sfx/sign', lay(1.2, [(0, band(N(.3), 200, 1500) * np.sin(np.pi * t(.3) / .3) ** 2 * .5), (.42, band(N(.2), 100, 900) * E(.2, .001, .04) * 1.8), (.45, S(150, .3) * E(.3, .001, .07))]), .46)
save('sfx/end', lay(5, [(i * .3, bar(hz(m), 2.6) * .7) for i, m in enumerate([60, 62, 64, 67, 69, 72, 74])] + [(2.3, bar(hz(m), 2.6) * .6) for m in (48, 60, 64, 67, 72)]), .5)

# ───────── Two tunes: the square by day, the room for learning ─────────
def nylon(f, s): x = sum(np.sin(np.pi * k * .27) / k * S(f * k, s) * E(s, .002, .6 / k ** .8) for k in range(1, 7)); return x + .07 * low(N(s), 2000) * E(s, .0008, .006)
def reed(f, s):
    T = t(s); env = np.minimum(1, T / .06) * np.minimum(1, (s - T) / .1); ph = 2 * np.pi * np.cumsum(f * (1 + .003 * np.sin(2 * np.pi * 4.8 * T))) / SR
    return sum(np.sin(k * ph) * a for k, a in [(1, 1), (2, .42), (3, .3), (4, .12), (5, .08)]) * env * .5
MAJ = [0, 2, 4, 5, 7, 9, 11]; deg = lambda root, d: root + 12 * (d // 7) + MAJ[d % 7]
def tune(bpm, bar_, root, voice, words, chords, soft=1.):
    spb = 60 / bpm; w = words.split(); L = len(w); C = [int(c) for c in chords.split()]; assert L == bar_ * len(C), (L, len(C)); parts = []; total = L * spb
    for b, k in enumerate(w):
        c = C[b // bar_]; p = b % bar_
        if p == 0: parts.append((b * spb, nylon(hz(deg(root - 24, c if c < 4 else c - 7)), 1.7) * .55))
        else: parts += [(b * spb + .006 * q, nylon(hz(deg(root - 12, c + q - (7 if c > 3 else 0))), .8) * .13) for q in (0, 2, 4)]
        if k not in '.-':
            two = k.split('/')
            for h, d in enumerate(two):
                n = 1 / len(two)
                if h == len(two) - 1:
                    while b + n < L and w[int(b + n)] == '-' and n < 5: n += 1
                parts.append(((b + h / len(two)) * spb, voice(hz(deg(root, int(d))), n * spb * (1 if voice is reed else 1.7) + .05) * .42 * soft))
    x = np.zeros(int(SR * (total + 3)))
    for at, y in parts: i = int(at * SR); x[i:i + len(y)] += y[:len(x) - i]
    n = int(SR * total); x[:len(x) - n] += x[n:]; x = x[:n]  # what rings over the end belongs to the beginning
    for d, a in ((.037, .2), (.071, .13), (.113, .08)): x += np.roll(low(x, 2400), int(d * SR)) * a
    return x
save('bgm/square', tune(92, 3, 60, reed, '4 - 5  4 - 2  0 - 1  2 - -   3 - 4  3 - 1  -1 - 0  1 - -   4 - 5  7 - 5  4 - 2  5 - -   4 - 3  2 - 1  0 - -  0 - .   5 - 6  7 - 5  4 - 5  2 - -   3 - 4  5 - 3  2 - 3  1 - -   4 - 5  4 - 2  0 - 1  2 - 4   3 2 1  -1 - 1  0 - -  0 - .', '0 0 5 0 3 3 4 4 0 5 0 3 0 4 0 0 3 3 0 5 3 1 4 4 0 0 5 0 3 4 0 0'), .42, end=False)
save('bgm/room', tune(72, 4, 62, nylon, '2 - 4 -  1 - - .  0 - 2 -  -1 - - .   0 - 1 2  4 - 2 -  1 - - -  . . . .   2 - 4 -  5 - 4 .  2 - 1 -  0 - - .   3 - 2 1  2 - 0 -  -1 - 1 -  0 - - .', '0 4 5 4 3 0 4 4 0 3 1 5 3 0 4 0', .8), .34, end=False)
