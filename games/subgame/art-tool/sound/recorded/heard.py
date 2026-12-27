"""What the game itself played while a film was taken frame by frame (heard.js), made into sound for that film.

    python3 heard.py <heard.json> <seconds> <out.wav>          the whole taking as it is
    python3 heard.py <plan.json> [film.mp4 out.mp4]            pieces of several takings; with a film the picture is copied, not coded again

plan.json: {"seconds": 12.5, "out": "x.wav", "loud": -16, "cuts": [{"log": "a-heard.json", "from": 1.1, "to": 4.6, "at": 0, "air": "air-foundry", "airs": 0.6}],
  "gain": {"ladle-pours": 1.4}, "more": [[2.13, "on-lead1", 0.8, 0.8]]}
`air`: the wind of the place, where the log began after it did. `gain`: louder or softer than in the game. `more`: time in the film, name, volume, rate. Paths lie beside the plan."""
import json, os, re, subprocess, sys
import numpy as np
import mix
from trailer import SR, db10, ends, lay, read


def main(*q):
    if len(q) == 3: c = dict(seconds=float(q[1]), out=os.path.abspath(q[2]), cuts=[{'log': os.path.abspath(q[0]), 'from': 0, 'to': float(q[1]), 'at': 0}]); home = ''
    else: c = json.load(open(q[0])); home = os.path.dirname(os.path.abspath(q[0]))
    seconds, loud, out, many = c['seconds'], c.get('loud', -16), os.path.join(home, c['out']), 0; film = np.zeros((int(seconds * SR), 2)); have = {}; get = lambda n: have.setdefault(n, read(n))
    for u in c['cuts']:
        a, b = u['from'], u['to']; log = json.load(open(os.path.join(home, u['log']))); piece = np.zeros((int((b - a + .25) * SR), 2))
        for q1 in log:
            if 'n' not in q1 or not a - 3 < q1['t'] < b: continue
            x = get(q1['n']); lay(piece, x if q1['r'] == 1 else bent(x, q1['r']), q1['t'] - a, 20 * np.log10(max(q1['v'] * c.get('gain', {}).get(q1['n'], 1), 1e-4))); many += 1
        for k in {q1['id'] for q1 in log if 'loop' in q1}:
            line = [q1 for q1 in log if q1.get('id') == k and 'loop' in q1]; x = get(line[0]['loop']); t = np.arange(len(piece)) / SR + a; ts = [q1['t'] for q1 in line]
            v, r = np.interp(t, ts, [q1['v'] for q1 in line], left=0), np.interp(t, ts, [q1['r'] for q1 in line]); i = (np.cumsum(r) + ts[0] * SR) % (len(x) - 1); j = i.astype(int); piece += (x[j] * (1 - (i - j))[:, None] + x[j + 1] * (i - j)[:, None]) * v[:, None]
        if u.get('air'): x = get(u['air']); piece += np.resize(x, piece.shape) * u.get('airs', .6)
        lay(film, ends(piece, .01 if u['at'] == 0 else .04, .25), u['at'], 0)
    for at, n, v, r in c.get('more', []): lay(film, bent(get(n), r), at, 20 * np.log10(v))
    film = ends(film, .01, .4); fmt = [mix.FF, '-hide_banner', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-']; raw = film.astype('<f4').tobytes()
    say = subprocess.run(fmt + ['-af', 'ebur128', '-f', 'null', '-'], input=raw, capture_output=True).stderr.decode(); now = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', say)[-1])
    subprocess.run(fmt + ['-af', f'volume={float(loud) - now}dB,alimiter=limit=0.84:level=false:attack=3:release=120', '-c:a', 'pcm_s24le', out], input=raw, capture_output=True, check=True)
    print(f'{many} sounds, {now} -> {loud} LUFS', *[f'{i}:{db10((film[i * SR:(i + 1) * SR] ** 2).mean()):.0f}' for i in range(int(seconds))])


def onto(film, wav, out): subprocess.run([mix.FF, '-v', 'error', '-y', '-i', film, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], stdin=subprocess.DEVNULL, check=True)


def bent(x, r): t = np.arange(0, len(x) - 1, r); return np.stack([np.interp(t, np.arange(len(x)), x[:, k]) for k in (0, 1)], 1)


if __name__ == '__main__':
    main(*sys.argv[1:2] if len(sys.argv) == 4 and sys.argv[2].endswith('.mp4') else sys.argv[1:])
    if sys.argv[-1].endswith('.mp4'): c = json.load(open(sys.argv[1])); onto(sys.argv[2], os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), c['out']), sys.argv[3])
