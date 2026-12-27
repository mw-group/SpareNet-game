"""Makes the game's other sounds again out of real recordings (POOL in foes.py, sources.json). What today's file does stays: when each thing in
it strikes, how it swells and dies away, how long it is, how loud the game plays it, because the foes' warnings are timed by that; what is heard is
only the recordings. A row (palette.py) says which: those without ~ strike wherever today's sound strikes, those with ~ rub, blow or creak under its curve.

    python3 remake.py <today's sfx folder> <out folder> [name ...]      needs numpy, ffmpeg and raw/"""
import concurrent.futures as cf, glob, json, os, re, subprocess, sys, wave, zlib
import numpy as np
import mix, ground as g, foes
from mix import eq, high, low, db, SR
import palette   # fills POOL, in every worker too
from foes import POOL, HEAVY, layers

K = (40, -14), (100, -3), (300, -1), (1000, 0), (2000, 3), (8000, 4), (16000, 0); HOP = 220
# What sings on one pitch: never played a little faster or slower.
TONES = 'bow cello brass hush tuba'.split()


def read(p): return np.frombuffer(subprocess.run([mix.FF, '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL).stdout, '<f4').astype(float)


def smooth(x, n):
    c = np.cumsum(np.concatenate([np.zeros(n // 2 + 1), x, np.zeros(n - n // 2 - 1)])); return (c[n:] - c[:-n])[:len(x)] / n if len(c) - n >= len(x) else np.convolve(x, np.ones(n) / n, 'same')[:len(x)]


def curve(x, wide=3):
    """The loudness as the ear weighs it, every 5 ms."""
    y = eq(x, *K) ** 2; n = max(1, -(-len(y) // HOP)); e = np.pad(y, (0, n * HOP - len(y))).reshape(n, HOP).mean(1); return np.sqrt(np.convolve(e, np.ones(wide) / wide, 'same') + 1e-12)


def loud(x):
    """The loudest 0.3 s."""
    y = eq(x, *K) ** 2; n = int(0.3 * SR); c = np.cumsum(np.concatenate([[0], y])); return np.sqrt(((c[n:] - c[:-n]).max() if len(y) > n else c[-1]) / n + 1e-14)


def strikes(e, most=26):
    """Where something strikes: the loudness leaps up within 15 ms to a height that counts. Hop, how loud."""
    p = np.pad(e, (4, 9), mode='constant', constant_values=1e-6); top = e.max(); o = []
    for i in range(len(e)):
        a = p[i:i + 4].min(); b = p[i + 4:i + 8].max()
        if b > top * 0.055 and b > a * 2.0:
            h = p[i + 4:i + 13].max()
            if o and i - o[-1][0] < 11:
                if h > o[-1][1] * 1.5: o[-1] = [o[-1][0] if i - o[-1][0] < 5 else i, h]
            else: o.append([i, h])
    if not o: k = int(np.argmax(e)); o = [[max(0, k - 2), top]]
    k = int(np.argmax(e))   # what only swells up to its loudest moment strikes there too
    if not any(i - 3 <= k <= i + 40 for i, h in o) and all(h < top * 0.7 for i, h in o if i < k): o = sorted(o + [[max(0, k - 2), top]])
    if len(o) > most: o = sorted(sorted(o, key=lambda q: -q[1])[:most])
    return [(i, h / top) for i, h in o]


def melody(x):
    """The pitch of today's sound every 10 ms (75 to 600 Hz), held where nothing sings."""
    n, hop = 2048, 441; y = np.pad(low(x, 1500), (n // 2, n)); o = []; w = np.hanning(n); a, b = SR // 600, SR // 75; own = np.fft.irfft(np.abs(np.fft.rfft(w, 2 * n)) ** 2)[:b]
    for i in range(len(x) // hop + 1):
        s = y[i * hop:i * hop + n] * w; c = np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n)) ** 2)[:b] / own; k = a + int(np.argmax(c[a:b])); q = [j for j in range(a + 1, b - 1) if c[j] > 0.85 * c[k] and c[j] >= c[j - 1] and c[j] >= c[j + 1]]; k = q[0] if q else k; o.append((SR / k, c[k] / (c[0] + 1e-9), np.sqrt(np.mean(s ** 2))))
    f = np.array(o); good = (f[:, 1] > 0.5) & (f[:, 2] > f[:, 2].max() * 0.05); t = np.arange(len(f))
    if not good.any(): return np.full(len(x), 150.0)
    p = np.interp(t, t[good], f[good, 0]); p = np.array([np.median(p[max(0, i - 6):i + 7]) for i in t]); p = np.convolve(np.pad(p, 3, mode='edge'), np.ones(7) / 7, 'valid'); return np.interp(np.arange(len(x)), t * hop, p)


def sung(pat, own, line):
    """One held note of an instrument, led up and down along `line` (Hz); from its middle it goes back and forth, so that it lasts."""
    x, name = mix.whole(pat); mix.used.setdefault(mix.now, []).append([name, 0, round(len(x) / SR, 2)]); a, b = int(0.8 * SR), int(min(4, len(x) / SR - 1.5) * SR); pos = np.cumsum(line / own); span = b - a
    k = np.where(pos < b, pos, b - np.where((pos - b) % (2 * span) < span, (pos - b) % (2 * span), 2 * span - (pos - b) % (2 * span))); y = np.interp(k, np.arange(len(x)), x); e = np.sqrt(np.maximum(smooth(y ** 2, 2205), 0)); return y / (e + e.max() * 0.05)


def rubbed(pool, n, rate, long, r):
    """`n` samples of one stretch of rubbing after the other, evenly loud, so that only the curve laid over it swells."""
    out = np.zeros(n + SR); i = 0; things = list(r.permutation(len(POOL[pool][1])))
    while i < n:
        if not things: things = list(r.permutation(len(POOL[pool][1])))
        src = POOL[pool][1][things.pop()]; pat, t = src if isinstance(src, tuple) else (src, None)
        x = mix.cut(pat, t, long=max(long, 0.5), rate=max(0.4, rate) * (1 if pool in TONES else r.uniform(0.95, 1.05)), quiet=g.QUIET.get(pat) if t is not None else None, hit=False, fade=0.05)
        if len(x) < 400: continue
        e = np.sqrt(np.maximum(smooth(x ** 2, 1323), 0)); x = x / (e + e.max() * 0.12) ** 0.75; x /= np.sqrt(np.mean(x ** 2)) + 1e-9
        k = min(len(x) // 3, int(0.09 * SR)); w = np.ones(len(x)); w[:k] = np.sin(np.linspace(0, np.pi / 2, k)); w[-k:] = np.cos(np.linspace(0, np.pi / 2, k)); m = min(len(x), len(out) - i); out[i:i + m] += (x * w)[:m]; i += len(x) - k
    return out[:n]


def make(name, old, row, heavy=2, wet=-22, tail=0.25, tone=(), sing=()):
    """One sound. Returns it, mono, and what it is made of."""
    r = np.random.default_rng(zlib.crc32(name.encode())); mix.one(name); mix.used.pop(name, None); e = curve(old, 1); at = strikes(e); speed, keep, deep, bits, *_ = HEAVY[heavy]; e = curve(old, 5)
    tail = min(tail, 0.08 + 0.3 * len(old) / SR); N = len(old) + int((tail + 0.5) * SR); hits = np.zeros(N); rubs = np.zeros(N); L = layers(row); struck = [q for q in L if not q[1]]; rub = [q for q in L if q[1]]; line = np.interp(np.arange(len(old)), np.arange(len(e)) * HOP + HOP / 2, e / e.max())
    for pool, _, d, rate, long in struck:
        order = list(r.permutation(len(POOL[pool][1])))
        for n, (i, h) in enumerate(at):
            gap = (at[n + 1][0] - i) * HOP / SR if n + 1 < len(at) else 9; body = 1 if h > 0.5 else 0.8
            x = g.grain(POOL[pool][1][order[n % len(order)]], 'h', long * body, max(0.4, rate) * r.uniform(0.96, 1.04), g.FLAT, r, dies=max(keep, min(long * 0.45, gap * 0.7))); s = max(0, i * HOP - 88); m = min(len(x), N - s); hits[s:s + m] += x[:m] * h * db(d)
    if deep is not None and struck:
        i, h = max(at, key=lambda q: q[1]); x = low(g.grain(mix.THUMP[int(r.integers(len(mix.THUMP)))], 'h', 0.35 + keep, speed * 0.8, g.FLAT, r, dies=keep), 160); s = i * HOP; m = min(len(x), N - s); hits[s:s + m] += x[:m] * db(deep)
        if bits is not None: x = high(g.grain(mix.D2['debris'][int(r.integers(9))], 'h', 0.5 + keep, 0.9, g.FLAT, r, rub=1), 500); s += int(0.08 * SR); m = max(0, min(len(x), N - s)); hits[s:s + m] += x[:m] * h * db(bits)
    for pool, _, d, rate, long in rub: rubs[:len(old)] += rubbed(pool, len(old), rate, long, r) * line * db(d)
    for pat, own, d in sing: rubs[:len(old)] += sung(pat, own, melody(old)) * line * db(d); rub = rub or [1]
    if struck and rub: rubs *= loud(hits) / loud(rubs) * db(-5 if L and L[0][1] is False else 2)
    x = hits + rubs; x = np.concatenate([x, np.zeros(SR)]); h = mix.ROOMS['court']; x = x + np.fft.irfft(np.fft.rfft(x, len(x) + len(h[0])) * np.fft.rfft(h[0], len(x) + len(h[0])), len(x) + len(h[0]))[:len(x)] * db(wet)
    x = high(x, 32); x = eq(x, *tone) if tone else x; x /= np.abs(x).max(); x = np.tanh(x * 1.5) / np.tanh(1.5)
    end = min(len(old) + int(tail * SR), len(x)); a = curve(x[:end], 1); last = np.nonzero(a > a.max() * db(-46))[0][-1] * HOP + HOP; x = x[:max(last, 2000)]; k = min(len(x) // 3, int(0.08 * SR)); x[-k:] *= np.linspace(1, 0, k) ** 2; x[:44] *= np.linspace(0, 1, 44)
    # What still lies above or below today's curve is brought nearer to it, slowly, so that no recording is chopped.
    for wide in (13,) if struck else (13, 7, 5):
        want, has = curve(old, wide), curve(x, wide); n = max(len(want), len(has)); want = np.concatenate([want, want[-1] * db(-40) ** (np.arange(1, n - len(want) + 1) * HOP / SR / 0.35)]) / want.max(); has = np.pad(has, (0, n - len(has)), mode='edge') / has.max(); q = np.clip((want + 0.02) / (has + 0.02), db(-12), db(2 if struck else 9)) ** 0.8; q = np.convolve(np.pad(q, 4, mode='edge'), np.ones(9) / 9, 'valid')
        x = x * np.interp(np.arange(len(x)), np.arange(n) * HOP + HOP / 2, q)
    x *= loud(old) / loud(x); top = np.abs(x).max()
    if top > 0.95: x = np.tanh(x / top * 1.8) / np.tanh(1.8) * 0.95; x *= min(1, loud(old) / loud(x))
    return x, mix.used.get(name, [])


def like(old, new):
    """How alike two are in time: correlation of the curves (0.04 s), how loud the new one is where today's is loudest, against its own loudest, how much louder."""
    a, b = curve(old, 8), curve(new, 8); n = max(len(a), len(b)); a, b = np.pad(a, (0, n - len(a))), np.pad(b, (0, n - len(b))); i = int(np.argmax(a)); there = b[max(0, i - 8):i + 9].max() / b.max(); return float(np.corrcoef(np.sqrt(a), np.sqrt(b))[0, 1]), float(20 * np.log10(there + 1e-9)), float(20 * np.log10(loud(new) / loud(old)))


def save(p, x):
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


def job(q):
    name, p, row, heavy, more, folder = q
    try: old = read(p); x, of = make(name, old, row, heavy, **more); save(os.path.join(folder, name + '.wav'), x); return name, *like(old, x), len(old) / SR, len(x) / SR, of, ''
    except Exception as e: return name, 0, 0, 0, 0, 0, [], repr(e)[:200]


if __name__ == '__main__':
    sfx, folder, *only = sys.argv[1:]; os.makedirs(folder, exist_ok=True); files = {os.path.splitext(f)[0]: os.path.join(sfx, f) for f in sorted(os.listdir(sfx))}; todo = []
    for n, p in files.items():
        fam = re.sub(r'\d+$', '', n); row = palette.ROWS.get(n) or palette.ROWS.get(fam)
        if row and (not only or fam in only or n in only): todo.append((n, p, row[0], row[1], row[2] if len(row) > 2 else {}, folder))
    book = {}
    with cf.ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as pool:
        for n, c, t, l, a, b, of, bad in pool.map(job, todo, chunksize=4):
            book[n] = of; flag = bad or ('' if c > 0.6 and t > -4 else 'LOOK'); print(f'{n:22} alike {c:.2f} there {t:+.1f} dB level {l:+.1f} dB, {a:.2f} -> {b:.2f} s {flag}', flush=True)
    j = os.path.join(folder, 'grains.json'); had = json.load(open(j)) if os.path.exists(j) else {}; had.update(book); json.dump(had, open(j, 'w'), indent=0, ensure_ascii=False)
