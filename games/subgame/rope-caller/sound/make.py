# Every sound of The Rope Caller, computed. python3 make.py ../assets/sfx
from snd import *
common()
A = (760, 1250, 2600); O_ = (480, 850, 2500); E_ = (480, 1900, 2600); I = (300, 2200, 3000); SCH = (400, 1500, 2400)
def shout(s, f, F, k=1.0, br=.05): return voice(s, [(0, f * .92), (.15, f * 1.12), (.6, f * 1.05), (1, f * .8)], F, [(0, 0), (.05, 1), (.55, .85), (1, 0)], br, .01)
# The caller, in three languages: Heave / yoisho / hei.
save('lead0', lay(.6, [(0, .5 * band(N(.06), 800, 3000) * E(t(.06), .01, .03)), (.04, shout(.5, 175, [(0, I), (.25, I), (.6, (330, 1900, 2700)), (1, (300, 1200, 2300))]))]), .75)
save('lead1', lay(.75, [(0, shout(.22, 165, [(0, I), (.35, O_), (1, O_)])), (.2, shout(.14, 185, [(0, (420, 1500, 2500)), (1, I)])), (.33, .5 * band(N(.09), 2200, 7000) * E(t(.09), .02, .05)), (.38, shout(.34, 190, [(0, I), (.25, O_), (1, O_)]))]), .75)
save('lead2', lay(.5, [(0, .45 * band(N(.07), 700, 3500) * E(t(.07), .01, .04)), (.04, shout(.42, 195, [(0, E_), (.4, E_), (1, I)]))]), .75)
def crew(n, seed):
    r = np.random.default_rng(seed); return lay(.8, [(.03 * r.random(), (.7 + .3 * r.random()) * shout(.45 + .2 * r.random(), 105 + 130 * r.random(), [(0, O_), (.5, A), (1, O_)], br=.12)) for _ in range(n)])
save('ho8', crew(8, 1), .85); save('ho5', crew(5, 2), .65); save('ho2', crew(2, 3), .4)
save('other', shout(.4, 130, [(0, A), (1, O_)]), .5)
T = t(1.5); u = T / 1.5; save('in', sum(np.roll(band(N(1.5), 500 + 90 * k, 2600 + 200 * k), k * 700) for k in range(5)) * np.sin(np.pi * np.minimum(1, u * 1.02)) ** .8 * (.35 + u), .5)
save('tug', lay(.7, [(k * .035, .7 * shout(.4, 92 + 11 * k, [(0, (300, 700, 2200)), (1, (260, 640, 2200))], br=.2)) for k in range(5)]), .5)
save('thud', lay(.6, [(0, drum(58, .45, .13, .4)), (.03, .5 * band(N(.4), 200, 2200) * E(t(.4), .004, .09)), (.09, .5 * drum(75, .3, .08, .4))]), .8)
save('slide', swish(.4, 400, 3200, .25), .45); save('glance', lay(.4, [(0, ring(1568, .3, .07)), (.07, ring(2093, .3, .09))]), .3)
save('stamp', lay(.4, [(0, drum(82, .35, .09, .7))]), .8); save('bell', lay(2.4, [(k * .42, ring(660, 1.6, .5, ((1, 1), (2.0, .5), (3.01, .35), (4.2, .2)))) for k in range(3)]), .6)
T = t(.55); save('whistle', np.sin(2 * np.pi * np.cumsum(2350 + 90 * np.sign(np.sin(2 * np.pi * 27 * T))) / SR) * np.interp(T, [0, .02, .42, .55], [0, 1, .9, 0]) + .15 * band(N(.55), 1800, 4000)[:len(T)], .3)
def people(s, seed, f0, up, F):
    r = np.random.default_rng(seed); x = lay(s, [(r.random() * .25, (.4 + .6 * r.random()) * voice(s * (.6 + .3 * r.random()) - .1, [(0, f), (.3, f * up), (1, f * (.85 if up < 1 else 1))], F, [(0, 0), (.15, 1), (.6, .8), (1, 0)], .15, .02)) for f in f0 * (1 + r.random(11) * 1.3)]); return x
save('cheer', people(1.8, 5, 170, 1.3, [(0, (400, 1500, 2600)), (.3, A), (1, A)]) + .8 * lay(1.8, [(a, .5 * band(N(.03), 900, 5000) * E(t(.03), .001, .008)) for a in np.random.default_rng(8).random(90) * 1.5 + .2]), .65)
save('aww', people(1.4, 6, 140, .75, [(0, A), (.5, O_), (1, (380, 800, 2400))]), .5)
save('fall', lay(.9, [(a, b * drum(60 + 30 * b, .3, .08, .6)) for a, b in zip([0, .06, .11, .19, .24, .33, .41, .5], [.9, .5, .7, .6, .9, .5, .7, 1])]), .75)
save('sack', lay(.7, [(0, drum(90, .3, .06, .9)), (.33, .8 * drum(80, .3, .06, .9))]), .5); save('blow', lay(.9, [(0, swish(.4, 500, 3000, .7)), (.42, swish(.42, 600, 3600, .7))]), .4); save('skip', lay(.95, [(k * .3, swish(.16, 900, 6000, .5)) for k in range(3)] + [(k * .3 + .15, .7 * knock(180, .12, .02, .7)) for k in range(3)]), .4)
def groan(s, f, wob): T = t(s); n = len(T); return sum(np.sin(2 * np.pi * np.round(f * k * s) / s * T + 2 * np.sin(2 * np.pi * wob * T / s + k)) / k for k in (1, 2, 3, 5)) 
c = groan(4, 71, 2) * (.35 + .65 * np.maximum(0, np.sin(2 * np.pi * np.arange(int(SR * 4)) / SR * 14)) ** 6) * (.5 + .5 * np.sin(2 * np.pi * np.arange(int(SR * 4)) / SR / 4 * 3)); save('creak', c + .3 * loop_noise(4, 900, .6), .35, False); save('creak1', c[:int(SR * 1.4)], .4)
save('crowd', loop_noise(6, 520, .8, (3, .4)) + .5 * loop_noise(6, 1500, .5, (2, .6)), .4, False)
# The little band far away: tuba, two horns, a drum. Sixteen beats at 112, ends where it starts.
B = 60 / 112; TOT = 16 * B; x = np.zeros(int(SR * TOT))
def horn(f, s, a): T = t(s); return a * sum(np.sin(2 * np.pi * f * k * T) / k ** 1.2 * np.exp(-((f * k - 700) / 900) ** 2) for k in range(1, 9)) * np.interp(T, [0, .03, s * .7, s], [0, 1, .7, 0])
def put(at, y):
    i = int(at * SR); idx = (np.arange(len(y)) + i) % len(x); np.add.at(x, idx, y)
G = 98.0; C_ = 130.8; D = 146.8
for b, r in enumerate([G, D / 2 * 2 / 2, G, D / 2, C_, G, C_, G, D / 2, D, D / 2, D, G, D / 2, G, G]): put(b * B, horn(r, B * .8, .9)); put(b * B, .5 * drum(70, .25, .07, .3)); put((b + .5) * B, .22 * band(N(.05), 2000, 7000) * E(t(.05), .001, .015))
for b, r in enumerate([G, G, G, G, C_, C_, C_, C_, D, D, D, D, G, G, G, G]):
    for q in (2.5, 3): put((b + .5) * B, horn(r * q * (1 if q != 2.5 else 2.52 / 2.5), B * .3, .28))
M = [(0, 392, 1), (1, 494, 1), (2, 587, 1.5), (3.5, 494, .5), (4, 523, 1), (5, 659, 1), (6, 784, 2), (8, 740, 1), (9, 587, .5), (9.5, 659, .5), (10, 740, 1), (11, 587, 1), (12, 784, 1.5), (13.5, 587, .5), (14, 494, .5), (14.5, 440, .5), (15, 392, 1)]
for a, f, s in M: put(a * B, horn(f, s * B * .92, .55))
save('band', low(x, 2600), .5, False)
save('end', lay(3.0, [(k * .26, horn(f, 2.4 - k * .26, .6)) for k, f in enumerate([196, 294, 392, 494, 587, 784])]), .5)
