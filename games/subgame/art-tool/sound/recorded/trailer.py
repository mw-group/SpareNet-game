"""The sound of the 45 second film, cut from the game's own tunes and recordings. Local only; nothing is published.

    python3 trailer.py <cues.json> <out folder>      writes trailer.wav (48 kHz, stereo) and prints the level of every second

cues.json: {"long": 45, "loud": -16, "music": [{"name": "title", "from": 0, "to": 17.3, "at": 0, "db": 0, "in": 0.02, "out": 1}], "sounds": [{"name": "step-stone1", "at": 3.2, "db": -6, "pan": 0, "rate": 1}]}
`name` is a file of the game's sounds without its ending. Times in seconds of the film. With "long" a sound is repeated or
cut to that length, with "in" and "out" it fades. "peak": 1 lays its loudest moment on `at`, not its beginning. "over": 4 makes its loudest tenth of a second
that many dB louder than the music around it, but never sets it against less than FLOOR; without it "db" is the gain. "shot" and "what" are for whoever reads."""
import json, os, re, subprocess, sys
import numpy as np
import mix
SR = 48000; FLOOR = -32
SFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../soulwork/assets/sfx')


def read(name):
    p = next(q for q in (os.path.join(SFX, name + e) for e in ('.mp3', '.wav')) if os.path.exists(q))
    r = subprocess.run([mix.FF, '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL, check=True)
    return np.frombuffer(r.stdout, '<f4').reshape(-1, 2).astype(float)


def db10(x): return 10 * np.log10(x + 1e-9)


def ends(x, a, b):
    x = x.copy(); a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]
    return x


def lay(film, x, at, db):
    i = int(round(at * SR)); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), len(film) - i)
    if n > 0: film[i:i + n] += x[:n] * 10 ** (db / 20)


def main(cues, out):
    c = json.load(open(cues)); film = np.zeros((int(c['long'] * SR), 2)); os.makedirs(out, exist_ok=True)
    for m in c['music']:
        x = read(m['name'])[int(m.get('from', 0) * SR):int(m['to'] * SR) if 'to' in m else None]; lay(film, ends(x, m.get('in', .02), m.get('out', .5)), m['at'], m.get('db', 0))
    tune = film.copy()
    for s in c['sounds']:
        x = read(s['name'])
        if s.get('rate', 1) != 1: t = np.arange(0, len(x) - 1, s['rate']); x = np.stack([np.interp(t, np.arange(len(x)), x[:, k]) for k in (0, 1)], 1)
        x = x[int(s.get('from', 0) * SR):]
        if 'long' in s: x = np.tile(x, (int(s['long'] * SR / len(x)) + 1, 1))[:int(s['long'] * SR)]
        x = ends(x, s.get('in', 0), s.get('out', .01)); p = (s.get('pan', 0) + 1) * np.pi / 4; k = SR // 100; e = np.convolve((x ** 2).mean(1), np.ones(k) / k, 'same'); at = s['at'] - (e[:SR * 6].argmax() / SR if s.get('peak') else 0); db = s.get('db', 0)
        if 'over' in s:
            w = min(len(x), SR // 10); own = db10(np.convolve((x ** 2).mean(1), np.ones(w) / w, 'valid').max()); i = max(0, int((s['at'] - .5) * SR)); db = max(FLOOR, db10((tune[i:i + SR] ** 2).mean())) + s['over'] - own
        lay(film, x * np.array([np.cos(p), np.sin(p)]) * 2 ** .5, at, db); print(f"{s['at']:6.2f} {s['name']:14} {db:+.0f} dB  {s.get('what', '')}")
    film = ends(film, .01, c.get('close', 1.5)); wav = os.path.join(out, 'trailer.wav')
    raw = film.astype('<f4').tobytes(); fmt = [mix.FF, '-hide_banner', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-']
    say = subprocess.run(fmt + ['-af', 'ebur128=peak=true', '-f', 'null', '-'], input=raw, capture_output=True).stderr.decode(); now = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', say)[-1])
    # One gain for all of it and a limiter for the tips: nothing breathes.
    subprocess.run(fmt + ['-af', f"volume={c.get('loud', -16) - now}dB,alimiter=limit=0.84:level=false:attack=3:release=120", '-c:a', 'pcm_s24le', wav], input=raw, capture_output=True, check=True)
    say = subprocess.run([mix.FF, '-hide_banner', '-i', wav, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, stdin=subprocess.DEVNULL).stderr.decode()
    print('loudness', re.findall(r'I:\s+(-?[\d.]+) LUFS', say)[-1], 'LUFS, tip', re.findall(r'Peak:\s+(-?[\d.]+) dBFS', say)[-1], 'dBFS, asked gain', round(c.get('loud', -16) - now, 1))
    rms = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6))
    print('second: all/music', *[f"{i}:{rms(film[i * SR:(i + 1) * SR])}/{rms(tune[i * SR:(i + 1) * SR])}" for i in range(int(c['long']))])


if __name__ == '__main__': main(*sys.argv[1:3])
