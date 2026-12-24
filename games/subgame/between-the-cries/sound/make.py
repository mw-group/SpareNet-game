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

B = 60 / 110
VOW = {'a': (800, 1200, 2600), 'o': (460, 850, 2500), 'e': (500, 1800, 2600), 'i': (310, 2200, 3000), 'u': (340, 800, 2300)}
def voice(notes, size=1., rough=0., breathy=.06, vib=5.5, dur=None):
    """notes: (beat, beats, Hz, vowel). A cartoon voice: a buzz through three formants, everything on the beat."""
    n = dur or max(a + b for a, b, *_ in notes); x = np.zeros(int(SR * (n * B + .25)))
    for at, ln, f, v in notes:
        s = ln * B * .93; T = t(s); f0 = f * (1 + .06 * np.exp(-T / .03) - .02 * (T / s)) * (1 + .012 * np.sin(2 * np.pi * vib * T) * np.minimum(1, T / .2)); ph = 2 * np.pi * np.cumsum(f0) / SR
        src = sum(np.sin(k * ph) / k for k in range(1, 26) if k * f < SR * .42) + rough * np.sign(np.sin(ph * .5)) * .35 + breathy * rng.standard_normal(len(T)) * 3
        X = np.fft.rfft(src); q = np.fft.rfftfreq(len(src), 1 / SR); g = sum(a / (1 + ((q - c * size) / w) ** 2) for c, w, a in zip(VOW[v], (95, 120, 190), (1, .7, .32))) + .02
        y = np.fft.irfft(X * g, len(src)) * np.minimum(1, T / .012) * np.minimum(1, (s - T) / .05); i = int(at * B * SR); x[i:i + len(y)] += y
    return x
D = lambda k: 146.83 * 2 ** (k / 12)   # everything in D, five tones
save('cry0', voice([(0, .5, D(7), 'a'), (.5, .5, D(7), 'a'), (1, 2, D(12), 'e')], .92, .8), .62)
save('cry1', voice([(0, .6, D(4), 'a'), (.6, 1.4, D(2), 'o')], .95, 1.2, .12), .5)
save('cry2', sum(a * np.sin(2 * np.pi * D(19) * k * t(.46)) for k, a in [(1, 1), (2, .7), (3, .5), (4, .35), (5, .2)]) * np.minimum(1, t(.46) / .015) * np.minimum(1, (.46 - t(.46)) / .04), .4)
save('cry3', voice([(0, .5, D(9), 'u'), (.5, .5, D(12), 'i'), (1, .5, D(9), 'a'), (1.5, .5, D(7), 'a')], 1.), .5)
save('cry4', voice([(i * .5, .5, D(k), v) for i, (k, v) in enumerate([(16, 'o'), (19, 'a'), (16, 'e'), (14, 'i'), (16, 'a'), (19, 'u'), (21, 'e'), (19, 'i')])] + [(4, 1, D(16), 'e')], 1.18), .46)
save('cry5', voice([(0, .55, D(2), 'a')], 1.3, 2.6, .3, 24), .5)
save('cry6', lay(1.8, [(i * B, sum(a * np.sin(2 * np.pi * f * t(.5)) * E(.5, .001, d) for f, a, d in [(D(31), 1, .16), (D(31) * 2.32, .6, .09), (D(31) * 3.9, .4, .05), (D(12), .5, .05)])) for i in range(3)]), .42)
save('cry7', voice([(0, .5, D(14), 'i'), (.5, .5, D(16), 'a'), (1, .5, D(14), 'i'), (1.5, .5, D(21), 'a')], 1.25), .46)
save('cry8', sum(voice([(0, 8, D(k) * d, 'a')], z, 0, .03, 4.6 + i * .5) for i, (k, d, z) in enumerate([(0, 1, .95), (4, 1.003, 1.), (7, .997, 1.08), (12, 1.002, 1.15)])), .42)
save('cry9', lay(1.2, [(i * B * .5, sum(np.sin(2 * np.pi * f * t(.5)) * a * E(.5, .001, .12) for f, a in [(D(38), 1), (D(38) * 2.76, .4), (D(43), .5)])) for i in range(4)]), .3)
ME = {1: [(0, .45, 12, 'a'), (.45, .5, 9, 'i')], 2: [(0, .5, 9, 'a'), (.5, .5, 12, 'i'), (1, .9, 14, 'a')], 3: [(0, .5, 12, 'i'), (.5, .5, 14, 'a'), (1, .5, 16, 'o'), (1.5, 1.3, 19, 'a')], 4: [(0, .5, 12, 'a'), (.5, .5, 12, 'e'), (1, .5, 14, 'i'), (1.5, .5, 16, 'a'), (2, .5, 14, 'o'), (2.5, 1.4, 12, 'a')], 5: [(0, .5, 19, 'i'), (.5, .5, 16, 'a'), (1, .5, 14, 'o'), (1.5, .5, 16, 'e'), (2, 1, 12, 'a'), (3, .5, 14, 'a'), (3.5, .5, 16, 'u'), (4, .9, 19, 'a')], 6: [(0, .5, 12, 'o'), (.5, .5, 14, 'e'), (1, .5, 16, 'i'), (1.5, .5, 14, 'a'), (2, .5, 16, 'e'), (2.5, .5, 19, 'a'), (3, 1, 21, 'i'), (4, .5, 19, 'a'), (4.5, .5, 16, 'o'), (5, .9, 24, 'a')]}
for n, l in ME.items(): save(f'me{n}', voice([(a, b, D(k), v) for a, b, k, v in l], 1.12), .6)
def thud(f, d, soft, s=.32): return np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t(s) / .02))) / SR) * E(s, .003, d) + low(N(s), soft) * E(s, .002, d * .45) * 1.3
save('tick', knock(1250, .012, .07, .3) if 'knock' in globals() else np.sin(2 * np.pi * 1250 * t(.07)) * E(.07, .0008, .012), .3); save('tock', np.sin(2 * np.pi * 840 * t(.09)) * E(.09, .0008, .02), .36)
bel = lambda f, s=.7, d=.18: sum(a * np.sin(2 * np.pi * f * k * t(s)) * E(s, .003, d / k) for k, a in [(1, 1), (2.76, .3), (5.4, .1)])
save('come', lay(.5, [(i * .06, thud(240 + 40 * (i % 3), .02, 1500, .1)) for i in range(5)]), .3); save('tail', lay(1, [(0, bel(D(24))), (.07, bel(D(28))), (.14, bel(D(31), .8, .25))]), .36)
save('drown', voice([(0, .4, D(7), 'u'), (.4, .9, D(2), 'u')], 1.1, .3, .3), .4)
save('breath', band(N(.34), 800, 3800) * np.sin(np.pi * t(.34) / .34) ** 1.4, .3); save('puff', band(N(.14), 400, 1800) * E(.14, .01, .04), .26); save('swap', lay(.35, [(0, band(N(.12), 1500, 6000) * E(.12, .01, .03)), (.12, thud(300, .02, 2200, .1))]), .34); save('tap', thud(420, .015, 2600, .08), .34)
save('buy', lay(.8, [(0, bel(1568, .3, .06)), (.09, bel(2093, .4, .09))]), .36)
save('won', lay(3, [(i * B * .5, voice([(0, .5, D(k), 'a')], z)) for z in (1., 1.15) for i, k in enumerate([12, 14, 16, 19])] + [(2 * B, voice([(0, 2.6, D(k), 'e')], 1.05)) for k in (12, 16, 19, 24)]), .5); save('lost', voice([(0, .5, D(9), 'a'), (.5, .5, D(7), 'a'), (1, .5, D(4), 'a'), (1.5, 1.6, D(2), 'u')], 1.05), .42)
