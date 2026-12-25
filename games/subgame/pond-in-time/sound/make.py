# Every sound of Pond in Time, computed. python3 make.py ../assets/sfx
from snd import *
common()
def croak(f, s, rate, form, bright=.5, bend=0., seed=1):
    """A throat that opens `rate` times a second: a pulsed tone through two hollow spaces."""
    T = t(s); u = T / s; ph = np.cumsum(f * (1 + bend * np.sin(np.pi * u)) * np.ones(len(T))) / SR; x = sum(np.sin(2 * np.pi * k * ph) * bright ** (k - 1) for k in range(1, 9)); p = np.clip(np.sin(np.pi * ((rate * T) % 1)), 0, 1) ** .7 if rate else 1; y = x * p; y = low(y, form[1] * 1.5) + 1.1 * band(y, form[0] * .7, form[0] * 1.4); return y * np.minimum(1, T / .012) * np.minimum(1, (s - T) / .07) * (.6 + .4 * np.sin(np.pi * u))
# Twelve voices, each in its own place between low and high, all shorter than half a beat.
V = [(196, .30, 26, (520, 1300), .62, .06), (98, .42, 19, (300, 800), .66, -.04), (392, .20, 34, (950, 2400), .5, .12), (147, .44, 15, (420, 1000), .6, -.08), (523, .24, 0, (1100, 2600), .3, .02), (294, .16, 0, (800, 2000), .55, .05), (587, .30, 40, (1300, 3000), .35, .04), (123, .36, 23, (380, 950), .7, .04), (349, .28, 28, (900, 2100), .45, -.1), (784, .26, 0, (1700, 3600), .22, .16), (165, .40, 30, (330, 700), .4, 0), (440, .34, 22, (1000, 2300), .5, .08)]
for i, (f, s, r, fo, br, be) in enumerate(V): save(f'v{i}', croak(f, s, r, fo, br, be, i), .5)
def plop(f, s=.22, a=1): T = t(s); return a * np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.minimum(1, T / .1))) / SR) * np.exp(-T / .05)
save('up', lay(.25, [(0, plop(330, .2, .8))]), .35); save('down', lay(.4, [(0, plop(210)), (.05, .5 * plop(420)), (.1, .3 * band(N(.2), 600, 2600) * E(t(.2), .005, .06))]), .45)
save('lead', lay(.5, [(0, ring(880, .4, .1)), (.03, .5 * plop(500))]), .28); save('lamp', lay(1.2, [(0, .6 * band(N(.25), 1500, 5000) * E(t(.25), .02, .08)), (.12, ring(659, .9, .25)), (.2, .7 * ring(988, .9, .25))]), .35)
save('fly', ring(1318, .4, .1), .22); save('buy', lay(.6, [(0, ring(784, .4, .12)), (.1, ring(1047, .45, .14)), (.02, .3 * plop(300))]), .35)
save('tub', lay(.9, [(k * .13, plop(260 + 60 * (k % 3), .2, .7)) for k in range(5)]), .4); save('hush', band(N(1.2), 300, 1400) * np.sin(np.pi * t(1.2) / 1.2) ** 2, .25)
save('drop', lay(.25, [(0, plop(760, .16, .7))]), .3); save('good', lay(3, [(a * .22, ring(f, 1.9, .6)) for a, f in enumerate([330, 392, 494, 659, 784])]), .4); save('nearly', lay(1.4, [(0, ring(440, .9, .3)), (.3, ring(392, 1.0, .35))]), .3)
save('end', lay(6.5, [(a * .5, ring(f, 2.8, 1.0)) for a, f in enumerate([262, 330, 392, 494, 392, 587, 494, 659, 523, 392])]), .38)
w = .35 * loop_noise(8, 300, .8, (2, .5)); n = len(w); T = np.arange(n) / SR
for f, d, ph in [(3900, 6, 0), (4300, 5, 1.7)]:
    w += .09 * np.sin(2 * np.pi * f * T) * np.clip(np.sin(2 * np.pi * d * T + ph), 0, 1) * np.clip(np.sin(2 * np.pi * T / 4 + ph), 0, 1)
save('night', w, .3, False)
hum = sum(np.sin(2 * np.pi * f * T) * a * (1 + .3 * np.sin(2 * np.pi * T * m / 8)) for f, a, m in [(65.5, 1, 1), (98, .7, 2), (131, .4, 3), (196.5, .16, 1)]); save('hum', hum, .3, False)
r = loop_noise(8, 1800, .8, (3, .3)); q = np.random.default_rng(3)
for _ in range(130):
    y = plop(500 + 900 * q.random(), .08, .25 * q.random()); i = int(q.random() * (len(r) - len(y))); r[i:i + len(y)] += y
save('rain', r, .32, False)
