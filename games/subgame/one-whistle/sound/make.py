# Every sound of Two Dogs, One Whistle, computed. python3 make.py ../assets/sfx
from snd import *
common()
def blow(s, pts, a=1.0, trill=0):
    """A shepherd's whistle: a clear tone with a little breath in it. pts = (part of the time, Hz)."""
    T = t(s); u = T / s; f = np.interp(u, *zip(*pts)); f = f * (1 + .006 * np.sin(2 * np.pi * 6 * T) + trill * np.sign(np.sin(2 * np.pi * 24 * T))); ph = 2 * np.pi * np.cumsum(f) / SR; n = band(N(s), 1200, 5200)[:len(T)]
    return a * (np.sin(ph) + .12 * np.sin(2 * ph) + .16 * n * (1 + .5 * np.sin(ph))) * np.minimum(1, T / .012) * np.minimum(1, (s - T) / .05)
save('together', blow(.5, [(0, 1050), (.25, 1150), (.8, 2050), (1, 2150)]), .42)
save('apart', blow(.5, [(0, 2100), (.25, 1950), (.8, 1050), (1, 980)]), .42)
save('downL', blow(.2, [(0, 1180), (1, 1120)]), .45); save('downR', blow(.2, [(0, 1900), (1, 1820)]), .42)
save('upL', blow(.17, [(0, 1050), (1, 1330)]), .4); save('upR', blow(.17, [(0, 1700), (1, 2100)]), .38)
save('walk', lay(.5, [(0, blow(.15, [(0, 1500), (1, 1500)])), (.24, blow(.2, [(0, 1500), (1, 1490)]))]), .42)
def baa(f, s, seed):
    T = t(s); w = 1 + .0; x = voice(s, [(0, f * .95), (.15, f * 1.06), (1, f * .86)], [(0, (500, 1300, 2500)), (.15, (780, 1700, 2700)), (1, (640, 1500, 2500))], [(0, 0), (.08, 1), (.75, .8), (1, 0)], .1, .01); return x * (.62 + .38 * np.sign(np.sin(2 * np.pi * (8.5 + seed) * T)) * np.minimum(1, T / .15))
save('baa0', low(baa(250, .8, 0), 3200), .45); save('baa1', low(baa(340, .55, 1), 3600), .42); save('baa2', low(baa(185, .95, -.8), 2600), .5)
def paws(n, gap, f): r = np.random.default_rng(n); return [(k * gap + .012 * r.random(), .5 * knock(f + 40 * r.random(), .07, .012, .8)) for k in range(n)]
save('send', lay(1.3, paws(16, .075, 150)), .35)
save('gate', lay(.9, [(0, ring(784, .7, .2)), (.12, ring(1047, .75, .26))]), .4)
r = np.random.default_rng(4); save('clap', lay(1.9, [(a, (.3 + .7 * r.random()) * band(N(.03), 900, 5200) * E(t(.03), .001, .007)) for a in np.sort(r.random(170)) ** .8 * 1.7]), .5)
save('pen', lay(.9, [(0, knock(210, .3, .05, .8)), (.02, .5 * ring(620, .3, .05)), (.24, .7 * knock(330, .2, .03, .6))]), .6)
def reed(f, s, a=1): T = t(s); return a * sum(np.sin(2 * np.pi * f * k * T * d) / k ** 1.1 for k in range(1, 8) for d in (1, 1.006)) * np.interp(T, [0, .04, s * .75, s], [0, 1, .85, 0]) * (1 + .1 * np.sin(2 * np.pi * 5 * T))
B = .27; save('accordion', low(lay(B * 13, [(b * B, reed(f, l * B * .95)) for b, f, l in [(0, 392, 1), (1, 440, 1), (2, 494, 1), (3, 587, 2), (5, 494, 1), (6, 523, 1), (7, 440, 1), (8, 392, 1), (9, 494, 1), (10, 392, 3)]] + [(b * B, reed(f, .8 * B, .5)) for b, f in [(0, 98), (1, 247), (2, 247), (3, 98), (4, 247), (5, 247), (6, 131), (7, 262), (8, 262), (9, 147), (10, 98), (11, 196)]]), 3400), .42)
save('train', lay(.9, [(0, blow(.12, [(0, 1300), (1, 1700)], .5)), (.22, voice(.14, [(0, 380), (1, 260)], [(0, (700, 1300, 2500)), (1, (500, 1000, 2300))], [(0, 0), (.1, 1), (1, 0)], .3)), (.5, ring(988, .4, .12, ((1, .6),)))]), .5)
save('ribbon', lay(1.3, [(k * .1, ring(f, 1.0, .3)) for k, f in enumerate([587, 740, 880, 1175])]), .42)
w = loop_noise(10, 420, .9, (2, .55)) + .35 * loop_noise(10, 1500, .5, (3, .8)); n = len(w); T = np.arange(n) / SR
for at, f in [(1.2, 3300), (1.5, 3700), (4.6, 2900), (4.8, 3100), (7.7, 3500), (8.0, 3900), (8.15, 3500)]:
    y = .3 * sine(f, .1, .01, .03, 1.2); i = int(at * SR); w[i:i + len(y)] += y
save('meadow', w, .32, False)
