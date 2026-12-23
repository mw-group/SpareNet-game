#!/opt/homebrew/bin/python3
"""Independent delivery and mix checks. Run with the same argument as make.py."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
MUSIC = dict(beach=60, day=90, dusk=90, night=90)
FX = dict(tap=.12, sea=6, serve=.35, toss=.4, net=.45, perfect=.4, point=1,
          lost=.8, match=1.4, win=3, lose=2, join=.6)
GROUPS = {'pass': (3,.25), 'set': (3,.22), 'spike': (3,.4), 'block': (2,.4),
          'sand': (3,.5), 'jump': (2,.25), 'dive': (2,.7)}
for family, (count, sec) in GROUPS.items():
    for i in range(1, count+1):
        FX[family+str(i)] = sec


def db(amp):
    return 20 * np.log10(np.maximum(1e-12, amp))


def measure(path=None, mix=None):
    if mix is None:
        source = ['-i', str(path)]
        data = None
    else:
        source = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0']
        data = mix.astype('<f4', copy=False).tobytes()
    proc = subprocess.run([FF, '-hide_banner', '-nostats', *source, '-af',
                           'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'],
                          input=data, stderr=subprocess.PIPE, check=True)
    log = proc.stderr.decode()
    def number(tag, suffix):
        return float(re.findall(tag + r':\s+([-\d.]+) ' + suffix, log)[-1])
    return number('I', 'LUFS'), number('Peak', 'dBFS'), number('LRA', 'LU')


def power_spec(mono):
    # 50 ms Hann windows at 25 ms intervals for a phone band proxy.
    n = 2204
    block = np.lib.stride_tricks.sliding_window_view(mono, n)[::n//2]
    win = np.hanning(n)
    power = abs(np.fft.rfft(win * block, axis=-1)) ** 2 * 2 / (n * np.sum(win*win))
    f = np.fft.rfftfreq(n, 1/SR)
    mean = power.mean(axis=0)
    bands = np.array([mean[(f >= a) & (f < b)].sum() for a,b in
                      zip([0, 150, 350, 900, 2000, 5000], [150, 350, 900, 2000, 5000, 22051])])
    phone = power[:, (f >= 300) & (f <= 6600)].sum(axis=1)
    centroid = np.average(f, weights=mean)
    return bands / bands.sum(), db(np.sqrt(phone)), centroid


def rally_test(audio):
    """Stress a stereo mix and compare contacts to simultaneous beds in mono."""
    worst = -100
    for stage in ('day', 'dusk', 'night'):
        score = audio[stage]
        bed = score + np.resize(audio['sea'], score.shape)
        scene = bed.copy()
        contrasts = {k: [] for k in ('pass', 'set', 'spike', 'net', 'match')}
        def cue(sec, key):
            i = round(sec * SR)
            clip = audio[key]
            if i + len(clip) > len(scene):
                return
            scene[i:i+len(clip)] += clip
            family = key.rstrip('123')
            if family in contrasts:
                # Compare signal and masker in the same 50 ms window.
                strength = power_spec(clip.mean(axis=1))[1]
                background = power_spec(bed[i:i+len(clip)].mean(axis=1))[1]
                at = strength.argmax()
                contrasts[family].append(strength[at]-background[at])
        starts = np.arange(.37, len(score)/SR-14, 14.63)
        for r, start in enumerate(starts):
            cue(start, 'toss')
            cue(start+.47, 'serve')
            for k in range(3):
                base = start + 1.41 + 3.06*k
                take = str(1+(k+r)%3)
                if k == 2:
                    cue(base-.12, 'dive'+str(1+r%2))
                cue(base, 'pass'+take)
                cue(base+.94, 'set'+take)
                cue(base+1.63, 'jump'+str(1+k%2))
                cue(base+2, 'spike'+take)
                if k != 1:
                    cue(base+2, 'perfect')
            cue(start+9.97, 'net' if r%2 else 'block'+str(1+r//2%2))
            cue(start+10.48, 'sand'+str(1+r%3))
            if r == len(starts)-1:
                cue(start+10.88, 'win')
            else:
                cue(start+10.88, 'point' if r%2 else 'lost')
                if r == len(starts)-2:
                    cue(start+12.57, 'match')
        peak = measure(mix=scene)[1]
        worst = max(peak, worst)
        print(stage, 'unity mix peak %.1f dBTP,' % peak,
              'median phone margin over music + sea in dB',
              ' '.join('%s %+.1f' % (k, np.median(v)) for k,v in contrasts.items()))
    print('Stereo rally test with 5 dB master attenuation: %.1f dBTP max' % (worst - 5))


def check(folder):
    issues = []
    def require(ok, msg):
        if not ok:
            issues.append(msg)
    meta = json.loads((folder/'music.json').read_text())
    require(set(meta) == set(MUSIC), 'Wrong score list')
    names = {p.stem for p in folder.glob('*.wav')}
    require(names == set(MUSIC) | set(FX), 'Unexpected or missing WAVs')
    peaks, phones, centroids, vectors, audio = {}, {}, {}, {}, {}
    print('name      sec    LUFS    TP  monoΔ  phone   Hz   %energy under 150/350/900/2k/5k/above    edge')
    for name, length in {**MUSIC, **FX}.items():
        path = folder/(name+'.wav')
        with wave.open(str(path), 'rb') as w:
            require((w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype())
                    == (2, 2, SR, 'NONE'), name+' PCM format')
            n = w.getnframes()
            x = np.frombuffer(w.readframes(n), dtype='<i2').reshape(-1, 2).astype(float) / 32768
        sec = n/SR
        if name in MUSIC:
            q = meta[name]
            require(q['seconds'] == sec and q['bars'] == int(q['bars']) and
                    abs(q['bars'] * q['beats_per_bar'] * 60 * SR / q['tempo'] - n) < .001,
                    name+' does not fit grid')
            require(abs(sec-length) <= length*.06, name+' duration')
        else:
            require(n == round(length*SR), name+' duration')
        loud, tp, lra = measure(path)
        peaks[name] = tp
        require(tp < -1.5, name+' true peak')
        if name in MUSIC:
            require(abs(loud + 18) < .56, name+' loudness')
        mono = x.mean(axis=1)
        if name != 'beach':
            audio[name] = x.astype('f')
        mono_loss = db(mono.std() / x.std())
        require(mono_loss > -3, name+' mono compatibility')
        bands, phone, hz = power_spec(mono)
        centroids[name] = hz
        if name in MUSIC or name == 'sea':
            # Check seam in level and first difference relative to the file itself.
            d = np.diff(x, axis=0)
            step = x[0] - x[-1]
            ratio = np.max(abs(step)) / np.quantile(abs(d), .9999)
            curvature = np.max(abs(step - d[[0, -1]])) / np.quantile(abs(np.diff(d, axis=0)), .9999)
            require(max(ratio, curvature) < 1.5, name+' loop discontinuity')
            edge = f'join {ratio:.2f}/{curvature:.2f}  LRA {lra:.1f}'
            phones[name] = np.median(phone)
        else:
            # Relative onset and shortest interval from start carrying 95% energy.
            onset = np.nonzero(abs(mono) > np.max(abs(mono))*.035)[0][0] / SR * 1000
            require(onset < 5, name+' late onset')
            require(np.abs(x[[0, -1]]).max() <= 2/32768, name+' abrupt endpoint')
            energy = np.cumsum(mono**2)
            t95 = np.searchsorted(energy, energy[-1] * .95) / SR * 1000
            edge = f'on {onset:.2f} ms  95% {t95:.0f} ms'
            phones[name] = phone.max()
            vectors[name] = mono / np.linalg.norm(mono)
        lu = f'{loud:6.1f}' if sec >= .4 else '     -'
        print(f'{name:8} {sec:5.2f} {lu} {tp:6.1f} {mono_loss:5.1f} {phones[name]:6.1f} {hz:5.0f}  ',
              ' '.join(f'{p*100:4.1f}' for p in bands), ' ', edge)
    print('Phone = 300-6600 Hz mono RMS in 50 ms windows, median bed or strongest event window.')
    for group, (count, _) in GROUPS.items():
        keys = [group+str(i+1) for i in range(count)]
        corr = max(abs(vectors[a] @ vectors[b]) for i,a in enumerate(keys) for b in keys[:i])
        spread = np.ptp([phones[k] for k in keys])
        print(f'{group:6} max pair correlation {corr:.2f}, phone spread {spread:.1f} dB')
        require(corr < .98, group+' duplicate takes')
        require(spread < 3.5, group+' uneven variants')
    frequent = ['tap', 'pass1','pass2','pass3','set1','set2','set3','spike1','spike2','spike3',
                'jump1','jump2','perfect']
    rare = ['win','lose']
    gap = np.mean([peaks[k] for k in rare]) - np.mean([peaks[k] for k in frequent])
    print(f'Frequent to final cues mean true peak difference {gap:.1f} dB')
    require(6 <= gap <= 10, 'frequency hierarchy')
    for group in ['pass','set','spike']:
        h = [centroids[group+str(i)] for i in (1,2,3)]
        print(f'{group} centroid range {min(h):.0f} to {max(h):.0f} Hz')
    rally_test(audio)
    print('All asset checks passed.' if not issues else 'FAILED ' + ', '.join(issues))
    return bool(issues)


if __name__ == '__main__':
    sys.exit(check(Path(sys.argv[1] if len(sys.argv)>1 else 'out')))
