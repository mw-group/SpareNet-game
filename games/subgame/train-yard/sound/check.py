"""Measure rendered Train Yard files independently of the synthesizer."""
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
if not Path(FFMPEG).exists():
    FFMPEG = shutil.which('ffmpeg')
EXPECTED = dict(yard=80, tap=.12, nope=.25, red=.35, green=.35, home=.8,
                wrong=.7, crash=1, clock=.3, star=.7, win=2.4, lose=1.8)
for family, length in [('switch',.2), ('train',.9), ('waggon',.3)]:
    for i in '123':
        EXPECTED[family+i] = length


def db(power):
    return 10*np.log10(np.maximum(1e-14,power))


def measure(path):
    p = subprocess.run([FFMPEG,'-hide_banner','-nostats','-i',str(path),
                        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                       stderr=subprocess.PIPE,text=True,check=True)
    s = p.stderr.split('Summary:')[-1]
    return [float(re.search(key+r':\s+([-0-9.inf]+)',s)[1]) for key in ('I','Peak','LRA')]


def spectrum(x):
    """Stereo K-weighting and an approximate phone passband after mono sum."""
    n = len(x)
    f = np.fft.rfftfreq(n,1/SR)
    z = np.exp(-2j*np.pi*f/SR)
    # 44.1 kHz coefficients, ITU-R BS.1770 prefilter and RLB.
    h = (np.polyval([1.1690790799,-2.6509799952,1.5308412301],z) /
         np.polyval([.7125954281,-1.6636551133,1],z) *
         (1-z)**2 / np.polyval([.9891990358,-1.9891696736,1],z))
    y = np.fft.rfft(x,axis=0)*h[:,None]
    weighted = np.fft.irfft(y,n,axis=0)
    energy = (weighted**2).sum(axis=1)
    mono = y.mean(axis=1)
    phone = mono/np.sqrt((1+(350/np.maximum(f,1))**4)*(1+(f/7200)**6))
    phone = np.fft.irfft(phone,n)
    total = np.sum(abs(mono)**2)
    treble = db(np.sum(abs(mono[f>4000])**2)/total)
    loss = db(2*np.mean(phone**2)/energy.mean())
    return energy,phone,loss,treble


def fingerprint(x):
    # Half-octave energy in 30 ms windows over the first 360 ms.
    y = np.pad(x[:15876],(0,max(0,15876-len(x))))
    blocks = y.reshape(12,-1)
    power = abs(np.fft.rfft(blocks*np.hanning(blocks.shape[1]),axis=1))**2
    freq = np.fft.rfftfreq(blocks.shape[1],1/SR)
    bands = np.searchsorted(freq, 125*2**(np.arange(14)/2))
    v = np.sqrt(np.diff(np.cumsum(power,axis=1)[:,bands],axis=1)).ravel()
    return v / np.linalg.norm(v)


def bands(phone):
    """Third-octave bands from the mono K-weighted phone simulation."""
    n = 2205
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(phone,(0,n)),n)[::882]
    f = np.fft.rfftfreq(n,1/SR)
    power = abs(np.fft.rfft(windows*np.hanning(n)))**2/(n/2)**2
    cuts = np.searchsorted(f,150*2**(np.arange(19)/3))
    return np.add.reduceat(power,cuts,axis=1)[:,:-1]


def contrast(music, cue):
    # Try the first 360 ms at many positions in the bed. Compare the most
    # exposed band in each of the best three frames, with a -50 dB floor.
    # This is a relative diagnostic, not a model of human recognition.
    bed = np.vstack((music,music[:18]))
    margin = [np.max(db(cue)-db(bed[j:j+len(cue)]+.00001),axis=1)
              for j in range(0,len(music)-1,7)]
    return np.percentile(np.sort(margin)[:,-3:].mean(axis=1),10)


def main(folder):
    errors = []
    def test(ok, message):
        if not ok:
            errors.append(message)

    meta = json.loads((folder/'music.json').read_text())['yard']
    test(meta['bars']*meta['beats_per_bar']*60/meta['bpm']==meta['seconds']==80 and
         meta['bars']==int(meta['bars']), 'Bad loop grid')
    test(set(p.stem for p in folder.glob('*.wav'))==set(EXPECTED), 'WAV inventory')
    print('K and K100 are ungated K-weighted stereo levels for the full clip and hottest 100 ms.')
    print('Phone is the level change after mono and band limiting. High is share above 4 kHz.')
    print('name       time    dBTP      K   K100  phone   high  start-ms  side-dB')
    levels, signatures, peaks = {}, {}, []
    margins = {}
    for name, seconds in EXPECTED.items():
        path = folder/(name+'.wav')
        with wave.open(str(path)) as w:
            test((w.getnchannels(),w.getsampwidth(),w.getframerate())==(2,2,SR),name+' format')
            test(w.getnframes()==round(SR*seconds), name+' duration')
            x = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
        lufs,peak,lra = measure(path)
        peaks.append(peak)
        test(peak < -1.5,name+' peak')
        test(np.max(abs(x.mean(axis=0)))<.001,name+' DC')
        side = db(np.mean((x[:,0]-x[:,1])**2)/np.mean((x[:,0]+x[:,1])**2))
        test(-60 < side < -6, name+' stereo')
        energy,phone,loss,high = spectrum(x)
        test(loss>-5,name+' excessive loss on phone')
        loud = db(energy.mean())-.691
        c = np.concatenate(([0.],np.cumsum(energy)))
        size = SR//10
        k100 = db((c[size:]-c[:-size]).max()/size)-.691
        levels[name] = (loud,k100)
        onset = np.argmax(abs(x).max(axis=1)>.001)*1000/SR
        print(f'{name:9s} {seconds:5.2f} {peak:7.1f} {loud:6.1f} {k100:6.1f} {loss:6.1f} {high:6.1f} {onset:9.2f} {side:8.1f}')
        if name=='yard':
            bed = bands(phone)
            test(abs(lufs+18)<.5,'music loudness')
            join = np.max(abs(x[0]-x[-1]))
            ref = np.percentile(abs(np.diff(x,axis=0)),99.9)
            seam = np.vstack((x[-441:],x[:441]))
            test(join < ref and np.std(seam)>.01,'loop join')
            print(f'  Music {lufs} LUFS, LRA {lra} LU. Join step {join:.5f}, p99.9 step {ref:.5f}, join RMS {db(np.mean(seam**2)):.1f} dBFS')
            bars = db(energy.reshape(meta['bars'],-1).mean(axis=1))-.691
            print('  Bars', ' '.join('%.1f'%v for v in bars))
        else:
            test(onset < 4,name+' late onset')
            test(np.max(abs(x[[0,-1]]))<=2/32768,name+' exposed edge')
            margins[name] = round(float(contrast(bed,bands(phone)[:18])),1)
            signatures[name] = fingerprint(phone)
            if name in ('red','green'):
                tones = []
                for start in [.025,.154]:
                    y = phone[round(SR*start):round(SR*start)+3087]
                    tones.append(np.argmax(abs(np.fft.rfft(y*np.hanning(len(y)), SR))))
                print('  Strongest early and late tones in Hz',*tones)
                test((tones[1]>tones[0])==(name=='green'), name+' direction')
    frequent = [v for k,v in levels.items() if k.startswith(('switch','waggon','red','green','tap'))]
    rare = [levels[k] for k in ['crash','win','lose']]
    gap = np.mean(rare,axis=0)-np.mean(frequent,axis=0)
    print(f'Rare minus frequent (K / K100) {gap[0]:.1f} / {gap[1]:.1f} dB. Max true peak {max(peaks)} dBTP')
    test(6.5<gap[0]<9.5, 'effect balance')
    pairs = sorted([(round(float(v@w),3),a,b) for a,v in signatures.items()
                    for b,w in signatures.items() if a<b],reverse=True)
    print('Closest different phone attacks', [p for p in pairs if p[1].rstrip('123')!=p[2].rstrip('123')][:6])
    print('Within families', [p for p in pairs if p[1].rstrip('123')==p[2].rstrip('123')])
    print('Phone contrast against music, tenth percentile in dB', margins)
    if errors:
        raise SystemExit('Needs attention: '+', '.join(errors))
    print('All required file, timing, level and boundary checks passed.')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
