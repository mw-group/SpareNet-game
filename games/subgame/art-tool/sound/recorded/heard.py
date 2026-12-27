"""What the game itself played while a film was taken frame by frame (heard.js), made into sound for that film.

    python3 heard.py <heard.json> <seconds> <out.wav> [loudness, default -18] [cuts.json]

cuts.json: [[from, to, at], ...] pieces of the taking and where they lie in the film; without it the whole is taken as it is."""
import json, re, subprocess, sys
import numpy as np
import mix
from trailer import SR, db10, ends, lay, read


def main(log, seconds, out, loud=-18, cuts=None):
    log = json.load(open(log)); seconds = float(seconds); cuts = json.load(open(cuts)) if cuts else [[0, seconds, 0]]; film = np.zeros((int(seconds * SR), 2)); have = {}
    get = lambda n: have.setdefault(n, read(n))
    for a, b, at in cuts:
        piece = np.zeros((int((b - a + .25) * SR), 2))
        for q in log:
            if 'n' not in q or not a - 3 < q['t'] < b: continue
            x = get(q['n']); x = x if q['r'] == 1 else bent(x, q['r']); t = q['t'] - a
            lay(piece, x, t, 20 * np.log10(max(q['v'], 1e-4)))
        for k in {q['id'] for q in log if 'loop' in q}:
            line = [q for q in log if q.get('id') == k and 'loop' in q]; x = get(line[0]['loop']); t = np.arange(len(piece)) / SR + a; ts = [q['t'] for q in line]
            v, r = np.interp(t, ts, [q['v'] for q in line], left=0), np.interp(t, ts, [q['r'] for q in line]); i = (np.cumsum(r) + ts[0] * SR) % (len(x) - 1); j = i.astype(int); piece += (x[j] * (1 - (i - j))[:, None] + x[j + 1] * (i - j)[:, None]) * v[:, None]
        lay(film, ends(piece, .01 if at == 0 else .04, .25), at, 0)
    film = ends(film, .01, .4); fmt = [mix.FF, '-hide_banner', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-']; raw = film.astype('<f4').tobytes()
    say = subprocess.run(fmt + ['-af', 'ebur128', '-f', 'null', '-'], input=raw, capture_output=True).stderr.decode(); now = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', say)[-1])
    subprocess.run(fmt + ['-af', f'volume={float(loud) - now}dB,alimiter=limit=0.84:level=false:attack=3:release=120', '-c:a', 'pcm_s24le', out], input=raw, capture_output=True, check=True)
    print(f'{len([q for q in log if "n" in q])} sounds, {now} -> {loud} LUFS', *[f'{i}:{db10((film[i * SR:(i + 1) * SR] ** 2).mean()):.0f}' for i in range(int(seconds))])


def bent(x, r): t = np.arange(0, len(x) - 1, r); return np.stack([np.interp(t, np.arange(len(x)), x[:, k]) for k in (0, 1)], 1)


if __name__ == '__main__': main(*sys.argv[1:])
