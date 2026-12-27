"""The sounds that go on without end (airs, flames, clocks, houses behind their wall, ropes) again out of real recordings. A stretch of wind, fire, room or
water goes round without a seam; over it lies what happens in it, at the moments and under the curve of today's sound (as in remake.py). How dark or
bright the whole is leans towards today's, and it is exactly as long and as loud, so that nothing in the game has to be set anew.

    python3 loops.py <today's sfx folder> <out folder> [name ...]      writes mono WAV of 24 kHz: an endless sound must not be MP3, it would gap"""
import concurrent.futures as cf, json, os, sys, wave, zlib
import numpy as np
import mix, ground as g, palette, remake as R
from foes import POOL, layers
from mix import eq, high, low, db, SR

COLD, STEADY, JIM, WHISTLE, GUST = 'WIND_Cold*.wav', 'WIND_Steady*.wav', 'WIND_Jim*.wav', 'WIND_Whist*.wav', 'WIND_Gusty*.wav'; WINTER, SHIP, DULL = 'R27-28*.wav', 'R03-03*.wav', 'R22-15*.wav'
ROOM, ROOM2, FIRE, SMALLFIRE, WATER, CART, CLOCK, TOWN = 'R10-03*.wav', 'R21-47*.wav', 'R09-68*.wav', 'R09-65*.wav', 'WATRFlow_Slow*.wav', 'R17-36*.wav', 'CLOCKTick*.wav', 'R05-18*.wav'
# name -> beds (recording, from which second, decibels), what happens in it, more: `near` how much it leans towards today's colour, `sing` notes on exactly one pitch (recording, its pitch, the pitch wanted, decibels)
LOOPS = {
    'air-pit': ([(DULL, 9, 0)], ''), 'air-gate': ([(STEADY, 1, 0), (WINTER, 20, -6)], '~leather -10 .6 .9'), 'air-hall': ([(ROOM, 2, 0), (DULL, 17, -4)], '~paper -8 .8 .5, ~creak -8 .7 .8'), 'air-cliff': ([(JIM, 8, 0), (COLD, 30, -6)], ''),
    'air-shaft': ([(DULL, 24, 0), (STEADY, 2, -4)], ''), 'air-stairs': ([(ROOM2, 3, 0)], '~creak -6 .8 .7'), 'air-field': ([(STEADY, 3, 0), (DULL, 30, -6)], '~leaves -12 .8 1'), 'air-heap-top': ([(JIM, 40, 0), (SHIP, 6, -8)], '~creak -8 .8 .8'), 'air-heap-in': ([(ROOM2, 4, 0)], '~junk -10 .7 .4'),
    'air-below-pan': ([(DULL, 2, 0)], '~groan -8 .5 1.3, ~leather -10 .5 1'), 'air-old': ([(ROOM2, 2, 0), (DULL, 14, -6)], ''), 'air-foundry': ([(DULL, 22, 0), (ROOM, 1, -8)], ''), 'air-outside': ([(COLD, 10, 0), (STEADY, 1, -2)], ''), 'air-leadway': ([(ROOM, 1, 0)], ''),
    'air-press': ([(DULL, 12, 0)], '~groan -6 .5 1.4, ~leather -10 .5 1'), 'air-porch': ([(ROOM2, 2, 0)], '~creak -5 .75 .8'), 'air-street': ([(STEADY, 2, 0), (ROOM, 1, -6)], ''), 'air-under': ([(ROOM, 2, 0)], '~creak -8 .8 .6'), 'air-well': ([(ROOM2, 3, 0), (STEADY, 1, -4)], '~cloth -6 .6 1'), 'air-turn': ([(JIM, 12, 0), (STEADY, 2, -4)], ''),
    'air-float': ([(STEADY, 2, 0), (WINTER, 40, -8)], '~leather -8 .6 .9'), 'air-rooms': ([(ROOM2, 1.5, 0)], '~stair -12 .8 .3'), 'air-court': ([(COLD, 45, 0), (DULL, 5, -4)], ''), 'air-dome': ([(STEADY, 1, -4)], '~leather -10 .6 .9', {'sing': [('BKCtbss_SusVib_A1_v1_rr1.wav', 110, 110, 0), ('susvib_G1_v1_1.wav', 98, 146.8, -4), ('susvib_A2_v1_1.wav', 220, 220, -8)]}), 'air-ropes': ([(DULL, 26, 0)], '~leather -4 .5 1, ~groan -8 .6 1.2'),
    'air-link': ([(DULL, 10, 0)], '~squeak -12 .5 1', {'sing': [('gong_p.wav', 143.7, 143.7, -2)]}), 'air-padded': ([(ROOM2, 2, 0)], '~rustle -10 .8 .5'), 'air-gap': ([(COLD, 60, 0), (WHISTLE, 10, -10)], ''), 'air-bed': ([(STEADY, 1, 0), (WATER, 8, -6)], '~leaves -10 .8 1'), 'air-paper': ([(ROOM2, 3, 0)], '~paper -5 .7 .8'), 'air-beam': ([(WINTER, 8, 0), (COLD, 20, -6)], ''),
    'guide-cloth': ([], '~cloth 0 .5 1.2, ~rustle -3 .6 .9'), 'guide-flame': ([(FIRE, 8, 0)], ''), 'lamp-near': ([(SMALLFIRE, 22, 0), (FIRE, 5, -4)], ''), 'lift': ([(CART, 6.2, -2)], '~groan 0 .8 1, ~leather -3 .7 .8'), 'two-chain': ([], '~chain 0 .8 1.2, ~squeak -8 .7 .8'), 'cable-slide': ([], '~scrape 0 .7 .8, ~squeak -5 .8 .8, ~cloth -6 .7 .8'),
    'needle': ([], '', {'sing': [('susvib_A2_v1_1.wav', 220, 110, 0), ('Vibes_bowed_A2_rr1_Main.wav', 219.9, 110, -4)]}), 'tower': ([], '~groan -14 .6 1.2', {'sing': [('BKCtbss_SusVib_A1_v1_rr1.wav', 110, 110, 0)]}), 'rope-down': ([], '~leather -12 .5 1', {'sing': [('BKCtbss_SusVib_A1_v1_rr1.wav', 110, 0, 0)]}),
    'lean-rush': ([], 'boot 0 .85 .25, ~rustle -6 .9 .4'), 'mat-goes': ([], '~leather 0 .7 .8, ~creak -4 .8 .7'), 'gather-hauls': ([], 'bolt 0 .5 .3, plank -6 .7 .4, ~leather -2 .55 1'), 'strike-far': ([(DULL, 5, -26)], 'gong 0 1.1 1, great -5 .9 .8'), 'clocks': ([(CLOCK, 5, -8)], 'bolt 0 1.2 .12, hollow -4 1.3 .1'), 'umbrella-falls': ([], '~cloth 0 .7 1, ~canvas -6 .9 .5'),
    'lead-runs': ([], '~splash 0 .4 1.4, ~plate -8 .45 .8'), 'street-behind': ([(TOWN, 5, 0), ('R09-21*.wav', 1, -4)], '~dragwood -6 .9 .8'), 'grind': ([], '~rasp 0 .8 1, ~slice -6 .8 1'),
    'home-a': ([(ROOM2, 3, -24)], 'board 0 1.1 .15, hollow -4 1 .15'), 'home-b': ([(ROOM2, 3, -24)], '~straw 0 1 .6'), 'home-c': ([(ROOM2, 3, -24)], '~rustle 0 1.1 .5, bolt -6 1.2 .15'), 'home-d': ([(ROOM2, 3, -24)], 'bowl 0 1 .3, ~rustle -8 1 .4'), 'home-e': ([(ROOM2, 3, -24)], 'stair 0 1.1 .25, hollow -4 1.1 .2'), 'home-f': ([(ROOM2, 3, -24)], '~creak 0 .85 .9, stair -6 .9 .25'),
}
SMOOTH = np.array([50, 80, 125, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 11000.])


def colour(x):
    P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return np.array([10 * np.log10(P[(f > c / 1.35) & (f < c * 1.35)].mean() + 1e-12) for c in SMOOTH])


def round_and_round(x, n):
    """The last part of a longer stretch is laid over its beginning, equally strong all through."""
    k = len(x) - n; y = x[:n].copy(); w = np.linspace(0, np.pi / 2, k); y[:k] = x[:k] * np.sin(w) + x[n:] * np.cos(w); return y


def even(x, much=0.8, wide=SR):
    c = np.cumsum(np.concatenate([[0], np.pad(x ** 2, wide // 2, mode='reflect')])); e = np.sqrt((c[wide:] - c[:-wide])[:len(x)] / wide + 1e-12); return x / (e / e.mean()) ** much


def make(name, old, beds, row, near=0.6, sing=()):
    r = np.random.default_rng(zlib.crc32(name.encode())); mix.one(name); mix.used.pop(name, None); n = len(old); X = min(int(1.5 * SR), n // 3); L = layers(row); struck = [q for q in L if not q[1]]; rub = [q for q in L if q[1]]; out = np.zeros(n)
    c = R.curve(np.concatenate([old[-SR:], old, old[:SR]]), 21)[SR // R.HOP:]; line = np.interp(np.arange(n), np.arange(len(c)) * R.HOP + R.HOP / 2 - SR % R.HOP, c / c[:n // R.HOP].max())
    slow = np.convolve(np.pad(line[::441], 60, mode='wrap'), np.ones(41) / 41, 'same')[60:-60]; slow = np.interp(np.arange(n), np.arange(len(slow)) * 441, slow / slow.max())
    if beds:
        b = np.zeros(n)
        for pat, t, d in beds:
            x, src = mix.whole(pat); a = int(t * SR); take = min(n + X, len(x) - a - SR // 2); x = x[a:a + take]
            if take < n + X: x = round_and_round(x, take - X // 2); x = np.tile(x, 3)[:n + X]   # a short recording goes round by itself first
            mix.used.setdefault(name, []).append([src, t, round(take / SR, 1)]); x = even(high(x, 30)); b += round_and_round(x, n) / np.sqrt(np.mean(x ** 2)) * db(d)
        b *= np.maximum(slow, 0.15) ** 0.8 if not struck else 1; out += b / np.sqrt(np.mean(b ** 2)) * db(max(q[2] for q in beds))
    for pool, _, d, rate, long in rub:
        x = round_and_round(R.rubbed(pool, n + X, rate, max(long, 0.8), r), n); x = even(x, 0.85, 8820); q = line if not beds else np.clip((line - np.median(line)) / (1 - np.median(line) + 1e-9), 0.12, 1); out += x * q * db(d + (6 if beds else 0))
    if struck:
        for pool, _, d, rate, long in struck:
            order = list(r.permutation(len(POOL[pool][1])))
            for k, (i, h) in enumerate(R.strikes(R.curve(old, 1), 80)):
                x = g.grain(POOL[pool][1][order[k % len(order)]], 'h', long, max(0.4, rate) * r.uniform(0.96, 1.04), g.FLAT, r, dies=max(0.05, long * 0.45)); s = max(0, i * R.HOP - 88); at = (s + np.arange(len(x))) % n; np.add.at(out, at, x * h * db(d) * 3)
    for pat, own, want, d in sing:   # a held note, back and forth through its middle, joined to itself
        x, src = mix.whole(pat); f = want or tone(old); y = R.sung(pat, own, np.full(n + X, f)); out += round_and_round(y, n) / np.sqrt(np.mean(y ** 2)) * db(d)
    a, b = colour(old), colour(out); q = np.clip((a - a.max()) - (b - b.max()), -18, 12) * near; q -= q.max(); F = np.fft.rfft(out); f = np.fft.rfftfreq(n, 1 / SR); out = np.fft.irfft(F * db(np.interp(np.log(np.maximum(f, 20)), np.log(SMOOTH), q)) * (f > 30), n)   # round by nature: no seam comes in
    w = lambda x: np.sqrt(np.mean(eq(x, *R.K) ** 2)); out *= min(w(old) / w(out), 1.2 * R.loud(old) / R.loud(out)); top = np.abs(out).max()
    if top > 0.9: out = np.tanh(out / top * 1.8) / np.tanh(1.8) * 0.9; out *= min(1, w(old) / w(out))
    return out, mix.used.get(name, [])


def tone(x):
    F = np.abs(np.fft.rfft(x * np.hanning(len(x)))); f = np.fft.rfftfreq(len(x), 1 / SR); return float(f[np.argmax(F * (f > 60) * (f < 400))])


def seam(x):
    """The jump at the join against the usual one from sample to sample, and the loudness just before against just after."""
    j = abs(x[0] - x[-1]) / (np.sqrt(np.mean(np.diff(x) ** 2)) + 1e-12); k = SR // 5; return j, 20 * np.log10(np.sqrt(np.mean(x[:k] ** 2)) / np.sqrt(np.mean(x[-k:] ** 2)))


def job(q):
    name, p, folder = q; beds, row, *more = LOOPS[name]; old = R.read(p); x, of = make(name, old, beds, row, **(more[0] if more else {}))
    n = round(len(x) * 24000 / SR); F = np.fft.rfft(x); y = np.fft.irfft(np.pad(F, (0, max(0, n // 2 + 1 - len(F))))[:n // 2 + 1], n) * n / len(x)   # to 24 kHz, still round
    with wave.open(os.path.join(folder, name + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
    c = R.curve(x, 41); o = R.curve(old, 41); return name, *seam(x), len(x) / SR, 20 * np.log10(np.percentile(c, 98) / np.percentile(c, 10)), 20 * np.log10(np.percentile(o, 98) / np.percentile(o, 10)), 20 * np.log10(R.loud(x) / R.loud(old)), of


if __name__ == '__main__':
    sfx, folder, *only = sys.argv[1:]; os.makedirs(folder, exist_ok=True); todo = [(n, os.path.join(sfx, n + '.wav'), folder) for n in LOOPS if not only or n in only]; book = {}
    with cf.ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as pool:
        for n, j, d, l, sw, so, top, of in pool.map(job, todo): book[n] = of; print(f'{n:16} {l:5.1f} s, jump at the join x{j:.1f}, louder after it {d:+.1f} dB, swells {sw:.0f} dB (today {so:.0f}), loudest {top:+.1f} dB', flush=True)
    j = os.path.join(folder, 'grains.json'); had = json.load(open(j)) if os.path.exists(j) else {}; had.update(book); json.dump(had, open(j, 'w'), indent=0, ensure_ascii=False)
