# Computes every sound of the game with numpy; nothing recorded, nothing borrowed. python3 make.py <out folder>
import sys, wave, numpy as np
out = sys.argv[1]; SR = 32000; rng = np.random.default_rng(5)
def save(name, x, peak=0.7):
    x = x / (np.abs(x).max() + 1e-9) * peak; n = min(len(x), 200); x[-n:] *= np.linspace(1, 0, n) if name != 'rain' else 1
    with wave.open(f'{out}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
t = lambda s: np.arange(int(SR * s)) / SR
def low(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
def band(x, a, b): return low(x, b) - low(x, a)
def N(s): return rng.standard_normal(int(SR * s))
def env(T, a, d): return np.minimum(1, T / a) * np.exp(-T / d)
def lay(n, parts):
    x = np.zeros(int(SR * n))
    for at, y in parts: i = int(at * SR); m = min(len(y), len(x) - i); x[i:i + m] += y[:m]
    return x
def warm(f, s, d): T = t(s); return sum(a * np.sin(2 * np.pi * f * k * T) * np.exp(-T * k ** .7 / d) for k, a in [(1, 1), (2, .35), (3, .12), (4.02, .05)]) * np.minimum(1, T / .006)
# The breath of a jar at the top of its climb: a soft puff, each jar on its own tone.
for i, f in enumerate([392, 523.3, 329.6, 440, 293.7, 587.3, 659.3]):
    T = t(.5); g = f * (1 + .10 * np.exp(-T / .05)); save(f'puff{i+1}', np.sin(2 * np.pi * np.cumsum(g) / SR) * env(T, .02, .12) + .35 * band(N(.5), 500, 1800) * env(T, .015, .07) + .25 * np.sin(4 * np.pi * np.cumsum(g) / SR) * env(T, .02, .08), .6)
save('tap', band(N(.08), 500, 3000) * env(t(.08), .001, .012) + np.sin(2 * np.pi * 620 * t(.08)) * env(t(.08), .001, .02), .45)
T = t(.55); save('pour', band(N(.55), 1800, 7000) * np.sin(np.pi * np.minimum(1, T / .5)) ** 1.5 * (.7 + .3 * low(N(.55), 30) / .05), .4)
save('water', lay(.6, [(i * .05 + rng.random() * .03, (lambda T, f: np.sin(2 * np.pi * np.cumsum(f * (1 + 3 * T)) / SR) * env(T, .003, .03))(t(.12), 500 + 700 * rng.random())) for i in range(9)]), .45)
save('door', lay(.9, [(0, low(N(.3), 500) * env(t(.3), .004, .05) * 3), (.18, warm(1174.7, .7, .25) * .3), (.27, warm(1568, .6, .22) * .22)]), .55)
save('oven', lay(.7, [(0, low(N(.5), 260) * env(t(.5), .01, .09) * 4), (.12, band(N(.5), 200, 900) * env(t(.5), .1, .12)), (.03, np.sin(2 * np.pi * 95 * t(.4)) * env(t(.4), .004, .08))]), .7)
# The crust sings when it cools: the better the loaf, the longer it crackles.
for n, (s, k) in enumerate([(.6, 14), (1.3, 40), (2.4, 95)]):
    save(f'crust{n+1}', lay(s + .1, [(s * rng.random() ** 1.5, band(N(.02), 1500, 9000) * env(t(.02), .0005, .0022) * (.3 + rng.random())) for _ in range(k)] + [(0, warm(261.6, .6, .15) * .10)]), .5)
save('dry', lay(.3, [(0, low(N(.2), 700) * env(t(.2), .002, .03) * 3), (.09, low(N(.2), 500) * env(t(.2), .002, .04) * 2)]), .5)
T = t(3); save('bell', sum(a * np.sin(2 * np.pi * 220 * r * T) * np.exp(-T / d) for r, a, d in [(1, .8, 1.1), (2, 1, .8), (2.4, .5, .6), (3, .35, .5), (4.2, .25, .3), (5.4, .15, .2)]) * np.minimum(1, T / .002), .5)
save('set', low(N(.15), 900) * env(t(.15), .001, .018) + .5 * np.sin(2 * np.pi * 210 * t(.15)) * env(t(.15), .001, .03), .5)
save('page', band(N(.35), 1500, 6000) * np.sin(np.pi * t(.35) / .35) ** 2 * (1 + .5 * np.sin(2 * np.pi * 14 * t(.35))), .3)
save('crack', lay(.8, [(.0, band(N(.05), 700, 5000) * env(t(.05), .0005, .006) * 1.4), (.06, band(N(.05), 900, 5000) * env(t(.05), .0005, .004)), (.12, warm(523.3, .6, .2) * .35)]), .55)
save('woke', lay(2.6, [(i * .16, warm(f, 1.8, .6) * .8) for i, f in enumerate([293.7, 370, 440, 587.3, 740])]), .55)
save('done', lay(2, [(i * .13, warm(f, 1.5, .5)) for i, f in enumerate([349.2, 440, 523.3, 698.5])]), .55)
save('soon', lay(1.2, [(0, warm(392, 1, .35)), (.18, warm(349.2, 1, .4))]), .45)
save('buy', lay(.8, [(0, warm(987.8, .4, .12)), (.08, warm(1318.5, .6, .18)), (.0, band(N(.1), 2500, 8000) * env(t(.1), .001, .015) * .3)]), .45)
save('feast', lay(7, [(b * .42, warm(f, 2.4, .7) * v) for b, f, v in [(0, 174.6, .8), (0, 349.2, .7), (1, 440, .6), (2, 523.3, .6), (3, 466.2, .6), (4, 196, .8), (4, 392, .7), (5, 466.2, .6), (6, 587.3, .7), (7, 523.3, .6), (8, 130.8, .9), (8, 440, .6), (9, 523.3, .6), (10, 392, .5), (11, 440, .5), (12, 174.6, .9), (12, 349.2, .8), (12, 440, .6), (12, 523.3, .5)]]), .6)
n = N(4); X = np.fft.rfft(n); q = np.fft.rfftfreq(len(n), 1 / SR); X *= np.exp(-((np.log(q + 1) - np.log(1800)) / 1.1) ** 2); save('rain', np.fft.irfft(X, len(n)), .35)
