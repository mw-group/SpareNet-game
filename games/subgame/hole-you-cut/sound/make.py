# Computes every sound of the game with numpy; nothing recorded, nothing borrowed. python3 make.py <out folder>
import sys, wave, numpy as np
out = sys.argv[1]; SR = 24000; rng = np.random.default_rng(11)
def save(name, x, peak=0.6, loop=False):
    x = x / (np.abs(x).max() + 1e-9) * peak
    if not loop: n = min(len(x), 400); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(f'{out}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
t = lambda s: np.arange(int(SR * s)) / SR; N = lambda s: rng.standard_normal(int(SR * s))
def low(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
band = lambda x, a, b: low(x, b) - low(x, a)
E = lambda s, a, d: np.minimum(1, t(s) / a) * np.exp(-t(s) / d)
def lay(n, parts):
    x = np.zeros(int(SR * n))
    for at, y in parts: i = int(at * SR); m = min(len(y), len(x) - i); x[i:i + m] += y[:m]
    return x
def ring(x): n = int(SR * .4); y = x[n:].copy(); f = np.linspace(0, 1, n); y[-n:] = y[-n:] * np.sqrt(1 - f) + x[:n] * np.sqrt(f); return y   # goes round without a seam
def knock(f, d=.03, s=.14, hard=.4): return sum(a * np.sin(2 * np.pi * f * k * t(s)) * E(s, .0008, d / k) for k, a in [(1, 1), (2.4, .45), (4.3, .2)]) + hard * band(N(s), 1500, 7000) * E(s, .0005, .004)
bub = lambda f, s, up=1.2: np.sin(2 * np.pi * np.cumsum(f * (1 + up * t(s) / s)) / SR) * E(s, .004, s / 3.2)
def wave_(f0, f1, s, shape): f = np.interp(t(s), [0, s], [f0, f1]); return np.sin(2 * np.pi * np.cumsum(f) / SR) * shape
save('tap', knock(330, .02, .09, .6), .4); save('dull', knock(110, .05, .2, .1), .5)
T = t(1.4); stroke = np.abs(np.sin(2 * np.pi * 2.5 * T)); save('saw', ring(band(N(1.4), 900, 5200) * (.15 + stroke ** 2) * (.7 + .3 * np.sin(2 * np.pi * 88 * T))), .42, True)
save('splash', lay(.6, [(0, band(N(.5), 400, 3500) * E(.5, .006, .07)), (.05, bub(420, .1)), (.14, bub(600, .08) * .7), (.24, bub(500, .08) * .4)]), .45)
save('nibble', lay(.35, [(0, bub(700, .06) * .7), (.13, bub(820, .05) * .5)]), .3); save('under', lay(.6, [(0, bub(260, .22, -.5)), (.02, band(N(.3), 300, 1800) * E(.3, .01, .05) * .8), (.2, bub(480, .07) * .5)]), .55)
save('reel', lay(1.2, [(i * .055, knock(1500 + 60 * (i % 3), .006, .03, .8) * (1 - i / 26)) for i in range(21)]), .3)
save('bump', lay(.9, [(0, knock(92, .09, .4, .1) * 1.5), (.02, low(N(.4), 260) * E(.4, .002, .06) * 6), (.26, knock(88, .08, .4, .1)), (.33, band(N(.3), 1800, 6000) * E(.3, .01, .05) * .2)]), .75)
save('flop', lay(.8, [(0, low(N(.2), 900) * E(.2, .001, .03) * 3), (.16, low(N(.15), 1200) * E(.15, .001, .02) * 1.8), (.27, low(N(.15), 1100) * E(.15, .001, .02) * 1.4), (.44, low(N(.12), 1200) * E(.12, .001, .02))]), .6)
save('fill', low(band(N(1.6), 500, 6000), 4500) * np.interp(t(1.6), [0, .1, .7, 1.6], [0, 1, .6, 0]) * (.7 + .3 * rng.random(int(SR * 1.6))) + lay(1.6, [(1.2, low(N(.3), 300) * E(.3, .003, .06) * 3)]), .5)
save('shovel', lay(3.6, [(a, band(N(.55), 700, 5200) * np.sin(np.pi * t(.55) / .55) ** 2) for a in (.2, 1.35, 2.5)] + [(a + .62, low(N(.3), 500) * E(.3, .002, .05) * 2.4) for a in (.2, 1.35, 2.5)]), .45)
save('store', lay(1.2, [(i * .24, low(N(.2), 700) * E(.2, .001, .035) * 2.4) for i in range(3)] + [(.8, knock(180, .06, .3, .3))]), .55); save('cut', lay(.6, [(0, knock(2600, .02, .1, 1)), (.03, np.sin(2 * np.pi * np.interp(t(.4), [0, .4], [900, 180]) * t(.4)) * E(.4, .002, .09) * .5)]), .4)
save('bubbles', lay(4, [(a, bub(rng.uniform(1100, 2300), .05) * rng.uniform(.3, 1)) for a in np.sort(rng.beta(2, 1.3, 90)) * 3.8]), .4)
x = low(N(4), 300); save('sink', x * np.interp(t(4), [0, 1, 3, 4], [0, 1, .8, 0]) * 2 + sum(wave_(150 - 6 * k, 58 - 3 * k, 4, np.interp(t(4), [0, .6, 3, 4], [0, 1, .7, 0])) * .5 for k in range(3)), .6)
save('glow', sum(np.sin(2 * np.pi * f * t(5) + np.sin(2 * np.pi * .7 * t(5) + k)) * a for k, (f, a) in enumerate([(311, 1), (466.2, .7), (622.3, .5), (627, .5), (933, .2)])) * np.interp(t(5), [0, 2.5, 4, 5], [0, 1, .7, 0]), .34)
save('groan', lay(4, [(0, wave_(47, 38, 1.6, E(1.6, .02, .6)) * 1.6 + low(N(1.6), 120) * E(1.6, .01, .4) * 5), (.9, wave_(310, 180, 1.6, np.interp(t(1.6), [0, .3, 1.6], [0, 1, 0])) * (.4 + .3 * np.sin(2 * np.pi * 23 * t(1.6))) * .35), (2.1, wave_(240, 150, 1.4, np.interp(t(1.4), [0, .4, 1.4], [0, 1, 0])) * (.5 + .5 * np.sin(2 * np.pi * 17 * t(1.4))) * .25)]), .75)
save('press', lay(1.8, [(0, low(N(1.6), 180) * np.interp(t(1.6), [0, .5, 1.6], [0, 1, 0]) * 3), (.3, band(N(1.2), 1200, 3000) * np.interp(t(1.2), [0, .4, 1.2], [0, .3, 0]) * (.5 + .5 * np.sin(2 * np.pi * 31 * t(1.2))))]), .5)
save('gone', lay(1.6, [(0, band(N(1.4), 200, 900) * np.interp(t(1.4), [0, .3, 1.4], [0, 1, 0])), (.5, bub(340, .14) * .3), (.8, bub(420, .1) * .2)]), .34); save('polite', lay(2.4, [(i * 1., bub(523, .16, .0) * .8) for i in range(3)]), .32)
save('lampout', lay(2.4, [(0, low(N(.5), 500) * E(.5, .02, .12) * 3), (.12, knock(140, .1, .5, .2) * 1.2), (.35, band(N(1.8), 2500, 7000) * E(1.8, .02, .5) * .25), (.5, wave_(66, 52, 1.8, np.interp(t(1.8), [0, .4, 1.8], [0, 1, 0])) * .8)]), .6)
save('over', lay(3, [(0, low(N(2.6), 200) * np.interp(t(2.6), [0, .8, 2.6], [0, 1, 0]) * 4), (0, wave_(98, 49, 2.8, np.interp(t(2.8), [0, .5, 2.8], [0, 1, 0]))), (1.2, wave_(146.8, 73.4, 1.7, np.interp(t(1.7), [0, .5, 1.7], [0, .5, 0])))]), .55)
def bell(f, s=1.6, d=.5): return sum(a * np.sin(2 * np.pi * f * k * t(s)) * E(s, .004, d / k) for k, a in [(1, 1), (2.01, .4), (3.02, .18)])
save('dawn', lay(4.2, [(0, bell(293.7, 2.4, .9)), (.35, bell(440, 2.2, .8) * .8), (.8, bell(587.3, 2.4, .9) * .7), (1.5, bell(740, 2.4, .9) * .5)] + [(2.2 + i * .23, bell(2093 + 40 * (i % 2), .3, .06) * .12) for i in range(6)]), .45); save('buy', lay(.8, [(0, knock(420, .03, .1)), (.12, bell(880, .6, .15)), (.2, bell(1174.7, .6, .18))]), .42)
n = 8.4; w = low(N(n), 420) * (1 + .5 * np.sin(2 * np.pi * t(n) / 4)) * 2; save('wind', ring(w), .3, True)
save('lake', ring(low(N(n), 160) * 3 + lay(n, [(rng.uniform(.4, 7.4), wave_(rng.uniform(180, 420), rng.uniform(90, 200), .9, E(.9, .02, .2)) * .5) for _ in range(5)]) + band(N(n), 300, 700) * .25 * (1 + np.sin(2 * np.pi * t(n) / 4))), .34, True)
