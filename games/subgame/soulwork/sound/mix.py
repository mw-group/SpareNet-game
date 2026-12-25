"""Makes a listening file of what check-ear.mjs wrote down: /opt/homebrew/bin/python3 mix.py <folder> <name> [<name> ...]"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100; folder, names = sys.argv[1], sys.argv[2:]
sfx = os.path.join(HERE, '../assets/sfx'); files = {os.path.splitext(f)[0]: os.path.join(sfx, f) for f in os.listdir(sfx) if f.endswith(('.wav', '.mp3'))}; cache = {}


def sound(n):
    if n not in cache:
        raw = subprocess.run(['/opt/homebrew/bin/ffmpeg', '-v', 'error', '-i', files[n], '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        cache[n] = np.frombuffer(raw, '<f4').reshape(-1, 2)
    return cache[n]


for name in names:
    d = json.load(open(f'{folder}/{name}.json')); n = int((d['seconds'] + 3) * SR); mix = np.zeros((n, 2)); T = np.arange(n) / SR
    for l in d['log']:
        if 'n' not in l: continue
        x = sound(l['n'])
        if l['r'] != 1: i = np.arange(0, len(x) - 1, l['r']); x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        a = int(l['t'] * SR); k = min(len(x), n - a); mix[a:a + k] += x[:k] * l['v']
    for l in d['loops']:
        if not l['line']: continue
        ts, vs = zip(*l['line']); end = l['to'] if l['to'] is not None else d['seconds'] + 3; g = np.interp(T, ts, vs) * (T >= l['from']) * np.clip((end - T) / .2, 0, 1); mix += np.resize(sound(l['n']), (n, 2)) * g[:, None]
    songs = [l for l in d['log'] if 'music' in l] + [{'t': d['seconds'] + 3}]
    for a, b in zip(songs, songs[1:]):
        if a['music']:
            f = b.get('fade', 0); g = a['v'] * np.clip((T - a['t']) / max(.01, a['fade']), 0, 1) * np.clip((b['t'] + f - T) / max(.01, f), 0, 1); s = int(a['t'] * SR); x = np.zeros((n, 2)); x[s:] = np.resize(sound(a['music']), (n - s, 2)); mix += x * g[:, None]
    peak = np.abs(mix).max(); out = f'{folder}/{name}.mp3'
    p = subprocess.run(['/opt/homebrew/bin/ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-b:a', '160k', out], input=np.clip(mix, -1, 1).astype('<f4').tobytes(), check=True)
    print(f'{name}: {n / SR:.0f} s, peak {20 * np.log10(peak + 1e-9):.1f} dB, over full scale {np.mean(np.abs(mix) > 1) * 100:.4f} %')
