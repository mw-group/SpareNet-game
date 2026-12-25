# Every sound of Not the Warmest Thing, computed. python3 make.py ../assets/sfx
from snd import *
common(); r = np.random.default_rng(7)
def crunch(s, n, f=2600, seed=1):
    q = np.random.default_rng(seed); return lay(s, [(a, (.3 + .7 * q.random()) * band(N(.03), f * (.6 + .5 * q.random()), f * 2.2) * E(t(.03), .001, .008)) for a in np.sort(q.random(n)) * (s - .05)])
save('step', lay(.24, [(0, knock(120, .2, .03, .8)), (.02, .22 * band(N(.08), 300, 900) * E(t(.08), .004, .025))]), .34)
save('frost', lay(.6, [(0, crunch(.24, 16, 3000, 2)), (.28, .8 * crunch(.28, 18, 2500, 3)), (0, .3 * low(N(.5), 240) * E(t(.5), .05, .15))]), .4)
save('search', lay(.55, [(0, .7 * knock(300, .1, .015, .6)), (.12, .5 * band(N(.22), 500, 2200) * E(t(.22), .04, .07)), (.36, .6 * knock(230, .14, .02, .8))]), .38)
save('took', lay(.9, [(0, knock(900, .1, .02, .4)), (.06, ring(523, .8, .24)), (.17, .8 * ring(784, .7, .24))]), .4)
def crackle(s, n, seed): q = np.random.default_rng(seed); return lay(s, [(a, (.2 + .8 * q.random() ** 3) * band(N(.02), 700, 6000) * E(t(.02), .0006, .003 + .004 * q.random())) for a in q.random(n) * (s - .03)])
save('light', lay(1.4, [(0, .6 * knock(180, .2, .03, .8)), (.12, .9 * low(N(1.2), 520) * E(t(1.2), .12, .4)), (.1, crackle(1.2, 40, 5))]), .42)
save('match', lay(.7, [(0, .7 * band(N(.3), 1800, 7000) * E(t(.3), .03, .08)), (.12, .5 * low(N(.5), 700) * E(t(.5), .04, .16))]), .36)
save('kettle', lay(.5, [(0, ring(410, .4, .06, ((1, 1), (2.7, .5), (4.9, .25)))), (.03, .4 * knock(200, .15, .03, .6))]), .36)
T = t(1.6); save('boil', (.5 * np.sin(2 * np.pi * np.cumsum(np.interp(T, [0, .5, 1.6], [1500, 2250, 2300]) * (1 + .004 * np.sin(2 * np.pi * 9 * T))) / SR) + .3 * band(N(1.6), 1500, 5000)[:len(T)]) * np.interp(T, [0, .4, 1.1, 1.6], [0, .8, .7, 0]), .22)
save('out', lay(1.5, [(0, .9 * band(N(1.0), 1500, 6000) * E(t(1.0), .01, .22)), (.0, .5 * low(N(.7), 300) * E(t(.7), .02, .2)), (.5, .25 * crackle(.8, 10, 9)), (.9, .4 * ring(196, .5, .2))]), .42)
T = t(.7); save('creak', lay(.8, [(0, .6 * band(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(T, [0, .3, .7], [34, 58, 40])) / SR)) * (1 + .4 * N(.7)[:len(T)]), 380, 1500) * np.interp(T, [0, .1, .5, .7], [0, 1, .6, 0]))]), .26)
T = t(1.6); save('turn', lay(1.7, [(0, sum(a * np.sin(2 * np.pi * f * T) for f, a in ((98, 1), (104, .8), (196, .3))) * np.interp(T, [0, .5, 1.6], [0, 1, 0])), (.1, .25 * crunch(.8, 22, 3400, 8))]), .4)
T = t(1.8); save('hug', lay(1.9, [(0, .8 * low(N(1.8), 260)[:len(T)] * np.interp(T, [0, .3, 1.8], [0, 1, 0])), (.0, .4 * crunch(1.0, 40, 3600, 11)), (.1, .3 * np.sin(2 * np.pi * 87 * T) * np.interp(T, [0, .4, 1.8], [0, 1, 0]))]), .5)
save('shiver', lay(.9, [(k * .085, .5 * knock(1500 + 200 * (k % 2), .03, .005, .3)) for k in range(9)]), .3)
save('buy', lay(.8, [(k * .06, .6 * knock(240 + 70 * r.random(), .12, .02, .9)) for k in range(4)] + [(.32, ring(659, .45, .16))]), .4)
save('end', lay(4.2, [(k * .52, .8 * ring(f, 2.4, .8)) for k, f in enumerate([262, 330, 392, 330, 440])] + [(0, .4 * ring(131, 3, 1.1))]), .4)
w = loop_noise(12, 260, 1, (2, .6)) + .3 * loop_noise(12, 900, .7, (3, .9)); save('wind', w, .36, False)
f = .5 * loop_noise(8, 180, 1, (3, .3)); q = np.random.default_rng(21)
for a in q.random(120) * 7.9:
    y = (.2 + q.random() ** 3) * band(N(.02), 700, 6000) * E(t(.02), .0006, .004); i = int(a * SR); f[i:i + len(y)] += y[:max(0, len(f) - i)]
save('fire', f, .36, False)
