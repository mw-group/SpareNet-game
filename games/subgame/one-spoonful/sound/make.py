# Computes every sound of the game with numpy; nothing recorded, nothing borrowed. python3 make.py <out folder>
import sys, wave, numpy as np
out = sys.argv[1]; SR = 32000; rng = np.random.default_rng(4)
def save(name, x, peak=0.6):
    x = x / (np.abs(x).max() + 1e-9) * peak; n = min(len(x), 300); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(f'{out}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
t = lambda s: np.arange(int(SR * s)) / SR; N = lambda s: rng.standard_normal(int(SR * s))
def low(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
band = lambda x, a, b: low(x, b) - low(x, a)
E = lambda s, a, d: np.minimum(1, t(s) / a) * np.exp(-t(s) / d)
def lay(n, parts):
    x = np.zeros(int(SR * n))
    for at, y in parts: i = int(at * SR); m = min(len(y), len(x) - i); x[i:i + m] += y[:m]
    return x
def knock(f, d=.03, s=.14, hard=.4): return sum(a * np.sin(2 * np.pi * f * k * t(s)) * E(s, .0008, d / k) for k, a in [(1, 1), (2.71, .45), (5.15, .2)]) + hard * band(N(s), 1500, 7000) * E(s, .0005, .004)
def bell(f, s=.7, d=.2): return sum(a * np.sin(2 * np.pi * f * k * t(s)) * E(s, .002, d / k) for k, a in [(1, 1), (3.9, .22), (9.2, .06)])
save('bean0', knock(760), .5); save('bean1', knock(1180, .024), .45); save('tap', knock(520, .02, .09), .4); save('dull', knock(150, .05, .2, .15), .5)
bub = lambda f, s: np.sin(2 * np.pi * np.cumsum(f * (1 + 1.4 * t(s) / s)) / SR) * E(s, .004, s / 3.2)
save('dip', lay(.5, [(0, low(N(.4), 700) * E(.4, .02, .09) * 2), (.08, bub(230, .12)), (.17, bub(310, .1) * .7), (.27, bub(260, .12) * .5)]), .5)
save('lift', lay(.5, [(0, band(N(.4), 500, 3000) * E(.4, .05, .08)), (.14, bub(520, .06) * .8), (.22, bub(700, .05) * .6), (.31, bub(610, .05) * .4)]), .42)
T = t(1); save('stir', low(N(1), 900) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 2.1 * T))) * np.sin(np.pi * T) + lay(1, [(i * .235 + .05, knock(210, .05, .2, .1) * .6) for i in range(4)]), .5)
save('scrape', lay(.9, [(i * .43, band(N(.36), 900, 4200) * np.sin(np.pi * t(.36) / .36) * (.6 + .4 * np.sin(2 * np.pi * 47 * t(.36)))) for i in range(2)]), .4)
n = 900; at = np.sort(rng.beta(1.6, 1.3, n)) * 2; save('pour', lay(2.4, [(a, knock(rng.choice([760, 1180]) * rng.uniform(.8, 1.25), .012, .05, .8) * rng.uniform(.2, 1)) for a in at]), .6)
save('yes', lay(1.1, [(0, bell(587)), (.1, bell(740)), (.2, bell(880)), (.32, bell(1174.7, .75, .28))]), .45); save('no', lay(.8, [(0, bell(392, .5, .16)), (.17, bell(349.2, .6, .22))]), .4)
save('stamp', lay(.4, [(0, knock(120, .07, .35, .2) * 1.4), (.004, low(N(.2), 900) * E(.2, .001, .02) * 2)]), .7); save('buy', lay(.8, [(0, bell(1568, .3, .07)), (.08, bell(2093, .3, .08)), (.2, knock(300, .05, .2)), (.24, bell(784, .5, .2) * .8)]), .45)
save('feast', lay(4, [(i * .16, bell(f, 1.8, .5) * .8) for i, f in enumerate([293.7, 370, 440, 587.3, 740, 880, 1174.7])] + [(1.5 + i * .19, knock(rng.choice([760, 980, 1180]), .03) * .5) for i in range(8)]), .5)
