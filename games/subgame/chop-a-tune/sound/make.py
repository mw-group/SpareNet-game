# Computes every sound of the game with numpy; nothing recorded, nothing borrowed. python3 make.py <out folder>
import sys, wave, numpy as np
out = sys.argv[1]; SR = 32000; rng = np.random.default_rng(3)
def save(name, x, peak=0.8):
    x = x / (np.abs(x).max() + 1e-9) * peak
    with wave.open(f'{out}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
t = lambda s: np.arange(int(SR * s)) / SR
def low(x, f):
    X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
def band(x, a, b): return low(x, b) - low(x, a)
# Voices that go round without a gap: exactly whole periods of 220 Hz (the game moves the pitch by speed).
def voice(partials, breath=0.0, wob=0.004, f=220.0, s=1.0):
    T = t(s); ph = 2 * np.pi * f * T + wob * 220 / 5 * np.sin(2 * np.pi * 5 * T)
    x = sum(a * np.sin(n * ph + n) for n, a in partials)
    if breath: x = x + breath * band(np.tile(rng.standard_normal(len(T) // 2), 2), 600, 2600)
    return x
def formant(f, peaks): return [(n, sum(g * np.exp(-((n * f - c) / w) ** 2) for c, w, g in peaks) + 0.05 / n) for n in range(1, 16)]
save('v-low', voice(formant(220, [(260, 200, 1), (560, 200, .55), (1050, 260, .16)]), .03), .55)
save('v-mid', voice(formant(220, [(300, 180, 1), (760, 240, .5), (1300, 300, .14)]), .03), .5)
save('v-high', voice(formant(220, [(330, 200, 1), (950, 260, .32), (2300, 400, .1)]), .05, .006), .45)
save('v-cat', voice(formant(220, [(480, 200, .8), (1150, 330, .8), (2500, 500, .22)]), .02, .010), .4)
# What sings on the hot iron: a soft tone with a sizzle in it.
def sing(partials, hiss): T = t(1.0); x = voice(partials, 0, .002); n = band(np.tile(rng.standard_normal(len(T) // 2), 2), 2500, 9000) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * T)); return x + hiss * n
save('s-r', sing([(1, 1), (2, .22), (3, .10)], .05), .42); save('s-c', sing([(1, .8), (2, .5), (3, .28), (4, .2), (6, .08)], .05), .38); save('s-l', sing([(1, 1), (3, .33), (5, .12)], .05), .4)
# The hop of a piece. Unpitched enough to go with every tone.
def pop(f0, f1, d, n, s=0.16):
    T = t(s); f = f1 + (f0 - f1) * np.exp(-T / 0.018); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-T / d); return x + n * low(rng.standard_normal(len(T)), 3500) * np.exp(-T / .006)
save('pop-r', pop(520, 180, .040, .25), .7); save('pop-c', pop(1300, 620, .035, .2), .5); save('pop-l', pop(900, 420, .020, .5, .12), .6); save('pop-t', pop(160, 90, .05, .1), .35)
T = t(.14); save('chop', low(rng.standard_normal(len(T)), 5200) * np.exp(-T / .005) * 1.2 + np.sin(2 * np.pi * 210 * T) * np.exp(-T / .028) + .5 * np.sin(2 * np.pi * 480 * T) * np.exp(-T / .012), .75)
save('chop2', low(rng.standard_normal(len(T)), 4200) * np.exp(-T / .006) * 1.1 + np.sin(2 * np.pi * 185 * T) * np.exp(-T / .03) + .5 * np.sin(2 * np.pi * 430 * T) * np.exp(-T / .013), .75)
T = t(.12); save('peel', band(rng.standard_normal(len(T)), 1400, 6000) * np.sin(np.pi * T / .12) ** 2, .4)
T = t(.09); save('foot', np.sin(2 * np.pi * 95 * T) * np.exp(-T / .022) + .2 * low(rng.standard_normal(len(T)), 900) * np.exp(-T / .01), .5)
T = t(.08); save('spoon', (np.sin(2 * np.pi * 1450 * T) + .5 * np.sin(2 * np.pi * 2310 * T)) * np.exp(-T / .012), .4)
T = t(.07); save('tap', np.sin(2 * np.pi * (330 + 260 * np.exp(-T / .01)) * T) * np.exp(-T / .016), .45)
T = t(.5); save('pour', band(rng.standard_normal(len(T)), 900, 7500) * (1 - np.exp(-T / .02)) * np.exp(-T / .17), .4)
T = t(2.0); n = rng.standard_normal(len(T)); X = np.fft.rfft(n); q = np.fft.rfftfreq(len(T), 1 / SR); X *= 1 / np.sqrt(1 + (q / 5200) ** 4) * (q / (q + 1500)); s = np.fft.irfft(X, len(T))
for k in rng.integers(0, len(T) - 400, 26): s[k:k + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40) * 2.2
save('oil', s, .22)
def bells(notes, gap, d, s):
    T = t(s); x = np.zeros(len(T))
    for i, m in enumerate(notes):
        a = int(i * gap * SR); u = T[:len(T) - a]; f = 440 * 2 ** (m / 12); x[a:] += (np.sin(2 * np.pi * f * u) + .3 * np.sin(2 * np.pi * 2.76 * f * u) * np.exp(-u / .05) + .2 * np.sin(4 * np.pi * f * u)) * np.exp(-u / d)
    return x
save('good', bells([0, 4, 7, 12], .085, .22, .9), .5); save('best', bells([0, 4, 7, 12, 16, 19], .08, .3, 1.3), .5); save('soso', bells([3, 0], .13, .16, .6), .4); save('coin', bells([19, 24], .06, .1, .35), .35); save('buy', bells([0, 7, 12], .07, .18, .6), .45)
