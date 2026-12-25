# Every sound of Borrowed Holds, computed. python3 make.py ../assets/sfx
from snd import *
common()
def pat(f, s=.18, a=1, lo=300, hi=2500): T = t(s); return a * (.7 * np.sin(2 * np.pi * f * T * (1 - .25 * T / s)) * np.exp(-T / .035) + .6 * band(N(s), lo, hi) * np.exp(-T / .03))
save('grab0', lay(.3, [(0, pat(150)), (.03, .5 * pat(105))]), .5); save('grab1', lay(.3, [(0, .7 * band(N(.09), 2200, 6000) * E(t(.09), .004, .03)), (.05, .6 * pat(310))]), .4); save('grab2', lay(.3, [(0, pat(230)), (.045, .6 * pat(270))]), .45)
T = t(.28); save('grab3', lay(.35, [(0, .5 * np.sin(2 * np.pi * np.cumsum(520 + 260 * np.sin(np.pi * T / .28)) / SR) * E(T, .03, .12) + .25 * band(N(.28), 900, 3000) * E(T, .02, .1)), (.0, .5 * pat(130))]), .32)
save('spin', lay(.5, [(k * .05 * (1 + k * .12), .7 * knock(900 - 40 * k, .1, .02, .5)) for k in range(7)]), .35); save('tape', band(N(.32), 1200, 7000) * (np.sin(2 * np.pi * 46 * t(.32)) > -.2) * E(t(.32), .03, .16), .35); save('off', lay(.7, [(0, band(N(.12), 1500, 6000) * E(t(.12), .005, .04)), (.25, knock(420, .2, .05, .4)), (.42, .5 * knock(380, .2, .04, .4))]), .4)
save('chalk', lay(.55, [(0, .8 * band(N(.12), 500, 3500) * E(t(.12), .003, .03)), (.2, .9 * band(N(.14), 450, 3200) * E(t(.14), .003, .035)), (.22, .25 * band(N(.3), 2500, 7000) * E(t(.3), .04, .12))]), .4)
save('breath', lay(.95, [(0, .5 * band(N(.4), 700, 2600) * np.sin(np.pi * t(.4) / .4) ** 1.5), (.45, .7 * band(N(.5), 400, 1700) * np.sin(np.pi * t(.5) / .5) ** 1.3)]), .3); save('deep', lay(1.7, [(0, .5 * band(N(.7), 700, 2600) * np.sin(np.pi * t(.7) / .7) ** 1.5), (.75, .8 * band(N(.9), 300, 1500) * np.sin(np.pi * t(.9) / .9) ** 1.3)]), .35)
T = t(.7); save('slip', lay(1, [(0, .5 * np.sin(2 * np.pi * np.cumsum(760 * np.exp(-T * 1.7)) / SR) * E(T, .03, .4) + .3 * band(N(.7), 600, 2500) * E(T, .05, .3)), (.72, pat(110, .25))]), .4)
save('reach', .5 * band(N(.22), 500, 2200) * np.sin(np.pi * t(.22) / .22) ** 2, .2); save('steam', .5 * band(N(.4), 3000, 8000) * np.sin(np.pi * t(.4) / .4) ** 2, .15); save('leg', lay(.35, [(0, pat(180)), (.06, .5 * swish(.2, 800, 2000) if False else .5 * pat(240))]), .4); T = t(.6); save('swing', band(N(.6), 300, 2400) * np.sin(np.pi * T / .6) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 3 * T)), .3)
save('moved', lay(.9, [(k * .11, .6 * knock(500, .12, .03, .5)) for k in range(4)] + [(.55, pat(170, .25))]), .38); save('bell', lay(3.2, [(0, ring(1046, 3, .9)), (0, .5 * ring(1568, 2.4, .6)), (.16, .35 * ring(1050, 2.5, .8)), (0, .4 * knock(2100, .1, .02, .5))]), .5)
save('lost', lay(1.8, [(0, .7 * ring(784, 1.5, .5)), (.3, .6 * pat(150, .3)), (.6, .5 * pat(120, .3))]), .35); save('coin', lay(.6, [(0, ring(880, .4, .1)), (.09, ring(1175, .45, .13))]), .3); save('learn', lay(1.6, [(a * .13, ring(f, 1.1, .35)) for a, f in enumerate([523, 659, 784, 1046])]), .35); save('put', lay(.3, [(0, knock(620, .15, .04, .5)), (.07, .6 * knock(560, .15, .04, .5))]), .4)
for i, (f, r) in enumerate([(330, 1), (210, .85), (150, .75)]): save(f'talk{i}', lay(.55, [(k * .13, voice(.12, [(0, f * (1 + .12 * ((k * 7) % 3 - 1))), (.12, f * .95)], [(0, 600 * (1 + .2 * (k % 2)), 1500), (.12, 500, 1300)], [(0, 0), (.02, 1), (.09, .8), (.12, 0)])) for k in range(3)]) if False else lay(.55, [(k * .13, low(sum(np.sin(2 * np.pi * h * f * (1 + .12 * ((k * 7) % 3 - 1)) * t(.12)) / h for h in range(1, 7)), 1700 * r) * np.sin(np.pi * t(.12) / .12)) for k in range(3)]), .25)
# A slow low walk: single soft plucks far apart, eight seconds, and it goes round.
S = 8.0; n = int(S * SR); x = np.zeros(n)
def pl(at, f, a=1):
    y = a * sum(np.sin(2 * np.pi * f * k * t(1.6)) / k ** 1.8 * np.exp(-t(1.6) / (.55 / k ** .5)) for k in range(1, 6)) * np.minimum(1, t(1.6) / .008); i = np.arange(len(y)) + int(at * SR); np.add.at(x, i % n, y)
for at, f, a in [(0, 98, 1), (1.5, 123.5, .7), (2, 146.8, .8), (3.5, 98, .6), (4, 87.3, 1), (5.5, 110, .7), (6, 130.8, .8), (7, 146.8, .6), (7.5, 92.5, .6)]: pl(at, f, a)
for k in range(16): i = np.arange(int(.05 * SR)) + int((k * .5 + (.06 if k % 2 else 0)) * SR); x[i % n] += .05 * band(N(.05), 3000, 7000)[:len(i)] * E(t(.05), .003, .015)[:len(i)]
save('hall', x, .3, False)
H = np.zeros(int(1.0 * SR)); 
for at, a in [(0, 1), (.2, .7)]: y = a * np.sin(2 * np.pi * 58 * t(.22)) * np.exp(-t(.22) / .06); i = int(at * SR); H[i:i + len(y)] += y
save('heart', H, .4, False)
