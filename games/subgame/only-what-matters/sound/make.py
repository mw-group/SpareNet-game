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

def xyl(f, s=.9, d=.16):
    """A small wooden bar: the fundamental, its fourth harmonic and a knock."""
    return (np.sin(2 * np.pi * f * t(s)) * E(s, .001, d) + .28 * np.sin(2 * np.pi * f * 3.93 * t(s)) * E(s, .001, d * .3) + .5 * band(N(s), 900, 3000) * E(s, .0005, .006))
S = [0, 2, 4, 7, 9, 12, 14, 16]; F = lambda k: 392. * 2 ** (k / 12)
for i, k in enumerate(S): save(f'n{i}', xyl(F(k)), .5)
def thud(f, d, soft, s=.3): return np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-t(s) / .02))) / SR) * E(s, .002, d) + low(N(s), soft) * E(s, .002, d * .4)
save('sour', xyl(F(1), 1.1) + .9 * xyl(F(1) * 1.035, 1.1) + .5 * xyl(F(6.4), 1.1), .5)
save('cloth', band(N(.34), 700, 5200) * (np.minimum(1, t(.34) / .03) * E(.34, .03, .08)), .36)
T = t(.36); f = 210 * (1 + .45 * (T / .36) ** 2); ph = 2 * np.pi * np.cumsum(f) / SR; save('huh', low(sum(np.sin(k * ph) / k ** 1.4 for k in range(1, 9)), 1300) * np.minimum(1, T / .03) * np.minimum(1, (.36 - T) / .08), .42)
save('tea', lay(.9, [(0, band(N(.5), 900, 2600) * E(.5, .1, .16) * .6), (.5, xyl(1568, .4, .05))]), .34)
T = t(.8); save('door', lay(1.1, [(0, low(sum(np.sign(np.sin(2 * np.pi * np.cumsum(70 + 60 * T / .8 + 8 * np.sin(31 * T)) / SR * k)) / k for k in (1, 2)), 900) * np.sin(np.pi * T / .8) * .5), (.72, thud(95, .06, 700))]), .44)
save('tock', lay(.5, [(0, thud(260, .03, 1800)), (.16, thud(260, .03, 1800))]), .46)
save('oops', lay(1.5, [(0, thud(80, .12, 900, .5) * 1.3)] + [(.12 + .09 * i + .02 * (i % 3), xyl(F(rng.integers(-5, 14)), .5, .06) * .6 + .5 * np.r_[thud(180 + 40 * (i % 4), .03, 2400, .2), np.zeros(int(SR * .5) + 1)][:len(t(.5))]) for i in range(11)]), .56)
T = t(.55); f = 520 + 260 * np.sin(np.pi * T / .55) ** 1.5; ph = 2 * np.pi * np.cumsum(f) / SR; save('cat', band(sum(np.sin(k * ph) / k for k in range(1, 9)), 500, 3400) * np.sin(np.pi * T / .55) ** .7, .34)
save('home', lay(2.2, [(i * .13, xyl(F(k), 1.4, .3)) for i, k in enumerate([0, 4, 7, 12, 16, 19])]), .5); save('lost', lay(1.8, [(i * .24, xyl(F(k) / 2, 1, .2)) for i, k in enumerate([12, 9, 7, 2])]), .46)
save('room', lay(1.6, [(0, thud(130, .08, 900)), (.18, xyl(F(7))), (.3, xyl(F(12))), (.42, xyl(F(16), 1.1, .3))]), .5); save('tap', thud(620, .012, 3000, .07), .32)
