# Every sound of Chimney Shift, computed. python3 make.py ../assets/sfx
from snd import *
common()
def clack(f, n, gap, seed=1):
    """Two dry boards meeting quickly: a stork's beak."""
    r = np.random.default_rng(seed); return lay(n * gap + .25, [(k * gap * (1 - .25 * k / n), (.55 + .45 * np.sin(np.pi * (k + 1) / (n + 1))) * lay(.09, [(0, knock(f * (1 + .03 * r.random()), .07, .011, .7)), (0, .4 * ring(f * 2.7, .06, .01))])) for k in range(n)])
save('clack0', clack(520, 9, .075), .55); save('clack1', clack(690, 9, .068, 2), .5)
save('swap', lay(1.5, [(0, clack(520, 7, .08)), (.3, clack(690, 8, .07, 3)), (.72, .8 * ring(587, .6, .18)), (.86, .8 * ring(880, .6, .2))]), .55)
save('peck', clack(600, 4, .05, 4), .55)
save('catch', lay(.3, [(0, knock(420, .08, .015, .6)), (.05, .5 * ring(1175, .22, .06))]), .5); save('miss', lay(.12, [(0, knock(300, .1, .014, .5))]), .22); save('moth', ring(1760, .12, .03), .18)
def whoosh(s, lo, hi, a=1): T = t(s); return a * band(N(s), lo, hi)[:len(T)] * np.sin(np.pi * np.minimum(1, T / s)) ** 1.4
save('leave', lay(1.0, [(k * .22, whoosh(.24, 200, 1500, 1 - k * .15)) for k in range(4)]), .5); save('lift', whoosh(.8, 500, 2600), .22)
def caw(f, s, seed): return voice(s, [(0, f), (.2, f * 1.12), (1, f * .82)], [(0, (800, 1500, 2700)), (1, (650, 1250, 2500))], [(0, 0), (.08, 1), (.7, .8), (1, 0)], .45, .03)
save('crow', lay(1.0, [(0, caw(300, .32, 1)), (.45, caw(285, .38, 2))]), .42); save('steal', lay(.7, [(0, caw(350, .22, 3)), (.2, whoosh(.4, 300, 1800))]), .42)
def cheep(f, s=.16): T = t(s); y = np.sin(2 * np.pi * np.cumsum(f * (1 + .28 * np.sin(np.pi * T / s))) / SR); return y * np.sin(np.pi * T / s)
save('cheeps', lay(.9, [(a, .8 * cheep(f)) for a, f in [(0, 1700), (.14, 1950), (.24, 1800), (.42, 2050), (.52, 1750), (.66, 1900)]]), .32); save('cheep', lay(.4, [(0, cheep(1500, .2)), (.18, .7 * cheep(1600, .16))]), .45)
save('egg', lay(.4, [(0, knock(260, .12, .03, .4)), (.14, .5 * knock(340, .1, .02, .4))]), .4); save('cold', lay(.7, [(0, ring(440, .6, .15)), (.18, ring(370, .5, .16))]), .28)
save('eat', lay(.5, [(0, knock(380, .08, .02, .4)), (.12, knock(330, .08, .02, .4)), (.26, .6 * sine(240, .16, .01, .05, .8))]), .42)
save('tired', lay(.8, [(0, whoosh(.7, 250, 900))]), .3); save('sun', lay(1.0, [(0, ring(988, .8, .25)), (.1, .6 * ring(1318, .8, .25))]), .2)
save('bell', lay(1.8, [(k * .22, ring(1244, 1.0, .3, ((1, .7), (2.4, .3)))) for k in range(5)]), .34); save('smoke', whoosh(1.4, 90, 500), .5); save('push', lay(.9, [(k * .16, knock(170 + 20 * k, .15, .03, .7)) for k in range(5)]), .5)
save('done', lay(2.4, [(a * .2, ring(f, 1.5, .45)) for a, f in enumerate([392, 494, 587, 784])] + [(1.0, .5 * clack(600, 6, .07, 6))]), .42); save('sleep', lay(1.8, [(a, .7 * cheep(f, .24)) for a, f in [(0, 700), (.3, 640), (.8, 680), (1.15, 600)]]), .28)
save('buy', lay(.6, [(0, whoosh(.3, 1200, 5000, .6)), (.15, ring(784, .4, .12))]), .4); save('flew', lay(3.4, [(a * .24, ring(f, 2.0, .6)) for a, f in enumerate([330, 392, 494, 587, 659, 784, 988])]), .4)
save('end', lay(6, [(a * .42, ring(f, 2.6, .9)) for a, f in enumerate([392, 587, 494, 659, 587, 784, 740, 587, 659, 784])]), .4)
w = loop_noise(9, 380, .8, (2, .5)); n = len(w)
for at, f in [(1.1, 2600), (1.35, 2900), (3.9, 2300), (6.2, 3100), (6.4, 2800), (6.6, 3100)]:
    y = .28 * cheep(f, .12); i = int(at * SR); w[i:i + len(y)] += y
save('village', w, .3, False); save('wind', loop_noise(7, 520, 1, (3, .7)), .34, False)
