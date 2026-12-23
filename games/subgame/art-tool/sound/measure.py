"""Looks at the sounds Codex made, independently of Codex's own check.py.

    /opt/homebrew/bin/python3 measure.py <game> [<game> ...]     exit code 1 when something must be done again

Per file: length, true peak, loudness, silence in front, the end, the loop seam. Per event: whether its variants are
equally loud and truly different. Then a mixed scene: a piece at the volume of the game with every frequent effect at
the rate named in the brief, to see whether the effects stay above the music and nothing clips.
"""
import json, os, re, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
MUSIC, EFFECT = 0.5, 0.7  # volumes as games use them


def read(path):
    with wave.open(path) as w:
        assert w.getframerate() == SR and w.getsampwidth() == 2, path + ' is not 44.1 kHz 16 bit'
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()) / 32768
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)


def weighted(x):
    """K-weighting (ITU-R BS.1770) as a frequency response, so that short sounds can be measured too."""
    f = np.fft.rfftfreq(len(x) + 4096, 1 / SR); z = np.exp(-2j * np.pi * f / SR)
    shelf = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z**2) / (1 - 1.69065929318241 * z + 0.73248077421585 * z**2)
    high = (1 - 2 * z + z**2) / (1 - 1.99004745483398 * z + 0.99007225036621 * z**2)
    return np.fft.irfft(np.fft.rfft(x, len(x) + 4096, axis=0) * (shelf * high)[:, None], axis=0)[: len(x)]


def loudness(x):
    """LUFS over the loud part: blocks more than 10 dB below the mean do not count."""
    y = weighted(x); n = min(len(y), int(0.1 * SR)); p = np.array([np.sum(np.mean(y[i:i + n] ** 2, 0)) for i in range(0, max(1, len(y) - n + 1), max(1, n // 4))])
    p = p[p > 1e-9]
    if not len(p): return -99.0
    p = p[p > p.mean() / 10]
    return -0.691 + 10 * np.log10(p.mean())


def true_peak(x):
    n = len(x); k = 4 * n; X = np.fft.rfft(x, axis=0); return 20 * np.log10(np.abs(np.fft.irfft(X, k, axis=0) * 4).max() + 1e-9)


def highs(x):
    X = np.abs(np.fft.rfft(x.mean(1))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); return 10 * np.log10(X[f > 8000].sum() / (X.sum() + 1e-12) + 1e-9)


def seam(x):
    """How much the loop point sticks out: the largest second difference there, against the usual ones of the piece."""
    m = x.mean(1); d = np.abs(np.diff(np.concatenate([m[-64:], m[:64]]), 2)); usual = np.percentile(np.abs(np.diff(m, 2)), 99.9)
    return d[56:70].max() / (usual + 1e-9)


def rate(often):
    m = re.search(r'(\d+) times a second', often); s = re.search(r'every (\d+) s', often)
    return float(m[1]) if m else 1 / float(s[1]) if s else 1.0 if 'every second' in often else 0


def look(game):
    out = os.path.join(HERE, '..', 'build', 'codex-sound', game, 'out'); b = json.load(open(os.path.join(HERE, 'briefs', game + '.json')))
    bad, music, common = [], {}, []
    print(f'\n== {game}')
    for m in b['music']:
        path = os.path.join(out, m['name'] + '.wav')
        if not os.path.exists(path): bad.append(m['name'] + ' is missing'); continue
        x = music[m['name']] = read(path); l, p, s = loudness(x), true_peak(x), seam(x)
        thirds = [loudness(x[int(len(x) * i / 4): int(len(x) * (i + 1) / 4)]) for i in range(4)]
        print(f"{m['name']:10} {len(x) / SR:7.3f} s  {l:6.1f} LUFS  peak {p:5.1f}  >8k {highs(x):5.0f} dB  seam {s:4.1f}  quarters {' '.join(f'{t:.0f}' for t in thirds)}")
        if p > -1: bad.append(f"{m['name']} peaks at {p:.1f} dB")
        if not -23 < l < -14: bad.append(f"{m['name']} has {l:.1f} LUFS")
        if s > 4: bad.append(f"{m['name']} clicks at the loop point ({s:.1f})")
        if len(x) / SR < m['seconds'] * 0.75: bad.append(f"{m['name']} is only {len(x) / SR:.0f} s")
    for e in b['effects']:
        files = [f"{e['name']}{i + 1}" for i in range(e['count'])] if e.get('count') else [e['name']]; xs = []
        for f in files:
            path = os.path.join(out, f + '.wav')
            if not os.path.exists(path): bad.append(f + ' is missing'); continue
            x = read(path); xs.append(x); l, p = loudness(x), true_peak(x); loud = np.abs(x).max(1)
            top = loud.max(); front = np.argmax(loud > top * 0.05) / SR * 1000; end = 20 * np.log10(loud[-32:].max() + 1e-6)
            print(f"{f:10} {len(x) / SR:7.3f} s  {l:6.1f} LUFS  peak {p:5.1f}  >8k {highs(x):5.0f} dB  starts {front:4.0f} ms  ends {end:4.0f} dB  {e['often']}")
            if p > -1: bad.append(f'{f} peaks at {p:.1f} dB')
            if front > 30 and 'exactly' not in e['what']: bad.append(f'{f} starts after {front:.0f} ms')
            if e.get('loop'):
                if seam(x) > 4: bad.append(f'{f} clicks where it loops ({seam(x):.1f})')
            elif end > -50: bad.append(f'{f} is cut off at its end ({end:.0f} dB)')
            if len(x) / SR > e['seconds'] * 1.8 + 0.1: bad.append(f"{f} is {len(x) / SR:.2f} s long instead of {e['seconds']}")
        if len(xs) > 1:
            ls = [loudness(x) for x in xs]
            if max(ls) - min(ls) > 3.5: bad.append(f"{e['name']}: variants differ by {max(ls) - min(ls):.1f} dB")
            for i in range(1, len(xs)):
                n = min(len(xs[i]), len(xs[0])); c = abs(np.corrcoef(xs[i][:n].mean(1), xs[0][:n].mean(1))[0, 1])
                if c > 0.97: bad.append(f"{e['name']}{i + 1} is almost the same as {e['name']}1")
        if xs and rate(e['often']) >= 0.4: common.append((e['name'], rate(e['often']), xs))
    rng = np.random.default_rng(1)
    if music:
        name, x = max(music.items(), key=lambda q: loudness(q[1])); n = 20 * SR; bed = np.resize(x, (n, 2)) * MUSIC; fx = np.zeros((n + 4 * SR, 2))
        for _, r, xs in common:
            for t in np.arange(rng.random() / r, 20, 1 / r): i = int(max(0, t + rng.normal(0, 0.15 / r)) * SR); s = xs[rng.integers(len(xs))]; i = min(i, n); m = min(len(s), len(fx) - i); fx[i:i + m] += s[:m] * EFFECT
        fx = fx[:n]; mix = bed + fx
        print(f"scene: {name} with {', '.join(c[0] for c in common)}: music {loudness(bed):.1f}, effects {loudness(fx):.1f}, together {loudness(mix):.1f} LUFS, peak {true_peak(mix):.1f} dB")
        if common and loudness(fx) > loudness(bed) + 7: bad.append('the frequent effects together drown the music')
        if common and loudness(fx) < loudness(bed) - 9: bad.append('the frequent effects together are lost in the music')
    print('\n'.join('  !! ' + q for q in bad) or '  all right'); return bad


if __name__ == '__main__': sys.exit(1 if [1 for g in sys.argv[1:] if look(g)] else 0)
