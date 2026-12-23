"""Technical acceptance tests and mix diagnostics. Usage: python3 check.py [folder]."""
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
SPEC = dict(tap=.1, open=.12, area=.7, flag=.18, unflag=.14, no=.15,
            lost=1.2, reveal=.1, won=2.2, best=1.8, hint=.4, quiet=120)
COUNTS = dict(open=6, area=3, flag=4, unflag=2, reveal=4)
folder = Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
issues = []


def require(ok, text):
    if not ok:
        issues.append(text)


def db(x):
    return 20*np.log10(np.maximum(1e-12, x))


def rms(x):
    return np.sqrt(np.mean(x*x))


def meter(path):
    # Padding gives the oversampler time to flush on short assets.
    filt = 'ebur128=framelog=verbose:peak=true'
    if path.stem != 'quiet':
        filt = 'apad=pad_dur=0.4,' + filt
    run = subprocess.run([FFMPEG, '-hide_banner', '-nostats', '-i', str(path),
                          '-af', filt, '-f', 'null', '-'], stderr=subprocess.PIPE,
                         check=True)
    s = run.stderr.decode().split('Summary:')[-1]
    return tuple(float(re.search(tag+r':\s*(-?[\d.]+)', s)[1])
                 for tag in ['Peak', 'I', 'LRA'])


def short_meter(x):
    # Compare events over a common 50 ms window. Integrated LUFS is gated
    # at 400 ms and unsuitable for comparing ticks with multi-second cues.
    n = 1 << (len(x)+4095).bit_length()
    f = np.fft.rfftfreq(n, 1/SR)
    w = 2*np.pi*f/SR
    power = np.abs(np.fft.rfft(x, n=n, axis=0))**2
    z = np.exp(-1j*w)
    shelf = np.polyval([1.16907908,-2.65097999,1.53084123], z) / np.polyval([.71259543,-1.66365511,1], z)
    high = (1-z)**2/np.polyval([.98919904,-1.98916967,1], z)
    weighted = np.fft.irfft(np.fft.rfft(x, n=n, axis=0)*(shelf*high)[:,None], axis=0)
    def maximum(ms):
        count = round(ms*SR/1000)
        s = np.cumsum(np.r_[0, np.sum(weighted**2, axis=1)])
        return 10*np.log10(np.max(s[count:] - s[:-count])/count)-.691
    p = power.sum(axis=1)
    return maximum(50), maximum(10), np.sum(f*p)/p.sum(), 100*p[f>4000].sum()/p.sum()


def phone(x):
    """Approximate the energy surviving mono fold-down and a 300 Hz to 7 kHz passband."""
    y = x.mean(axis=1)
    n = 8192
    blocks = np.pad(y, (0, -len(y)%n)).reshape(-1,n)
    f = np.fft.rfftfreq(n, 1/SR)
    p = np.sum(np.abs(np.fft.rfft(blocks))**2, axis=0)
    p[[0,-1]] *= .5
    fraction = p[(f>=300)&(f<7000)].sum()/p.sum()
    return db(rms(y)/rms(x)), 10*np.log10(fraction)


def seam(x):
    # Compare the sample and slope across the wrap with the local waveform.
    y = np.concatenate((x[-4410:],x[:4410]))
    for order in [1,2]:
        dx = np.diff(y, n=order, axis=0)
        jump = abs(dx[4410-order:4410]).max()
        ratio = jump/rms(dx)
        print('Join difference order %d = %.2f x local RMS' % (order,ratio))
        require(ratio < 6, 'Abnormal loop boundary')
    energy = np.sqrt(np.mean(x.reshape(-1, SR, 2)**2, axis=(1,2)))
    print('One-second RMS dBFS percentiles 0/10/50/90/100', np.round(db(np.percentile(energy,[0,10,50,90,100])),1))
    print('Quietest / loudest second', energy.argmin(), energy.argmax())


def play_test(music, samples, burst):
    """Five loops under continuous play, changing variants and alignment."""
    rng = np.random.default_rng(402)
    top = 0.
    count = 0
    for turn in range(5):
        mix = music.copy()
        for i in range(480):
            family = 'flag' if i%8==7 else 'open'
            name = family + str(rng.integers(1, COUNTS[family]+1))
            start = i*SR//4 + int(rng.integers(0, SR//18))
            mix[start:start+len(samples[name])] += samples[name]
            count += 1
        for t in [11, 36, 87]:
            area = samples['area'+str(rng.integers(1,4))]
            mix[t*SR:t*SR+len(area)] += area
        top = max(top, abs(mix).max())
        del mix
    print(f'Ten minutes, {count} interactions plus cascades, peak {db(top):.1f} dBFS')
    require(top<1, 'Play mix clipped')
    for name, event in [('loss with 99 mines', samples['lost']+burst),
                        ('win then record', np.vstack((samples['won'], samples['best'])))]:
        peak = max(np.max(abs(music[i:i+len(event)] + event))
                   for i in range(0,len(music)-len(event),SR))
        print(f'Music plus {name}, peak {db(peak):.1f} dBFS')
        require(peak<1, name+' clipped')


def main():
    data = json.loads((folder/'music.json').read_text())
    q = data['quiet']
    require(q['seconds']==120 and q['bars']*60*q['beats_per_bar']/q['bpm']==120
            and int(q['bars'])==q['bars'], 'Bar arithmetic')
    samples, levels, peaks = {}, {}, {}
    print('file       dBTP   K50   K10    Hz  >4k% monoΔ bandΔ  onset_ms')
    for family, duration in SPEC.items():
        for index in range(1, COUNTS.get(family,1)+1):
            name = family + (str(index) if family in COUNTS else '')
            path = folder/(name+'.wav')
            with wave.open(str(path)) as stream:
                require(stream.getparams()[:3]==(2,2,SR), name+' PCM format')
                n = stream.getnframes()
                require(n==round(duration*SR), name+' duration')
                x = np.frombuffer(stream.readframes(n), '<i2').reshape(-1,2)/32768.
            peak, loudness, lra = meter(path)
            peaks[name] = peak
            require(peak < -1.5, name+' true peak')
            require(abs(x.mean(axis=0)).max()<.001, name+' DC offset')
            fold, band = phone(x)
            require(fold > -2, name+' mono fold')
            if family=='quiet':
                print(f'quiet {loudness:.1f} LUFS, {lra:.1f} LU range, {peak:.1f} dBTP, mono {fold:.2f} dB, band {band:.2f} dB')
                require(abs(loudness+18)<=.5, 'Music loudness')
                seam(x)
                music = x
                continue
            samples[name] = x
            onset = np.flatnonzero(abs(x).max(axis=1)>.01*np.abs(x).max())[0]*1000/SR
            a,b,c,d = short_meter(x)
            levels[name] = a
            print(f'{name:9} {peak:5.1f} {a:5.1f} {b:5.1f} {c:5.0f} {d:5.1f} {fold:5.2f} {band:5.2f} {onset:6.2f}')
            require(onset<4, name+' late onset')
            require(abs(x[[0,-1]]).max()<=2/32768, name+' exposed edge')
            require(abs(x[-44:]).max()<.001, name+' abrupt tail')
    for family, count in COUNTS.items():
        ys = [samples[family+str(i+1)].mean(axis=1) for i in range(count)]
        corr = abs(np.corrcoef(ys)[np.triu_indices(count,1)]).max()
        print(f'{family} max pair correlation {corr:.3f}')
        require(corr<.95, family+' duplicated variants')
    common = [key for key in levels if key.startswith(('tap','open','flag','unflag'))]
    for values, label in [(levels, 'K50'),(peaks, 'true peak')]:
        diff = np.mean([values['won'],values['best']])-np.mean([values[k] for k in common])
        print(f'Rare minus frequent ({label}) {diff:.1f} dB')
        if label=='K50':
            require(6.5 <= diff <= 9.5, 'Frequent vs rare')
    burst = np.zeros_like(samples['lost'])
    for i in range(99):
        start = round(i*SR/99)
        one = samples['reveal'+str(1+i%4)]
        burst[start:start+len(one)] += one
    print('99 reveals K50 %.1f, peak %.1f, loss + patter peak %.1f' %
          (short_meter(burst)[0],db(abs(burst).max()),db(abs(burst+samples['lost']).max())))
    require(short_meter(burst)[0] < levels['lost']-10, 'Patter too loud')
    run = np.zeros((SR*6,2))
    for i in range(24):
        one = samples['open'+str(i%6+1)]
        start = i*SR//4
        run[start:start+len(one)] += one
    print('Four opens/s RMS %.1f dB below music' % db(rms(music)/rms(run)))
    play_test(music, samples, burst)
    if issues:
        raise SystemExit('FAIL: '+', '.join(issues))
    print(f'PASS: {len(peaks)} assets. Highest true peak {max(peaks.values()):.1f} dBTP.')


if __name__ == '__main__':
    main()
