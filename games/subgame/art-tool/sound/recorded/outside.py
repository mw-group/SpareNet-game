"""What is heard from outside: the wind at the round openings of the Chain, and the homes round the Low Pan, far away (a bit of voices, a window
put shut). Real recordings, CC0 (sources.json). Nobody's words can be made out: two gatherings lie over each other, dull and blurred by the distance.

    python3 outside.py <out folder>     makes the files
    python3 outside.py <out folder> in  makes them and puts them into the game (list, assets, swap.json: `swap.py old <name>` takes them out again)"""
import os, sys, wave
import numpy as np
import mix, loops, swap, remake as R
from mix import cut, eq, low, db, SR, Mix, out, whole

TO = sys.argv[1]; LONG = 14
TALK = [(('R08-17*.wav', 8, 3.6), ('R05-11*.wav', 13, 3.2)), (('R05-10*.wav', 4, 3.4), ('R08-41*.wav', 14, 3.8)), (('R05-11*.wav', 22, 4.2), ('R08-41*.wav', 22, 3.6)), (('R08-17*.wav', 3, 3), ('R08-40*.wav', 15, 3)), (('R08-41*.wav', 4, 4), ('R05-10*.wav', 7, 3))]
# recording, where it falls shut, how long, how fast
SHUT = [('R09-10*.wav', 3.2, 0.7, 0.92), ('DOORWood_Light*.wav', 2.7, 0.8, 0.9), ('DOORSlid_Sliding wooden door;*.wav', 11.0, 1.0, 0.95), ('R09-20*.wav', 4.1, 0.7, 1.0)]


def wind():
    """Air drawn through a hole in iron: it whistles a little and swells slowly; brighter than the deep hum of the links themselves."""
    mix.one('hole-wind'); n = LONG * SR; X = int(1.5 * SR); o = np.zeros(n)
    for pat, t, d in (('R27-27*.wav', 8, 0), ('R22-20*.wav', 0.5, -5), ('WIND_Cold*.wav', 32, -4)):
        x, src = whole(pat); a = int(t * SR); x = x[a:a + n + X]
        if len(x) < n + X: x = loops.round_and_round(x, len(x) - X // 2); x = np.tile(x, 3)[:n + X]
        mix.used.setdefault('hole-wind', []).append([src, t, LONG]); x = loops.even(eq(x, (60, -30), (140, -8), (300, 0), (1800, 0), (4000, -7), (9000, -20)), 0.45); o += loops.round_and_round(x, n) / np.sqrt(np.mean(x ** 2)) * db(d)
    o *= db(-27.5) / np.sqrt(np.mean(eq(o, *R.K) ** 2)); m = n * 24000 // SR; F = np.fft.rfft(o); y = np.fft.irfft(F[:m // 2 + 1], m) * m / n
    with wave.open(os.path.join(TO, 'hole-wind.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    print('hole-wind: jump at the join x%.1f, louder after it %+.1f dB' % loops.seam(o))


def make():
    os.makedirs(TO, exist_ok=True); mix.OUT = TO; wind()
    for i, pair in enumerate(TALK):
        name = f'folk-far{i + 1}'; mix.one(name); m = Mix(5.5)
        for k, (pat, at, long) in enumerate(pair):
            x = cut(pat, at, long, hit=False, fade=0.45); a = int(0.9 * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2; m.put(0.05 + k * 0.7, low(x, 800), -k * 2, send=0)
        out(name, m, 'court', 5, -32, 1.05, tone=((60, -30), (180, -8), (350, 0), (900, 0), (1800, -12), (4000, -30)))
    for i, (pat, at, long, rate) in enumerate(SHUT):
        name = f'shutter-far{i + 1}'; mix.one(name); m = Mix(1.6); m.put(0.02, low(cut(pat, at, long, rate=rate, dies=0.25), 1100))
        out(name, m, 'court', 3, -29, 1.05, tone=((60, -30), (120, -6), (250, 0), (1100, 0), (2500, -12), (6000, -30)))


def put():
    """Into the game. Quiet by themselves already; ear.ts only says how near."""
    s = open(swap.LIST).read(); b = swap.book(); now = swap.families(s)
    for name, n, after in (('hole-wind', 1, 'air-link'), ('folk-far', len(TALK), 'below-lives'), ('shutter-far', len(SHUT), 'folk-far')):
        ext = '.wav' if n == 1 else '.mp3'; files = [((k := name + (str(i + 1) if n > 1 else '')), f'sfx/{k}{ext}') for i in range(n)]
        for k, f in files: swap.encode((os.path.join(TO, k + '.wav'), os.path.join(swap.GAME, 'assets', f), swap.FOE, 1))
        s = swap.write(s, name, files, after); b['families'][name] = {'old': [], 'new': files, 'loud': 0}
    open(swap.LIST, 'w').write(s); swap.store(b)


if __name__ == '__main__':
    make()
    if sys.argv[2:] == ['in']: put()
