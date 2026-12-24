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

def thud(f, d, soft, s=.32): return np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t(s) / .02))) / SR) * E(s, .004, d) + low(N(s), soft) * E(s, .003, d * .45) * 1.5
for i, (f, d, q) in enumerate([(92, .06, 700), (68, .085, 480), (84, .055, 620), (128, .038, 1300), (98, .06, 800)]): save(f'pat{i}', thud(f, d, q), .62)
def air(s, a, b, up): T = t(s) / s; e = np.sin(np.pi * T ** (.8 if up else .55)) ** 1.6; x = band(N(s), a, b); return x * e
for i, s in enumerate([.3, .42, .56]): save(f'in{i}', air(s, 900, 2600, 1), .16); save(f'out{i}', air(s * 1.15, 450, 1500, 0), .2)
T = t(8); w = lambda f, a, k: a * np.sin(2 * np.pi * round(f * 8) / 8 * T + k) * (1 + .25 * np.sin(2 * np.pi * k / 8 * T))
hum = sum(w(f, a, k) for f, a, k in [(98, 1, 1), (146.75, .6, 2), (196, .45, 3), (246.9, .3, 1), (293.6, .2, 2), (370, .1, 3)]); hum = hum / np.abs(hum).max() * .4
with wave.open(f'{out}/hum.wav', 'wb') as q: q.setnchannels(1); q.setsampwidth(2); q.setframerate(SR); q.writeframes((hum * 32767).astype('<i2').tobytes())
save('tap', thud(300, .02, 1500, .1), .28); save('gasp', lay(.5, [(0, air(.24, 1200, 4200, 1)), (.05, np.sin(2 * np.pi * np.cumsum(420 + 500 * t(.22)) / SR) * E(.22, .02, .06) * .5)]), .3)
save('hic', lay(.4, [(0, np.sin(2 * np.pi * np.cumsum(480 + 1500 * t(.09)) / SR) * E(.09, .004, .05)), (.1, low(N(.06), 900) * E(.06, .002, .02))]), .34)
bel = lambda f, s=1.6, d=.5: sum(a * np.sin(2 * np.pi * f * k * t(s)) * E(s, .012, d / k) for k, a in [(1, 1), (2, .18), (3.01, .06)])
save('asleep', lay(4, [(i * .42, bel(f, 2.4, .8) * (1 - i * .12)) for i, f in enumerate([587.3, 493.9, 440, 370, 293.7])]), .3); save('wake', lay(1, [(0, bel(523, .5, .12)), (.13, bel(659, .5, .12)), (.26, bel(988, .7, .16))]), .3)
save('door', lay(1.1, [(0, band(N(.7), 200, 900) * np.sin(np.pi * t(.7) / .7) * .5), (.72, thud(120, .04, 900, .2))]), .3); save('stitch', lay(.3, [(0, band(N(.2), 1500, 5000) * np.sin(np.pi * t(.2) / .2) ** 2), (.17, thud(240, .02, 1800, .1) * .8)]), .24); save('done', lay(2, [(0, bel(440)), (.16, bel(554.4)), (.34, bel(659.3))]), .3)
save('wheel', lay(.4, [(0, thud(150, .03, 1500, .16)), (.11, thud(130, .035, 1200, .18) * .8)]), .3)
save('steps', lay(2.4, [(i * .27, thud(105 if i % 2 else 120, .045, 600, .2) * (.5 + .5 * np.sin(np.pi * (i + .5) / 9))) for i in range(9)]), .34)
save('dog', lay(2.2, [(b + i * .1, band(N(.08), 900, 4200) * E(.08, .004, .025)) for b in (0, .75, 1.5) for i in range(5)]), .26)
save('phone', lay(2.4, [(b, np.sign(np.sin(2 * np.pi * 145 * t(.42))) * .4 * np.minimum(1, t(.42) / .02) + low(N(.42), 500) * .8) for b in (0, .62, 1.24, 1.86)]), .2)
save('bridge', lay(2.8, [(i * .2, thud(82, .07, 900, .3) + band(N(.3), 300, 1800) * E(.3, .01, .1) * .5) for i in range(13)]) * np.pad(np.sin(np.pi * t(2.8) / 2.8) ** .5, 0), .36)
save('tunnel', low(N(2.8), 420) * np.sin(np.pi * t(2.8) / 2.8) + np.sin(2 * np.pi * 61 * t(2.8)) * np.sin(np.pi * t(2.8) / 2.8) * .15, .4)
save('piano', lay(2.6, [(i * .21, sum(a * np.sin(2 * np.pi * f * k * t(.5)) * E(.5, .003, .13 / k) for k, a in [(1, 1), (2, .5), (3, .25), (4, .1)])) for i, f in enumerate([261.6, 293.7, 329.6, 349.2, 392, 349.2, 311.1, 293.7, 329.6, 261.6])]), .26)
save('boom', lay(2.8, [(b, thud(48, .22, 260, .9)) for b in (0, .8, 1.15, 1.9)] + [(b + .35, band(N(.5), 2000, 6000) * E(.5, .05, .12) * .12) for b in (0, 1.15)]), .42)
save('rain', lay(3, [(a, band(N(.03), 1500, 6000) * E(.03, .001, .007) * rng.uniform(.3, 1)) for a in np.sort(rng.uniform(0, 2.9, 170))] + [(0, band(N(3), 800, 3500) * np.sin(np.pi * t(3) / 3) * .09)]), .3)
cro = lambda f: sum((np.sin(2 * np.pi * f * t(.05)) + .5 * np.sin(4 * np.pi * f * t(.05))) .tolist() and [0]) if False else np.concatenate([(np.sin(2 * np.pi * f * t(.028)) + .5 * np.sin(4 * np.pi * f * t(.028))) * np.sin(np.pi * t(.028) / .028) for _ in range(8)])
save('frog', lay(2.8, [(i * .34, cro(520 if i % 2 else 390)) for i in range(8)]), .24)
save('tape', lay(1.8, [(0, band(N(1.1), 900, 5200) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 63 * t(1.1)))) * np.minimum(1, t(1.1) / .1)), (1.2, band(N(.1), 700, 5000) * E(.1, .001, .02) * 2)]), .22)
