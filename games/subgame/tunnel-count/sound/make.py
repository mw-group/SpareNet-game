# Computes every sound of the game with numpy; nothing recorded, nothing borrowed.
# python3 make.py <assets folder>   writes bgm/*.wav (turned into MP3 by sound/pack.sh) and sfx/*.wav
import sys, wave, numpy as np
out = sys.argv[1]; SR = 32000; rng = np.random.default_rng(11)
def save(name, x, peak=0.6, sr=SR, end=True):
    x = x / (np.abs(x).max() + 1e-9) * peak
    if name in ('sfx/clocks', 'sfx/mill', 'sfx/roll', 'sfx/wind', 'sfx/wheels'): x = low(x, 6500)[::2]; sr = SR // 2
    if end: n = min(len(x), 300); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(f'{out}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype('<i2').tobytes())
t = lambda s: np.arange(int(SR * s)) / SR; N = lambda s: rng.standard_normal(int(SR * s))
def low(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
band = lambda x, a, b: low(x, b) - low(x, a)
E = lambda s, a, d: np.minimum(1, t(s) / a) * np.exp(-t(s) / d)
def lay(n, parts):
    x = np.zeros(int(SR * n))
    for at, y in parts:
        i = int(round(at * SR)); m = min(len(y), len(x) - i)
        if m > 0: x[i:i + m] += y[:m]
    return x
S = lambda f, s: np.sin(2 * np.pi * f * t(s))

# ───────── Voices: what the song of each line is sung by ─────────
def box(f, s): return S(f, s) * E(s, .001, .42) + .3 * S(f * 2.0, s) * E(s, .001, .2) + .16 * S(f * 5.4, s) * E(s, .0008, .05)
def nylon(f, s):
    x = sum(np.sin(np.pi * k * .23) / k * S(f * k, s) * E(s, .0015, .5 / k ** .8) for k in range(1, 8)); return x + .1 * low(N(s), 2400) * E(s, .0006, .006)
def felt(f, s): return sum(a * S(f * k * (1 + .0003 * k * k), s) * E(s, .004, d) for k, a, d in [(1, 1, .7), (2, .34, .4), (3, .13, .24), (4, .06, .16)]) + .12 * low(N(s), 700) * E(s, .001, .02)
def reed(f, s):
    T = t(s); env = np.minimum(1, T / .03) * np.minimum(1, (s - T) / .07) * (.75 + .25 * np.exp(-T / .2)); v = 1 + .003 * np.sin(2 * np.pi * 5.1 * T); ph = 2 * np.pi * np.cumsum(f * v) / SR
    return (sum(np.sin(k * ph) * a for k, a in [(1, 1), (2, .5), (3, .42), (4, .2), (5, .14), (6, .06)]) + .5 * sum(np.sin(k * ph * 1.004) * a for k, a in [(1, 1), (2, .4)])) * env * .55
def glass(f, s): return S(f, s) * E(s, .002, .8) + .22 * S(f * 2.76, s) * E(s, .001, .18) + .1 * S(f * 1.003, s) * E(s, .002, 1.0)
def hum(f, s):
    T = t(s); env = np.minimum(1, T / .045) * np.minimum(1, (s - T) / .09); v = 1 + .006 * np.sin(2 * np.pi * 4.6 * T) * np.minimum(1, T / .25); ph = 2 * np.pi * np.cumsum(f * v) / SR
    return (np.sin(ph) + .42 * np.sin(2 * ph) + .1 * np.sin(3 * ph)) * env * .8 + .25 * box(f * 2, s) * .6
def bass(f, s): return (S(f, s) + .3 * S(2 * f, s) + .1 * S(3 * f, s)) * E(s, .004, .42)
def tick(): return band(N(.06), 1700, 5200) * E(.06, .0004, .009) * .5 + S(880, .06) * E(.06, .0005, .008) * .5

# ───────── The songs ─────────
# One word is one beat: a step of the major scale (0 = keynote, 7 = octave, minus below), "." silence, "-" goes on, "a/b" two halves.
# The second string has one chord for each bar.
SONGS = [
 # Coast: wide and simple, a boat on a line.
 (96, 4, 60, box, '4 - 2 4  5 4 2 -  1 - 2 3  2 - - .   4 - 2 4  5 7 5 -  4 3 2 1  0 - - .   5 - 5 4  5 7 4 -  3 - 4 5  4 - - .   4 - 2 4  5 4 2 -  1 2 3 1  0 - - .', '0 3 4 0 0 3 4 0 3 0 1 4 0 3 4 0'),
 # Tea hills: steps up and down like a path between the rows.
 (104, 4, 62, nylon, '0 1 2 4  5 - 4 2  1 2 4 2  1 - - .   0 1 2 4  5 7 5 4  2 1 0/1 2  0 - - .   7 - 5 7  8 7 5 -  4 5 7 5  4 - - 2   0 1 2 4  5 - 4 2  1 2 1 -1  0 - - .', '0 3 1 4 0 3 4 0 5 3 0 4 0 3 4 0'),
 # Rain valley: drops, second half of the beat.
 (112, 4, 57, felt, '4 4/5 4 2  0 - 1/2 3  4 4/5 4 1  2 - - .   4 4/5 4 2  0 - 1/2 3  2 2/1 0 -1  0 - - .   5 5/6 7 5  4 - 2 -  3 3/4 5 3  1 - - .   4 4/5 4 2  0 - 1/2 3  2 2/1 0 1  0 - - .', '0 5 4 0 0 5 4 0 3 0 1 4 0 5 4 0'),
 # Old town: a waltz from an open window; bars of three.
 (118, 3, 60, reed, '4 - 5  4 - 2  0 - 2  4 - -   3 - 4  3 - 1  -1 - 1  3 - -   2 - 4  7 - 6  5 - 3  1 - -   4 - 3  2 - 1  0 - -  0 - .', '0 0 5 0 3 1 4 4 0 5 3 1 4 4 0 0'),
 # Snow ridge: few tones, far apart.
 (124, 4, 64, glass, '4 - - 2  0 - 2 -  1 - - 3  2 - - .   4 - - 5  7 - 5 -  4 - 2 1  0 - - .   3 - - 5  4 - 2 -  3 - 1 -  4 - - .   4 - - 2  0 - 2 -  1 - 2 -1  0 - - .', '0 5 1 0 0 3 4 0 3 0 1 4 0 5 4 0'),
 # Star bridge: a hum that goes up and up and comes home.
 (132, 4, 59, hum, '0 - 2 -  4 - 5 4  2 - 1 2  4 - - .   0 - 2 -  4 - 7 5  4 - 2 1  0 - - .   7 - 8 7  5 - 4 -  5 - 7 5  4 - 1 .   0 - 2 -  4 - 5 7  4 2 1 -1  0 - - .', '0 0 5 4 0 3 4 0 3 0 3 4 0 3 4 0'),
]
MAJ = [0, 2, 4, 5, 7, 9, 11]; hz = lambda m: 440 * 2 ** ((m - 69) / 12); deg = lambda root, d: root + 12 * (d // 7) + MAJ[d % 7]
def song(i, bpm=None):
    b0, bar, root, voice, tune, chords = SONGS[i]; spb = 60 / (bpm or b0); words = tune.split(); L = len(words); chords = [int(c) for c in chords.split()]; assert L == bar * len(chords), (i, L)
    total = L + 28; parts = []
    for b in range(total):
        p = b % L; w = words[p]; c = chords[p // bar]
        parts.append((b * spb, tick() * (.34 if p % bar == 0 else .2)))
        if p % bar == 0: parts.append((b * spb, bass(hz(deg(root - 24, c if c < 5 else c - 7)), min(1.6, spb * bar)) * .62))
        elif bar == 3 or p % bar == 2:
            for q, a in ((2, .16), (4, .14)): parts.append((b * spb, felt(hz(deg(root - 12, c + q - (7 if c > 3 else 0))), min(1., spb * 1.6)) * a))
        if w not in '.-':
            two = w.split('/')
            for h, d in enumerate(two):
                n = 1 / len(two)
                if h == len(two) - 1:
                    while p + n < L and words[int(p + n)] == '-' and n < 4: n += 1
                parts.append(((b + h / len(two)) * spb, voice(hz(deg(root, int(d))), n * spb * (1 if voice in (reed, hum) else 1.9) + .05) * .5))
    x = lay(total * spb, parts); d = int(.031 * SR); y = x.copy()  # a small room, so quiet that no second beat is heard
    for k, a in ((1, .16), (2.3, .1), (3.7, .06)): n = int(d * k); y[n:] += low(x, 2600)[:-n] * a
    return y
for i in range(6): save(f'bgm/line{i}', song(i), .5, end=False)
save('bgm/line4a', song(4, 116), .5, end=False); save('bgm/line4b', song(4, 130), .5, end=False)

# ───────── Hands, passengers, lamp ─────────
def knock(f, s=.16): return S(f, s) * E(s, .0006, .022) + .5 * S(f * 2.63, s) * E(s, .0006, .011) + .35 * band(N(s), 900, 5200) * E(s, .0004, .004)
for i, f in enumerate([330, 375, 430, 490, 560]): save(f'sfx/knock{i}', knock(f), .62)
save('sfx/echo', low(knock(430, .3) + .3 * lay(.3, [(.03, knock(430, .2))]), 1100), .5)
def voice(f0, f1, s, form, a=.05, r=.1):
    T = t(s); f = f0 + (f1 - f0) * T / s + 2 * np.sin(2 * np.pi * 5 * T); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph) / k ** .9 for k in range(1, 18)); return sum(band(x, c * .82, c * 1.2) * g for c, g in form) * np.minimum(1, T / a) * np.minimum(1, (s - T) / r)
save('sfx/hum', voice(150, 118, .5, [(260, 1), (900, .12)], .08, .2), .42)
save('sfx/hums', voice(212, 176, .46, [(300, 1), (1100, .1)], .08, .2), .4)
save('sfx/stir', lay(1.1, [(0, band(N(.5), 500, 2600) * np.sin(np.pi * t(.5) / .5) ** 2), (.34, band(N(.5), 400, 2000) * np.sin(np.pi * t(.5) / .5) ** 2 * .7), (.5, voice(190, 140, .4, [(420, 1), (1200, .25)], .08, .2) * .5)]), .3)
save('sfx/huh', voice(185, 300, .42, [(560, 1), (1300, .4), (2500, .1)], .03, .12), .46)
save('sfx/yawn', voice(330, 170, 1.0, [(700, 1), (1500, .5)], .3, .4), .3)
save('sfx/drop', lay(.5, [(0, np.sin(2 * np.pi * np.cumsum(520 + 900 * (t(.2) / .2) ** 2) / SR) * E(.2, .002, .05)), (.13, S(1900, .3) * E(.3, .001, .06) * .3)]), .36)
save('sfx/in', low(N(1.6), 420) * np.sin(np.pi * np.minimum(1, t(1.6) / 1.6) ** .6) ** 2, .5)
save('sfx/out', band(N(1.2), 300, 2400) * np.sin(np.pi * t(1.2) / 1.2) ** 2, .26)
save('sfx/arrive', lay(3, [(i * .11, felt(hz(m), 2.4)) for i, m in enumerate([48, 55, 60, 64, 67, 72])]), .5)
for i, m in enumerate([72, 76, 79]): save(f'sfx/star{i}', lay(1.2, [(0, box(hz(m), 1.1)), (.05, box(hz(m + 12), 1.0) * .4)]), .46)
save('sfx/ticket', lay(.3, [(0, band(N(.05), 1200, 6000) * E(.05, .0005, .008)), (.07, knock(700, .12) * .8)]), .42)
save('sfx/buy', lay(1.2, [(0, knock(260, .2)), (.12, box(hz(67), .9)), (.24, box(hz(74), .9))]), .46)
save('sfx/tap', knock(760, .08), .3)
save('sfx/bell', lay(2.2, [(0, glass(hz(76), 2)), (.42, glass(hz(72), 1.7))]), .4)

# ───────── What disturbs: loops without a seam ─────────
def ring(x, fade=.25):
    n = int(fade * SR); w = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); return y
save('sfx/roll', ring(low(N(4.25), 150) + .25 * low(N(4.25), 500)), .5, end=False)
save('sfx/rain', ring(band(N(3.25), 700, 7000) * (1 + .2 * low(N(3.25), 4) / .02 * .01) + .5 * band(N(3.25), 250, 900)), .5, end=False)
T = t(6.4); save('sfx/wind', ring(sum(band(N(6.4), c * .8, c * 1.2) * (1 + .7 * np.sin(2 * np.pi * T * r + h)) for c, r, h in [(260, .13, 0), (420, .19, 2), (700, .11, 4)]) + .3 * low(N(6.4), 200), .6), .42, end=False)
def clack(f): return low(N(.16), 1300) * E(.16, .001, .018) + .8 * S(f, .16) * E(.16, .001, .03)
def wrap(n, parts):  # what runs over the end is heard at the beginning
    x = np.zeros(int(round(n * SR)))
    for at, y in parts: i = (int(round(at * SR)) + np.arange(len(y))) % len(x); np.add.at(x, i, y)
    return x
q = 60 / 108; save('sfx/wheels', wrap(q * 8, [(b * q + d, clack(f) * a) for b in range(8) for d, f, a in ((0, 150, 1), (.11, 128, .72))]), .5, end=False)
save('sfx/mill', wrap(5.9, [(0, low(N(.5), 900) * E(.5, .05, .14)), (.12, S(96, .4) * E(.4, .004, .09)), (1.96, low(N(.5), 900) * E(.5, .05, .14)), (2.08, S(104, .4) * E(.4, .004, .09)), (3.9, low(N(.5), 800) * E(.5, .05, .14)), (4.02, S(96, .4) * E(.4, .004, .09))]), .5, end=False)
def tock(f): return band(N(.05), f, f * 1.8) * E(.05, .0004, .006) + S(f * .9, .05) * E(.05, .0004, .007)
save('sfx/clocks', wrap(9.6, [(k * p + o, tock(f) * a) for p, o, f, a in ((.6, 0, 2100, 1), (.64, .21, 1500, .8), (.533333, .37, 2900, .5)) for k in range(int(round(9.6 / p)))]), .42, end=False)
for i, (f, n) in enumerate([(320, 9), (260, 7), (410, 5)]): save(f'sfx/frog{i}', lay(.5, [(k * .031, band(N(.04), f * 1.6, f * 4) * E(.04, .001, .008) + S(f, .04) * E(.04, .001, .01)) for k in range(n)]), .34)
