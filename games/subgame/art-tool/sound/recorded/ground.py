"""Steps on the other grounds of the game, made like the ones in mix.py and from the same kind of recordings (sources.json): the same boot,
heel and sole, and under it what the area really lies on. Eight each for walking, running and being laden.

    python3 ground.py [out folder] [ground ...]      without a folder: listen/new; writes grounds.json (what each step is made of)

`wood2` is a second, crisper version of mix.py's `wood`, to be heard beside it. GROUND at the end says which floor of which area is which."""
import json, os, sys, zlib
import numpy as np
import mix
from mix import BOOT, BUCKLE, GRIT, LEATHER, RUSTLE, SAND, SCRAPE, SLAP, STONE, TILE, CLOTHHIT, THUMP, DIRT, Mix, cut, eq, high, low, shaped, out

at = lambda pat, *t: [(pat, x) for x in t]
QUIET = {'R10-41*.wav': (14.0, 14.3), 'R10-56*.wav': (0.25, 0.5), 'R11-41*.wav': (10.9, 12.8), 'R10-31*.wav': (3.1, 3.3), 'R22-35*.wav': (2.9, 3.2), 'R26-14*.wav': (3.0, 3.2), 'R15-07*.wav': (24.0, 24.3), 'R18-06*.wav': (10.2, 10.6), 'R17-26*.wav': (10.2, 11.2),
         'R17-48*.wav': (20.3, 21.3), 'R22-38*.wav': (11.0, 11.7), 'R26-10*.wav': (3.2, 3.6), 'R26-22*.wav': (9.5, 11.0), 'R22-42*.wav': (2.3, 3.1), 'R29-08*.wav': (11.4, 12.0), 'R27-41*.wav': (2.6, 2.8), 'R19-10*.wav': (16.0, 17.5), 'R10-44*.wav': (5.0, 5.6), 'R16-33*.wav': (0.3, 0.6), **mix.Q}
STAIR = at('R10-41*.wav', 1.62, 2.47, 3.2, 3.9, 4.65, 5.35, 6.15, 7.05, 7.9, 8.7, 9.5, 10.15, 10.8, 11.5, 12.2, 16.7, 17.7, 18.6, 19.6, 20.5, 21.5, 22.55, 23.95, 25.05, 26.1, 27.15, 28.1, 29.1)
HOLLOW = at('R22-35*.wav', 1.12, 1.45, 2.35, 3.32, 4.2, 4.75, 5.3, 5.8, 6.15, 6.5, 8.4, 8.7, 9.35, 10.0, 10.35, 11.75, 12.15, 12.55, 15.35, 15.75, 22.1, 22.7, 23.2, 23.55, 24.4)
IRON = at('R10-56*.wav', 0.57, 1.2, 1.73, 2.24, 2.79, 3.31, 3.86, 4.37, 4.9, 5.42, 6.0); IRON2 = at('R11-41*.wav', 0.5, 0.95, 1.55, 2.14, 5.1, 5.5, 6.25, 6.75, 7.1, 7.6, 8.25, 8.78, 9.2, 9.77, 10.35)
RATTLE = at('R27-41*.wav', 1.02, 1.43, 2.2, 2.86, 3.17, 4.01, 5.64, 6.23, 6.74, 7.24, 7.87) + at('R29-08*.wav', 5.48, 6.19, 7.24, 8.89, 10.93, 12.41, 13.37); CLANG = at('R26-14*.wav', 3.3, 4.55, 5.65); PLATE = at('R15-07*.wav', 0.42, 1.15, 1.92, 2.4, 2.9, 3.8, 4.25, 5.55, 6.3, 6.7, 16.15, 16.8, 17.62, 18.5, 18.95, 19.3, 19.9, 20.9)
SPLASH = at('R10-31*.wav', 1.9, 3.64, 5.76, 6.45, 7.88, 8.78, 9.35, 10.08, 12.03, 14.88, 15.57, 16.29, 17.0, 17.9, 18.47, 19.19, 19.93, 20.64, 21.14, 21.87, 23.99, 24.68, 25.4, 26.11, 26.83, 27.58, 28.3); DROPS = [f'water-drop-0{i}.wav' for i in (1, 2, 3)]
LEAVES = [f'rustle{i:02d}.flac' for i in (2, 3, 7, 8, 9, 10, 13, 14, 15, 16, 17, 18, 19)]; CRUSH = at('R22-38*.wav', 5.62, 6.39, 9.61, 9.85, 12.82, 14.79, 15.1); STRAW = at('R18-06*.wav', 1.67, 2.88, 3.21, 3.56, 4.11, 4.45, 4.95, 5.25, 5.58, 5.87, 6.19, 6.91, 19.56, 20.04, 20.41, 21.11, 21.72, 22.19, 22.81, 23.15, 23.51)
PAPER = at('R17-48*.wav', 1.05, 1.68, 3.66, 4.94, 5.52, 7.07, 7.99, 9.39, 10.52, 12.65, 17.59, 18.34, 19.69, 21.84, 24.26, 27.26, 28.04, 29.97, 30.79, 31.45, 33.03, 33.63) + at('R19-10*.wav', 6.11, 10.14, 12.43, 14.21); CRUMPLE = ['paper_crushed_-_1.mp3', 'paper_crushed_-_2.mp3', 'paper_sound_-_1.mp3', 'paper_sound_-_2.mp3', 'paper_sound_-_3.mp3']
CANVAS = at('R17-26*.wav', 0.23, 1.05, 2.27, 13.33, 14.46, 31.5, 32.91, 34.73, 38.24, 39.05, 39.44); CLOTH = at('R26-10*.wav', 0.62, 4.9, 6.05, 7.22, 7.81, 11.44, 13.57, 19.07, 26.71, 30.19, 35.96, 43.8, 44.42, 45.04); JUNK = at('R22-42*.wav', 4.58, 5.29, 5.64, 8.37, 13.39, 13.83, 14.43, 15.7, 17.33, 20.54, 20.89, 21.99, 22.31)
BREAK = at('R26-22*.wav', 3.62, 7.5, 11.35, 15.27, 19.02, 24.0, 27.92); DRY = [('sand_footsteps_0.mp3', t) for t in (0.19, 0.85, 1.44, 2.03, 2.64, 3.25, 3.85, 4.45, 5.08, 5.65, 6.22, 6.83, 7.42)]

# One ground: how loud the boot itself is, what lies under heel ('h'), sole ('s') and the rolling off ('o'), the room, the colour of the whole.
# A layer: when, from which recordings, decibels, seconds, speed, colour; then `rub`: no blow but a swell, `dies`: cut short, `far`: decibels into the room.
FLAT = ((60, 0), (12000, 0))
G = {
    'wood2': dict(boot=-6, room=('floor', -15), tone=((60, -4), (150, -2), (400, 0), (2000, 2), (5000, 7), (12000, 9)), lay=[
        ('h', STAIR, 0, 0.3, 1.0, ((70, 2), (250, 1), (2500, 3), (7000, 5)), dict(dies=0.13)), ('h', HOLLOW, -4, 0.3, 0.94, ((70, 2), (500, 0), (4000, 4), (8000, 5)), dict(dies=0.1)), ('s', STAIR, -7, 0.24, 1.14, ((100, -6), (400, -1), (3000, 3), (7000, 5)), dict(dies=0.08)), ('s', HOLLOW, -10, 0.2, 1.2, ((150, -4), (3000, 3)), dict(dies=0.06)),
        ('s', GRIT, -16, 0.13, 0.95, ((700, -20), (1500, 0), (9000, 2)), {}), ('o', SCRAPE, -23, 0.16, 1.1, ((400, -20), (1200, 0)), dict(rub=1))]),
    'iron': dict(boot=-8, room=('court', -13), tone=((60, -2), (300, 0), (3000, 0), (12000, 2)), lay=[
        ('h', IRON, 0, 0.42, 0.95, ((80, 3), (400, 1), (4000, 1)), dict(dies=0.2, far=2)), ('h', IRON2, -7, 0.3, 0.9, FLAT, dict(dies=0.14)), ('s', IRON2, -6, 0.3, 1.08, ((150, -6), (800, 0), (6000, 2)), dict(dies=0.13, far=2)), ('s', RATTLE, -19, 0.26, 0.95, ((300, -14), (1500, 0)), dict(rub=1)), ('o', RATTLE, -25, 0.2, 1.05, ((300, -14), (1500, 0)), dict(rub=1))]),
    'link': dict(boot=-6, room=('open', -14), tone=((50, 0), (200, 0), (1000, 3), (3000, 4), (12000, 2)), lay=[
        ('h', IRON, -2, 0.5, 0.66, ((50, 5), (300, 2), (3000, -1), (8000, -4)), dict(dies=0.16)), ('h', PLATE, -9, 0.4, 0.55, ((100, 0), (800, 0), (4000, -6)), dict(dies=0.12, far=3)), ('s', IRON2, -9, 0.3, 0.76, ((150, -2), (1500, 0), (6000, -3)), dict(dies=0.1)), ('s', GRIT, -14, 0.14, 0.9, ((700, -20), (1500, 0)), {}), ('o', SCRAPE, -21, 0.18, 0.9, ((400, -20), (1200, 0)), dict(rub=1))]),
    'lead': dict(boot=-3, room=('court', -19), tone=((50, -5), (150, -4), (400, 0), (1000, 4), (3000, 5), (12000, 3)), lay=[
        ('h', PLATE, -5, 0.3, 0.42, ((60, 2), (300, 1), (1200, 2), (3000, -4), (8000, -18)), dict(dies=0.05)), ('h', THUMP, -5, 0.3, 0.9, ((60, 3), (250, 0), (700, -14), (2000, -30)), dict(dies=0.06)), ('h', CANVAS, -6, 0.3, 0.85, ((80, 0), (500, 0), (3000, 3), (9000, 2)), dict(dies=0.09)),
        ('s', PLATE, -13, 0.24, 0.5, ((100, 0), (900, 0), (3000, -10), (8000, -24)), dict(dies=0.04)), ('s', SAND, -14, 0.2, 0.85, ((300, -8), (2000, 0), (9000, -3)), {}), ('o', SCRAPE, -20, 0.22, 0.75, ((300, -12), (900, 0), (5000, -4)), dict(rub=1))]),
    'water': dict(boot=-9, room=('open', -18), tone=((60, 0), (200, 0), (2000, 0), (12000, 0)), lay=[
        ('h', mix.MUD, -4, 0.34, 0.9, ((70, 3), (400, 1), (3000, -3), (9000, -8)), {}), ('h', SPLASH, -1, 0.42, 0.95, ((150, -3), (700, 0), (9000, 2)), dict(rub=1)), ('s', SPLASH, -5, 0.4, 1.08, ((200, -8), (900, 0), (9000, 3)), dict(rub=1)), ('o', SPLASH, -10, 0.42, 1.2, ((300, -14), (1200, 0), (9000, 3)), dict(rub=1)), ('o', DROPS, -22, 0.2, 1.1, ((300, -6), (1200, 0)), {})]),
    'grass': dict(boot=-11, room=('open', -22), tone=((60, 0), (150, -1), (1000, 0), (6000, -2), (12000, -5)), lay=[
        ('h', DIRT, -3, 0.28, 0.9, ((70, 3), (300, 2), (2000, 0), (8000, -4)), {}), ('h', LEAVES, -4, 0.3, 0.85, ((500, -20), (1500, -2), (4000, 0), (12000, -4)), dict(rub=1)), ('h', CRUSH, -4, 0.26, 0.85, ((300, -14), (1200, 0), (6000, -1)), dict(rub=1)), ('s', LEAVES, -6, 0.34, 0.92, ((500, -20), (1500, -2), (4000, 0), (12000, -4)), dict(rub=1)), ('o', LEAVES, -10, 0.3, 1.0, ((700, -20), (2000, 0), (12000, -4)), dict(rub=1))]),
    'straw': dict(boot=-10, room=('open', -20), tone=((60, 0), (300, 0), (3000, 0), (12000, -3)), lay=[
        ('h', CANVAS, -5, 0.28, 0.9, ((80, 2), (500, 0), (3000, 0)), dict(dies=0.1)), ('h', STRAW, -3, 0.26, 1.0, ((300, -18), (1200, -2), (4000, 0), (12000, -1)), dict(rub=1)), ('h', CRUSH, -9, 0.2, 1.05, ((400, -14), (1500, 0)), dict(rub=1)), ('s', STRAW, -6, 0.3, 1.1, ((300, -18), (1500, 0), (12000, -1)), dict(rub=1)), ('o', STRAW, -10, 0.24, 1.2, ((500, -18), (1800, 0)), dict(rub=1))]),
    'paper': dict(boot=-8, room=('floor', -20), tone=((60, -2), (300, 0), (3000, 0), (12000, 1)), lay=[
        ('h', CANVAS, -9, 0.2, 1.0, ((80, 1), (500, 0), (3000, 2)), dict(dies=0.07)), ('h', PAPER, -2, 0.24, 0.96, ((200, -10), (900, 0), (9000, 2)), dict(rub=1)), ('h', CRUMPLE, -8, 0.22, 0.95, ((150, -20), (700, 0), (9000, 2)), {}), ('s', PAPER, -4, 0.3, 1.06, ((250, -12), (1000, 0), (9000, 2)), dict(rub=1)), ('o', PAPER, -10, 0.26, 1.15, ((300, -14), (1400, 0), (9000, 2)), dict(rub=1))]),
    'felt': dict(boot=-12, room=('open', -24), tone=((60, -1), (200, -1), (800, 3), (3000, 7), (9000, 8)), lay=[
        ('h', CLOTHHIT, -2, 0.26, 0.8, ((70, 2), (300, 1), (1500, 0), (6000, -2)), dict(dies=0.08)), ('h', CANVAS, -4, 0.28, 0.9, ((80, 1), (600, 0), (4000, 2)), dict(dies=0.09)), ('s', CANVAS, -9, 0.26, 1.05, ((150, -4), (700, 0), (4000, 2)), dict(dies=0.08)), ('o', CLOTH, -13, 0.3, 1.0, ((200, -10), (800, 0), (6000, 2)), dict(rub=1))]),
    'rope': dict(boot=-6, room=('open', -20), tone=((60, 0), (300, 1), (2000, 2), (12000, 2)), lay=[
        ('h', CANVAS, -5, 0.24, 1.0, ((80, 1), (500, 0), (3000, 2)), dict(dies=0.07)), ('h', LEATHER, -5, 0.3, 0.72, ((200, -8), (700, 0), (5000, 2)), dict(rub=1)), ('s', LEATHER, -8, 0.32, 0.85, ((250, -10), (900, 0), (5000, 2)), dict(rub=1)), ('s', STRAW, -14, 0.2, 0.9, ((500, -18), (1500, 0)), dict(rub=1)), ('o', LEATHER, -14, 0.26, 0.95, ((300, -10), (1200, 0)), dict(rub=1))]),
    'junk': dict(boot=-6, room=('open', -17), tone=((60, 0), (300, 0), (3000, 2), (12000, 2)), lay=[
        ('h', JUNK, -1, 0.34, 0.95, ((80, 2), (500, 0), (5000, 3)), dict(dies=0.14)), ('h', DIRT, -9, 0.24, 1.0, ((100, 0), (800, 0), (6000, 2)), {}), ('s', JUNK, -7, 0.3, 1.12, ((150, -3), (800, 0), (5000, 3)), dict(dies=0.1)), ('s', RATTLE, -20, 0.24, 0.9, ((300, -14), (1500, 0)), dict(rub=1)), ('o', JUNK, -15, 0.24, 1.25, ((300, -8), (1500, 0)), dict(dies=0.08))]),
    'chalk': dict(boot=-3, room=('court', -11), tone=((60, -1), (150, -2), (1500, 0), (5000, 2), (12000, 2)), lay=[
        ('h', TILE, -7, 0.24, 1.0, ((80, 0), (500, 0), (4000, 4)), dict(dies=0.1, far=2)), ('h', DRY, -9, 0.2, 0.95, ((400, -20), (1500, 0), (9000, -1)), {}), ('s', DRY, -10, 0.24, 1.08, ((400, -20), (1500, 0), (9000, 0)), {}), ('o', SAND, -16, 0.2, 1.1, ((500, -16), (1800, 0)), dict(rub=1))]),
    'slate': dict(boot=-5, room=('open', -14), tone=((60, -3), (200, -2), (1500, 1), (5000, 3), (12000, 3)), lay=[
        ('h', STONE, -6, 0.2, 1.25, ((150, -3), (700, 0), (5000, 4)), dict(dies=0.06)), ('h', TILE, -7, 0.2, 1.35, ((200, -4), (900, 0), (5000, 4)), dict(dies=0.06)), ('s', STONE, -10, 0.16, 1.5, ((300, -6), (1200, 0), (6000, 3)), dict(dies=0.04)), ('s', BREAK, -21, 0.16, 1.2, ((400, -20), (1800, 0)), dict(dies=0.05)), ('o', SCRAPE, -17, 0.2, 1.2, ((500, -16), (1500, 0)), dict(rub=1))]),
    'earth': dict(boot=-6, room=('open', -20), tone=((60, 0), (200, -1), (1500, 0), (6000, 1), (12000, 0)), lay=[
        ('h', DIRT, -2, 0.28, 0.95, ((70, 2), (400, 1), (4000, 1)), {}), ('h', DRY, -8, 0.22, 0.85, ((200, -12), (900, 0), (9000, -2)), {}), ('s', DRY, -9, 0.26, 0.95, ((250, -14), (1000, 0), (9000, -1)), {}), ('s', DIRT, -10, 0.24, 1.12, ((150, -6), (700, 0), (6000, 1)), {}), ('o', SAND, -15, 0.24, 0.95, ((300, -14), (1200, 0), (9000, -2)), dict(rub=1))]),
}


def grain(src, when, long, rate, col, r, dies=None, rub=0, far=0):
    pat, t = src if isinstance(src, tuple) else (src, None)
    x = cut(pat, t, long=long, rate=rate, quiet=QUIET.get(pat) if t is not None else None, hit=not rub, dies=dies, fade=0.6 if rub else 0.45)
    if rub:   # a swell instead of a blow: comes fast, goes slowly
        n = 441; e = np.convolve(x ** 2, np.ones(n) / n, 'same'); late = int(np.argmax(e) - 0.06 * mix.SR)
        if when != 'o' and late > 0: x = x[late:]
        k = min(int(len(x) * 0.22), int(0.05 * mix.SR)); x[:k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** 2; x /= np.abs(x).max() + 1e-9
    return eq(x, *col)


def make(ground, folder):
    g = G[ground]; r = np.random.default_rng(zlib.crc32(ground.encode())); u = lambda a, b: float(r.uniform(a, b))
    def deal(items, n):
        o = []
        while len(o) < n: q = list(items); r.shuffle(q); o += q
        return o
    for gait in ('walk', 'run', 'laden'):
        run, load = gait == 'run', gait == 'laden'; bag = [deal(l[1], 8) for l in g['lay']]; boot = deal(BOOT, 16); cloth = deal(RUSTLE, 8); strap = deal(LEATHER, 8)
        for v in range(8):
            name = f'step-{ground}-{gait}{v + 1}'; mix.one(name); m = Mix(0.85); side = 0.1 if v % 2 else -0.1; k = 0.9 if load else 1.03 if run else 1
            sole = u(0.036, 0.052) if run else u(0.105, 0.135) if load else u(0.078, 0.1); T = dict(h=0.02, s=0.02 + sole, o=0.02 + sole + (u(0.07, 0.1) if run else u(0.11, 0.16)))
            m.put(0.02, eq(cut(boot[v], long=0.28, rate=k * u(0.95, 1.06)), (60, 3), (150, 2), (600, 0), (2500, 5), (9000, 7)), g['boot'], side); m.put(T['s'], eq(cut(boot[v + 8], long=0.22, rate=k * 1.12 * u(0.95, 1.06)), (60, -6), (200, -2), (1000, 2), (4000, 6), (9000, 8)), g['boot'] - (5 if run else 7), side)
            for (when, _, d, long, rate, col, more), src in zip(g['lay'], bag):
                d += {'h': 0, 's': 2 if run else 0, 'o': -2 if run else 2 if load else 0}[when]; x = grain(src[v], when, long * (0.85 if run else 1.12 if load else 1), rate * k * u(0.95, 1.06), col, r, **more); m.put(T[when] - (0.02 if more.get('rub') else 0), x, d + u(-1.2, 1.2), side, more.get('far', 0))
            m.put(0 if run else 0.05, eq(shaped(cut(*cloth[v], long=0.3, rate=u(0.95, 1.1), hit=False, quiet=mix.Q[cloth[v][0]])), (200, -14), (800, 0), (5000, 4)), -17 if run else -21, -side)
            if load:
                s = strap[v]; m.put(0.03 + sole, shaped(high(cut(*(s if isinstance(s, tuple) else (s,)), long=0.3, rate=0.85, hit=False), 500)), -19, -side)
                if v % 2 == 0: m.put(0.05 + sole, cut(BUCKLE[v % 4], long=0.16, rate=0.8), -23, -side)
            mix.OUT = folder; out(name, m, *g['room'], {'walk': -26, 'run': -21, 'laden': -23}[gait], 1.9 if run or load else 1.5, g['tone'])


# Which floor is which, by what is drawn there (soulwork/models.ts, GROUND and LAND), not only by the name of the look: `roof` is boards in the first areas,
# white plaster on the High Pan, iron on the Chain, paving on the Low Pan. Today's game plays boards for all of them.
GROUND = {
    '': dict(stone='stone', tiles='stone', steps='stone', pan='iron', earth='earth', mud='mud', rock='stone', planks='wood', wood='wood', crate='wood', junk='junk', plaster='stone', roof='wood', ledge='stone', beam='wood', cord='rope', mat='felt', house='stone', slide='stone', water='water', grass='grass'),
    'street': dict(street='stone', tread='stone', roof='slate', slide='stone'), 'foundry': dict(roof='stone', lead='lead', slide='lead'), 'low': dict(roof='stone', lead='lead'), 'high': dict(roof='chalk', stone='chalk', ledge='chalk', steps='chalk', worn='chalk'),
    'chain': dict(roof='iron', iron='link', ironstairs='iron', bright='link', felt='felt', straw='straw'), 'mud': dict(grass='grass', mud='grass', bank='grass', earth='earth', water='water', lead='lead'), 'beam': dict(roof='stone', paper='paper', page='paper', pan='iron', iron='iron', ironstairs='iron', worn='chalk')}

if __name__ == '__main__':
    a = sys.argv[1:]; folder = a.pop(0) if a and a[0] not in G else os.path.join(mix.HERE, 'listen', 'new'); mix.used.clear()
    for n in a or G: make(n, folder); print(n, flush=True)
    book = os.path.join(folder, 'grounds.json'); old = json.load(open(book)) if os.path.exists(book) else {}; old.update(mix.used); json.dump(old, open(book, 'w'), indent=0, ensure_ascii=False)
