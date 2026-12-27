"""What a foe is busy with while it has seen nobody, from the fourth area on: one stroke, one tug, one tap each, so short that it is over when it looks up. Real recordings, CC0.

    python3 chore.py <out folder> [in]     as in outside.py; three of each"""
import os, sys, zlib
import numpy as np
import mix, ground as g, swap
from mix import Mix, out
from foes import POOL

TO = sys.argv[1]; MANY = 3
# name -> (loudness, room, [(second, recordings, ~ if it rubs, decibels, how fast, how long)])
MADE = {
    # The Cold Foundry: the ladle goes into the lead, and drips; shears that shut on nothing; what wants to be taller; a load hitched up and let down.
    'do-dips': (-27, 'court', [(0, '~splash', 0, 0.5, 0.55), (0.04, 'plate', -11, 0.55, 0.25)]),
    'do-drips': (-30, 'court', [(0, 'drop', 0, 0.55, 0.2), (0.21, 'drop', -5, 0.5, 0.2)]),
    'do-snips': (-30, 'court', [(0, '~slice', -4, 1.3, 0.16), (0.09, 'clash', -5, 1.35, 0.12)]),
    'do-stretches': (-29, 'court', [(0, '~squeak', 0, 0.75, 0.5), (0.1, '~plate', -7, 0.5, 0.35)]),
    'do-hitches': (-27, 'floor', [(0, '~leather', 0, 0.7, 0.4), (0.12, 'plate', -12, 0.45, 0.25)]),
    'do-settles': (-27, 'floor', [(0, 'bag', 0, 0.75, 0.3), (0.01, 'plate', -9, 0.4, 0.25), (0.1, '~leather', -6, 0.7, 0.3)]),
    # The Low Pan and the beam: a man on a back, a pan looked at closely, a hammer that strikes alone, a sheet laid out to dry, a pen, a hand on the wall.
    'do-heaves': (-28, 'floor', [(0, '~cloth', 0, 0.75, 0.35), (0.05, '~leather', -4, 0.75, 0.35), (0.26, 'thump', -9, 0.8, 0.2)]),
    'do-bends': (-29, 'floor', [(0, '~leather', 0, 0.8, 0.45), (0.15, '~chain', -10, 1.1, 0.35)]),
    'do-taps': (-30, 'floor', [(0, 'clang', 0, 1.35, 0.14)]),
    'do-strikes': (-24, 'court', [(0, 'great', 0, 0.85, 0.5), (0, 'bag', -7, 0.8, 0.3)]),
    'do-papers': (-28, 'floor', [(0, '~paper', 0, 0.95, 0.4), (0.12, '~rustle', -9, 1, 0.25)]),
    'do-writes': (-31, 'floor', [(0, '~straw', 0, 1.35, 0.3), (0.05, '~paper', -10, 1.2, 0.2)]),
    'do-leans': (-28, 'floor', [(0, '~scrape', 0, 0.8, 0.4), (0.03, '~leather', -5, 0.75, 0.35)]),
    # The early street: boards over somebody, a shirt on the line.
    'do-boards': (-30, 'floor', [(0, '~creak', 0, 1.05, 0.45), (0.12, 'hollow', -13, 1, 0.12)]),
    'do-flutters': (-30, 'open', [(0, '~cloth', 0, 1.15, 0.4), (0.08, '~rustle', -5, 1.1, 0.35)]),
    # The High Pan and the Chain: a broom, a knot pulled tight, nails on stone, a scraper on rust, a hand that feels along the iron, sleeves under a load.
    'do-sweeps': (-28, 'court', [(0, '~straw', 0, 0.8, 0.55), (0.04, '~scrape', -9, 1.1, 0.4)]),
    'do-tugs': (-28, 'floor', [(0, '~leather', 0, 0.95, 0.3), (0.02, '~canvas', -7, 1.1, 0.3)]),
    'do-clings': (-31, 'court', [(0, 'grit', 0, 1.2, 0.12), (0.03, '~scrape', -4, 1.35, 0.25)]),
    'do-scrapes': (-28, 'court', [(0, '~slice', 0, 0.8, 0.4), (0.02, '~scrape', -3, 1.15, 0.4)]),
    'do-feels': (-31, 'court', [(0, '~rustle', 0, 0.9, 0.4), (0.06, '~scrape', -7, 0.9, 0.35)]),
    'do-sways': (-30, 'court', [(0, '~leather', 0, 0.65, 0.5), (0.05, '~cloth', -6, 0.8, 0.4)]),
    # The Mud Bed: one that turns over in dry leaves, hands that pat the earth down.
    'do-turns': (-31, 'open', [(0, '~leaves', 0, 0.9, 0.45), (0.06, '~rustle', -7, 0.95, 0.35)]),
    'do-pats': (-29, 'open', [(0, 'dirt', 0, 0.75, 0.25), (0.01, 'slap', -11, 0.7, 0.15), (0.05, '~leaves', -10, 0.8, 0.25)]),
}


def make():
    os.makedirs(TO, exist_ok=True); mix.OUT = TO
    for name, (loud, where, row) in MADE.items():
        r = np.random.default_rng(zlib.crc32(name.encode())); deals = {}
        for v in range(MANY):
            mix.one(f'{name}{v + 1}'); m = Mix(1.0); bend = (1, 1.06, 0.95)[v]
            for t, pool, d, rate, long in row:
                rub = pool[0] == '~'; of = POOL[pool.lstrip('~')][1]; q = deals.setdefault(pool, [])
                if not q: q += [int(i) for i in r.permutation(len(of))]
                x = g.grain(of[q.pop()], 'h', long, rate * bend, g.FLAT, r, rub=rub, dies=None if rub else long * 0.45); m.put(0.01 + t, x / (np.abs(x).max() + 1e-9), d)
            out(f'{name}{v + 1}', m, where, -16, loud, 1.2)


def put():
    s = open(swap.LIST).read(); b = swap.book(); after = 'ladder-down'
    for name in MADE:
        files = [((k := name + str(i + 1)), f'sfx/{k}.mp3') for i in range(MANY)]
        for k, f in files: swap.encode((os.path.join(TO, k + '.wav'), os.path.join(swap.GAME, 'assets', f), swap.FOE, 1))
        s = swap.write(s, name, files, after); b['families'][name] = {'old': [], 'new': files, 'loud': 0}; after = name
    open(swap.LIST, 'w').write(s); swap.store(b)


if __name__ == '__main__':
    make()
    if sys.argv[2:] == ['in']: put()
