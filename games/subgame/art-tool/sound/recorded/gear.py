"""The beginnings that the lifts and ladders did not have: the rope takes the load, a hand pulls at the rope, a ladder comes down. Real recordings, CC0.

    python3 gear.py <out folder> [in]     as in outside.py"""
import os, sys, zlib
import numpy as np
import mix, ground as g, swap
from mix import Mix, out
from foes import POOL

TO = sys.argv[1]
# name -> (loudness, room, [(second, recordings, ~ if it rubs, decibels, how fast, how long)])
MADE = {
    'lift-start1': (-25, 'court', [(0, '~leather', -2, 0.6, 0.7), (0.05, '~groan', 0, 0.8, 1.1), (0.12, 'plank', -4, 0.75, 0.4), (0.55, '~leather', -6, 0.5, 0.6)]),
    'lift-start2': (-25, 'court', [(0, '~leather', -1, 0.55, 0.8), (0.1, '~groan', 0, 0.9, 1.0), (0.18, 'plank', -5, 0.7, 0.4), (0.5, '~creak', -6, 0.7, 0.6)]),
    'rope-pull1': (-28, 'floor', [(0, '~leather', 0, 0.85, 0.35), (0.02, '~cloth', -9, 1.1, 0.3), (0.32, '~leather', -3, 0.65, 0.45), (0.36, 'buckle', -10, 0.7, 0.2)]),
    'rope-pull2': (-28, 'floor', [(0, '~leather', 0, 0.75, 0.4), (0.02, '~rustle', -9, 0.9, 0.3), (0.36, '~leather', -2, 0.6, 0.45), (0.4, 'buckle', -10, 0.8, 0.2)]),
    'ladder-down1': (-20, 'court', [(0, 'bolt', -5, 0.9, 0.2), (0.05, '~dragwood', -6, 1.2, 0.5), (0.16, 'hollow', -8, 1.2, 0.12), (0.27, 'hollow', -6, 1.12, 0.12), (0.36, 'board', -5, 1.05, 0.12), (0.46, 'plank', 0, 0.8, 0.5), (0.46, 'bag', -4, 0.8, 0.4), (0.6, 'hollow', -9, 0.95, 0.15), (0.72, '~creak', -10, 0.9, 0.4)]),
}


def make():
    os.makedirs(TO, exist_ok=True); mix.OUT = TO
    for name, (loud, where, row) in MADE.items():
        r = np.random.default_rng(zlib.crc32(name.encode())); mix.one(name); m = Mix(1.8)
        for t, pool, d, rate, long in row:
            rub = pool[0] == '~'; of = POOL[pool.lstrip('~')][1]; x = g.grain(of[int(r.integers(len(of)))], 'h', long, rate, g.FLAT, r, rub=rub, dies=None if rub else long * 0.45); m.put(0.01 + t, x / (np.abs(x).max() + 1e-9), d)
        out(name, m, where, -12, loud, 1.3)


def put():
    s = open(swap.LIST).read(); b = swap.book()
    for name, n, after in (('lift-start', 2, 'lift-stop'), ('rope-pull', 2, 'lift-start'), ('ladder-down', 1, 'rope-pull')):
        files = [((k := name + (str(i + 1) if n > 1 else '')), f'sfx/{k}.mp3') for i in range(n)]
        for i, (k, f) in enumerate(files): swap.encode((os.path.join(TO, f'{name}{i + 1}.wav'), os.path.join(swap.GAME, 'assets', f), swap.FOE, 1))
        s = swap.write(s, name, files, after); b['families'][name] = {'old': [], 'new': files, 'loud': 0}
    open(swap.LIST, 'w').write(s); swap.store(b)


if __name__ == '__main__':
    make()
    if sys.argv[2:] == ['in']: put()
