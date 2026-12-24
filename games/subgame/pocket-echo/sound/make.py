# Computes every sound of the game with numpy; nothing recorded, nothing borrowed. python3 make.py <out folder>
import sys, wave, numpy as np
out = sys.argv[1]; SR = 32000; rng = np.random.default_rng(8)
def save(name, x, peak=0.7, fade=True):
    x = x / (np.abs(x).max() + 1e-9) * peak
    if fade: n = min(len(x), 400); x[-n:] *= np.linspace(1, 0, n)
    with wave.open(f'{out}/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
t = lambda s: np.arange(int(SR * s)) / SR
def low(x, f): X = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / np.sqrt(1 + (q / f) ** 6), len(x))
def band(x, a, b): return low(x, b) - low(x, a)
def N(s): return rng.standard_normal(int(SR * s))
def lay(n, parts):
    x = np.zeros(int(SR * n))
    for at, y in parts: i = int(at * SR); m = min(len(y), len(x) - i); x[i:i + m] += y[:m]
    return x
# A voice: harmonics of a gliding pitch, weighted by formants that glide too. Two people each: the one who shouts, the echo that answers.
def voice(s, pitch, F, amp, breath=.03, vib=.012):
    T = t(s); u = T / s; f0 = np.interp(u, *zip(*pitch)) * (1 + vib * np.sin(2 * np.pi * 5.5 * T) * np.minimum(1, u * 2)); ph = 2 * np.pi * np.cumsum(f0) / SR
    f1, f2, f3 = (np.interp(u, *zip(*[(p[0], p[1][k]) for p in F])) for k in range(3)); x = np.zeros(len(T))
    for n in range(1, 26):
        f = n * f0; g = np.exp(-((f - f1) / 110) ** 2) + .62 * np.exp(-((f - f2) / 150) ** 2) + .26 * np.exp(-((f - f3) / 260) ** 2) + .035 / n; x += g * np.sin(n * ph + n * n * .7) * (f < 7000)
    return (x + breath * band(N(s)[:len(T)], 500, 4000) * 2) * np.interp(u, *zip(*amp))
E1 = [(0, 0), (.06, 1), (.55, .85), (1, 0)]
V = [  # yo, hey, woo, roo, kok, mee
 (.42, [(0, 300), (.25, 372), (1, 296)], [(0, (300, 2250, 2900)), (.3, (480, 900, 2500)), (1, (430, 800, 2400))], E1),
 (.36, [(0, 400), (.4, 470), (1, 455)], [(0, (560, 1750, 2500)), (.5, (480, 1950, 2600)), (1, (330, 2250, 2900))], [(0, 0), (.1, 1), (.6, .8), (1, 0)]),
 (.55, [(0, 250), (.45, 330), (1, 350)], [(0, (300, 620, 2200)), (1, (330, 760, 2300))], [(0, 0), (.25, 1), (.7, .9), (1, 0)]),
 (.48, [(0, 262), (.5, 262), (1, 196)], [(0, (320, 1250, 1650)), (.3, (340, 900, 2100)), (1, (320, 720, 2200))], [(0, 0), (.08, .6), (.14, .25), (.2, .7), (.26, .3), (.34, 1), (.7, .8), (1, 0)]),
 (.20, [(0, 520), (1, 392)], [(0, (640, 1150, 2600)), (1, (560, 980, 2500))], [(0, 1), (.4, .8), (.72, .1), (1, 0)]),
 (.46, [(0, 523), (.3, 587), (1, 587)], [(0, (260, 1100, 2300)), (.22, (300, 2300, 3000)), (1, (290, 2350, 3050))], E1)]
for i, (s, p, F, a) in enumerate(V):
    x = voice(s, p, F, a); 
    if i == 4: x = lay(s, [(0, band(N(.02), 900, 4000) * np.exp(-t(.02) / .003) * 6 * np.abs(x).max()), (.008, x)])
    save(f'v{i}', x, .62)
    # The echo: higher, smaller, blurred at its end by the valley.
    y = voice(s * 1.12, [(q, f * 1.5) for q, f in p], [(q, tuple(v * 1.16 for v in f)) for q, f in F], a, .05, .02); z = lay(s * 1.12 + .75, [(0, y)] + [(d, low(y, c) * g) for d, g, c in [(.11, .34, 2600), (.19, .26, 1900), (.29, .19, 1500), (.41, .13, 1200), (.55, .08, 900)]]); save(f'e{i}', z, .55)
E = lambda T, a, d: np.minimum(1, T / a) * np.exp(-T / d)
def bell(f, s, d): T = t(s); return sum(a * np.sin(2 * np.pi * f * k * T) * np.exp(-T * k / d) for k, a in [(1, 1), (2.76, .28), (5.4, .1)]) * np.minimum(1, T / .003)
save('tap', np.sin(2 * np.pi * 740 * t(.07)) * E(t(.07), .002, .016), .35); save('dull', np.sin(2 * np.pi * 170 * t(.16)) * E(t(.16), .002, .035) + .3 * low(N(.16), 600) * E(t(.16), .001, .01), .5)
T = t(.22); save('undo', np.sin(2 * np.pi * np.cumsum(620 - 900 * T) / SR) * E(T, .005, .06), .35)
T = t(2.2); save('sleep', band(N(2.2), 200, 1100) * np.sin(np.pi * T / 2.2) ** 2 + .5 * lay(2.2, [(0, bell(523, 1.6, .5)), (.35, bell(440, 1.6, .5)), (.7, bell(349, 1.5, .6))]), .4)
save('right', lay(.7, [(0, bell(880, .5, .16)), (.09, bell(1318.5, .6, .22))]), .4)
T = t(.7); save('odd', voice(.6, [(0, 392), (.4, 420), (.7, 350), (1, 392)], [(0, (300, 800, 2400)), (1, (420, 1100, 2500))], [(0, 0), (.15, .8), (.7, .6), (1, 0)], .04, .03), .4)
save('home', lay(3.4, [(i * .17, bell(f, 2.4, .7)) for i, f in enumerate([392, 493.9, 587.3, 784, 987.8])] + [(1.1, voice(1.5, [(0, 294), (1, 294)], [(0, (480, 900, 2500)), (1, (640, 1100, 2500))], [(0, 0), (.4, .5), (1, 0)], .08) * .4)]), .5)
for i, f in enumerate([784, 987.8, 1174.7]): save(f'star{i+1}', lay(.8, [(0, bell(f, .7, .25)), (.03, bell(f * 2, .4, .1) * .3)]), .45)
save('clap', lay(.35, [(0, band(N(.12), 700, 5000) * E(t(.12), .001, .018)), (.012, band(N(.1), 900, 4000) * E(t(.1), .001, .02) * .8)]), .6)
save('take', lay(.9, [(i * .06, bell(f, .6, .18)) for i, f in enumerate([659.3, 784, 987.8, 1318.5])]), .42); save('page', band(N(.3), 1500, 6000) * np.sin(np.pi * t(.3) / .3) ** 2, .25)
n = N(6); X = np.fft.rfft(n); q = np.fft.rfftfreq(len(n), 1 / SR); X *= np.exp(-((np.log(q + 1) - np.log(320)) / .7) ** 2); x = np.fft.irfft(X, len(n)); T = t(6); x *= .75 + .25 * np.sin(2 * np.pi * T / 6) * np.sin(2 * np.pi * 2 * T / 6); save('wind', x, .4, False)
